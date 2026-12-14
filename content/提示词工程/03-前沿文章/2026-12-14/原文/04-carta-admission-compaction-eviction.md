# 原文存档｜CARTA: Coordinating Session Admission, Context Compaction, and Cache Eviction for Memory-Constrained LLM Agent Serving

> 来源：arXiv 2612.14381（cs.DC）　｜　日期：2026-12-09（arXiv 提交）
> 作者：Yanhang Shi、Jian Li（Stony Brook University）、Yong Liu（New York University）
> 原文链接：https://arxiv.org/abs/2612.14381
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照；参考文献与附录已截去。

---

## Abstract

Batch agent workloads run concurrent multi-step sessions on a shared serving engine, overlapping tool execution with model inference. The growing prefix caches limit concurrency under a fixed GPU memory budget: admitting too many sessions can trigger repeated cache eviction followed by context recomputation, leading to throughput collapse. Context compaction reduces per-session memory footprints to enable higher concurrency, but the modified contexts may no longer match cached prefixes, triggering KV state recomputation. We present CARTA, which leverages anticipated context reductions to guide session admission and cache eviction decisions ahead of actual context compaction. The harness generates a compaction plan for each idle session by selectively masking older tool results, weighing the cumulative token savings across future requests against the expected cost of recovering the masked results. Admission control dynamically adjusts the concurrency cap based on the projected post-compaction memory footprints of idle sessions. The eviction policy selects idle sessions by weighing the immediate memory reclaimed through eviction and the sustained memory savings from compaction against the expected re-prefill cost. The engine applies a compaction plan at prefix lookup only if it preserves all reusable cached tokens.
We implement CARTA on vLLM. In memory-constrained SWE-bench replays, CARTA improves mean request throughput by 14–32% over Concur, an adaptive admission controller for agent serving.
In a separate model-in-the-loop study of 106 continuations from 49 SWE-bench Verified tasks, CARTA reduces cumulative context tokens by 36% while incurring only a marginal decrease in the continuation resolution rate (71.7% versus 72.6% without compaction).

## 1 Introduction

Batch agent workloads run many tool-using sessions on a shared, self-hosted serving engine. Such workloads arise in benchmark evaluation, synthetic data generation, and reinforcement learning [7, 48, 64]. Each session alternates between model inference and tool execution: the model calls a tool, such as a shell command or a test run, and the tool’s result joins the context for its next step [59, 50]. Serving these sessions concurrently allows the GPU to process inference requests from active sessions while idle sessions wait for tool results, improving the aggregate throughput.

As a session progresses, its prompt grows with successive model responses and tool results. Prefix caching lets later requests of the same session reuse the state computed for earlier context [26, 67]. Ideally, an idle session’s state should remain resident in GPU memory for reuse when its next request arrives. The combined footprint of active and idle sessions therefore grows with both the number of concurrent sessions and the history each session accumulates.

Memory-bound vs. Compute-bound Admission. Session admission controls the total number of live sessions, both active and idle. Memory-bound admission stops admitting new sessions when the caches of concurrent sessions fill up the GPU memory. Idle sessions residing in GPU memory limit the number of requests that can be processed concurrently. To achieve high GPU utilization, compute-bound admission continues to admit new sessions while evicting idle sessions out of the context cache. However, an evicted idle session is forced to recompute its context when it reactivates.
This extra re-prefill work competes for GPU with the other active sessions. It can delay their execution and prolong their memory occupancy, increasing pressure on the remaining caches. This vicious eviction-recomputation cycle leads to throughput collapse [7, 62, 20, 37].

Admission and Eviction with Context Compaction. To mitigate context growth over increasingly long sequences of tool invocations, agent harnesses already employ context compaction techniques that mask, discard, or summarize earlier tool outputs [59, 31, 3, 50].
Context compaction can be applied to both active and idle sessions.
We prepare compaction plans while sessions are idle and apply them to returning requests only when the reusable cached prefix ends at or before the first edit.
With compaction in the loop, admission control makes decisions based not only on the current memory footprint of live sessions but also on the additional memory that can potentially be reclaimed through compaction. Meanwhile, memory savings come at the cost of additional computation for re-prefill and potential tool re-execution. For summarization-based compaction, the KV states of the summarized context must be computed from scratch. For masking-based compaction, the context after the first masked token may need to be recomputed. Furthermore, if a previously discarded tool output is needed in subsequent reasoning steps, the system may have to re-execute the tool to recover it. Ideally, the system should prioritize evicting and compacting sessions that offer greater memory savings, while incurring lower expected computational costs for re-prefill and tool output recovery. Due to multi-turn nature of agent workloads, the trade-offs between memory savings and computational overhead must be evaluated in terms of both their immediate and long-term impacts on system performance.

Recent work has addressed individual aspects of these trade-offs. ReCAP and ReFold consider prefix reuse when reducing context [58, 51], while Contexture uses runtime cache residency to decide when to remove context [19]. Aggron schedules summarization during queue stalls [47], and Tangram accounts for compressed physical KV footprints when scheduling [25].
A comprehensive treatment remains lacking.
We therefore ask:

How can we coordinate context compaction, session admission, and cache eviction to sustain high throughput under a fixed GPU memory budget?

Figure 1: CARTA’s planned context reductions guide admission and eviction before any context is rewritten. (a) Without compaction, S2 rebuilds its full context and S4 waits. (b) Admission counts S2 at its planned compacted size and admits S4. Eviction releases S2’s resident cache, and the engine applies its plan at a later prefix lookup so S2 rebuilds a smaller context.

Key Insight: use planned compaction to guide admission and eviction. An evicted session does not have to retain its entire context history for reconstruction upon reactivation. The harness can identify older tool results to be replaced with fixed placeholders and calculate the reduction in the existing history before rewriting it. Admission estimates sustainable concurrency by anticipating these planned reductions. Eviction can weigh immediate memory release and subsequent compaction savings against the cost of rebuilding the cache (Figure 1). The engine applies the compaction plan only if the reusable cached prefix ends at or before the first edit, ensuring that compaction does not invalid any reusable cached tokens.

Challenges.
First, the harness selects tool results to mask when a session is evicted, but the engine recomputation cost is determined by the cache state when the session reactivates. They must coordinate the rewrite and maintain a consistent history for subsequent requests (Challenge 1).
Second, removing tool results can create additional work. An agent may need another tool call and another inference request to recover a masked but important tool result. Selecting results therefore requires weighing savings over subsequent requests against the expected cost of recovering the information (Challenge 2).
Third, the anticipated memory savings from compacting an idle session may not be fully realized if an active session shares the context targeted for compaction. Overestimating the savings can recreate the eviction-recomputation cycle, while ignoring them can unnecessarily limit session concurrency. Admission and eviction must account for when reductions can take effect and how sessions continue to grow (Challenge 3). Section 2 elaborates on these challenges.

Our Approach:
We present CARTA, a serving system that implements this coordination across the agent harness and inference engine. Its compaction, masking, admission, and eviction mechanisms directly address the three challenges:

Prefix-preserving Compaction (Challenge 1).
The harness sends a compaction plan with each request. At every prefix-cache lookup before the request’s first memory allocation, the engine applies the plan only if it preserves all reusable cached tokens. Repeated checks capture opportunities created while the request waits in the queue. The engine reports whether it applied the plan, and the harness adopts the corresponding history so that subsequent requests extend the context actually used by the model (§3.2).

Re-fetch-aware Tool Result Masking (Challenge 2).
The harness constructs masking plan by weighing the context tokens saved across future requests against the expected cost of regenerating a removed result again. This cost accounts for both an additional inference request and retaining the recovered result in later contexts. Estimates learned from the model’s own sessions guide which results to mask (§3.3).

Compaction-aware Admission and Eviction (Challenge 3). Admission control uses projected post-compaction memory footprints for idle sessions and current memory footprints for queued and running requests. It adapts the concurrency limit as these sizes change, without a manually tuned cap (§3.4).
To reclaim memory, eviction selects idle sessions based on their compaction plans. It weighs the immediate memory reclaimed through eviction and the sustained memory savings from compaction across future rounds against the re-prefill cost upon session reactivation
(§3.5).

Results: We implement CARTA’s compaction, admission and eviction on vLLM. In memory-constrained SWE-bench replays, CARTA improves mean request throughput by 14–32% over Concur on the same engine. In a separate study of 106 continuations from 49 SWE-bench Verified tasks, re-fetch-aware masking achieves a resolution rate of 71.7%, compared with 72.6% without compaction, while using 36% fewer cumulative context tokens.

## 2 Background and Motivation

Context compaction can fit more concurrent agent sessions into a fixed GPU memory budget. But its throughput benefit depends on when contexts are rewritten, which information is removed, and how admission responds.

### 2.1 Agent Sessions, Prefix Caching, Compaction and Motivation Experiments

Sessions. A session alternates between inference requests and tool calls. The harness maintains its history and appends each model response and tool result to the next prompt. The engine prefills uncached tokens to compute their keys and values (the KV cache), then decodes the next action. A session is live from admission to completion. A session is idle during tool execution and becomes active once the tool results return and its subsequent inference request is sent to the engine. Admission holds new sessions in an admission queue and regulates the population of live sessions. A static cap imposes a fix upper bound on the number of live sessions.

Prefix caching. The engine retains computed state in a GPU memory pool so returning requests reuse compatible prefixes and prefill only the remainder [26, 67]. Eviction removes resident state without shortening the logical context, the text sent to the model. In our engine, a queued request’s prefix remains evictable until execution allocation. Lost state must be re-prefilled. A returning request is cold if less than 5% of its prompt is cached, and a run is all-cold if cold returns dominate for a sustained period (Appendix B.1).

Compaction. Harnesses shorten histories to limit context length or cost. Tool results account for about two thirds of final context in our replay libraries (Appendix A). Rolling masking replaces all but the latest ten results with placeholders [59, 31]. Clearing replaces older results above a size threshold [3], while summarization rewrites history using a model call [50, 3]. Shorter contexts require less state cache, but edits can invalidate cached work. Recovering removed information may require another tool call, a re-fetch. Memory is thus freed in two ways, by evicting a cache or by compacting a session.

Setup. We conducted experiments to provide quantitative evidence for our design motivations. We use Qwen3.5-9B [46] on our engine with a 10.9 GiB cache pool. We replay initial segments of 119 mini-SWE-agent trajectories (base library) or complete trajectories subject to the context limit (long sessions). Arrivals keep admission limiting concurrency
(Appendices A and B.1).

### 2.2 Throughput Cliff Triggered by Memory Pressure

Figure 2: Throughput cliff without compaction (base library).
Top: requests per second and completed-cohort counts normalized to 246.
Bottom: fraction of cold returns. Hatching marks all-cold runs, sparse hatching marks when only one of two runs is all-cold.

Concurrency overlaps tool execution with inference, but each additional session also adds cache demand. In the memory-constrained setting studied here, increasing concurrency beyond what the cache pool can sustain causes repeated evictions followed by prefills and can sharply reduce throughput.

Admitting slightly too many sessions halves throughput. Without compaction, a concurrency cap of 28 performs nearly as well as the best cap, 24, with few cold returns. Raising the cap to 32 halves throughput, and caps of 36 or more produce all-cold runs (Figure 2). A loss loop links memory and compute: lost prefixes require prefill, and longer requests hold memory longer, increasing pressure on other caches. In the overloaded regime, the median request latency is about four times that observed with a cap of 28. Prior work reports related thrashing [7, 20, 62, 37].

Existing controls leave logical contexts unchanged. Retention, scheduling,
eviction, offloading, and admission control manage cache residency or concurrency [23, 27, 38, 1, 43, 57, 5, 49, 12, 7] without shortening the histories later requests require. Compaction can complement them by reducing per-session memory footprint.

### 2.3 Compaction Timing Determines Its Re-prefill Cost

Figure 3: Context reduction and prefill cost in long sessions. Existing policies use their best static caps, while CARTA uses its admission policy (Appendix C.1). (a) Prompt tokens per request. (b) Share of prefill attributed to compaction, including summary calls. (c) Tokens re-prefilled per cache loss. Light bars show uncompacted prompts. Policies differ in selection and timing.

Shortening a prompt does not necessarily reduce the work of its next request. If the rewrite invalidates a reusable cached prefix, it introduces context prefill that the original prompt would have avoided.

Harness rewrites can invalidate resident caches. The evaluated masking, clearing, and summarization policies do not consult runtime cache residency. More than nine in ten rewrites invalidate resident state (Table 4).
Rolling masking produces the shortest prompts, yet its rewrites account for 81% of prefill (Figure 3a,b). It also serves fewer requests per second than no compaction (Table 4 in Appendix C.1).

Neither the harness nor the engine can time a rewrite alone. The harness knows which content can be removed, but only the engine knows whether that content is still cached when the request runs. ReCAP [58], Contexture [19], and expiry-aware harnesses [41, 3] time rewrites by cache state, yet decide before the next request is queued. Under memory pressure, this is too early. At a cap of 32, a session’s cache remains resident for about 2.3 s after its request completes and is evicted before the next request exits the queue (Figure 4). A cache present at the decision can be gone when the request runs. The engine makes execution-time decisions based on the actual cache state. Therefore harness and the engine must coordinate each rewrite and keep a consistent history.

Challenge 1: Preserve cache reuse and history consistency. Apply harness-selected edits using execution-time cache state, taking into account changes during queuing, and keep subsequent history consistent with the executed prompt.

Figure 4: Cache state can change after request submission. Base library without compaction. Under memory pressure, running requests leave little capacity for queued requests’ evictable prefixes (a), and cache lifetime can fall below engine queue waiting time (b).

### 2.4 What to Mask Depends on How Each Session Continues

Masking a tool result saves context tokens across later requests, but re-fetching it can add a tool call, an inference request, and regenerate the removed content.

Shorter requests can lead to more agent steps. In our Qwen3.5-27B model-in-the-loop study, rolling masking increases steps to 1.50 $\times$ those without compaction, while cumulative context tokens fall only to 0.92 $\times$ (§5.5).
This session-level measure captures how additional steps can offset shorter prompts.
A KV-eviction configuration, SinkWin [56, 65, 29], increases steps to 1.84 $\times$ (§5.5).

Challenge 2: Weigh future savings against recovery cost. Tool result masking must account for the requests remaining and the additional requests and context tokens needed to recover removed information.

### 2.5 Impact of Context Compaction on Admission and Eviction

Figure 5: Compaction supports higher concurrency, but adding it to the tested Concur configuration provides no throughput gain. Left: requests per second. Right: mean live sessions. Hatched: all-cold.

To translate reduced per-session memory footprints into higher concurrency, admission control must account for the smaller, compacted contexts of live sessions.

Adding compaction does not automatically increase concurrency. In our tested Concur configuration, the engine compacts sessions about 420 times per run, yet Concur admits no more sessions (21.4 on average with compaction, 22.2 without) and serves no more requests (Figure 5, Appendix C). Compaction alone therefore does not trigger this controller to leverage the memory savings for additional concurrency.

Context reduction supports a higher cap, but cap selection still matters. At a static cap of 36, compaction raises throughput from about 1.8 to 5.8 requests per second. Caps of 36–44 outperform the best uncompacted cap by about 20%, but throughput falls again at 48. A good cap setting still changes with the pool size and model (§5.4).

Figure 6: An eviction-and-compaction example in CARTA. The engine combines cache sizes, pending context reductions, and predicted return times to select S4’s cache for reclamation. When S4 returns, its request applies the plan at prefix lookup. S3 retains a reusable prefix that extends beyond its first planned edit and therefore runs without compaction. Admission uses the same plans independently (Figure 8).

Compaction also changes the value of an eviction.
Evicting a session immediately reclaims its cache memory, while compaction upon eviction further reduces both the re-prefill cost and the memory footprint upon session reactivation. Sessions with equally sized caches may thus differ substantially in their reconstruction costs and subsequent memory demands, depending on their compaction plans.

Challenge 3: Coordinate admission and eviction with compaction. Admission and eviction must consider planned reductions while accounting for current execution demand and the cost of rebuilding caches.

Table 1: Mechanisms relevant to R1–R3. Residency-aware rewriting uses prefix residency or expiration to time rewrites. Re-fetch cost denotes an explicit estimate used in removal selection. Plan-aware admission and eviction use pending logical reductions to set the number of live sessions, including those waiting on tools, and to choose resident caches to evict. –: not applicable.

Approach

Logical
context
reduction

Residency-
aware
rewrite

Re-fetch
cost

Plan-aware
session
admission

Plan-aware
cache
eviction

Concur [7]
$\times$
–
–
$\times$
$\times$

Fixed-window masking [59, 31]
$\checkmark$
$\times$
$\times$
$\times$
$\times$

ReCAP [58]
$\checkmark$
$\checkmark$
$\times$
$\times$
$\times$

ReFold [51]
$\checkmark$
$\times$
$\times$
$\times$
$\times$

Contexture [19]
$\checkmark$
$\checkmark$
$\times$
$\times$
$\times$

Aggron [47]
$\checkmark$
$\times$
$\times$
$\times$
$\times$

CARTA
$\checkmark$
$\checkmark$
$\checkmark$
$\checkmark$
$\checkmark$

### 2.6 Opportunity: Plan Context Compactions Before Applying Them

The three challenges suggest planning a context compaction before applying it. Replacing selected tool results with fixed placeholders determines how many tokens the plan removes from the existing history. Admission and eviction can use this known reduction before the engine applies the rewrite at an eligible prefix lookup.
This leads to three requirements:

- •

R1: Preserve reusable state and history consistency. Check residency inside the engine, including after queueing, and apply a plan only when every reusable cached token survives. Keep the harness’s history consistent with the executed prompt (Challenge 1).

- •

R2: Account for recovery cost. Weigh expected context-token savings across remaining requests against the additional context-token cost of recovering removed information (Challenge 2).

- •

R3: Use planned compactions in admission and eviction. Admission must account for the current footprints of queued and running requests and the planned compacted footprints of idle sessions, while adjusting concurrency without a manually tuned cap. Eviction must weigh immediate and subsequent memory savings against re-prefill cost (Challenge 3).

Table 1 compares relevant mechanisms in related work.
CARTA unifies these requirements through a per-session compaction plan. Tool result masking determines the potential context reduction, admission and eviction decisions account for the projected memory savings and re-prefill costs, and execution-time checks determine when compaction can be applied without invalidating reusable KV states.(§3).

## 3 CARTA Design

Four mechanisms implement the CARTA design. Prefix-preserving compaction checks the plan inside the engine and reports whether it was applied, addressing Challenge 1 (§3.2). Re-fetch-aware pricing selects results by their expected savings and recovery cost, addressing Challenge 2 (§3.3). Compaction-aware admission accounts for planned reductions when setting live-session concurrency (§3.4). Compaction-aware eviction uses the same reductions to assess the memory savings and reconstruction cost of reclaiming a cache (§3.5). Together, the last two mechanisms address Challenge 3.

### 3.1 Overview

Execution flow.
When a request ends, the harness prices the session’s older tool results and prepares a compaction plan (§3.3). It reports the planned reduction
for eviction decisions, attaches the full plan to the session’s next inference request, and uses the planned idle footprint in admission (§3.4).

When memory runs short, the engine ranks idle caches using their current sizes, expected return times, and pending reductions (§3.5). In Figure 6, it evicts S4’s cache. Eviction releases cached state but does not rewrite the prompt.
When S4 returns, the engine checks its full prompt and plan at prefix lookup (§3.2). It applies the plan only when all reusable cached tokens survive, otherwise retaining the full prompt and checking again while the request waits. The output reports whether the plan was applied, and the harness adopts the corresponding history.

Engine substrate.
CARTA uses an engine that retains caches by session. Its cache manager keeps a session’s last prompt as one entry, which becomes evictable when the request ends and is reclaimed as a whole. The manager first reclaims caches that cannot serve a future request, caches of finished sessions, and finally caches of live sessions in the order of when their last requests ended. The compaction-aware eviction policy changes this last order (§3.5). The harness tags each request with its session and marks the session’s last request. Related retention policies appear in prior systems [2, 67, 26, 15, 24].

### 3.2 Prefix-Preserving Compaction

Figure 7: A plan masks the tool results whose savings exceed their expected re-fetch cost (a), and the engine applies it only if no reusable cached token is lost (b). Task: system prompt and task; R1–R4: tool results; and $\Delta$ : planned reduction.

This module addresses Challenge 1 (§2.3) by separating content selection from the decision to apply a rewrite. The harness knows the tool-result boundaries, while the engine observes which prefix remains reusable when a request reaches execution. A check before submission can miss cache losses during queuing. CARTA therefore sends a pending plan with the request, checks it inside the engine, and reports whether it was applied so that the harness maintains a consistent history Figure 7 illustrates how the compaction plan is generated and applied to an idle session.

❶The compaction plan.
When a request ends, the harness selects older tool results for possible masking in the next request. The plan lists the prompt spans to keep and the fixed placeholder tokens to insert. It retains the system prompt, the task, the model’s responses, and the text of every tool call. The new tool result appended before the next request remains unmasked. No model call is needed to produce the placeholders.
The plan selects spans from the existing history, so its net token reduction is known before the next tool result arrives. The harness reports this reduction while the session is idle and sends the full plan with the next request. Preparing a plan does not yet change the session’s history.

❷The context switch at prefix lookup.
Before a request’s first memory allocation, the engine applies the plan only if the tool results it would mask have lost their cached state, that is, if the cached prefix of the full prompt ends at or before the first edited token (Cache Cut in Figure 7b). The full and compacted prompts are identical over this prefix, so the rewrite does not invalidate any usable cached tokens. Otherwise, the request runs with its full prompt and reuses the longer prefix, and the session’s single plan is replaced after the request. (Cache Kept in Figure 7b). Section 4 explains how cache-unit boundaries and recurrent checkpoints determine this prefix. Because plans mask only tool results, the system prompt is never edited, so sessions keep sharing its cache.

Complete cache loss satisfies the condition, but is not required. A surviving prefix can also end before the first edit, as in about half of the switches in the systems runs (Appendix F.1). The engine checks again at each lookup while the request waits, until its first allocation. Once applied, a plan cannot be reversed. The final cache check and allocation occur in the same scheduling pass. The compacted prompt still requires prefill for its uncached tokens.

❸Adoption.
With the request’s output, the engine reports whether it applied the plan. The harness validates the report against its own plan and commits the corresponding history. A request that ran in full leaves the earlier history unchanged. Subsequent requests extend the committed history until another acknowledged compaction updates it.

A masked historical span remains a placeholder, although a later tool call can retrieve the information again as a new result. After each request, the harness prices the remaining and newly added results to prepare the next plan.

### 3.3 What to Mask: Pricing Tool Results

This module addresses Challenge 2 (§2.4): choose removals whose expected savings outweigh the work needed to recover the information. A fixed retention window does not account for a result’s length, its likelihood of being needed again, or the cost of another request in the current session. CARTA instead prices each tool result using its expected contribution to cumulative context tokens over the rest of the session.

❶The rule.
Masking a tool result saves tokens on later requests, but a re-fetch can add an inference request and return the removed content to subsequent contexts. In other words, the agent will issue the same tool call again. The harness estimates both effects in the same measure, context tokens summed across requests, and masks a result when

|
|
$(s-b)\,\bar&lbrace;L&rbrace;>p\,\bigl(c+s\,\max(0,\bar&lbrace;L&rbrace;-d)\bigr).$ |
|
(1) |

Here $s$ is the tool result’s length, $b$ is the placeholder’s length, and $c$ is the session’s current context charge in token-equivalent units, including the state overhead described in §4. $\bar&lbrace;L&rbrace;$ estimates the number of requests remaining, $p$ is the probability of re-fetching the same tool result after masking, and $d$ is the mean re-fetch delay measured in the number of intervening requests.

The left side estimates savings across the remaining requests. The right side charges for one additional request at the current context size and for retaining the recovered result in later contexts. The rule therefore accounts for both the result’s reuse and the session in which recovery occurs. A larger current context makes recovery more expensive. The rule adapts cost-aware caching [6] to recovery through an agent’s tool calls. Its effect on task outcomes is evaluated in §5.5.

❷The re-fetch probability.
The probability $p$ is learned offline from sessions of the target model. Features use only information available when the harness constructs a plan. They describe the tool call’s kind, whether it failed or has since been repeated, and the result’s length, age, whether a newer result from the same tool call exists, and whether a referenced file has been edited. A separate indicator $r$ records whether the result itself recovered previously masked information. With $x$ denoting the other features,

|
|
$p=\sigma\bigl(\beta_&lbrace;0&rbrace;+\beta_&lbrace;1&rbrace;w^&lbrace;\top&rbrace;x+\beta_&lbrace;2&rbrace;r\bigr),$ |
|
(2) |

where $\sigma$ is the logistic function.

Training consists of two stages. An $L_&lbrace;2&rbrace;$ -regularized logistic regression fits $w$ from uncompacted sessions, labeling older results at sampled requests by whether the agent later fetches the same content. These labels can understate recovery after masking because the content remains visible. Sessions masking every older result at sampled requests then fit $\beta_&lbrace;0&rbrace;$ , $\beta_&lbrace;1&rbrace;$ , and $\beta_&lbrace;2&rbrace;$ and provide the tool-specific re-fetch delay $d$ . Counting all observed re-fetches, including those that might occur without masking, biases this cost component toward retention. Appendix H gives sampling and validation details.

The pricing model evaluates each tool result in the context of its own session. A plan never edits the system prompt, which sessions often share. Sessions forked from a common history also share tool results. While another session retains a shared result in its cache, the engine denies a compaction plan that masks it (§3.2). Consequently, the projected memory savings accounted for by admission control does not materialize. In our experiments, every replayed session has its own synthetic tokens, so sessions share no cached state of tool results. Pricing tool results shared among sessions is necessary for systems with complex agent behaviors like replication. We leave this for future work.

Figure 8: Compaction-aware admission. Idle sessions S1–S4 are budgeted at their planned compacted footprints, while queued and running requests S5 and S6 are charged at their full footprints. Pending removals can remain resident until reclaimed. $P$ is the cache-pool capacity and $N^&lbrace;*&rbrace;$ is the resulting admission limit.

### 3.4 Compaction-Aware Admission

This module addresses Challenge 3 (§2.5): use context reductions to increase concurrency as sessions grow and shrink. Accounting only for current footprints overlooks pending reductions. CARTA instead budgets each idle session at its planned compacted footprint, while charging queued and running requests at their full footprints.

❶The admission budget.
Every second, CARTA estimates the number of live sessions supported by the pool:

|
|
$N^&lbrace;*&rbrace;=I+\frac&lbrace;P-I\,\bar&lbrace;v&rbrace;_&lbrace;F&rbrace;&rbrace;&lbrace;\bar&lbrace;r&rbrace;_&lbrace;\mathrm&lbrace;act&rbrace;&rbrace;&rbrace;,$ |
|
(3) |

where $P$ is the cache-pool capacity, $I$ is the number of idle sessions, and $\bar&lbrace;v&rbrace;_&lbrace;F&rbrace;$ is their mean planned compacted footprint, $\bar&lbrace;r&rbrace;_&lbrace;\mathrm&lbrace;act&rbrace;&rbrace;$ is the mean full footprint of queued and running requests. All footprints use consistent cache-unit accounting, including model-state overhead (§4).

The term $I\bar&lbrace;v&rbrace;_&lbrace;F&rbrace;$ budgets the idle sessions after their planned reductions. The remaining capacity budgets requests at the current mean footprint, and adding $I$ yields the upper bound on the total number of live sessions (Figure 8). CARTA admits the next session only when $N+1\leq\lfloor N^&lbrace;*&rbrace;\rfloor$ , where $N$ is the live count. At each update, the limit in force is also capped at one more than the live count at that update. This limits net growth to one session per second, while allowing departures to be replaced whenever the admission test permits.

❷Why admission and compaction are coupled.
The budget can admit more sessions than their current idle caches would accommodate.
These caches remain reclaimable, and eligible compaction reduces the footprint rebuilt on return and charged at later updates.

Planned savings are not yet available memory. The engine still allocates and reclaims caches when scheduling. $N^&lbrace;*&rbrace;$ is an admission-time estimate, not a maintained bound. Context growth or transitions between idle and active states can lower it, and CARTA does not revoke admission.

The policy depends on compaction for lasting relief after reconstruction. Plans with little further reduction provide less relief, and disabling compaction can restore all-cold episodes (Appendix E.2). Updating the budget from pool capacity and session footprints adapts concurrency without a manually tuned cap per pool or model (§5.3, §5.4).

### 3.5 Compaction-Aware Eviction

This module complements admission in addressing Challenge 3. Evicting a cache releases memory immediately and can enable its session to resume with a smaller context at the next prefix lookup. CARTA uses each idle session’s compaction plan to estimate its reconstruction cost and subsequent memory footprint, then selects sessions for eviction (§3.1).

❶The order.
When memory must be reclaimed, CARTA ranks caches of idle sessions by estimated memory savings over time per token re-prefilled. It evicts the cache with the highest score of

|
|
$\frac&lbrace;v\,R(a)+\Delta\cdot T&rbrace;&lbrace;c-\Delta&rbrace;,$ |
|
(4) |

where $v$ is the memory released by evicting the cache, $c$ is the known context size, and $\Delta$ is the plan’s net reduction after inserting placeholders, expressed in compatible token-equivalent units, $R(a)$ is the estimated remaining tool execution time, given an elapsed execution time of $a$ .

The numerator captures two benefits. Reclaiming the cache frees $v$ until the session returns, contributing $vR(a)$ . Applying the plan on return reduces subsequent memory demand by $\Delta$ over an estimated horizon $T$ , contributing $\Delta\cdot T$ . The denominator estimates the tokens needed to reconstruct the compacted existing context. Thus, the score accounts for what the victim will rebuild and what its eviction releases. All else equal, it favors larger planned reductions and longer benefit horizons. Caches of sessions whose next requests are already queued are considered after all idle sessions have been evicted.

❷Inputs.
The engine tracks $v$ , $c$ , $a$ , and the number $j$ of requests each session has sent. It counts toward $v$ only the cache units held exclusively by the session, since units shared with other sessions remain resident after its eviction. Residual tool time $R(a)$ is estimated from intervals between a request’s completion and its session’s next arrival. The harness reports $\Delta$ when it prepares the plan, before the session returns (§3.2).

The benefit horizon is estimated as $T=\tau\min(\bar&lbrace;L&rbrace;_&lbrace;j&rbrace;,1/\phi)$ . Here $\bar&lbrace;L&rbrace;_&lbrace;j&rbrace;$ estimates the requests remaining after a session has sent $j$ requests. The fraction $\phi$ of returning requests whose caches were lost estimates how frequently another compaction opportunity arises. The horizon ends at the earlier of session completion and the next estimated loss, which would permit compaction without reclaiming this cache now.

We estimate the mean session cycle time as $\tau=N/q$ , where $q$ is request throughput over the past 60 s. This uses Little’s law [32] as a steady-state approximation. The loss fraction is measured over the same window, and $1/\phi$ approximates the requests until another loss under a stable loss rate. Appendix E.3 details the evaluation.

## 4 Implementation

We implement CARTA on vLLM [26] and its prefix caching. The engine applies plans: about 440 lines in three modules of vLLM’s prefix-cache manager, on top of the session-based retention of §3.1 (about 1,800 lines), with the scheduler unchanged. The harness computes the plans and runs admission.

Engine. The models interleave attention with Gated DeltaNet layers [60, 46]. Cache units contain 528 tokens on Qwen3.5-9B and 784 on Qwen3.5-27B. Each session’s cache entry holds its prompt’s attention KV and the recurrent state at the last unit boundary. The engine applies a plan only when the full prompt’s reusable prefix ends at or before the start of the unit containing the first masked token. It then replaces the prompt tokens and cache-unit hashes before allocating memory. Porting this mechanism requires a side-effect-free prefix lookup for queued requests, prompt replacement before the first allocation, and an output flag reporting whether the plan was applied.

Harness. The harness sends the plan as kept token ranges and placeholder tokens in the request’s extra arguments. The engine reports whether it applied the plan and, if so, the compacted prompt’s length and hash. The harness adopts the compacted history only if both match its own reconstruction.

Pricing.
We fit the pricing policy for different models and evaluate it in the task-quality study (§5.5). The pricing policy uses a fixed 12-token placeholder. The context charge $c$ in Eq. (1) is the last request’s prompt length plus the token-equivalent charge for recurrent state. For Qwen3.5-27B, $\bar&lbrace;L&rbrace;$ is 52 requests and $d$ ranges from 8 to 29 requests across tool-call kinds. The fit uses 145 sessions without compaction and 30 with every older result masked (Appendix H).

Admission. The harness evaluates Eq. (3) every second, in cache units. An idle session is charged for its projected post-compaction prompt footprint plus three units for recurrent state, one per group of recurrent layers. A queued or running request is charged for its prompt and output plus six units, covering a working and a saved state per group. The full-prompt charge remains until completion, when the harness learns whether the plan was applied. In the replays, output charges are determined by the recorded output lengths, while initial mean memory footprints are derived from the session library.

Figure 9: Serving throughput across models, memory pools and workloads. Baselines use their best tested admission settings, while CARTA requires no manually tuned concurrency cap. Ratios above CARTA bars compare it with Concur on the same engine. Hatching marks all-cold runs. Appendix B specifies the aggregation used in this figure. Appendix D.1 reports the five-paired-seed SWE-bench comparison.

Overheads.
A compaction plan adds 0.9 KB to a request on average. Measured offline, constructing a plan with pricing takes 1.1 ms on average, and the engine reads it in 30 µs. The engine performs 1.1–1.2 prefix lookups per request with a plan on average before allocating memory. On a switch, it rebuilds the prompt and its hash in under 0.1 ms.

## 5 Evaluation

We evaluate CARTA’s serving performance, the contributions of its mechanisms, and the effects of compaction on agent behavior. Our evaluation answers four questions:

- •

Serving benefit. Does CARTA improve request throughput and session completion under GPU memory constraints across models, hardware and workloads (§5.2)?

- •

Behavior under load. Can CARTA sustain throughput as the session arrival rate increases without entering the eviction–recomputation cycle (§5.3)?

- •

Where do the gains come from? How do compaction and admission work together to increase concurrency while limiting recomputation, and what does compaction-aware eviction add (§5.4)?

- •

Compaction cost and task quality. How do compaction methods compare in serving cost and agent outcomes, and how does re-fetch-aware pricing balance context reduction against additional agent work (§5.5)?

Figure 10: Throughput under load on Qwen3.5-9B at 10.9 GiB, averaged over two seeds. CARTA sustains throughput as the arrival rate increases and limits its live-session count. The evaluated ThunderAgent, Continuum, PLAS and uncontrolled-vLLM configurations admit hundreds of sessions and enter all-cold episodes. Hollow markers denote all-cold runs.

### 5.1 Setup

Models and hardware. We serve Qwen3.5-9B and Qwen3.5-27B [46] on one NVIDIA RTX PRO 6000 Blackwell GPU (96 GB) per run. For the 27B model, we use the full available cache pool of 34.0 GiB and a smaller 20.0 GiB pool. For the 9B model, we restrict its available 67 GiB pool to 10.9, 15.7 and 23.6 GiB to vary memory pressure. Additional runs use an RTX PRO 5000 Blackwell with 48 GB (§5.2).

Workloads and replay.
We use GPU replays with fixed agent trajectories to measure serving performance as in MORI [55]. The default base library contains prefixes of 119 mini-SWE-agent trajectories on SWE-bench tasks, averaging 17 requests per session [52, 22]. A second library provides long sessions from 119 trajectories, averaging 39 requests and truncated before a prompt exceeds 38K tokens. Unless otherwise noted, sessions arrive as a Poisson process at 0.40 per second for 1,200 s. Runs end when all sessions finish or at 2,400 s. Methods receive the same session sequence, arrivals and recorded tool durations. Replay tokens preserve recorded request lengths and tool-result structure, while future requests remain fixed. These replays measure serving cost without modeling changes in agent behavior.

Baselines. On stock vLLM, we evaluate a static admission cap, Concur [7], ThunderAgent [23], Continuum’s TTL pin [27], Agentix-style program-level attained-service priority (PLAS) [38], and no admission control. Concur also runs on our engine to separate the benefit of CARTA’s compaction and admission from that of the retention substrate. Admission settings follow the selection procedure in Appendix B. Concur at 27B/20.0 GiB reuses its 34.0 GiB setting. Continuum uses its released TTL, and uncontrolled vLLM uses its defaults. ThunderAgent is a port of its released scheduler. Concur, Continuum’s TTL pin and PLAS are our implementations.

Metrics and replication. Request throughput counts agent requests completed from 300 to 1,200 s, divided by 900 s. Cohort completion counts sessions arriving from 300 to 900 s that finish within the run, reported as a fraction or normalized to 246 sessions. Running-request memory excludes evictable idle prefixes. Appendix B specifies the seeds and aggregation for each experiment and defines all-cold episodes.

### 5.2 Serving Throughput

Across five paired seeds, CARTA improves mean request throughput over Concur on the same engine by 24% and 14% on Qwen3.5-9B at 10.9 and 15.7 GiB, and by 32% and 17% on Qwen3.5-27B at 20.0 and 34.0 GiB (Appendix D.1). At the larger 23.6 GiB pool on the 9B model, the gain falls to 3%. These same-engine comparisons show the benefit of combining prefix-preserving compaction with compaction-aware admission beyond the shared retention substrate.

Figure 9 compares the evaluated configurations. In the 9B model at 10.9 GiB run shown, CARTA serves 5.82 requests per second, compared with 4.80 for Concur on our engine and 3.25 for the best baseline on stock vLLM. These correspond to gains of 1.21 $\times$ and 1.79 $\times$ . Both same-engine systems complete the scored cohort, while CARTA finishes all 485 arrivals in the run after 1,647 s, compared with 1,945 s for Concur (Appendix D.2). On the 27B model at 34.0 GiB, CARTA serves 1.17 $\times$ Concur on our engine and 1.42 $\times$ the best stock-vLLM baseline and completes the most sessions. Table 6 in Appendix D gives the full results.

Our evaluated ThunderAgent, Continuum, PLAS and uncontrolled-vLLM configurations enter all-cold episodes at every tested pool. CARTA serves 1.8–3.4 $\times$ their requests per second on 9B model and 1.3–3.6 $\times$ on 27B model. Their normalized completion counts are 52–159 of 246 on 9B model and at most 26 on 27B model. Thus, the request-throughput comparison is accompanied by a substantial difference in the number of sessions completed within the run.

Different hardware. On an NVIDIA RTX PRO 5000 Blackwell, with half the memory and half the power limit of our main GPU, CARTA completes the scored cohort at each of the three 9B pools and serves 1.24–1.63 $\times$ the best stock-vLLM baseline. The gains over Concur on the same engine are 1.03–1.12 $\times$ in these runs (Appendix D.4).

Different workload. We also replay BrowseComp-Plus search-agent trajectories [8] on the 9B model at 10.9 GiB. Each search adds about 3.0K tokens. These replays use the workload’s context growth and the SWE-bench tool-time trace (Appendix D.5). On held-out arrival seeds, CARTA admits about 29 sessions compared with 14 without compaction and improves throughput by 30% over the best static cap without compaction and 32% over Concur on our engine. Figure 9c shows the setting-selection runs, whose corresponding gains are 34% and 38%.

### 5.3 Throughput Under Load

CARTA sustains throughput as the offered arrival rate increases (Figure 10). At 0.20 sessions per second, both systems on our engine serve the offered load. From 0.30 onward, CARTA serves 5.3–5.8 requests per second. It admits about 15 sessions at 0.20 and settles near 35 at arrival rates of 0.40 or more. Concur on our engine stays near 20 sessions and 4.3–4.5 requests per second. The higher throughput therefore accompanies a larger controlled population of sessions, without continued growth in the admitted count.

The stock static cap and Concur hold 16–17 sessions and serve about 3 requests per second. At 0.60 sessions per second they complete 69% and 71% of the scored cohort, compared with 100% for both CARTA and Concur on our engine and 9–39% for the four all-cold configurations.

### 5.4 Where the Gain Comes From

Table 2: Concurrency and cache use on Qwen3.5-9B at 10.9 GiB and 0.40 arrivals per second, averaged over two
seeds. Running memory is the share of the pool held by running requests and excludes evictable idle prefixes. Cold returns have less than 5% of their prompt cached.

|
Method |

Live
sessions
|

Running
memory (%)
|

Cold
returns (%)
|
Req./s |
|
Concur, stock |
17.1 |
39 |
14.8 |
3.14 |
|
Concur, our engine |
20.9 |
56 |
0.0 |
4.51 |
|
CARTA |
34.6 |
88 |
5.7 |
5.78 |

More concurrency with limited recomputation. Table 2 shows that CARTA supports
more live sessions and devotes more of the pool to running requests than Concur on the same engine. Despite some cold returns, it serves 5.78 requests per second against 4.51. Appendix D.2 provides the full comparison and representative time traces.

Compaction preserves reusable prefixes. In the long-session runs, 54% of switches preserve a surviving prefix and 5% follow cache loss after the request has arrived. The latter includes 1.4% of all switches that follow more than one prefix lookup (Appendix F.1). These observations support checking eligibility inside the engine, including while a request waits in the queue. The prefix check ensures that applying a plan discards no reusable cached tokens.

Admission adapts to the pool. Without tuning a cap for each pool, CARTA increases its mean live-session count from 35.7 to 58.9 as the 9B pool grows from 10.9 to 23.6 GiB. At the larger pools, the admission queue is sometimes empty, so arrivals limit throughput during those periods. On the 27B model, the mean count increases from 27.8 to 44.9 as the pool grows from 20.0 to 34.0 GiB, and the admission queue remains nonempty.

Figure 11: Task quality and model work on Qwen3.5-27B, which continues 106 recorded states of 49 SWE-bench Verified tasks. Among the compaction rules with the highest resolve rate, CARTA holds the fewest tokens. Summarization’s results describe our port (Appendix G).

Figure 12: Compaction changes the efficient concurrency range. Curves vary the static admission cap, while the CARTA star marks adaptive admission at its mean live-session count. CARTA reaches the high-throughput range of prefix-preserving compaction without selecting a cap offline. Long sessions at 10.9 GiB, averaged over two seeds. Hollow markers indicate all-cold episodes in both runs.

Compaction changes the efficient concurrency range. Adding CARTA’s compaction to Concur does not improve throughput in the configuration of Figure 5, where admission remains near its previous level. To examine how compaction changes the concurrency that the server can sustain, Figure 12 varies the static admission cap for each compaction method. On long sessions, prefix-preserving compaction sustains 6.4–6.6 requests per second at caps of 32–40. CARTA reaches this range without selecting a cap offline, serving 6.58 requests per second with 32.7 live sessions on average. Without compaction, or with clearing or summarization, throughput peaks at a smaller cap and then falls.

Conversely, the admission policy depends on context reductions that remain effective under memory pressure. In a separate experiment on the RTX PRO 5000 with long sessions, using the limit without compaction, with clearing or with summarization produces all-cold episodes and serves 1.03–1.65 requests per second, against CARTA’s 4.30. These methods do not tie context reduction to cache loss, so a returning request can reconstruct the same large footprint.
SinkWin also avoids the loss loop by bounding each session’s KV cache and serves 4.55 requests per second in this experiment (Appendix E.2). Section 5.5 separately examines its effect on agent steps and task outcomes. Together, these results show that admission must exploit the capacity created by smaller contexts, while compaction must keep context growth manageable under memory pressure.

Compaction-aware eviction. We evaluate the eviction module separately with a timing model whose LRU throughput is within 1.4% of the GPU measurements in five comparisons. Averaged over six seeds, the policy improves throughput over LRU by 1.6% on the base library and 2.1% on long sessions at 10.9 GiB. With longer tool execution duration or a larger pool, more idle caches compete for eviction and gains range from 1.7% to 5.5%. Removing the future-savings term involving $T$ reduces the gains over LRU to 0.8–2.5%, while ignoring the planned reduction $\Delta$ provides no consistent gain. A simpler largest-plan policy achieves higher throughput in some extended-tool-time scenarios, but incurs more re-prefill. Appendix E.3 reports all configurations and ablations.

### 5.5 Compaction Cost and Task Quality

We compare CARTA’s compaction with three methods used by agent systems and one KV-cache eviction policy: rolling observation masking [59, 31], tool-result clearing [3], summarization [31], and SinkWin, which keeps only the first cache units and a recent window of each session’s KV cache [56].

Serving cost. Figure 12 compares baselines at their best tested static caps on our engine with long sessions, while CARTA uses its own admission. Appendix F.1 reports additional costs, with rolling masking at its best static cap of 28 and the reference rule under CARTA’s limit. CARTA serves 1.21 $\times$ the requests per second of clearing and 1.30 $\times$ those of summarization. Each lost cache costs 4.7K tokens of re-prefill, against 10.5K for summarization. Sessions spend 5.8% of their time waiting for summary calls, which account for a fifth of all prefill. Yet CARTA and summarization remove similar shares of history, 34% and 30%, showing that throughput depends on the cost of removal as well as its extent.

Rolling masking serves less than no compaction because its rewrites make 71% of returning requests cold. SinkWin avoids cache losses and serves 6.96 requests per second against CARTA’s 6.58, but causes more steps in the separate task-quality study. Appendices F.1 and F.2 provide detailed measurements.

Task quality. To measure the effect of result selection on agent behavior, the 27B model continues 106 states, or forks, from recorded trajectories of 49 SWE-bench Verified tasks [40]. Each rule continues the same forks, and SWE-bench’s tests determine whether the final patch resolves the task. A reference rule masks older tool results until half of their tokens are removed. The price and reference rule compact at the fork and at sampled later requests, averaging 7.0 and 5.9 compactions per continuation. Other rules use their own triggers. These experiments evaluate agent behavior separately from the engine’s cache-dependent compaction timing.

Across all 106 forks, the price, clearing and the reference rule each resolve 71.7%, compared with 72.6% without compaction and 61.3% under rolling masking (Figure 11). The price’s resolution difference is $-0.9$ percentage points with a 95% interval of $[-9.3,+6.6]$ . Its cumulative context ratio is 0.64, compared with 0.77 for the reference rule and 0.82 for clearing. This metric sums prompt and recurrent-state charges over a continuation’s requests and reports the geometric mean of paired ratios to no compaction (Appendix G).

Rolling masking and SinkWin increase total steps to 1.50 $\times$ and 1.84 $\times$ those without compaction. Their cumulative context ratios are 0.92 and 1.00, showing how additional steps can offset smaller per-request contexts. The SinkWin measure counts only retained KV tokens. This supports selecting tool results by their expected cost over the continuation, rather than only by the immediate reduction.

The pooled study includes 36 forks whose continuations contributed to fitting. On the 70 forks outside the fit, the price resolves 68.6% against 72.9% without compaction, a difference of $-4.3$ points with a 95% interval of $[-13.0,+3.6]$ , and has a cumulative context ratio of 0.68 (Appendix H). The quality intervals do not establish equivalence to no compaction.

What the price model masks. Leave-one-fork-out refitting of both prediction stages gives an AUC of 0.87 and a predicted-to-observed re-fetch count ratio of 0.98. Leaving out whole tasks gives similar ranking and calibration. On the 70 continuations outside the fit, observed re-fetches are 0.92 of those predicted, with a 95% interval of $[0.75,1.10]$ .

The price model mainly retains short results. Applied offline to the uncompacted 27B sessions, it removes 98% of the tokens removed by masking every older result, while reducing predicted re-fetches from 13.4 to 8.4 per session. This illustrates how selected tool results can be retained at a small context cost. Appendix H provides the calibration plots, retention patterns and fitting details.

## 6 Related Work

Agent serving and admission control.
Agent-serving systems schedule calls using application dependencies and program structure [30, 54, 38, 23]. Concur controls concurrency through cache feedback [7], while TAO uses tool readiness and token footprints for admission and placement [28]. Working-set admission addresses thrashing [11, 12, 10], and recent systems study admission, pausing and load shedding for LLM and agent workloads [4, 62, 20, 37, 21, 18]. CARTA budgets idle sessions at their planned compacted footprints to increase concurrency within the same memory budget.

Runtime context reduction.
Contexture removes superseded tool outputs using cache residency, preserving prefixes or permitting bounded invalidation under pressure without changing the scheduler [19]. Aggron triggers summarization from queue state and overlaps it with request-admission waits [47]. CARTA uses pending logical reductions to guide live-session admission and cache eviction. The engine applies fixed-placeholder plans only when all reusable cached tokens survive, and the harness commits the same history.

Context management in agent harnesses.
Harnesses shorten histories through masking, clearing or summarization [59, 31, 3, 50]. ARC and ReFold support content recovery, and ReFold limits prefix rewrites through chunked rendering [9, 51]. ReCAP compacts at cold user-request boundaries after cache expiry or eviction [58]. Expiry-aware policies and coding-agent traces also emphasize prefix reuse [41, 3, 33]. CARTA prices removals by cumulative context savings and re-fetch costs learned from the model’s sessions, and checks eligibility inside the engine, including after queueing.

Cache retention and offloading.
InferCept chooses retention, discard or swap [1]. Other systems guide retention and prefetching by tool timing, workflows, queues or predicted invocations [27, 43, 57, 53, 66], while Penelope reclaims unshared history from its beginning [13]. Stateful systems manage caches across memory tiers [61, 17, 45, 36], and MORI and EfficientAgent adapt offloading to agent activity and cache demand [55, 49]. Lower-precision copies reduce storage costs [5]. KVTether and Evolving Infra identify obsolete cached state from harness metadata [15, 24]. CARTA weighs immediate release and subsequent compaction savings against the cost of rebuilding the smaller context.

KV-cache compression and editing.
KV-cache methods retain selected entries [56, 65, 29], including through online agent compaction [35]. Tangram reserves compressed footprints at request admission [25], while EVICPRESS jointly selects compression and storage placement [14]. Leyline and AKV expose cached-span editing [39, 16]. CARTA plans logical-history reductions for session admission and eviction using agent-visible placeholders, without in-place KV editing.

Prefix caching for hybrid models.
Marconi, vLLM and Jenga improve state retention and memory management for hybrid models [42, 26, 63]. HiState and SuffixReplay improve reuse through hierarchical checkpoints and approximate state reconstruction [44, 34]. CARTA reduces logical context only when the rewrite preserves reusable state, including surviving partial prefixes.

## 7 Conclusion and Future Work

CARTA coordinates session admission, context compaction, and cache eviction for batch LLM agent serving under a fixed GPU memory budget. Its key idea is to use planned context reductions to guide admission and eviction before compaction occurs. Its tool result masking and session eviction policies systematically account for both immediate and long-term trade-offs between memory savings and computational costs across cache eviction, session reactivation and context reconstruction. It employs predictive mechanisms to guide decision-making while ensuring consistency between harness-level planning and engine-level runtime execution. Furthermore, its masking-based compaction incurs minimal computational overhead while preserving the benefits of prefix caching. Implemented on vLLM, its coordinated admission, compaction and eviction improve request throughput by 14–32% over Concur on the same engine in memory-constrained GPU replays.
These results were obtained on a single serving engine with session-specific tool-result histories. Future work will extend this coordination to shared histories and multiple engines, accounting for shared cache ownership and state-transfer costs when deciding which histories to shorten and where to serve each session.
