# 原文存档｜CoKV: Accelerating Multi-Agent Serving with KV Page Ownership

> 来源：arXiv 2612.23532　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.23532
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Coding agents are a fast-growing LLM serving workload. Each agent repeatedly invokes model calls over an accumulating context reusing much of the KVCache state. Serving instances typically scale throughput through data-parallel attention. However, each data-parallel rank manages private KVCache, making KVCache access expensive and non-uniform: prefix loading from host memory or storage to GPU memory is limited to a single PCIe link, and cross-rank loading often leads to cache misses and goes through a slower memory tier. With all ranks executing in lockstep, KVCache loading delays stall the whole instance and force the scheduler to trade cache affinity against computation load balance.

We present CoKV, cooperative KVCache, in which all data-parallel ranks of a serving instance jointly manage the KVCache. It decouples prefix directory lookup from page storage: every rank maintains the consistent prefix directory, while each KV page is assigned one owner that stores it across memory tiers and loads it to the GPU scale-up domain (e.g., NVLink) for fast redistribution. This pools the PCIe bandwidth of all GPUs, stores each shared prefix once, thus enabling flexible request load balancing without KVCache-affinity constraints. On eight NVIDIA B200 GPUs serving GLM-5.3 with real coding-agent traces, it achieves up to 37% higher prefill throughput and 5x lower 95th-percentile Time-To-First-Token (TTFT) than SGLang HiCache and emulated LMCache.

### 1 Introduction

Agentic coding has become a major LLM-serving workload, and coding systems increasingly coordinate multiple agents to complete a single user task [29, 7, 20]. For example, a coding agent can ask several subagents to explore different parts of a repository before deciding how to implement a change. Each agent repeatedly invokes the model, adding model responses and tool outputs to the context for its next call. Over successive calls, this context can grow long even when each step appends only a short suffix. When subagents run in parallel, a single user task can generate a burst of these long-context requests. To handle the bursts, serving multi-agent workflows requires both high throughput and low tail latency, because a parent session cannot proceed until its slowest subagent returns. To serve these concurrent agents, production serving stacks often deploy data-parallel (DP) attention with expert parallelism (EP) [15, 18, 48].

However, existing serving systems keep each DP rank’s KVCache management private [49, 17] (i.e., each rank manages its KVCache independently), which constrains request load balancing. Specifically, sending a session’s next request to a less loaded rank can reduce queueing delay, but the new rank may miss KVCache pages that remain resident on the previous rank. The new rank must restore the missing prefix from a slower memory tier over a single PCIe link or recompute. Both ranks would also retain duplicated copies of the same prefix, reducing effective cache capacity and increasing future cache misses. Therefore, schedulers are constrained by cache affinity, leaving requests queued at a busy rank while other ranks have spare compute capacity [56, 43, 46].

Our goal is to keep prefix loading uniformly low-cost across DP ranks while maintaining a single persistent copy of each KV page within the serving instance. This would allow the scheduler to balance compute load independently of KVCache affinity. We observe that a rank restoring a long prefix can saturate its PCIe link while other ranks have bandwidth to harvest (§2.3). Distributing the prefix across the ranks’ page stores would let them pool their storage capacity and load its pages in parallel over multiple PCIe links. Realizing these benefits poses two challenges. First, every rank must be able to find the longest prefix cached in the instance and identify which rank holds each page. With rank-private lookups, the same request can match a shorter prefix than other ranks, leaving more tokens to prefill. Second, storing each page only at its owner means that an executor must fetch the pages it does not own. These transfers must be hidden without blocking attention while using only limited temporary GPU memory.

To address these challenges, we present CoKV, which combines two techniques. First, it decouples prefix lookup from physical page storage (§3.2). Each DP rank maintains a consistent replica of a global page directory, allowing every rank to find the same longest cached prefix. A deterministic hash assigns each page to a unique owner that manages it across GPU, CPU, and storage tiers. Owners load their portions of a prefix in parallel over their respective PCIe links and supply them to the executor, pooling loading bandwidth while avoiding duplicate storage across ranks. Second, CoKV pipelines KV transfers across layers to overlap data movement with computation and reduce temporary GPU memory usage (§3.3). By gathering only the layers needed for ongoing computation, it enables efficient access to distributed KV pages without materializing the entire prefix across all layers on the executor.

We implement CoKV in SGLang [60], replacing its rank-private
prefix cache with our distributed KVCache, adding CUDA kernels for peer
GPU transfers, and extending the scheduler for computational load-directed
dispatch and prefill admission (§4). We evaluate
CoKV on eight-GPU NVIDIA B200 and H200 platforms serving GLM-5.3
with eight-way data-parallel attention and expert parallelism, replaying
real coding-agent sessions from TraceLab [64] and
AgentX [42]. With matched GPU and host cache capacities,
CoKV improves prefill throughput by up to 37% and reduces
95th-percentile Time-To-First-Token (TTFT) by up to 5x relative to
SGLang HiCache [49] and an emulated LMCache MP Mode
baseline [17] (§5).

Our contributions are threefold.

• 
We characterize multi-agent serving workloads and their implications for KVCache transfer efficiency (§2).

• 
We propose CoKV, which combines a global page directory, distributed page ownership, and layer-wise transfer pipelining to enable parallel loading, storage deduplication, and computational load-directed scheduling (§3).

• 
We implement CoKV (§4) and evaluate it on NVIDIA B200 and H200 GPUs using real coding-agent traces, demonstrating improvements in throughput and tail latency over representative KVCache systems (§5).

### 2 Background and Motivation

#### 2.1 LLM Serving Deployment

Serving LLMs spans distributed accelerators communicating over high-performance accelerator networks. Here, we consider the widely deployed scenario:

Data-parallel attention and expert-parallel MoE. As models scale parameter count through MOE layers, these layers account for most of the model weights. Deployments therefore shard expert weights across accelerators with expert parallelism (EP), and at each MoE layer every rank dispatches its tokens to the ranks hosting its activated experts and combines the results. Attention can be decoupled from this parallelism: it can process different requests independently with data parallelism. Given enough concurrent requests, DP scales attention throughput without the communication overhead from tensor or context parallelism. This is now the common configuration in production serving systems  [48, 15, 65, 18].

Accelerator scale-up domains. LLM workloads demand high-throughput data movement, which has motivated specialized accelerator scale-up domains. NVLink connects eight GPUs within an HGX H200 or B200 server and extends across 72 GPUs in a GB200 NVL72 rack. Google TPU and AWS Trainium also use dedicated interconnects that span accelerators from multiple hosts. However, as these domains have grown larger and faster, the host side has not kept pace. Accelerator interconnects can exchange data at TB/s, while PCIe Gen5 carries 64GB/s. Therefore, optimizing the host off the performance-critical path has become a continuous effort for serving systems [63, 51, 5]. The following sections show that the KVCache layer is important in agentic serving: its state spans memory tiers to expand capacity, computation depends on the prefix cache being in place, and existing systems move it inefficiently, leaving accelerator cycles wasted.

#### 2.2 Agentic Coding Workloads

Agentic coding has become a major LLM-serving workload. To complete a task, a coding agent repeatedly invokes the model to inspect a repository, edit files, and run tests, with each tool result informing the next model call [6]. Modern coding harnesses increasingly coordinate multiple agents on a single task [20]. Claude Code, for example, delegates repository exploration to subagents that start with fresh context, and hands side tasks to forks that inherit the parent conversation [7]. Despite this coordination, model inference still dominates non-idle session runtime in production traces [29].

We characterize agentic coding workloads using Claude Code sessions from TraceLab [64] and SemiAnalysis’s AgentX [42]. Both datasets record the sequence of turns, appended context at each turn, and the tool-call gaps between turns inside each session. AgentX additionally provides hashes for 64-token blocks, allowing us to identify shared prefixes across subagents within a session. Our analysis identifies three workload properties that shape request scheduling and KVCache management for coding agents:

(a) Input context length.

(b) Appended prefill length.

Figure 1: Input context length and appended prefill length distribution in AgentX and TraceLab. Each bin spans 25K tokens in input context and 500 tokens in appended prefill.

Request appends few tokens to long prefix.
An agent session grows monotonically: every tool-call result and model response
is appended to the context that the next call reuses. Figure 1 shows that requests in both datasets
typically append a short suffix to a long context. In AgentX, the median
input context is 142K tokens and the median appended prefill is 1.6K.
In TraceLab, the corresponding medians are 124K and 875. Whenever that prefix is not resident in GPU memory, the system must load a long context to compute a short suffix. §2.3 shows that this leaves a large fraction of requests KVCache-loading bound.

Request prefill computation is heavy-tailed.
Short append prefills do not imply uniform compute across requests. Incremental prefill
cost grows with both the appended length and the context length, so two requests appending the same number of tokens can have substantially different computation cost. Both inputs vary widely: agent context spans nearly three orders of magnitude (Figure 1), and appended length is itself heavy-tailed, with 16.65% of TraceLab and 15.30% of AgentX requests exceeding 4K tokens (Figure 1). The per-request cost varies by 3x between the median and 90th percentile.
This variance motivates chunked prefill [3], which bounds the tokens admitted per forward step and limits straggler blocking, and load balancing to reduce head-of-line blocking behind long requests [46, 48]. Agentic serving’s demand for flexible, fine-grained computation stresses the KVCache layer (§2.3).

(a) Shared prefix length.

(b) Context sharing percentage.

Figure 2: Prefix sharing at subagent launch in AgentX. For each subagent launch, we measure the longest prefix sharing among concurrent subagents in the same session.

Subagent fanout creates concurrent demand for shared prefixes.
To decompose complex tasks and explore specialized subtasks in parallel, systems
such as Claude Code delegate work to subagents [7, 34].
Forks inherit the parent context by construction, while subagents that start fresh context
begin with the same tool schemas, agent and environment instructions, project
rules, and preloaded skills before diverging at their delegated
tasks [7, 2].
Subagents form a substantial traffic in the AgentX trace, accounting for 42.5%
of all requests. We quantify the prefix sharing among overlapping subagents by comparing their
first request: the median shared prefix is 30.8K tokens, covering 92.5% of the launch prompt
(Figure 2). Because subagent requests append only 1.5K
new tokens at the median, the shared prefix remains substantial in the following turns.
SMetric reports that one-third of prefix reuse happens across sessions in production
traces, and identifies forked multi-session workflows as an important
source [46]. Concurrent subagents therefore make cross-request prefix sharing structural,
and an efficient KVCache system should remove the resulting redundancy in both
storage and transfer.

#### 2.3 KVCache Movement Cost

(a) TraceLab.

(b) AgentX.

Figure 3: Prefill computation versus prefix KVCache loading time for GLM-5.3 on eight B200 GPUs with DP attention and EP. Computation is measured over 8 requests per shape and loading assumes one PCIe link at 50 GB/s. The 150 ms floor is consistent with CPU submission overhead for short prefills.

In this subsection, we demonstrate three key structural inefficiencies in existing KVCache systems:

Requests are loading-bound over a single link. As agentic workloads are naturally long-context and highly concurrent, the KVCache footprint quickly exceeds GPU memory capacity, and the pages that do not fit must be fetched from host memory or storage over PCIe [49]. Figure 3 compares the two costs directly: loading the prefix over one PCIe link at 50GB/s takes longer than computation in 33.7% of TraceLab requests and 21.1% of AgentX requests on B200. Layer-wise KVCache transfer stalls forward computation because attention computations require the prefix cache to be resident. This figure is also optimistic: in serving deployment we observe bandwidth contention over the PCIe link that further exaggerates the loading-bound share [10, 55].

(a) Cache hit rate with delay.

(b) Load per second.

Figure 4: KVCache reuse and loading under SGLang HiCache with 160 concurrent
TraceLab sessions.

KVCache loading is bursty and imbalanced.
A prefix must be fully resident in GPU memory before the first chunked prefill can start, so a cache miss converts into a single large transfer. Cache misses are closely related to inter-turn delay. Figure 4 shows the GPU cache hit rate against inter-turn delay: 79% of turns arrive within 10 seconds of the previous turn, and GPU memory already holds 87% of their reused prefix, while the remaining turns hit only 33%. Under data-parallel deployment, those bursts are also unevenly distributed: a rank that misses saturates its own PCIe link while ranks that hit leave their links idle. Figure 4 demonstrates the resulting imbalance across ranks: across the replay, the busiest rank loads 5.4x the average traffic each second. Because the ranks advance in lockstep at every layer, the instance stalls on the slowest rank, wasting GPU cycles. The gap between maximum and mean motivates pooling PCIe bandwidth for KVCache across ranks, which shortens the loading critical path by up to 5.4x.

Cache affinity taxes request scheduling.
Migrating an agent session across data-parallel ranks breaks its cache affinity and incurs loading or recomputation and cache duplication, so schedulers migrate sparingly [46, 35]. The reason lies in the KVCache sharing mechanism: existing systems keep each data-parallel rank’s GPU cache private and share only through host memory or external storage, tiers an order of magnitude slower than the accelerator network. Migration therefore converts a GPU cache hit into a host or storage load, and that extra loading time compromises the queueing latency reduction. The same mechanism also delays publication: machine-driven tool calls finish within seconds, so a prefix published asynchronously through a slow tier is not reliably visible to peer ranks before the next turn arrives, and migration forces an expensive recomputation.

### 3 Design

Figure 5: CoKV Architecture. (a) The controller selects idle worker 1 to execute session AA’s
request, and the worker matches its prefix in the global page directory.
(b) Each page owner loads the cached prefix pages it owns, denoted
by AiA_{i}, into its local GPU memory.
(c) The owners push these pages into worker 1’s GPU compute buffer,
where they are gathered for attention.
(d) Worker 1 reuses the cached prefix to run prefill on the appended
tokens δ​A A, producing new KV.
(e) Each owner pulls the newly computed pages assigned to it,
denoted by δ​Ai A_{i}, back into its page store.

#### 3.1 Overview

In this paper, we propose CoKV, which jointly manages the KVCache across data-parallel (DP)
ranks to make cached prefix transfers to any rank equally low-cost, enabling the scheduler to place each request based on compute load without cache-affinity constraints. Our design follows the following three principles:

Pool bandwidth across KVCache transfer paths. Moving a prefix should use all ranks’ PCIe links and storage devices to utilize aggregate transfer bandwidth. With rank-private caches, a cache miss requires one large transfer over the dedicated PCIe link while other ranks leave their links idle. Because DP ranks advance through every MoE layer in lockstep, the cache miss becomes the straggler that delays the whole instance (§2.3). We instead assign each KV page to an owner using a deterministic hash, which spreads each prefix’s pages approximately evenly across ranks. Moving a prefix then involves per-owner loads over their respective PCIe links in parallel, followed by forwarding the loaded pages to the executor over the GPU scale-up interconnect (e.g., NVLink).

Deduplicate KVCache storage across DP ranks. To keep as much KVCache as possible in the fast memory tiers (e.g., GPU and host memory), each KV page should be stored once and redistributed on demand.
Rank-private caches store duplicate copies of prefixes shared by subagents, and when a session moves between ranks, both the previous and new DP ranks may retain its prefix, reducing the effective KVCache capacity.
In CoKV, each page has a single copy at its owner, eliminating redundant storage across DP ranks while making the page available to any executor on demand. Our layer-wise redistribution pipeline uses the GPU scale-up interconnect to overlap transfers with computation and reduce temporary GPU memory usage (§3.3).

Decouple request scheduling from KVCache affinity. To let the scheduler assign each request to the least-loaded DP rank without cache-affinity constraints, each request should find the same cached prefix and restore it efficiently on any DP rank. With rank-private caches, a prefix asynchronously published through shared storage can turn a cache hit into a miss or a remote storage read when the next turn runs on another rank, greatly degrading performance. We instead synchronously update a global page directory so every DP rank discovers the same cached prefix (§3.2). The cooperative owners then push the pages in parallel and on demand into the executor’s GPU memory. Therefore, the controller can route requests by compute load alone (§3.4).

Figure 5 shows the workflow. For a request from session A: (a) the controller takes it from the shared request queue, estimates its prefill cost, and dispatches it to the least-loaded rank. (b) Each rank ii stages AiA_{i}, the pages of A’s cached prefix that it owns, in its GPU memory and (c) pushes them into the executor’s compute buffer. (d) The executor runs the incremental prefill on δ​A A and signals the owners, and (e) each owner pulls the newly computed pages it owns into its page store. Steps (b)–(e) proceed layer by layer, so data movement overlaps with computation. §3.2 describes the page directory and owner-local multi-tier storage, §3.3 the per-layer pipeline, and §3.4 the load-aware request scheduling.

#### 3.2 Global Page Directory and Page Store

Radix Tree Basics:
In LLM serving, the radix tree [60] is a widely used data structure for prefix cache management. Each node represents a maximal sequence of pages that is matched as a unit. Upon a new request, the scheduler walks the tree from the root, splitting a node where the request’s tokens diverge inside it. It pins every node along the matched path for the duration of the request, and inserts a new node for the newly computed pages. Cache replacement is tree-structure aware as well: eviction proceeds from the leaves, typically under an LRU policy.

Limitations of Rank-Local Prefix Caching: However, existing radix tree implementations couple prefix existence with local storage availability, making data parallelism inefficient. First, a request can run only where its prefix is materialized, so concurrent subagents placed on different ranks populate duplicate copies of the shared prefix, wasting effective cache capacity. Second, ranks publish their prefix caches asynchronously through shared storage, so a peer either fails to discover a prefix in time or reads it back over a slow tier. The cost of serving a request is therefore non-uniform across ranks, forcing
the scheduler to trade cache affinity against load balance [46, 56].

CoKV approach: We decouple prefix lookup from page storage. Every DP rank builds a replica of the global page directory, which records the prefixes the instance has cached and serves every prefix match locally. A deterministic hash assigns each page in the directory to one rank as its owner, which manages that page across its GPU, host, and storage tiers. A rank therefore holds the full radix tree but physically backs only the pages it owns in its page store, and a page’s location across tiers is transparent to the directory. This decoupling has three benefits: every page is stored once at its owner, every rank resolves the same longest cached prefix, and transferring a prefix pools the bandwidth of every rank’s link since its pages are spread over the owners.

Cache replacement and directory synchronization. Each page store locally applies standard policies (e.g., LRU) for page migration: it promotes the pages the current batch needs and demotes cold ones. Node recency is consistent across the instance, but eviction is local to each owner. Therefore, an owner can evict pages inside a non-leaf node, breaking the prefix contiguity that a single-device radix tree assumes. CoKV then removes the subtree under that node, causing a cascade eviction. This is uncommon in practice, as random hash and instance-wide recency bring owners to similar eviction states. Because ADD and REMOVE of tree nodes change the directory, ranks exchange their updates before each scheduler step and apply them in a deterministic order, keeping every replica consistent. The exchange carries only page identifiers, so its latency is small and can be overlapped with the previous batch’s computation.

#### 3.3 Layer-wise KV Transfer Pipelining

Figure 6: Layer-wise KV Transfer Pipelining.
The executor alternates between two GPU compute buffers across layers.
In steady state, while the executor computes layer kk in one buffer, page owners concurrently push cached prefix KV for layer k+1k{+}1 into the prefix region of the other buffer and pull layer k−1k{-}1’s newly computed KV from its output region.
These transfers overlap because they access separate prefix and newly computed KV regions. PkP_{k} marks the completion of all owners’ prefix pushes, CkC_{k} marks the availability of newly computed KV at the executor, and WkW_{k} marks the completion of all owners’ pulls. Attention for layer kk waits for both PkP_{k} and Wk−2W_{k-2}, ensuring that its prefix is ready and the previous results have been retrieved before the buffer is reused. The bottom two timelines show page swaps within each owner’s local KV pool: host-to-device promotion overlaps device-to-host demotion, with demotion running one layer ahead to free each GPU slot before reuse.

A request can run on any DP rank, so its executor caches only a fraction of its matched prefix (§3.2). Attention requires the entire prefix, but it consumes only one layer’s KVCache at a time. Motivated by the layer-wise parameter gathering in PyTorch FSDP [59], CoKV assembles each layer’s prefix in a temporary GPU buffer on the executor. Each page’s persistent copy stays in its owner’s page store. Next, we describe how to overlap KV transfers with computation using double buffering at the executor and per-layer page swaps at each owner.

Double-buffered execution.
Each rank allocates two GPU compute buffers, each sized for one layer’s KV.
For LL layers of equal KV size, the two buffers occupy 2/L2/L of the KV
memory required to hold the same tokens across all layers.
Figure 6 shows how the executor alternates between the
buffers. Once all owners have pushed their share of layer kk’s prefix
(PkP_{k}), the executor can read it from one buffer. While it computes layer
kk, the owners fill the other buffer with the prefix for layer k+1k{+}1,
using NVLink for remote pages. As soon as attention produces KV for the
appended tokens (CkC_{k}), each owner pulls its share into its page store.
These pulls can overlap the pushes for layer k+2k{+}2 into the prefix region
of the same buffer. Attention on layer k+2k{+}2 waits for both its prefix to
arrive (Pk+2P_{k+2}) and the last owner to finish reading layer kk’s new KV
(WkW_{k}) before it overwrites that KV.

Page swaps.
In steady state, an owner’s GPU KV pool is typically full. To promote a page from host memory, the owner pairs it with a cold page selected for demotion to host memory and reuses the cold page’s GPU slot. The owner pipelines this swap across layers, moving each layer of the cold page out before loading the corresponding layer of the incoming page. While it copies layer kk of the incoming page from host to GPU, it copies layer k+1k{+}1 of the outgoing page from GPU to host, preparing space for the next layer. This frees each layer’s slot before reuse and lets both directions of the PCIe link transfer data concurrently.

#### 3.4 Load-Directed Request Scheduling

In CoKV, every DP rank can reuse the same cached prefix and fetch
its pages from the same owners. For a given prefix hit, request rr
therefore adds the same estimated attention time TrT_{r} on any rank.
Let LwL_{w} denote the estimated attention time remaining on rank ww.
Minimizing Lw+TrL_{w}+T_{r} amounts to choosing the rank with the smallest
LwL_{w}. Placement is stateless across turns: The controller independently selects an executor for each request in a session based on outstanding computation, without cache-affinity constraints or dependence on where previous turns ran.

Estimating load at dispatch.
The controller predicts the reusable prefix of request rr by matching
its session context against a lightweight history of page hashes from prior
dispatches. The longest matching prefix provides an estimate of the tokens
whose KVCache can be reused, which the worker verifies against the global
page directory at admission. For a prompt of nn tokens with a predicted
prefix hit of pp tokens, an offline-calibrated cost model estimates the
attention time TrT_{r} from the prefix length pp and the remaining
n−pn-p tokens to prefill. Both lengths affect the estimate because the
new tokens attend to the cached prefix as well as preceding new tokens.
We calibrate the model using attention latencies profiled across combinations
of prefix and appended-token lengths on the target configuration.
The controller dispatches rr to the rank ww with the least outstanding
attention work and adds TrT_{r} to LwL_{w} before placing the next request,
so subsequent dispatch decisions account for the newly assigned work.

Worker feedback and redispatch.
Dispatch history can overestimate prefix reuse because a dispatched request may not yet have produced its KVCache. For example, when two subagents issue requests with a shared prefix, the controller may predict that the second request can reuse the first request’s prefix even though the first is still computing it. At admission, the worker matches the request against the global page directory to determine the prefix actually available for reuse. If this match is shorter than predicted, the request requires more tokens to prefill, increasing its execution time and delaying requests queued behind it.

The worker periodically reports the estimated attention time remaining across its queued and in-flight prefills. The controller adds its estimate for unacknowledged requests to the worker’s reported remaining work. If the admission estimate for a request exceeds its dispatch estimate by more than BB, the per-rank attention budget for one prefill step, the worker flags its queue for rebalancing.
Upon receiving the rebalance request, while the admitted request stays on its executor, the worker releases eligible requests from the tail of its request queue while retaining at least BB of outstanding work. The controller refreshes the worker’s load and redispatches the released requests in their original order. Their cached pages remain with their owners.

#### 3.5 Extensions

This section discusses how CoKV fits into the broader serving stack beyond a single instance. We view the integration as a transfer scheduling change with existing storage and transfer interfaces intact.

External storage.
CoKV’s design spans GPU memory, host memory, and local storage
(Figure 5) and extends naturally to
external KVCache storage. External storage manages KVCache in
individually addressable blocks keyed by prefix hash [39, 49].
Each CoKV owner can write back and restore the pages it owns through
the same interface. To restore a prefix, the owners read their respective
pages in parallel over the available NICs and forward them to the executor
over NVLink. When concurrent requests need the same page, its owner can
fetch it once and redistribute it to the requesting executors within
the instance.

Multi-instance memory pooling.
Instances can pool host memory by exposing each owner’s page store to
peer instances, allowing cached pages to be reused across instance
boundaries. A cluster-wide directory [23] can identify
an instance holding a cached prefix. Within that instance, the ownership
hash identifies the DP rank responsible for each page, allowing the
requesting instance to locate the owners and fetch their pages directly
over RDMA in parallel. Since the prefix’s pages are distributed across
owners, these transfers can use multiple NICs and network links where
available, aggregating bandwidth to accelerate prefix retrieval.

Consider the PD disaggregation deployment with data parallelism. CoKV turns the KVCache Prefill-Decode KVCache transfer into an all-to-all primitive. Different from the unicast pattern in the existing system, each decode rank gathers its assigned pages from the prefill owners in parallel. Therefore, the transfer uses multiple NICs and network links and can achieve higher bandwidth. The transfer can reuse the existing library’s interface for memory registration and batched RDMA transfers [39, 36].

### 4 Implementation

We implement CoKV in SGLang [60] with 3,700 lines of Python and 340 lines of CUDA C++. We replace SGLang HiCache [49] with a distributed cache and add a CUDA kernel to move KV pages between peer GPUs. We also extend SGLang’s scheduler to use estimated attention time for request dispatch and prefill token admission.

Distributed prefix cache.
SGLang’s UnifiedRadixCache couples each logical prefix with the physical KV page slots. Our GlobalRadixCache implements the same BasePrefixCache interface. Each rank matches prefixes in a replicated directory and uses its local OwnerCache to map owned pages to slots in SGLang HiCache’s KVpool. At batch boundaries, ranks exchange page availability updates, prefix node IDs, and suffix tokens through PyTorch gloo all-gather and apply the updates in a consistent rank order. Integration with HiCache’s storage tier remains future work.

Layer-wise KV transfer.
Each DP rank allocates a buffer in PyTorch symmetric memory containing two alternating single-layer KV staging slots and a set of 32-bit signal fields. Peer GPUs access this buffer through CUDA IPC to transfer KV pages and signal completion. Page owners use one warp per page to push cached KV to the executor and pull newly computed KV back. The executor waits for these signals before consuming a prefix or reusing a staging slot. Across batches, a stream wait protects physical slots until compute and writeback complete, so SGLang’s overlap scheduler can prepare the next batch while the current batch runs.

Request scheduling.
We add a lightweight radix tree to SGLang’s DataParallelController to estimate prefill cost at dispatch. At admission, the rank matches the actual prefix in its directory. In addition to SGLang’s token admission policies, we use binary search to select the largest chunk whose estimated attention cost fits the budget. Each rank reports its remaining attention cost and latest dispatch sequence number, allowing the controller to update the real-time load. The rank also uses this report to trigger redispatch when the controller substantially underestimates a request’s prefill cost.

AI Usage Disclosure: We used AI tools to assist with implementation. All code was designed, reviewed, and verified by the authors. The text was drafted by the authors and polished with AI assistance.

### 5 Evaluation

Our evaluation answers the following questions:

1. 
How does CoKV improve over baseline systems on agentic coding workloads (§5.1 and §5.2).

2. 
How does CoKV improve the transfer bandwidth and reduce compute slowdown (§5.3).

3. 
How does CoKV reduce the KVCache footprint and host traffic (§5.4).

4. 
What is the coordination overhead from CoKV (§5.5).

Testbed setup: We evaluate our system and the baselines on two platforms. The B200 node has eight B200 GPUs, two 56-core Intel Xeon Platinum 8570 CPUs, and 2 TiB of DDR5 memory. The H200 node has eight NVIDIA H200 GPUs, two 64-core AMD EPYC 9534 CPUs, and 1.5 TiB of DDR5 memory. NVLink connects the GPUs within each node, providing up to 900 GB/s for B200 and 450 GB/s for H200 per GPU unidirection bandwidth. On both nodes, each GPU connects to its host CPU over a PCIe 5.0 ××16 link with a theoretical peak bandwidth of approximately 64 GB/s in each direction.

Measurement methodology: We replay multi-turn coding-agent sessions from TraceLab [64] and AgentX [42]. For each turn, the client reconstructs the prompt from the trace. TraceLab reproduces the recorded input length, while AgentX reconstructs shared prefixes across turns and subagents. We deploy a single prefill instance, and the client emulates decode at 100 tokens/s. Before issuing the next turn, the client also waits for the trace-derived tool-call and idle time. AgentX preserves subagent launches and joins, allowing sibling subagents to run concurrently and parents to wait for their children. Its default replay we cap idle time between consecutive turns at 240 seconds.

Baselines:
We compare CoKV with two KVCache designs in SGLang [60]. Upstream SGLang HiCache [49] gives each rank private GPU and host caches and uses a write-back policy from GPU to host. Because LMCache does not natively support the SGLang data-parallel configuration used in our experiments, we emulate its MP Mode [30] in SGLang. In this configuration, each rank has a private GPU cache and writes through to a host cache shared by all ranks. All three systems overlap layer-wise KVCache loading with forward computation.

We evaluate two request scheduling policies. Sticky routing sends all turns of a session to the same rank. Load-balanced routing dispatches each request to the least loaded rank (§3.4). We use both policies for CoKV and emulated LMCache. For HiCache, we use only sticky routing because the limited storage bandwidth on our testbed can delay prefix writes to shared storage, leading to expensive recomputation.

Model and serving configuration: We serve GLM-5.3 753B [18, 57] prefill with eight-way data-parallel attention and eight-way expert parallelism on both platforms. We use BF16 as the default model dtype, blockwise FP8 for quantized dense and shared-expert weights, and MXFP4 for routed-expert weights. B200 runs the routed experts with DeepGEMM MegaMoE (W4A4), while H200 uses FlashInfer [54] Humming (W4A8) with DeepEP [58] dispatch. Both platforms use FlashMLA for sparse prefill. We use FP8 E4M3 for the KVCache and match cache capacities across systems on each platform. Each B200 rank caches approximately 1 M tokens in GPU memory and 1.95 M in host memory. On H200, the corresponding capacities are 0.58 M and 1.56 M tokens per rank.

#### 5.1 End-to-end Performance

Figure 7: Prefill throughput and p95 TTFT comparison with scaling the number of concurrent agent sessions. Top row: aggregate throughput (requests/s). Bottom row: 95th-percentile TTFT (s).

Figure 7 compares request throughput and p95 TTFT as we increase the number of concurrent agent sessions.

Cache management under sticky routing.
At low load, HiCache Sticky achieves slightly lower TTFT than Cooperative Sticky because it serves GPU cache hits locally, while Cooperative gathers each layer’s remote prefix pages over NVLink. As concurrency increases, both HiCache and LMCache keep HBM private to each rank, so a busy rank can evict pages even when other ranks have spare capacity. HiCache must finish write-back to host memory before starting the next forward and restores each prefix over a single PCIe link. LMCache also reads and writes through pages to the shared host tier using the executor’s PCIe link. In contrast, Cooperative Sticky spreads pages across ranks, leading to more balanced storage and concurrent KVCache transfer. At 192 TraceLab sessions on B200, Cooperative Sticky reduces p95 TTFT by 45.1% over HiCache Sticky and 62.5% over LMCache sticky. Cooperative Sticky also achieves 13.12 requests/s, improving throughput by 21% and 31%, respectively.

Effect of load balancing.
Load balancing consistently improves Cooperative’s throughput and tail
latency. At 192 concurrent TraceLab sessions on B200, Cooperative
Load-balanced improves throughput by 16.5% and reduces p95 TTFT by
72% over Cooperative Sticky. Routing each request to the least-loaded
DP rank reduces idle GPU cycles and greatly cuts the queueing time. Load balancing also reduces LMCache’s queueing time at moderate
concurrency. However, when successive turns run on different ranks, the
new executor can miss on prefix pages still cached in the previous
rank’s GPU memory. Restoring those pages increases host traffic and leaves
duplicate copies in GPU memory, reducing effective cache capacity. Across
completed requests, the fraction of input tokens restored from host
memory rises from 34.9% with sticky routing to 89.8% with load
balancing. At high concurrency, less KVCache capacity also leads to
recomputation. As a result, load balancing improves LMCache’s throughput
by only 6.3% at 192 sessions.

Scaling across workloads.
TraceLab’s short inter-turn gaps keep the GPUs busy and has more reuse of recently cached prefixes. On B200, Cooperative Load-balanced reaches its peak throughput of 15.3 requests/s at 192 sessions. Increasing concurrency to further leads to no throughput gain, while longer queues raise p95 TTFT by more than 3x. AgentX has longer inter-turn delays, so idle sessions contribute to the KV working set between bursts of concurrent subagent requests. On B200, Cooperative Load-balanced keeps p95 TTFT below 3.1 s from 32 through 128 sessions. However, increasing concurrency to 160 puts pressure on Cooperative’s cache: prefix reuse rate falls from 95.0% to 87.3%, and p95 TTFT rises sharply. LMCache Load-balance hits capacity pressure earlier.

On H200, Cooperative and emulated LMCache achieve similar throughput under load-balanced routing. With 48 concurrent TraceLab sessions, Cooperative reduces p95 TTFT by 11% compared with emulated LMCache.

#### 5.2 Performance Gain Breakdown

Figure 8: Performance impact of different optimizations. We replay the TraceLab sessions on the B200 node over the concurrency sweep from §5.1.

Figure 9: Prefill forward and KV transfer latency from the replay with 192 concurrent sessions on B200 node. Each curve reports one sample per prefill forward.

To quantify the benefit of each component, we start with the full Cooperative Load-balance system and disable one additional component at each step.

• 
−- Page Ownership. We assign all KV pages of each
session to a single owner rank. The owner can still serve peers over
NVLink, but restoring a prefix from host memory now uses a single
PCIe link.

• 
−- Peer Transfer. On a local GPU cache miss, the
executor fetches the missing pages from the shared host KV pool,
instead of the peer’s cache. This increases host traffic and can leave duplicate copies in GPU memory.

• 
−- Load Balancing. We switch to sticky routing,
sending all requests from a session to the same rank. Requests can
therefore queue at a busy rank while other ranks are idle.

Figure 8 shows p95 TTFT against achieved throughput as for the four configurations. Assigning each session to a single KVCache owner limits each device and host transfer to one PCIe link. Peak throughput falls by 12.4%, and p95 TTFT at 192 sessions rises by 1.4x. Disabling peer transfer forces the executor to reload pages from host memory even when another GPU holds a copy, reducing peak throughput by a further 16.5%. Switching to sticky routing has a smaller effect on peak throughput, which falls by 4.2%. Its main cost is request queueing delay at busy ranks: at 160 sessions, where both routing policies reach peak throughput, sticky routing increases p95 TTFT by more than 2x. Page ownership and peer transfer thus account for most of the throughput gain, while load balancing makes its largest contribution to tail latency.

#### 5.3 Transfer Bandwidth

| System |
| H200 |
| B200 |
| HiCache |
| ( |
| 42.5, |
| 50.3, |
| 55.4) |
| ( |
| 51.5, |
| 52.3, |
| 62.6) |
| Cooperative |
| ( |
| 231.1, |
| 337.8, |
| 326.0) |
| ( |
| 328.8, |
| 258.9, |
| 294.8) |
| Speedup |
| ( |
| 5.44x, |
| 6.72x, |
| 5.89x) |
| ( |
| 6.38x, |
| 4.95x, |
| 4.72x) |
Table 1: KV transfer bandwidth for one GLM-5.3 request.
Each tuple reports (restore, writeback, swap) bandwidth in GB/s. Swap bandwidth is
transferred bytes divided by the full time to restore and write back equal
payloads.

Table 1 compares HiCache and CoKV on three common page migration primitives for a single GLM-5.3 request. The cache restores prefix pages from host memory when an executor needs them and writes cold pages back to host memory to free GPU space. When the GPU cache is full, it pairs the two operations in a swap, overlapping the writeback of a cold page with the restore of an incoming page that reuses its slot. On B200, both HiCache restore and writeback achieve>50GB/s when measured in isolation. During swap, however, the two directions interfere asymmetrically: with active writeback, D2H sustains 45.7 GB/s, but H2D falls to 22 GB/s. Allocating more SMs for the H2D kernel can increase the bandwidth but slows down D2H [55]. As a result, swap moves 62.6 GB/s across both directions. By distributing page transfers across eight PCIe links, CoKV improves restore bandwidth by 5.445.44–6.386.38x and writeback bandwidth by 4.954.95–6.726.72x across the two platforms. This benefit carries over to swaps, with speedups of 5.895.89x on H200 and 4.724.72x on B200. Two factors limit the linear scaling: First, hashing balances page ownership in expectation, but each prefix’s page placement can deviate from the equal split. Second, CPU kernel launch overhead can delay peer transfers even after the pages are ready.

Figure 9 shows that cooperative transfer reduces both transfer latency and prefill forward latency. With single-link loading, the straggler rank must restore its prefix over one PCIe link. While active, its H2D and D2H kernels occupy SMs that would otherwise be available for prefill computation. Because the ranks execute in lockstep, a slower forward pass on the straggler delays the entire group. By distributing pages across ranks (Figure 4), CoKV uses multiple PCIe links in parallel and shortens the time that transfer kernels compete with prefill. At p95 tail, the longer of the H2D and D2H transfers falls from 750 to 230 ms, and prefill forward latency falls from 860 to 550 ms. With less interference and blocking, the admitted batches with the same estimated attention budget have more consistent forward times, where p95 forward latency is only about 15% higher than the median.

#### 5.4 KVCache Footprint

Figure 10: KVCache footprint during an AgentX subagent replay on the B200 node. Each system line describes the physical KV tokens, including duplicate copies. The distinct KV generated line counts the distinct KV observed in the replay.

To quantify the storage savings from KVCache deduplication, we replayed 163 AgentX subagents with overlapping lifetimes and substantial prefix sharing (§2.2).

Figure 10 shows the physical KV footprint in the whole instance. By the end of the replay, CoKV stores 14.38M tokens, 22.3% fewer than HiCache Sticky and 33.7% fewer than LMCache Load-balance. LMCache write-through pages to the shared host cache for prefix sharing, leading to duplication between GPU and CPU memory. Also, load-balancing requests across ranks populates a new prefix copy without freeing the old cache in the GPU. When relay completes, 4M tokens are resident in both GPU and CPU memory, and another 4M tokens are replicated across GPUs. HiCache uses a write-back policy, but subagents scheduled to different ranks still cache their shared prefix independently. CoKV assigns each page to one owner and eliminates cross-rank duplication, with a footprint close to the distinct KV tokens generated, within 1% of that of a non-inclusive cache.

The crossover between HiCache and Cooperative also originates from prefix reuse. CoKV discovers the shared prefix among subagents and thus pre-fills 47.3% fewer tokens than HiCache for the initial subagent requests. Because each subagent waits for a response before issuing its next turn, faster completions advance the replay and populate the cache faster.

Host-to-device traffic.
Across the replay, CoKV transferred 92.2% less tokens from host memory to GPU than HiCache Sticky. For prefixes shared by concurrent subagents, HiCache fetched distinct page 2.5x on average. While CoKV fetched each page crossed the host-to-device PCIe link only once. Once a page is in its owner’s HBM, the owner can serve it to any other ranks over NVLink without another host read. KVCache deduplication further reduces cache miss rate than HiCache.

#### 5.5 Coordination Overhead

| Function / operation |
| Description |
| CPU (ms) |
| get_next_batch_to_run() |
| 79.31 |
| Default scheduler |
| Batch coordinate and admission |
| 11.62 |
| prepare_forward() |
| Prepare KV for the batch |
| 28.81 |
| Gather requests |
| Exchange selected requests |
| 11.40 |
| Plan and submit |
| Schedule owner transfers |
| 10.23 |
| Reserve pages |
| Reserve owner GPU pages |
| 4.95 |
| Other preparation |
| Update paths and layouts |
| 2.24 |
| synchronize() |
| Publish page availability |
| 37.61 |
| run_batch() |
| 302.86 |
| model.forward() |
| Submit model operators |
| 268.30 |
| KV pipeline |
| Cooperative signals per-layer |
| 32.09 |
Table 2: Mean CPU time during a 192-session TraceLab replay on eight B200 GPUs. Bold values indicate time spent in CoKV’s cooperative KVCache operations. We use a CUDA command buffer 4x the default size to reduce CPU stalls while the host waits for space in the command queue.

CPU synchronization overhead.
CoKV adds additional CPU works that can overlap the previous batch’s GPU execution. Table 2 shows that each rank spends 37.61 ms synchronizing the global page directory and 28.81 ms preparing KV transfer schedules per scheduler step. Synchronizing at radix-node granularity keeps the update small. In our replay, we typically have O(10K) radix nodes averaging 30 pages per node. Most synchronization time was spent in the gloo all-gather. Also, our double-buffer execution introduces per-layer signals that take 32.09 ms. The scheduler can immediately start preparing the next batch while the GPU can continue executing kernels already submitted for the current batch [63]. Megakernels such as MegaMoE, which we use in our evaluation, give the scheduler more room for this overlap by combining several GPU operations into one host launch. In total, our scheduler takes 382 ms to prepare the batch, and the GPU’s median execution time is 481 ms.

Figure 11: Impact of NVLink traffic on prefill computation latency. The push kernel transfers KVCache over NVLink, aligned with the configuration in §5.1.

NVLink transfer interference.
To restore a prefix on a rank, each page owner pushes its share of the KVCache to that rank. These transfers consume SM resources and NVLink bandwidth and can slow the forward computation. Figure 11 isolates this effect by running one prefill request per GPU and varying the number of tokens each GPU pushes to its peers. With a 128K-token prefix per request, the peer transfers run at 150 GB/s and complete in 57 ms, limiting the duration of interference. The transfers increase forward-pass latency by 12.4% for a 2K-token prefill and 6.0% for a 4K-token prefill. Increasing the size to 384K tokens increases the corresponding slowdowns to 39.9% and 18.5%.

### 6 Related Work

Ownership under tensor and context parallelism.
Recent systems also assign distributed ownership to KV pages. UlaCache [62] introduces a unified logical address space for sparse-attention serving, decoupling page identity from physical residence across GPU and host pools. SGLang HiCache [21] shards KV pages across a context-parallel group, assigning each logical page a single owner rank and all-gathering owned pages per layer during execution. We share the page-ownership idea, but differ in two important ways. First, we target data-parallel attention, the setting widely deployed for throughput-efficient MoE serving [48, 15, 65, 18]. Under TP and CP, every rank in a group serves the same request, so the owner follows from the page index and demand is identical across ranks by construction. Under data-parallel attention neither holds: ranks serve different requests, and no rank observes global demand. Our system therefore coordinates the prefix directory updates and balances page storage among dp-ranks that serve different requests. Second, we characterize intra-session sub-agent fan-out in real coding-agent workloads as the source of cross-rank demand, and quantify the benefit as a reduction in both the volume and the cross-rank imbalance of inbound and outbound device traffic.

Agent-aware KVCache management:
Agentic execution has motivated serving systems that use agent semantics, such as workflow structure and tool-call state, to schedule requests and manage the KVCache. Parrot [28] and Agentix [31] schedule LLM requests at program granularity and route each program’s calls to the engine holding its cache. KVFlow [38] orders eviction and prefetching by a workflow’s step graph. InferCept [1], Continuum [26] and ThunderAgent [22] decide whether a program’s cache is retained, swapped out, or released across tool calls. Our system complements these policies by allowing a request to run on any data-parallel rank within a serving instance and efficiently reuse a prefix produced on another rank.

Topology-aware KVCache transfer:
Recent systems speed up KVCache movement by exploiting heterogeneous links in a GPU cluster. Within a server, MMA [45] expands the single-link limit by relaying host-to-device copies through peer GPUs over NVLink. Across PD instances, DualPath [48] adds a loading path through the largely idle storage NICs of decode instances, which forward KVCache to prefill instances over the compute network. Mooncake Transfer Engine [39] and its successor TENT [41] slice each transfer across multiple links chosen by locality; TENT further sprays each slice across paths according to live load [41, 61]. But all of them optimize individual transfers, without deduplicating prefixes shared across concurrent requests. Our system instead assigns each KVCache page a single owner among an instance’s ranks, so a shared prefix is loaded once, balanced over the ranks’ aggregated PCIe links, and redistributed over NVLink.

KVCache sharing and pooling
KVCache Pooling systems decouple where a request runs from where its KVCache resides. Harvest [19] opportunistically caches evicted KVCache in the spare memory of an NVLink-connected peer GPU, and TokenLake [47] pools GPU memory across instances, placing cache segments by hash. Mooncake [39, 4] and Evolving Infra [23] pool the host memory of prefill and decode instances and fetch KVCache over RDMA. LMCache [30] offloads KVCache to host, disk, and remote tiers, and its multi-process mode [17] serves all data-parallel ranks of a node from one KVCache service. SGLang HiCache [50, 49] speeds up loading with a page-first layout and cache-aware scheduling, but each rank keeps private device and host caches and shares only through storage. For data-parallel ranks, none of them pools the links that load the cache: host-resident KVCache enters each GPU over that GPU’s own NIC or PCIe link. Our system assigns every KVCache page to a data-parallel rank by hash across the tiers, so a prefix loads over all ranks’ links in parallel and the owning ranks relay it to the requesting rank over NVLink.

Load balancing and cache-aware scheduling:
The tension between prefix cache reuse and request load balancing has spurred various schedulers to decide between load imbalance and recomputation. Preble [43] and DualMap [56] decide per request whether to follow the cached prefix or to recompute it on a less loaded instance. SMetric [46] treats the agent session as the scheduling unit, with migration only when the TTFT SLO is at risk. These are cluster-level schedulers that balance load across independent instances. Recent work recognizes that data-parallel attention ranks sharing expert-parallel layers must also be balanced [9, 11, 48, 15], because they advance in lock-step. BalanceRoute [9] balances decode ranks by request KVCache footprint. And DualPath [48] balances attention time across prefill ranks, but relies on remote storage for every cache hit. Our system tackles this tension within a single engine: coordinated ownership makes a cached prefix reachable from any rank at low cost, so the scheduler can balance compute without recomputing prefixes. Each engine therefore serves more requests within the same latency target, which raises the capacity of the broader serving system.

KVCache-efficient attention architectures:
The KVCache cost of agentic serving has spurred two model-native remedies: local attention with constant-size state, and KVCache compression for global attention. Sliding-window attention [8, 37] keeps only a fixed window of tokens, and linear attention [53, 52, 13] keeps a constant-size recurrent state. Compression instead shrinks each cached token: MLA stores a low-rank latent [14], DeepSeek-V4 folds 4 or 128 consecutive tokens into one entry [51], and V4.1-Flash, with cross-layer reuse [44], reaches 890 bytes per token in HBM while keeping its persistent prefix cache on SSD or in host memory [16]. These designs confirm the KVCache as a first-order cost of agentic serving, but neither remedy is free. Chunked compression costs accuracy: on DeepSeek-V4, retrieval accuracy swings by up to 40 points with a token’s position relative to the compression stride [66]. Local attention alone sacrifices long-context recall [27, 24], so models interleave global attention layers with local attentions [40, 25, 12]: Muse Spark Open keeps 16 of its 62 layers global and accumulates 32KB of KVCache per token [12, 32, 33]. Our system is orthogonal to the attention architecture: it reduces the cost of the global-attention KVCache and benefits a wide spectrum of architectures, loosening the constraint that serving cost places on model design.

### 7 Conclusion

This paper presents CoKV, a cooperative KVCache system for multi-agent serving. It combines two techniques: decoupling prefix lookup from physical page storage to enable parallel loading and storage deduplication, and pipelining KV transfers across layers to overlap data movement with computation while reducing memory usage. Together, these techniques enable request scheduling based on computational load without cache-affinity constraints. Evaluated on NVIDIA B200 and H200 GPUs with real coding-agent traces, CoKV achieves up to 37% higher prefill throughput and 5x lower p95 TTFT than SGLang HiCache and emulated LMCache.
We envision integrating these techniques into a broader range of KVCache management systems.
