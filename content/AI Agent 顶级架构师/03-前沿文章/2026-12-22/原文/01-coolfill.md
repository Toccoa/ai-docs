# 原文存档｜Harvest Early, Cool Late: Thermal-Aware LLM Co-Serving for Tool-Calling Agents

> 来源：arXiv 2612.28004　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.28004
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Personal AI environments increasingly co-serve interactive tool-calling agents and deferrable background tasks on a shared local large language model (LLM) engine, making external tool waits natural windows for background backfilling.
In a characterization trace on a fanless laptop, continuous backfilling inflates foreground post-tool time-to-first-token (TTFT) by 41.5%, with 72% occurring after GPU handoff due to thermal clock throttling.
Although brief GPU idling restores prefill speed, resumed backfilling quickly reheats the die and erases the gain, making tool waits perishable thermal slack that must be preserved right before tool return.
We present CoolFill, an unprivileged user-space co-serving layer that harvests early wait capacity and schedules tail cooling holds online via conditional survival estimation, in-band speed sensing, and erasure-consistent tail control.
In a held-out session replay, CoolFill reduces median and mean Post-Tool TTFT by 19.2% and 7.9% over Full Backfill, reclaiming 66.1% and 33.2% of co-serving slowdown above isolated execution while retaining 91.5% of background delivery latency reduction.

### I Introduction

Large language model (LLM) applications are evolving from single-turn chat into multi-step agentic workflows [1, 2].
To keep sensitive data private and avoid recurring cloud API costs, users increasingly run these agents locally on personal laptops, AI PCs, and mobile devices [3, 4, 5, 6, 7, 8, 9, 10].
During interactive sessions, foreground agents repeatedly invoke external tools such as test suites, shell commands, or web APIs [11, 12], leaving the local accelerator idle for seconds to tens of seconds.
Meanwhile, personal AI runtimes accumulate deferrable background tasks, such as document summarization, codebase indexing, and memory consolidation [13], on the same shared inference engine [14, 8].

Rather than leaving the GPU idle during tool waits and deferring background work until session end, as in Postpone (Fig. 1(a)), an intuitive alternative is Full Backfill (Fig. 1(b)), which packs background inference into every wait.
Because the foreground agent is blocked on an external tool, borrowing these idle cycles seems harmless.
Existing LLM serving [15, 16, 17] and co-serving schedulers [18, 19, 20, 21, 22] bound memory contention and handoff delay without modeling passive thermal carryover, treating idle GPU intervals as cost-free capacity.

Fig. 1: Co-serving timelines on a fanless device: (a) Postpone idles during tool waits and stalls background jobs; (b) Full Backfill drains the queue but blocks handoff and thermally throttles post-tool prefill; (c) Tail-Protected Backfill harvests early wait capacity while reserving a brief cooling tail before return.

On fanless devices such as thin-and-light laptops and tablets, however, harvesting idle GPU waits is far from free.
On a fanless Apple M4 MacBook Air running 4-bit Qwen2.5-7B [23], Full Backfill accelerates background completion yet inflates foreground post-tool time-to-first-token (Post-Tool TTFT) by 41.5%.
Even without KV swapping or recomputation, finishing an in-flight background chunk at tool return accounts for only 28% of this penalty; the remaining 72% occurs after GPU handoff.
Because every tool return starts with compute-bound prefill [24, 25] over newly appended tool output, continuous backfilling across foreground bursts and waits overwhelms passive cooling and throttles late-session prefill clocks by up to 37%, from 1470 MHz to ∼933 MHz (Section II-B).

Whereas prior schedulers treat idle periods purely as wasted cycles, our key insight is that on fanless devices, external tool waits also serve as natural thermal slack protecting incoming foreground inference.
Even on a warmed device, a few seconds of GPU idling restores prefill speed via rapid die-to-package heat spreading [26, 27], so multi-second tool waits can naturally supply this brief pause while still leaving ample time for background work.
Yet because the chassis stays warm, this recovery is perishable: idling early in a wait and resuming background work reheats the die and erases most of the gain (Section II-B).
Preserving recovery thus requires pausing at wait end, motivating Tail-Protected Backfill (Fig. 1(c)), which harvests early wait capacity while reserving a brief cooling hold right before tool return.

Realizing this principle online poses three challenges.
First, tool-return times are hard to predict: calls even to the same tool span sub-second checks to multi-minute test suites across commands and projects [12], obscuring when a wait’s tail begins.
Second, fine-grained thermal state is hidden from user space: unprivileged runtimes cannot read live GPU clocks or die temperatures and coarse OS thermal hints lag behind per-wait throttling, obscuring whether a cooling hold is needed.
Third, perishable recovery leaves a narrow error margin: pausing too early forfeits capacity if staying idle or erases the pause if resuming work, whereas pausing too late incurs handoff blocking and throttled prefill.

We present CoolFill, a lightweight user-space co-serving layer atop unmodified Apple MLX [28] that coordinates three mechanisms:
(1) conditional survival estimation, combining command structure with active-session history to estimate near-term return likelihood online;
(2) in-band speed sensing with a cooling ledger, timing uniform background chunks to detect GPU slowdown and track remaining cooling need; and
(3) erasure-consistent tail control, holding the GPU idle only when tool return is imminent enough for surviving foreground gain to outweigh background queue delay.
In a held-out Claude Code session replay on M4 (Section IV), CoolFill reduces median and mean Post-Tool TTFT by 19.2% and 7.9% over Full Backfill, reclaiming 66.1% and 33.2% of co-serving slowdown while retaining 91.5% of background delivery latency reduction.
Compared to a prediction-free periodic pulsing baseline, CoolFill achieves 2.7×× larger mean TTFT reduction while delivering background jobs faster, and finishes all foreground and background work 42.0 s sooner than Full Backfill itself despite holding the GPU idle during waits.
Our main contributions are:

• 
Thermal Characterization of On-Device Co-Serving: We show that continuous backfilling on fanless devices throttles post-tool prefill after handoff, and reveal that tool waits act as perishable thermal slack that restores speed only when preserved right before return.

• 
User-Space Sensing and Tail-Hold Scheduling: We design CoolFill, uniting online conditional survival estimation, in-band speed sensing with a cooling ledger, and erasure-consistent tail control.

• 
Open-Source Implementation and Real-Hardware Evaluation: We implement CoolFill without kernel or engine modifications atop Apple MLX, which we will release as open source, and validate it on fanless M4 hardware across real coding-agent workloads and thermal microbenchmarks.

### II Background and Motivation

#### II-A Co-Serving Model and the Free-Idle-Cycles Premise

As shown in Fig. 1, personal AI environments multiplex a shared local LLM engine [29, 30] and unified memory pool [28, 22] between an interactive foreground agent and deferrable background tasks.
In multi-step coding workflows such as Claude Code and Codex [12, 1, 2], foreground turns emit tool calls, await external executions, and run compute-bound prefill over newly appended tool outputs followed by KV-cached streaming decode [31, 32, 33].
Perceived interactivity hinges on Post-Tool TTFT, the latency from tool completion to the first new foreground token: because users watch intermediate outputs on screen to steer subsequent actions, stalls right after a tool finishes feel immediately sluggish, whereas token streaming typically outpaces human reading speed.
External waits span sub-second shell checks and file searches to multi-second test suites, builds, containerized commands, and API queries, leaving the local accelerator idle for seconds to tens of seconds.

Alongside the foreground session, shared local runtimes [14, 8] queue asynchronous background jobs such as local document summarization, codebase or log indexing, and cross-session memory consolidation [13], evaluated by per-item delivery latency from arrival to completion, including queueing delay.
Unlike inline operations such as synchronous prompt compaction on context overflow, which block the active turn on the foreground critical path, these decoupled tasks have no dependency on the current turn and can be scheduled across tool waits.

Co-serving around external tool waits is bracketed by two canonical policies: Postpone leaves the GPU idle throughout every wait and defers all background jobs until session end, whereas Full Backfill packs fine-grained background chunks into every wait and yields the GPU once the current in-flight chunk finishes.
Existing GPU preemption and LLM serving schedulers [19, 34, 15, 16, 17, 35, 36], agent multiplexers [20, 22], and online–offline harvesters [21] assume active cooling or ample thermal headroom.
Under that assumption, once memory contention and preemption overhead are kept low, idle GPU cycles during external waits appear to be cost-free spare capacity whose saturation cannot slow subsequent foreground turns.

#### II-B Hidden Thermal Cost and Perishable Slack

Contrary to this free-capacity premise, our measurements on a fanless personal laptop show that filling tool-wait idle periods imposes a steep hidden penalty on foreground responsiveness.
We replay a 68-step coding trace alongside 56 queued background jobs on a fanless Apple M4 MacBook Air (24 GB unified memory) running 4-bit Qwen2.5-7B.
In Fig. 2(a), Full Backfill cuts mean background delivery latency by 64.8% over Postpone, from 1824 s down to 643 s, yet Fig. 2(b) shows it inflates mean Post-Tool TTFT by 41.5%, from 3.71 s to 5.26 s per step (+8.1% total foreground runtime).
Even though both foreground and background KV caches stay resident in memory without swapping or recomputation, draining an in-flight background chunk at tool return accounts for only 28% of this slowdown; the remaining 72% occurs after the GPU has returned to the foreground.

Fig. 2: 68-step coding workflow on a fanless M4 MacBook Air running 4-bit Qwen2.5-7B: (a) Full Backfill cuts mean background delivery latency by 64.8% over Postpone; (b) however, Full Backfill inflates mean Post-Tool TTFT by 41.5%, with 72% of the penalty occurring after GPU handoff; (c) active GPU clocks decay across matched long prefills.

Fig. 3: Controlled microbenchmarks on M4 MacBook Air (4-bit Qwen2.5-7B, three runs): (a) from a cold start, GPU clocks drop past a ∼150 s thermal knee while prefill slows twice as much as decode; (b) a 5 s pure-idle pause cuts service TTFT by 38.9% near the 120 s rest reference, whereas idling 10–15 s partially rebounds as wake-up clocks step down despite continued cooling; (c) resuming decode for 20–60 s after a 5 s pause erases over 92% of TTFT savings.

Tracking active GPU clocks across matched long-prefill steps in Fig. 2(c) reveals why: Postpone sustains 1439–1470 MHz (1411 MHz token-weighted mean), whereas Full Backfill starts at 1335 MHz on Step 1, drops to 1055 MHz by Step 9, and sinks to ∼933 MHz across Steps 41–43 for a 1046 MHz mean.
Packing background inference into every wait eliminates passive cooling intervals, accumulating heat across turns until dynamic voltage and frequency scaling (DVFS) [37, 26] steps down GPU clocks [38, 39, 40].
Sustained-load microbenchmarks from a cold start in Fig. 3(a) confirm why tool returns suffer worst: across back-to-back requests (2,048 input and 128 output tokens), prefill clocks fall from 1437 MHz to 972 MHz past a ∼150 s thermal knee, slowing compute-bound prefill by 42.4%–47.0% versus only 20.4%–25.6% per token for bandwidth-bound decode [4, 41].

To measure how much idle time restores speed once the chassis is warm, we profile a 468-token prefill step over a cached 11,365-token prefix across three counterbalanced runs, each preceded by 60 s of continuous pre-heating.
As shown in Fig. 3(b), a 5 s pure-idle pause cuts post-pause service TTFT by 38.9% (5.35 s to 3.27 s), nearly matching the 120 s rest reference (3.11 s) even though pre-step die temperature drops only from 72.4 ∘C to 66.5 ∘C via rapid die-to-package heat spreading [26, 27].
Extending idle to 10 s or 15 s cools the die further to 62.9 ∘C and 61.0 ∘C, yet service TTFT rebounds to 4.19 s and 3.97 s as active clocks drop to 969 MHz and 1027 MHz, indicating that deeper power-gating on a warm chassis wakes the GPU under a conservative initial clock cap.
Crucially, Fig. 3(c) shows that this recovery is perishable: resuming even lower-power single-stream decode for 20 s or 60 s after a 5 s pause drives service TTFT back to 5.26 s and 5.19 s, erasing 95.4% and 92.0% of the TTFT reduction.
Takeaway: On fanless devices, external tool waits are not free cycles to saturate indiscriminately, but perishable thermal slack, calling for Tail-Protected Backfill (Fig. 1(c)) to harvest early wait capacity while reserving a brief ∼5 s cooling hold right before tool return.

#### II-C User-Space Constraints and Online Scheduling Challenges

Unlike kernel DVFS governors [38, 42, 43, 41] or privileged edge thermal managers [44, 45, 40], mainstream local LLM runtimes such as llama.cpp [46], Apple MLX [28], MLC-LLM [10], and ExecuTorch [9] execute entirely as unprivileged user-space processes.
Operating systems such as macOS prohibit standard user-space applications from locking GPU clocks or polling live frequency and die-temperature counters, exposing at most coarse, lagging system-wide thermal hints and leaving chunk dispatch versus idle holding during tool waits as the sole practical control lever.

Operating this lever online requires knowing when to stop dispatching chunks and whether the GPU needs recovery, yet simple heuristics fail across three challenges.
First, wide return-time variance defeats static schedules: because calls even to the same tool span milliseconds to minutes, fixed periodic pauses land mid-wait where resumed backfilling erases them, whereas static wait caps leave heavy-tailed waits underutilized (Section III-B).
Second, inferring thermal state in user space is confounded: holding blindly when cool or already recovered wastes throughput, yet foreground prefill latency shifts with growing KV context, decode latency barely reflects clock droop, and idle intervals emit no timing signal (Section III-C).
Third, perishable recovery penalizes both early and late holds: under timing uncertainty, pausing too early forfeits throughput and risks deep-idle wake-up clock caps if kept idle or erases the pause if work resumes, whereas pausing too late incurs handoff blocking and throttled prefill (Section III-D).

### III CoolFill Design and Implementation

#### III-A Architecture Overview

As shown in Fig. 4, CoolFill operates as an unprivileged user-space layer between agent applications and an unmodified local LLM engine.
Upstream, it tracks foreground tool calls and returns alongside Nq​(t)N\_{q}(t) queued background prompts; downstream, a safe-point executor runs fine-grained background chunks within a bounded background KV budget, draining only the in-flight unit upon tool return (Section III-E).
At each safe point, three modules address the online challenges in Section II-C:

• 
Return-Time Predictor ({-0.6pt}{1}⃝): Tackles return-time variance via conditional survival estimation over command structure and session history to output return likelihood (Section III-B).

• 
Speed Sensor & Cooling Ledger ({-0.6pt}{2}⃝): Tackles hidden thermal state via in-band speed sensing, charging cooling credit by timing uniform background prefill chunks and draining it while idle (Section III-C).

• 
Tail-Hold Scheduler ({-0.6pt}{3}⃝): Tackles perishable recovery via erasure-consistent tail control, pairing an entry guard with tail holds triggered when surviving foreground benefit exceeds queue cost (Section III-D).

Fig. 4: Layered architecture of CoolFill between upper-layer agent applications and an unmodified local LLM engine, coordinating three user-space modules ({-0.6pt}{1}⃝–{-0.6pt}{3}⃝) across fine-grained safe points.

#### III-B Online Conditional Survival Estimation

To handle wide tool-wait variance, the Return-Time Predictor (module {-0.6pt}{1}⃝ in Fig. 4) builds on a hierarchical survival predictor organized around tool-call command semantics.
In real coding-agent workflows [12], fast file reads, edits, and status checks finish in milliseconds, whereas test suites, builds, and network fetches span seconds to minutes even under identical coarse tool names.
To capture command-level differences without overfitting to raw argument strings, CoolFill extracts a three-tier semantic key: a parameter-stripped command skeleton with an argument-length bucket (L3L\_{3}), an executable and subcommand tag (L2L\_{2}), and a coarse tool type (L1L\_{1}).
When querying prior empirical survival tables built from historical sessions, CoolFill applies semantic backoff (L3→L2→L1L\_{3} L\_{2} L\_{1}, then cross-session tool priors before global marginals) whenever sample support is thin, preventing sparse long-running commands from being misclassified using frequent short-call marginals.

During live execution, CoolFill performs online conditional survival estimation by fusing this command-level prior with completed waits from the active project session conditioned on elapsed wait time.
For an in-flight call of unknown total duration TT, let tt denote elapsed wait time, R=T−tR=T-t the remaining wait, and xtx\_{t} the command key available at tt.
Conditioning both the prior table and active-session history on survival T>tT>t at safe point tt enables O⁡(1)O(1) lookups of near-term return probability P⁡(R≤w∣T>t,xt)P(R≤ w T>t,x\_{t}) and truncated expected wait 𝔼[min(R,w)∣T>t,xt]{E}[(R,w) T>t,x\_{t}] over any candidate hold ww.
When external agent wrappers report parsed command arguments (L2/L3L\_{2}/L\_{3}) slightly after foreground decode ends (tfeat>0t\_{feat}>0), CoolFill withholds multi-second tail holds while t<tfeatt<t\_{feat} and updates the conditional survival curve once xtfeatx\_{t\_{feat} } arrives.

#### III-C In-Band Speed Sensing and Depletable Cooling Ledger

Fig. 5: Single-window walkthrough of CoolFill’s closed-loop control: {-0.6pt}{1}⃝ a fixed-offset prefill probe calibrates cooling credit, which holds steady during decode; once {-0.6pt}{2}⃝ surviving foreground benefit crosses queue delay cost, {-0.6pt}{3}⃝ the scheduler triggers a contiguous tail cooling hold that drains credit across the cooling window.

To detect GPU thermal throttling in user space without hardware counters, the Speed Sensor (module {-0.6pt}{2}⃝ in Fig. 4) uses uniform fixed-offset background prefill chunks as an in-band speedometer.
Foreground prefill latency shifts upward as session KV context grows even at constant clock speed, whereas bandwidth-bound decode steps respond weakly to clock droop (Fig. 3(a)) and idle periods emit no execution timing.
In contrast, every background job starts from zero KV context under uniform prefill chunking, making a fixed post-warmup prefill chunk offset pospos (Fixed-Offset Probe in Fig. 5) free of context-length confounding.
Comparing its measured execution time tobs​(pos)t\_{obs}(pos) against cool-state reference tref​(pos)t\_{ref}(pos) measures relative slowdown at a fixed offset:

| e^obs=max⁡(0,tobs​(pos)tref​(pos)−1).{e}\_{obs}=(0,{t\_{obs}(pos)}{t\_{ref}(pos)}-1). |
| (1) |
To track how much idle cooling is still needed across decode and idle intervals that emit no prefill probes, CoolFill maintains a depletable cooling ledger (middle track of Fig. 5).
At step {-0.6pt}{1}⃝ in Fig. 5, completing a fixed-offset probe calibrates cooling credit zobs=αrec​e^obsz\_{obs}=\_{rec}{e}\_{obs}, the fraction of foreground prefill latency that idling can recover (with slope αrec\_{rec}), and resets wait-time idling τidle←0\_{idle}arrow 0.
During subsequent decode steps, credit holds steady without unverified replenishment; whenever the GPU idles during waits, whether from entry guards, empty queues, or scheduled holds, remaining credit drains linearly across characteristic device cooling horizon W0W\_{0}:

| z⁡(τidle)=zobs​max⁡(0, 1−τidleW0).z(\_{idle})=z\_{obs}(0,1-{\_{idle} }{W\_{0} }). |
| (2) |
When the SoC is already cool (e^obs≈0{e}\_{obs} 0) or has idled across W0W\_{0}, z⁡(τidle)=0z(\_{idle})=0 automatically prevents unnecessary waiting.

#### III-D Erasure-Consistent Tail Control

Algorithm 1 Safe-Point Co-Serving Control in CoolFill

To prevent in-flight handoff collisions without blocking multi-second cooldowns, the Tail-Hold Scheduler (module {-0.6pt}{3}⃝ in Fig. 4) decouples sub-second collision guards from multi-second tail holds across two timescales (top track of Fig. 5).
Because a single background unit (δ≪W0 W\_{0}) yields negligible cooling on its own, step-level lookahead defers work only in the final δ before return, too late to cool the die; CoolFill therefore restricts step-level checks to immediate handoff safety.
At wait onset when Nq​(0)>0N\_{q}(0)>0, a brief entry guard of duration τentry\_{entry} (aborted immediately on tool return) absorbs ultra-short local tool completions before launching a prefill chunk, while mid-wait collision cost B(t;δ)=𝔼[(δ−R)+∣T>t,xt]B(t;)={E}[(-R)\^{+} T>t,x\_{t}] triggers only single-step holds of length δ.

To decide when to initiate a multi-second cooldown, CoolFill applies erasure-consistent valuation, holding the GPU idle only when surviving foreground speedup exceeds background queue delay cost (bottom track of Fig. 5).
Under uncertain return timing, if a pause of length w∈(0,W0]w(0,W\_{0}] expires before the tool returns (R>wR>w), resuming background execution reheats the die and erases the premature cooldown (Fig. 3(c)).
Rather than crediting naive expected idle time 𝔼⁡[min⁡(R,w)]{E}[(R,w)], CoolFill conservatively credits prefill savings only on realizations where the tool returns within the contiguous hold (R≤wR≤ w):

| ΔCcapEC(w)=T^fastzrem𝔼[min(1,R/Wrem)𝕀(R≤w)|T>t,xt], C\_{cap}\^{EC}(w)={T}\_{fast}z\_{rem}{E}[(1,R/W\_{rem}){I}(R≤ w)|T>t,x\_{t}], |
| (3) |
where zrem=z⁡(τidle)z\_{rem}=z(\_{idle}), Wrem=(W0−τidle)+W\_{rem}=(W\_{0}-\_{idle})\^{+} is the remaining unspent cooling window (with Δ​CcapEC​(w)=0 C\_{cap}\^{EC}(w)=0 when Wrem=0W\_{rem}=0), and T^fast{T}\_{fast} is the cool-state foreground prefill baseline estimated online from completed post-tool input sizes in the session.
Early in a wait when near-term return probability is diffuse, surviving benefit stays below queue-weighted background delay

| ΔCbg(w)=λNq(t)𝔼[min(R,w)∣T>t,xt], C\_{bg}(w)=\_{q}(t){E}[(R,w) T>t,x\_{t}], |
| (4) |
where preference weight λ≥0≥ 0 converts job-seconds of background queue delay into equivalent foreground latency (λ→0 0 prioritizes foreground protection; λ→∞ recovers Full Backfill), suppressing premature holds that would later be erased.
Combining Δ​CcapEC​(w) C\_{cap}\^{EC}(w) with the expected reduction in in-flight handoff blocking Δ​Chand​(w) C\_{hand}(w) from holding for ww, once Δ​Chand​(w)+Δ​CcapEC​(w) C\_{hand}(w)+ C\_{cap}\^{EC}(w) crosses Δ​Cbg​(w) C\_{bg}(w) at step {-0.6pt}{2}⃝ in Fig. 5, CoolFill triggers a contiguous tail cooling hold w∗≤W0w\^{*}≤ W\_{0} at step {-0.6pt}{3}⃝ and drains the cooling ledger up to tool return.

Finally, to recover gracefully when a heavy-tailed tool call outlives a scheduled hold (T>t+w∗T>t+w\^{*}), CoolFill regulates subsequent holds via progress-gated re-qualification.
Permanently disabling holds after one expiry would leave the eventual return unprotected, whereas re-arming immediately after a single decode token would cause repeated stalling.
After an expired hold, the scheduler starts another cooling hold only once the executor completes a minimum background progress threshold WrearmW\_{rearm} and observes a fresh positive probe slowdown e^obs>0{e}\_{obs}>0, simultaneously confirming renewed heat buildup and recalibrating the cooling ledger after reheat erasure.
As summarized in Algorithm 1, evaluating candidate holds via prefix-sum survival tables requires only O⁡(1)O(1) lookups and scalar arithmetic at each safe point.

#### III-E Implementation

TABLE I: End-to-End Real-Hardware Co-Serving Performance on Fanless Apple M4 MacBook Air (4-bit Qwen2.5-7B, 33 Foreground Steps up to 24.4K KV + 24 Background Tasks; times in seconds). Postpone is the isolated reference (Δ​TTFT=0=0); parentheses report tasks completed during tool waits.

| Policy |
| Mean TTFT |
| P50 / P90 TTFT |
| Mean Δ |
| P50 Δ |
| Handoff / Post Δ |
| BG Delivery |
| All-Work Wall |
| Postpone (Isolated Ref.) |
| 10.13 |
| 4.51 / 30.05 |
| 0.00 (Ref.) |
| 0.00 (Ref.) |
| 0.00 / 0.00 |
| 1299.4 (0/24) |
| 2064.3 |
| Full Backfill |
| 13.29 |
| 6.36 / 43.18 |
| +3.16 |
| +1.85 |
| +0.52 / +2.64 |
| 619.3 (14/24) |
| 1901.9 |
| Periodic (20s/5s) |
| 12.90 |
| 5.95 / 42.92 |
| +2.77 (−-12.4%) |
| +1.44 (−-22.1%) |
| +0.35 / +2.42 |
| 685.1 (12/24) |
| 1906.6 |
| CoolFill (λ=0.0024=0.0024) |
| 12.24 |
| 5.14 / 40.41 |
| +2.11 (−-33.2%) |
| +0.63 (−-66.1%) |
| +0.08 / +2.04 |
| 676.9 (12/24) |
| 1859.9 |
| CoolFill (λ=0.0004=0.0004) |
| 12.18 |
| 5.13 / 40.44 |
| +2.05 (−-35.3%) |
| +0.61 (−-66.8%) |
| +0.07 / +1.98 |
| 690.1 (11/24) |
| 1864.3 |
| Oracle (λ=0.0024=0.0024, Diag.) |
| 11.97 |
| 5.17 / 39.49 |
| +1.84 (−-41.7%) |
| +0.65 (−-64.7%) |
| +0.05 / +1.80 |
| 685.5 (11/24) |
| 1854.5 |
Fig. 6: End-to-end co-serving on M4 MacBook Air: (a) median Post-Tool TTFT vs. background delivery latency trade-off; (b) median and decomposed mean excess Δ above Postpone; (c) cumulative background completions over wall-clock time.

We implement CoolFill in Python atop an unmodified Apple MLX runtime [28] without custom Metal kernels, using native 4-bit quantized layers, RoPE, and reusable KVCache state.
Background jobs execute across 128-token prefill chunks and single-token decode steps; upon foreground tool return, the worker calls mx.eval to synchronously drain at most the single in-flight unit.
At most one unfinished background job holds an allocated GPU KV cache in unified memory across windows to avoid OS swap and foreground KV eviction [16, 33], while the remaining Nq​(t)−1N\_{q}(t)-1 queued requests stay as CPU prompts.
On Apple M4, we set speed probe offset pos=[512,640)pos=[512,640) (the fifth 128-token chunk, past initial warm-up, with shorter prompts retaining the current ledger value), cool-state reference tref​(pos)=0.73t\_{ref}(pos)=0.73 s, recovery slope αrec=0.92\_{rec}=0.92, cooling horizon W0=5.0W\_{0}=5.0 s from Fig. 3(b), entry guard τentry=0.25\_{entry}=0.25 s, re-qualification threshold WrearmW\_{rearm} to one background job (1,728 tokens), and default preference λ=0.0024=0.0024.
Offline survival priors are built from 1,391 sessions and 113,117 tool waits in TraceLab v0.0.2 [12], where active-session fusion reduces 5 s return-probability Brier error by 19.4%.

### IV Evaluation

#### IV-A Experimental Setup

Hardware and Protocol.
We evaluate all policies on a fanless Apple M4 MacBook Air (24 GB unified memory) running 4-bit Qwen2.5-7B [23] atop our shared safe-point substrate (Section III-E), with Low Power Mode disabled and zero memory swap across all runs.
Following LLM co-serving methodology [17, 21, 12], our harness replays recorded tool-wait durations and prompt token sequences while executing full GPU forward passes.
Before each run, an external fan cools the laptop to a cold baseline followed by a 120 s fan-off settle, logging timestamps and 12-channel die temperatures on a unified monotonic clock.

Workload.
The foreground replays a held-out Claude Code repository session from TraceLab [12] (excluded from the offline survival prior) interleaving grep, Read, Edit, Python tests, and git checks across three consecutive passes (33 tool-return steps up to 24,351 KV tokens, transitioning from cold start in Pass 1 to sustained warm operation in Passes 2–3).
Concurrently, 24 background summarization tasks arrive (8 per pass, each 1,600 input and 128 output tokens, 3,384 safe-point units total), draining unfinished tasks once the foreground ends.

Baselines and Metrics.
Alongside Postpone and Full Backfill (Section II-A), we evaluate: Periodic (20s/5s), inserting up to 5.0 s of idle cooling after every 20.0 s of background work; CoolFill at our calibrated operating point (λ=0.0024=0.0024) and an eager setting (λ=0.0004=0.0004); and a clairvoyant Oracle feeding exact remaining wait RR into the same controller (λ=0.0024=0.0024).
Alongside Table I’s latency and wall-time metrics, we track tail cooling coverage: the mean fraction min⁡(τtail,W0)/W0(\_{tail},W\_{0})/W\_{0} preserved contiguously right before return across long waits (≥W0≥ W\_{0}).

#### IV-B End-to-End Co-Serving Performance

Latency Trade-Off and Excess TTFT.
In Table I and Fig. 6, Full Backfill cuts background delivery latency by 52.3% over Postpone, but adds +1.85 s median (+41.0%) and +3.16 s mean (+31.2%) excess Δ (+156.5 s foreground session time), with 83.5% (+2.64 s) occurring after GPU handoff (Fig. 6(b)).
Periodic (20s/5s) idles for 42.8 s yet reclaims only 22.1% of median and 12.4% of mean excess Δ as resumed backfilling reheats mid-wait pauses, leaving it strictly inside the trade-off interior (Fig. 6(a)).
In contrast, CoolFill strictly dominates Periodic on both foreground and background axes: at λ=0.0024=0.0024, it lowers median and mean Post-Tool TTFT by 19.2% (−-6.4% under Periodic) and 7.9% (−-2.9% under Periodic) over Full Backfill, reclaiming 66.1% and 33.2% of excess Δ (2.7×× Periodic), cutting handoff blocking by 85.3%, and recovering 50.2% (−-78.6 s) of foreground session slowdown while retaining 91.5% of background latency reduction.
Setting λ=0.0004=0.0004 reclaims 66.8% of median and 35.3% of mean excess Δ while retaining 89.6% of background latency reduction.

Median vs. Mean and Oracle Comparison.
Reclamation is higher at the median than at the mean as 90th-percentile TTFT on long turns reaches 30.05 s even under isolated Postpone; a 5 s pre-return cooldown accelerates the initial prefill sprint, whereas multi-ten-second prefills warm the die mid-turn.
Relative to the clairvoyant Oracle (λ=0.0024=0.0024, 83.1% tail cooling coverage, reclaiming 41.7% of mean excess Δ), online CoolFill captures 80% of Oracle’s mean excess-TTFT reduction and matches its median without future return knowledge.

All-Work Completion.
Despite idling for 52.3 s during waits at λ=0.0024=0.0024, CoolFill finishes all foreground and background work 42.0–46.7 s sooner than Full Backfill and Periodic (Fig. 6(c)), as cooler handoffs sustain higher GPU speed across heavy foreground turns.

#### IV-C Hardware Thermal and Throughput Verification

Fig. 7: M4 hardware verification: (a) pre-return die temperature before peak-context 4,058-token turns in Passes 2–3; (b) post-handoff throughput across all six matched long prefills (≥≥4,000 tokens).

Pre-Return Die Temperature.
Because M4 GPU thermal channels power-gate while idle (becoming unreadable at the end of a cooling hold), we sample the 12 always-on CPU die sensors on the shared M4 silicon right before tool return (t≤treturnt≤ t\_{return}).
Before peak-context 4,058-token turns following 32 s waits in Passes 2–3 (Fig. 7(a)), mean pre-return temperature stays elevated under Full Backfill (69.9 ∘C) and Periodic (70.9 ∘C), but drops to 68.2 ∘C and 66.6 ∘C under CoolFill (λ=0.0024,0.0004=0.0024,0.0004) and 65.6 ∘C under Oracle toward Postpone’s 59.5 ∘C floor.

Post-Handoff Throughput.
Mirroring this cooling gradient, mean throughput across all six matched ≥≥4,000-token prefills (Fig. 7(b)) rises monotonically from 91.7 tok/s under Full Backfill and 93.6 tok/s under Periodic (+2.0%) to 96.7 and 98.1 tok/s under CoolFill (+5.4% and +6.9%) and 99.5 tok/s under Oracle (+8.5%, vs. Postpone’s 127.4 tok/s ceiling).

#### IV-D Component Ablation and Sensitivity Analysis

Fig. 8: Thermally calibrated simulator evaluation: (a) component ablations at medium load; (b) warm-phase tail coverage across background loads; (c) λ trade-off frontier.

Component Ablation.
Using a deterministic thermally calibrated simulator parameterized by Section II-B to eliminate ambient drift across sweeps (Fig. 8(a)), full CoolFill (λ=0.0024=0.0024, 24 jobs) achieves 45.9% all-window tail cooling coverage (68.8% in warm Passes 2–3) with only 11.5 s erased early idle, 1.24 s handoff drain, and 448.5 s background delivery.
Replacing survival timing with Periodic pulsing (w/o Survival) cuts coverage to 17.9% while raising erased early idle 2.6×× (30.0 s) and handoff drain 5.7×× (7.1 s).
Replacing the depletable ledger with a fixed credit (w/o Ledger) over-pauses when cool or recovered, raising erased idle 3.7×× (42.9 s, 527.4 s delivery) and lowering coverage to 39.4%.
Removing erasure-consistent valuation (w/o EC) credits premature pauses later erased by backfilling, inflating erased idle 6.5×× (74.0 s, 532.4 s delivery) and collapsing tail coverage to 4.9%; disabling only the 0.25 s entry guard increases handoff drain by 57.4% (to 1.96 s).

Load and λ Sensitivity.
Across Light (12), Medium (24), and Heavy (42) job queues in Fig. 8(b), Full Backfill’s warm-tail coverage falls from 33.3% (natural queue exhaustion) to 0% under Medium/Heavy backlogs and Periodic drops from 38.8% to 16.1%, whereas CoolFill sustains 79.7%, 68.8% (4.3×× Periodic), and 43.1% (2.7×× Periodic) while delivering jobs faster than Periodic at Medium (448.5 s vs. 454.6 s) and Heavy (754.1 s vs. 777.6 s) loads.
Sweeping λ∈[0.0004,0.0128][0.0004,0.0128] in Fig. 8(c) traces a smooth frontier dominating Periodic, rising from 34.4% (λ=0.0128=0.0128) to 68.8%–70.3% (λ∈[0.0024,0.0008][0.0024,0.0008]) before hooking down to 57.2% at overly eager λ=0.0004=0.0004 due to re-qualification lockouts.
Across 31-minute sessions, CoolFill adds <<0.5 s total CPU overhead.

### V Conclusion

On fanless personal devices, external tool waits in agentic LLM workflows are not free idle cycles to saturate indiscriminately, but perishable thermal slack whose recovery survives only when preserved right before tool return.
CoolFill turns this insight into an unprivileged user-space co-serving layer atop unmodified local LLM engines by uniting online conditional survival estimation, in-band speed sensing with a depletable cooling ledger, and erasure-consistent tail control.
Evaluated on fanless Apple M4 hardware, CoolFill cuts median and mean Post-Tool TTFT by 19.2% and 7.9% over continuous backfilling, reclaiming 66.1% and 33.2% of co-serving slowdown while retaining 91.5% of background delivery latency reduction and completing all foreground and background work faster overall.
