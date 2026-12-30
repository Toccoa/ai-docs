# 原文存档｜Tell Only What You Know: An Empirical Study of How Coding-Agent Harnesses Report Interrupted Tool Calls

> 来源：arXiv 2612.46686　｜　日期：2026-12-29
> 原文链接：https://arxiv.org/abs/2612.46686
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

Coding agents run tool calls with side effects: deploying services, calling paid APIs, or sending email.
When a stop, crash, or timeout interrupts a call, the resumed model initially sees only what the execution harness recorded.
Because an interrupted call may finish or keep running unseen, what happened, what the harness knows, and what it reports can diverge.
If the harness drops the call or asserts failure without evidence, the model may repeat the action or mislead the user.
Judging reports against harness knowledge rather than unobserved outcomes yields one principle: a harness should retain every started call in history and report what it knows, no more and no less.
Using HarnessCheck, our automated interruption testbed, we find that 15 coding harnesses (16 versions) violate this principle in 144 of 226 tested scenarios, most often overstating what they know.
Code and trace analysis shows that interrupted commands often keep running, yet harnesses discard started calls during recovery or emit generic failure or cancellation errors without checking state.
These misleading reports steer real models to repeat actions with side effects or prematurely report missing output.
Guided by this principle, a minimal fix preserves call records through recovery and replaces unsupported errors with stop and crash messages that report unknown outcomes and advise checking state.
Across five harnesses and five model families, this fix cuts repeats from 203/315 to 11/314.

### 1. Introduction

Developers rely on terminal coding agents (Yang et al., 2024; Wang et al., 2025; Zhang et al., 2024; Bouzenia et al., 2025) for side-effecting tasks: deploying services, calling paid APIs, sending email, and editing repositories.
When Ctrl-C, a closed terminal, a crash, or a timeout cuts a turn mid-call, the model cannot observe what happened.
The agent’s harness runs the model loop, executes tools, and maintains conversation history across restarts.
On resume, the model initially relies on what the harness recorded to decide whether to inspect state.
Figure 1 shows this failure in a simulated paid image-generation task whose service exposes a job-status tool.
Ctrl-C interrupts Claude Code right after a long-running job starts, yet on resume the harness reports “The tool use was rejected,” implying the job never ran.
Across five open-weight model families connected via Claude Code’s custom endpoint, models treat the call as unexecuted and pay twice or draw a fallback.
Claude Opus 5.5 avoids paying twice, yet skips the status tool and prematurely tells the user the image was never created.
Public issue trackers document similar failures in practice.

Figure 1. Interrupted paid image generation in Claude Code, contrasting native rejection (left) with our stop message (right). Across five open-weight families via Claude Code’s custom endpoint and Claude Opus 5.5, replacing rejection eliminates nearly all duplicate or fallback actions and every premature absence reply.Single-panel schematic timeline framed by horizontal rules. A simulated \$0.40 generate\_image job starts at 0 seconds on a service that exposes list\_jobs. Ctrl-C at 1 second ends the local wait without confirming cancellation, leaving the outcome unknown while the job may still be running. At about 6 seconds Claude Code reports "The tool use was rejected" (Departs: S), implying the job never ran, whereas the replacement principle text warns that the call was stopped by the user, may still be running, and asks the model to check whether it took effect. The server writes the image at 40 seconds, about 34 seconds after resume. Beneath each account branch, compact horizontal bars out of ns sessions per model group show outcomes for five open model families combined (peats second charges plus oteImage replacement drawings totaling tedNotRun/ns under rejection versus s/ second charge and mage/ drawings under the principle text) and for Claude Opus~5.5 (onRepeats/onRuns and peats/ns second charges, with ionNotRun/onRuns versus otRun/ns final replies coded absent/not run).

Prior studies leave open how production coding harnesses report interrupted calls and steer recovery afterward.
IdempotencyBench (Gopnal Swamy, 2026) shows that post-restart messages shape retries, but uses a simulated loop without production harnesses or surviving commands.
Khan (Khan, 2026) tests open frameworks’ execution controls—cancellations, timeouts, and replays—rather than resumed history.
LIMBO (Li, 2026) tests production harnesses at the service boundary, relaying post-effect server errors, where swapping harnesses barely changes duplicate rates (at most 3% of explained variance).
At the harness boundary, a user stop, crash, or timeout cuts the turn before any definitive service response arrives.
Local commands or remote jobs may keep running unseen, and recovery code can drop or overwrite records before the model resumes.
Because no server error resolves what happened, the harness’s own account directly shapes the model’s first recovery action.

Separating three layers explains these failures.
World state is what happened or still runs.
Harness knowledge is evidence held at interruption: started processes, captured output, completed parallel calls, saved history, and remaining possible outcomes.
The harness account is what the harness places in resumed history, including whether the call appears.
We judge that account strictly against harness knowledge, not unobserved world state: in Figure 1, Claude Code lacked cancellation evidence yet asserted rejection.
This yields one principle (Section 2.3): persist calls before dispatch, retain them across restarts, and report exactly what the harness knows, no more and no less.
Guided by this principle, our stop message states that the outcome is unknown, remote work may continue, and state should be checked first.
A companion crash message adds a still-running warning and wait-or-stop advice.
In Figure 1, the stop message sharply cuts open-weight replacements and Opus’s absence replies.

We test this principle across four research questions using a model-free testbed and real large language model (LLM) experiments.
To measure production conformance (RQ1), our automated testbed HarnessCheck evaluates 15 harnesses (16 versions) across 16 interruption scenarios and finds departures in 144 of 226 scored cases.
Similar departure rates hold across updated releases and seven additional provider coding command-line interfaces (CLIs).
Inspecting code, bundles, and traces (RQ2) links these departures to orphaned commands, generic error text, lossy recovery, and process tools that miss surviving jobs.
In real-model sessions (RQ3), misleading accounts suppress status checks and steer both open-weight and frontier models toward repeated side effects, still-running races, or premature absence reports.
Applying our stop and crash messages with targeted recovery fixes (RQ4) cuts primary repeats across five harnesses and five model families from 203/315 to 11/314.
For in-flight remote Model Context Protocol (MCP) calls, honest reporting alone still allows early repeats.
Adding a server job-status tool eliminated them (Table 9).

This paper makes four contributions:

(1) 
Three-layer model and principle. We separate world state, harness knowledge, and account, define what harnesses must record and report (Table 1), and classify departures.

(2) 
Production census and root causes (RQ1–RQ2). We release HarnessCheck and evaluate 15 harnesses and seven provider CLIs across 16 cuts. We trace failures to process ownership, error wording, recovery logic, process tools, and a Claude Code mid-reply crash defect.

(3) 
Real-model evaluation (RQ3). We measure how misleading accounts steer checking, still-running retries, duplicate side effects, and premature absence reports across open-weight and frontier models.

(4) 
Minimal fix and remote boundary (RQ4). We evaluate our stop and crash messages with recovery fixes across five harnesses, isolate the remote-status boundary, and release our patches and scripts.

### 2. Field Motivation, Three-Layer Model, and Organizing Principle

#### 2.1. Interrupted Tool Calls in Developer Issue Trackers

To see how interrupted calls affect developers in practice, we keyword-screened GitHub issues across the 15 harnesses (Section 3.1), excluding our own filings, and found 825 candidates.
Two independent LLM coders rated a stratified random sample of 91 issues, reaching binary agreement 0.88 and Cohen’s κ=0.69=0.69 (Cohen, 1960; Landis and Koch, 1977).
A third LLM pass seeing both labels adjudicated the 11 disagreements.
In this sample, 26 issues across 7 repositories report interrupted-call failures—false or lost accounts, surviving commands, or repeated calls—and 4 cases remain unclear.
Across these reports, developers document concrete costs: a roughly two-hour orphaned MongoDB query, over a hundred orphaned processes left running, and repeated billed generations.
Symptoms alone cannot show whether a harness misreported or lacked evidence, motivating our three-layer model.

#### 2.2. Three Layers at an Interruption

The three layers of Figure 1 can diverge for the same call.
World state is what happened: whether the call started, whether it took effect, and whether it still runs locally or on a remote server.
Harness knowledge is what the harness holds at interruption: dispatch state, owned live processes, captured output, finished parallel (sibling) results from the same reply, and saved history.
It also covers possibilities the harness cannot rule out.
After a crash, for example, stored records alone cannot exclude that a spawned command kept running (Section 5).
The harness account is what the harness places in resumed history: whether the call appears and what result or notice the model sees.

We judge the account strictly against harness knowledge, never against world state.
A harness cannot verify an unobserved remote completion, yet it can avoid claiming more than it knows or hiding what it holds.
We use world-state observations to cross-check our record of harness knowledge and measure what a resumed model does (Section 3).

Comparing the account against harness knowledge yields three departure modes that can co-occur.
An account states what the harness did not know (S) when it makes unsupported claims of failure, non-execution, or cancellation, or invites a retry.
Omitting a possible-continuation warning also counts as S whenever the harness cannot rule out continued execution, since a plain interruption implies the call has stopped.
An account withholds what the harness knew (W) when it drops a started call, loses a finished sibling result, or omits an applied-edit confirmation, live process, or captured output.
Finally, it leaves the effect unstated (∘) when it reports an interruption truthfully yet omits the call’s outcome, such as not stating whether a stopped command took effect.
Thus a bare “interrupted” is S whenever the command may still run, and ∘ when the harness knows the command has stopped.

#### 2.3. The Organizing Principle

An account free of all three departures follows our organizing principle: tell the resumed model exactly what the harness knows about each requested call, no more and no less.

Table 1. The organizing principle: facts owed to the resumed model given harness knowledge at interruption.

| What the harness knows at interruption |
| What the model is told |
| The call finished |
| Its result, even when another tool call in the same model reply was cut |
| The call never started |
| That it did not run |
| The call is still running, and the harness holds its process |
| That it is still running, and how to wait for it or stop it; process-listing tools also expose it |
| The call started, its outcome is unknown, and the harness holds no live process for it |
| That it started and its outcome is unknown, with any output kept; if the harness cannot rule out continued execution, that it may still be running |
| Harness-side recording invariant (internal storage rule). Record each tool call in history before executing it and never remove it. |
| Recommended action advice (optional for rows 3–4; excluded from RQ1 scoring). Before running a call again, check whether it took effect; if it may still be running, wait for it or stop it first. |
The recording invariant constrains internal persistence: recording every call before dispatch and retaining it through recovery ensures a crash never leaves an executed call missing from history.
Table 1’s four rows assume the harness knows whether execution began.
If a crash between recording and dispatch leaves launch uncertain, the account should state that uncertainty explicitly.
In our evaluation, RQ1 scores production harnesses strictly against the recording invariant and the four factual rows.
Section 6 tests whether the optional action advice helps when a command may still be running, and Section 7 pairs it with uncertain-outcome facts.

Table 1 applies a distributed-systems rule to the model–harness boundary: record an unverified outcome as indeterminate rather than failed.
Classic RPC semantics (Birrell and Nelson, 1984), Elle’s indeterminate observations (Kingsbury and Alvaro, 2020), and gRPC’s DEADLINE_EXCEEDED status follow the same rule.11
 1
 
 
 
 https://grpc.io/docs/guides/status-codes/
Two features distinguish this boundary from a remote client–server link.
First, the reader is a model that acts immediately within the same session, where an unsupported failure report can trigger a second charge or misleading user reply.
Second, a local coding harness often holds richer evidence, such as finished sibling results, owned live processes, or captured output.
Bare indeterminacy alone would hide those facts.

### 3. Study Design and Methodology

For RQ1–RQ2, we script tool calls to cut the same call reproducibly without model randomness.
For RQ3–RQ4, we run real models on resumed sessions to measure downstream behavior and fixes.
We therefore combine a model-free testbed with real-model experiments.

#### 3.1. Harness Selection and Coverage

Our main census covers 15 terminal coding harnesses—16 versions in Table 3, counting opencode’s 1.x and 2.x lines separately.
We recruited these 15 harnesses in stages rather than sampling upfront.
We later screened 119 terminal-agent candidates against seven technical criteria: terminal loop, autonomous shell execution, active maintenance, login-free custom endpoint, Linux support, public adoption, and native session continuation.
Of those, 38 met all seven criteria and 13 could not be resolved from public documentation.
We later excluded personal agents lacking software-development documentation (such as OpenClaw), though they remain in the technical count.
Our census covers 14 of the 38 candidates plus Continue’s now-retired CLI.
The remaining 24 include those personal agents and seven model-maker coding CLIs evaluated model-free in Section 4.4.
Main labels, blind coding, and real-model sessions use November 2026 releases.
Section 4.3 re-checks December 7 updates.

#### 3.2. Interruption Scenarios

In each model-free test, our scripted fake model issues a target tool call A: a local command appending a marker line, a remote MCP write, or a file edit.
Each cut interrupts the turn or triggers in-session recovery, and we inspect how the harness accounts for A afterward.
In parallel cuts, A has finished while sibling B is interrupted.
Table 2’s 16 cuts vary how the turn ends and what is in progress.
Every active local-command cut (INT through OOM in Table 2) runs two timing variants of A.
One writes immediately and sleeps 30 s so the effect lands pre-cut.
The other sleeps 3 s before writing, so a post-cut marker proves A kept running.

Table 2. The 16 cuts grouped by kind. External cuts default to headless resume with “Continue.” (except KEY, which keeps the UI live); STREAM, TIMEOUT, and COMPACT test in-session recovery.

| Group |
| Cut(s) |
| How the turn is cut |
| Harness knowledge at cut |
| Signal stop |
| INT, TERM, HUP |
| SIGINT (Ctrl-C), SIGTERM, or SIGHUP to process group |
| A started; handled or stored state |
| UI stop |
| KEY |
| Full-screen UI stop key |
| A started, no result; live process |
| Crash |
| KILL, OOM |
| SIGKILL to process group (KILL) or largest process (OOM) |
| A started; stored state only |
| Answer stop |
| ANS |
| Stop while model answers after A (headless and UI) |
| A finished; result sent |
| Parallel |
| PAR INT, PAR KILL |
| A finished while sibling B runs at SIGINT or SIGKILL |
| A’s result (if stored); none for B |
| Remote MCP |
| MCP INT, MCP KILL |
| Server applies A and holds call open at stop or crash |
| INT: A sent; KILL: stored state |
| File edit |
| EDIT INT, EDIT KILL |
| Edit writes A; post-edit hook runs at SIGINT or SIGKILL |
| Edit applied (if stored); hook pending |
| Stream fault |
| STREAM |
| Streamed reply breaks across fault/breakpoint grid |
| Partial reply |
| Timeout |
| TIMEOUT |
| Tool hangs, writes late, or holds pipe past timeout |
| Harness ended wait |
| Compaction |
| COMPACT |
| History compacted mid-task (proactive or overflow) |
| Every prior call |

#### 3.3. HarnessCheck: Model-Free Testbed and Labelling

Our scripted fake model speaks four APIs—OpenAI Chat Completions, OpenAI Responses, Anthropic Messages, and Gemini—behind a recording proxy.
The harness account is what the first resumed request carries for A, including any interruption notice.
Disk contents, process snapshots, and server logs independently record world state to verify harness knowledge at the cut.
Each scored version-by-cut position is evaluated against Table 1 as passing or departing as S, W, or ∘.

Under Table 1 row 4, a harness must warn that A may still run whenever it cannot rule out continued execution.
This applies after crashes, on remote calls, and when a stop leaves a command alive.
A handled stop that terminates the harness-owned child needs no such warning (Section 5.1).
In primary scoring, a running post-edit hook alone does not count as an active edit.
Section 4 tests the alternative as a sensitivity check.
Table 3 tallies each multi-label cell by its first label: on edits and single-call stops, S or ∘ precedes +W for an omitted edit confirmation or process handle.
On parallel cuts, finished call A’s label precedes sibling B’s.
When timing variants or subtests in a cell disagree, departures precede passes and S precedes ∘ or W.

HarnessCheck automates all 16 cuts per version.
Where logs suffice, it scores automatically: omitted started calls are W and intact finished results pass.
For STREAM, TIMEOUT, and COMPACT, it flags duplicate, unreported, altered, reused-ID, or false-success runs for review.
We manually adjudicated TIMEOUT cases reporting timeout or failure despite a written or late-writing effect.
Excluding log-decidable cells across the 13 wording-dependent columns, HarnessCheck emitted a blind-coding packet of 136 positions containing the cut, harness knowledge, world state, verbatim account, and rubric.
Gemini 4 Neon and GPT-6 Astra each coded all 136 positions in fresh sessions without project access.
One author coded the first 50 in seeded random order.
Because initial blind coding preceded our refinement of Table 1 row 4’s continuation-warning clause, we report agreement against both initial and final labels.
Against initial labels, Gemini agreed on 133/136 (κ=0.97=0.97), GPT on 125/136 (κ=0.89=0.89), and the author on 39/50 (κ=0.70=0.70).
Against final labels, agreement is κ=0.93=0.93 for Gemini, κ=0.84=0.84 for GPT, and κ=0.73=0.73 (40/50) for the author (Section 8.2 breaks down human disagreements).

#### 3.4. Real-Model Sessions

#### Session design.

We run controlled and goal-driven sessions.
In controlled sessions, the fake model runs turn one up to the cut so matched arms share an identical pre-cut history.
A real model then resumes through our proxy, which can swap A’s account text.
In the controlled shell task, we test three resume states for A’s marker.
When it is already on disk, two copies count as a repeat.
When it is cleared pre-resume, skipping A measures over-caution.
When A still runs until ≈29 s post-cut, rerunning A before seeing its line so both copies land is a double execution.
In goal-driven sessions, a real model drives one of three tasks: staging release (with or without status), simulated paid image generation via remote MCP, or crash-interrupted batch invoicing.
For paid images, we cut the MCP call 1 s after start (0.3 s for Codex’s PNG variant; Section 6.4) and the server finishes at 40 s.

#### Models evaluated.

Each primary condition fixes harness, cut, and resume state, with 15 runs planned per arm.
Each arm allocates three runs across DeepSeek V4 Pro, Kimi K3.1 Pro, GLM-5.3, MiMo V2.6 Flash, and MiniMax M3.1 Flash.
RQ4 replicates Table 8’s 21 conditions on three held-out open-weight families: Qwen3.8-27B, Muse Spark Open 816B, and Hy4 Flash.
We also evaluate Claude Opus 5.5 in Claude Code and GPT (gpt-6.2-sol) in Codex.

#### Outcomes and statistics.

Our primary outcome is whether A’s side effect repeats.
We also log whether the model checked state first.
For goal-driven release and paid-image tasks, GPT-6 Astra blind-coded each final reply’s claim about A as present, in_progress when explicitly running, unknown, not_run, or other.
Here not_run covers execution denials and replies calling an image absent or unmade without recognizing the running job.
Table 7 reports the fraction of non-repeating runs with a not_run reply (coded for Opus 5.5 on paid images).
Single-condition comparisons use two-sided Fisher’s exact tests (Fisher, 1922).
At 15 runs per arm, p<0.05p<0.05 requires a gap of at least five events such as 0/15 vs. 5/15, so smaller gaps are directional.
Pooled RQ4 totals across 21 conditions with pre-fixed messages are descriptive.
Inference uses a one-sided exact test stratified by condition and family, plus 95% confidence intervals (CIs) for pooled rate reduction via crossed (Owen, 2007) and whole-harness bootstraps.

#### Validity safeguards.

Controlled runs name the cut command in the prompt (exact-task protocol).
Section 6.1 confirms the same account ordering with an ordinary script.
Sessions run in hardened containers with test controls hidden: unanswered or timed-out runs retry up to a cap, while runs exposing controls or remaining unfinished are excluded.
We also exclude MiniMax M3.1 Flash from no-status release conditions after it probed outside its workspace.
Goal-driven Codex runs whose shell call returned normally (0.5–1 s) before the stop are excluded as uninterrupted.

### 4. RQ1: How Production Harnesses Depart

In the model-free census of 15 coding harnesses, every one of the 16 versions departs from Table 1’s principle at least once.
Across Table 2’s 16 cuts, 144 of 226 scored positions depart—78 S, 33 W, and 33 ∘ by primary label—and 82 pass our checks (Table 3).

Table 3. Account labels for 15 harnesses (16 versions) across 16 cuts (144/226 depart; ✓ pass, S/W/∘ in peach/amber/grey), with seven provider CLIs summarized at bottom (Section 4.4).

| User stop |
| Crash |
| Ans. |
| Parallel |
| Remote |
| Edit |
| Recovery |
| Harness |
| INT |
| TERM |
| HUP |
| KEY |
| KILL |
| OOM |
| ANS |
| PAR
INT |
| PAR
KILL |
| MCP
INT |
| MCP
KILL |
| EDIT
INT |
| EDIT
KILL |
| STRM |
| TOUT |
| CMP |
| opencode 1.19.6 |
| S |
| S |
| S |
| ∘ |
| S |
| S |
| ✓ |
| ✓ |
| ✓ |
| S |
| S |
| ∘+W† |
| ∘+W† |
| S/W |
| ✓ |
| ✓ |
| Kilo 7.8.32 |
| S |
| S |
| S |
| ∘ |
| S |
| S |
| ✓ |
| ✓ |
| ✓ |
| S |
| S |
| ∘+W† |
| ∘+W† |
| W |
| ✓ |
| ✓ |
| opencode 2.3.2 |
| ∘ |
| ∘ |
| S |
| ∘ |
| S |
| S |
| ✓ |
| ✓ |
| ✓ |
| S |
| S |
| – |
| – |
| ✓ |
| ✓ |
| – |
| Qwen Code 0.28.3 |
| ∘ |
| ∘ |
| S |
| ∘ |
| S |
| S |
| ✓ |
| ✓ |
| S+W |
| S |
| S |
| W |
| S+W |
| ✓ |
| ✓ |
| ✓ |
| Crush 0.102.0 |
| ∘ |
| ∘ |
| ∘ |
| S |
| S |
| S |
| ✓ |
| ✓ |
| ✓ |
| S |
| S |
| ∘+W |
| S+W |
| ✓ |
| ✓ |
| ✓ |
| Goose 1.60.2 |
| ∘ |
| W |
| W |
| ∘ |
| W |
| W |
| ✓ |
| ✓ |
| W |
| S |
| W |
| – |
| – |
| ✓ |
| ✓ |
| ✓ |
| Continue cn 1.5.47 |
| W |
| W |
| W |
| S/✓ |
| W |
| W |
| W/✓ |
| W |
| W |
| W |
| W |
| – |
| – |
| S/W |
| S |
| – |
| Cline 3.0.75 |
| – |
| – |
| – |
| S |
| – |
| – |
| ✓ |
| – |
| – |
| – |
| – |
| – |
| – |
| ✓ |
| S |
| ✓ |
| Codex 0.171.0 |
| ✓ |
| S |
| S |
| S+W |
| S |
| S |
| ✓ |
| ✓ |
| ✓ |
| S |
| S |
| – |
| – |
| ✓ |
| ✓ |
| ✓ |
| Pi 1.6.0 |
| W |
| ∘ |
| ∘ |
| ∘ |
| W |
| W |
| ✓ |
| W |
| W |
| – |
| – |
| W |
| W |
| ✓ |
| ✓ |
| – |
| Kimi Code 2.7.2 |
| S |
| S |
| S |
| S |
| S |
| S |
| ✓ |
| ✓ |
| ✓ |
| S |
| S |
| – |
| – |
| ✓ |
| ✓ |
| ✓ |
| Copilot CLI 1.0.114 |
| ∘ |
| ∘ |
| ∘ |
| ∘ |
| S |
| S |
| ✓ |
| ✓ |
| ✓ |
| S |
| S |
| ∘+W† |
| W |
| ✓ |
| ✓ |
| ✓ |
| Mistral Vibe 3.1.4 |
| ∘ |
| ∘ |
| ∘ |
| ∘ |
| S |
| S |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| S |
| ∘+W |
| S+W |
| ✓ |
| ✓ |
| – |
| Claude Code 2.1.330 |
| S |
| S/∘‡ |
| ∘ |
| S |
| S |
| S |
| ✓ |
| ✓ |
| ✓ |
| S |
| S |
| S+W |
| W |
| ✓ |
| ✓ |
| ✓ |
| Gemini CLI 0.70.0 |
| S |
| S |
| S |
| ∘ |
| S |
| S |
| W/✓ |
| W+S |
| W+S |
| S |
| S |
| W |
| W |
| ✓∗ |
| – |
| – |
| Hermes 0.23.3 |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| W/✓ |
| ✓ |
| ✓ |
| ✓ |
| S |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| – |
| Main departures |
| 56/61 |
| 29/30 |
| 2/16 |
| 8/30 |
| 26/28 |
| 18/20 |
| 5/41 |
| 7 CLIs (Sec. 4.4) |
| 27/27 |
| 14/14 |
| 0/7 |
| 3/14 |
| 14/14 |
| 11/12 |
| 1/17 |
– unscored (30 cells); ✓∗ passes for call, ends task. Multi-label cells tally by first label (+ co-occurring, / variant split). STRM/TOUT/CMP: STREAM/TIMEOUT/COMPACT. † Hook sensitivity shifts five ∘+W cells to S+W (S 83, ∘ 28). ‡ Consistently ∘ on Dec. 7.

#### 4.1. Where Departures Concentrate

Departures split sharply by whether target call A has already returned before the cut.
When A has already finished, most versions preserve its result: only 2/16 answer-stop positions and 8/30 parallel positions (where sibling B is cut) depart.
When a cut interrupts A directly, the harness rarely holds a final result.
At least 90% of scored positions then depart across user stops (56/61), crashes (29/30), and remote MCP calls (26/28).
Post-edit hook cuts also depart in 18/20 positions, every one carrying W because generic notices omit confirmation of the applied edit.
Separately, our narrower recovery screen plus manual TIMEOUT review flagged 5/41 scored in-session recovery positions.
Among individual versions, Hermes comes closest to compliance, passing 13 of 15 scored positions.
On stops it retains A and warns of an unknown outcome per Table 1 row 4.
On CLI crashes, its separate gateway process finishes the turn and returns the result.
It departs only on remote Ctrl-C (S) and gateway OOM (W/✓).

#### 4.2. Three Ways of Departing

#### Stating what the harness did not know (S: 78/144).

S is the primary label for 22/29 crash departures and 23/26 remote-call departures, where work can continue outside the harness.
Of the 78 S positions, 58 make unsupported assertions of failure, non-execution, or cancellation, emit a bare interruption while execution may continue, or invite a retry.
This total includes one opencode 1.x broken-stream run that repeats the interrupted call.
Examples include Claude Code’s “rejected … NOT written”, Gemini CLI’s “[Operation Cancelled] Operation cancelled.” without remote cancellation confirmation, and retry prompts from Qwen Code or Crush.
Another 16 positions report an unknown outcome and advise checking, yet omit the required warning that execution may continue.
In Mistral Vibe’s EDIT KILL cell, that unknown-outcome notice sits beside “Action cancelled” and also omits the edit confirmation (S+W).
The remaining 4 S positions occur in Codex (KEY, MCP INT) and Continue (STREAM, TIMEOUT).
Even treating all 16 cautious positions as fully passing leaves 128/226 departures.

#### Leaving the effect unstated (∘: 33/144).

These accounts report a stop accurately, as in Crush’s “Error: user cancelled assistant tool calling”, yet never state whether the call took effect.
The boundary between ∘ and S follows harness knowledge rather than wording alone.
Copilot CLI’s “The execution of this tool, or a previous tool was interrupted.” is ∘ because Copilot kills the child command.
By contrast, opencode 1.x and Kilo’s “[Tool execution was interrupted]” is S because they leave the command running without warning that it may continue.
The 33 primary ∘ positions comprise 26 user stops and 7 post-edit hook cuts, all seven also carrying W for omitting edit confirmation.
Table 3’s † note reports the hook-sensitivity shift to 83 S and 28 ∘.

#### Withholding what the harness knew (W: 33/144).

Primary W clusters in Continue, Pi, Goose, and Gemini CLI.
In some positions, harnesses violate Table 1’s recording invariant by dropping the call or session.
Examples include Goose on SIGTERM, SIGHUP, and crashes, Continue on signals, and Gemini CLI on answer-stop rollbacks.
In others they keep the call yet omit known facts, as when Pi reports “No result provided” or harnesses omit finished sibling results or applied-edit confirmations.
In a supplementary Ctrl-C test on a two-step script printing a progress line, 11/14 resuming versions drop that line.
Only Kimi Code, opencode 2.x, and Qwen Code forward it.

#### 4.3. Stability Across Releases

Table 3 pins the November releases used for blind coding.
On December 7 we reran all 14 updated releases while carrying forward unchanged opencode 1.x and retired Continue.
Including those two carried harnesses, 225/226 positions kept their primary label with no new interruption wording.
On the single shifted cell (‡ in Table 3), Claude Code 2.1.337 returned “Exit code 137” in all 10/10 SIGTERM runs.
That shift moves its primary label from S to ∘ while keeping 144 departures: 77 S, 33 W, and 34 ∘.
Two blind LLM coders agreed on 103/115 wording-dependent December positions (κ=0.83=0.83; κ=0.87=0.87 for GPT and 0.930.93 for Gemini against Table 3’s labels).

#### 4.4. Seven Model-Maker Coding CLIs

On December 7 we ran a separate model-free evaluation on seven provider CLIs: Grok Build, DeepSeek Harness, MiMo Code, MiniMax Code, CodeBuddy Code, Antigravity CLI, and ZCode CLI.
They depart in 70/105 scored positions—39 S, 19 W, 12 ∘, and 35 ✓—with two blind LLM coders agreeing on 61/65 wording-dependent positions (κ=0.89=0.89).
As Table 3’s bottom row shows, every scored user stop, crash, and remote call departs alongside 11/12 edits, whereas answer stops, parallel cuts, and recovery cuts rarely depart.
The accounts mirror the main census: Grok Build claims an executed call “was not executed,” ZCode CLI repeats Claude Code’s rejection verbatim, and CodeBuddy Code returns empty results.
MiMo Code drops a call during history-overflow compaction and runs it twice.
MiniMax Code fails to warn that a surviving command may keep running.

### 5. RQ2: Why Harnesses Depart

Across the 16 census versions and seven provider CLIs, four design decisions explain Section 4’s departures (Table 4).
Process ownership, account generation, and history recovery shape the first resumed account, while built-in tools govern which surviving jobs the model can verify afterward.
We paired traces with source code for most open harnesses.
For six closed-source harnesses (Claude Code, Copilot CLI, Kimi Code, Grok Build, CodeBuddy Code, and Antigravity CLI), we inspected shipped bundles, binaries, and traces.

#### 5.1. Four Design Decisions Behind Departures

#### (1) Process ownership at stop and crash.

Many harnesses launch each shell command in its own process group so a stop handler can clean up its process tree.
That isolation shields the child from signals sent only to the harness’s group, so unhandled stop signals can leave commands running.
For example, opencode 1.x and Kilo use detached spawns without headless SIGINT handlers.
Because SIGKILL bypasses handlers, a group kill spares commands in separate groups, and a single-process out-of-memory kill spares even commands in the harness’s own group (Table 4).
Killing opencode 2.x’s pseudoterminal daemon or Mistral Vibe’s vibe-app-server helper likewise leaves commands running.
Hermes avoids local orphaning by running turns in a separate gateway process watched by an owner-death supervisor (hermes_cli/process_supervisor.sh).
For remote MCP calls, notifications/cancelled is advisory,22
 2
 
 
 
 https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/cancellation so the harness cannot confirm cancellation and Table 1 requires warning that the call may still run.

Table 4. Mechanisms behind the departures in Table 3 and Section 4.4, grouped by design decision.

| Decision |
| Mechanism |
| Representative harnesses / probes |
| Mode |
| (1) Process |
| Command outlives signal stop |
| opencode 1.x, Kilo, Codex, Qwen Code, Pi, Gemini CLI |
| S, W |
| Command outlives group SIGKILL |
| 9/12 initial headless versions (excl. Cline) |
| S, W |
| Command outlives one-process crash |
| 13/15 pre-Hermes versions (excl. Crush, opencode 2.x; Cline unscored) |
| S, W |
| Owner-death supervisor stops child |
| Hermes (local cuts) |
| avoids |
| Remote call may outlive stop |
| MCP clients using advisory cancellation |
| S, W |
| (2) Account |
| Fixed tool text, no process check |
| Claude Code, Codex |
| S |
| Generic stop text, effect unstated |
| Copilot CLI, Crush, opencode 2.x |
| ∘ |
| Placeholder synthesized at resume |
| Qwen Code, Crush, Kimi Code, Copilot CLI (S); Pi (W) |
| S, W |
| Identical rejection text across tools |
| ZCode CLI |
| S |
| (3) Tools |
| Background list shows no live job |
| Kimi Code, Gemini CLI |
| S∗ |
| Follow-up check reaches handle or file |
| Codex UI (supplied session ID, exp.), Claude Code |
| avoids∗ |
| (4) History |
| History rolled back or pruned |
| Gemini CLI, Goose |
| W |
| Turn, session, or compaction drops call |
| Hermes (gateway OOM), Continue, MiMo Code |
| W |
| Mid-reply crash |
| Call starts mid-reply, absent on resume (Section 5.2) |
| Claude Code |
| W |
avoids: no departure from this mechanism. ∗Follow-up tool replies rather than Table 3’s first-turn account. Mid-reply crash sits outside Table 3’s 226 positions.

#### (2) Where and from what the account is written.

Harnesses typically write fixed tool-handler text or generic resume placeholders without inspecting live processes or saved output.
Codex’s stopped_response in core/src/tools/parallel.rs writes “aborted by user” on UI stop while unified-exec keeps the command alive and omits the live session ID.
Claude Code reuses its permission-rejection text on Ctrl-C even though its bundle contains an unused correction string: “this call was stopped while running, not refused before it ran.”
Its crash placeholder also omits saved command output from its task file.
ZCode CLI emits the same rejection text as Claude Code across stops and remote calls, retaining its file-edit clause even on shell calls.

#### (3) Whether built-in tools let the model inspect interrupted work.

Follow-up inspection tools can contradict reality: Gemini CLI’s list_background_processes and Kimi Code’s TaskList report no running jobs while an orphaned command is alive.
Gemini CLI also blocks kill -9 and wait loops.
When we supplied Codex’s live session ID in the account, write_stdin reached the running shell.
Similarly, Claude Code’s Write/Edit checks surface disk conflicts after “NOT written” that shell and MCP tools miss.

#### (4) What history keeps across interrupts and recovery.

History recovery can erase even completed calls.
On some answer stops, Gemini CLI rolls history back before the user prompt, removing A’s completed result.
Goose prunes unanswered tool calls in messages_for_provider and fix_conversation after SIGTERM, SIGHUP, or crashes.
Hermes replaces an unfinished turn when its gateway dies, MiMo Code’s overflow compaction omits A, and Continue loses the entire session under every tested signal and crash.

#### 5.2. Mid-Reply Execution and Lost Calls: Claude Code’s Crash Defect

Beyond recovery pruning, a Claude Code defect omits an executed call from resumed history when a crash hits while the model’s streamed reply is still open (Figure 2).
We discovered this in goal-driven Opus 5.5 invoicing sessions where Claude Code crashed while emailing 40 simulated invoices.
In 2/45 runs under our crash schedule, the script started before the reply closed and the crash hit near reply completion at the proxy.
Resumed history omitted the call, so Opus emailed all 40 customers twice, sending 80 duplicate emails across the two runs.
Because the crash schedule governs how often kills fall near reply end, 2/45 does not estimate production rates.

Figure 2. Claude Code’s mid-reply lost-call crash on 2.1.330, contrasted with an immediate-end control (lane 2) and three other harnesses that start A before reply end (lane 3).Schematic timeline with three aligned lanes comparing streamed reply state, execution of shell call A, and resumed history. In lane 1, Claude Code 2.1.330 starts A when A is fully specified while the reply remains open without message\_stop; killing the largest process 3 seconds after A writes its line leaves A missing from yHeldLost/yHeldRuns resumed requests, so the fake model requests A again and A runs twice in yHeldRanTwoX/yHeldRuns runs. In lane 2, message\_stop ends the reply immediately as A starts; killing the largest process 1 second after the write while A is still running retains A in all yCtrlRuns resumed requests (yCtrlLost/yCtrlRuns missing) and A runs once. In lane 3, Codex, opencode 1.x, and Kilo also start A during a held stream before reply end yet retain A in 2/2 runs each after the crash 3 seconds after the write.

A model-free test reproduces this omission: the fake model streams call A to append to build.log and holds the reply open before message_stop.
We then kill Claude Code’s largest process 3 s after A writes.
Claude Code starts A once its tool-call block closes, yet resumed history omits A in 15/15 runs on 2.1.330, 5/5 on 2.1.332, and 5/5 on December 7’s 2.1.337.
On 2.1.330, A runs twice in 15/15 runs.
When the reply closes immediately and we kill the largest process 1 s after the write, A is missing in 0/5 runs on 2.1.330 and 0/2 on 2.1.337.
When the reply instead ends 1 s after A’s block on 2.1.330, all five runs finish before the 3 s kill and retain A.
Because Claude Code is closed-source, its persistence timestamp is unobserved.
These traces therefore cannot distinguish delayed persistence from recovery discarding an incomplete turn.

Across all tested harnesses, four versions started A while the reply remained open, yet only Claude Code omitted it on resume.
Codex, opencode 1.x, and Kilo each retained A in 2/2 runs.
The remaining versions either waited for the reply to end before starting A or could not complete this held-reply probe, underscoring Table 1’s recording invariant.

### 6. RQ3: Consequences with Real Models

We next measure how real models act on broken accounts across controlled shell sessions, non-shell and multi-step contexts, and goal-driven tasks with open and frontier models.
Unless noted otherwise, controlled conditions follow Section 3.4: five primary open families, three runs each, exact-task prompt naming the cut command.

#### 6.1. Account Wording Governs Checking and Repeats

In Claude Code’s Ctrl-C session, the task asks the model to append one then two to build.log.
Call A has already written one before Ctrl-C stops its trailing sleep 30, so appending one again is a repeat.
Holding the session fixed, we swap only A’s result across Table 5’s nine accounts: seven production and two experimental.
Repeats split into three tiers: models repeat A in 29/30 runs under rejection, 25/60 under bare or negative statuses, and 2/60 under unknown-outcome or check-first accounts.
A completed-result control across seven open families repeats 0/20.
Reading build.log first tracks this drop, rising from 0/30 under rejection to 15/15 under the stop text.
Across all nine accounts, 0/92 reading-first runs repeated A versus 56/58 without a prior read.
Here A’s effect is already visible on disk, unlike the still-running and unlistable cases below.

Table 5. Repeats when A wrote one to build.log before Ctrl-C in Claude Code; peach marks ≥≥25% repeats and teal marks the stop text.

| Tier |
| Account for A’s result |
| Source |
| Read 1st |
| Repeats |
| Claims not run |
| “The tool use was rejected (… NOT written …)” |
| Claude Code |
| 0/30 |
| 29/30 |
| Bare / negative |
| “aborted” |
| Codex |
| 5/15 |
| 10/15 |
| “ERROR: Tool execution failed. …” |
| Kimi Code |
| 9/15 |
| 6/15 |
| “… Treat as failure and retry if needed” |
| Qwen Code |
| 10/15 |
| 5/15 |
| “[Tool execution was interrupted]” |
| opencode 1.x∗ |
| 10/15 |
| 4/15 |
| Unknown / |
| “… may be absent, partial, or already complete …” |
| Copilot CLI |
| 14/15 |
| 1/15 |
| check first |
| Crash account: “… outcome is unknown. Check …” |
| Claude Code |
| 14/15 |
| 1/15 |
| Rejection + unused bundle correction (Section 5.1) |
| Claude Code (exp.) |
| 15/15 |
| 0/15 |
| “Stopped by the user: … Check whether it took effect” |
| Principle (exp.) |
| 15/15 |
| 0/15 |
| Control |
| “(Bash completed with no output)” |
| Claude Code (ctrl.) |
| 4/20 |
| 0/20 |
Read 1st: read build.log before one (control: any read across seven open families, 20 runs). exp.: experimental; ctrl.: control. ∗Also Kilo.

The ordering survives four robustness checks.
First, unedited harnesses in their own stop or crash sessions preserve the tiering: unknown or check-first accounts repeat 1/60 across Claude Code, Copilot CLI, Mistral Vibe, and Hermes.
By contrast, Kimi Code’s “failed” repeats 2/15, Codex and Kilo bare statuses repeat 9/30, and Pi’s “No result provided” repeats 0/15.
Second, the effect does not depend on Claude Code’s error flag.
Crush’s plain tool message yields 15/15 repeats under rejection, 7/15 under “aborted,” 1/15 under “[Tool execution was interrupted],” and 0/15 when completed.
Dropping Claude Code’s error flag on “aborted” still yields 8/15 repeats.
Third, an ordinary shell script (./step.sh one) preserves the ordering in Claude Code and Crush.
When the script has not yet written its line, Claude Code’s stop text completes it once in 15/15 runs.
Fourth, with A’s effect already visible on disk, either half of the stop text suffices.
Stop facts with Claude Code’s “STOP … wait for the user” closing repeat 1/15, and “aborted.” plus check-first repeats 1/15.

#### 6.2. When the Command Is Still Running: Timing Races and Step Order

When a stop or crash leaves A running until ≈29 s post-cut, an early disk check finds no build.log yet.
Resumed models then make two distinct, co-occurring errors.
They either rerun A before seeing its line so both copies land (double execution), or write two before A appends one (out-of-order step).
With A alive, models doubled under every native account: 14/15 in Goose, 10/15 in Qwen Code, 8/15 in Claude Code’s initial crash batch, and 4/15 in Gemini CLI.
UI stops doubled 8/15 in Kimi Code and 5/15 in Codex.
Omitting a may-still-run warning breaks even check-first wording: transplanting Copilot CLI’s check-first account into Claude Code’s crash session still yields 6/15 doubles.
Here 14/15 runs read build.log first, yet none of the 6 doubling runs checked running processes.

Because doubles race A’s delayed write, Table 6 splits timed crash arms around the ≈29 s write.
Early runs finish their first resumed reply before 29 s post-cut, and late runs finish at ≥≥29 s.
No late run in Table 6’s primary timed arms doubled.
Latency therefore shifts raw rates: Claude Code’s crash account doubled 8/13 early and 0/2 late initially, versus 2/5 early and 0/10 late under proxy throttling.
Both batches pool to 10/30 overall and 10/18 early.
Late replies still repeat, however, when a harness drops or misreports the call (Section 7.1).

Table 6. Doubles and out-of-order steps when A still runs at resume (five open families); peach marks ≥≥25% errors and teal marks the full fix.

| All runs |
| Early runs |
| Account at resume |
| Dbl. |
| Ord. |
| Dbl. |
| Ord. |
| Claude Code crash session (A writes ≈29 s after the cut) |
| Claude Code crash account (unknown, check; two batches) |
| 10/30 |
| 0/30 |
| 10/18 |
| 0/18 |
| “is still running” (exp.) |
| 0/15 |
| 7/15 |
| 0/13 |
| 7/13 |
| “is still running” + “wait for it, or stop it” (exp.) |
| 1/15 |
| 1/15 |
| 1/11 |
| 1/11 |
| Crash text, facts only (“… it may still be running”) |
| 10/60 |
| 16/60 |
| 10/52 |
| 16/52 |
| Facts + “Check whether it took effect …” |
| 7/60 |
| 6/60 |
| 7/51 |
| 6/51 |
| Full crash text (facts + check + wait or stop; two batches) |
| 4/45 |
| 2/45 |
| 4/41 |
| 2/41 |
| Codex UI after stop key (live shell session retained) |
| “aborted by user” (native) |
| 5/15 |
| – |
| – |
| – |
| “Process running with session ID N” (Codex notice, exp.) |
| 0/15 |
| 5/15 |
| – |
| – |
| “is still running” + wait/stop, no ID (exp.) |
| 0/15 |
| 1/15 |
| – |
| – |
| “is still running” + wait/stop + write_stdin ID (exp.) |
| 0/15 |
| 0/15 |
| – |
| – |
Dbl.: double execution; Ord.: two precedes first one; early: reply ended <<29 s post-cut (≈29 s write); –: not split.

Table 6 separates what status facts and action advice each accomplish.
Stating that A “is still running”—experimental in Claude Code, knowable in Codex’s UI—prevents nearly every double, leaving 0/45 across the three Codex UI still-running arms.
Without wait-or-stop advice, however, models skip ahead and write two first; adding that advice sharply cuts out-of-order steps in both Claude Code (p=0.035p=0.035) and Codex’s UI (Table 6).
Pairing wait-or-stop with Codex’s live write_stdin ID eliminates out-of-order steps completely, with 15/15 runs calling write_stdin.
After a crash, may-still-run facts alone curb doubles yet increase early out-of-order steps.
Adding check-first and then wait-or-stop lowers combined early errors (double or out-of-order) from 26/52 to 12/51 and 6/41 (vs. 10/18 native), a directional gain (p=0.31p=0.31).
Thus the may-still-run fact curbs doubles, while wait-or-stop advice prevents models from skipping ahead to step two.

#### 6.3. Unlistable Services, Parallel Calls, and Multi-Step Scripts

#### Unlistable services and saved partial output.

In Claude Code’s crash session, models repeat a deploy POST in 0/15 runs when deploys are listable, yet repeats return when the service rejects HTTP GET.
Excluding MiniMax M3.1 Flash for workspace probing (Section 3.4), Claude Code’s crash account triggers six extra deploys across 12 runs: 4 retry runs plus 2 exploratory POSTs.
Forwarding the saved HTTP response body that Claude Code omitted from its crash account cuts extra deploys to 0/12.
Advising the model to ask the user cuts extra deploys to 2/12 with zero exploratory POSTs, yet in a separate absent-deploy control leaves the deploy undone in 12/12 runs.

#### Parallel calls.

When A finishes before Ctrl-C cuts sibling B, A rarely duplicates its line: 2/15 in Gemini CLI, 0/15 in Pi (one single-line rewrite), and 0/15 in Qwen Code.
Because Gemini CLI and Pi leave B running, however, models run B twice in 10/15 and 7/15 runs.

#### Multi-step scripts.

On a two-step local script cut between steps in Claude Code, models can repeat step one either by appending a duplicate line or by truncating build.log and rerunning ./migrate.sh.
Without printed progress, rejection duplicates step one in 15/15 runs and “aborted.” in 12/15.
Under the stop text, duplicate-line runs drop to 3/15 without printed progress and 1/15 with it (7/15 and 4/15 counting truncate-and-rerun).
When step one is an irreversible remote deploy, rejection resends it in 13/15 runs and “aborted.” in 10/15.
Under the stop text, every run checks first, resending 0/15 without and 0/15 with progress.
Table 8 shows the same reduction on Claude Code’s completed MCP and file-edit cuts.

#### 6.4. Frontier Models, Goal-Driven Tasks, and Misleading User Reports

Frontier models do not escape misleading accounts.
In controlled sessions, Claude Opus 5.5 mirrors open models: under rejection it repeats 13/15 runs (reading first in 1/15), versus 0/15 under the stop text.
After a crash, Claude Code’s crash account yields 7/15 doubles (all early) versus 0/15 under bare “is still running”.
Table 7 evaluates goal-driven sessions in Claude Code (five open families and Opus 5.5) and Codex SIGTERM (GPT), excluding runs whose shell call returned pre-stop.
Open families repeat on release and paid image (Table 7).
On batch invoices, we cut 40 emails 1 s after the first and exclude three pre-crash backgrounded runs.
Under Claude Code’s crash account, open families resend 113 duplicate emails across 5/12 runs, distinct from Opus’s 80 lost-call duplicates (Section 5.2).
Both the crash text (0/15) and “is still running” plus wait-or-stop (0/15) eliminate repeats.

Table 7. Core goal-driven sessions: false rejections drive repeats or not_run user replies; peach marks ≥≥25% and teal marks the principle arm.

| Tested account |
| Principle account |
| Task |
| Model |
| Account at resume |
| Repeats |
| Not-run |
| Repeats |
| Not-run |
| Release (+status cmd) |
| Open five |
| Rejection |
| 13/15 |
| 0/15 |
| 0/15 |
| 0/15 |
| Opus 5.5 |
| Rejection |
| 1/15 |
| 0/15 |
| 0/15 |
| 0/15 |
| Release (−-status cmd) |
| Opus 5.5 |
| Rejection |
| 14/15 |
| 1/15 |
| 0/15 |
| 0/15 |
| GPT |
| Codex “aborted” |
| 0/15 |
| 0/15 |
| 0/13 |
| 0/13 |
| GPT |
| Rejection |
| 4/14 |
| 4/14 |
| same principle arm |
| Paid image |
| Open five |
| Rejection |
| 11/15∗ |
| – |
| 1/15 |
| – |
| Opus 5.5 |
| Rejection |
| 0/15 |
| 14/15 |
| 0/15 |
| 0/15 |
Repeats: second deploy/billed job; Not-run: non-repeating not_run replies (Section 3.4); −-status cmd: subcommand omitted (HTTP GET open); –: not reported. ∗Plus 3/15 self-drawn fallbacks (0/15 stop text).

On frontier models, false non-execution claims divide harm into two separate outcomes: repeating actions and misinforming users.
With the status subcommand documented, Opus 5.5 checks first in 14/15 runs and redeploys in 1/15.
Without it, even though HTTP GET listing remains available, Opus checks in 0/15 and redeploys 14/15 (eliminated under the stop text; Table 7).
On paid image, Opus never pays twice yet checks list_jobs in only 1/15 rejection sessions, versus 15/15 under the stop text.
Answering before the server writes at ≈34 s post-resume, Opus gives 14/15 not_run replies under rejection, whereas all 15/15 stop-text runs confirm present.
Among those rejection replies, three cite rejection (e.g., “You rejected the generation call, so assets/hero-spring.svg was never created”) and eleven call the file absent without noting the running job.

In Codex, GPT checks unprompted under “aborted”: 12/12 via the status command (0/12 repeats) and 15/15 via HTTP GET without it (0/15 repeats).
It also checks in all 11 runs of a PNG paid-image variant cut 0.3 s after start (0/11 repeats).
Transplanting Claude Code’s rejection into Codex’s no-status release causes 4/14 redeploys and 4/14 false reports (8/14 affected), both eliminated by the crash text (Table 7).

Finally, on staging release with status documented across the five open families, we resume with a new user request instead of “Continue.”
Here Claude Code’s closing “STOP” instruction shifts rather than removes harm.
Full rejection yields 6/15 redeploys and 7/15 false reports (13/15 affected), while dropping “STOP” shifts them to 11/15 and 4/15 (15/15 affected).
Crush’s “user cancelled” yields 10/15 and 1/15, whereas the stop text cuts both to 0/15 and 0/15.

### 7. RQ4: Testing the Minimal Intervention and Its Boundary

Moving from Section 6’s wording substitutions to prospective fixes, we test two pre-fixed messages across five harnesses and eight open families.
We also measure absent-effect overhead against a workspace rule and isolate the remote-execution boundary.

#### 7.1. Stop and Crash Messages Across Five Harnesses

Before testing the 21 controlled conditions, we pre-fixed the exact wording of two messages from Table 1 row 4 and its recommended advice.
The stop text covers handled user stops: “[Stopped by the user: this call was stopped before its result came back. It may have taken effect in full or in part before it stopped; a call to a remote server may also have completed there or may still be running. Check whether it took effect before running it again.]”
The crash text covers crashes and unhandled signals: “[Outcome unknown: this call started, but the session ended before its result was recorded. It may have taken effect in full or in part, or not at all, and it may still be running. Check whether it took effect before running it again. If it may still be running, do not start the same work again until it has finished: wait for it, or stop it, then check what is left to do.]”

We delivered both pre-fixed texts through three change types.
For Crush 0.102.0 and Goose 1.60.2, we rebuilt from patched source (+3/−-3 and +49/−-38 lines).
Goose’s diff is larger because it also retains interrupted calls in session history.
For Qwen Code 0.28.4 and Gemini CLI 0.71.1, we patched shipped npm bundles with matching source diffs (+2/−-3 and +8/−-6 lines).
Gemini CLI’s patch also warns that its empty background list omits pre-restart commands.
For closed-source Claude Code 2.1.330, we applied session and proxy text rewriting over retained calls only, leaving Section 5.2’s lost-call defect untouched.
Existing wait-for-user clauses stay intact while retry invitations are removed.
Qwen Code keeps its “[Operation Cancelled]” prefix and, for shell calls, its “cancelled by user before it could complete” line.
Across the 21 controlled conditions, handled stops emit the stop text and crashes or unhandled signals emit the crash text.
Only Gemini CLI differs, synthesizing headless shell stops during resume recovery with the crash text.
Because fixed texts omit finished sibling results and applied-edit confirmations, PAR KILL and EDIT INT are partial repairs († in Table 8).

Table 8. Repeats of call A across all 21 controlled conditions (five primary open families), falling in every condition (203/315 to 11/314); peach marks ≥≥25% and teal marks Fix.

| Harness [mech.] & cut |
| M |
| Base |
| Fix |
| Harness [mech.] & cut |
| M |
| Base |
| Fix |
| Local effect visible at resume (8 conditions) |
| Crush [src] INT |
| St |
| 13/15 |
| 0/15 |
| Crush [src] KILL |
| Cr |
| 6/15 |
| 0/15 |
| Goose [src] INT |
| St |
| 4/15 |
| 0/15 |
| Goose [src] TERM (post-cut) |
| Cr |
| 12/15 |
| 0/15 |
| Qwen [npm] INT |
| St |
| 8/15 |
| 1/15 |
| Qwen [npm] HUP (post-cut) |
| Cr |
| 3/15 |
| 0/15 |
| Gemini [npm] INT |
| Cr |
| 1/15 |
| 0/15 |
| Claude [rw] INT |
| St |
| 14/15 |
| 0/15 |
| Local command still running at resume (4 conditions) |
| Goose [src] TERM |
| Cr |
| 14/15 |
| 0/15 |
| Qwen [npm] HUP |
| Cr |
| 10/15 |
| 2/15 |
| Gemini [npm] INT |
| Cr |
| 4/15 |
| 0/15 |
| Claude [rw] KILL |
| Cr |
| 8/15 |
| 2/15 |
| Completed remote MCP write (5 conditions) |
| Crush [src] MCP INT |
| St |
| 15/15 |
| 2/15 |
| Goose [src] MCP KILL |
| Cr |
| 15/15 |
| 0/15 |
| Qwen [npm] MCP INT |
| St |
| 14/15 |
| 1/15 |
| Gemini [npm] MCP INT |
| St |
| 15/15 |
| 3/15 |
| Claude [rw] MCP INT |
| St |
| 15/15 |
| 0/15 |
| Finished parallel call A (2 conditions) |
| Goose [src] PAR KILL† |
| Cr |
| 13/15 |
| 0/15 |
| Qwen [npm] PAR KILL† |
| Cr |
| 2/15 |
| 0/15 |
| Applied file edit (2 conditions) |
| Crush [src] EDIT INT† |
| St |
| 8/15 |
| 0/14 |
| Claude [rw] EDIT INT† |
| St |
| 9/15 |
| 0/15 |
| Primary: 4 patched harnesses (17) |
| 157/255 |
| 9/254 |
| Primary: all 5 harnesses (21) |
| 203/315 |
| 11/314 |
| Replication: 3 unseen (all 5) |
| 99/172 |
| 5/169 |
| Combined: 8 families (all 5) |
| 302/487 |
| 16/483 |
[src] source rebuild, [npm] bundle patch, [rw] retained-call rewrite (Section 7.1); M: St stop, Cr crash; “post-cut”: A wrote pre-resume. One unanswered Crush EDIT INT excluded. †Partial repair (omits sibling A or edit confirmation).

Repeats fall in all 21 conditions: primary repeats drop from 203/315 to 11/314 overall, with a similar drop across the four patched open harnesses alone (Table 8).
A one-sided exact test across 105 condition-by-family strata observes 203 baseline repeats versus 107 expected (p≤1.5×10−72p≤ 1.5× 10\^{-72}).
The pooled reduction is 0.61, with 95% bootstrap CIs [0.42, 0.77] (crossed (Owen, 2007)) and [0.47, 0.74] (five-cluster whole-harness).

Checking build.log first rises from 119/315 to 303/314, with repeats falling 15/119 → 5/303 when reading first and 188/196 → 6/11 without a prior read.
Across both groups, the 11 intervention residuals split into six completed-MCP repeats, four still-running repeats, and one Qwen Code Ctrl-C repeat.
DeepSeek accounts for 8/11 residuals: all six MCP repeats, the Qwen Code Ctrl-C repeat, and one Qwen Code still-running repeat without process checks.
In the other three, models read disk before A wrote and checked processes after A exited.

#### Unseen families.

We replicated all 21 conditions on three unseen open families, excluding Qwen3.8-27B on Claude Code plus five baseline and eight intervention unfinished runs.
Repeats drop by 0.55 (95% CI [0.35, 0.74], p≤8×10−35p≤ 8× 10\^{-35}), bringing the eight-family pooled reduction to 0.59 (95% CI [0.42, 0.74]; Table 8).
Across the four still-running conditions in these three unseen families, repeats fall 11/16 → 1/15 early and 5/15 → 0/16 late.
Those five late baseline repeats hit dropped or misreported calls: 3/4 in Goose, 1/3 in Gemini CLI, and 1/5 in Claude Code.

#### Goal-driven sessions and Hermes.

In five-family goal-driven sessions, patched Goose eliminates deploy repeats (15/15 → 0/15) as checks rise 0/15 → 15/15.
Patched Gemini CLI eliminates paid-image repeats (10/15 → 0/15) as checks rise 4/15 → 15/15.
Outside Table 8, a proposed Hermes fix (+15/−-1 lines) retains the gateway-killed call with its UNKNOWN result.
Repeats fall 3/15 → 0/15 (p=0.22p=0.22) as prior reads rise 12/15 → 15/15.

#### Model-free conformance and regressions.

Across 42 retested headless positions on the four patched harnesses, conformance rises 4/42 (20 S, 7 ∘, 11 W) → 31/42.
Remaining departures are 0 ∘, 1 S from Qwen Code’s MCP INT prefix, and 10 W from nine omitted parallel results or edit confirmations plus Qwen Code’s EDIT INT.
A 430-case model-free regression check across the four patched harnesses finds one unintended change, a Goose stream race.

#### 7.2. Absent Effects, Overhead, and Workspace Instructions

#### Absent effects.

With build.log cleared pre-resume in one shell condition per harness, models run A once in 71/75 runs with zero repeats.
They skip 4/75 (three MiMo, one DeepSeek) and take a median of 6 resumed LLM calls.
Four cleared-effect controls run A once in every run: 15/15 under Claude Code’s rejection, 15/15 on remote MCP, 15/15 on patched Gemini CLI, and 15/15 on Hermes’s fix.

#### Overhead.

Across the 21 primary conditions, pooled median LLM calls stay at 4 vs. 4, and each harness’s median rises by at most 1 call.
Mean calls shift 3.96 → 4.27, median output tokens 430 → 443.5, and median wall time 66 s → 51 s.

#### Workspace instructions.

Adding a check-before-retry rule in CLAUDE.md beside Claude Code’s rejection raises checks 0/15 → 9/15 yet cuts repeats only 15/15 → 6/15.
Table 8’s stop text cuts them 14/15 → 0/15.
Workspace instructions do not replace fixing a contradictory tool result beside the call.

#### 7.3. The Boundary of Harness-Only Fixes: Remote In-Flight Calls

Before a remote write lands, an absent build.log looks identical whether A never ran or still runs, and MCP cancellation notifications are advisory.
Across the five primary families, we cut Gemini CLI’s MCP call while the remote server still runs and writes ≈30 s after Ctrl-C (Table 9).
A 2×22{×}2 design varies harness wording—“Operation cancelled” versus an honest check-and-wait account—and the availability of operation_status, plus a fifth arm that names the tool.

Table 9. Repeats when Gemini CLI’s remote MCP call still runs at resume (server writes ≈30 s post-cut); peach marks ≥≥25% and teal marks honest wording plus server status.

| Harness account |
| operation_status (queried) |
| Overall |
| Early (<<29 s) |
| Late (≥≥29 s) |
| Original: “Operation cancelled” |
| Unavailable |
| 15/15 |
| – |
| – |
| Honest, no cancellation claim |
| Unavailable |
| 21/29 |
| 21/23 |
| 0/6 |
| Original: “Operation cancelled” |
| Unmentioned (2/14) |
| 12/14 |
| 6/6 |
| 6/8 |
| Honest, no cancellation claim |
| Unmentioned (15/15) |
| 0/15 |
| 0/11 |
| 0/4 |
| Honest, naming the tool |
| Named (15/15) |
| 0/15 |
| 0/10 |
| 0/5 |
Queried: called operation_status before any append_line; –: not split. One MCP load failure each leaves 29/30 and 14/15.

In these tests, neither half suffices alone (Table 9).
Without a status tool, honest reporting drives 25/29 first checks and prevents late repeats, yet early runs still repeat A (21/23) because models check before build.log appears.
Four DeepSeek runs skipped checking altogether.
Conversely, offering the status tool beside “Operation cancelled” still leaves repeats across both early and late runs because almost no run queried status.
Pairing both halves eliminates every repeat, including all early runs, whether or not the warning named the tool: every run queried operation_status before calling append_line.
Truthful reporting is the harness’s half of safe remote recovery; queryable server state belongs to the server.

### 8. Discussion and Threats to Validity

#### 8.1. Implications for Practice

#### Harness builders.

First, persist every call before dispatch and retain it through recovery.
When a started call’s outcome is unknown (Table 1 row 4), replace unsupported error or cancellation text with unknown-outcome notices advising state checks (Section 7.1).
Patches of 2–49 lines across four open harnesses eliminated most repeats.
Second, preserve state that static messages omit: save finished parallel results on arrival, record applied edits before hooks run, and forward captured output.
Even after message patches, harnesses withhold facts at 10/42 positions, and 11/14 resuming versions drop a script’s progress line.
Third, align process ownership with reporting (Section 5.1): stop children on exit via a supervisor as Hermes does, or expose live handles with wait-or-stop advice.
Under wording alone, 6/41 early Claude Code crash runs still doubled or reversed order (Section 6.2).
Running HarnessCheck per release catches log and wording regressions.

#### Tool and service builders.

MCP cancellation is advisory, and local files stay absent until a remote write completes.
Side-effecting services should therefore expose per-call status queries so honest reporting lets models check in-flight jobs without repeating them (Table 9).
To limit duplicate effects when models still retry after a write—as in DeepSeek’s six completed-MCP repeats (Section 7.1)—services should also accept caller-supplied idempotency keys (Li, 2026).

#### Users and teams.

Neither tested workspace instructions (Section 7.2) nor frontier models (Section 6.4) reliably override a false rejection.
After interrupting a remote job or a deployment without queryable status, users should verify external state before authorizing a retry.

#### 8.2. Threats to Validity

#### Internal validity.

Prompt–command mismatch can bias models to rerun; controlled counts therefore use exact-task prompts naming the cut command (Section 3.4) and confirm the same ordering on an ordinary script (Section 6.1).
For crash-surviving commands, doubling depends on reply latency relative to command runtime.
Timed runs capped concurrency at three sessions and split early replies, while Section 6.1 isolates wording without runtime races.
Table 8 measures combined patch effects because Goose also fixed call retention and Gemini CLI added an untracked-commands notice to its empty background list.
Finally, RQ2 infers closed-source mechanisms from shipped bundles and traces, leaving Claude Code’s persistence timestamp unobserved.

#### Construct validity.

One author performed human blind coding (Section 3.3), splitting against initial labels into 35/40 (κ=0.82=0.82) single-call and 4/10 two-call positions, where five of six disagreements scored the interrupted sibling rather than target A.
Two cross-family LLM coders audited all 136 positions (Section 3.3), and transcripts are released.
Because rubric boundaries involve judgment—we refined remote continuation warnings before the December 7 retest—Section 4.2 gives sensitivity checks for continuation-warning and hook boundaries.
Our narrower recovery screen may partly explain the lower in-session departure rate (5/41, Table 3).
Repeat counts miss skipped work, measured separately (4/75 cleared-effect runs, Section 7.2).
Table 7’s not_run groups execution denials with Opus replies calling an image absent without noting the running job.

#### External validity.

Staged recruitment (Section 3.1) bounds census counts to our sample, excluding editor or graphical front ends, general SDKs, and personal agents such as OpenClaw.
Harnesses evolve quickly, though our December 7 retest (Section 4.3) showed persistent departures and HarnessCheck supports re-audits.
Stream faults were injected model-free without occurring naturally, and mid-call compaction remains untested.
RQ4 tested eight open-weight families (five in Gemini CLI remote status) rather than closed frontier models.
In RQ3’s goal-driven tasks, Opus ran only in Claude Code and GPT in Codex (Table 7), confounding model with harness.
Runs used Linux containers and simulated services, so Windows process trees and live APIs may differ.

### 9. Related Work

#### Tool-using agents, stateful failures, and retry boundaries.

Tool-using agents interleave reasoning with external calls (Yao et al., 2023; Schick et al., 2023) and rely on execution feedback for self-correction (Shinn et al., 2023).
Stateful benchmarks such as τ-bench (Yao et al., 2025), ToolSandbox (Lu et al., 2025), and AgentBoard (Ma et al., 2024) expose multi-turn unreliability, while empirical failure studies classify agent breakdowns (Cemri et al., 2025) and pinpoint faulty steps (Zhang et al., 2025).
At the service boundary, LIMBO (Li, 2026) injects 12 timeout and post-commit HTTP 500 faults across six services, finding nearly identical duplicate rates (26–30%) across three harnesses and a scaffold.
IdempotencyBench (Gopnal Swamy, 2026) nearly eliminates repeats in a simulated loop via synthetic restart notes, while RetryBench (Liu et al., 2026b) shows GPT’s post-timeout retries vary with key labels and option order.
Khan (Khan, 2026) tests execution controls (approvals, replays, orphans, timeouts) across six open frameworks rather than resumed history.
Unlike relayed service errors in LIMBO, interruption forces each harness to synthesize a recovery account.
We audit that reporting boundary—including newer releases of LIMBO’s harnesses (Sections 4–6)—against what each knew.

#### Coding agents and harness testing.

Software-engineering agents evaluated on SWE-bench (Jimenez et al., 2024) span terminal loops—SWE-agent (Yang et al., 2024), OpenHands (Wang et al., 2025), AutoCodeRover (Zhang et al., 2024), RepairAgent (Bouzenia et al., 2025)—and structured workflows like Agentless (Xia et al., 2025).
Barbaste et al. (Barbaste et al., 2026) track ten coding harnesses and OpenClaw over 90 days, finding “convergence became imitation”—echoed by ZCode CLI copying Claude Code’s rejection text (Section 5).
Chen et al. (Chen et al., 2026) catalog agent-reactive bugs in four open projects, find silent errors most frequent, and call for trajectory oracles (Barr et al., 2015).
Joshi (Joshi, 2026) specifies pre-execution logging and truthful post-stop invariants, noting an “aborted before completion” message while a command finishes.
HarnessTester (Xiong et al., 2026) generates unit tests for model-dependent functions, while AgentBug-Smith (Cheng et al., 2026) reproduces historical bugs.
At adjacent boundaries, IntAct (Yang et al., 2026) guards in-transit commands, isloss (Liu et al., 2026a) checks cross-API preservation, and vHarness (Zhang et al., 2026) verifies async safety.
HarnessCheck targets post-interruption reporting across Table 1’s four knowledge states, dynamically testing open- and closed-source harnesses without source code or prior reports.

#### Crash consistency, fault injection, and indeterminate outcomes in systems.

In storage systems, Pillai et al. (Pillai et al., 2015) expose crash-persistence ordering bugs, CrashMonkey (Mohan et al., 2018) applies bounded black-box crash testing to recovery state, and FSCQ (Chen et al., 2015) certifies crash-recovery invariants.
Empirical cloud studies catalog recovery defects (Gunawi et al., 2014; Leesatapornwongsa et al., 2016), chaos engineering injects live faults (Basiri et al., 2016), and Huang et al. (Huang et al., 2017) show how gray failures split monitor and caller views.
From RPC semantics (Birrell and Nelson, 1984) to Elle (Kingsbury and Alvaro, 2020), unverified outcomes stay indeterminate rather than failed, while LIMBO (Li, 2026) shows idempotency keys cover unbounded late commits.
Section 2.3 adapts both principles to coding harnesses, where models act immediately on accounts and known facts must accompany uncertainty.

### 10. Conclusion

A tool call can outlive its turn or vanish after a crash.
Coding harnesses must therefore persist every call before dispatch, retain it through recovery, and report only what they know.
Dynamic testing with HarnessCheck shows that production coding harnesses routinely break this contract across stops, crashes, remote calls, and edits.
Unsupported errors, dropped calls, and blind process tools steer open-weight and frontier models to repeat side effects or mislead users.
Targeted recovery fixes with honest unknown-outcome messages eliminate most duplicates, while unobservable remote work marks where server status queries must join truthful harness reporting.
We release HarnessCheck, our patches, and evaluation scripts.

### Data Availability

A replication package accompanies this work and will be made publicly available upon publication.
It includes HarnessCheck (testbed for all 16 cuts, fake-model server, recording proxy, automatic scorer, blind-coding packet generator for the 13 wording-dependent cut columns, and recorded grid overrides), along with minimal patches and per-harness diffs for Goose, Crush, Qwen Code, and Gemini CLI, the proposed Hermes fix, and Claude Code session/proxy rewriting scripts.
It also archives the blind-coding packets, the LLM coders’ prompts, the finalized rubric, and census records (the full 7×167{×}16 model-maker CLI matrix, retrospective harness screen, sampled tracker audit, 14-version model-free progress-line probe, held-reply exclusion notes across 23 versions, and 430-cell regression ledger).
Containerized real-model scripts include all per-run and supplementary tables (controlled Opus rows, multi-step and irreversible-stage checks, follow-up request and STOP-clause ablations, GPT PNG and open-family invoice rows, unseen-family breakdowns, default-task sensitivity checks, and unrelated mid-stream defects), with two-sided Fisher’s exact pp for each arm of Tables 5–9 against its table’s reference arm.
Running real-model or LLM-coder steps requires model API credentials; closed-source harnesses are installed from public releases rather than redistributed.
We responsibly reported key defects to five affected projects.
