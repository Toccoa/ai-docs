# 原文存档｜Understanding and Preventing KV Capacity Driven Metastability in Agentic LLM Serving

> 来源：arXiv 2612.38927　｜　日期：2026-12-23
> 原文链接：https://arxiv.org/abs/2612.38927
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Efficiently provisioning GPUs for LLM serving requires understanding how much additional load a server can sustain while meeting service-level objectives (SLOs).
However, serving performance is highly sensitive to even small fluctuations in request load near the capacity limit.
In this paper, we investigate this sensitivity.
For non-agentic serving, we develop an analytical model of decoding performance and show that active key-value (KV) cache demand grows superlinearly with request load.
Consequently, a server can approach its capacity limit even when its GPU memory utilization is low.
For agentic serving, we identify a more severe failure mode: metastability.
We find that a temporary arrival burst can push the server to its KV storage capacity limit, triggering a performance collapse as prefix KV eviction forces subsequent calls to recompute their KV.
The performance collapse can remain long after the burst ends due to a positive feedback loop.
To prevent the metastability, we propose RampMeter.
RampMeter estimates the expected KV demand for open sessions and controls the admission of new sessions to prevent KV storage capacity from being exhausted.
Evaluations using two production agentic traces show that RampMeter prevents metastable collapse, restoring almost 90% of calls within their SLOs.

### 1 Introduction

As AI agents become more capable, the computational demand for large language model (LLM) serving has surged.
Meeting this growing demand efficiently requires careful provisioning of GPU resources Stojkovic et al. (2025).
Overprovisioning wastes costly resources and energy, whereas underprovisioning causes requests to accumulate queueing delays and violate service-level objectives (SLOs).

Determining the appropriate capacity, however, is challenging.
Request arrival rates fluctuate over time, and serving performance can be highly sensitive to small changes in load near the capacity limit Wang et al. (2025); Xiang et al. (2026).
Figure 1(a) shows that an 11% increase in request load quadruples the SLO violation rate.
Although serving systems can scale out to handle increased load, the scale out comes at a cost and cannot be provisioned instantaneously.
Understanding how serving capacity and performance change with load is therefore critical for efficient resource provisioning.
In this paper, we investigate this relationship for both non-agentic and agentic LLM workloads.

First, for non-agentic workloads, we develop an analytical model of LLM decoding performance.
The model shows the demand for active KV cache in GPU memory grows superlinearly with the request load.
Consequently, the unused KV cache budget in GPU memory is not a reliable indicator of how much additional load a server can sustain.
Figure 1(b) illustrates this nonlinear relationship: a 38% increase in request rate raises the KV requirement by 2.8××, nearly exhausting the available GPU memory.
This result shows that even a server with substantial free GPU memory can be much closer to its capacity limit than it appears.

Second, we show that a more severe failure mode appears for agentic serving: metastability.
In non-agentic serving, when the incoming load exceeds the server’s sustainable throughput, the completion throughput saturates.
Limited GPU memory caps the batch size, and excess requests accumulate in the queue.
But once the arrival rate falls below the server’s sustainable throughput, the backlog can drain, and the server can recover.
In contrast, under agentic workloads, increasing the load beyond a critical point can cause completion throughput to decrease rather than plateau.
More importantly, the server can remain in this degraded state even after the arrival rate returns to a previously sustainable level.

Figure 1: (a) Near its limit, an 11% increase in load quadruples SLO violation and overloads the server.
(b) The KV requirement grows superlinearly with normalized throughput ρ (Qwen3-235B, 8xH200). Star: 5% SLO violation.
(c) In agentic serving, the completion rate collapses when incoming rate passes a critical point. RampMeter keeps the load left of this point (FreeInference, Llama-70B, 4xH200).

We find that this metastability arises from a positive feedback loop between prefix KV cache eviction and recomputation.
Unlike independent LLM requests, agentic sessions consist of multiple calls that reuse previously processed context Nixon et al. (2026b); Liu et al. (2026).
To avoid redundant computation, serving systems retain KV caches between calls, often in host DRAM Gao et al. (2024).
The KV cache needs to be retained while sessions are idle, but a burst of new sessions can exhaust the available KV storage pool, forcing the eviction of KV cache belonging to idle yet ongoing sessions.
When these sessions resume, the evicted KV must be recomputed, consuming GPU resources, increasing call latency, and increasing session lifetime.
The longer session lifetime leaves more unfinished sessions competing for the limited KV storage capacity, triggering even more eviction and recomputation.
Figure 1 (c) illustrates the resulting loss of serving capacity: prefix recomputation causes the completion rate to fall far below the incoming rate.
Even after the burst subsides, the positive feedback loop can leave the server in a metastable degraded state that persists even after arrival rates return to a previously sustainable level Huang et al. (2022); Bronson et al. (2021).

Finally, to prevent metastability, we propose RampMeter.
RampMeter estimates the KV cache demand of open agentic sessions and controls the admission of new sessions.
New sessions are delayed when their admission is predicted to push the KV storage demand beyond the available capacity.
Inspired by freeway traffic control Papageorgiou & Kotsialos (2002), the admission policy protects the cached prefix KV of ongoing sessions and prevents the feedback loop of eviction and recomputation.
Our evaluation using two production agentic traces shows RampMeter successfully prevents metastability after a burst.
In a real system experiment, it restores time-to-first-token (TTFT) SLO attainment to approximately 90% following a burst.

Overall, this paper makes the following contributions:

• 
We model the capacity-throughput relationship in LLM decode and show that sustaining higher throughput requires superlinearly more active KV capacity.

• 
We identify and characterize metastability in agentic LLM serving, showing how a request burst can trigger a positive feedback loop of KV eviction and recomputation.

• 
We develop RampMeter, which prevents metastable collapse by controlling the admission of new sessions.

### 2 Background and Motivation

#### 2.1 Prefill, Decode, and Continuous Batching

LLM inference consists of prefill, which processes input tokens and constructs the KV cache, and decode, which generates tokens autoregressively from that cache.
Prefill is typically compute-bound, while decode is memory bandwidth-bound.
Continuous batching allows requests to join and leave a running batch dynamically Yu et al. (2022).
Larger batches improve throughput by amortizing weight accesses, but increase the amount of KV cache that is read per decode step, increasing time between tokens (TBT).

#### 2.2 KV Capacity and Memory Pressure

Figure 2: (a) Requests share the GPU KV budget, and a new request (D) waits for admission until running requests free enough KV. (b) While an agentic session (A) waits on a tool, its KV moves to host memory and frees GPU KV for other requests; its next call reuses this KV without recomputation.

GPU memory is shared among model weights, execution state, and KV cache.
The memory left for KV cache sets the KV budget.
The size of KV cache grows with the number of active requests and their sequence lengths.
When the budget is almost full, the server queues new requests until running requests complete and free enough space (Figure 2(a)).

#### 2.3 Agentic Turns and KV Retention

Agentic workloads consist of sessions.
A session is primarily a sequence of LLM requests, or calls, separated by user interactions and tool execution.
The KV cache for a session grows across turns as the session history accumulates.
Between calls, the session and its KV cache are idle.
Because each call’s prompt repeats most of the previous one, the server stores this idle KV cache to reuse it in the next call.

Retaining idle KV cache in GPU memory consumes capacity that could serve active requests.
To retain more idle KV cache beyond GPU memory capacity, serving systems often store it in host memory Gao et al. (2024).
When this KV storage is full, an eviction policy, typically least recently used (LRU) Pan et al. (2026), discards some idle KV cache to make room for newer KV.
If a session returns after its KV cache was evicted, the server must recompute that KV cache.
The recomputation is costly, incurring longer latency Gao et al. (2024), especially with the longer context length of agentic serving.

### 3 Experimental Methodology

To study how KV capacity affects LLM decoding, we combine analytical modeling, measurements from an 8××H200 node, and simulation calibrated to these measurements.

System configuration.
We use kernel measurements collected on an 8××H200 node with vLLM 0.24.0 Kwon et al. (2023) for Llama 3.1-70B, Qwen3-30B-A3B, and Qwen3-235B-A22B in BF16.
The measurements cover TP degrees of 1, 2, 4, and 8 and a range of batch sizes and input and context lengths for both prefill and decode.
Unless stated otherwise, prefill and decode share each GPU with chunked prefill (vLLM default, 8192 tokens per step).

Metrics.
We measure latency using time to first token (TTFT), including queueing and prefill, and TBT, averaged over each request’s output tokens.
Throughput counts completed requests per unit time, while goodput counts only requests meeting the SLOs.
We set each SLO to five times the corresponding unloaded latency measured with a single request Stojkovic et al. (2025).
Requests violating either SLO or unfinished at the end of the measurement window count as violations.
We define λSLO\_{SLO} as the maximum mean arrival rate at which fewer than 5% of requests violate the SLO.

Simulation.
We use AISimulate NVIDIA (2026), which composes each engine step from measured kernel times (GEMM, attention, MoE, and communication) and simulates request arrivals, continuous batching, KV allocation, admission waiting, and preemption.
Since the simulator does not model all framework overheads, we focus on relative performance changes rather than absolute latencies.

Workloads.
We evaluate both single-turn requests and agentic multi-turn workloads with tool calls.
For single-turn we first use synthetic workloads with varying arrival rates, arrival variability, and input and output lengths.
We write request lengths as XX/YY for XX input tokens and exponentially distributed output lengths with a mean of YY tokens.

For agentic workloads we replay two production agentic traces, FreeInference Nixon et al. (2026b) and Azure Copilot Liu et al. (2026), summarized in Table 1.
Both traces exhibit long input contexts (53K–167K median tokens) but relatively few new input tokens per call (670–721), resulting in high prefix reuse (95–98%).
As a conversational contrast, we replay Chutes Nixon et al. (2026a).
Each Chutes request is a single call with no prefix shared across requests; its input is 2.1K tokens (12K at the 90th percentile) and its output 274 tokens (728).

To control the load we sample sessions at random from each agentic trace and start them as a Poisson process at a chosen rate.
Each later call of a session arrives its recorded gap after the previous call completes, so slower calls delay the rest of their session.
Prefix reuse depends on KV availability: cached prefixes are reused if retained in GPU memory or, when offloading is enabled, host memory; otherwise, they are recomputed.
We also track KV occupancy, backlog, preemptions, and recomputation work.

Table 1: Agentic traces: FreeInference (one weekday) and Azure Copilot (seven days, one model). Per-call and per-session statistics are medians, with the 90th percentile in parentheses.

| FreeInference |
| Azure
Copilot |
| Sessions |
| 259 |
| 22,492 |
| LLM calls / session |
| 39 (259) |
| 16 (78) |
| Tool-driven calls / session |
| 35 (235) |
| 13 (71) |
| Session duration (min) |
| 28 (553) |
| 9.2 (194) |
| Input tokens / call |
| 167K (418K) |
| 53K (134K) |
| New input tokens / call |
| 670 (2.9K) |
| 721 (3.9K) |
| Output tokens / call |
| 301 (1.3K) |
| 149 (715) |
| Gap between calls (s) |
| 2.1 (38) |
| 1.5 (55) |
| Prefix reuse (% of input) |
| 98 |
| 95 |

### 4 Modeling Decode Dynamics

We show that the KV capacity needed to sustain decode throughput grows superlinearly with load, and trace how this relationship shapes serving behavior.
We start from an analytical model with constant arrivals and fixed request lengths (Sec. 4.1).
We next add variability to arrival times (Sec. 4.2) and identify the operating points that meet latency SLOs (Sec. 4.3). Table 2 summarizes the notation.

Table 2: Key notation of terms used throughout the paper.

| Symbol |
| Description |
| BB |
| Decode batch size |
| Li​n,Lo​u​tL\_{in},L\_{out} |
| Average input and output length of the request |
| α,β, |
| Fixed and per-request step time |
| ρ |
| Normalized throughput |
| ρcap\_{cap} |
| ρ at which KV fills the budget |
| λSLO\_{SLO} |
| Largest arrival rate meeting the SLO |

#### 4.1 Throughput–Capacity Relationship

To serve more requests per second, a server must increase its batch size, and every request in the batch keeps its KV in memory.
A larger batch also makes each decode step slower, as more KV must be read from HBM, which keeps requests in the batch longer.
We model TBT, the duration of one decode step, as a function of the batch size BB,

| TBT⁡(B)=α+β​B+f⁡(B).TBT(B)=+ B+f(B).-3.61371pt |
Here, α is the fixed cost of each step, such as weight reads or network delay, and β is the cost each additional request adds, mainly reading its KV cache from the HBM. f⁡(B)f(B) is the cost of activating more experts as an MoE batch grows; it saturates at large batches and is zero for dense models. We present the dense case here and the MoE case in Appendix A. We fit these terms to decode step times measured on H200, separately for each model, TP degree, and context length. Each step time is the sum of op-level vLLM 0.24.0 kernel measurements.

Figure 3: Decode step time versus batch size at a 32K context on H200: fitted
α, β​B B, and f⁡(B)f(B) (bands) and op-level kernel measurements (points).
Red dotted lines mark the KV capacity limit, the largest batch whose KV fits in HBM.

Figure 3 shows that our analytical model matches measured step times at a 32K context, within 0.7–2.0% MAPE for all three models. For the dense Llama-3.1-70B, TBT grows linearly with BB above α. For the MoE models, f⁡(B)f(B) adds a rise on top of the linear term, which flattens at large batches for Qwen3-235B.

We now use this model to find the KV a given load requires. The server produces B/TBT⁡(B)B/TBT(B) tokens per second, and dividing by the output length LoutL\_{out} gives the number of requests it completes per second. With requests arriving at rate λ, the server keeps up when B/(Lout​TBT​(B))=λB/(L\_{out}TBT(B))=. Solving for BB and multiplying by the KV footprint kk of an active request gives the KV capacity a dense model needs,

| C⁡(λ)=k​α​Lout​λ1−β​Lout​λ=k​αβ⋅ρ1−ρ.C()={k L\_{out} }{1- L\_{out} }={k}{1-}. |
Here, we define ρ=β​Lout​λ= L\_{out} as the normalized throughput.
Intuitively, ρ is the share of the server’s time spent on per-request work, the KV each running request reads at every step, while the rest of the step is the fixed cost α.
At equilibrium, ρ=β​B/TBT⁡(B)= B/TBT(B), so a server can measure ρ from its own step times over a recent window, without knowing arrival rates or output lengths.
ρ lies between 0 and 1, and as it approaches 1, the required KV capacity CC grows without bound.
ρ therefore shows how close a server is to its limit, which KV occupancy does not.
Appendix A gives the derivation and the MoE case.

Figure 4: KV capacity per GPU required to sustain a normalized throughput ρ
at 8K, 32K, and 128K contexts on H200. Red dotted lines mark the KV capacity available
on each GPU.

Figure 4 plots this required KV per GPU against ρ at 8K, 32K, and 128K contexts. The required KV grows slowly at low ρ but rises sharply as ρ approaches 1, so sustaining higher throughput needs a superlinear increase in KV capacity. The slope of this curve grows as 1/(1−ρ)21/(1-)\^{2}, so the same increase in load needs far more KV on a busy server than on a lightly loaded one (Appendix A). As a result, a GPU runs out of KV well before its decode throughput peaks. At a 32K context, Llama-3.1-70B reaches ρ≈0.65 0.65 and the Qwen3 models only 0.43–0.55.

#### 4.2 Arrival Variability, Bursts, and Recovery

Unlike constant-rate load, bursty arrivals in real workloads raise KV pressure even when the mean load is unchanged. In the setting of Section 4.1, Poisson arrivals raise the 95th-percentile KV usage by 35–74% over periodic arrivals at 8K tokens. A burst also leaves extra requests that the server must clear after the arrival rate returns to normal. How fast it clears them depends on whether the burst fits in the server’s KV headroom. We show that the ρ model predicts this recovery time in both cases.

Recovery with KV headroom.
When a burst fits in the KV headroom, the excess decays exponentially. A burst leaves extra requests in the batch, and a larger batch completes requests faster, so the excess shrinks by a fixed fraction over time. Analyzing small perturbations around the equilibrium of a dense model gives the time constant τ of this decay (Appendix B). Measured in units of T∗=Lout​TBT∗T\^{*}=L\_{out}TBT\^{*}, the time to serve one request at equilibrium,

| τT∗=11−ρ.{T\^{*} }={1}{1-}. |
Recovery thus takes approximately one request lifetime under light load but grows without bound as ρ approaches 1.
Figure 5(a) compares the model with measured recovery times on Qwen3-30B-A3B (32K/2K tokens).
Since chunked prefill shares GPU resources with decode, we extend the model to account for MoE execution costs and the decode capacity consumed by prefill, including prefill time in ρ.
For ρ≤0.5≤ 0.5, predicted recovery times are within 10% of the measurements.
At ρ=0.6=0.6, the measured recovery time is about 18% shorter than predicted.
In contrast, prefill behaves like a conventional queue with a fixed service rate.
For a given prompt length, the amount of work per request is independent of the queue length.
After a burst, the backlog drains at a constant rate determined by the spare capacity.

Figure 5: Recovery after a burst (Qwen3-30B-A3B, 32K/2K tokens). (a) Recovery time versus ρ after short bursts within the KV headroom. (b) Backlog left after a burst. A burst within the KV headroom clears exponentially, and a 10-minute burst (shaded) that hits the KV limit clears linearly.

Recovery without KV headroom.
When a burst fills the KV pool, the excess drains linearly and much more slowly.
With unlimited KV capacity, a larger batch completes requests faster.
However, near saturation, each added request slows every decode step, so it completes only slightly more requests than arrive.
At full KV capacity, the batch cannot grow at all, so the server completes requests at a fixed rate set by ρcap\_{cap}, the normalized throughput at which KV demand fills the budget, and the excess shrinks by the same amount every second.
Recovery then takes time in proportion to the burst size and to 1/(ρcap−ρ)1/(\_{cap}-), so it grows without bound as the load approaches ρcap\_{cap} rather than 1.
Figure 5(b) shows this on Qwen3-30B-A3B (32K/2K tokens) at 0.9​ρcap0.9\_{cap}.
A short burst that stays within the headroom recovers the same way with or without a KV budget.
A 10-minute burst that doubles the arrival rate fills KV and drains along a straight line, as the model predicts.
Across the settings, such a burst takes 1.4–3.6×× as long to clear as with unlimited KV.

#### 4.3 SLO-Compliant Operating Point

Bursts and slow recovery set how much headroom a server needs to meet its latency SLO.
We define λSLO\_{SLO} as the largest arrival rate when less than 5% of requests violate the SLO, and measure the KV occupancy at the SLO-compliant operating point.
We run Llama-3.1-70B and the Qwen3 models with 32K/2K tokens under Poisson, gamma and lognormal (CV 2), and recurring-burst arrivals that double the rate for 5 of every 30 minutes, all at the same mean rate.

Figure 6: SLO-compliant operating point under four arrival patterns. Top: SLO violation versus mean KV occupancy. Bottom: normalized throughput versus mean KV occupancy, with measured points at 1%, 5%, and 10% SLO violation.

Required KV headroom.
Figure 6 shows that a server must run far below its KV budget to meet the SLO, and that burstier arrivals push it lower still. With Poisson arrivals, the SLO breaks at a mean KV occupancy of only 29–36%. At 32K-token inputs, only 20–45 requests fit in KV, so small fluctuations in arrivals cause large swings in KV demand. Burstier arrivals lower the SLO-compliant occupancy further, to 23–25% under recurring bursts and 3–9% under gamma arrivals. Recurring bursts exceed the service capacity for minutes at a time, and requests that arrive before the backlog drains miss the SLO.

Request lengths and Multiple nodes. Appendix C varies the mean input and output lengths. They change the sustainable throughput by up to 14××, but the TTFT SLO still breaks at 0.86–0.97 of ρcap\_{cap}, while the KV occupancy ranges from 55% to 79%.
Appendix D shows that adding nodes lowers the headroom each node needs when bursts at different nodes do not line up.

### 5 The Cost of KV Retention in Agentic Serving

In this section, we study how KV retention across calls changes overload behavior in agentic serving.
Overload can evict retained prefixes, forcing later calls to recompute them and increasing the work needed to serve each call.

Figure 7: Agentic traces. (a) Calls per session. (b, c) One session from each trace: each bar is a call from its start to its end, split into reused prefix, new input, and output; gaps are tool and user time.

#### 5.1 What Changes with Agentic Traces

More load, less output. In agentic serving, more load can make each call more expensive, because evicted prefixes must be recomputed. Figure 8 compares a conversational trace with an agentic one at a steady load, without any burst.
With Chutes Nixon et al. (2026a), whose requests share no prefixes in our replay, the completion rate follows the incoming rate until the maximum serving capacity, then plateaus.
The agentic FreeInference trace follows y=xy=x only up to 0.55 of its service rate. Past this knee, its completion rate falls to 0.12–0.20. With unlimited KV storage, the same sessions level off at 0.87–1.00 instead.

We replay each trace on one Llama-3.1-70B replica with a 211.5 GB host DRAM tier per GPU. Each run holds the session start rate fixed, and runs at higher rates add sessions to those of lower rates. Both axes are normalized to the largest completion rate that the same sessions reach without KV storage limits.

Figure 8: Completion rate versus incoming rate at a steady load. (a) In non-agentic serving, the completion rate saturates under overload. (b) In agentic serving, it collapses beyond a critical load.

The agentic trace depends on prefix reuse: each call extends the context of the previous one, so most of its input has already been processed (Figure 7).
As more sessions compete for the same KV pool, prefixes remain cached for less time and are increasingly evicted before their next calls.
Past the critical point in Figure 8(b), recomputing these prefixes consumes most of the server’s processing time, causing the completion rate to fall despite the increased load.
KV storage thus limits the throughput the server can sustain by preserving the prefix reuse on which its serving efficiency depends.

After a burst. Agentic load is bursty by nature. Calls return after tool and user gaps that vary widely, so the calls of open sessions bunch up even when sessions start steadily. In Azure Copilot, new sessions arrive like a Poisson process, but the number of calls per minute varies 4.9×× as much as a Poisson process with the same mean, and 4.2×× in FreeInference. A burst can therefore push a server past the knee for a while.

Figure 9 tests whether the server recovers after a temporary arrival burst.
Each run starts from a steady state at a baseline rate r0=0.82​λSLOr\_{0}=0.82\_{SLO}, where the server meets the SLO.
A burst then raises the arrival rate tenfold on Chutes and adds new sessions at 10λSLO\_{SLO} for 20 minutes on Azure Copilot, after which the rate returns to r0r\_{0}.
Goodput counts calls whose TTFT is within 5×× its unloaded value, capped at 20 s, in 5-minute windows.
Chutes recovers 13–30 minutes after the burst, although the burst fills the GPU KV and queues thousands of requests.
Without prefix reuse, the server has no cached prefixes to lose, so the backlog drains at the spare service rate.
Azure Copilot instead stays collapsed long after the burst ends.
With unlimited KV storage, where no prefix is ever evicted, it recovers about 20 minutes after the burst, once the excess calls drain.

Figure 9: Goodput after admitting a burst of requests (shaded). (a) Conversational trace recovers once the backlog drains. (b) Agentic trace stays collapsed due to evictions from KV storage.

#### 5.2 Metastability after Bursts

Figure 10: The feedback loop keeps the server collapsed after a burst.

A large burst of new sessions can leave an agentic server in a metastable degraded state.
In this state, the server fails to recover even after the arrival rate returns to normal.
The initial overload triggers a feedback loop that generates additional work, keeping the server overloaded after the trigger is gone Bronson et al. (2021); Huang et al. (2022).
In agentic serving, this loop can arise when the KV that sessions will soon reuse no longer fits in the GPU+CPU KV pool.
Prefix eviction then forces recomputation, delaying session completion and sustaining KV pressure.

Figure 12 shows that the collapse holds for both agentic traces.
We use the burst setup of Section 5.1.
On FreeInference, the burst raises the total offered load to ρ=2.0=2.0 for 20 minutes.
We compare each run with the same sessions without the burst and report medians over 4 (Azure Copilot) and 14 (FreeInference) seeds.
After the burst, goodput drops to zero and stays there.
At the same load r0r\_{0}, the server meets the SLO before the burst and stays collapsed after it, so the load alone does not decide its state.

Whether a burst triggers the collapse depends on both its size and its length (Figure 11).
On FreeInference, no 5-minute burst collapses the server, even at a total load of ρ=3=3, while every burst of 30 minutes or longer at ρ≥2≥ 2 does.
On Azure Copilot, bursts of up to ρ=1.27=1.27 never collapse the server, and a burst at ρ=2.55=2.55, the 10λSLO\_{SLO} burst of Section 5.1, collapses half of the runs at 15 minutes and every run beyond.
The server can absorb short bursts, but longer bursts can push the KV demand for open sessions beyond the pool’s capacity before the backlog clears, triggering collapse.

Figure 11: Persistent collapse by burst intensity and duration. Each cell shows collapsed runs out of total runs across random seeds.

Figure 12: Goodput and prefix-cache hit rate after a burst of new sessions: (a, b) FreeInference and (c, d) Azure Copilot. The burst is shaded.

Eviction of reusable prefixes. The collapse originates in the eviction of prefixes that their sessions will reuse.
After the burst, the prefix-cache hit rate drops from about 90% to near zero and does not recover (Figure 12(b, d)).
Figure 10 summarizes the underlying feedback loop.
Appendix G shows how the prefix hit rate falls as KV demand rises and how longer calls keep more sessions open.
Since the KV pool cannot hold the prefixes of all open sessions, KV eviction typically retains the most recently used ones.
A burst increases both the number of sessions competing for this capacity and the admission delay, shortening prefix lifetimes until prefixes are evicted while their returning calls await admission.
These calls must recompute their prefixes, which inflates prefill work and lengthens every call.
Longer calls, in turn, keep sessions open longer, sustaining contention and the low hit rate. Recomputation then dominates the server’s work.
At a steady load past the knee of Figure 8, recomputed prefixes make up 87–92% of the tokens the GPU prefills and take an estimated 67–77% of its busy time.
Each call thus takes 3–4×× the GPU time it would take with its prefix cached, so even the baseline load leaves no spare capacity to drain the backlog, and the loop sustains itself.
Preemption does not contribute to this loop, as the server preempts only 4–27 requests per run.

#### 5.3 Estimating the Collapse with KV Pressure Model

To prevent the collapse, a server must detect the risk before it evicts the prefixes that open sessions will reuse.
Figure 13 compares three candidate signals over one FreeInference burst run of Section 5.2, from the stable state through the burst into the metastable state.
Total KV occupancy cannot detect the risk, because cached prefixes keep both tiers 99.4–100% full in the stable state and throughout.
By the time the prefix-cache hit rate falls, the server is already recomputing evicted prefixes, so the signal comes too late to prevent the collapse (Figure 13(c)).
Our KV pressure model, however, estimates the expected KV demand of open sessions and warns of collapse before prefixes are lost (Figure 13(b)).
The estimated demand rises as new sessions arrive and exceeds the KV pool capacity 1.3–6.1 minutes after the burst starts, giving a median warning of 10 minutes before the follow-up call hit rate drops.
Across 466 runs, the model warns of all 60 collapses.

Figure 13: One burst run without RampMeter. (b) Our KV pressure model warns of the collapse; occupancy (a) stays full throughout.

Metastable collapse begins when the KV that open sessions will soon reuse no longer fits in the GPU+CPU KV pool.
Figure 14 measures this reuse working set at a steady load: at each instant, the KV of sessions that have a call in progress or their next call within 30 minutes.
It grows superlinearly with the incoming call rate, as the KV of single requests does with ρ.
Every run whose reuse working set stays below 0.6 of the pool remains healthy, and most runs collapse once it reaches the pool.
The boundary is not sharp: across five session sets, the first collapsed rate sits at 0.64–1.72 of the pool, and one set stays healthy at 1.16.
A server cannot measure this working set online, because it does not know which sessions will return within 30 minutes.
Estimating the future KV demand of open sessions can still warn of a collapse before it occurs.

Figure 14: KV reused within 30 minutes versus incoming call rate at a steady load (FreeInference, Llama-3.1-70B, five session sets). Crosses mark runs that collapse with the GPU+CPU KV pool.

To this end, we develop a KV pressure model that estimates the expected KV demand of all open sessions.
For each session ss, we estimate its KV demand vsv\_{s} from its longest observed prompt and the expected KV growth for a prompt of that length.
Sessions with running or waiting calls require their KV, while idle sessions need it only if they return.
As the likelihood of a session returning decreases with the time elapsed since its last call, we weight each session’s KV demand by its return probability and sum the expected demand across all open sessions:

| S⁡(t) S(t) |
| =∑s∈𝒮open​(t)ws​(t)​vs=\_{sS\_{open}(t)}w\_{s}(t)v\_{s} |
| (1) |
| ws​(t) w\_{s}(t) |
| ={1,running or waitingP⁡(return within 24h∣ds)idle={cases}1,&running or waiting\\
P(return within 24h d\_{s})&idle{cases} |
where dsd\_{s} is the elapsed idle time of session ss.
We profile return probabilities and expected KV growth offline, using trace days that are excluded from evaluation.
We flag a risk of collapse when S⁡(t)S(t) exceeds the KV pool capacity CpoolC\_{pool}.
At normal load, idle sessions account for about 80% of SS.
KV occupancy counts their prefixes but does not tell which will be reused.
Appendix F details the estimation of per-session KV demand and return probabilities and the contribution of idle sessions.

### 6 Preventing Metastability with RampMeter

We use session admission control to prevent the feedback loop of prefix eviction and recomputation.
However, KV occupancy cannot guide admission, because the KV pool is nearly full even under normal load, while a drop in prefix-cache hit rate signals that eviction has already occurred.
Instead, RampMeter uses the expected KV demand S⁡(t)S(t) to determine when to delay new sessions and protect those already in progress.
Like a freeway ramp meter, which holds cars at the on-ramp so that traffic already on the freeway keeps moving Cassidy & Bertini (1999); Papageorgiou & Kotsialos (2002), RampMeter holds new sessions so that sessions in progress keep their prefixes. It keeps goodput after bursts that would otherwise collapse the server, at the cost of delaying new sessions during the burst.

Figure 15: RampMeter holds new sessions when their expected KV demand would exceed the GPU+CPU KV pool.

Design. Figure 15 shows RampMeter in a serving stack.
A KV capacity estimator combines an offline profile of production traces with per-session information from the vLLM scheduler to compute the expected KV demand S⁡(t)S(t) of open sessions.
When admitting a new session would cause the aggregate expected KV demand to exceed the pool capacity (S⁡(t)+vnew>CS(t)+v\_{new}>C), the estimator alerts the admission controller, which holds new sessions in arrival order and reconsiders them at each scheduling step.
RampMeter delays only the first call of each new session.
Later calls of admitted sessions go directly to the scheduler, because their demand is already counted and delaying them would only prolong their sessions.

The demand estimate uses a 24-hour return horizon, a profiled KV growth estimate, and idle-age bins, as detailed in Appendix F.
RampMeter maintains S⁡(t)S(t) incrementally and groups idle sessions into six idle-time bins; each session moves through at most six bins per idle period, so the update costs amortized constant time per call.
Algorithm 1 in Appendix F gives the procedure.
The same signal can also tell an autoscaler to add or remove instances.

Results.
Figure 16 shows that RampMeter prevents the collapse.
SLO attainment is the share of calls arriving in each 5-minute window whose TTFT meets the SLO; the TTFT of a held call includes its wait time.
With the baseline, which admits every session at once, attainment drops to 0 on Azure Copilot and to 6% on FreeInference.
Azure Copilot does not recover before the run ends.
FreeInference returns only to 38%, because 6 of its 14 seeds recover.

Figure 16: SLO attainment and goodput after a burst, for the baseline and RampMeter: (a, b) FreeInference and (c, d) Azure Copilot. The burst is shaded, and dashed lines show runs without the burst.

Figure 17: SLO attainment after 10- and 20-minute bursts versus host KV tier size, for the baseline and RampMeter: (a, b) FreeInference and (c, d) Azure Copilot. Dashed lines: runs without burst.

With RampMeter, attainment dips to 64–70% during the burst and returns to the no-burst level 65 minutes after the burst on Azure Copilot and 135 minutes after on FreeInference.
The cost falls on new sessions arriving during the burst, which wait 22–35 minutes at the median, compared with about 1 minute with the baseline.
Their first calls miss the SLO, but RampMeter delays only first calls, which make up a small share of all calls.
RampMeter begins delaying new sessions within about 3 minutes of the burst start but rarely intervenes under normal load.
Without a burst, it holds only 2 of 181 new sessions on FreeInference, for at most 23 s, and none on Azure Copilot.

Host tier size sweep. Figure 17 shows that RampMeter works at multiple host tier configurations.
Here, attainment counts calls arriving 130–190 minutes after the burst starts, and the tier size is a multiple of the GPU KV budget.
With the baseline, the server recovers only from the 10-minute burst on Azure Copilot with a 2×× tier.
With RampMeter, attainment stays within 7 points of the no-burst level on Azure Copilot at every tier, even without one.
On FreeInference, RampMeter improves SLO attainment by 38–87 percentage points, but at tiers of 1×× or smaller it can stay up to 35 points below the no-burst level.
Across 35 burst sizes and lengths, only one of 160 runs with RampMeter stays collapsed.
Keeping the expected KV demand below the pool therefore prevents the collapse into the feedback loop, without tuning a threshold per tier.

Figure 18: Goodput (top) and SLO attainment (bottom) on a real server and in the simulator driven by the same sessions: (a) no burst, (b) a burst with the baseline, and (c) the same burst with RampMeter. The burst is shaded.

Validation on a real server.
In Figure 18, we confirm both the collapse and RampMeter on a real server running vLLM with Qwen3-30B-A3B on one H200 GPU and a CPU KV tier.
RampMeter runs in front of the engine, where requests are received, so vLLM needs no change.
With the baseline, a 10×× burst for 20 minutes collapses the server within 10 minutes of the burst start, and SLO attainment stays at zero until the run ends.
With RampMeter, the server does not collapse: attainment dips to about 65% during the burst and returns to about 90% afterward.
Our simulator, driven by the same sessions, reproduces all three runs: without a burst, both reach a goodput of 0.444 calls/s, and with RampMeter, new sessions that arrive during the burst wait a median of 2,795 s on the real server and 2,785 s in the simulator (Appendix E).

### 7 Related Work

Metastable failures and overload control.
Distributed systems can stay degraded after the trigger is gone, for example through retry storms or cache failures Bronson et al. (2021); Huang et al. (2022).
Microservice systems such as Breakwater and DAGOR drop or delay requests when queueing delay or load rises Cho et al. (2020); Zhou et al. (2018).
RampMeter also holds work at the entrance, but it decides based on the KV that sessions will need.
Freeway ramp metering prevents a similar breakdown in traffic by holding cars at the on-ramp Papageorgiou & Kotsialos (2002); Cassidy & Bertini (1999).
We show that agentic LLM serving can become metastable through KV eviction, and adapt ramp metering to prevent it.

Queueing and admission control.
Prior work models LLM serving as a queue whose jobs grow in KV.
Fluid models derive the memory an equilibrium needs and admission policies that respect it Ao et al. (2025), and congestion analysis shows how eviction and restart cut throughput Ao et al. (2026).
Other work gives stability conditions under KV limits Nie et al. (2026); Dong & Cao (2026) and predicts latency for autoscaling Ramani & Tantawi (2026).
We add bursts and agentic sessions, and show that they can make a server metastable.

Batching and KV management.
Inference throughput depends in part on CPU provisioning Chung et al. (2026) and data placement across memory tiers Saxena et al. (2026); Ju et al. (2027).
Serving systems raise throughput with iteration-level batching and paged KV Yu et al. (2022); Kwon et al. (2023), separate prefill from decode with chunked prefill or disaggregation Agrawal et al. (2024b); Zhong et al. (2024), and keep KV across turns in host or distributed storage Gao et al. (2024); Qin et al. (2026).
We take these mechanisms as given and ask how much load a server running them can carry within its SLO.

Agentic and multi-turn serving.
InferCept handles calls that pause for tools, Continuum sets a time-to-live on retained KV Abhyankar et al. (2024); Li et al. (2025), and AgentServeSim simulates agent programs to compare retention, routing, and scheduling policies Rajib et al. (2026).
These works, along with Autellix and KVFlow Luo et al. (2025); Pan et al. (2026), decide how to schedule or what to keep for each session.
We study what happens to the whole server when retained KV and returning turns experience a burst, and we prevent collapse with RampMeter.

Workload variability, simulation, and routing.
BurstGPT and ServeGen characterize how production load varies Wang et al. (2025); Xiang et al. (2026), and Vidur and trace-based agentic simulation evaluate serving systems in simulation Agrawal et al. (2024a); Kim et al. (2026).
Llumnix and Preble balance load and place requests near their cached prefixes Sun et al. (2024); Srivatsa et al. (2025).

Concurrent work.
Several groups independently observed persistent disruptions to prefix reuse after brief bursts in agentic serving Lu et al. (2026); Valse & Jannesari (2026); Huang & Liu (2026).
Downshift links a similar collapse to repeated preemptions Zhou et al. (2026).
For admission, Tandem counts the full KV footprint of programs awaiting tool results Namboori et al. (2026), while CARTA estimates idle sessions’ KV usage after context compaction Shi et al. (2026).
SALT Dai et al. (2026) and RampMeter weight idle sessions’ KV demand by return probability.
SALT rejects new sessions beyond a concurrency limit based on lifetime-average KV usage.
RampMeter delays new sessions that would push total expected KV demand above capacity.
We also show that KV demand grows superlinearly with load, so even non-agentic servers can approach saturation despite ample free GPU memory.

### 8 Conclusion

We model and characterize how KV demand grows superlinearly with load, requiring headroom to meet latency SLOs and recover from bursts.
In agentic serving, a burst can trigger prefix evictions and recomputation, thereby sustaining a performance collapse even after the burst ends.
KV occupancy alone cannot reveal this risk because retained prefixes can fill the cache even under normal load.
Our KV pressure model estimates the future KV demand of open sessions to provide early warning.
RampMeter uses this estimate to delay new sessions and prevent the feedback loop of eviction and recomputation.
