# 原文存档｜Coordinated KV Cache Residency and Adaptive Prefix Eviction for Agentic LLM Serving

> 来源：arXiv 2612.16206（cs.DC）　｜　日期：2026-12-10（arXiv 提交）
> 作者：Chaofan Ling、Xuebing Yu、Yingquan Wang、Entong Li 等（Shenzhen Research Institute of Big Data）
> 原文链接：https://arxiv.org/abs/2612.16206
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照；参考文献与附录已截去。

---

## Abstract

Agentic LLM workloads send long multi-turn prompts with short outputs, so reusing the key–value (KV) cache of repeated prefixes is the main lever for reducing time-to-first-token (TTFT). Serving systems spread this cache over the accelerator memory of multiple data-parallel instances and a shared host-memory pool, yet use the aggregate capacity poorly: tiers keep duplicate copies, instances cannot see each other’s caches, and eviction policies model prefix reuse only coarsely. We formulate multi-instance KV caching as maximizing reachable prefix reuse under a global memory budget. CoRE (Coordinated Residency Engine) manages each KV block as one globally shared logical object that every instance can reach, and reclaims duplicate copies first. APP (Adaptive Prefix Portfolio) evicts first the suffixes that context rewriting has made unusable, measures revisit gaps in interleaved requests rather than elapsed time alone, and switches online among three return-time models. On four agentic coding workloads served by vLLM with Mooncake, CoRE reduces mean TTFT by up to 38% with a host tier and 52% without one, and APP alone reduces it by up to 34%. In simulation, APP raises the contiguous-prefix hit rate by 6.4 points over LRU.

Keywords: KV cache, buffer management, cache eviction, tiered memory, LLM agents

## 1 Introduction

Agents built on large language models (LLMs) have become a major source of inference traffic. Each agent call resends the entire interaction history, so requests have long inputs and short outputs: in the AgentX benchmark built by SemiAnalysis from real agentic coding traces, the median request carries 142K input tokens but produces only 444 output tokens [16]. Reducing the Time-to-first-token (TTFT) dominated by prefill is therefore particularly important. Prefix caching retains the key–value (KV) tensors computed during prefill and reuses them for later requests that share the same token prefix [6, 27]. Since consecutive calls of an agent session differ only by a short suffix, KV reuse is the main lever for reducing TTFT in agentic serving.

The benefit of prefix caching is bounded by how much KV state the system can retain. For Qwen3-30B-A3B [24], a single 142K-token context occupies about 13 GB of KV state, so cached state soon exceeds accelerator high-bandwidth memory (HBM). Deployments therefore add a shared host-memory KV pool [15, 3, 7] and scale out with multiple data-parallel instances. The KV cache thus becomes a buffer pool spanning memory tiers and serving instances, and, as in database buffer management [11, 8, 28, 4], the question is how to use a fixed memory budget so that as much reusable prefix as possible remains available to the requests that need it. We call this goal the global utilization efficiency of the KV cache.

In the stack we study, vLLM with a Mooncake store, each tier and each instance is managed as an independent cache. KV state is copied to host memory as soon as prefill completes and stays there after being loaded back, so the host pool mirrors HBM rather than extending it, and a prefix cached in another instance’s HBM is recomputed or reloaded whenever a session’s next request lands elsewhere. Cache-aware schedulers can steer requests toward the instance that holds their prefix [18], but they must balance locality against instance load. Moreover, discarding duplicates under isolation also removes the only path through which other instances reach the data. We present CoRE (Coordinated Residency Engine), which manages each KV block as one globally shared logical object: an inactive block is kept where every instance can reach it, without a mirrored copy in the other tier, and physical duplicates created by cross-instance reads are reclaimed first. Full deduplication across instances and memory tiers can substantially increase the effective capacity of the KV cache hierarchy, with greater potential gains as the number of instances increases.

A deduplicated pool is still finite, and its value depends on which prefixes the eviction policy keeps. Existing prefix-cache policies either rank blocks by recency or estimated reuse and break ties toward later positions [21, 12], or reclaim trajectory tails in round-robin order [14]. Agent traces reveal three properties that these policies do not capture. First, agent contexts are not strictly append-only: tool-output truncation, history compaction, and branch switching change an earlier part of the prompt and make the previously cached suffix unusable. Second, whether a session’s blocks survive until its return depends on the number of competing requests in between rather than on elapsed time. Third, no single return-time model is best across workloads and capacities. We therefore design APP (Adaptive Prefix Portfolio), which evicts rewritten suffixes first and session tails before heads, scores sessions by return costs measured in requests or in time, and selects among three return-time models online.

This paper makes the following contributions:

- •

We formulate KV caching in tiered, multi-instance serving as a global utilization problem with a reachable-prefix cost model that exposes three coupled inefficiencies: cross-tier redundancy, cross-instance isolation, and reuse-unaware eviction (Section 2).

- •

We design CoRE, which manages every KV block as one globally reachable logical object and reclaims duplicate copies first (Section 3), and APP, which combines rewrite-aware tail eviction, return costs on two time axes, and online model selection (Section 4).

- •

We implement both in vLLM with Mooncake and evaluate them on four agentic coding workloads (Section 5). CoRE reduces mean TTFT by 29–38% on three long-context workloads with a host tier, by 39–52% without one, and, with session-affinity routing, by a further 17–29% relative to affinity routing alone on the three long-context workloads. APP alone reduces mean TTFT by up to 34% and attains the highest contiguous-prefix hit rate among six simulated policies.

## 2 Background and Problem Formulation

### 2.1 Multi-Instance Hierarchical KV Cache

Instance 1HBM $N_&lbrace;1&rbrace;$ (LRU) $a_&lbrace;1&rbrace;$ $a_&lbrace;2&rbrace;$ $a_&lbrace;3&rbrace;$ $b_&lbrace;1&rbrace;$ $b_&lbrace;2&rbrace;$ Instance 2HBM $N_&lbrace;2&rbrace;$ (LRU) $c_&lbrace;1&rbrace;$ $c_&lbrace;2&rbrace;$ $c_&lbrace;3&rbrace;$ $b_&lbrace;1&rbrace;$ request of session $a$ invisible $\times$ C2Shared host pool $H$ $a_&lbrace;1&rbrace;$ $a_&lbrace;2&rbrace;$ $a_&lbrace;3&rbrace;$ $b_&lbrace;1&rbrace;$ $b_&lbrace;2&rbrace;$ $c_&lbrace;1&rbrace;$ $c_&lbrace;2&rbrace;$ $c_&lbrace;3&rbrace;$ C1mirrored copiesC3 $a_&lbrace;3&rbrace;$ unusablewrite-throughanchored load
Figure 1: Baseline multi-instance hierarchical KV cache, with write-through stores and anchored host loads. C1: the host pool mirrors HBM-resident blocks. C2: the next request of session $a$ reaches instance 2, which cannot see $a_&lbrace;1&rbrace;$ – $a_&lbrace;3&rbrace;$ in $N_&lbrace;1&rbrace;$ . C3: LRU evicts $a_&lbrace;2&rbrace;$ from $H$ , so $a_&lbrace;3&rbrace;$ can no longer extend the prefix.

Engines store KV state in blocks of $B$ tokens and identify each full block by a chained hash $\eta_&lbrace;i&rbrace;=\mathrm&lbrace;hash&rbrace;(\eta_&lbrace;i-1&rbrace;,\text&lbrace;tokens&rbrace;_&lbrace;i&rbrace;)$ , so two blocks match only if their complete prefixes match [6]. A request reuses the longest run of cached blocks starting at its first block and prefills the remainder; reuse is therefore prefix-closed: a cached block is useful only if all earlier blocks are available. Blocks referenced by running requests are active; after a request finishes, its blocks stay cached as inactive entries until their space is reclaimed.

Fig. 1 shows a common deployment scenario. $D$ data-parallel (DP) instances of one model each own a private HBM block pool $N_&lbrace;d&rbrace;$ , and a KV connector attaches a host-memory pool $H$ shared by all instances, here the Mooncake store [15], which evicts a fraction of its objects when usage crosses a high watermark. The connector writes every prefilled block to $H$ , looks up $H$ from the first block of a request, and retains the host copy after loading it into HBM; each pool evicts in LRU order, and the instances share no information about their HBM contents. This baseline leaves three inefficiencies.

Cross-tier redundancy (C1). Since prefilled blocks are mirrored to $H$ and host copies survive reloads, an inactive block usually resides in both tiers, and the distinct content of the hierarchy approaches the capacity of the larger tier rather than the sum of both.

Cross-instance isolation (C2). Consecutive requests within a session may be routed to different instances, while distinct sessions may share common system prompts or forked conversation histories. Although cache-aware scheduling improves local cache reuse (Section 6), it does not eliminate cross-instance cache isolation. A prefix residing in another instance’s HBM must still be recomputed or retrieved from $H$ , potentially resulting in redundant copies across multiple instances.

Reuse-unaware eviction (C3). Recency-based policies rank blocks independently, although evicting an interior block invalidates all blocks behind it. Prefix-aware refinements evict later blocks first, but the value of a block also depends on how soon its session returns relative to competing sessions and on whether its content will still match after the context is rewritten.

The three problems are interdependent: removing duplicates under isolation also deletes the host copies through which other instances reach a block, removing isolation frees no capacity, and eviction determines how much reusable prefix the freed capacity retains.

### 2.2 Problem Formulation

Let $\mathcal&lbrace;L&rbrace;=\&lbrace;N_&lbrace;1&rbrace;,\dots,N_&lbrace;D&rbrace;,H\&rbrace;$ be the storage locations, where location $\ell$ holds $K_&lbrace;\ell&rbrace;$ blocks, and let $x_&lbrace;b,\ell&rbrace;(t)\in\&lbrace;0,1\&rbrace;$ indicate whether a copy of block $b$ resides in $\ell$ at time $t$ . A request $r$ with full blocks $(b_&lbrace;1&rbrace;,\dots,b_&lbrace;n_&lbrace;r&rbrace;&rbrace;)$ , numbered from 1, runs on instance $d(r)$ , which can access $\mathcal&lbrace;A&rbrace;_&lbrace;d&rbrace;\subseteq\mathcal&lbrace;L&rbrace;$ : $N_&lbrace;d&rbrace;$ , the pool $H$ if attached, and peer pools $N_&lbrace;d^&lbrace;\prime&rbrace;&rbrace;$ only if cross-instance access exists. The reusable length of $r$ is its reachable frontier

|
|
$h(r)=\max\bigl\&lbrace;k\in\&lbrace;0,\dots,n_&lbrace;r&rbrace;\&rbrace;:\ \forall i\leq k,\ \exists\ell\in\mathcal&lbrace;A&rbrace;_&lbrace;d(r)&rbrace;\ \text&lbrace;with&rbrace;\ x_&lbrace;b_&lbrace;i&rbrace;,\ell&rbrace;(t_&lbrace;r&rbrace;)=1\bigr\&rbrace;,$ |
|
(1) |

so $h(r)=0$ when no accessible location holds $b_&lbrace;1&rbrace;$ . Fetching a reachable block into instance $d$ costs $\tau_&lbrace;\ell\to d&rbrace;$ , which is zero from $N_&lbrace;d&rbrace;$ , $\tau_&lbrace;\mathrm&lbrace;peer&rbrace;&rbrace;$ from a peer’s HBM, and $\tau_&lbrace;\mathrm&lbrace;host&rbrace;&rbrace;$ from $H$ ; every block beyond the frontier is recomputed at cost $\tau_&lbrace;\mathrm&lbrace;rec&rbrace;&rbrace;$ , even if it resides somewhere. The KV-related prefill cost of $r$ is

|
|
$T(r)=\sum_&lbrace;i=1&rbrace;^&lbrace;h(r)&rbrace;\ \min_&lbrace;\ell\in\mathcal&lbrace;A&rbrace;_&lbrace;d(r)&rbrace;:\,x_&lbrace;b_&lbrace;i&rbrace;,\ell&rbrace;=1&rbrace;\tau_&lbrace;\ell\to d(r)&rbrace;\;+\;\bigl(n_&lbrace;r&rbrace;-h(r)\bigr)\,\tau_&lbrace;\mathrm&lbrace;rec&rbrace;&rbrace;.$ |
|
(2) |

For long contexts $\tau_&lbrace;\mathrm&lbrace;rec&rbrace;&rbrace;\gg\tau_&lbrace;\mathrm&lbrace;host&rbrace;&rbrace;,\tau_&lbrace;\mathrm&lbrace;peer&rbrace;&rbrace;$ , so minimizing $T$ is dominated by maximizing $h$ . A cache management policy $\pi=(\pi_&lbrace;\mathrm&lbrace;res&rbrace;&rbrace;,\pi_&lbrace;\mathrm&lbrace;ev&rbrace;&rbrace;)$ consists of a residency policy, which decides when copies are created, moved, deleted, and made visible (i.e., $x$ and $\mathcal&lbrace;A&rbrace;_&lbrace;d&rbrace;$ ), and an eviction policy, which selects a victim when a pool is full. The goal is to minimize $\mathbb&lbrace;E&rbrace;\bigl[\sum_&lbrace;r&rbrace;T(r)\bigr]$ subject to $\sum_&lbrace;b&rbrace;x_&lbrace;b,\ell&rbrace;(t)\leq K_&lbrace;\ell&rbrace;$ for all $\ell$ and $t$ . With $U(t)=|\&lbrace;b:\sum_&lbrace;\ell&rbrace;x_&lbrace;b,\ell&rbrace;(t)\geq 1\&rbrace;|$ distinct resident blocks and $\Delta(t)=\sum_&lbrace;b,\ell&rbrace;x_&lbrace;b,\ell&rbrace;(t)-U(t)$ redundant copies, the capacity constraints imply $U(t)\leq\sum_&lbrace;\ell&rbrace;K_&lbrace;\ell&rbrace;-\Delta(t)$ , which bounds the effective utilization $\phi(t)=U(t)/\sum_&lbrace;\ell&rbrace;K_&lbrace;\ell&rbrace;$ of the hierarchy. Active blocks must stay in their instance and copies coexist during transfers, so the ideal deduplicated model applies to inactive blocks:

|
|
$\textstyle\sum_&lbrace;\ell\in\mathcal&lbrace;L&rbrace;&rbrace;x_&lbrace;b,\ell&rbrace;(t)\leq 1\qquad\text&lbrace;for every inactive block $b$ not involved in a transfer.&rbrace;$ |
|
(3) |

Under Eq. (3), $\Delta$ counts only active and in-flight copies, and $U$ can approach $\sum_&lbrace;\ell&rbrace;K_&lbrace;\ell&rbrace;$ . CoRE (Section 3) is a residency policy that pursues this model with $\mathcal&lbrace;A&rbrace;_&lbrace;d&rbrace;=\mathcal&lbrace;L&rbrace;$ for every instance, and APP (Section 4) is an eviction policy that aims to increase the expected frontier of future requests within the resulting pool.

## 3 CoRE: Globally Shared KV Residency

Instance $d$ Scheduler: joint frontier lookupHBM $N_&lbrace;d&rbrace;$ Instance $d^&lbrace;\prime&rbrace;$ Scheduler: register / unregisterHBM $N_&lbrace;d^&lbrace;\prime&rbrace;&rbrace;$ Global directory $\mathcal&lbrace;G&rbrace;$ Shared host pool $H$ (Mooncake store)APP: victim selectionlookup1update6peer read2load3drop4demote5local hitpeer readhost loadfree
Figure 2: Architecture and request pipeline of CoRE: directory lookup (\scriptsize1⃝), peer read (\scriptsize2⃝), host load (\scriptsize3⃝) and drop (\scriptsize4⃝), demotion of a block without another copy (\scriptsize5⃝), and directory updates (\scriptsize6⃝). APP selects the victims of the host pool.

CoRE manages the HBM pools of all instances and the shared host pool as one logical KV store in which each KV block is a globally shared logical object: an inactive block is reachable from every instance, and the hierarchy aims to hold it once, as in the ideal model of Eq. (3). It removes the mirror between tiers (Section 3.1) and the isolation between instances (Section 3.2) and composes both into one request pipeline (Fig. 2).

### 3.1 Cross-Tier Residency

Eviction-triggered demotion. Write-through mirroring copies every prefilled block to the host pool while the block still resides in HBM. CoRE instead treats the host pool as a victim tier [22]: a block is written to host memory only when HBM evicts it and only if neither the host pool nor another instance holds a copy (Section 3.2). The write completes before the HBM space is reused, so demotion never loses a block, and since blocks reused while still in HBM are never written, the host write volume equals the eviction volume rather than the prefill volume.

Drop-after-load. When a request reuses a host block, CoRE deletes the host copy once the load into HBM has completed and been verified. A failure therefore leaves at most a redundant copy, which the host pool later evicts, and never loses a block. Together with demotion, this removes the cross-tier duplicate that each promotion would otherwise create (Fig. 3a).

Capacity gain. Consider one instance with an HBM pool of $K_&lbrace;N&rbrace;$ blocks and a host pool of $K_&lbrace;H&rbrace;$ blocks, both evicting in recency order. Under write-through mirroring, both pools keep the most recent blocks, so the smaller pool’s content is essentially a subset of the larger one’s and $U_&lbrace;\mathrm&lbrace;wt&rbrace;&rbrace;\approx\max(K_&lbrace;N&rbrace;,K_&lbrace;H&rbrace;)$ . In the ideal deduplicated model, $\Delta=0$ and $U\leq K_&lbrace;N&rbrace;+K_&lbrace;H&rbrace;$ , which bounds the gain by $G=(K_&lbrace;N&rbrace;+K_&lbrace;H&rbrace;)/\max(K_&lbrace;N&rbrace;,K_&lbrace;H&rbrace;)\in(1,2]$ ; with equal pools, the hierarchy can retain up to twice as much reusable KV state.

### 3.2 Global HBM Sharing

Global directory. Without the host mirror, blocks cached in one instance’s HBM would be invisible to all others. CoRE keeps them reachable with a global directory $\mathcal&lbrace;G&rbrace;$ that maps the hash of every cached HBM block to its locations $(d,\textit&lbrace;block id&rbrace;)$ . Instances register and unregister blocks as they cache and evict them, consult $\mathcal&lbrace;G&rbrace;$ to locate prefix blocks held by peers, and read these blocks directly from peer HBM, coalescing contiguous blocks into single transfers to reduce per-transfer overhead.

Sharing gain. In theory, the benefit of sharing grows with the number of instances. Suppose that a session’s prefix resides in $N_&lbrace;d_&lbrace;s&rbrace;&rbrace;$ and that load-based dispatching places the session’s next request $r$ on any of the $D$ instances with equal probability, independently of $d_&lbrace;s&rbrace;$ . Without sharing, $\mathcal&lbrace;A&rbrace;_&lbrace;d(r)&rbrace;$ contains $N_&lbrace;d_&lbrace;s&rbrace;&rbrace;$ only if $d(r)=d_&lbrace;s&rbrace;$ ; with $\mathcal&lbrace;G&rbrace;$ , it always does. For HBM pools of $K_&lbrace;N&rbrace;$ blocks each, sharing therefore changes

|
|
$\Pr\bigl[N_&lbrace;d_&lbrace;s&rbrace;&rbrace;\in\mathcal&lbrace;A&rbrace;_&lbrace;d(r)&rbrace;\bigr]:\ 1/D\ \to\ 1,\qquad\textstyle\sum_&lbrace;\ell\in\mathcal&lbrace;A&rbrace;_&lbrace;d(r)&rbrace;\setminus\&lbrace;H\&rbrace;&rbrace;K_&lbrace;\ell&rbrace;:\ K_&lbrace;N&rbrace;\ \to\ D\,K_&lbrace;N&rbrace;.$ |
|
(4) |

Without sharing, a fraction $1-1/D$ of the requests (75% for $D=4$ ) cannot reuse the HBM-resident prefix and must reload it from $H$ or recompute it, which also creates another copy. With sharing, every request can read the prefix from the peer at a cost of $\tau_&lbrace;\mathrm&lbrace;peer&rbrace;&rbrace;\ll\tau_&lbrace;\mathrm&lbrace;rec&rbrace;&rbrace;$ per block, and the HBM capacity available to each request grows linearly with $D$ .

Multi-copy residency. After a peer read, the block resides in both HBM pools. Rather than migrating it, CoRE deliberately keeps both copies as an engineering trade-off with two benefits. First, later requests on the reading instance hit the block in local HBM and avoid a second peer transfer. Second, the read path needs no cross-instance deletion, which, under concurrent instances and asynchronous directory updates, could race and remove every copy of the block. The duplicates do not break the single-copy principle of Eq. (3): CoRE treats them as one logical object and reclaims them first. An instance that needs space evicts blocks that $\mathcal&lbrace;G&rbrace;$ also lists at another instance, which reduces $\Delta$ without losing reachability, and evicts a block without another HBM copy only when no duplicate remains in its pool. Duplicates therefore occupy only capacity that distinct blocks do not need.

(a) Residency of one blockBaselineHBM+hosthostHBM+hostevictreload2 copies1 copy2 copiesCoREHBMhostHBMdemotepromote1 copy1 copy1 copy(b) Joint frontier lookup $b_&lbrace;1&rbrace;$ $b_&lbrace;2&rbrace;$ $b_&lbrace;3&rbrace;$ $b_&lbrace;4&rbrace;$ $b_&lbrace;5&rbrace;$ $b_&lbrace;6&rbrace;$ $b_&lbrace;7&rbrace;$ $b_&lbrace;8&rbrace;$ $b_&lbrace;9&rbrace;$ miss $h=8$ localpeerhostanchored host lookup: 0 blocks
Figure 3: (a) Copies of one block under the write-through baseline and under CoRE. (b) Joint frontier lookup on instance $d$ : $b_&lbrace;1&rbrace;$ – $b_&lbrace;3&rbrace;$ reside in local HBM, $b_&lbrace;4&rbrace;$ – $b_&lbrace;6&rbrace;$ in peer HBM, and $b_&lbrace;7&rbrace;$ – $b_&lbrace;8&rbrace;$ in the host pool, so $h=8$ , whereas an anchored host lookup from $b_&lbrace;1&rbrace;$ finds nothing.

In summary, CoRE turns the isolated HBM pools and the shared host pool into one KV store in which each inactive block is a single logical object reachable from every instance: cross-tier residency keeps each block in one tier, global sharing makes it visible to all instances, and duplicate-first reclamation confines the copies created by peer reads to spare capacity. For each request (Fig. 2), CoRE computes the frontier of Eq. (1) with $\mathcal&lbrace;A&rbrace;_&lbrace;d&rbrace;=\mathcal&lbrace;L&rbrace;$ in one ordered pass over local HBM, peer HBM via $\mathcal&lbrace;G&rbrace;$ (\scriptsize1⃝), and $H$ , which also covers prefixes spread across locations that an anchored host lookup misses (Fig. 3b). It then reads peer blocks (\scriptsize2⃝), loads and drops host blocks (\scriptsize3⃝, \scriptsize4⃝), and registers new blocks in $\mathcal&lbrace;G&rbrace;$ (\scriptsize6⃝); evictions reclaim duplicates first and demote unique victims (\scriptsize5⃝), and APP selects the victims of $H$ (Section 4). Without $\mathcal&lbrace;G&rbrace;$ , demotion and drop-after-load would remove the host copies through which other instances reach a block, and without them, $H$ would remain full of mirrors; together, they let $U$ approach $\sum_&lbrace;\ell&rbrace;K_&lbrace;\ell&rbrace;$ while every resident block remains reachable from every instance (Section 5.4). Under session affinity, the benefit comes mainly from cross-tier residency (Section 5.4).

## 4 APP: Adaptive Prefix Portfolio Eviction

CoRE enlarges the distinct, reachable capacity; APP decides which prefixes occupy it. APP selects victims in a pool shared by many sessions (agent trajectories), using the session identifier and arrival time of each request; we deploy it on the shared host pool, which observes how sessions interleave across all instances. Its design follows from three observations.

O1: Content rewriting shortens the reusable prefix. When tool-output truncation, history compaction, or branch switching changes an earlier part of the prompt, the longest common prefix (LCP) with the session’s previous prompt ends before that prompt does, and the cached suffix behind the divergence point can no longer be reused. Prompt length does not reveal this loss, since a rewritten prompt can be longer than its predecessor; in the usage records of CATraces (Section 5.2), the input length of a session also drops between consecutive calls 403 times. A position-only rule ranks such invalid suffixes like any other tail.

O2: Request gaps and time gaps diverge. In one Codex session, revisit gaps of 5.82 s and 5.66 s span 17 and 5 requests of the global stream. Which axis is more regular also varies: the median coefficient of variation of revisit gaps is lower in seconds on SWE-agent (0.48 vs. 0.56) but lower in requests on SWE-rebench (1.12 vs. 1.15).

O3: No single return-time model dominates. Anticipating a regular session’s return beats pure recency on average, yet loses in 5 of 12 development configurations; adding a wall-clock model raises the block hit rate of CATraces at 32K blocks (67.56% $\to$ 68.31%) but lowers that of Codex at 128K blocks (76.59% $\to$ 76.32%).

position $p=1,2,\dots$ $\mathcal&lbrace;P&rbrace;_&lbrace;A&rbrace;$ $E_&lbrace;e&rbrace;(A,p)$ $\mathcal&lbrace;P&rbrace;_&lbrace;B&rbrace;$ $E_&lbrace;e&rbrace;(B,p)$ $\mathcal&lbrace;S&rbrace;$ $E^&lbrace;\mathrm&lbrace;sh&rbrace;&rbrace;$ (LRU) $\mathcal&lbrace;O&rbrace;$ firstcandidateheapvictimModel selectorE0: request axis $k_&lbrace;e,A&rbrace;,k_&lbrace;e,B&rbrace;$ E1: recency $k_&lbrace;e,A&rbrace;,k_&lbrace;e,B&rbrace;$ E2: wall clock $k_&lbrace;e,A&rbrace;,k_&lbrace;e,B&rbrace;$ $\hat&lbrace;h&rbrace;_&lbrace;e&rbrace;\!=\!\min(k_&lbrace;e,s&rbrace;,\lambda)\ \to\ J_&lbrace;e&rbrace;$ $e_&lbrace;t+1&rbrace;=\arg\max_&lbrace;e&rbrace;J_&lbrace;e&rbrace;$ $e_&lbrace;t&rbrace;$
Figure 4: Structure of APP: block groups and victim selection (left) and three shadow models for online model selection (right). Scores and feedback are defined in Sections 4.1–4.3.

### 4.1 Eviction Model

Groups and candidates. Every cached block belongs to one group (Fig. 4). A block inserted on a miss joins the private group $\mathcal&lbrace;P&rbrace;_&lbrace;s&rbrace;$ of the inserting session $s$ and records its prompt position $p\geq 1$ . A private block that another session reuses moves to the shared group $\mathcal&lbrace;S&rbrace;$ , since one session’s return time captures only part of its demand; such blocks are rare but account for 17.8–18.8% of block accesses on SWE-rebench and SWE-agent. When session $s$ returns with an LCP of $\lambda$ blocks shorter than its previous prompt, its private blocks at $p>\lambda$ move to the obsolete group $\mathcal&lbrace;O&rbrace;$ (O1), which is evicted first but stays resident in case the old branch returns. Each private group exposes its highest resident position as candidate to a heap over all groups.

Retention-aware score. APP divides each session’s prompt into $M=8$ relative-position bins and keeps a retention estimate $q_&lbrace;s&rbrace;[j]$ , $j=0,\dots,M-1$ , of the fraction of bin $j$ that the next request of $s$ will share, starting at $q_&lbrace;s&rbrace;[j]=1$ . With $L_&lbrace;s&rbrace;$ the latest prompt length of $s$ in blocks and $N_&lbrace;s&rbrace;$ its number of requests, a block at position $p\in\&lbrace;1,\dots,L_&lbrace;s&rbrace;\&rbrace;$ falls into bin $j_&lbrace;s&rbrace;(p)=\min\bigl(M-1,\lfloor M(p-1)/L_&lbrace;s&rbrace;\rfloor\bigr)$ , and under model $e$ the private candidate at position $p$ scores

|
|
$E_&lbrace;e&rbrace;(s,p)=\frac&lbrace;W_&lbrace;e,s&rbrace;&rbrace;&lbrace;q^&lbrace;\mathrm&lbrace;eff&rbrace;&rbrace;_&lbrace;s&rbrace;(p)&rbrace;,\qquad q^&lbrace;\mathrm&lbrace;eff&rbrace;&rbrace;_&lbrace;s&rbrace;(p)=\max\Bigl(q_&lbrace;s&rbrace;\bigl[j_&lbrace;s&rbrace;(p)\bigr],\ \frac&lbrace;1&rbrace;&lbrace;N_&lbrace;s&rbrace;+1&rbrace;\Bigr).$ |
|
(5) |

The largest score is evicted: the return cost $W_&lbrace;e,s&rbrace;>0$ (Section 4.2) grows the less likely $s$ is to return soon, a low retention estimate raises the score of positions unlikely to match, and the floor bounds the influence of a single rewrite on a young session. On the $n$ -th return of $s$ with LCP $\lambda$ against a previous length $L>0$ , bin $j$ spans the positions between $u_&lbrace;j&rbrace;=jL/M$ and $z_&lbrace;j&rbrace;=(j+1)L/M$ and updates its estimate with the fraction it retained:

|
|
$y_&lbrace;j&rbrace;=\frac&lbrace;\max\bigl(0,\min(z_&lbrace;j&rbrace;,\lambda)-u_&lbrace;j&rbrace;\bigr)&rbrace;&lbrace;z_&lbrace;j&rbrace;-u_&lbrace;j&rbrace;&rbrace;,\qquad q_&lbrace;s&rbrace;[j]\leftarrow q_&lbrace;s&rbrace;[j]+\frac&lbrace;y_&lbrace;j&rbrace;-q_&lbrace;s&rbrace;[j]&rbrace;&lbrace;\sqrt&lbrace;n&rbrace;&rbrace;.$ |
|
(6) |

Since the observations are non-increasing in $j$ and all bins use the same step, so are the estimates; $E_&lbrace;e&rbrace;(s,p)$ is thus non-decreasing in $p$ , and the resident tail is always a session’s best victim. For append-only sessions $q_&lbrace;s&rbrace;\equiv 1$ and the score reduces to $W_&lbrace;e,s&rbrace;$ .

Victim selection. If $\mathcal&lbrace;O&rbrace;$ is non-empty, its highest-position block is evicted. Otherwise, APP compares the private candidates with the least recently used block $b$ of $\mathcal&lbrace;S&rbrace;$ , scored by its idle time on the axis of the current model $e_&lbrace;t&rbrace;$ :

|
|
$E^&lbrace;\mathrm&lbrace;sh&rbrace;&rbrace;(b)=\begin&lbrace;cases&rbrace;\max(1,\,t-t_&lbrace;b&rbrace;)&e_&lbrace;t&rbrace;\in\&lbrace;\mathrm&lbrace;E0&rbrace;,\mathrm&lbrace;E1&rbrace;\&rbrace;,\\
10^&lbrace;-3&rbrace;+\max(0,\,\tau_&lbrace;t&rbrace;-\tau_&lbrace;b&rbrace;)&e_&lbrace;t&rbrace;=\mathrm&lbrace;E2&rbrace;,\end&lbrace;cases&rbrace;$ |
|
(7) |

where $t$ and $\tau_&lbrace;t&rbrace;$ are the current request index and arrival time and $t_&lbrace;b&rbrace;,\tau_&lbrace;b&rbrace;$ those of the last access to $b$ . Ties are broken toward the group whose last request is older and then toward the later-observed session.

### 4.2 Three Return-Cost Models

The models differ only in $W_&lbrace;e,s&rbrace;$ . Following O2, APP maintains running moments of the revisit gap $\delta$ on the request axis (difference of global request indices) and on the wall clock, per session and over all sessions; the $n$ -th sample updates them with step $\eta_&lbrace;n&rbrace;=1/\sqrt&lbrace;n&rbrace;$ :

|
|
$\mu\leftarrow\mu+\eta_&lbrace;n&rbrace;(\delta-\mu),\qquad v\leftarrow(1-\eta_&lbrace;n&rbrace;)\bigl(v+\eta_&lbrace;n&rbrace;(\delta-\mu_&lbrace;\mathrm&lbrace;old&rbrace;&rbrace;)^&lbrace;2&rbrace;\bigr),$ |
|
(8) |

so the first sample sets $\mu=\delta$ and $v=0$ . A session without its own gap sample uses the global moments; if these are empty as well, E0 takes the number of requests per observed session and E2 takes 1 s as its mean. Given mean $\mu$ , variance $v$ , and age $a$ since the last arrival on the same axis, models E0 (request axis, $\epsilon=1$ ) and E2 (wall clock, $\epsilon=10^&lbrace;-3&rbrace;$  s) compute

|
|
$W=\epsilon+\kappa\,|\mu-a|+(1-\kappa)\,a,\qquad\kappa=\frac&lbrace;\mu^&lbrace;2&rbrace;&rbrace;&lbrace;\mu^&lbrace;2&rbrace;+v+\epsilon^&lbrace;2&rbrace;&rbrace;.$ |
|
(9) |

The regularity weight $\kappa\in[0,1)$ interpolates between periodic prediction and recency: a regular session ( $\kappa\to 1$ ) is cheap to keep near its expected return ( $a\approx\mu$ ) and expensive when the return is far away or long overdue, whereas for an erratic session ( $\kappa\to 0$ ) $W$ degrades to its age. For $\mu\gg\epsilon$ , $\kappa$ depends approximately only on the coefficient of variation $\sqrt&lbrace;v&rbrace;/\mu$ , so fast and slow sessions follow the same rule. Following O3, model E1 retains pure recency, $W=1+a^&lbrace;\mathrm&lbrace;req&rbrace;&rbrace;$ ; since all models share the groups and retention estimates, even E1 differs from block-level LRU.

### 4.3 Online Model Update and Selection

APP uses one model at a time and switches between requests according to the reuse each model would have achieved. Since 94–98% of the full blocks of a returning prompt lie within its LCP with the session’s previous prompt, the state that model $e$ would induce is summarized by one integer per session: $k_&lbrace;e,s&rbrace;$ , the number of private blocks from $b_&lbrace;1&rbrace;$ on that $e$ would retain for $s$ , with $0\leq k_&lbrace;e,s&rbrace;\leq L_&lbrace;s&rbrace;$ and $\sum_&lbrace;s&rbrace;k_&lbrace;e,s&rbrace;\leq K-1$ for a pool of $K$ blocks, where one block is reserved for the block that the real cache admits before it evicts.

When request $t$ of session $s$ arrives with LCP $\lambda_&lbrace;t&rbrace;$ ( $\lambda_&lbrace;t&rbrace;=0$ for a first request), model $e$ earns the feedback $\hat&lbrace;h&rbrace;_&lbrace;e,t&rbrace;=\min(k_&lbrace;e,s&rbrace;,\lambda_&lbrace;t&rbrace;)$ from its state before the arrival, since both prefixes start at $b_&lbrace;1&rbrace;$ . After the request is served, ShadowAllocate truncates $k_&lbrace;e,s&rbrace;$ to $\hat&lbrace;h&rbrace;_&lbrace;e,t&rbrace;$ , extends it toward the new prompt length with free budget, and, once the budget is exhausted, reclaims the tail bin of the session that $e$ scores highest, but only while the next position of $s$ ranks as more valuable; ties follow the order of the real cache. The selector accumulates capacity-normalized discounted feedback,

|
|
$J_&lbrace;e,t&rbrace;=(1-\gamma_&lbrace;t&rbrace;)\,J_&lbrace;e,t-1&rbrace;+\hat&lbrace;h&rbrace;_&lbrace;e,t&rbrace;/K,\qquad\gamma_&lbrace;t&rbrace;=1/\sqrt&lbrace;t+1&rbrace;,\qquad e_&lbrace;t+1&rbrace;=\argmax_&lbrace;e&rbrace;J_&lbrace;e,t&rbrace;,$ |
|
(10) |

with $J_&lbrace;e,-1&rbrace;=0$ , request indices starting at 0, ties broken in the order E0, E1, E2, and E0 used for the first request. Switching models only rescores the resident blocks of the single real cache. Algorithm 1 summarizes the procedure.

Algorithm 1 APP on a pool of $K$ blocks

1:

models $\mathcal&lbrace;E&rbrace;=\&lbrace;\mathrm&lbrace;E0&rbrace;,\mathrm&lbrace;E1&rbrace;,\mathrm&lbrace;E2&rbrace;\&rbrace;$ , current model $e_&lbrace;t&rbrace;$

2:

procedure Arrive( $t,s,x$ ) $\triangleright$ request $t$ of session $s$ with blocks $x$

3:

   $\lambda\leftarrow\operatorname&lbrace;LCP&rbrace;(P_&lbrace;s&rbrace;,x)$ ; $\hat&lbrace;h&rbrace;_&lbrace;e&rbrace;\leftarrow\min(k_&lbrace;e,s&rbrace;,\lambda)$ for all $e\in\mathcal&lbrace;E&rbrace;$

4:

  update $\mu,v$ by Eq. (8) and $q_&lbrace;s&rbrace;$ by Eq. (6)

5:

   $\mathcal&lbrace;O&rbrace;\leftarrow\mathcal&lbrace;O&rbrace;\cup\&lbrace;b\in\mathcal&lbrace;P&rbrace;_&lbrace;s&rbrace;:p_&lbrace;b&rbrace;>\lambda\&rbrace;$ ; $\mathcal&lbrace;P&rbrace;_&lbrace;s&rbrace;\leftarrow\mathcal&lbrace;P&rbrace;_&lbrace;s&rbrace;\setminus\mathcal&lbrace;O&rbrace;$ ; $P_&lbrace;s&rbrace;\leftarrow x$

6:

procedure Complete( $t,s$ )

7:

  for $e\in\mathcal&lbrace;E&rbrace;$ do

8:

    $\textsc&lbrace;ShadowAllocate&rbrace;(e,s)$ subject to $\sum_&lbrace;s^&lbrace;\prime&rbrace;&rbrace;k_&lbrace;e,s^&lbrace;\prime&rbrace;&rbrace;\leq K-1$

9:

    $J_&lbrace;e&rbrace;\leftarrow(1-\gamma_&lbrace;t&rbrace;)J_&lbrace;e&rbrace;+\hat&lbrace;h&rbrace;_&lbrace;e&rbrace;/K$

10:

   $e_&lbrace;t+1&rbrace;\leftarrow\argmax_&lbrace;e\in\mathcal&lbrace;E&rbrace;&rbrace;J_&lbrace;e&rbrace;$

11:

procedure Victim

12:

  if $\mathcal&lbrace;O&rbrace;\neq\emptyset$ then return $\argmax_&lbrace;b\in\mathcal&lbrace;O&rbrace;&rbrace;p_&lbrace;b&rbrace;$

13:

   $C\leftarrow\&lbrace;\textsc&lbrace;Tail&rbrace;(\mathcal&lbrace;P&rbrace;_&lbrace;s&rbrace;)\&rbrace;_&lbrace;s&rbrace;\cup\&lbrace;\textsc&lbrace;Lru&rbrace;(\mathcal&lbrace;S&rbrace;)\&rbrace;$

14:

  return $\argmax_&lbrace;b\in C&rbrace;\textsc&lbrace;Score&rbrace;_&lbrace;e_&lbrace;t&rbrace;&rbrace;(b)$ $\triangleright$ Eqs. (5), (7)

Complexity. Per request, APP refreshes $S$ return costs in $O(S)$ and runs three shadow allocations in $O(MS\log S)$ ; a victim costs $O(\log(K+S))$ . Metadata consist of a few scalars per session and one group pointer per cached block, independent of prompt length, and no constant is tuned per workload or capacity.

## 5 Evaluation

### 5.1 Setup

Implementation. We implement CoRE in vLLM [6] 0.30.0 on its KV connector for the corresponding Mooncake 0.3.14 release and APP in the eviction path of the Mooncake store, where it replaces the victim order applied once usage crosses the high watermark. For the policy study, APP and all baselines are also implemented in a trace-driven simulator with identical rules.

Serving. One server with four Ascend 910B NPUs (64 GB HBM each) serves Qwen3-30B-A3B-Instruct-2507 [24], a mixture-of-experts model, as four DP instances with expert parallelism of 4, a 204,800-token context, a prefill budget of 16,384 tokens per step, 90% HBM utilization, and 128-token blocks. The host tier is a Mooncake store with 30 GB per instance (120 GB in total), a 95% high watermark, and a 5% eviction ratio. The engine’s default load balancer dispatches requests except in Section 5.4. The client replays each trace through eight concurrent slots, issues a turn only after its parent completes; every run starts with cold caches. Base is the stock connector (write-through stores, anchored lookup, LRU in both tiers); APP replaces only the host pool’s victim order; CoRE enables global sharing (G), eviction-triggered demotion (L), and drop-after-load (D); CoRE+APP combines both. Without a host tier, CoRE reduces to G.

Simulation. The simulator replays the traces from cold caches at capacities of 4K–128K 16-token blocks and admits every miss. Its metric is the contiguous-prefix hit rate, the fraction of prompt tokens in each request’s leading run of hits, since an engine can reuse only that run. Besides block-level LRU (LRU-B) [6], we evaluate block-level adaptations of the policies in Section 6: LRU-RT, the timestamp order of UniCache [12] with ties toward higher positions; WA-Online [21], fitted online with a 60 s lifespan; RR-Tail, the tail rotation of RR-Evict [14]; and APP-E0, which freezes the APP selector at E0.

### 5.2 Workloads

We build four agentic workloads from public trajectories: Codex on SWE-bench Pro [5], OpenHands on SWE-rebench [10], SWE-agent [9], and the CacheWise coding-agent traces (CATraces) [1]. Each trajectory forms a session and each assistant turn a request whose prompt is the full preceding history, rendered with the Qwen chat template and tokenizer, so all systems receive identical token sequences. CATraces publishes token counts rather than prompt text, so each reconstructed call shares with the previous call of its session as many leading tokens as its recorded cache-read count, and the remaining tokens are generated deterministically from hashes. Following the trace-driven workload construction of UniCache [12], session starts form a Poisson process, and each follow-up turn is issued after a think time that follows the completion of the previous turn; CATraces keeps its recorded intra-session offsets. The simulator uses the first 100 complete sessions per source (80 for CATraces). In serving, Codex, SWE-rebench, CATraces, and SWE-agent comprise 2,690, 6,605, 5,418, and 2,399 requests with mean prompts of 70.2K, 33.4K, 81.8K, and 11.2K tokens. We will release the processing and replay tools.

Table 1: End-to-end serving with a host tier (Mooncake, 120 GB). TTFT: mean and P95 (s); $\Delta$ : change of mean TTFT relative to Base; Local, Peer, Host: prompt blocks served from the serving instance’s HBM, another instance’s HBM, and the host pool (%).

|
|
Codex |
SWE-rebench |
|
Config |
TTFT |
$\Delta$ |
P95 |
Local |
Peer |
Host |
TTFT |
$\Delta$ |
P95 |
Local |
Peer |
Host |
|
Base |
24.73 |
– |
80.73 |
24.3 |
0.0 |
15.8 |
4.21 |
– |
15.40 |
40.2 |
0.0 |
25.9 |
|
APP |
22.36 |
$-9.6\%$ |
69.34 |
24.1 |
0.0 |
24.1 |
2.76 |
$-34.4\%$ |
11.07 |
41.9 |
0.0 |
36.7 |
|
CoRE |
15.31 |
$\mathbf&lbrace;-38.1\%&rbrace;$ |
59.47 |
21.8 |
35.3 |
9.7 |
2.64 |
$\mathbf&lbrace;-37.2\%&rbrace;$ |
10.57 |
35.7 |
42.6 |
4.8 |
|
CoRE+APP |
15.45 |
$-37.5\%$ |
60.36 |
21.6 |
35.2 |
10.3 |
2.70 |
$-35.8\%$ |
10.84 |
35.7 |
42.4 |
4.6 |
|
|
CATraces |
SWE-agent |
|
Base |
8.63 |
– |
46.54 |
70.2 |
0.0 |
15.1 |
0.423 |
– |
0.831 |
79.6 |
0.0 |
15.2 |
|
APP |
8.53 |
$-1.1\%$ |
44.67 |
70.2 |
0.0 |
16.3 |
0.415 |
$\mathbf&lbrace;-1.9\%&rbrace;$ |
0.797 |
79.1 |
0.0 |
15.6 |
|
CoRE |
6.10 |
$\mathbf&lbrace;-29.3\%&rbrace;$ |
26.07 |
64.9 |
24.1 |
2.6 |
0.464 |
$+9.7\%$ |
1.037 |
50.3 |
42.1 |
2.1 |
|
CoRE+APP |
6.24 |
$-27.7\%$ |
26.57 |
64.9 |
23.9 |
2.3 |
0.472 |
$+11.6\%$ |
1.050 |
50.5 |
42.0 |
1.8 |

### 5.3 End-to-End Serving with a Host Tier

CoRE. On Codex, SWE-rebench, and CATraces, CoRE reduces mean TTFT by 29.3–38.1% and P95 TTFT by 26.3–44.0% (Table 1). The cache hit rate rises accordingly, e.g., from 40.2% to 66.8% on Codex, and the additional hits come from peer HBM, which serves 24.1–42.6% of prompt blocks, while local hits decrease slightly: under load-based dispatching, consecutive turns of a session often run on different instances, and CoRE reads the prefix from the HBM of the previous instance instead of reloading or recomputing it.

APP. The HBM pools of DP instances are managed by isolated engine processes, which makes a complete APP implementation across them difficult in practice; we therefore deploy APP on the shared host pool. Applied alone, it reduces mean TTFT by up to 34.4% by retaining more reusable prefixes in the contended pool: host hits rise from 15.8% to 24.1% on Codex and from 25.9% to 36.7% on SWE-rebench, where APP comes close to CoRE (2.76 vs. 2.64 s). On CATraces and SWE-agent, HBM already serves 70.2% and 79.6% of prompt blocks, which leaves the host pool little reuse to recover (TTFT $-1.1\%$ and $-1.9\%$ ). CoRE shifts most reuse into pooled HBM, so with both enabled the host pool serves only 1.8–10.3% of prompt blocks, and CoRE+APP performs within 2.3% of CoRE.

Workloads near the reuse ceiling. SWE-agent has short prompts and a small working set: in simulation, all policies except RR-Tail reach approximately 94.65% at capacities of 32K blocks and above (Fig. 5), and the serving baseline, at 94.7%, is also near saturation. CoRE shifts hits from the host pool to peer HBM (42.1% of prompt blocks), but the total has little room to grow, so its per-request work (directory lookups, peer transfers, and eviction-time writes) appears as a 41 ms (9.7%) increase in mean TTFT. Without a host tier, where headroom exists, CoRE reduces the TTFT of SWE-agent by 13.8%.

Table 2: Ablation of CoRE with a host tier (G: global HBM sharing; L: demotion; D: drop-after-load). $\Delta$ : change of mean TTFT relative to Base; Total: all cache hits (%); other columns as in Table 1.

|
|
SWE-rebench |
SWE-agent |
|
Config |
TTFT |
$\Delta$ |
P95 |
Local |
Peer |
Host |
Total |
TTFT |
$\Delta$ |
P95 |
Local |
Peer |
Host |
Total |
|
Base |
4.21 |
– |
15.40 |
40.2 |
0.0 |
25.9 |
66.1 |
0.423 |
– |
0.831 |
79.6 |
0.0 |
15.2 |
94.7 |
|
L+D |
5.09 |
$+21.0\%$ |
18.04 |
39.4 |
0.0 |
17.7 |
57.0 |
0.630 |
$+48.9\%$ |
1.733 |
79.7 |
0.0 |
2.2 |
81.9 |
|
G |
2.92 |
$-30.6\%$ |
11.72 |
35.4 |
42.2 |
1.5 |
78.9 |
0.459 |
$+8.5\%$ |
0.943 |
49.5 |
42.8 |
2.5 |
94.8 |
|
G+L |
2.62 |
$-37.8\%$ |
10.74 |
35.6 |
41.8 |
4.9 |
82.3 |
0.466 |
$+10.2\%$ |
1.001 |
48.4 |
43.3 |
3.0 |
94.6 |
|
G+L+D (CoRE) |
2.64 |
$-37.2\%$ |
10.57 |
35.7 |
42.6 |
4.8 |
83.0 |
0.464 |
$+9.7\%$ |
1.037 |
50.3 |
42.1 |
2.1 |
94.5 |

Table 3: Session-affinity routing (Aff) with a host tier; Base and CoRE under default routing are listed in Table 1. $\Delta$ : change of mean TTFT relative to Base with default routing; Total: all cache hits (%); other columns as in Table 1.

|
Workload |
Config |
TTFT |
$\Delta$ |
P95 |
Local |
Peer |
Host |
Total |
|
Codex |
Base+Aff |
20.33 |
$-17.8\%$ |
78.47 |
58.6 |
0.0 |
1.0 |
59.6 |
|
CoRE+Aff |
14.62 |
$\mathbf&lbrace;-40.9\%&rbrace;$ |
59.83 |
58.5 |
0.0 |
12.9 |
71.5 |
|
SWE-rebench |
Base+Aff |
2.48 |
$-41.2\%$ |
11.25 |
80.9 |
0.0 |
0.4 |
81.3 |
|
CoRE+Aff |
1.76 |
$\mathbf&lbrace;-58.3\%&rbrace;$ |
8.55 |
80.6 |
0.0 |
8.3 |
89.0 |
|
CATraces |
Base+Aff |
5.65 |
$-34.5\%$ |
27.15 |
91.1 |
0.0 |
0.9 |
92.0 |
|
CoRE+Aff |
4.68 |
$\mathbf&lbrace;-45.8\%&rbrace;$ |
20.12 |
91.6 |
0.0 |
1.7 |
93.3 |
|
SWE-agent |
Base+Aff |
0.361 |
$\mathbf&lbrace;-14.6\%&rbrace;$ |
0.658 |
94.7 |
0.0 |
0.0 |
94.8 |
|
CoRE+Aff |
0.391 |
$-7.6\%$ |
0.698 |
94.7 |
0.0 |
0.0 |
94.8 |

Table 4: Serving without a host tier, where CoRE reduces to global HBM sharing. Total: Local+Peer (%); other columns as in Table 1.

|
|
Codex |
SWE-rebench |
|
Config |
TTFT |
$\Delta$ |
P95 |
Local |
Peer |
Total |
TTFT |
$\Delta$ |
P95 |
Local |
Peer |
Total |
|
Base |
31.55 |
– |
95.97 |
23.2 |
0.0 |
23.2 |
6.43 |
– |
20.47 |
40.6 |
0.0 |
40.6 |
|
CoRE |
19.30 |
$\mathbf&lbrace;-38.8\%&rbrace;$ |
69.60 |
20.9 |
35.0 |
55.9 |
3.12 |
$\mathbf&lbrace;-51.5\%&rbrace;$ |
12.18 |
34.6 |
42.6 |
77.2 |
|
|
CATraces |
SWE-agent |
|
Base |
15.49 |
– |
74.46 |
69.4 |
0.0 |
69.4 |
0.663 |
– |
1.870 |
79.3 |
0.0 |
79.3 |
|
CoRE |
8.04 |
$\mathbf&lbrace;-48.1\%&rbrace;$ |
42.31 |
64.1 |
23.7 |
87.8 |
0.571 |
$\mathbf&lbrace;-13.8\%&rbrace;$ |
1.381 |
49.1 |
42.5 |
91.6 |

### 5.4 Ablations

CoRE mechanisms. Table 2 enables the CoRE mechanisms step by step and adds L+D without global sharing. Global sharing contributes the largest step (SWE-rebench: hit rate 66.1% $\to$ 78.9%, mean TTFT $-30.6\%$ ), while host hits collapse from 25.9% to 1.5% because the write-through host copies largely duplicate HBM-resident blocks. Demotion turns the host pool from a mirror into an extension that holds the blocks HBM evicts (host hits 4.9%, TTFT $-37.8\%$ ), and drop-after-load adds 0.7 hit points at equal latency, as host loads involve only about 5% of blocks once G and L are active. Without global sharing, demotion and drop-after-load reduce the hit rate below Base (66.1% $\to$ 57.0% on SWE-rebench and 94.7% $\to$ 81.9% on SWE-agent) and increase mean TTFT by 21.0% and 48.9%: under load-based dispatching, a block still cached in one instance is absent from the host pool and therefore unreachable for the others, as Eq. (1) predicts. Under such dispatching, cross-tier deduplication needs global reachability to preserve reuse.

Session-affinity routing. Table 3 evaluates session-affinity routing (Aff), which pins all requests of a session to one instance, alone and combined with CoRE. Affinity alone keeps each session’s prefix in local HBM and reduces the mean TTFT of Base by 14.6–41.2%. Its comparison with CoRE under default routing depends on the workload: on SWE-rebench and CATraces, Base+Aff attains a lower mean TTFT (2.48 vs. 2.64 s and 5.65 vs. 6.10 s) but a higher P95 TTFT (11.25 vs. 10.57 s and 27.15 vs. 26.07 s); on Codex, CoRE serves more prompt blocks from cache (66.8% vs. 59.6%) and attains a 24.7% lower mean TTFT. The two approaches combine well. Under affinity routing, peer HBM serves no prompt blocks, so the gains of CoRE come mainly from cross-tier residency: the host pool holds blocks evicted from HBM rather than mirrors of HBM-resident blocks. Relative to Base+Aff, CoRE+Aff raises host hits from 1.0% to 12.9% on Codex and from 0.4% to 8.3% on SWE-rebench, and reduces mean TTFT by 28.1%, 29.1%, and 17.2% on Codex, SWE-rebench, and CATraces, attaining the lowest mean TTFT of all configurations on these three workloads; on SWE-rebench, it also lowers P95 TTFT to 8.55 s, below both Base+Aff and CoRE. On SWE-agent, which is near its reuse ceiling, CoRE+Aff is 8.3% slower than Base+Aff, in line with the per-request overhead observed in Section 5.3.

Serving without a host tier. Here, global sharing is the only active part of CoRE, which isolates the effect of pooling HBM across instances. It raises the hit rate by 12.3–36.6 points and reduces mean TTFT by 13.8–51.5% across the four workloads (Table 4). Pooling HBM is worth more than a large mirrored host tier: on all three long-context workloads, CoRE without host memory attains a lower mean TTFT than Base with 120 GB of it (e.g., 19.30 vs. 24.73 s on Codex).

4163264128 $0$ $25$ $50$ $75$ $100$ Contig. prefix hit (%)Codex4163264128SWE-rebench4163264128CATraces4163264128SWE-agentLRU-BLRU-RTWA-OnlineRR-TailAPPAPP-E0cache capacity (K blocks of 16 tokens)
Figure 5: Contiguous-prefix hit rate versus cache capacity in trace-driven simulation.

### 5.5 Eviction Policy in Simulation

Averaged over the 20 workload–capacity points of Fig. 5, LRU-B, LRU-RT [12], WA-Online [21], RR-Tail [14], APP-E0, and APP reach contiguous-prefix hit rates of 51.4%, 53.3%, 53.1%, 45.2%, 57.3%, and 57.8%, respectively. APP is 6.40 points above LRU-B with no loss at any point and 4.44 points above the stronger LRU-RT. The gains concentrate where capacity is scarce relative to the working set (e.g., 18.4% $\to$ 28.9% on Codex at 32K blocks and 6.7% $\to$ 28.4% on CATraces at 4K blocks). Most policies approach similar hit rates as capacity grows, while RR-Tail remains lower on three workloads at the largest tested capacity; all policies saturate on SWE-agent. WA-Online performs close to LRU-RT, and the uniform tail-reclamation rule of RR-Tail differs from the reuse-aware ranking of APP.

Structure versus adaptation. APP-E0 already gains 5.87 points over LRU-B, so the session-tail structure with the regularity-weighted return cost provides most of the benefit. The selector adds 0.53 points on average and up to 4.13 points (Codex at 128K blocks), where it shifts toward recency: E1 serves 64% of the requests at 128K blocks but 4% at 32K blocks, consistent with O3. With 200 and 400 replayed sessions, the average advantage over LRU-B grows from 5.46 to 7.58 and 8.00 points on the three text-based workloads.

## 6 Related Work

KV cache reuse and tiering. Block-based prefix caching in vLLM [6] and radix-tree caching in SGLang [27] reuse KV state within one instance and evict in LRU order, as the HBM tier of our baseline does. CachedAttention [3] keeps multi-turn KV state in host memory and disk, Mooncake [15] and LMCache [7] provide KV stores shared across a cluster and across engines, and Strata [23] optimizes hierarchical caching and transfer of long contexts. These systems enlarge and expose the capacity available to KV state; CoRE is complementary and changes which copies the tiers hold and which instances can reach them, so that the same capacity holds more distinct, reachable prefixes.

Cache-aware scheduling. Preble [18] schedules prompts across instances to raise local KV reuse and co-optimizes this reuse with load balancing. Cache-affinity routing has to balance locality against instance load, and routing that favors cache affinity too strongly can leave instances unevenly loaded, while CoRE enables cross-instance reuse under whichever dispatch policy is in place; Section 5.4 evaluates session affinity, the simplest cache-affinity policy, alone and combined with CoRE.

Prefix-cache eviction. Based on traces of a large cloud provider, KVCache-in-the-wild [21] estimates, per request category, the probability that a block is reused within a finite lifespan, evicting the least likely block first and breaking ties toward later positions. UniCache [12] assigns heterogeneous request types queues with their own local orders and weights the queues by their recent hit efficiency; on agent-only traffic, its released implementation reduces to a single queue ordered by request timestamp. RR-Evict [14] rotates eviction across idle agent trajectories and reclaims one tail segment at a time, so that more trajectories keep part of their prefix. These policies rely only on online metadata and serve as our simulation baselines (Section 5.1). Learned prefix caching (LPC) [25] uses a learned predictor over conversation content, while KVFlow [13] exploits the workflow graph of multi-agent applications. APP requires neither and, from the same online metadata as the baselines, additionally accounts for rewritten suffixes, competing-request return distances, and online model selection.

Buffer management. Replacement policies evolved from LRU-K [11] and ARC [8] to expert-based policies such as LeCaR [20] and CACHEUS [17], which choose among replacement experts online as the APP selector chooses among return-time models, and to learned selective retention in SL-Cache [26]. Tiered buffer managers migrate pages across memory tiers [28, 4, 19]. CoRE applies exclusive caching, which fills a lower level with the victims of the upper one [22], to HBM and host memory, and cooperative caching, which serves local misses from peer memory [2], to the HBM pools of serving instances. Unlike pages, KV blocks have prefix-closed utility, which both CoRE and APP take into account.

## 7 Conclusion

The benefit of KV caching in multi-instance agentic serving depends on how much reusable prefix a fixed global memory budget delivers to each request. CoRE manages each KV block as one globally reachable logical object across HBM and host memory, and APP decides which prefixes the resulting pool retains. On four agentic coding workloads, CoRE reduces mean TTFT by up to 38% with a host tier and 52% without one and remains beneficial on top of session-affinity routing on the three long-context workloads, while APP alone reduces it by up to 34%. Future work includes extending APP to the HBM pools of DP instances, which requires coordinating eviction across their isolated engine processes.
