# 原文存档｜BigRabbit: Concurrent Local MoE Serving with Dynamic Right-Sized Batching

> 来源：arXiv 2612.22935　｜　日期：2026-12-14
> 原文链接：https://arxiv.org/abs/2612.22935
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

### 1  Introduction

Growing privacy requirements and the need for frontier-level capabilities are driving organizations and developers to deploy large, open-weight mixture-of-experts (MoE) models locally on consumer- and workstation-grade hardware. Locally deployed agents perform complex, multi-step workflows, such as navigating proprietary codebases, running automated test suites, and processing sensitive client documents, which demand strong reasoning while keeping data on-premise. These deployments increasingly serve concurrent agentic workloads: small teams share local workstations, while coding agents spawn parallel subagents for concurrent tasks [21, 38, 3].

Figure 1: Expert offloading breaks MoE batching. (a) Throughput rises with batch size; (b) KV caches evict experts, lowering throughput at large batches.

Figure 2: BigRabbit completes a multi-agent build faster than existing local engines (RTX 5090, Qwen3.8-Flash-Next): build progress (top) and built scene (bottom).

In this paper, we focus on serving these concurrent workloads on a workstation with consumer GPUs (e.g., NVIDIA RTX 4090/5090 and Pro series GPUs): as request contexts grow during decoding, the engine must decide how many requests to run together to maximize aggregate decode throughput.
At first glance, this may seem like a solved problem.
In the cloud, high-end GPUs keep all model weights resident, and load spikes are absorbed by scaling out across replicas [44, 58].
Since weights occupy a fixed footprint, the remaining GPU memory is free for request state, and continuous batching [56, 27] maximizes throughput by admitting waiting requests at each decode step whenever memory is available.

Unfortunately, this playbook does not carry over to a local workstation for three reasons: (1) Model weights do not fit. When MoE weights exceed consumer GPU memory, local engines resort to expert offloading: complete weights reside in host memory, while the GPU caches only frequently reused experts (i.e., expert cache) [49, 59]. (2) Batching becomes a trade-off. Every running request’s KV cache now competes with the expert cache for the same GPU memory.
Admitting one more request amortizes shared per-step work over more tokens, but shrinks the expert cache and induces more expert misses, each served by a far slower PCIe transfer or CPU execution.
Decode throughput therefore peaks at an interior batch size (Figure 2).
(3) There is no scale-out escape hatch.
A workstation has no elastic pool of replicas to shed load to, so the engine must resolve this contention in place.

In essence, this revives the classic operating-systems problem of right-sizing the degree of multiprogramming to prevent thrashing [5]: the engine must dynamically balance GPU memory between request state and the expert cache. This balance point moves as contexts grow and requests arrive and finish. Ideally, a local serving engine can approach optimal performance11
 1
 
 
 
 We focus on decode throughput: prefill activates nearly every expert regardless of cache size and thus faces no such trade-off (§6.2); §9 discusses other objectives. by always running a right-sized batch: the batch size that maximizes decode throughput given the GPU memory that running requests currently hold.

State-of-the-art serving engines lack a principled method to choose the batch size [35, 62].
Popular local engines such as Strata [35], llama.cpp [32], and Ollama [37] default to serial execution, forfeiting 1.88–6.35×× decode throughput (§8.3).
No static setting suffices: the optimal batch size ranges from 19 to 40 on the same hardware, leaving a fixed batch size 1.32×× slower (§8.3).
Datacenter continuous batching, as in vLLM [27], fares no better: it treats the expert cache as free memory, so each admission evicts experts and overshoots the optimum, losing up to 1.86×× in throughput.

The root cause is the lack of a performance model for expert offloading. Prior LLM scheduling models [25, 4, 17, 39] formulate batching under KV-cache budgets, but assume GPU-resident weights and omit weight-transfer costs. Conversely, cost models for MoE offloading either search batch sizes offline without modeling expert misses [8, 52], or treat concurrency as a fixed input [59] and adjust GPU memory between experts and request state based on heuristics [16, 26].

We present BigRabbit, an offloaded MoE serving engine for concurrent workloads on consumer GPUs.
Rather than fixing a batch size or filling GPU memory greedily, BigRabbit keeps the running batch right-sized throughout serving: it admits, pauses, and resumes requests to hold GPU memory at the throughput-maximizing balance between request state and the expert cache. Realizing BigRabbit requires answering three key questions:

Q1: Where does the optimal batch size lie? We answer this question with a performance model of decode step time as a function of batch size, to our knowledge the first for serving in which request state competes with the expert cache.
It needs no routing prediction: two workload parameters, expert popularity skew and within-request expert reuse, suffice to model expert misses.
Two insights follow.
First, adding a request amortizes the shared cost of a decode step over more tokens but takes GPU memory from the expert cache; we prove that per-token decode time therefore has a unique optimal batch size, which shrinks as contexts grow.
Second, and more surprisingly, the total memory that requests hold across all decoded tokens is the same under any schedule, so simply tracking the current optimum, without knowing future arrivals or output lengths, provably approximates an offline clairvoyant schedule.

Q2: How can the optimal batch size be tracked online?
Our model reduces tracking a moving optimum to learning just two workload parameters that are insensitive to context length.
BigRabbit fits them from execution feedback while serving normally, then recomputes the optimal batch size directly from the model whenever request memory shifts.

Q3: How can the batch be changed at runtime with low cost?
BigRabbit does so with two mechanisms.
A unified GPU memory pool brings OS-style virtual memory to GPU tensors via CUDA VMM: it remaps physical blocks between request state and the expert cache under fixed virtual addresses, without copying data, rewriting kernels, or recapturing CUDA graphs (§6.1).
A lightweight scheduler pauses surplus requests into a host state tier instead of recomputing them; since admission order does not affect near-optimality, pausing the newest requests suffices (§6.2).

We evaluate BigRabbit on the 125B-parameter Qwen3.8-Flash-Next [41] across three consumer GPUs and three quantization levels, and test generality on models from 35B (Qwen3.6-35B-A3B) to 320B parameters (GLM-5.3-Flash).
Its online schedule averages only 1.4% more decode time than an offline LP schedule that knows request lengths in advance, and it delivers up to 1.75×× the decode throughput of Strata [35], a highly optimized open-source baseline, on coding-agent and long-reasoning workloads.
On a multi-agent 3D-scene build (Figure 2), it finishes in 15.9 min, against 18.0 min for tuned Strata and 46–104 min (up to 6.58×× slower) for FreeToken [19], llama.cpp [32], and Ollama [37].

In summary, we contribute (1) a principled performance model of offloaded MoE serving with a provably unique optimum that greedy tracking nearly attains (§4); (2) an online learning algorithm that tracks this optimum (§5); and (3) the design and implementation of BigRabbit (§6, §7).

### 2  Background and Motivation

Figure 3: Expert offloading creates a moving interior peak. Across models and GPUs under (a, b) combined CPU–PCIe and (c, d) PCIe-only execution, optimal batch size spans 2–48, drops 2–4×× at 30K context, and penalizes under- or over-batching by up to 6.3×× and 3.0××.

#### 2.1  GPU Memory in LLM Serving

LLM inference stores model weights and per-request state in device memory for higher serving throughput, alongside temporary activations and execution buffers. Model weights are shared across requests and occupy a fixed memory footprint for a given model and quantization. Per-request state consists primarily of the KV cache, which retains prior tokens’ key and value projections for reuse during decoding. Under full attention, the KV cache footprint grows linearly with both the number of active requests and their context lengths. Recent hybrid architectures also include recurrent layers such as Gated DeltaNet [54], whose per-request state has a fixed size independent of context length. When all weights fit in GPU memory, they consume a fixed share of capacity, and the remaining space bounds how much request state the GPU can hold. Datacenter engines therefore batch as many concurrent requests as this remaining memory allows, amortizing shared step costs to maximize GPU utilization [56, 27]. In local serving, however, frontier models often exceed device memory altogether and must be served by offloading weights to host memory.

#### 2.2  MoE Serving and Expert Offloading

Mixture-of-experts models make such local offloading practical by replacing dense feed-forward layers with sparse expert networks, where a router activates only a small subset of experts per token. For example, Qwen3.8-Flash-Next has 48 MoE layers with 512 experts per layer, routing each token to 10 experts and activating only 6B of its 125B parameters [41]. Because each token touches only a small fraction of the weights, local MoE serving engines keep full expert weights in host memory or storage and maintain an on-GPU expert cache rather than streaming entire layers [53, 32, 60, 55]. Cached experts execute directly on the GPU; on a cache miss, the engine either fetches the missing expert over PCIe [32, 53] or executes it on the CPU [10, 48, 53]. Because PCIe and CPU memory bandwidth are far lower than GPU memory bandwidth, serving misses dominates decode step time, making expert-cache capacity the primary determinant of decode throughput.

#### 2.3  Why Offloading Breaks LLM Batching

Offloading changes what spare GPU memory means.
In datacenter serving, memory left over after request state sits idle, so filling it with more requests is almost always the right call.
Under expert offloading, that same memory holds cached experts, and admitting a request is no longer free.
The request in fact costs twice: its tokens activate additional experts, while its state takes away the very memory that would cache them (Figure 2b).
Since batching still amortizes shared per-step work, throughput first rises with batch size and then falls.

Our measurements on real testbeds bear this out (Figure 3).
Decode throughput peaks at an interior batch size, anywhere from 2 to 48 depending on the model and GPU.
Missing the peak is costly in either direction: under-batching loses up to 6.3×× to underutilization, and over-batching loses up to 3.0×× to cache thrashing.
Nor does the peak stay put: as contexts lengthen from 1K to 30K tokens, growing request state squeezes the expert cache and cuts the optimal batch size by 2–4××.

Local serving workloads easily exceed this moving peak.
When a small team shares one workstation [7, 46, 1] and coding sessions fan out parallel subagents [21, 38, 3], the number of requests ready at once is well above the optimal batch size.
Yet existing local engines have no principled runtime policy for how many of them to admit.
Strata defaults to serial serving after observing an 11%–24% throughput drop under parallel execution [35], while the concurrent modes of other engines rely on static slot limits with max-context reservation [32, 37, 19].
Recent offloading systems recognize that memory allocation must adapt as contexts grow [16, 53] and that shared GPU memory needs admission control [49], but none determines the optimal runtime concurrency.

Takeaway. Running too few requests underutilizes the GPU, running too many thrashes the expert cache, and any static batch setting breaks as contexts grow.

### 3  BigRabbit Overview

BigRabbit maximizes the decode throughput of offloaded MoE serving by keeping the running batch right-sized as the memory held by active requests changes.
It does so with a closed control loop of three components (Figure 4): a concurrency learner that sets the target batch size, a scheduler that enforces it, and a worker that executes each batch and manages memory.

Workflow.
Requests wait in a queue.
1⃝ Once per round of decode steps, the learner uses the performance model (§4) and the worker’s reports to update the target batch size.
2⃝ Before each decode step, the scheduler compares the running batch with this target.
If the batch is too small, it resumes paused requests and then admits queued ones; if it is too large, it pauses the most recently admitted requests.
3⃝ The worker executes the step and reports its batch size, cache capacity, and miss count.
It keeps all expert weights in host memory and shares one GPU memory pool between request state and the expert cache: a missing expert is fetched over PCIe or run on the CPU, and a paused request’s state moves to a host state tier, freeing its GPU memory for the expert cache.

This loop is only as good as the target it computes and the cost of enforcing that target.
Realizing it therefore raises three challenges, which the next three sections address in turn.

Challenge 1: Finding an optimum that depends on unpredictable routing.
An offline sweep cannot find the best batch size: it depends on which experts future tokens activate and moves as contexts grow.
Our insight is that the engine need not predict routing: two workload parameters, expert popularity skew and within-request reuse, determine expected misses and yield a step-time model with a unique optimal batch size (§4).

Challenge 2: Tracking the optimal batch size online without sacrificing throughput.
The optimal batch size is unknown beforehand and shifts as contexts grow.
We recognize that these shifts follow observable request memory, while the two unknown workload parameters are insensitive to context length.
Refining them online with cheap probing of adjacent batch sizes keeps BigRabbit near peak throughput at negligible overhead (§5).

Challenge 3: Changing the batch without paying for it.
Each batch change moves GPU memory between request state and the expert cache.
Static partitions strand memory,
and evicting a request discards its context.
BigRabbit instead remaps physical GPU blocks under fixed virtual addresses and parks paused requests in host memory (§6).

Figure 4: BigRabbit architecture. In this example, the target batch size falls from four to three: the scheduler pauses Request 4, and its GPU memory is lent to the expert cache.

### 4  Performance Model and Optimal Batch Size

Goal. We seek the batch size that maximizes decode throughput when request state and the expert cache share GPU memory.
Modeling the decode step time as a function of the batch size kk yields three results:

∙ 
Two parameters predict misses (§4.1–§4.2). Routing is unpredictable, but expert popularity skew (α) and within-request reuse (β) determine the expected misses of an LRU expert cache.

∙ 
The optimum is unique and moves predictably (§4.3, Theorem 1). A larger batch amortizes the shared step cost but shrinks the expert cache, so per-token decode time has a single minimum, the concurrency peak, which falls as contexts grow.

∙ 
Following the peak needs no lookahead (§4.4, Theorem 2). Total request memory across all decoded tokens is the same under every schedule, so for long jobs, keeping each step at its peak stays within a mixing gap of 0.06–0.90% of an offline schedule that knows all request lengths.

Online control thus reduces to learning (α,β)(,) (§5).

Throughout, we call the batch size kk the concurrency, the number of requests that decode one token each in a step, and memory is counted in slots, one slot holding one expert. Our formal derivations and proofs are in Appendices A–C.

#### 4.1  The Step Time Model

Our first goal is to express the time of one decode step as a function of the batch size.
In each decode step, kk running requests advance by one token through every layer: running attention and dense projections, routing tokens to experts, serving uncached experts from host memory, and executing the experts. Following prior MoE performance models [8, 63, 61], we decompose one step’s time TstepT_{step} into three stages, each scaling with batch size kk as follows:

∙ 
Non-expert work (Tnon​-​expertT_{ {non-expert} }) combines a fixed per-step cost (kernel launches and shared dense weights) with a per-request cost linear in kk (request-state reads and token sampling) [8, 63].

∙ 
Expert execution (Texpert,execT_{expert,exec}) runs the step’s experts from GPU memory. We assume that, at the small batches of local serving, GPU expert execution is memory-bandwidth bound [61], so reading an expert’s weights takes roughly a fixed time dd shared by all tokens routed to it. This stage therefore contributes a cost d​DdD proportional to the number of distinct activated experts DD, counted across all layers, plus small fixed launch and per-request overheads.

∙ 
Cache-miss overhead (TmissT_{miss}) is the extra step time spent serving, from host memory, the XX activated experts that are missing from the GPU cache, also counted across all layers. Across layers, it adds a fixed per-layer dispatch overhead plus a miss penalty π per missed expert.

Each stage contributes a fixed per-step overhead, and the first two contribute linear per-request costs. Grouping like terms across stages, summing all fixed overheads into t0t_{0} and all per-request costs into c​kck, gives

| Tstep=t0⏟fixed+c​k⏟per request+d​D​(k)⏟per expert+π​X​(k,C)⏟misses.T_{step}={t_{0} }_{fixed}+{ck}_{per request}+{dD(k)}_{per expert}+{(k,C)}_{misses}. |
| (1) |
Here CC is the expert-cache capacity. Both DD and XX grow with the batch size kk, and XX also grows as CC shrinks (§4.2).
The term t0+d​Dt_{0}+dD is the shared step cost: requests in the batch share both fixed launches and the weights of experts they activate in common, so per decoded token this cost falls as the batch grows, whereas the per-token miss cost π​X/k/k rises.
§4.3 resolves this trade-off.

Miss penalty.
The machine constants t0t_{0}, cc, dd, and π can be calibrated once per hardware platform.
The miss penalty π depends on how misses are served.
Under pure PCIe, every missed expert is fetched over PCIe at tPt_{P} per expert, so π=tP=t_{P}.
Under combined CPU–PCIe execution, missed experts are split between CPU compute (at tCt_{C} per expert) and PCIe transfer so that both finish together, and their service rates add:

| 1π=1tP+1tC.{1}={1}{t_{P} }+{1}{t_{C} }. |
| (2) |
With the hardware constants calibrated, predicting TstepT_{step} from Eq. (1) reduces to determining the two remaining unknowns: the distinct expert count DD and the cache-miss count XX, which depend on token-to-expert routing and, for XX, the GPU cache capacity CC.

#### 4.2  The Expert Cache Miss Model

Our goal here is to predict the two unknowns left by §4.1, the distinct experts DD and the misses XX of a decode step, without knowing which experts future tokens will use.

Default expert cache policy.
We assume that the expert cache evicts in least-recently-used (LRU) order, the policy that the latest serving engines, such as FreeToken and llama.cpp, implement, and that the cache is in a steady state, having settled after the last batch change.
Only XX depends on this policy; another would need its own miss law in place of Eq. (4).

Under LRU, a known sequence of expert accesses would determine DD and XX exactly, but each token’s experts are selected on the fly by learned gating networks, so future routing cannot be predicted.
As previewed, the model does not need the sequence, only its statistics: how unevenly experts are used, and how much a request reuses its own experts.
Given these, an LRU cache behaves like a sliding window over the most recent decode steps, and a step misses exactly the experts it activates outside that window.

We formalize this in four steps.
(1) MoE experts are not equally popular [23, 30]: as in the independent reference model [2, 14], each of the model’s WW experts (over all layers) has its own activation rate per token, with mean ρ, approximately the fraction of experts that a token activates.
(2) We approximate these rates with a Gamma distribution of shape α>0>0 [18, 13]; a smaller α means more skew.
(3) Consecutive tokens of one request reuse experts more than tokens of different requests. Following the working-set model [12], TT consecutive steps of one request act like TβT^ independent tokens (β∈(0,1)(0,1)); a smaller β means stronger reuse.
(4) Following Che’s approximation [9], the LRU cache holds the experts used in the most recent steps, and a step misses any activated expert beyond them.

Steps (1)–(3) give the working set U⁡(k,T)=W⁡[1−(1+ρ​k​Tβ/α)−α]U(k,T)=W[1-(1+^/)^{-}], the expected number of distinct experts that kk requests activate in TT consecutive decode steps (Appendix A.1). Under light load, nearly every activation hits a new expert and UU grows as ρ​W​k​Tβ WkT^; under heavy load, it saturates at WW. Only α and β depend on the workload and are fitted online (§5); more skew or stronger reuse increases overlap across tokens and shrinks UU.

#### Model 1 (Expert misses).

Under steps (1)–(4), an LRU cache of CC slots holds the experts activated during the most recent TCT_{C} steps, where the cache window TCT_{C} satisfies

| U⁡(k,TC)=C.U(k,T_{C})=C. |
| (3) |
A decode step activates D⁡(k)=U⁡(k,1)D(k)=U(k,1) distinct experts in expectation and misses those outside the window, giving expected misses

| X⁡(k,C)=U⁡(k,TC+1)−C.X(k,C)=U(k,T_{C}+1)-C. |
| (4) |
Here U⁡(k,TC+1)U(k,T_{C}+1) counts the distinct experts touched over the last TCT_{C} steps and the current step; subtracting the CC cached experts leaves those the current step must serve from host memory. A larger batch kk or a smaller cache CC shortens the window TCT_{C} and thus raises misses. Across eight recorded-route workloads spanning Qwen3.8-Flash-Next and Qwen3-Next (chat and coding-agent traces), fitting the two parameters on half of each workload’s requests yields a cross-validated error of 5.6–11.7% (mean 7.5%) in predicted misses against per-step LRU replay. With DD and XX in hand, Eq. (1) gives the step time for any batch size and cache capacity, which §4.3 now optimizes.

Figure 5: Time per decoded token vs. batch size. (a) The model of Theorem 1: the total is the sum of the shared step time per token, which falls as the batch grows, and the cache-miss time per token, which rises; its minimum is the concurrency peak. (b)–(c) Measured on a real machine (RTX 5090, UD-IQ2_XS), the time per token follows the model.

#### 4.3  The Concurrency Peak

Our goal is to find the batch size that maximizes decode throughput and to show that it is unique.
Since each decode step yields one token per running request, this is the batch size kk that minimizes the expected decode time per token. Let MM be the GPU memory shared by request state and the expert cache, and x¯{x} the mean memory held per running request, which grows with context length; the expert cache is then left with C=M−k​x¯C=M-k{x} slots.

#### Model 2 (Per-token decode time).

Substituting D⁡(k)D(k) and X⁡(k,C)X(k,C) from Model 1 into Eq. (1) with C=M−k​x¯C=M-k{x} gives the expected decode time per token g⁡(k,x¯)=Tstep​(k,M−k​x¯)/kg(k;{x})=T_{step}(k,M-k{x})/k:

| g⁡(k,x¯)=t0+d​D​(k)k⏟shared step cost(decreasing)+c⏟per request+π​X​(k,M−k​x¯)k⏟cache-miss cost(increasing).g(k;{x})={ {t_{0}+dD(k)}{k} }_{ {subarray}{c}shared step cost\\
(decreasing){subarray} }+{ { {t_{0} }{k} }c}_{per request}+{ {(k,M-k{x})}{k} }_{ {subarray}{c}cache-miss cost\\
(increasing){subarray} }. |
| (5) |
The batch size we seek minimizes g⁡(k,x¯)g(k;{x}) (Figure 5a).

Intuition: These opposing trends yield a single minimum whenever the fixed step overhead t0t_{0} is large enough.
The condition is needed because the two parts of the shared step cost fall differently.
The expert part, d​D​(k)/kdD(k)/k, falls slowly at small batches, where requests rarely share an expert, and can fall more slowly than the cache-miss cost rises; if it dominated, gg could rise at small batches and fall again once requests share more, giving more than one trough.
The fixed part, t0/kt_{0}/k, falls steeply at small batches, so a large enough t0t_{0} keeps gg decreasing there until misses outweigh the savings for good.
We state this requirement as t0≥d​Dmint_{0}≥ dD_, where the threshold DminD_ is a number of expert reads that depends only on the model size and the two workload parameters.

For the analysis, we treat kk as continuous and use the continuum form of Model 1 (Appendix B); the best integer batch size is adjacent to the continuous minimum.

#### Theorem 1 (Existence and uniqueness of the concurrency peak).

Under Model 2 with the continuum form of Model 1, if t0≥d​Dmint_{0}≥ dD_, the per-token decode time g⁡(k,x¯)g(k;{x}) is strictly unimodal in kk on (0,M/x¯)(0,M/{x}) with a unique minimum k⋆​(x¯)k^({x}), the concurrency peak, at which decode throughput is highest. Moreover, k⋆​(x¯)k^({x}) strictly decreases as x¯{x} grows.

On our recorded workloads on the RTX A6000, the measured t0t_{0} is at least 10 times d​DmindD_ (at most 1.1 ms vs. t0=11.3t_{0}=11.3 ms). The closed form of DminD_ and the full proof of Theorem 1 are in Appendix B.

Because k⋆​(x¯)k^({x}) strictly decreases as x¯{x} grows, the peak shifts
during serving: it rises when a request with less memory than the batch mean
enters and falls as running contexts lengthen (Figure 5b–c).

#### 4.4  Following the Concurrency Peak

Theorem 1 gives the best batch size for a single decode step. Our goal here is to show that this is all a scheduler needs: holding every step at its peak, with no planning ahead, is near-optimal for the whole workload. Consider a long job of NN bounded-length requests. Let TpeakT_{peak} be the total decode time of any schedule that keeps every step at its peak, and ToptT_{opt} that of the best offline schedule, which knows all request lengths in advance (but not expert routing) and may admit, pause, and resume requests in any order. Let g⋆​(x¯)=mink⁡g⁡(k,x¯)g^({x})=_{k}g(k;{x}) be the per-token cost at the peak.

#### Theorem 2 (Near-optimality of peak following).

For any δ>0>0 and NN sufficiently large,

| TpeakTopt≤1+εmix+δ,εmix=g¯​(⟨x⟩)g¯​(⟨x⟩)−1,{T_{peak} }{T_{opt} }≤ 1+_{mix}+,_{mix}={ {g}( x)}{ {g}( x)}-1, |
| (6) |
where ⟨x⟩ x is the token-weighted mean request memory across the job’s NtokN_{tok} decoded tokens, and g¯{g} and g¯{g} are the lower convex and upper concave envelopes of g⋆g^ on the job’s request-memory range [xmin,xmax][x_,x_].

The intuition is a conservation law: each decoded token holds its request’s memory whichever step decodes it, so the total request memory over all decoded tokens is the same for every schedule, and a schedule can only choose which requests decode together. If g⋆g^ were linear, every peak-following schedule would therefore take the same time, and none could finish faster. An offline schedule can gain only from the curvature of g⋆g^, which the mixing gap εmix_{mix} measures; it is at most g⋆​(xmax)/g⋆​(xmin)−1g^(x_)/g^(x_)-1. Across our workloads and hardware setups, εmix_{mix} ranges from 0.06% to 0.90%, and online peak following averages only 1.4% more total decoding time than the offline routing-unknown LP schedule (§8.3).

Following the peak is thus near-optimal regardless of admission order, even for a first-come, first-served scheduler with no knowledge of future arrivals or output lengths. BigRabbit’s concurrency learner (§5) therefore needs only to learn the two workload parameters and track k⋆​(x¯)k^({x}).

### 5  Online Concurrency Control Algorithm

Theorem 2 shows that keeping each decode step at its current peak k⋆​(x¯)k^({x}) suffices for near-optimal whole-job throughput, without knowing future arrivals or output lengths. In practice, however, k⋆​(x¯)k^({x}) shifts continuously as running contexts grow or finish.
Our performance model (§4) reduces tracking this moving peak to learning just two parameters. Hardware constants (t0,c,d,π)(t_{0},c,d,) are calibrated once per platform, and the running requests’ mean memory x¯{x} (hence cache capacity C=M−k​x¯C=M-k{x}) is observed at every step. Only the two workload parameters (α,β)(,) of Model 1 must be learned online, and they are insensitive to context length. Once the concurrency learner fits (α,β)(,) from execution feedback, it recomputes the target batch size directly from Eq. (5) each round as x¯{x} shifts, without re-learning or re-searching from scratch.

Round-based observations.
After each decode step, the worker reports the batch size kk, cache capacity CC, and miss count XX.
The learner updates the target concurrency k^{k} only after each round of SS steady decode steps (S=128S=128 by default), excluding initial cache warm-up and decode steps right after a batch change when the cache is not yet steady.
Updating once per round instead of every step averages out per-step routing noise, avoids frequent pauses and resumes, and keeps parameter fitting off the decode path.
At round end, the learner averages the round’s cache capacity C¯{C} and misses X¯{X} into a round summary (k,C¯,X¯)(k,{C},{X}) and merges it into one step-weighted summary per measured batch size.

Initialize and follow.
The learner runs in two phases (Algorithm 1, where shaded lines compute the target analytically).

In Phase 1 (Initialization), the learner serves the first m≥2m≥ 2 steady rounds at well-separated feasible batch sizes that leave room for the expert cache. For example, they can be chosen via simple geometric or arithmetic spacing (Appendix D.1).

In Phase 2 (Follow), after each steady round the learner updates the summary for kk and refits (α^,β^)(,) by minimizing the step-weighted squared log-error between Model 1 and observed mean misses.
Using the current mean request memory x¯{x}, it evaluates g^{g} via Eq. (5) and selects the optimal feasible batch size k^{k}, lowering concurrency as contexts grow (Theorem 1).
Two safeguards keep the fit accurate.
Bounded stepping restricts k^{k} to at most one batch size outside the measured range [kmin,kmax][k_,k_] to prevent uncalibrated extrapolation.
ε-probing runs an adjacent batch size k^±1{k} 1 with probability ε, keeping observations on both sides of the peak instead of piling every round onto a single batch size.

Algorithm 1 Online concurrency learner.

Parameters: constants (t0,c,d,π)(t_{0},c,d,); pool MM; round length SS; init rounds mm; probe rate ε.
Input: after each steady round, batch size kk, mean cache capacity C¯{C}, mean misses X¯{X}, and running mean request memory x¯{x}.
Output: target batch size k^{k} for the next round.

Why the learner tracks the peak at low cost.
Three properties from §4 make this lightweight learner effective (Appendix D.1).
First, it estimates only two workload parameters, which stay fixed while the workload distribution is stationary, and observations accumulate across rounds.
Second, because the fitted cost g^​(k,x¯){g}(k;{x}) is unimodal (Theorem 1), its minimum is the only batch size where the learner can settle, matching the true peak k⋆​(x¯)k^({x}) to the extent that the fit is accurate.
Third, like any smooth curve near its minimum, g⁡(k,x¯)g(k;{x}) has a flat trough: batch sizes next to k⋆​(x¯)k^({x}) incur almost the same per-token cost, keeping both ±1 1 probes and minor fitting errors cheap. Probing at k⋆±1k^ 1 with probability ε adds only ε times the mean excess cost of those two neighbors; on the RTX A6000, measured per-token times from k⋆−1k^-1 to k⋆+2k^+2 stay within 1.7% of the optimum, so ε=0.2=0.2 adds at most 0.34% overhead on average.

### 6  Unified Memory Management and Request Scheduling

The learner (§5) sets a target batch size k^{k}, but that target yields throughput only if two things hold: the expert cache receives all the memory that requests do not use, as §4 assumes, and changing the batch is cheap. A unified GPU memory pool provides the first (§6.1), and a scheduler backed by a host state tier provides the second (§6.2).

#### 6.1  Unified GPU Memory Pool

BigRabbit manages the expert cache and request state inside a single GPU memory pool, in which running requests occupy only the memory their current contexts need and the rest is lent to the expert cache. Built on CUDA virtual memory management (VMM) [36], BigRabbit applies the OS virtual-memory abstraction to GPU tensors: it keeps each tensor’s virtual address and layout fixed while dynamically reassigning the underlying physical memory between the expert cache and request state.

Structure.
BigRabbit organizes GPU memory management into three layers: engine index tables, per-tensor virtual address ranges, and shared physical blocks (Figure 6).

Figure 6: Unified memory pool. (a) Index tables locate slots and KV pages; (b) fixed virtual ranges map dynamically to (c) shared physical blocks.

At initialization, BigRabbit allocates the pool’s entire GPU memory budget as equal-sized physical blocks matching the device’s minimum VMM allocation granularity (e.g., 2 MiB on the RTX A6000; Figure 6c), so blocks can be redistributed during serving without driver-level allocations or frees. In parallel, each tensor reserves a separate contiguous virtual address range sized for its maximum capacity (Figure 6b). Because address reservation consumes no physical memory, components do not need to split the GPU memory budget in advance.

Above the virtual address ranges, engine index tables locate the logical units accessed by GPU kernels (Figure 6a): an expert table maps each expert to its cache slot (holding one expert’s weights) or marks it absent, while each request’s KV page table lists the fixed-token pages holding its keys and values, as in PagedAttention [27]. Recurrent layers such as Gated DeltaNet [54] follow the same layout, pairing reserved state-tensor address ranges with a request-to-slot table for each request’s fixed-size state.

To coordinate sharing across tensors, the pool tracks which physical block backs each block-sized virtual region and counts how many logical units occupy it. Because a unit may span multiple blocks or share a block with other units, a block becomes free for reassignment once all units mapped to it are released. Transferring capacity from the expert cache to the KV cache then requires only unmapping a reclaimed block from an expert tensor and mapping it into a KV tensor, changing physical backing without copying data or altering either tensor’s address.

Lending and reclamation. Lending:
The expert cache always retains a floor equal to one layer’s experts so that all experts activated by a layer can coexist during execution; all slots above this floor are borrowed and reclaimable. After each batch transition (admission, pause, resume, or completion), the pool lends any remaining free physical blocks to the expert cache, which manages residency with LRU replacement (§4) and populates newly lent slots on demand as experts are loaded. To avoid repeated expert eviction and remapping on the decoding path, BigRabbit keeps one free physical block per running request as headroom for near-term KV-cache growth.

Reclamation:
When request state grows, the pool allocates first from available free blocks (including per-request headroom and recently released blocks not yet lent to the cache). Only when free blocks are exhausted does it reclaim borrowed expert slots, taking just enough to satisfy the allocation so warm cached experts are preserved. Reclaiming an expert slot requires no writeback, because host memory holds complete copies of all expert weights.

Compatibility and cost. Fixed virtual address ranges let BigRabbit change physical memory placement while preserving the contiguous tensor layouts expected by GPU kernels. A common approach manages shared pages through a software page table, forcing kernels to chase page indices and requiring custom paged implementations [27, 16]. BigRabbit instead pushes physical remapping below the kernel interface, so existing expert kernels keep their native address calculations across all quantization formats without needing paged rewrites.

Keeping tensor addresses fixed also preserves CUDA graph replay. The engine captures decoding graphs with fixed tensor pointers and layouts, then replays them across subsequent steps. Because resizing the expert cache or KV cache only maps or unmaps physical blocks within reserved address ranges outside graph replay, dynamic memory reallocation never requires updating or recapturing CUDA graphs.

This virtual-memory indirection incurs minimal overhead: across an 8.69 s decoding window on the RTX A6000, host-side mapping management (including synchronization with prior GPU accesses) takes 125 ms (1.4%), and block-granularity rounding leaves only 0.04% of the pool unused.

#### 6.2  Scheduler

Before each decode step, BigRabbit’s scheduler enforces the target concurrency k^{k} by pausing, resuming, or admitting requests and assembling the next batch for the worker. To keep batch changes cheap and protect the steady-state expert cache, it pairs a host-memory state tier with isolated prefill waves.

Pausing and the host state tier.
When the number of running requests exceeds k^{k}, the scheduler pauses the most recently admitted requests (e.g., Request 4 in Figure 4). This simple rule suffices because Theorem 2 (§4.4) shows that following the per-step peak approximates the offline optimum regardless of admission order, removing any need for global request reordering. To avoid recomputing paused contexts, the worker offloads a paused request’s state to a host state tier
and lends the released GPU blocks to the expert cache; a paused state is discarded and recomputed upon resumption only if host memory is exhausted. On the RTX A6000, a pause–resume pair costs a fixed 67–70 ms plus about 4.4–5.7 ms per thousand tokens of context, with most resume latency coming from reclaiming blocks from the expert cache instead of copying request state. Across full runs, pauses and resumes account for only 0.1–1.7% of total runtime.

Admission and resumption.
When running concurrency falls below k^{k}, the scheduler prioritizes requests that have already begun decoding, then admits waiting requests in arrival order. Before resuming or admitting a candidate, it verifies that the combined request state fits in GPU memory without encroaching on the expert cache’s one-layer floor. For any request whose state already resides in the host state tier,
the worker restores it to GPU memory and begins decoding immediately; otherwise, it enters the prefill path.

Prefill.
To minimize prefill’s disruption to decoding, BigRabbit isolates long prompts so they avoid stalling running requests and limit perturbation to the steady-state expert cache (§4, §5).
Unlike decode steps, which touch only a small subset of experts per layer, long prompts activate nearly every expert regardless of cache capacity.
They therefore face no trade-off between concurrency and cache size: streaming each layer’s full expert set once and amortizing the transfer over batched prompt tokens is faster, whereas mixing long prompts into decode steps would flush hot cached experts.
BigRabbit confines long prompts to separate prefill waves, loading each layer’s experts once to process the batched prompts alongside one piggybacked decode token per running request, so decoding avoids stalls and pure decode steps between waves see minimal cache perturbation.
When GPU execution memory and the host state tier permit, a wave also prefills queued requests ahead of admission and buffers their state in host memory until the scheduler admits them.

Short prompts, such as an agent turn with only a few uncached tokens after a prefix-cache hit, resemble decode steps in expert demand and are processed inline with decoding using on-demand expert loading.
Specifically, prefilling nn tokens with qq experts selected per token in a layer of EE experts makes n​qnq routing selections; under uniform random routing, E​ln⁡(2​E)E(2E) selections leave fewer than one expert unselected (0.50.5 in expectation), marking the point where full-layer wave loading wastes little.
The scheduler therefore takes the on-demand path whenever n​q<E​ln⁡(2​E)nq<E(2E) to fetch only missed experts and avoid unnecessary full-layer transfers.

### 7  Implementation

BigRabbit builds on FreeToken [53] (which draws on mini-SGLang [34], SGLang, and vLLM). Our three components comprise roughly 12,900 lines of code (10,100 new or modified, 2,700 retained): 730 lines of Python in the concurrency learner, 2,900 in the scheduler, and 9,200 lines of Python, CUDA, and C++ in the worker. The learner and scheduler run in the engine’s process and thread without RPC.

Memory safety.
Because CUDA VMM mappings are not stream-ordered and unmapped accesses fault, safe dynamic remapping alongside CUDA graphs and asynchronous prefetching requires two pool invariants.
Map before use: before launching a decode step, the pool acquires and maps all required blocks all-or-nothing and routes padding rows in captured CUDA graphs to permanently mapped sentinel pages and slots.
Reclaim after use: released blocks remain mapped until expert-table entries are invalidated and CUDA events confirm that all prior GPU accesses and ordered prefetches have finished.

Overhead.
The concurrency learner takes 20–25 μ of CPU time per decode step and 4–15 ms to refit per round, totaling about 0.04% of decoding time.

### 8  Evaluation

We evaluate BigRabbit extensively and show that:

∙ 
Faster end to end (§8.2). With 64 concurrent sessions, BigRabbit delivers up to 1.75×× the decode throughput of the strongest baseline and up to 2.9×× lower P95 completion time, and it finishes a multi-agent build 1.14–6.58×× faster than the baselines.

∙ 
Near-optimal scheduling (§8.3). Without knowing request lengths or expert routes, BigRabbit averages only 1.4% more total decode time than an offline schedule that knows all lengths in advance, as Theorem 2 predicts.

∙ 
Each mechanism contributes (§8.4). The unified memory pool, online scheduling, and wave prefill add 1.47××, 1.33××, and 1.15××, for 2.25×× higher decode throughput together.

| GPU |
| CPU (cores) |
| PCIe (GB/s) |
| Expert weights in GPU memory |
| VRAM (GB) |
| BW (GB/s) |
| Link |
| H2D |
| UD-IQ2_XS |
| UD-IQ3_XXS |
| UD-IQ4_XS |
| RTX 4090 |
| 24 |
| 1,008 |
| i9-14900KF (8P+16E) |
| Gen4, 31.5 |
| 18.4 |
| 34.2% |
| 29.8% |
| 24.6% |
| RTX 5090 |
| 32 |
| 1,792 |
| 2×× EPYC 9135 (2××16) |
| Gen5, 63.0 |
| 57.1 |
| 56.1% |
| 47.9% |
| 39.1% |
| RTX A6000 |
| 48 |
| 768 |
| 2×× EPYC 7313 (2××16) |
| Gen4, 31.5 |
| 26.7 |
| 95.5% |
| 81.0% |
| 66.7% |
Table 1: Testbed. Nominal GPU VRAM/bandwidth, PCIe link/measured H2D bandwidth, and initial GPU expert-weight share.

#### 8.1  Experimental Setup

Models and hardware.
We use Qwen3.8-Flash-Next (125B parameters) at three GGUF quantizations on an RTX 4090, an RTX 5090, and an RTX A6000 (Table 1).
These nine settings span the offloading regimes: with no requests running, GPU memory holds 24.6% (RTX 4090, UD-IQ4_XS) to 95.5% (RTX A6000, UD-IQ2_XS) of the expert weights.
For generality, we also evaluate GLM-5.3-Flash (UD-IQ2_XXS) and Qwen3.6-35B-A3B (FP8).

Workloads.
(1) Coding-agent trajectories from SWE-rebench [6], with growing context across sequential calls; (2) AIME long reasoning, comprising AIME 2025 solutions averaging 16.3K output tokens with a 70.8K maximum; (3) WorldBuild Bench [51], with eight parallel agents; and (4) ShareGPT [42] for short chat. We keep requests queued under sustained load, which tests batching control rather than single-request speed.

Baselines.
We compare BigRabbit end-to-end against four local engines: Strata 0.2.11 [35], a highly optimized open-source local MoE engine with over 450 contributors and the best-performing baseline; FreeToken 0.2.2 [53, 19]; llama.cpp build b12590 [32]; and Ollama 0.40 [37]. All engines run the same checkpoints without speculative decoding; unless noted, BigRabbit uses combined CPU–PCIe execution (§4.1).

To isolate scheduling effects (§8.3), we implement three existing policies inside BigRabbit. One at a time serves requests serially, the default in Strata, llama.cpp, and Ollama. Max-context reservation fixes concurrency and preallocates the maximum context per slot, as all four engines do. Memory-greedy follows vLLM’s continuous batching [27], admitting requests until the expert cache reaches its minimum floor. We also evaluate two offline LP schedules (Appendix D.2) computed with known request lengths and executed on real hardware: Best (routing unknown) uses the fitted miss model, while Best (routing known) also uses recorded expert routes.

Figure 7: End-to-end engine comparison: Coding-agent (top) and AIME (bottom) decode throughput (↑) and completion time (↓). Bars overlay default (solid) and tuned (dashed) runs (hatched); labels show BigRabbit speedup over best baseline.

#### 8.2  End-to-End Comparison

Concurrent sessions on a shared machine.
 We verify that the full BigRabbit engine serves many concurrent sessions on one machine faster than existing local engines without sacrificing request latency. We run 64 closed-loop sessions with a 131,072-token limit on the coding-agent and AIME workloads, measuring steady-state decode throughput alongside mean and P95 request completion time, which includes admission delay. For AIME, we sample a mid-run window to capture long-context decoding. We evaluate each baseline twice, with its default concurrency and a tuned value: the power of two that yields the highest decode throughput in 3 min trials, each with 1 min of warm-up and 2 min of measurement.

BigRabbit achieves higher decode throughput than every baseline in all but one setting, and on coding agents it also lowers mean (Figure 7) and P95 completion time.
Strata fixes concurrency and reserves a full context per slot, whereas BigRabbit sizes the batch to the memory footprint of active requests and lends the remaining capacity to the expert cache. On coding agents (Figure 7, top), BigRabbit improves decode throughput over Strata, the strongest baseline, by 1.39×× on average and up to 1.75××, while reducing mean completion time by 1.16–1.83××. Its P95 completion time is 1.2–2.9×× lower than that of FreeToken, the best baseline at P95, and 1.4–3.1×× lower than Strata’s, so BigRabbit keeps its lead at the tail despite pausing requests. Speedups are largest on RTX A6000, the GPU with the most memory, where BigRabbit sustains more than 20 concurrent requests, compared with about 8 on RTX 4090 and 10–13 on RTX 5090. On AIME (bottom), long contexts lower optimal concurrency and reduce the speedup to 1.27×× on average and up to 1.60×× over the best baseline. The one loss is AIME on RTX 5090 at UD-IQ4_XS, where initial residency is 39.1% and batching headroom is limited: the gain from batching does not outweigh Strata’s faster base execution, and BigRabbit reaches 0.93×× Strata’s decode throughput.

Manually tuning baseline concurrency does not close this gap and is unreliable (Figure 7). Tuning improves Strata’s coding-agent throughput by 10%–18%, yet degrades llama.cpp in every setup because the concurrency chosen in short trials is no longer optimal over a full run. Tuning decode throughput alone can also hurt latency. On RTX 5090 at UD-IQ2_XS, running Ollama with four slots raises decode throughput from 60.1 to 212.1 tokens/s, but cuts prefill throughput from 1,078 to 568 tokens/s and increases mean coding-request completion time from 554 to 873 s.

Multi-agent task completion.
 We replay a WorldBuild Bench 3D-scene build on RTX 5090 (UD-IQ2_XS): eight parallel agents issue 953 requests over 48 steps, with 24K-token median prompts and 60-token median outputs. Baselines are serial Strata, four-slot tuned Strata and FreeToken, and six-slot tuned llama.cpp and Ollama.

BigRabbit finishes the build first, in 15.9 min (Figure 2), against 18.0 min for tuned Strata (1.14××), 22.8 min for serial Strata (1.44××), and 46–104 min for FreeToken, llama.cpp, and Ollama (2.88–6.58××). Strata loses its time outside decoding: its four-slot mode decodes each request faster (3.9 vs. 6.7 s) but spends 4.6 s in queueing and prefill (vs. 0.7 s), while its serial mode leaves up to seven agents idle.

Figure 8: Batching policy comparison: Requests decoding over time under each policy; time-axis markers indicate completion.

#### 8.3  Scheduling Quality

We now isolate the scheduler from the rest of the engine, first on steady workloads and then on a shifting one.

Steady workloads: online versus offline optimal.
We empirically test Theorem 2, which shows that following the peak at every step keeps total decode time close to that of an offline schedule that knows every request length. Holding all else fixed, we vary BigRabbit’s batching policy across three GPUs; RTX 4090 and RTX A6000 use UD-IQ3_XXS quantization, and RTX 5090 uses UD-IQ2_XS. Each GPU runs two workloads: 128 simultaneous ShareGPT requests and 512 coding-agent requests in 64 trajectories of eight sequential calls. In these six settings, BigRabbit closely tracks the offline schedules without knowing request lengths or expert routes; Figure 8 plots requests decoding over time under each policy. BigRabbit averages 1.4% higher total decode time than Best (routing unknown) and keeps decode throughput within 14.8% of Best (routing known). The remaining gap arises from initialization and from newly admitted prefills briefly perturbing the expert cache beyond the steady-state model.

While staying close to the offline schedules, BigRabbit outperforms all three existing policies in every setting because each underuses the GPU or thrashes the expert cache. One at a time decodes one request per step, underusing the GPU; BigRabbit outperforms it by 1.88–6.35×× in decode throughput. Max-context reservation strands KV memory in preallocated slots, starving the expert cache and capping concurrency at 2–5; BigRabbit outperforms it by 1.56–3.00××. Memory-greedy errs the other way. On RTX 4090 and RTX 5090, it admits 30–64 requests versus BigRabbit’s 5–17, thrashing the expert cache; BigRabbit achieves 1.47–1.86×× higher throughput. On RTX A6000, where initial residency is 81.0% and thrashing is limited, BigRabbit remains 3%–8% faster.

Online adaptation.
To show BigRabbit follows the peak as request memory shifts, we alternate short ShareGPT (<<2.2K tokens) with long AIME and coding-agent requests (∼50K tokens) on RTX A6000 (UD-IQ3_XXS). We compare against a fixed batch size of 40 (initially optimal) and traditional load control, which combines TCP slow start [24] and database adaptive load control [22]: every S=128S=128-step round, it doubles the batch size until throughput drops, reverts to the best, and steps by one, reversing on drops. It still relies on our analysis: Theorem 1 guarantees a unique optimum and Theorem 2 ensures peak tracking suffices.

Because BigRabbit predicts the peak from request memory, it finishes first (Figure 9a), taking 39 min compared with 46 min for load control (1.16××) and 52 min for fixed-40 (1.32××). It drops below 20 requests during long phases and climbs above 33 within 2 min when short requests return. Fixed-40 cannot adapt: in long phases its batch is too large, so request state shrinks the expert cache, causing 2.7×× more misses and lower decode throughput than BigRabbit. Load control must re-search after each shift: early doubling admits the arriving long requests together, so it stalls above 40 requests for 8.4 min and decode throughput drops.

Unified memory pool.
The pool keeps GPU memory utilized as request state and the expert cache rebalance (Figure 9b). In this run, at most 0.10 GiB of the 38.5 GiB budget goes unallocated. As load alternates between about 35 short and 19 long requests, request state spans 8.9–11.8 GiB while the cache adjusts to fill the remaining budget, reaching 37.7 GiB during drain; host memory buffers up to 4.3 GiB of paused state. Statically reserving the 11.8 GiB maximum would cap the cache at 26.7 GiB, 1.2 GiB below the pool’s mean and 11 GiB below drain.

Figure 9: Component analysis on mixed workload: (a) BigRabbit vs. fixed-40 and load control; (b) GPU experts/state (top), paused host state (bottom).

#### 8.4  Ablation Study

Each mechanism contributes to the gains (Figure 10). On coding agents (RTX 5090, UD-IQ2_XS), we start from a static partition reserving the model’s native 262K-token context per slot at concurrency four and add one mechanism at a time. The unified memory pool reclaims unused KV space and raises decode throughput by 1.47×× at the same concurrency. Online scheduling tracks the peak (§8.3) and adds a further 1.33××; wave prefill piggybacks decode onto prefill batches for another 1.15××. Together, they yield 2.25×× higher decode throughput.

Figure 10: Ablation study: (a) Decode throughput and (b) mean completion speedup over the static split.

#### 8.5  Generality Across Models

We evaluate Qwen3.6-35B-A3B on RTX 5090 and GLM-5.3-Flash on RTX A6000. The batch sweeps of Qwen3.6-35B-A3B in Figure 3(c) and GLM-5.3-Flash (PCIe-only) in Figure 3(d) match the performance model’s two predictions. Each shows a single throughput peak that shifts to smaller batch sizes as context grows from 1K to 30K: from 16 to 4 on Qwen3.6-35B-A3B and from 4 to 2 on GLM-5.3-Flash. GLM-5.3-Flash’s peak shifts less because top-kk sparse attention bounds compute and multi-head latent attention (MLA) compresses KV state, limiting request memory growth to 2.1×× versus 5.2×× on Qwen3.6-35B-A3B. Its time-per-token trough is also flat (§5), leaving the best batch size only 11% faster than One at a time. We then evaluate both models online on a mixed coding-agent and AIME workload.

Online gains depend on how far the peak shifts (Figure 11).
On Qwen3.6-35B-A3B, where the peak shifts from 16 to 4, BigRabbit reaches 582 tokens/s in decode throughput. This is 1.10–1.17×× that of fixed-16 and load control, and 2.65–6.79×× that of the three existing policies: One at a time, Memory-greedy, and Max-context reservation.
On GLM-5.3-Flash, combined CPU–PCIe execution places the flat trough near 8 with minimal shift.
Consistent with our flat-trough analysis, both unimodality-based controllers match fixed-8 within 4%, reaching 41.0 tokens/s for BigRabbit and 42.6 tokens/s for load control compared with 42.5 tokens/s for fixed-8.
Without manual tuning, BigRabbit still outperforms One at a time, Memory-greedy, and Max-context reservation by 1.22–1.83×× in decode throughput.

Figure 11: Batching policy comparison on other models.

### 9  Discussion

Modeling objective and routing approximation.
First, our formulation targets only aggregate decode throughput via g⁡(k,x¯)g(k;{x}) rather than latency objectives such as TPOT SLOs.
Yet Theorem 2 holds for any admission order, so a fairness or deadline policy can choose which requests to pause at little throughput cost, and the same model can bound TPOT by minimizing gg under a step-time limit.
Second, predicting future token-to-expert routes online is difficult, so we approximate inter-request expert overlap statistically through U⁡(k,T)U(k,T).
The batch choice is robust to this error because gg is flat near its minimum (§5). Since this approximation omits per-request routing, the scheduler cannot group batches by shared experts, leaving the gap between Best (routing unknown) and Best (routing known) in §8.3; closing it requires lightweight online estimates of expert affinity.

Serving and deployment scope.
Three practical boundaries remain as future work.
First, BigRabbit targets autoregressive decoding; speculative decoding [29] verifies multiple draft tokens per step, altering the step’s expert working set and requiring an extended model of drafting, verification, and acceptance rates.
Second, active requests keep their KV caches on GPU; combining sparse attention [45] with KV offloading [28] would require accounting for KV misses alongside expert misses in the shared pool.
Third, our learner aggregates historical summaries without decay and targets a single GPU; handling abrupt workload-distribution shifts calls for exponential decay, while multi-GPU deployments need cross-GPU coordination.

### 10  Related Work

MoE offloading and shared GPU memory.
Prior MoE offloading systems optimize placement or memory partitioning rather than online concurrency.
Offline cost models search batch sizes and tensor placement for batch jobs [43, 8, 15, 57, 50], while online engines partition GPU memory for a fixed concurrency or split misses between CPU and PCIe [59, 53].
To share GPU memory dynamically, prior engines use page-table-aware kernels [16] or CUDA virtual memory under fixed addresses, as pioneered for KV caches [40] and extended to experts under allocation or batch pressure [26, 31].
BigRabbit reuses such remapping as an enabling mechanism; its contribution is a performance model that determines how many requests to run.

Concurrency control and scheduling theory.
Prior LLM concurrency controllers regulate active sessions around KV-cache pressure using AIMD or predicted context budgets [11, 33].
Similarly, theoretical scheduling models derive latency bounds, admission thresholds, or batching policies under a KV-cache budget [39, 25, 17, 4], but assume GPU-resident weights and omit weight-transfer costs.
Under expert offloading, adding requests shrinks the expert cache and creates an interior throughput peak; BigRabbit incorporates this expert-miss cost into step time and proves that tracking the per-step peak stays within 1+εmix+δ1+_{mix}+ of an offline schedule.

### 11  Conclusion

Under expert offloading, continuous batching until GPU memory fills no longer maximizes throughput because request state displaces cached experts.
We prove that per-token decode time has a unique, shifting concurrency peak, and that following it approximates an offline clairvoyant schedule.
Guided by this model, BigRabbit fits two workload parameters online and adjusts batches at low overhead via a CUDA-VMM unified memory pool, host-backed pausing, and wave prefill.
BigRabbit averages within 1.4% of an offline LP schedule and reaches up to 1.75×× Strata’s decode throughput.
