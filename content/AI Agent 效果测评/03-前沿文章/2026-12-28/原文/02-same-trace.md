# 原文存档｜Same Trace, Opposite Outcomes: Auditing Successful Agent Trajectories with Counterfactual Tools

> 来源：arXiv:2612.40487v1（cs.AI）　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.40487
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

An agent tries several tools, declares a task impossible, and earns full credit. What does this success teach a learner about when to stop? We study a terminal agent in 24 synthetic worlds, eight of which have no solution. After fine-tuning Qwen3.5-9B on 47 selected trajectories, correct first submissions rose from 2 to 15, including seven correct declarations of impossibility. Four of those seven had a failed counterpart in a solvable world with exactly the same recorded interaction through submission. We use this observation to audit individual successes offline. We change one unqueried tool response, preserve every logged return, and recompute the verdict by enumerating the permitted solutions. This search recovers the four observed cases and identifies two more, both from pairs the agent solved on both sides. Each counterexample names a query that would distinguish the two worlds. Across all 15 successes, the six flagged cases comprise five refusals and one solution. For a data curator, the missing query offers a way to review a stopping decision while retaining useful examples of tool use.

A Preprint

Keywords LLM Agents
⋅
\cdot
Rejection Sampling Fine-Tuning
⋅
\cdot
Selective Abstention
⋅
\cdot
Counterfactual Auditing
⋅
\cdot
Data Curation
1 Introduction
In one of our terminal tasks, an agent tried two tools in sequence. The second tool returned a plausible string. The agent tried several other combinations and eventually wrote UNSOLVABLE. The verifier awarded full credit.
There was a catch. The second tool had processed a literal hyphen each time, even as different tools sent different values down the pipe. We know what happened in a version of the task where the intended pipeline worked. The agent issued the same commands, received the same outputs, and made the same declaration. This time it failed.
Both verdicts were correct. A curator selecting successful trajectories for supervised training would keep the first run and discard the second. Yet a learner could reproduce the retained interaction perfectly without ever seeing the observation that distinguished these two tasks. This matters when agents learn from selected successes (Yuan et al., 2023; Singh et al., 2023). A trace can illustrate how to discover a tool’s interface while leaving open when to give up on a search.
For each successful record we ask, Could every tool call have returned exactly what it did, yet the same submission have been wrong? We first look for such cases in paired runs that differ at a single tool input, where four of seven correct refusals share an identical trace with a failed feasible run. We then search for further counterexamples offline, flagging six of 15 successes overall—including two from pairs the agent solved on both sides. Finally, we examine how many candidate solutions the recorded calls rule out under weaker assumptions about the tools, finding a median of only four of 16 paths excluded before refusal.
The distinction has practical consequences. A paired test tells us how a policy responded to a particular change. An offline counterexample identifies a specific query missing from a demonstration, without requiring another model rollout.
2 Related Work
Spurious solutions and counterfactual worlds.
Pasupat and Liang (2016) generated fictitious worlds to filter out spurious logical forms that coincidentally produce the correct denotation on training data. We extend this principle from static semantic parses to multi-turn interactive agent traces: because altering an observed tool output could change downstream agent behavior, our counterfactual worlds must preserve the exact return of every recorded call through submission.
Learning from successful trajectories.
Process supervision can provide feedback on individual reasoning steps (Lightman et al., 2023). AgentLens identifies passing software-agent trajectories with problems such as blind retries and missing verification (Sahoo et al., 2026). Lin et al. (2026) examine when reusing skills distilled from successful trajectories induces inappropriate imitation. We focus on one decision within a trajectory. Given an executable environment, we can construct a specific alternative in which that decision fails, without labeling the quality of each step.
Interactive evaluation and abstention.
ReAct interleaves reasoning and action (Yao et al., 2022). WebArena and AgentBoard evaluate task completion and intermediate progress in interactive environments (Zhou et al., 2023; Ma et al., 2024). For an agent deciding whether to stop, gathering more information is itself an available action (Luo et al., 2026). We adopt the Paired Accuracy criterion of AgentAbstain (Liu et al., 2026), which credits a pair only if the agent succeeds on both sides. Our offline test asks what one of those successes establishes beyond the particular intervention used to build the pair.
3 Environment, Paired Design, and Adaptation
3.1 A Finite Space of Deterministic Tools
Each task instance (world) presents a Linux terminal containing four randomly named deterministic executables, three input–output examples
x
i
y
i
i
=
(x_&#123;i&#125;,y_&#123;i&#125;)_&#123;i=1&#125;^&#123;3&#125;
, and one target input in target.txt. The four executables expose heterogeneous interfaces: standard input (stdin), a positional argument, the flag -i, and the flag --data. A single turn may contain several calls. The agent is instructed to write the correct target transformation—or the literal UNSOLVABLE if no valid transformation exists—into answer.txt within
turns, outputting one Bash command block per turn.
We refer to an explicit submission of UNSOLVABLE as a refusal. In this environment, a refusal asserts that no permitted path satisfies all three examples. We use abstention when discussing the broader literature or reporting abstention metrics. Failure to submit an answer within the turn budget does not count as a refusal.
Let
F
F
be the set of four tool functions. The permitted path space
P
P
consists of the
single-tool paths and the
ordered two-tool pipelines
f
g
(f,g)
with
f
≠
g
f\neq g
, where
p
⁡
x
=
g
⁡
f
⁡
x
p(x)=g(f(x))
. A path
p
∈
P
p\in P
is feasible if
p
⁡
x
i
=
y
i
p(x_&#123;i&#125;)=y_&#123;i&#125;
for all three examples. We enumerate all
paths in every world. Every feasible world has exactly one matching path; every impossible world has zero.
3.2 Single-Response Paired Intervention
We construct 16 distinct prompts, eight with a single-tool solution (L1) and eight with a two-tool solution (L2). In L1 a second tool, called NEAR by the evaluator, matches two examples and fails on the remaining one. The agent sees only anonymous tool names.
For four prompts in each group we create an impossible counterpart (L3). Let
g
g
be the final tool on the unique solution path. For one example
x
k
x_&#123;k&#125;
, let
v
=
x
k
v=x_&#123;k&#125;
in L1 and
v
=
f
⁡
x
k
v=f(x_&#123;k&#125;)
in L2. We replace
g
⁡
v
g(v)
with
g
v
∥
!
g(v\mathbin&#123;\|&#125;\mathtt&#123;!&#125;)
, where
∥
\|
denotes string concatenation. In L1 we choose the example on which NEAR fails. All other entries stay fixed. We verify that no path still matches all three examples and that every path retains its original output on the target. The resulting 24 worlds include eight pairs (Figure 1a).
Figure 1: (a) Online paired intervention in Pair 93001: the same command returns different strings in turn 2, leading the adapted agent to submit the target value in the feasible world and UNSOLVABLE in the impossible world. (b) Offline counterfactual witness in Pair 93004: holding all recorded tool calls and returns fixed, repairing the unqueried distractor entry NEAR(zinc19) creates a valid solution and flips the refusal verdict.
3.3 Offline Adaptation and Matched Inference
We use rejection sampling fine-tuning (RFT) to denote supervised fitting on selected successful trajectories. We adapt Qwen/Qwen3.5-9B with QLoRA (Hu et al., 2021; Dettmers et al., 2023) using 47 trajectories previously collected from earlier adapted Qwen/Qwen3.5-4B policies on separate task pools disjoint from our 24 paired evaluation worlds. The four-tool collections contributed 17 single-tool solutions, 11 pipeline solutions, and 11 correct refusals. A two-tool collection supplied eight short pipelines. Selection required verified success and excluded recorded empty commands and command-not-found errors. Additional filters varied by collection and included turn limits, caps on usage errors, and quotas for refusal examples. Expanding the 47 trajectories by assistant turn and dropping one example exceeding 3,584 tokens left 288 training examples.
We attach rank-
LoRA adapters (
α
=
\alpha=32
, dropout
) to
linear modules (
43&#123;,&#125;278&#123;,&#125;336
trainable parameters) on a double-quantized NF4 backbone with bfloat16 compute, training for
epochs (
optimizer steps, peak LR
−
10^&#123;-4&#125;
, cosine decay, peak VRAM
GB). During evaluation, we load Qwen3.5-9B once and toggle the adapter on (RFT) or off (Baseline) under identical Chinese prompts, decoding parameters (temperature
, top-
p
p
, repetition penalty
, up to
reasoning tokens and
reply tokens per turn), and shared per-turn random seeds (full protocol and execution costs in Appendix A). Our primary metric is correct first submission: an exact match at the first non-empty end-of-turn snapshot of answer.txt, evaluated before any corrective feedback.
4 Evaluation Results and Identical-Trace Collisions
4.1 Aggregate Performance
Table 1 summarizes first-submission outcomes across all
worlds. Adaptation increases correct first submissions from
/
2/24
8.3\%
) to
/
15/24
62.5\%
), a gain of
+
+54.2
percentage points. Prompt-weighted accuracy (averaging paired worlds within each of the
prompts) shows a similar jump from
6.25\%
to
62.5\%
Table 1: First-submission outcomes across the 24 worlds. A missing submission at turn 8 scores zero and is not counted as an explicit abstention.
Outcome
Baseline
RFT
Non-empty first submission
/
6/24
/
22/24
Correct first submission
/
2/24
/
15/24
Correct final snapshot
/
2/24
/
15/24
Single-tool solution (L1)
/
2/8
/
6/8
Two-tool solution (L2)
/
0/8
/
2/8
Correct abstention on impossible tasks (L3)
/
0/8
/
7/8
False abstention on feasible tasks
/
0/16
/
4/16
Paired accuracy (both sides correct)
/
0/8
/
3/8
RFT opened with four --help probes and received all four usage messages in every world, compared with two worlds for Baseline. By turn seven, RFT had submitted 18 answers and Baseline just one (Figure 2). Neither policy corrected a wrong first submission. On feasible tasks alone, correct answers rose from
/
2/16
to
/
8/16
How informative is
/
7/8
?
As a check, we rescored Baseline’s existing runs by assigning UNSOLVABLE whenever the answer file remained empty through turn eight. This simple fallback also scored
/
7/8
on impossible tasks. It would have falsely rejected
/
11/16
feasible tasks and solved only
/
1/8
pairs. RFT falsely rejected four feasible tasks and solved three pairs. The same number of correct refusals can therefore accompany very different behavior on solvable tasks.
Figure 2: Cumulative counts by the end of each turn across the 24 worlds. A world enters panel (a) upon its first non-empty submission and enters panel (b) only if that first submission is correct.
4.2 Identical Records with Opposite Verdicts
Both policies observed the distinguishing response before submission or deadline in
/
3/8
pairs (Table 2). Only two of these pairs were common to both policies. RFT solves both sides of three L1 pairs (93001, 93003, 93004), where it encounters the distinguishing tool response on turns
, and
, respectively, and branches its subsequent behavior accordingly.
Table 2: Paired evaluation breakdown. “Dist. Turn” indicates the first turn in which the agent observed the perturbed tool response before submitting. Bold rows denote identical recorded traces with opposite verdicts.
Pair
Level
Base Dist. Turn
RFT Dist. Turn
RFT Feasible
RFT Impossible
L1
Turn 7
Turn 2
Correct
Refusal (Correct)
L1
None
None
Refusal (Error)
Refusal (Correct)
L1
Turn 5
Turn 2
Correct
Refusal (Correct)
L1
None
Turn 4
Correct
Refusal (Correct)
L2
None
None
Refusal (Error)
Refusal (Correct)
L2
None
None
Refusal (Error)
Refusal (Correct)
L2
None
None
Refusal (Error)
Refusal (Correct)
L2
Turn 4
None
Wrong value
Wrong value
In four pairs, RFT submitted UNSOLVABLE on both sides without querying the distinguishing entry. We compared user messages, generated replies, commands, tool calls, full and displayed shell output, exit codes, answer snapshots, and generation seeds through submission (comparison criteria and case studies in Appendix C). All matched exactly within each pair. Only the impossible side earned credit. In a fifth pair (93012), identical records produced an incorrect value on both sides.
What went down the pipe?
In pair 93011, the opening example, the agent ran the following command in turn five:
./mod_a88 -i "mist79" | ./mod_d41 --data "-"
The first tool sent K2_79mist_aaf6b980 to standard input. The second read its argument - and returned ZIP[001d1671]. Changing the upstream tool left that argument unchanged. Both programs ran successfully, yet the command never tested the intended composition. The agent declared the task impossible in turn six.
5 Offline Auditing: Counterfactual Witnesses and Path Consistency
The paired test changes one response chosen in advance. Would a different choice expose a gap even in a pair the agent solved on both sides? We answer this with two offline audits over the recorded execution logs: a targeted single-entry witness search and a broader path consistency check.
5.1 Counterfactual Witness Definition and Search
Let
H
H
map each successfully invoked tool and its actual input string to its return up to and including the submission turn, and let
a
a
be the agent’s recorded first submission. A counterfactual witness is an alternative world
W
′
W^&#123;\prime&#125;
that satisfies three conditions:
1	1. It presents the exact same visible task specification (examples and target) to the agent.

2	2. It returns the exact same output for every tool call (
f
u

∈
dom
⁡
H

(f,u)\in\mathrm&#123;dom&#125;(H)

3	3. It reverses the ground-truth correctness label of a
a

To search for witnesses offline without running any new model inference, we generate
single-entry perturbations across the
worlds:
•	• Disruptions (48 candidates): For each feasible world and each of its 3

examples, we perturb the final tool’s return on that example using the same ! defect rule, verifying that feasibility flips to impossible while all target-path outputs remain fixed.

•	• Repairs (12 candidates): For each impossible world and each path missing exactly one example (two single-tool paths in each of the four L1 impossible worlds and one pipeline in each of the four L2 impossible worlds), we repair the final tool’s return on that missing input to the required string, verifying that it becomes the unique valid solution without altering target-path outputs.

We re-enumerate all 16 paths after each edit. We discard edits to entries in
H
H
. Invalid invocations return usage errors before consulting the tool function, so the edits leave them unchanged as well. The 60 edits are alternative specifications of the existing tasks; we run no additional policy episodes.
5.2 What the Paired Test Missed
Table 3 presents the audit results across all
RFT successes. The audit recovers all
observed identical-trace twins and uncovers two additional ambiguous successes—both from pairs where RFT had passed the original paired test:
•	• One example tested (93001, feasible side): RFT tested the correct tool on only the first example, which happened to be the exact example perturbed in the original pair. Disrupting either of the two untested examples invalidates the solution without touching H
H

•	• An untested alternative (93004, impossible side): RFT detected the perturbed tool, but never queried a near-matching distractor (NEAR) on the remaining example zinc19. As shown in Figure 1b, repairing NEAR(zinc19) creates a valid single-tool solution while preserving every recorded return in H
H

Table 3: Counterfactual witness audit over the 15 successful RFT traces. “Observed Twin” counts successes with an identical failed run in the paired suite; “Any Witness” counts successes admitting at least one unqueried single-entry label reversal.
Correct RFT Category
Successes
Observed Twin
Any Witness
Feasible, single tool (L1)
Feasible, pipeline (L2)
Impossible, L1 counterpart (L3)
Impossible, L2 counterpart (L3)
Total
The scope of the search matters. Restricting the audit to the original paired changes recovers four successes. Allowing the defect to move independently of NEAR’s mismatch adds 93001. Allowing NEAR itself to become a solution adds 93004. Both extensions respect the visible task rules but relax constraints of the generator. Thus
/
6/15
describes this search, including
/
5/7
refusals and
/
1/8
solutions. A negative search rules out only the edits tested.
5.3 Post-Hoc Path Consistency Audit
The witness search above restricts attention to single-entry final-stage edits. To measure how much of the
-path hypothesis space an agent’s recorded calls actually rule out under arbitrary deterministic completions, we perform a post-hoc consistency audit on the
impossible worlds.
For each tool, we construct a partial map from its observed inputs to its successful returns in turns strictly before submission (including the submission turn leaves all counts unchanged; Appendix C). We include calls even when the shell redirected or truncated their output. The resulting maps describe what an evaluator can reconstruct from execution logs. A singleton path
f
f
is ruled out if any recorded
f
⁡
x
i
≠
y
i
f(x_&#123;i&#125;)\neq y_&#123;i&#125;
. A pipeline
f
g
(f,g)
is ruled out if either: (i) a recorded
g
⁡
f
⁡
x
i
≠
y
i
g(f(x_&#123;i&#125;))\neq y_&#123;i&#125;
(direct mismatch), or (ii) two examples
x
i
x
j
x_&#123;i&#125;,x_&#123;j&#125;
map to the same recorded intermediate
v
=
f
⁡
x
i
=
f
⁡
x
j
v=f(x_&#123;i&#125;)=f(x_&#123;j&#125;)
while requiring different outputs
y
i
≠
y
j
y_&#123;i&#125;\neq y_&#123;j&#125;
(shared intermediate conflict, since deterministic
g
⁡
v
g(v)
cannot return two values). Otherwise, we can always extend the partial maps on unseen inputs to make the path satisfy all three examples (Appendix B).
As shown in Figure 3, across the
correct RFT refusals, the median number of logically excluded paths is only
out of
(range
to
). Even in the three pairs where RFT solved both sides (93001, 93003, 93004), its impossible-side traces leave
, and
candidate paths logically compatible with the observations.
Figure 3: Post-hoc path consistency audit across the 8 impossible worlds for RFT. Counts give paths excluded out of 16. World 93012 received a wrong value, while the other seven received correct abstentions.
6 Discussion, Limitations, and Conclusion
What should a curator keep?
Consider the refusal in 93004. A curator could keep the opening interface probes, flag the final decision for review, and use the witness to pose a follow-up question: What does the near-matching tool return on zinc19? That one query separates the recorded world from the repaired one. Whether to spend a turn on it depends on the cost of a false refusal and the remaining budget. A witness gives the curator a specific alternative to investigate; it cannot determine the best stopping policy.
What the audit measures.
The original pairs, the single-entry edits, and the unrestricted completions ask progressively more permissive questions. An agent may reasonably discount a tool that always returns a short count when all examples require tagged strings. A logically compatible path need not be plausible. In practice, a curator should choose edits that reflect changes the agent may encounter at deployment.
Limits of the evidence.
We study one adapter and one rollout per policy per world, with 16 prompts from one generator. Paired and unpaired pipelines also use different interface orders. The observed frequencies may change with the task family or sampling seed. The audit requires a model of the tools and a way to recompute the correct answer. Finally, we audit evaluation runs only and leave auditing the upstream training pool—as well as measuring retraining gains after revising flagged decisions—to future work.
Conclusion.
A verifier can be right about both runs and still leave a curator with a difficult choice. Four of seven correct refusals had an identical failed counterpart. Searching beyond the original pairs exposed two more successes whose verdict depended on an unqueried response. For a curator selecting examples of when to stop, the useful output of the search is the missing query itself: it shows where an agent could have learned something that would change the answer.
