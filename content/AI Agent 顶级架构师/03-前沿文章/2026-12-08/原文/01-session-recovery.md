# 原文存档｜Measuring Session State Recovery for Crashed LLM Agents

> 来源：arXiv 2612.00477　｜　日期：2026-11-30
> 原文链接：https://arxiv.org/abs/2612.00477
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

When an LLM agent’s session crashes, resuming it requires restoring part of its state, but which state, and how completely it must be preserved, has not been systematically measured.
We inject crashes into agents on two tool-calling benchmarks, TauBench and AppWorld, under a self-hosted inference configuration verified to be deterministic, and resume each crashed agent with and without a conversation snapshot.
Crashes occur at LLM call boundaries, and tool results that reach the platform are persisted and delivered on resume.
Under these conditions, restoring a conversation snapshot that includes tool results recovers losslessly at every crash depth, reproducing each uninterrupted run’s outcome, token count, and sequence of LLM calls.
Without it, recovery passes 78% of TauBench and 95% of AppWorld runs and costs 22–25% more tokens when it succeeds, with the cost growing the later in the task the crash occurs.
Most of that cost is re-work, as the resumed agent repeats what its predecessor had already done.
Its failures stem from information that existed only in the lost dialogue rather than from a world the crashed agent had modified, and resetting the world does not help.
On tasks that fail even without a crash, a history-free restart sometimes succeeds, by abandoning the failing trajectory.
A VM snapshot also recovers faithfully, but its correctness advantage at the crash boundary depends on when tool results are persisted rather than on the snapshot mechanism.
What it preserves beyond the conversation is work never recorded in a tool result, which a conversation snapshot must usually re-execute.
Whether conversation-level recovery suffices is therefore a property of the workload, in particular of whether its work state lives outside the agent.

### I Introduction

Reliability is the primary obstacle to deploying LLM agents in production, with practitioners increasingly relying on system-level engineering to constrain and support the probabilistic nature of LLMs [1, 2].
Yet, agent sessions remain fragile.
Crashes occur for a variety of reasons, such as bugs in the agent framework or harness, policy enforcement at the platform level, malformed tool or model output, underlying OS-level resource pressure, amongst others.
While the failure may be transient, the corresponding session state loss is not, necessitating a recovery mechanism to avoid restarting from scratch.

Consider an agent tasked with a $300, 30-hour workload to analyze hundreds of research papers and distill them into a comparative taxonomy. If the session crashes at hour 15, starting from scratch means losing $150 and 15 hours of compute.
Recovering seamlessly requires a system capable of preserving different types of agent session state:
(i) LLM state: the model’s accumulated understanding of the domain, built up across hundreds of documents,
(ii) Work state: the local artifacts already generated, e.g., per-paper analysis files written to the agent’s local storage, and
(iii) Specification state: the user’s preferences and constraints, supplied up front and/or negotiated during execution.

Recovering from such failures is the resiliency dimension of reliable agent execution, which we focus on in this paper.
Durable execution is emerging as the engineering pattern that separates mature production deployments from fragile prototypes [2], and recent systems have begun building recovery machinery for agents specifically. What has not been systematically measured is which state must survive for resumption to succeed, and at what fidelity.
Framed in systems terms, it becomes a question of agent state durability, i.e., what must survive a session failure for execution to resume, and at what cost.

The three kinds of state in the example above correspond to three distinct recovery targets, at costs differing by orders of magnitude.
A snapshot of the virtual machine or container hosting the agent can capture Work and Specification states, though not LLM state which lives at the inference server, but at the price of gigabytes and seconds.
On the other hand, a serialized conversation transcript can capture Specification state and whatever Work state was recorded in tool results, at the price of kilobytes and milliseconds.
A KV-cache snapshot captures LLM state alone, sparing the cost of recomputing it.

With the intution of better recovery with higher fidelity, we built the infrastructure to compare all three mechanisms.
The assumption was that a VM snapshot preserves strictly more than a transcript, so an agent resumed from one should behave more like an agent that never crashed.
If that holds, heavyweight snapshotting would buy correctness, and the engineering problem would be to make it cheap.
Instead, we observed that restoring a ”rich” conversation snapshot-— one containing all user messages, assistant responses, tool calls, and tool results-— recovered losslessly.
Across two agent benchmarks (AppWorld [3] and TauBench [4]) and deterministic inference (atop locally hosted LLM), agents resumed from a conversation snapshot matched their uninterrupted baselines exactly.

This reframed our research question.
Given that the cheapest mechanism recovered perfectly, the question became what the expensive fidelity actually buys, and under what conditions the cheap mechanism stops being sufficient.
The rest of this paper answers this empirically, by characterizing what is lost when conversation state is unavailable, how that loss scales with crash depth, why it causes the failures it causes, and where the boundary of conversation snapshot’s sufficiency lies.

Recent systems treat conversation-level recovery as insufficient and build machinery above it [5, 6, 7, 8].
We show that premise depends on what the conversation snapshot contains, hence the ”rich” conversation snapshot as defined above, opposed to existing chat-only formulations.
Following are some key observations we make across the two benchmarks:

• 
Conversation snapshot restore is lossless.
Recovery matched the uninterrupted baseline on correctness, tokens, LLM calls, and active agent time (excluding process restart and snapshot handling).
This held across 50 tasks per benchmark, three crash depths (25%, 50%, 75% of task length), and threefold repetition confirming run-to-run determinism.
Losslessness holds for trajectory beyond just the outcome match, with resumed agents making the same calls in the same order (Section IV-A).

• 
Losing conversation state is expensive, and the expense compounds with crash depth.
Agents restarted without history completed 78% of the TauBench tasks and 95% of the AppWorld tasks their uninterrupted counterparts had completed, and when they succeeded they paid 22–25% more tokens, 32–38% more LLM calls, and 23–31% more active agent time.
Additionally, crashing later costs more.
On TauBench, the token penalty grows from 17% to 35% and pass rate falls from 84% to 74% as the crash point moves from 25% to 75% of task length.
Thus, cost and correctness degrade together (Section IV-B).

• 
Re-work dominates recovery overhead.
On AppWorld, an agent restarted without history consumes roughly the same number of tokens regardless of when it crashed-— about 108K on average at every crash depth-— while the work genuinely remaining shrinks from 108K to 50K. It redoes the whole task.
On TauBench, post-crash consumption declines with depth, but less steeply than the work remaining, consistent with the resumed agent recovering some progress through the environment and through subsequent user turns.

• 
Failure reasoning: lost dialogue vs. modified world.
All 33 no-snapshot recovery failures in TauBench are caused by the lost conversation history, and in only 2 did external state mutation also play a part.
The lost context includes user negations, multi-step plans negotiated with the user, knowledge of which among several issues had already been resolved, and problems the user had already reported but no tool could reveal.
Such context is often not recoverable from the environment, and less recoverable as tasks grow more complex, as seen in only roughly 10% of airline tasks versus roughly 50% of the more intricate telecom tasks (Section IV-D).
Furthermore, resetting the world, the natural remedy for an agent confused by a partially-modified one, did not help: where the reset restored the task’s starting state, recovery was no better and no worse than without it.

• 
A history-free restart sometimes outperforms an uninterrupted but failing run.
This is the flipside of discarding history, in that it can also discard a failing trajectory, producing a better outcome.
On tasks that failed without a crash, agents restarted without history succeeded in 8 of 15 TauBench and 5 of 19 AppWorld cases, adopting different and more effective trajectories, such as choosing correct tool-call arguments where the baseline had chosen wrong ones (Section IV-E).

We further argue that the heavier mechanisms offer mainly efficiency advantages, with correctness gains only under narrow conditions.
VM snapshot restore works and reproduces baseline behavior, but at a cost that reflects capturing the whole machine rather than the conversation.
Its correctness advantage of surviving a crash between a tool result arriving in memory and being logged, is not intrinsic to the mechanism but an artifact of asynchronous result logging, and a platform that persists results before delivering them closes it, leaving only the case where the result never reached the platform at all.
As for its time-savings advantage, it has two components.
Although its restore latency is small relative to inference in our self-hosted setup, it would become a larger share of resume time with faster inference, a dependency that optimized checkpointing systems acknowledge as well [7].
But VM snapshot also preserves in-memory work that was never externalized to a tool result, computation the resumed agent would otherwise repeat, and that saving scales with the cost of the lost work rather than with inference speed.
This saving becomes a correctness advantage when the work’s inputs no longer exist (Section V-A).
As for KV-cache snapshot, it targets LLM state directly but offers prefill savings rather than correctness, and only when the server’s cache has gone cold by the time of resume, which depends on crash-to-resume delay and server traffic rather than on the snapshot mechanism.
In practice we also found llama.cpp’s KV-cache save/restore preserved trajectory for full-attention models but diverged under sliding-window attention and gated recurrent memory (§5).

In our setup, crashes are injected in the agent process at LLM call boundaries.
Tools therefore always run to completion, and their results are always captured.
We do not exercise the case noted above, where a tool acts on the world but its outcome never reaches the platform, nor the case where a tool is interrupted mid-execution.
Neither is addressed by any snapshot mechanism, since a VM snapshot can preserve only what reached the agent’s memory, and both require idempotency or query-before-retry at the tool interface rather than a recovery mechanism.
When a crash does leave a tool call outstanding, i.e., the call was issued, the tool executed, and the result reached the platform but not yet the agent, that result is persisted outside the agent process and delivered as part of the first request after recovery.
So, the resumed agent therefore never re-issues a call whose result already exists (Section V-B).

We make the following contributions in this paper.

• 
A deterministic configuration for agent recovery experiments, so that differences reflect the experiment conditions rather than sampling noise, together with the model, serving, and hardware factors we found to break it in our self-hosted setup.

• 
Measurement and characterization of crash-recovery cost and correctness across four recovery conditions, two tool-calling benchmarks, and three crash depths.

• 
A characterization of where conversation-level recovery suffices and where it does not, and the platform property of durable tool-result redelivery that extends its sufficiency.

The remainder of the paper is organized as follows. Section 2 presents background and our threat model, Section 3 the experimental setup, Section 4 our measurements, Section 5 the comparison with VM snapshots, and Sections 6–8 threats to validity, related work, and conclusions.

### II Background and Threat Model

#### II-A Session State

We distinguish three kinds of state that accumulate over an agent session.

1. 
LLM state refers to the model’s position in latent space, materialized concretely as the key-value cache at the inference server.

2. 
Work state refers to the product of the completed effort so far, as distinct from a record of task progress. It includes generated artifacts and files, learned tool behaviors, in-memory data, and mutations already committed to external systems.

3. 
Specification state defines the task, i.e., intent, requirements, preferences, and constraints, some supplied at the outset and some negotiated with the user during execution.

A crash leaves the agent without all three states, but not equally.
LLM state can be re-derived at a cost, specification state need only be re-supplied, and work state must be redone unless it was externalized.
Table I maps potential recovery options onto these three state types.
It describes what each mechanism preserves by construction, which is not the same as what it contributes to successful task completion.
Preserving a state type is valuable only if that state cannot be recovered cheaply by other means and is necessary for the remainder of the task (Section V).

TABLE I: Table shows what state each recovery mechanism preserves by construction. ✓ = preserved, ×× = not preserved, ✓∗^{*} = preserved only if the work state was externalized through a tool result.

| Mechanism |
| Specification |
| LLM |
| Work |
| None (restart from scratch) |
| ×× |
| ×× |
| ×× |
| Conversation snapshot |
| ✓ |
| ×× |
| ✓∗^{*} |
| VM snapshot |
| ✓ |
| ×× |
| ✓ |
| KV cache snapshot |
| ✓ |
| ✓ |
| ×× |
Preservation is not the same as recovery without cost.
Neither conversation nor VM snapshot carries the key-value (KV) cache, which lives at the inference server.
And both re-derive the model’s position in latent space through prefill, paying in tokens and time what the original session paid incrementally.
That cost is avoided when the server still holds the prefix, which depends on the delay between crash and resume and on intervening traffic at the server, neither of which the platform controls.
The two mechanisms are therefore identical on specification and LLM state, and differ in one column only.
A VM snapshot captures the agent’s filesystem and memory footprint, whereas a conversation snapshot captures work state only insofar as it was externalized through a tool result.
Section II-C develops this distinction, and Section V examines how much it is worth in practice 11
 1
 
 
 
 Some architectures avoid this question by eliminating session state rather than recovering it (Section VII).
.

#### II-B Threat Model

We model the failure of a single agent session, where the agent process terminates but the platform process that invoked it does not.
Transient faults such as timed-out requests, rate-limit responses, or malformed tool results typically get absorbed by retry logic within the session, allowing the agent to continue.
But once the agent process is gone, there is nothing to retry, and recovery is required instead.
We exclude host failure, in which the platform process itself terminates.
Our snapshots are written to disk and would in principle survive such a failure, but we do not test this, and the redelivery mechanism described in Section III assumes a surviving platform process.

#### II-C Rich Conversation Snapshot

The conversation snapshot we evaluate is rich in the sense that it records every message exchanged with the model, including user messages, assistant responses, tool calls, and tool call results.
On resume, this history is handed back to the agent as a message array indistinguishable from one it had accumulated itself.
Including tool call results is critical because without them the transcript records the agent’s actions but not their outcomes.

What a transcript captures therefore depends on when work leaves the agent.
Work that reaches the world through a tool call, e.g., a database write or an API request, enters the transcript immediately as the tool result.
Work that accumulates locally, or that is never externalized at all, is recorded only when and if it leaves the agent.
This leaves everything done since the last externalization outside the transcript, e.g., the uncommitted working tree of a coding agent.

From a recovery perspective, a tool result is a record that an action occurred and what it returned, not a copy of the state it created.
For externalized work the state exists in the remote database or service and survives the crash, having never been inside the agent.
A transcript thus restores the agent’s knowledge of the work, preventing it from redoing actions whose effects persist.
Work left outside the transcript is often reproducible from the record of what the agent was doing, so losing it tends to cost time rather than correctness.
The narrow cases where reproduction fails are examined in Section V.

### III Experimental Setup

#### III-A Benchmarks

We evaluate on two agent benchmarks chosen for their contrasting interaction models.

TauBench [4] presents conversational, tool-calling tasks in which an agent serves a simulated user across multiple turns, querying and mutating a backing database through a fixed tool interface.
Task specification is not supplied up front and the user reveals requirements incrementally, refuses some proposals, and may raise several issues in one session.
We use tasks from three domains: retail, airline, and telecom.

AppWorld [3] presents one-shot directive tasks, in which the agent receives a complete specification at the outset and completes it by writing and executing code against a suite of simulated applications.
There is no user simulator and no mid-task negotiation.

In TauBench, part of the task specification exists only in the dialogue, while work state is externalized to the database as it is produced.
In AppWorld, the specification is fully available in the initial prompt, and can be re-supplied verbatim after a crash.
Section IV-C shows that this difference shapes how the two benchmarks recover without a snapshot.

For each benchmark we use 50 tasks that pass in an uninterrupted baseline run, drawn from TauBench’s retail, airline, and telecom domains, and from AppWorld’s training split, with the resulting baseline-passing set spanning five apps: Spotify, Venmo, phone, file system, and Simple Note.

Restricting to baseline-passing tasks isolates the effect of the crash, since a task that fails without any interruption cannot indicate whether crash recovery succeeded
We separately examine a set of baseline-failing tasks in Section IV-E.
Both benchmarks are run with their default agent harnesses (for AppWorld, its simplified ReAct code agent).

#### III-B Model and Serving Configuration

All reported results use Gemma-4-26B-A4B22
 2
 
 
 
 Specifically, Gemma-4-26B-A4B-it-Q8_0.gguf [9]., served locally on llama-server (via llama.cpp [10]) atop 2 NVIDIA A30 GPUs33
 3
 
 
 
 For TauBench, the agent, user simulator, and evaluation judge all use this model and setup..
We compared six candidates (4 Qwen and 2 Gemma models of varying sizes), all of which proved repeatable under the serving configuration described below, and selected Gemma-4-26B-A4B for its baseline task accuracy and generation speed.

An important criteria was model determinism, since agent trajectories are long, and a single divergent token can change which tool an agent calls next.
Without run-to-run determinism, a difference between two recovery conditions cannot be distinguished from sampling noise, and the only recourse is to average over many runs and report distributions, which makes exact claims impossible.

We did not consistently observe determinism across repeated runs of the same task against cloud endpoints, even with temperature set to zero and all available determinism flags enabled (e.g., seed, top_p, etc.).
This is consistent with reports that temperature-zero decoding does not guarantee reproducibility, since floating-point non-associativity in batched GPU kernels can change which token wins a near-tie [11].
By controlling several model serving factors, we achieved determinism in our self-hosted configuration, with repeated runs of the same task producing identical outcomes, token counts, and trajectories.
These included:

• 
Layer sharding. Changing the number of GPUs over which model layers were distributed changed results.

• 
Prompt caching. Enabling or disabling prompt caching altered trajectories and pass rates.

• 
Cache handling between runs. Clearing the KV cache was not equivalent to restarting the server.

• 
GPU architecture. Results differed across A30 and V100 hardware, which we attribute to driver and kernel support.

With these fixed (all model layers on two A30 GPUs, prompt caching enabled, and a server restart before every task; Section III-G), we verified determinism by running every task three times in every condition44
 4
 
 
 
 For AppWorld, we also made the benchmark’s login tokens deterministic, so that a login repeated after a crash returns the same token as before..
All three runs agreed on pass or fail, on token count, and on the sequence of LLM calls, so pass3pass^{3} equals pass1pass^{1} throughout.
The threefold repetition is therefore a determinism check rather than an averaging dimension (only active agent time, a wall-clock measurement, varies slightly across repetitions).
Determinism of this kind is unavailable on hosted frontier models, where the recovery behavior we measure would be observable only as a distribution (Section VI).

Concurrent work handles the same determinism issue differently.
In its agent-in-a-sandbox deployment mode, CRAB’s fast-forward recovery assumes a resumed agent re-issues the same requests, so that cached responses can be matched and replayed [5].
But the paper doesn’t verify this, and its recovery-correctness numbers come from deterministic trace replay.
Khan’s study of workflow persistence layers exercises checkpoint and resume semantics with a deliberately LLM-free harness [12].
Instead, we verify determinism directly, enabling Section IV-A to report an exact match rather than a statistical one.

#### III-C Crash Injection

Crashes are injected by terminating the agent sub-process at a chosen LLM call boundary.
For each task we take the number of LLM calls in its uninterrupted baseline run, and inject crashes at 25%, 50%, and 75% of that count.
Crash depth is expressed as a fraction of task length rather than an absolute call index, because tasks vary substantially in how many model calls they require.
The crash interrupt fires when a message becomes ready for delivery to the agent, which means any tool the agent invoked has already returned.
The snapshot at the moment of the crash therefore ends with the last completed assistant response, which may contain tool calls whose results had not yet been delivered.
We do not exercise the case of a tool interrupted mid-execution, or of a tool that acts on the world without its outcome reaching the platform55
 5
 
 
 
 No snapshot mechanism addresses this case, as discussed in Section I.
.

#### III-D Recovery Conditions

TABLE II: The different conditions we compare in our experiments. The agent’s history and the external world are varied independently; kept means the external state is left as the crash left it. The fourth logical combination, restoring history while resetting the world, is incoherent in our setting, since the restored history would describe mutations that no longer exist, which our threat model does not produce.

| Condition |
| History |
| External state |
| baseline |
| — (no crash) |
| — |
| conversation-restore |
| restored |
| kept |
| no-snapshot |
| lost |
| kept |
| no-snapshot + state-reset |
| lost |
| reset |
We compare four recovery conditions in our experiments, as shown in Table II:

• 
baseline runs the task to completion without interruption, and supplies the reference values against which the other three are compared.

• 
conversation-restore restores the rich conversation snapshot of Section II-C on resume.

• 
no-snapshot resumes the crashed agent without any history.

• 
no-snapshot + state-reset additionally resets the external state to its initial condition.
This is a diagnostic rather than a deployable strategy, which we use to separate the contribution of the modified world from that of the lost history.

#### III-E Restore Mechanics

The conversation snapshot is written to disk after every LLM call and owned by the orchestration process, which plays the platform role in our setup and survives the agent’s termination.
On resume, a fresh agent sub-process is started and the recorded history in the snapshot is supplied to it as a message array.
As discussed in III-C, a snapshot may end with an assistant response containing tool calls whose results reached the orchestration process, but were never delivered.
The results are persisted by the orchestration process and delivered as part of the first request after recovery, so the resumed agent sees each call paired with its result and never re-issues a call whose outcome is already known.
This property is not incidental to our results, and Section V argues this property closes VM snapshot’s correctness advantage over conversation snapshot.

Under no-snapshot, the agent has no record of the session, but the session must still continue from wherever it stopped.
Continuation differs by benchmark, following each benchmark’s interaction model.
For AppWorld, the original task directive is re-supplied verbatim, since it was fully specified at the outset and is not altered by partial progress.
This mirrors headless or batch agent deployments, where a task is dispatched once with a complete specification.

For TauBench, the next pending turn may be a user message or a tool message, depending on where the crash fell.
While a user message gets delivered as-is, a tool message cannot.
This is because it corresponds to a tool call the crashed agent made, but the fresh agent starts with an empty history.
Appending it would produce a message array containing a tool result with no matching call, which is not a valid conversation state and is rejected by the model API.
In that case we substitute a user message reading “I was just speaking with another agent. Can you help me continue?”
This tells the resumed agent that it has joined a session in progress without telling it what happened, so that the condition tests resumption without history (rather than, e.g., resumption with a partial summary).
The user simulator runs outside the agent and keeps its own record of the conversation across the crash, so under no-snapshot only the agent’s history is lost.

#### III-F Metrics

For each condition, we report four metrics:

• 
Pass rate: proportion of tasks that satisify each benchmark’s own criterion for successful task completion.

• 
Tokens: average number of prompt and completion tokens across all LLM calls made per task.
This acts as our proxy for dollar cost.

• 
LLM calls: average number of model invocations per task, separating cost arising from longer contexts from cost arising from more round trips.

• 
Active agent time: average wall-clock duration of the agent’s execution per task, excluding process restart after the crash, snapshot creation and restoration, and evaluation.
This separates the cost of resumed execution from the cost of the recovery infrastructure.
Snapshot sizes and latencies are reported in Section V.

For the crash conditions, we report each cost as its percentage increase over baseline, comparing the average cost of the passing runs with the average baseline cost of the same tasks.

#### III-G Prompt Caching

The inference server is restarted before every task, so no task inherits cache state from another.
Within a task the server persists across the crash and resume, and the prompt cache operates normally, so successive calls reuse the growing prefix as they would in a deployment.
A resumed agent therefore re-sends its history to a server that still holds most of it cached.
Any remaining prefill cost is included in the active agent time we report.
Our time measurements therefore assume resume happens while the cache is still warm.
A deployment resuming after a long delay, or on a different server, or behind enough intervening traffic to evict the prefix would pay full prefill cost (Section VI).

### IV Results

TABLE III: Pass rate and the cost of successful recovery under each crash condition. Cost deltas are relative to the uninterrupted baseline.

| Metric |
| conversation-restore |
| no-snapshot |
| TauBench |
| Pass rate |
| 100% |
| 78% |
| Tokens Δ |
| 0 |
| +25.4% |
| LLM calls Δ |
| 0 |
| +31.8% |
| Active time Δ |
| +0.1% |
| +23.2% |
| AppWorld |
| Pass rate |
| 100% |
| 95% |
| Tokens Δ |
| 0 |
| +22.1% |
| LLM calls Δ |
| 0 |
| +37.7% |
| Active time Δ |
| +0.3% |
| +30.9% |
Table III summarizes the recovery outcomes for the crash conditions from Section III-D, across 50 baseline-passing tasks per benchmark (Section III-A).
The no-snapshot + state-reset condition matched no-snapshot closely and is discussed in Section IV-D.
Each task is crashed once at each of the three crash depths (Section III-C), giving 150 crash-resume runs per condition per benchmark.
Each run was repeated three times, with identical outcomes, token counts, and LLM calls across repetitions (Section III-B).
Pass rate in the table refers to the fraction of these runs that pass per condition.
The remaining cost delta rows highlight the additional cost of recovery over the baseline.
Note that the cost deltas are computed over the passing runs only, against the baseline cost of the same tasks (Section III-F).
They therefore understate the total cost of a recovery condition, by excluding the tokens and time spent on failed attempts.

#### IV-A Recovery from Conversation Snapshots

As Table III shows, for both benchmarks, agents resumed from a rich conversation snapshot passed every task that their uninterrupted baselines passed.
Each resumed run consumed the same number of tokens as its baseline, and made the same number of LLM calls (and in the same order), reproducing the baseline trajectory exactly.
Active agent time differed by at most 0.3%, consistent with wall-clock variation across repetitions66
 6
 
 
 
 Resume occurs while the prompt cache is still warm (Section III-G); a cold cache would add prefill time.
.

A crash-resumed run matches its baseline exactly because its first request is identical to the one the baseline sent at the same point in the task.
The snapshot holds every completed exchange, and any tool results the crashed agent had not yet received are delivered with that first request (Section III-E).
Given an identical request, the deterministic model returns an identical response (Section III-B), and the same holds for every call after it.
Without redelivery, the resumed agent would see tool calls with no results and would re-issue them, duplicating any action with external effects (Section V).
And without determinism, the resumed run would diverge from the baseline as any rerun does, and the match would be at best statistical.

The argument also assumes that the message array is the agent’s only state, which our setup ensures in two ways.
First, crashes occur between LLM calls, so no work is in progress inside the agent when it dies (Section III-C)77
 7
 
 
 
 Work in progress at the moment of a crash cannot be recovered from any transcript (Section V).
.
And second, the benchmark harnesses keep no state between calls except the message array88
 8
 
 
 
 A harness that keeps additional state would need it captured in the snapshot too.
.
The exact match confirms that, in our setup, nothing beyond the transcript was needed.

We analyze recovery without snapshots next.

#### IV-B Recovery Cost and Crash Depth

TABLE IV: no-snapshot recovery by crash depth. Cost deltas are over passing runs, relative to the baseline of the same tasks.

| Metric |
| 25% |
| 50% |
| 75% |
| TauBench |
| Pass rate |
| 84% |
| 76% |
| 74% |
| Tokens Δ |
| +16.7% |
| +27.1% |
| +35.0% |
| LLM calls Δ |
| +19% |
| +35% |
| +43% |
| Active time Δ |
| +4% |
| +25% |
| +45% |
| AppWorld |
| Pass rate |
| 98% |
| 94% |
| 94% |
| Tokens Δ |
| −-0.1% |
| +19.9% |
| +46.6% |
| LLM calls Δ |
| +12.7% |
| +38.0% |
| +62.5% |
| Active time Δ |
| +8.0% |
| +28.6% |
| +56.2% |
Without a snapshot, recovery fails more often, and costs more when it succeeds.
This can be seen in Table III, where only 78% of no-snapshot TauBench runs passed (although AppWorld recovery is much better at 95%, since its full task specification is re-supplied after the crash, while part of TauBench’s exists only in the lost dialogue; Section IV-D).
Runs that do pass used 22–25% more tokens, 32–38% more LLM calls, and 23–31% more active agent time than the same tasks’ baselines.

The runs that succeed come disproportionately from easier tasks.
On TauBench, the tasks behind passing runs averaged 92.6K tokens and 11.8 LLM calls at baseline, against 111.8K tokens and 12.9 calls across all 50 tasks.
The cost deltas therefore describe recovery on a lighter-than-average workload, in addition to excluding failed attempts.

Both cost and failure grow with crash depth (Table IV).
On TauBench, as the crash moves from 25% to 75% of the task, pass rate falls from 84% to 74%, while the token delta grows from 17% to 35% and the active time delta from 4% to 45%.
AppWorld follows the same direction, but with a more resilient pass rate, falling only from 98% to 94%, and a steeper cost curve, with the token delta growing from essentially zero to 47%.
These trends show that a later crash discards more history, and the agent both pays more to rebuild it and is less likely to succeed99
 9
 
 
 
 Each depth’s deltas are computed on the tasks that passed at that depth, so the task sets differ slightly across depths; the growth holds against each set’s own baseline..

#### IV-C Sources of Recovery Overhead

TABLE V: Tokens a passing no-snapshot run spends after the crash, against the tokens its baseline spent on the remaining part of the task.

| 25% |
| 50% |
| 75% |
| TauBench |
| Post-crash |
| 97.0K |
| 88.0K |
| 65.5K |
| Remaining (baseline) |
| 81.0K |
| 62.3K |
| 34.4K |
| AppWorld |
| Post-crash |
| 107.8K |
| 108.9K |
| 108.4K |
| Remaining (baseline) |
| 108.5K |
| 83.0K |
| 50.1K |
We next examine where the recovery cost comes from, and find that most of it is re-work, i.e., an agent restarted without history repeats work its predecessor had already done, entirely on AppWorld and partly on TauBench.
To measure it, we split each passing no-snapshot run at the crash, and compare the tokens spent after the crash with those the baseline spent on the same remaining part of the task (Table V).
For an agent that picks up where its predecessor stopped, the two match, as they do exactly under conversation-restore.

On AppWorld, post-crash consumption is flat at about 108K tokens regardless of crash depth, while the work actually remaining shrinks from 108.5K to 50.1K tokens.
Essentially, the fresh agent redoes the whole task.
Given the original directive again, it rediscovers the APIs it needs, logs in again, and re-reads the state it had already examined before acting.
The world retains its predecessor’s changes, but the directive gives the agent no hint that there is anything to look for.
Re-work also explains why a crash at 25% costs essentially no extra tokens on AppWorld while still costing 13% more LLM calls.
The redone part is the beginning of the task, whose calls carry short contexts, so repeating it adds calls but few tokens.
Token cost is dominated by the later, longer-context calls, which is why the token penalty grows faster than the crash depth.

On TauBench, post-crash consumption declines with depth, from 97.0K to 65.5K tokens, but more slowly than the remaining work, which falls from 81.0K to 34.4K.
The resumed agent therefore recovers some of its predecessor’s progress, while redoing a growing share of it, from 20% more than the remaining work at 25% depth to 90% more at 75%.
The pre-crash progress is recoverable via two potential routes: (i) the user simulator, which keeps its memory across the crash (Section III-E), and (ii) the task’s database, whose completed changes remain visible to the agent’s tools.

#### IV-D Causes of Recovery Failure

Here, we explore why no-snapshot runs fail, and observe that every failure traces to the lost conversation history rather than to the partially modified world.
Restoring the history alone recovered every failing run, while resetting the world, the intuitive remedy for an agent confused by a partially modified one, left recovery no better and no worse.

Under no-snapshot, 33 of the 150 TauBench runs failed: none of 15 in retail, 10 of 90 in airline, and 23 of 45 in telecom.
Across airline and telecom domains, the lost history held information the user simulator had supplied once or that the pre-crash agent had established itself, which the fresh agent could not recover from the database.
This included (i) user negations, e.g., a user who had declined checked baggage was rebooked with six bags,
(ii) plans negotiated with the user, e.g., separate rebookings for three passengers, after which the agent booked the wrong flight and payment methods,
(iii) problems or details stated only once, e.g., a destination the fresh agent never rediscovered, or airplane mode on the user’s phone, and
(iv) how far a multi-step procedure had progressed, e.g., that roaming had already been enabled.
After the crash, the agent could learn such information only if the user repeated it, and the user did so only when asked.

Within each domain, failures concentrated in the tasks that depend most on information from the dialogue.
None of the 5 retail tasks, in which the user states a single complete request up front, failed at any depth.
In airline, all 10 failures occurred in read-write tasks involving several changes or a choice among options, and none of the 14 read-only tasks failed.
In telecom, where each task presents one or two faults on the user’s line or phone, tasks with two faults failed in 19 of 30 runs, against 4 of 15 for single-fault tasks.
The failures also took different forms in the two domains: in airline, the fresh agent produced wrong or incomplete results, while in telecom it never finished.

In only 2 of the 33 failures did an external state change also play a part.
In one airline task, the pre-crash agent had already downgraded three of five reservations, and the fresh agent processed only the remaining two and reported partial savings.
In one telecom run, the pre-crash agent had already restored the user’s data allowance, and the fresh agent found nothing wrong while the user still reported the problem.
In both, the world had changed, but what the agent lacked was the record that it had changed it.

As for AppWorld, 7 of the 150 no-snapshot runs failed.
None of these failures involved lost user input, since the full directive is re-supplied.
Instead, the fresh run took a different trajectory from the baseline, because the inference server’s prompt cache still held the crashed run’s context, whereas the baseline started with an empty cache (Section III-B)1010
 10
 
 
 
 We separately verified, on a smaller task set, that resetting both the world and the inference server at the crash made the fresh run reproduce the baseline’s token counts exactly..
In these runs, the resulting trajectory was worse, e.g., the fresh agent either produced a wrong result, through a misreading of the task or an implementation error (5 runs), or ran out of time redoing discovery and login (2 runs).

Finally, we tested whether resetting the world, which we use as a diagnostic rather than a deployable strategy (Section III-D), helps a history-free agent recover.
If a partially modified world were what misled the agent, restoring its starting state should improve recovery.
However, recovery with a world reset turned out to be no better and no worse than without one: pass counts were identical in retail (15 of 15) and AppWorld (143 of 150), and differed by one run in airline (79 of 90 with the reset, against 80 without)1111
 11
 
 
 
 We exclude telecom reset runs, since our reset did not re-apply the task’s initialization, leaving the environment inconsistent (Section VI)..
Although the reset rescued the reservation-downgrade task described above, two different runs, which had passed without the reset, failed with it, through malformed tool calls (cause not identified).
Additionally, the reset did not reduce the cost of recovery: token cost deltas with and without it agreed within one percentage point in all three settings.

#### IV-E Recovery on Baseline-Failing Tasks

Last, we also injected crashes into baseline-failing tasks, those that fail even without interruption, and find that losing the history is not always harmful, in that a history-free restart sometimes turns a failing task into a passing one.
We ran this on all the baseline failures among the tasks we evaluated: 15 on TauBench and all 19 in AppWorld’s training split.
Of these, 5 AppWorld and 8 TauBench tasks passed under no-snapshot at one or more crash points1212
 12
 
 
 
 On three of the TauBench tasks, the model produced malformed tool-call output in every condition, including baseline; excluding them, 8 of 12 passed..
Successful fresh attempts included the agent
(i) breaking a loop that had caused the baseline to time out,
(ii) choosing correct tool-call arguments where the baseline had chosen wrong ones, and
(iii) interpreting the task correctly where the baseline had misread it, e.g., counting all of the user’s roommates rather than only one.
By contrast, baseline-failing tasks failed under conversation-restore exactly as their baselines did (tested explicitly on AppWorld tasks), showing that the successes came from discarding the history rather than from the restart itself.

One might expect a fresh start to help most when the crash comes late, since less of the task then remains in which to repeat the baseline’s mistake.
However, the recoveries did not follow this pattern, most clearly in airline, where five of the six recovering tasks passed when the crash came at 25%, against two at 50% and one at 75%, and individual tasks behaved non-monotonically, with one passing at 25% and 75% but failing at 50%.

Taken with the failures in Section IV-D, these results show that a history-free restart does not reproduce the original run.
It starts from a different state than the baseline did, through the server’s cache on both benchmarks and, on TauBench, the lost history as well, so it follows a different path, which is sometimes worse and sometimes better.
Thus, discarding the history loses useful context, but it can also discard a failing trajectory.

### V Comparison with VM Snapshots

Section IV-A showed that a rich conversation snapshot recovers losslessly in our setup.
This section asks what the heavier mechanisms of Table I add to it, in correctness and in cost.
A KV-cache snapshot preserves LLM state1313
 13
 
 
 
 In separate AppWorld tests of llama.cpp’s KV-cache save and restore (build release b9611), realized through llama-server’s /slots endpoint, a restored cache reproduced the agent’s trajectory for a full-attention model, but not for models with sliding-window attention or gated recurrent layers.
, which conversation and VM snapshots both re-derive through prefill, so its benefit is a saving in prefill time, and only when the server no longer holds the session’s prefix at resume.
In our setup the server’s own cache survived the crash (Section III-G), serving the role a KV-cache snapshot would, so
we did not evaluate KV-cache snapshots separately and compare against VM snapshots only.

#### V-A VM Snapshot Recovery

We first confirm that a VM snapshot also recovers faithfully, as expected: it restores the agent exactly as it was, so the agent’s next request matches the baseline’s, and under determinism so does every later one (Section IV-A).
We checked this on AppWorld, running the agent in its own VM, apart from the inference server.
As in the conversation-snapshot experiments, we took the snapshot at the LLM call boundary, here a live snapshot of the agent VM through libvirt that saved its memory state to a file and redirected disk writes to a copy-on-write overlay.
We then crashed the VM by powering it off and restored it from the snapshot.
The restored VM resumed with the agent as it was at the crash, and on the AppWorld tasks we tested, the resumed run matched its baseline in outcome, token count, and LLM call count.
The snapshot occupied 1.6 GB and took 3.3 s to create and 1.3 s to restore, against an average conversation-snapshot size of 58--105 KB at the end of a task, and under 2 ms to write or restore, across AppWorld and TauBench1414
 14
 
 
 
 Resuming from a conversation snapshot also requires a running agent process.
Its startup cost depends on the harness rather than on the snapshot’s contents, and can be paid ahead of time by keeping a process ready, whereas a VM restore must load the captured state itself, either in full at restore time or lazily as the agent accesses it..
These figures come from an unoptimized implementation that writes the VM’s full memory image at each snapshot, and optimized incremental checkpointing adds only 1–3% to task completion time [7], while a production microVM system reports snapshots of about 14 MB that restore in about 200 ms [13], so we draw no conclusion about VM snapshot overhead from them.
One distinction holds regardless of implementation: snapshot creation can be overlapped with waiting for the model, but restore lies on the critical path.
In our implementation, where LLM calls on our self-hosted model averaged about 6 s, a 1.3 s restore added under 2% to an average AppWorld task, a share that grows as inference gets faster.

What the VM snapshot’s extra cost buys is work never externalized through a tool result, the one kind of state a conversation snapshot does not preserve.
Losing it costs re-execution rather than correctness, except when the inputs to that work no longer exist.
A VM snapshot holds such work in the agent’s memory, local files, and running processes, e.g., in-memory intermediate results or the uncommitted working tree of a coding agent (Section II-C).
It does so only up to the moment it was taken, however, since a restored VM resumes from its last snapshot rather than from the crash.
A conversation snapshot does not hold such work at all, so a resumed agent must redo it.
Because the transcript records what the agent was doing, the work can usually be redone, at a cost in tokens and time that scales with the cost of the lost work rather than with inference speed.

Redoing fails only when the inputs no longer exist.
Examples include
(i) a temporary download link that has since expired,
(ii) source data that has changed since it was first read, or
(iii) the output of a non-deterministic computation.
In each case the loss stems from data kept only inside the agent, which a VM snapshot preserves.
Where such data is instead kept outside the agent, these cases do not arise, provided the transcript records where it was kept.
Our no-snapshot runs show why the record matters– the world retained the crashed agent’s work while the fresh agent, lacking the record, redid it or failed (Sections IV-C and IV-D).
Both of our benchmarks meet this condition, keeping work state in services reached through tool calls, whose results get recorded in the transcript.
On workloads where most work state lives in the local filesystem instead, such as the coding tasks used to evaluate CRAB, conversation-level recovery is reported to succeed far less often [5], a difference we examine in Section VII.

#### V-B The Crash-Boundary Window

We next ask whether a VM snapshot offers a correctness advantage at the crash boundary itself, and observe that it depends on when
tool results are persisted rather than on the snapshot mechanism.
The advantage arises in a narrow window, after a tool has executed and returned its result but before that result is recorded in the conversation.
A conversation snapshot taken in this window lacks the result, so the resumed agent sees a call without an outcome and re-issues it, duplicating any effect that is not idempotent, such as a payment, email/message, booking, etc.
A VM snapshot taken after the result arrived holds it in the agent’s memory, and the resumed agent proceeds without re-issuing the call.

The window exists only because the result is recorded after it reaches the agent, rather than before.
Nor does a VM snapshot close it by construction, since a restored VM holds the result only if its snapshot was taken after the result arrived.
A platform that persists each tool result outside the agent before delivering it closes the window, since the result is recorded before the agent can crash holding it, and is delivered with the first request after recovery.
Our platform persists results in this way within our threat model (Section II-B), which enabled recovery from the crashes in our experiments that left a result pending (Section III-E).

This property is not guaranteed even by widely used agent frameworks.
LangGraph and CrewAI both re-execute completed work after a crash or restore, LangGraph even when the result had already been durably written, contrary to their documented semantics [12].
Persisting a result is therefore not enough, since recovery must also deliver it rather than re-execute the call that produced it.
Nexus reports the benefit of doing both, persisting completed results and reusing them on recovery, with its operation journal reducing duplicate appends after worker loss from six per run to zero [14].

What remains is the case where a tool acts on the world but its result never reaches the platform, e.g., when a service commits a change and the connection fails before the response is recorded.
No snapshot mechanism addresses this case, since neither the platform nor the agent ever held the result.
The conventional remedies, idempotency keys and query-before-retry, work at the tool interface rather than in the recovery mechanism, and they assume that a retrying caller sends an identical request.
ACRFence finds that restored LLM agents break this assumption, regenerating slightly different calls that the service accepts as new [11].
Our crash injection does not exercise this case (Section III-C).

A VM snapshot’s advantage over a conversation snapshot is therefore one of efficiency, namely the work outside the transcript that it saves redoing (Section V-A), with correctness at stake only when that work’s inputs no longer exist.

### VI Threats to Validity

Determinism.
Our results come from one model in one deterministic serving configuration, and since serving factors can change results (Section III-B), the magnitudes of the no-snapshot costs and failures may differ for other models and configurations.
We did not consistently observe determinism on hosted endpoints, where the recovery behavior we measure would be observable only as a distribution, and the match under conversation-restore would be statistical rather than exact.
Determinism also held only for identical requests against identical server state.
Unlike its baseline, a history-free restart begins with the crashed run’s context still in the server’s cache, and on AppWorld this alone was enough to change trajectories (Section IV-D).
The no-snapshot outcomes therefore reflect cache state as well as lost history, including both the failures of Section IV-D and the successes of Section IV-E, and on TauBench we did not separate the two effects.

Cache state at resume.
The inference server persisted across each crash and resume, so a resumed agent’s requests found the server’s cache still warm (Section III-G).
The time parity of conversation-restore depends on this, and a resume after a long delay, on a different server, or after the prefix was evicted would pay full prefill.
A cold resume may also cost the exact match, since a cache rebuilt by prefill need not reproduce the original state, as the warm-versus-cold divergence on AppWorld suggests (Section IV-D).
We did not test this, and it would affect a VM snapshot as well, which does not carry the cache either.
This cold-cache regime is where a KV-cache snapshot would matter (Section V).

Crash model.
We inject crashes only at LLM call boundaries, by terminating the agent process while the platform process survives (Sections II-B and III-C).
We therefore do not exercise a crash during tool execution, an effect whose result never reaches the platform (Section V-B), or a crash after the agent has recorded a response but before the platform has received it.
Our platform persists tool results so that they survive the agent’s failure, but not its own, and we do not test failure of the platform or host.
Each session also has a single resumer, so failures that arise when several processes resume the same session concurrently are out of scope [12].

Benchmarks and tasks.
Our benchmarks also limit how far our results extend.
Both benchmarks keep work state in services reached through tool calls, which is the condition under which a conversation snapshot recovers it (Section V-A), and we did not test workloads whose work state lives mainly in the local filesystem.
The benchmarks’ tasks average 13–14 LLM calls and 90–130 s of active agent time at baseline, so longer-horizon tasks remain untested, although the growth of recovery cost with crash depth (Section IV-B) suggests that losing history would cost more there.
Also, neither benchmark gives the agent a persisted plan, so we do not observe how a resumed agent handles a plan that the world has since overtaken.
TauBench’s user simulator keeps its own history across a crash and restates information when asked (Section III-E), which a real user may not do, so the cost of losing history may be understated there.

State reset.
In TauBench’s telecom domain, each task starts from a shared base database plus task-specific setup that links the user’s phone to their account and injects the fault to be fixed by the agent.
Our state reset restored only the base database, so the reset world had neither the fault nor the link between account and phone, and did not match the task’s starting state.
We therefore excluded the telecom reset runs, so the reset comparison of Section IV-D covers only retail, airline, and AppWorld, where the reset does restore each task’s starting state.

VM comparison.
The VM check covers a small number of AppWorld tasks, with snapshot costs reported from example runs.
Faithful VM recovery nonetheless follows from restoring the agent’s exact state under determinism (Section IV-A), with the check serving as confirmation.

### VII Related Work

Recent position papers argue for an operating-system layer for agents, with failure detection and checkpointing among its proposed primitives [15], and checkpoint/resume for long-running agents among the services it should provide [16].
We study one of these services, crash recovery, and measure what state it must preserve for an agent to resume.

Agent checkpoint and restore.
The closest work restores agents from the conversation together with the state of their local or remote environment.
CRAB treats an agent’s effective state as spanning its conversation history and the kernel-visible state of its sandbox, such as filesystem contents, running processes, and installed packages, and checkpoints the latter from the host [5].
Its chat-only baseline “persists only the chat history after each turn and restores no filesystem or process state,” which the authors describe as the default recovery mode in most hosted agent platforms, and under deterministic trace replay it recovers only 8–13% of Terminal-Bench tasks [5].
We read this result as a property of the workload rather than a contradiction of ours.
On shell and code-repair tasks, work state lives in the filesystem and in running processes, which need not pass through a tool result, whereas our benchmarks keep work state in services whose results the transcript records (Section V-A)1515
 15
 
 
 
 CRAB’s coordinator records each agent–LLM request–response pair in a persistent conversation log, so its chat-only baseline may hold the same content as our snapshot; if it omits tool results, the difference lies in the mechanism as well as the workload..
AgentRewind records aligned checkpoints of the agent’s context and its workspace in order to roll back after an error, and treats effects outside the workspace, such as external-service calls, as beyond what it can undo [6].
On our benchmarks, whose work state lives in such services, a workspace checkpoint would hold little, leaving the question we measure, whether the conversation alone suffices for recovery from a crash.
Planarian combines local sandbox snapshots with rollback of remote state through compensating actions in restorable statepoints, prototyped for SQL database operations [7].
It returns the world to an earlier state in order to undo an error, whereas our recovery continues from the state the crash left in order to finish the task.
These systems build recovery or rollback above the conversation, and our results characterize when the conversation, with its tool results, is enough on its own to recover from a crash.

Recovery semantics and tool effects.
Khan’s Resume Contract specifies checkpoint and resume guarantees for workflow persistence layers and finds that widely used frameworks violate their own documented semantics [12].
Its recovery determinism requires that two recoveries from the same durable log make the same recovery decisions, whereas our losslessness result requires the entire resumed execution to match an uninterrupted run (Section IV-A).
Nexus journals completed operations so that recovery reuses their results, and shows that an effect applied but not journaled needs deduplication at the service [14].
ACRFence shows that this deduplication can fail for LLM agents, whose retries need not be identical [11].
Together these delimit our crash-boundary argument (Section V-B): persisting results before delivering them covers effects whose results reach the platform, and the remainder falls to the service, where LLM agents complicate deduplication.
Complementary work makes tool effects transactional, validating and staging them before they commit [8, 17], or enforces exactly-once writes at the service [18].

Durable execution in practice.
Durable-execution systems such as Temporal persist workflow history and resume after failures [19], and Slack’s production agent delegates its conversational history to a Temporal workflow [20], an architecture similar to ours, although the public description does not specify what is persisted.
Durable-execution systems supply the mechanism, but leave open which state must survive for an agent to resume, and at what fidelity, which our results address where work state lives outside the agent.
Consistent with our results, Trigger.dev’s agent platform keeps microVM snapshots alongside an append-only log of each agent’s context, but uses the snapshots to suspend idle agents cheaply and relies on the log to recover conversational state after a crash [13].

Architectures without session state.
Some systems avoid recovering session state by not keeping any.
Trellis stores an agent’s experience graph as database state, so that agents themselves hold none and crash recovery follows from the architecture [21].
This suits a search workload whose objective is fixed at the outset, but not agents whose specification accumulates through dialogue, where, as Section IV-D shows, losing the dialogue is what causes recovery to fail.

Context management.
Long-running agents compact or fold their context so that they can continue within a finite window [22, 23, 24].
These techniques address continuation rather than recovery, and whether recovering from such a reduced history preserves the losslessness of a rich snapshot remains open (Section VIII).

### VIII Conclusion and Future Work

In this paper, we explored crash recovery for LLM agents by measuring which kinds of session state an agent needs to resume, and how completely a recovery mechanism must preserve them.
On two tool-calling benchmarks under deterministic inference, restoring a rich conversation snapshot, including tool results, recovered losslessly at every crash depth we tested.
Each resumed run reproduced its uninterrupted baseline’s outcome, token count, and sequence of LLM calls.
Losing the conversation was costly by comparison: recovery without it passed 78% of TauBench and 95% of AppWorld runs, cost 22–25% more tokens when it succeeded, and grew costlier the later the crash came.
Most of that cost was re-work, and on TauBench the failures came from information that existed only in the lost dialogue rather than from a world the crashed agent had modified.
A heavier VM snapshot also recovered faithfully.
Its correctness advantage at the crash boundary depends on when tool results are persisted rather than on the snapshot mechanism, and a platform that persists results before delivering them gives a conversation snapshot the same protection.
It still preserves work never recorded in a tool result, which a conversation snapshot must usually re-execute rather than lose.
Whether conversation-level recovery suffices is therefore a property of the workload, and in particular of whether its work state lives outside the agent.

The conditions under which these results hold point to the open directions:
(i) Recovery on longer-horizon tasks, where restarting costs hours, is untested, as is recovery for agents that compact their context as it grows, whose snapshot would hold a reduced history rather than the full transcript.
(ii) We snapshot after every LLM call, and snapshots taken less often would trade capture cost against the work redone and the calls re-issued after a crash.
(iii) On hosted models without determinism, recovery would be observable only as a distribution, and measuring it there requires repeated runs rather than exact comparison.
(iv) A resume against a cold inference cache, which we did not test, may cost time and possibly the exact match, and is where a KV-cache snapshot would matter.
(v) On workloads whose work state lives in the local filesystem, a deterministic comparison of conversation-level recovery with restoring the filesystem as well would show whether a conversation snapshot suffices there too.
Where it does not, the comparison would show whether its failures reflect work that cannot be redone or work the resumed agent does not know it should redo.
