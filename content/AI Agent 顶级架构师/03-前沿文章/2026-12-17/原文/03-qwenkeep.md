# 原文存档｜When to Remember: Working-Set Scheduling for Agentic RL Rollouts

> 来源：arXiv 2612.22039　｜　日期：2026-12-14
> 原文链接：https://arxiv.org/abs/2612.22039
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Agentic reinforcement learning (RL) requires efficient rollout generation
across multi-turn model and tool interactions. Synchronous rollouts advance
a fixed batch of trajectories whose mean context length generally grows
as execution progresses. Early in a rollout, admitting more trajectories
can sustain efficient decode batches while others execute tools. As
contexts grow, the marginal benefit of additional decode concurrency
falls, while rebuilding evicted state becomes more expensive.
Hybrid LLMs further constrain state retention through two capacities:
context-dependent KV cache and fixed-size recurrent state per trajectory.
We introduce QwenKeep, a two-phase working-set scheduler that decides
when to favor state reuse over additional concurrency and how much work
to admit while preserving that reuse. It initially favors decode
concurrency, then switches to cache-first admission when estimated prefill savings outweigh the decode cost of reduced concurrency. KV-cache and recurrent-state budgets jointly bound the protected working set, with
reservations for subsequent context growth.
We implement QwenKeep on SGLang and evaluate it on four benchmarks with the hybrid Qwen3.5-397B and full-attention Qwen3-235B models.
On Qwen3.5-397B, QwenKeep achieves speedups of 1.76××,
3.71××, 2.02××, and 1.08×× over SGLang Model Gateway on Qwen-DeskWork-Bench, SWE-bench, Terminal-Bench, and τ2^{2}-bench, respectively.

### 1 Introduction

Agentic tasks are becoming increasingly important in real-world AI applications,
requiring multi-turn interactions with tools and environments
(Yao et al., 2023; Schick et al., 2023; Wang et al., 2024; Yang et al., 2024).
Agentic reinforcement learning (RL) develops these capabilities through
interaction and reward feedback
(Jin et al., 2025; Qian et al., 2025; Wang et al., 2025).
Unlike online serving with continuously arriving tasks, synchronous agentic RL
operates on a fixed batch of trajectories (Sheng et al., 2025).
Without new trajectories continually entering the batch, the mean context length
generally grows as execution progresses
(§3, Figure 2(a)).
As trajectories alternate between model execution and tool use, the
scheduler must decide how many trajectories to advance and whose state
to preserve across turns. These decisions change in value as contexts
grow throughout a rollout.

Figure 1: Decode gain and prefill cost (Qwen3.5-397B).

Figure 2: Context, concurrency, and reuse (DeskWork-Bench).

Early in a rollout, admitting more trajectories can sustain larger decode
batches while other trajectories execute tools. At short contexts, the
resulting batching gains can outweigh the cost of rebuilding evicted state.
As contexts grow, prefix recomputation becomes more expensive, while the
marginal benefit of additional decode concurrency decreases
(§3.1–3.2,
Figure 2). Maintaining high concurrency throughout
the rollout can therefore sacrifice increasingly valuable cross-turn reuse.

Preserving cross-turn state avoids repeated prefix computation, but limits
how many trajectories can remain active. In hybrid models such as
Qwen3.5-397B (Qwen Team, 2026), this working set is constrained by two
distinct capacities: a KV cache that grows with context length and a
fixed-size recurrent state for each retained trajectory. Either pool can
limit admission even when the other has available capacity
(§3.3, Figure 3). A scheduler
must account for both when deciding whether to admit additional work.

We introduce QwenKeep, a two-phase working-set scheduler for synchronous
agentic RL. Building on cache-aware scheduling and cross-turn state
management (Li et al., 2025; Kang et al., 2026; Chen et al., 2026c; Xu et al., 2026a),
QwenKeep separates this problem into two decisions: when to prioritize
state reuse over additional concurrency, and how much work to admit while
preserving that reuse. It initially favors decode concurrency and then
transitions to a cache-first policy. The online transition weighs saved
prefill computation against the decode cost of reduced concurrency;
cache-first admission bounds the protected working set using both
KV-cache and recurrent-state budgets
(§4–5, Figure 4).

We evaluate QwenKeep with Qwen3.5-397B and Qwen3-235B on our internal
Qwen-DeskWork-Bench, SWE-bench (Jimenez et al., 2024),
Terminal-Bench (Merrill et al., 2026), and τ2^{2}-bench (Barres et al., 2025).
On Qwen3.5-397B, QwenKeep achieves speedups of 1.76××, 3.71××,
2.02××, and 1.08×× over SGLang Model Gateway, respectively
(Figure 5 and Table 1).

Our contributions are as follows:

(1) Characterizing concurrency and state reuse.
We characterize how context growth changes the relative benefits of
decode concurrency and cross-turn state reuse on Qwen3.5-397B, and show
how KV-cache and recurrent-state capacities jointly constrain its
trajectory working set.

(2) Online transition and joint-budget admission.
We propose QwenKeep to decide when to favor state reuse and how much
work to admit under both memory budgets. Its online transition compares
prefill savings with the decode cost of reduced concurrency; growth
reservations account for the subsequent needs of admitted trajectories.

(3) End-to-end performance and mechanism evaluation.
We report end-to-end rollout performance on both models and use
controlled experiments on Qwen3.5-397B to examine the contributions of
individual scheduling mechanisms.

### 2 Background and Related Work

#### Multi-turn agentic RL rollouts.

A rollout batch contains trajectories that alternate between LLM calls
and tool execution (Luo et al., 2026; Gao et al., 2026b). Synchronous RL
waits for the required trajectories to finish, making batch makespan the
rollout objective (Xu et al., 2026a). The trajectory working set
includes admitted trajectories executing model calls or waiting for tools;
running requests are only the subset executing in the inference engine.

#### Prefill–decode competition.

Prefill processes prompt tokens in parallel; decode generates tokens
incrementally. Batching amortizes model-weight reads, while longer
contexts increase KV-cache traffic. Prefix reuse avoids repeated prefill
(Zheng et al., 2024). Admitting more trajectories can increase decode
concurrency but also evict reusable state, making recomputation compete
with decode for GPU service (Chen et al., 2026c).

#### State footprint of hybrid LLMs.

Full-attention KV caches grow with context length, whereas recurrent
layers retain states of fixed dimensions
(Gu & Dao, 2024; Yang et al., 2025). Hybrid models combine both,
including Qwen3.5, Kimi K3, GLM-5.3-Flash, and Nemotron 3 Ultra
(Qwen Team, 2026; Kimi Team, 2026; Z.ai, 2026; NVIDIA, 2026). Prefix reuse requires matching
KV entries and recurrent state. KV capacity bounds retained tokens;
recurrent-state capacity bounds state copies, including checkpoints and
execution buffers. Either resource can constrain the trajectory working set.

#### Related systems.

Online serving systems optimize prefix reuse, prefill–decode scheduling,
and distributed request placement
(Zheng et al., 2024; Agrawal et al., 2024; Srivatsa et al., 2025).
Agentic systems adapt concurrency and rollout scheduling
(Chen et al., 2026c; Kang et al., 2026; Xu et al., 2026a; Chen et al., 2026b), and preserve state
across external interactions (Abhyankar et al., 2024; Gao et al., 2024; Li et al., 2025).
Building on these directions, QwenKeep treats rollout progress as a two-stage
working-set control problem, jointly accounting for decode batching versus
prefill recomputation and KV-cache versus recurrent-state capacity.
We discuss these systems and the serving primitives that support reuse
in more detail in Appendix D.

Figure 3: Hybrid-state occupancy and per-worker concurrency bounds using
the Qwen3.5-397B pools in Table A.1. The KV
bound assumes 64-token pages and no prefix sharing. With extra buffering
and overlapped scheduling, SGLang budgets five state slots per running request,
giving ⌊640/5⌋=128 640/5=128. Shading marks the tighter memory bound.

### 3 Resource Trade-offs in Agentic RL Rollouts

Unlike continuous online serving, synchronous agentic RL rollouts advance
a fixed batch of trajectories toward completion. To characterize this
progression, we profile Qwen3.5-397B rollouts using SGLang Model Gateway
and ThunderAgent. Despite differences in admission policies, the mean
prompt length of in-flight client requests increases as the batch progresses
(Figure 2(a)). Based on this observation, we
examine how changing inference costs create a scheduling trade-off between
trajectory concurrency and cross-turn reuse, and how two memory-capacity
constraints bound the working set in hybrid models.

#### 3.1 Context Growth Changes Compute Costs

Prefill and decode are the two main phases of LLM inference, but their
execution patterns create different resource bottlenecks. Prefill processes
many input tokens in parallel, reusing model weights across tokens and
achieving high arithmetic intensity; it is therefore typically compute-bound.
Decode generates one token per request per step and performs less computation
per byte fetched, so it is typically
memory-bandwidth-bound (Agrawal et al., 2024).

As contexts grow, decode incurs more KV-cache traffic per generated token.
Although batching amortizes model-weight reads across requests, KV-cache
traffic grows with batch size, reducing the marginal throughput gain from
additional concurrency (Liu et al., 2024). Meanwhile, prefill must process more
input tokens, making context recomputation increasingly expensive
(Figure 2).

These trends shift the balance between the throughput benefit of
larger decode batches and the cost of potential cache evictions. As contexts
grow, additional concurrency yields smaller gains, while rebuilding an
evicted context requires increasingly expensive prefill. These measurements
motivate adapting scheduling priorities as the rollout progresses rather
than using a fixed preference for concurrency or reuse.

#### 3.2 Concurrency Competes with Cross-Turn Reuse

In agentic rollouts, the trade-off between decode batching and prefill
recomputation becomes a conflict between trajectory concurrency and
cross-turn state retention. Each trajectory
advances through multiple model turns interleaved with tool execution.
Admitting more trajectories increases the pool of ready work while others
execute tools, but also increases the state that must be retained across
turns. Under limited capacity, new admissions can evict the cached state
of trajectories waiting for tools, forcing repeated prefill when they resume. This cycle is commonly known
as KV-cache thrashing (Kang et al., 2026; Li et al., 2025; Chen et al., 2026c).

Prior work mitigates cache thrashing by preserving KV cache across turns,
reducing repeated prefill. However, keeping cached state resident while
trajectories wait for tools leaves less capacity for admitting new
trajectories. Section 3.1 shows that, at
short contexts, prefill recomputation is relatively cheap while additional
decode concurrency offers substantial throughput gains. Early in a rollout,
admission policies that prioritize cache retention can therefore be overly
conservative: they restrict how many trajectories can advance to avoid
inexpensive recomputation.

Here, we compare SGLang and ThunderAgent on the same rollout workload
(Figure 2(b,c)). SGLang sustains higher concurrency,
but its cache hit rate falls markedly during the middle of the rollout.
ThunderAgent maintains a smaller running set and higher cache hit rates
over the same period. The two policies illustrate the competing benefits
of admitting more trajectories and preserving reusable state. Neither
running concurrency nor cache hit rate alone captures this balance;
the scheduling objective is the completion time of the entire rollout.

#### 3.3 Hybrid State Imposes Two Capacity Constraints

Increasing concurrency requires memory for more running requests, while
preserving cross-turn reuse requires keeping state in memory when
trajectories wait for tools. In hybrid models, each trajectory requires
both attention KV cache and recurrent state. Under a fixed memory partition,
KV-cache demand grows with context length, while each recurrent state has
a fixed size
(Figure 3(a,b)).

At short contexts, each request consumes relatively little KV cache, so
the KV pool can support more requests than the recurrent-state pool.
As contexts grow, the KV footprint per request increases, reducing the
concurrency that the same KV pool can support.
Figure 3(c) shows the resulting transition in our
Qwen3.5-397B configuration. Recurrent-state capacity is the tighter memory
bound at short contexts, while KV-cache capacity becomes tighter at longer
contexts. Both bounds apply throughout execution;
context growth changes which constraint is more restrictive. Admission and
cross-turn retention must therefore account for both resources as the
rollout progresses.

Addressing this scheduling problem requires adapting trajectory concurrency
and cross-turn state retention to changing compute costs, while accounting
for both KV-cache and recurrent-state capacity. Here, we present QwenKeep,
a two-phase working-set scheduler for agentic RL rollouts (Figure 4).
It prioritizes concurrency early, then protects reusable state as contexts
grow. Joint KV-cache and recurrent-state budgets bound the protected
working set to reduce expensive recomputation.

### 4 QwenKeep

#### 4.1 Design Overview

Figure 4: The decode-first and cache-first phases of QwenKeep.

QwenKeep makes two connected decisions: when state reuse is worth reducing
concurrency, and which trajectories fit in the resulting protected working
set. It schedules trajectories across model and tool turns, beginning with
a decode-first phase that allows more trajectories to advance,
supplying ready requests while others execute tools. As contexts grow and
state reuse becomes more valuable, it switches once to a cache-first
phase that restricts admission to preserve reusable state (Figure 4).

The cache-first phase controls a cross-turn working set of admitted
trajectories. A trajectory remains in this set while executing tools, so
its return is accounted for before new work is admitted. The online
transition uses the feasible cache-first working set to estimate the
concurrency cost of protecting state. Two constraints
bound the set: a KV-token budget that includes anticipated context growth,
and a recurrent-state budget for hybrid backends. This allows QwenKeep to
protect cross-turn reuse while leaving
room for admitted trajectories to continue progressing.

#### 4.2 Decode-First Phase

At short contexts, additional decode concurrency offers substantial
throughput gains while prefill recomputation is relatively inexpensive
(Section 3.1).
The decode-first phase allows trajectories to enter without
a fixed working-set cap, replenishing the engines with ready requests from
other trajectories. It accepts potential cache replacement in exchange for
greater decode concurrency and earlier trajectory progress.

Within the ready pool, longest-prefix-match (LPM) ordering prioritizes
requests with more reusable prefix tokens on their assigned worker,
combining high concurrency with available cache reuse
(§5.1, “Longest-prefix-match scheduling”).
QwenKeep also uses thin waiting to sustain high decode concurrency by
promptly replenishing running batches, while keeping the backend backlog
small for a fast transition to cache-first
(§5.1, “Thin waiting”).

#### 4.3 Online Phase Transition

QwenKeep determines when to switch by comparing the GPU service cost of the
two phases for the same recent workload. During decode-first execution, it
measures prefill and decode time from backend counters. For the same
observed token workload, it estimates the corresponding cache-first cost
using a router-provided candidate working set that satisfies the KV-cache and
recurrent-state budgets in Eq. 2. These budgets
determine the concurrency available to cache-first, connecting the phase
decision to both KV-cache and recurrent-state capacity
(§5.3, “Cost estimation”).

Let TpfDT_{pf}^{D} and TdecDT_{dec}^{D} denote measured
prefill and decode service time summed across workers in an observation
window, and let T^pfC{T}_{pf}^{C} and
T^decC{T}_{dec}^{C} denote the corresponding cache-first
estimates.

QwenKeep switches at the first valid window in which

| TpfD−T^pfC>T^decC−TdecD.T_{pf}^{D}-{T}_{pf}^{C}>{T}_{dec}^{C}-T_{dec}^{D}. |
| (1) |
The left-hand side is the estimated prefill saving from state reuse; the
right-hand side is the additional decode cost under the projected
concurrency. The transition is one-way. State handoff is detailed in
Section 5.3,
“Per-worker handoff”.

#### 4.4 Cache-First Phase

As contexts grow, cache replacement requires increasingly expensive prefill
recomputation, while additional decode concurrency offers smaller marginal
gains. The cache-first phase therefore limits new admissions to preserve
state for a working set 𝒲jW_{j} on each worker jj.
Here, we follow ThunderAgent’s trajectory lifecycle
abstraction (Kang et al., 2026) and further connect router-level
scheduling state with instance-level cache management. Cache hints
translate working-set membership and lifecycle transitions into cache
retention priorities and release actions
(§5.2, “Unified router and instance state”).

The working set must fit both KV-cache and recurrent-state budgets.
KV demand grows with context length, whereas each trajectory requires a
fixed recurrent-state reservation mjstatem_{j}^{state} on worker jj.
To leave room for generated tokens and returning tool results, we include
an anticipated KV-growth reservation
bifuture​(t)b_{i}^{future}(t) for each trajectory
(§5.2, “Online growth estimation”).
A trajectory executing a tool remains part of the protected working set:
its current state consumes capacity, and its next model turn may require
additional KV space. A proposed working set must satisfy

| ∑i∈𝒲j[ki​j​(t)+bifuture​(t)]≤CjKV,∑i∈𝒲jmjstate≤Cjstate,{gathered}_{iW_{j} }[k_{ij}(t)+b_{i}^{future}(t)]≤ C_{j}^{KV},\\[2.0pt]
_{iW_{j} }m_{j}^{state}≤ C_{j}^{state},{gathered} |
| (2) |
where ki​j​(t)k_{ij}(t) is trajectory ii’s current KV-token charge on worker jj,
with shared prefix pages charged only once across the working set.
CjKVC_{j}^{KV} and CjstateC_{j}^{state} are the KV-token and
recurrent-state memory budgets available for admission, respectively.
Let NjKV​(t)N_{j}^{KV}(t) denote the maximum trajectory count allowed by
the KV budget for the current contexts and growth reservations, and let
Njstate=⌊Cjstate/mjstate⌋N_{j}^{state}= C_{j}^{state}/m_{j}^{state}
denote the recurrent-state capacity in trajectories.
The working-set size is therefore bounded by the minimum of the two
resource capacities:

| |𝒲j|≤min⁡{NjKV​(t),Njstate}.|W_{j}|≤\{N_{j}^{KV}(t),N_{j}^{state}\}. |
| (3) |
As contexts grow, the KV bound tightens while the recurrent-state bound
remains constant. For attention-only models, the recurrent-state bound
is inactive.

The controller updates these charges as trajectories advance. New or
resuming trajectories enter only when both constraints permit. If growth
exceeds the budget, selected trajectories are paused to release capacity;
completion also releases admission charges. This keeps admission tied to
the resources needed across successive turns
(§5.2, “Unified router and instance state”).

### 5 Design and Implementation

Section 4 defines the phase decision and admission constraints.
We now describe how the router supplies ready work, updates state charges,
and coordinates these decisions with backend cache management.

#### 5.1 Decode-First Scheduling

#### Longest-prefix-match scheduling.

During decode-first, QwenKeep ranks ready requests by the number of prefix
tokens cached on their assigned worker, in descending order.
Cache-residency observations provide the matched-prefix lengths; ties
follow ready-queue arrival order. Requests with unavailable residency
observations receive the same priority as zero matches.
The controller collects requests in a short coalescing window and
dispatches them in this order subject to each worker’s thin-waiting limit.
A request whose assigned worker is full remains in the ready queue while
the controller considers requests for other workers. Priorities are
recomputed in subsequent dispatch rounds as requests and cache
observations change.

#### Thin waiting.

Thin waiting serves two purposes: promptly replenishing running batches
as model calls finish, and limiting the backend backlog so that the
cache-first admission policy can take effect quickly at the phase
transition. A small waiting allowance supplies replacement requests during
feedback and dispatch delays; additional ready requests stay in the
controller rather than accumulating in the backend queue.

For worker jj, let R^j{R}_{j} be its estimated running capacity and
sjs_{j} its waiting allowance. At startup, the controller seeds
R^j{R}_{j} from the number of short ready requests that fit the KV
budget, capped by the engine’s execution limit, and uses an initial
dispatch ceiling of 2​R^j2{R}_{j} to fill the engines promptly. Once the
engine reports running or waiting requests, the ceiling becomes
R^j+sj{R}_{j}+s_{j}. Subsequent running-occupancy observations update the
capacity estimate within the engine’s reported limit. The waiting allowance
keeps enough work near the engine for replenishment while bounding the
backlog that must drain during handoff.

#### 5.2 Cache-First Admission

#### Online growth estimation.

QwenKeep estimates output length and tool-result growth using empirical
means updated online. Each completed model call contributes an
output-length sample, and each returning trajectory contributes a
tool-growth sample from its newly added context. As samples arrive,
QwenKeep updates the mean over recent completed outputs,
b^dec{b}_{dec}, and the mean over observed tool-result growth,
b^tool{b}_{tool}. Each admission check uses the latest estimates
to compute the per-trajectory KV reservations in
Eq. 4, allowing the reserved budgets to adapt
throughout the rollout. Estimator histories are specified in
Appendix B.2.

Each trajectory in the working set is in one of two execution states:
model execution or tool execution. During model execution, we reserve
space for the estimated remaining output; during tool execution, we
reserve space for the tool-result growth and the next model call’s output:

| bifuture​(t)={[b^dec−niout​(t)]+,model execution,b^tool+b^dec,tool execution,b_{i}^{future}(t)={cases}[{b}_{dec}-n_{i}^{out}(t)]_{+},&model execution,\\
{b}_{tool}+{b}_{dec},&tool execution,{cases} |
| (4) |
where niout​(t)n_{i}^{out}(t) counts output tokens already included in the
current context and [z]+=max⁡{z,0}[z]_{+}=\{z,0\}. Model-call completion switches the
reservation to the tool-execution branch; arrival of the next model
request switches it back. With streaming feedback, newly reported output
tokens update niout​(t)n_{i}^{out}(t) and the current context charge,
reducing the remaining decode reservation.

#### Unified router and instance state.

Router-level admission decisions do not automatically determine which
cached state an instance retains. When a trajectory completes, the router
releases its budget to admit new work. Under LRU eviction, however, the
instance may evict an older prefix belonging to a trajectory executing
tools while retaining the completed trajectory’s recently accessed state.
QwenKeep bridges this gap using cache retention
hints (Thomson et al., 2025). We apply the same hint logic to both
KV-cache entries and recurrent states. Working-set trajectories receive
higher retention priority, including during tool execution; pausing lowers
this priority, and completion releases their cache references. This aligns
instance-level cache management with the router’s working-set decisions.

#### 5.3 Phase Transition

Algorithm 1 connects the cost comparison to
the per-worker working-set handoff.

Algorithm 1 QwenKeep phase transition

ℐjI_{j}: in-flight; 𝒲jW_{j}: working set;
ℋjH_{j}: hot-cache candidates.

#### Cost estimation.

As discussed in Section 4.3, QwenKeep compares the
observed decode-first cost with the estimated cache-first cost for the
same workload. This requires predicting the change in decode concurrency
and the prefill recomputation that cache-first would avoid.

The router provides a candidate cache-first working set 𝒲jW_{j}
that satisfies both budgets in Eq. 2.
Since this working set includes
trajectories executing tools, we use a concurrency coefficient α
to map its size to the effective decode batch size.

Let ℛR contain requests with cache measurements in the current
window. For request ii, let pip_{i} be its prompt length, cic_{i} its observed
cached prefix length, and hih_{i} the prefix length inherited from its own
preceding turn. We expect cache-first to retain a fraction 1−ρ1- of
hih_{i}, so we use
c^iC=max⁡{ci,⌊(1−ρ)​hi⌋}{c}_{i}^{C}=\{c_{i},(1-)h_{i}\}.
This preserves observed cross-trajectory prefix hits, including on first
calls. The resulting estimates are

| B^jC{B}_{j}^{C} |
| =α​|𝒲j|,=|W_{j}|, |
| (5) |
| P^pfC{P}_{pf}^{C} |
| =∑i∈ℛ(pi−c^iC).=_{iR}(p_{i}-{c}_{i}^{C}). |
| (6) |
DecodeTime takes each worker’s measured decode time for its
current contexts and adjusts it for the expected batch size after the switch.
PrefillSaving estimates the time saved by increasing the reused
prefix from cic_{i} to c^iC{c}_{i}^{C} for each request in the same window.
We specify the parameter settings and calibration procedures in
Appendix B.3.

#### Per-worker handoff.

At the switch, the router updates 𝒲jW_{j} from the in-flight
trajectories ℐjI_{j} and local hot-cache candidates
ℋjH_{j}, handling two cases under the KV-cache and recurrent-state
budgets.

(1) Too many in-flight trajectories. Immediately selecting a subset
would require interrupting model calls or withdrawing requests already
queued inside the engine. QwenKeep therefore lets calls finish until the
remaining in-flight trajectories fit the working set. Thin waiting
(§5.1, “Thin waiting”)
limits the engine backlog, keeping this natural contraction short.

(2) Too few in-flight trajectories. The router retains all in-flight
trajectories and fills the remaining capacity from ℋjH_{j} in
decreasing cached-prefix length. Adopt installs the selected working set
and pauses the other trajectories, which resume when capacity becomes
available.

#### 5.4 Multi-Replica Routing and Load Balancing

The router maintains a page-hash index of resident KV entries and recurrent
checkpoints on each worker, updated by cache-store, removal, and clear
events. It matches consecutive KV pages from the prompt’s beginning.
For hybrid models, reuse ends at the deepest matched page with a recurrent
checkpoint.

To resume a trajectory, the controller filters workers by both memory
budgets and selects the feasible worker with the smallest additional
capacity charge, breaking ties by greater remaining capacity. It prefers
the original worker when capacity permits and the cache-reuse benefit is
sufficiently large.

### 6 Evaluation

#### 6.1 Experimental Setup

#### Hardware and model.

We run our experiments on eight high-performance GPUs using
Qwen3.5-397B-A17B-FP8 (Qwen Team, 2026), a hybrid model combining
full-attention and recurrent layers. The model is served by four
SGLang workers, with tensor parallelism of two GPUs per worker.

#### Workloads.

We evaluate QwenKeep on four benchmarks: our internal Qwen-DeskWork-Bench,
SWE-bench Verified (Jimenez et al., 2024; Chowdhury et al., 2024),
Terminal-Bench 2.0 (Merrill et al., 2026), and
τ2^{2}-bench (Barres et al., 2025).
Qwen-DeskWork-Bench covers spreadsheet manipulation, document
processing, and report generation. It has the longest average responses
and the longest gaps between model calls, so the scheduler must decide
which states to retain while trajectories wait for tools. SWE-bench has the
most turns per trajectory and pairs long prompts with short responses,
making prefill particularly important. Terminal-Bench generates about twice
as many tokens per call as SWE-bench. τ2^{2}-bench has the
shortest prompts and responses on average. Appendix A.2
reports statistics for the four evaluation replays.

#### Inference configuration.

All methods in the main evaluation use Qwen3.5-397B’s native multi-token
prediction (MTP) layer with three speculative steps and a four-token
verification budget. Each worker has 640 recurrent-state
slots and a KV cache with capacity for approximately 2.37 million tokens.
Appendix A.1 details the inference configuration.

#### Replay protocol.

For each workload, all schedulers replay the same per-turn inputs,
recorded output token sequences, and tool delays. Each model call executes
on the inference backend, which enforces the recorded output tokens.
Scheduling can change timing and cache reuse while the workload stays fixed
(Appendix A.3).

#### Baselines.

We compare QwenKeep with three baselines:
ThunderAgent (Kang et al., 2026),
Continuum (Li et al., 2025), and
SGLang Model Gateway (Zheng et al., 2024). Scheduler configurations are detailed in
Appendix A.4.

#### 6.2 End-to-End Rollout Performance

On Qwen3.5-397B, QwenKeep achieves the shortest makespan,
the lowest P90 completion time, and the highest cache hit rate among the
four systems in Table 1 on every workload.
QwenKeep reduces makespan by 6.4%–30.7% relative to the fastest external
baseline on each workload.
Appendix C.1 reports the corresponding comparison
on the full-attention Qwen3-235B model.

Figure 5: Rollout makespan on Qwen3.5-397B. Arrows compare QwenKeep with SGLang.

Table 1: End-to-end rollout results on Qwen3.5-397B across four benchmarks.

| (a) DeskWork-Bench |
| Method |
| Time (s) ↓ |
| P90 (s) ↓ |
| Hit (%) ↑ |
| SGLang |
| 2228.5 (+75.5%) |
| 1863.5 (+79.6%) |
| 66.34 (−28.78) |
| ThunderAgent |
| 1702.7 (+34.1%) |
| 1342.7 (+29.4%) |
| 87.18 (−7.95) |
| Continuum |
| 1603.1 (+26.3%) |
| 1256.4 (+21.1%) |
| 88.45 (−6.67) |
| QwenKeep |
| 1269.6 |
| 1037.8 |
| 95.12 |
| (b) SWE-bench |
| Method |
| Time (s) ↓ |
| P90 (s) ↓ |
| Hit (%) ↑ |
| SGLang |
| 4331.9 (+270.8%) |
| 4070.3 (+322.7%) |
| 48.14 (−47.07) |
| ThunderAgent |
| 1632.4 (+39.7%) |
| 1471.3 (+52.8%) |
| 85.69 (−9.53) |
| Continuum |
| 2081.3 (+78.2%) |
| 1799.8 (+86.9%) |
| 80.68 (−14.53) |
| QwenKeep |
| 1168.2 |
| 963.0 |
| 95.21 |
| (c) Terminal-Bench |
| Method |
| Time (s) ↓ |
| P90 (s) ↓ |
| Hit (%) ↑ |
| SGLang |
| 4378.8 (+102.2%) |
| 2745.8 (+118.2%) |
| 54.15 (−38.41) |
| ThunderAgent |
| 3209.0 (+48.2%) |
| 2161.3 (+71.8%) |
| 68.40 (−24.16) |
| Continuum |
| 3123.0 (+44.2%) |
| 1886.5 (+49.9%) |
| 77.93 (−14.63) |
| QwenKeep |
| 2165.1 |
| 1258.2 |
| 92.56 |
| (d) τ2^{2}-bench |
| Method |
| Time (s) ↓ |
| P90 (s) ↓ |
| Hit (%) ↑ |
| SGLang |
| 606.6 (+8.3%) |
| 485.9 (+14.4%) |
| 85.47 (−8.25) |
| ThunderAgent |
| 609.5 (+8.8%) |
| 483.6 (+13.8%) |
| 85.88 (−7.83) |
| Continuum |
| 598.5 (+6.9%) |
| 447.7 (+5.4%) |
| 89.45 (−4.27) |
| QwenKeep |
| 560.0 |
| 424.8 |
| 93.72 |
Changes are relative to QwenKeep (percentage points for hit rate).

#### 6.3 Phase Transition

Online switching balances high concurrency with a high cache hit rate.
Table 2 compares Cache only, Decode only, and
QwenKeep across the four workloads, using rollout
makespan, actual switch time, and token-weighted cache hit rate.
Decode only consistently has a lower cache hit rate than Cache only.
Across all four workloads, QwenKeep reduces makespan relative to both endpoint policies while retaining
cache hit rates close to Cache only.
Figure 6 evaluates phase transitions on Qwen3.5-397B
using Qwen-DeskWork-Bench.

On DeskWork-Bench, QwenKeep triggers the transition at 223.4 s and
finishes in 1,269.6 s. This is within 0.3% of the 1,266.0 s makespan at
the 240 s fixed switch, the fastest fixed-switch point shown in
Figure 6(a).

QwenKeep sustains more early running requests than Cache only
(Figure 6(b)) and maintains a higher cache hit rate
than Decode only during the middle of the rollout
(Figure 6(c)).

Table 2: Qwen3.5-397B: QwenKeep versus endpoint policies.

| (a) DeskWork-Bench |
| Method |
| Time (s) ↓ |
| Switch (s) |
| Hit (%) ↑ |
| Cache only |
| 1386.0 (+9.2%) |
| 0 |
| 96.09 (+0.97) |
| Decode only |
| 1747.3 (+37.6%) |
| ∞fty |
| 88.44 (−6.68) |
| QwenKeep |
| 1269.6 |
| 223.4 |
| 95.12 |
| (b) SWE-bench |
| Method |
| Time (s) ↓ |
| Switch (s) |
| Hit (%) ↑ |
| Cache only |
| 1219.5 (+4.4%) |
| 0 |
| 94.81 (−0.40) |
| Decode only |
| 4705.6 (+302.8%) |
| ∞fty |
| 42.23 (−52.98) |
| QwenKeep |
| 1168.2 |
| 71.5 |
| 95.21 |
| (c) Terminal-Bench |
| Method |
| Time (s) ↓ |
| Switch (s) |
| Hit (%) ↑ |
| Cache only |
| 2255.0 (+4.2%) |
| 0 |
| 93.76 (+1.20) |
| Decode only |
| 3978.0 (+83.7%) |
| ∞fty |
| 66.56 (−26.00) |
| QwenKeep |
| 2165.1 |
| 204.4 |
| 92.56 |
| (d) τ2^{2}-bench |
| Method |
| Time (s) ↓ |
| Switch (s) |
| Hit (%) ↑ |
| Cache only |
| 622.6 (+11.2%) |
| 0 |
| 94.24 (+0.52) |
| Decode only |
| 607.8 (+8.5%) |
| ∞fty |
| 88.89 (−4.83) |
| QwenKeep |
| 560.0 |
| 105.3 |
| 93.72 |
Figure 6: DeskWork-Bench. (a) Makespan by switch time, with an open marker for QwenKeep.
(b) Running concurrency. (c) Token-weighted cache hit rate in 30 s windows.
Gray shading marks the gap between the endpoint policies after QwenKeep’s last sample.

#### 6.4 Working-Set Budgets and Cache Hints

Joint KV and recurrent-state accounting improves makespan and cache reuse.
Removing either budget slows the rollout and reduces reuse, and removing
both has the largest effect (Table 4).
In our experiment, KV-cache capacity is relatively ample, so removing
the KV budget has a smaller effect than removing the recurrent-state budget.
With KV capacity limited to 1.8 million tokens per worker, removing the KV
budget causes a much larger increase in makespan and drop in cache hit
rate (Appendix C.3).

Table 3: Ablation for memory budgets and cache hints.

| Variant |
| Time (s) ↓ |
| Hit (%) ↑ |
| Fixed 300 s (control) |
| 1275.7 |
| 94.96 |
| w/o KV budget |
| 1350.6 (+5.9%) |
| 94.68 (−0.28) |
| w/o state budget |
| 1444.6 (+13.2%) |
| 90.69 (−4.27) |
| w/o both budgets |
| 2128.4 (+66.8%) |
| 71.78 (−23.18) |
| w/o cache hints |
| 1315.3 (+3.1%) |
| 94.68 (−0.28) |
Table 4: Ablation for growth-reservation estimators.

| Variant |
| Time (s) ↓ |
| Hit (%) ↑ |
| Mean (control) |
| 1386.0 |
| 96.09 |
| P50 |
| 1390.5 (+0.3%) |
| 96.11 (+0.02) |
| P75 |
| 1381.8 (−0.3%) |
| 96.06 (−0.03) |
| P95 |
| 1865.2 (+34.6%) |
| 94.57 (−1.52) |
| Max |
| 2001.5 (+44.4%) |
| 93.44 (−2.66) |
Cache hints align eviction with the admitted working set.
Removing retention and dereference hints slows the rollout and reduces
cache reuse (Table 4). The hints keep the engine’s
cache-retention priorities in sync with the router’s working set.

Mean-based reservations balance capacity and cache reuse.
Mean, P50, and P75 yield similar makespans under Cache only
(Table 4). P95 and Max reserve substantially
more KV space per trajectory (Figure 7),
tightening the admission budget without improving cache reuse. Since
expected growth adds across trajectories in the working set, we use
the online mean as our default estimator.

Figure 7: Growth-reservation estimates under Cache only.

#### 6.5 Scheduling and Implementation Choices

LPM balances early progress with reusable state.
LPM achieves the shortest makespan among the tested fixed-switch
orderings (Table 5). Compared with LPM,
short-incremental-prefill makes more early progress, and long-context-first
achieves higher cache reuse.
LPM also exhibits stronger temporal locality. Among all tested orderings,
it has the highest fraction of same-worker revisits occurring within
30 s (Table C.3).

Table 5: Ablation for request ordering with a 300 s switch. Output and completions cover the first 200 s. Running is averaged over 30–190 s.

| Policy |
| Early progress |
| Full rollout |
| Avg. running |
| Output (M) ↑ |
| Traj. ↑ |
| Time (s) ↓ |
| Hit (%) ↑ |
| LPM (control) |
| 503.2 |
| 2.592 |
| 142 |
| 1275.7 |
| 94.96 |
| FIFO |
| 502.9 |
| 2.176 |
| 90 |
| 1496.3(+17.3%) |
| 92.49(−2.47) |
| Short-first |
| 499.3 |
| 2.571 |
| 237 |
| 1415.8(+11.0%) |
| 93.08(−1.88) |
| Short-incr. |
| 500.1 |
| 2.764 |
| 341 |
| 1351.0(+5.9%) |
| 94.09(−0.87) |
| Long-first |
| 503.5 |
| 2.384 |
| 105 |
| 1329.8(+4.2%) |
| 95.19(+0.23) |
| Long-incr. |
| 504.3 |
| 2.272 |
| 27 |
| 1417.4(+11.1%) |
| 93.88(−1.08) |
| Random |
| 502.9 |
| 2.453 |
| 155 |
| 1471.9(+15.4%) |
| 93.83(−1.13) |
Changes are relative to LPM (percentage points for hit rate).

Thin waiting keeps the handoff short.
The engine runs near capacity across waiting allowances. Larger queues
leave more work to drain at the switch to cache-first admission.
The handoff takes 1.2 s with eight waiting slots per worker, 17.1 s with
64 slots, and 72.6 s with an unbounded queue.
A small queue of ready requests lets the engine start prefill promptly
while keeping the transition to cache-first admission short.

### 7 Conclusion

We presented QwenKeep, a two-phase working-set scheduler for synchronous
agentic RL rollouts. It initially admits more trajectories to sustain
decode concurrency while others execute tools, then favors state reuse
when estimated prefill savings outweigh the decode cost of reduced
concurrency. Joint KV-cache and recurrent-state budgets bound the
protected working set, with growth reservations for subsequent turns.
On Qwen3.5-397B, QwenKeep achieves a 1.76×× speedup over SGLang
Model Gateway on Qwen-DeskWork-Bench. Controlled experiments examine
each capacity constraint and scheduling choice. These measurements motivate
adapting concurrency and state retention to rollout progress under the
distinct capacity limits of hybrid models.
