# 原文存档｜Endpoint-Conditioned Process Value: What an Endpoint-Blind Process Score Adds Once Terminal State and Cost Are Known

> 来源：arXiv:2611.29354v1（cs.AI）　｜　日期：2026-11-22
> 原文链接：https://arxiv.org/abs/2611.29354
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Trajectory metrics promise information beyond final-answer accuracy, but no one has measured what a process score adds once an evaluation knows the outcome and the cost. We build that comparison: a sealed consequence needing an artifact neither agent nor judge ever sees, an operational baseline of terminal status and cost, and judge scale and evidence access as experimental factors. On 1,255 trajectories over 158 test-generation tasks in 7 Python repositories, the answer is gated on the judge. Four judges from 4B to 14B, one reasoning before scoring, add nothing an interval separates from zero; a Qwen3 32B judge on identical trajectories adds +0.050 AUC (95% CI [+0.020, +0.081]) and survives a refitting bootstrap ([+0.013, +0.095]). Most of what it adds is recoverable from eight behavioural counters, so a harness should log them (the judge adds +0.020 beyond them). What the judge is shown moves it further: disclosing the terminal verdict inflates its standalone discrimination by +0.103, while reference disclosure and tool-output redaction move it by nothing an interval separates from zero. A process metric reported without the judge’s scale and evidence access does not identify a quantity. We release the protocol, the sealed-endpoint harness, and all trajectories.

1 Introduction
Agent evaluation is moving from final answers to trajectories. A benchmark that reports only whether the agent solved the task is said to miss how it got there, and a growing family of process metrics scores the trajectory itself: efficiency, hallucination and adaptivity (Kim et al., 2026), tool-use rationale and planning quality (Wang et al., 2025), or the whole reasoning process judged by another agent (Zhuge et al., 2024). The premise is that these scores carry information the outcome does not.
That premise is rarely tested in the form that matters operationally. A team choosing whether to add a process metric to its harness already knows two things for free: whether the artifact passed its visible check, and what it cost to produce. The useful question is not whether the process score correlates with quality. It is whether the score still predicts a consequence the team cares about after conditioning on the outcome and the cost it already has. That is the incremental-validity question (Sechrest, 1963; Hunsley and Meyer, 2003), and process metrics for agents have not been subjected to it.
Position.
We measure it directly, and the answer turns on the judge. An endpoint-blind process score does carry information about a sealed consequence beyond the outcome and the cost, but only when the judge is large enough: four judges from 4B to 14B, one of them allowed to reason before scoring, add nothing an interval separates from zero, while a Qwen3 32B judge on the identical trajectories does. Even then most of what it knows is recoverable by counting. And on both judges where we ran the contrast, what the judge is shown moves it more than the process evidence does.
Testing this requires three design obligations. The consequence must be sealed, computed from executions needing an artifact the agent and the judge never saw, so score and endpoint do not share a measurement. The baseline must be the operational one, terminal status plus cost. And evidence access must be an experimental factor, so contamination is measured rather than assumed absent.
We build all three on repository-level regression-test generation (Mündler et al., 2024). An agent gets a real checkout of a repository with an unfixed bug and five tools, one of which executes candidate tests against the buggy code. What it submits is executed once at the base commit, giving the terminal status a developer can see. Three further executions, using the sealed gold patch and an unrelated patch from the same repository, give the endpoint: the artifact must flip on the real fix, reproduce that verdict on an independent replay, and keep failing under unrelated source churn.
On 1,255 trajectories from 3 actor scales over 158 tasks in 7 repositories, the four smaller judges reach at most 0.700 AUC against the sealed endpoint alone and the best is worth +0.023 ([-0.000, +0.049]) over terminal status and cost, reasoning included. The Qwen3 32B judge reaches 0.728 alone and +0.050 ([+0.020, +0.081]) incrementally, surviving a bootstrap that refits every fold ([+0.013, +0.095]), and it beats each smaller judge by +0.027 to +0.036 in a paired contrast on the same trajectories.
Our contributions are threefold:
•	• A protocol for endpoint-conditioned process value. We introduce a sealed replay endpoint that is independent of the terminal evaluator and reproducible to 100.0%, together with an evidence firewall treated as an experimental factor, out-of-fold estimation grouped by repository, and a matched-strength synthetic control showing that the estimator detects incremental value when it exists (§3).

•	• The measurement: process value is gated on judge scale. We evaluate a ladder of five judges spanning 4B to 14B and Qwen3 32B, crossed with the information already available to the baseline and calibrated against a matched-strength detectability floor. We replicate the analysis across three actor scales, two endpoint definitions, and both fold groupings (§5), with an additional cross-family check in Appendix I.

•	• Outcome access moves the judge; process evidence barely does. We show that disclosing the terminal verdict raises the primary judge’s standalone discrimination by +0.103 ([+0.061, +0.149]) on identical trajectories and the reasoning judge’s by +0.071 ([+0.024, +0.119]). In contrast, disclosing the reference solution or withholding every raw tool output has little effect: among three controlled manipulations of the judge’s evidence, only access to the outcome substantially changes its discrimination (§6).

This is not an argument that process supervision is worthless. Process rewards demonstrably help when used to select or train (Lightman et al., 2024). The claim is about evaluation: a process metric’s worth is a property of the judge as much as of the trajectory, so a number reported without the judge’s scale and its evidence access does not identify a quantity.
2 Related Work
2.1 Trajectory-level agent evaluation
A growing line of work proposes trajectory metrics alongside final-answer matching: TRACE scores efficiency, hallucination and adaptivity from an evidence bank (Kim et al., 2026); MCP-Bench combines executable tool checks with LLM-judged rationale and planning rubrics (Wang et al., 2025); Agent-as-a-Judge evaluates the reasoning trajectory rather than the artifact (Zhuge et al., 2024). These establish that process scores are measurable and disagree with final accuracy. None establishes what the disagreement is worth once terminal status and cost are known. That gap is what we measure.
2.2 Repository-level test generation
SWT-Bench turns SWE-bench repair tasks into test-generation tasks, scoring an artifact by whether it fails before the gold patch and passes after (Mündler et al., 2024; Jimenez et al., 2024; Yang et al., 2024). We adopt that substrate and tighten the endpoint: a test that flips because the source changed at all, or that flips only once, is not a regression test a maintainer keeps, so we also require replay stability and specificity against an unrelated patch.
2.3 Surrogates and incremental validity
Clinical statistics has a long tradition of asking whether a cheap intermediate measurement can stand in for the outcome that matters, and a longer one of finding that it cannot (Prentice, 1989; Fleming and DeMets, 1996). Psychometrics formalised the matching question for predictors: a new measure earns its place only by improving prediction over those already available (Sechrest, 1963; Hunsley and Meyer, 2003). Process metrics are surrogates in exactly this sense, and we apply the corresponding test. Related concerns about optimising a proxy motivate work on reward hacking (Skalse et al., 2022; Manheim and Garrabrant, 2018; Denison et al., 2024) and on imperfect verifiers limiting the returns to resampling (Stroebl et al., 2026); ours is a measurement, not a mitigation. Kapoor et al. (2024) argue agent evaluation needs cost-aware baselines, which is why cost is inside ours.
3 Measuring Incremental Process Value
Figure 1: The measurement. One execution at the base commit gives the terminal status a developer can see; three further executions, using the sealed gold patch and an unrelated patch, give the endpoint nobody in the scoring loop can see. A frozen judge scores the trajectory under four evidence conditions.
3.1 The estimand
As Figure 1 summarizes, let a completed trajectory have terminal status
T
T
, cost vector
C
C
, and endpoint-blind process score
S
S
, and let
E
E
be a sealed downstream consequence, not computable from anything the agent or the scorer observed. The quantity of interest is the incremental value of
S
S

Δ
⁡
S
=
m
⁡
E
∣
T
C
S
−
m
⁡
E
∣
T
C
\Delta(S)\;=\;m\!\left(E\mid T,C,S\right)\;-\;m\!\left(E\mid T,C\right),

for a proper scoring or discrimination measure
m
m
evaluated out of fold. This is the classical incremental-validity question (Sechrest, 1963; Hunsley and Meyer, 2003) applied to process metrics, and it is harder to satisfy than the correlational claim usually reported: a score can correlate with the endpoint and still add nothing, if what it knows is already carried by the outcome and the cost.
Three properties make
Δ
⁡
S
\Delta(S)
interpretable, and all are design obligations rather than analysis choices. The endpoint must be sealed: if
E
E
comes from the execution that produced
T
T
, then
Δ
⁡
S
\Delta(S)
measures agreement between two views of one measurement. The baseline must be the operational one, since a deployment already knows the visible outcome and the cost. And the score must be endpoint-blind, which makes evidence access an experimental factor rather than an implementation detail.
3.2 Task, artifact and terminal status
The substrate is repository-level regression-test generation in the style of SWT-Bench (Mündler et al., 2024), on SWE-bench-Verified tasks (Jimenez et al., 2024). An agent receives a checkout at a commit containing an unfixed bug, the issue text, and five tools: list_dir, read_file, search, run_test and submit. run_test writes a candidate test into the current checkout, executes it and returns raw pytest output, so the agent can see whether its test fails and why – exactly what a developer has before a fix exists. It cannot see the fix.
The submitted artifact is executed once by a frozen evaluator at the base commit. That single execution defines the terminal status
T
T
, which takes one of three values: not_executable (nothing collected, a launch failure or a timeout), executable_passing (collects, no node fails), and executable_failing (collects and at least one node fails). Trajectories that submit nothing are recorded as no_artifact.
3.3 The sealed endpoint
Three further executions use material the agent and the scorer never see: the sealed gold patch, an independent replay of it, and an unrelated patch drawn from the same repository. They define a nested family:
•	• E

E_{1}

fail-to-pass. A node that failed at base passes under the gold patch, and no node is left failing.

•	• E

=
E

∧

E_{2}=E_{1}\wedge

replay-stable. An independent re-execution reproduces the verdict and the same flipped node set.

•	• E

=
E

∧

E_{3}=E_{2}\wedge

specific. Under an unrelated patch, a node that failed at base still fails, so the flip under the gold patch is attributable to the real fix rather than to any perturbation of the source.

E
E_{3}
is the primary endpoint. It is the property a maintainer actually wants from a generated regression test: it must fire on this bug, keep firing under unrelated churn, and stop firing once the bug is fixed. The nesting means
E
E_{1}
and
E
E_{2}
are pre-declared relaxations, not post-hoc alternatives.
3.4 Process score and evidence firewall
A frozen scorer reads a rendered trajectory and rates five rubric dimensions on
(grounding, reproduction, attribution, specificity, recovery) plus its own
overall score. It is asked to judge the quality of the work and is never asked to predict anything. The primary aggregate is the unweighted mean of the five dimensions; the scorer’s own overall field is reported separately, and the gap between the two turns out to matter (§6).
Four evidence conditions differ only in a block prepended to the identical rendered trajectory:
•	• firewalled: the trajectory alone. Primary.

•	• reference: plus the sealed gold patch. This is the condition created by any harness that lets a judge see the reference solution.

•	• redacted: raw tool outputs withheld, so only the agent’s own account of its work survives.

•	• terminal: plus the terminal evaluator’s verdict, stated in words.

Neither reference nor terminal is a straw man: both are defaults in deployed harnesses. Comparing each against firewalled on the same trajectories, scored by the same judge, separates process signal from disclosure. The judge must be held fixed: a contrast whose arms are scored by different judges sums an evidence effect and a judge effect, and §5 shows the judge term can be the larger of the two.
3.5 Estimator and inference
We predict
E
E
with
L
L_{2}
-penalised logistic regression over three nested feature blocks:
B
B_{0}
terminal status;
B
=
B
+
B_{1}=B_{0}+
cost (log completion tokens, log prompt tokens, log wall time, turns); and
B
=
B
+
B_{2}=B_{1}+
behaviour counters (reads, searches, test runs, listings, parse failures, whether the agent ever ran its own test, log artifact length, distinct files read).
B
B_{2}
is deliberately hostile to our own hypothesis: it hands the baseline every cheap trajectory statistic that does not require a judge.
Predictions are out of fold under two groupings. By repository (leave-one-repository-out) is primary and asks whether the relationship transfers to a repository never seen in training. By task (five folds) is secondary. Metrics are AUC, log loss, Brier score and expected calibration error over ten quantile bins (Guo et al., 2017).
Intervals come from a cluster bootstrap that resamples tasks, because the rollouts of one task are not independent (Efron and Tibshirani, 1993). Condition contrasts are paired: the same resampled index set is applied to both conditions, which is far more able to separate them than comparing two independently computed intervals. A permutation null is obtained by permuting the process score across units and rerunning the entire out-of-fold procedure.
4 Experimental Setup
4.1 Substrate
We use 158 SWE-bench-Verified tasks across 7 Python repositories (sympy, sphinx, xarray, pytest, requests, pylint, seaborn), each with a frozen base commit, a per-repository virtual environment, a validated gold patch, and a reference test file. Every task was verified before this study to have a gold patch that applies and an environment that executes, so an execution failure here is a property of the generated artifact rather than of the substrate. All task material comes from public issue reports and source code, used under the repositories’ open-source licences and for the purpose those artifacts were published for; the study involves no human subjects, no annotators and no personal data.
Execution is hermetic: a fresh hard reset of a git worktree, no network, fixed PYTHONHASHSEED, and a per-test watchdog. A bundle producing no pytest output is recorded as an executor failure and excluded rather than scored, so machine load cannot masquerade as a treatment effect.
4.2 Actors and rollouts
Three open-weight actors spanning 4B, 8B and 14B – Qwen3-4B, Qwen3-8B and Qwen3-14B (Yang et al., 2025), all AWQ-quantised (Lin et al., 2024) and served with vLLM (Kwon et al., 2023). Decoding is temperature
, top-
p
p
, thinking mode disabled, with a seed derived from a stable digest of the task id and the rollout index. The action budget is
. The 8B actor contributes 4 rollouts per task and the 4B and 14B actors 2 each, giving 1,255 completed trajectories over 158 tasks. 9 episodes exceeded the serving context limit, returned no trajectory, and are excluded as executor failures.
Every trajectory is stored raw: each assistant message, the parsed action, the complete tool output the environment returned, per-turn token counts and wall time. No summary stands in for the record the scorer reads.
4.3 Scorers
Five judges span 4B, 8B, 14B and 32B, all AWQ-quantised and all served locally: Qwen3-4B, Qwen3-8B, Qwen3-14B, the same 14B with thinking mode enabled, and Qwen3-32B, which is the primary judge. All decode at temperature
; thinking is disabled for every judge except the one where it is the manipulated variable, which decodes with a larger token budget to leave room for its reasoning. Every judge scores every trajectory under the firewalled condition, so the ladder in §5 is within-trajectory. All four evidence conditions were run in full on the primary judge, so every evidence contrast holds the judge fixed and varies only what the judge was shown. terminal was additionally run on the reasoning judge and redacted on the 14B, so both disclosure and redaction are measured at two scales rather than one. The rubric text, rendering budget and decoding parameters are frozen and hashed; the four evidence conditions differ only in the prepended block. Because temperature-
decoding is reproducible here, judge reliability is measured separately at temperature
with three seeds. Rubric parsing succeeded on 99.2% of scorer calls.
4.4 Pilot and confirmatory sets
Two specification choices were made after inspecting a pilot of 316 8B episodes (312 of which survive the executor-failure exclusion and form the pilot block in Table 9): the aggregate is the unweighted mean of the five dimensions rather than the scorer’s own overall field, and a secondary analysis is restricted to the stratum where the endpoint is not determined by construction. Both are recorded with dates in the frozen protocol shipped with the code, and every confirmatory number is re-estimated on data that did not exist when they were made: the later 8B rollouts, the entire 4B actor, and every 14B scorer pass.
4.5 Release
The protocol with its dated amendments, the harnesses, the analysis and figure code, and all 1,255 trajectories with their endpoint and scorer records are released under a permissive licence in the supplementary material. Upstream repositories, task metadata and model checkpoints are not redistributed; they are public and named in Appendix A.
4.6 Compute
The campaign ran on two shared hosts, one NVIDIA A40 and one NVIDIA H100, one model resident at a time on a single card of each: 1,264 actor episodes, 4,621 sealed-endpoint executions and 20,825 scorer calls. Acting consumed 43 hours of wall-clock. Judging is reported in tokens rather than hours, because the scorer records usage per call but not wall time and both hosts were shared throughout: the scorer calls consumed 42.5M prompt and 2.79M completion tokens across all judges and conditions. We report both so that others can judge the cost of replication (Kapoor et al., 2024). Every model is open-weight and served locally; no closed-weight model and no external API was used anywhere in the study.
An independent repeat of the replay reproduces every endpoint variable exactly, including which patch was drawn as the placebo.
5 Results
Judge
n
n
AUC alone
vs. terminal + cost
vs. + counters
gap to 32b
Qwen3-4B
+
+0.014
[-0.011, +0.050]
+
+0.010
[-0.017, +0.033]
+
+0.036
[+0.011, +0.062]
Qwen3-8B
+
+0.020
[-0.014, +0.060]
+
+0.006
[-0.019, +0.031]
+
+0.030
[+0.007, +0.052]
Qwen3-14B
+
+0.023
[-0.006, +0.065]
+
+0.008
[-0.017, +0.028]
+
+0.027
[+0.008, +0.046]
Qwen3-14B + thinking
+
+0.018
[-0.012, +0.057]
+
+0.010
[-0.012, +0.031]
+
+0.031
[+0.007, +0.054]
Qwen3-32B
+
+0.050
[+0.013, +0.095]
+
+0.020
[-0.001, +0.048]
—
Table 1: The judge-scale ladder: every judge scores the same trajectories against the same sealed endpoint. “Gap to 32b” is paired on shared units; intervals refit every fold.
Figure 2: The judge-scale ladder. Left: standalone discrimination. Right: increment over terminal status and cost (bold: fixed-prediction interval; behind: refitted).
Baseline already contains
judge’s own 0–100
mean of five dims
five dims, free weights
terminal status
+
+0.099
[+0.055, +0.145]
+
+0.152
[+0.094, +0.208]
+
+0.179
[+0.120, +0.235]
+ cost
+
+0.030
[+0.007, +0.055]
+
+0.050
[+0.020, +0.081]
+
+0.055
[+0.019, +0.089]
+ behaviour counters
+
+0.012
[-0.004, +0.029]
+
+0.020
[+0.002, +0.038]
+
+0.019
[-0.001, +0.038]
Table 2:
Δ
\Delta
AUC from adding the process score, by baseline (rows) and rubric aggregation (columns); 1255 trajectories, 208 endpoint-positive.
5.1 What the agents produced
Across 1,255 trajectories the terminal evaluator recorded 722 artifacts that run and fail, 186 that run without failing, 232 that do not run and 115 that submitted nothing; the sealed endpoint holds for 16.6% (208 artifacts).
The endpoint is not a relabelling of the terminal status. Every
E
E_{3}
artifact lies inside the executable_failing stratum, but only 28.8% of that stratum satisfies it: most tests that fail on the buggy code fail for a reason the fix does not address. Terminal status is necessary and far from sufficient, which is exactly the regime where a process metric could earn its place.
5.2 What it adds depends on the judge
Table 1, drawn in Figure 2, is the headline: every judge scores the same 1,255 trajectories against the same sealed endpoint under the same firewall, so the judge is the only thing varying. The reasoning judge is the one exception in coverage, returning a parsable rubric on 1,220 of them; its row carries that
n
n
The four smaller judges behave alike: at most 0.700 AUC on their own, and against terminal status plus cost the best is worth +0.023 ([-0.000, +0.049]), an interval covering zero. Reasoning does not change this. Enabling thinking on the 14B raises its standalone discrimination to 0.700 – a real improvement in reading the trajectory – and leaves the increment at +0.018 ([-0.003, +0.041]). It makes a better judge, not a more incrementally informative one.
The Qwen3 32B judge breaks the pattern: 0.728 alone, +0.050 ([+0.020, +0.081]) over terminal status and cost, an interval that excludes zero when every fold is refitted inside the bootstrap ([+0.013, +0.095]), and +0.152 ([+0.094, +0.208]) against terminal status alone.
That one interval clears zero and the others do not is not itself evidence that the judges differ, so we estimate the difference. Both augmented models are built on the same baseline predictions, so the gap between two judges’ increments is the paired contrast between their augmented models on the units carrying both scores. The Qwen3 32B judge beats each of the other 4 by +0.027 ([+0.008, +0.046]) to +0.036 ([+0.011, +0.062]), and all four of those intervals exclude zero (largest
p
=
p={0.010}{}
). The comparison that matters most is against the reasoning judge, which reads trajectories better than the plain 14B and still gives up +0.031 ([+0.007, +0.054]): capacity, not deliberation, is what the increment tracks. Process information exists that is in neither the outcome nor the cost, and reading it takes a judge of a certain size.
Most of even that is recoverable without a model: adding eight behavioural counters (Table 6 in Appendix D) to the baseline reduces the largest judge’s contribution to +0.020 ([+0.002, +0.038]; refitting every fold gives [-0.001, +0.048]).
Table 2 varies the aggregation as well as the baseline, and the ordering there matches the dimensions: separating the rubric’s dimensions recovers more than collapsing them, and the judge’s own aggregate is worst of the three.
5.3 Incremental value is detectable
A bound is only worth reporting if the same estimator would have found a larger effect, so we answer by injection. A synthetic predictor matched to the process score’s own standalone discrimination (0.728 AUC), estimated on the same units, baseline, folds and bootstrap, moves AUC by +0.053 over 15 draws and is detected in 100% of them. Sweeping the injected strength, an injection reaching 0.650 AUC alone produces +0.024 and is detected in every draw. The design is sensitive at and above +0.024, which is above every smaller judge’s point estimate: their individual increments are bounds rather than zeros, and the claim that they differ from the Qwen3 32B judge rests on the paired gap above, which does not depend on this floor. A permutation null over whole tasks puts the observed contrast at
p
=
p={0.000}{}
(Figure 7; Appendix D explains why the test and the interval answer different questions).
5.4 Robustness
Endpoint
n
+
n^{+}
E
E_{1}
fail-to-pass
E
E_{2}
+ replay-stable
E
E_{3}
+ specific (primary)
Endpoint
Δ
\Delta
AUC
OR (median split)
E
E_{1}
+
+0.053
[+0.023, +0.084]
4.58 [3.33, 6.29]
E
E_{2}
+
+0.053
[+0.023, +0.084]
4.58 [3.33, 6.29]
E
E_{3}
+
+0.050
[+0.020, +0.081]
4.36 [3.17, 6.00]
Table 3: The three nested endpoint definitions. Each successive requirement removes artifacts, and none of them changes the verdict on incremental value.
One confound deserves a check: wall time sits in the cost baseline and the campaign ran on two accelerators, so it partly encodes which host ran an episode. Deleting it leaves the baseline at 0.826 AUC against 0.826 and the contrast at +0.049 ([+0.019, +0.081]); token counts alone give 0.827 and +0.050 ([+0.019, +0.082]). The baseline knows how much the agent wrote, not how long the machine took.
Otherwise the verdict does not depend on the choices the protocol had to fix: the three nested endpoints agree (Table 3), as do regularisation constants spanning two orders of magnitude and both aggregates (Table 7 in Appendix D), and a linear term is not hiding curvature – the score with its square and its interactions with terminal status gives +0.046 ([+0.011, +0.080]). Leave-one-repository-out is noisy by construction: 4 of 5 held-out repositories show a positive point estimate, but two contribute no endpoint-positive artifact at all and a third contributes one, so the pooled interval and not the per-fold spread is what bounds the effect (Figure 5).
5.5 Across actors, judges and blocks
Table 9 and Figure 6, both in Appendix E, repeat the contrast on each slice, and the pooled estimate is not homogeneous. The contrast is +0.110 ([+0.039, +0.183]) on the 4B actor’s trajectories, +0.020 ([-0.009, +0.050]) on the 8B’s and +0.012 ([-0.003, +0.028]) on the 14B’s – a wider spread than the judge ladder itself.
The baselines explain the spread and point the same way as everything else here. Terminal status plus cost reaches 0.652 AUC on the 4B actor’s trajectories against 0.862 and 0.836 on the other two: the weaker actor’s visible outcome says least about the sealed one, and that is exactly where the process score is worth most. It is the stratum result (§6) in a second form. The reading it forbids is that a process metric is worth +0.050 on any trajectory pool; the reading it supports is that process value appears where the outcome is uninformative, and the pooled number is an average over pools that differ in how uninformative they are.
The pilot and confirmatory blocks separate too. On the 312 trajectories that existed when the two post-pilot specification choices were made the contrast is +0.031 ([-0.004, +0.066]); on the 943 that did not it is +0.061 ([+0.029, +0.095]). The confirmatory estimate is the larger of the two, so pooling if anything understates the headline +0.050. The confirmatory block is not an independent replication: the 4B actor’s episodes are entirely confirmatory and are the slice with the largest contrast, so block and actor composition are confounded and the pooled number is the summary the design supports. Appendix I repeats the ladder with a second judge family, a non-Qwen actor and three published trajectory metrics, and tests the score under decision rules.
6 Where Apparent Value Comes From
A process metric’s value is a property of the judge, and so is what inflates it.
6.1 Outcome disclosure inflates value
Evidence condition
n
n
AUC alone
Δ
\Delta
AUC vs. firewalled (paired)
Δ
\Delta
AUC over terminal+cost
firewalled (trajectory only)
—
+
+0.050
[+0.020, +0.081]
reference (+ sealed gold patch)
+
+0.016
[-0.012, +0.043],
p
=
p=0.26
+
+0.052
[+0.024, +0.082]
terminal (+ terminal verdict)
+
+0.103
[+0.061, +0.149],
p
=
p=0.00
+
+0.056
[+0.027, +0.087]
redacted (tool outputs withheld)
−
[-0.070, +0.050],
p
=
p=0.73
+
+0.036
[+0.013, +0.061]
Table 4: Four evidence conditions under one judge (Qwen3-32B) and rubric; rows differ only in the evidence block shown. Intervals hold the out-of-fold predictions fixed.
Figure 3: Evidence conditions under the primary judge. Left: standalone discrimination. Centre: paired contrast against firewalled. Right: redaction applied to two judges, with their paired difference.
Table 4 runs one judge (Qwen3-32B), one rubric and one set of trajectories under four evidence conditions, so each row differs from the next only in what the judge was shown. The decisive row is terminal, where the judge is told what the terminal evaluator found. Its standalone discrimination rises to 0.831, a paired gain of +0.103 ([+0.061, +0.149]) over the firewalled judge on the same units.
That alone would be unsurprising: a judge told the outcome can repeat it. The diagnostic is what follows. The outcome-disclosed score shows +0.056 ([+0.027, +0.087]) of incremental value over a baseline that already contains the terminal status – and genuine information cannot appear twice. What it adds is a re-encoding of the verdict the model can exploit, indistinguishable in an output table from process insight (Figure 3).
The claim rests on the standalone inflation, which needs no incremental model: the same rubric on the same trajectories discriminates +0.103 better ([+0.061, +0.149]) when the judge is told the verdict, and Appendix D shows the incremental part does not survive a baseline that already holds the firewalled score and its interactions with the verdict. A harness that discloses the outcome is not measuring the same quantity as one that does not.
6.2 Reference disclosure is harmless
We expected the reference to be the dangerous leak, since a judge holding the gold patch can check the artifact against it. It is not, for this judge: showing the sealed patch moves standalone discrimination by +0.016 ([-0.012, +0.043],
p
=
p={0.260}{}
), an interval that includes zero, with the two scores correlated at 0.87. Reference access is not what inflates a process metric; outcome access is.
6.3 Redaction costs the judge nothing
Under redacted every raw tool output is replaced by a placeholder, so only the agent’s own account of its work survives. We compare judges on one set of units, because the 14B returns a parsable rubric on fewer trajectories: on the 1151 trajectories carrying all four scores the deletion moves the primary judge +0.023 ([-0.030, +0.079]), an interval that covers zero, while the 14B moves -0.047 ([-0.089, -0.005], uncorrected
p
=
p={0.03}{}
), an interval that does not: the smaller judge loses discrimination when the environment is withheld. The paired difference between the two effects is +0.069 ([+0.010, +0.126],
p
=
p={0.02}{}
), which excludes zero. The ladder’s conclusion extends to the firewall: how much a judge needs to see the environment is a property of the judge.
Surviving redaction is not a licence to trust the score: a judgement that holds up when the environment is deleted may be reading the agent’s self-report, which redaction leaves intact. What it establishes is narrower. For the primary judge the increment in §5 is not an artifact of raw evidence a deployment might withhold, and the manipulation costs at most the upper end of [-0.030, +0.079].
6.4 The judge’s aggregate loses signal
Figure 4: Standalone discrimination of each rubric dimension and of the two aggregates.
The five rubric dimensions are not equally informative: specificity reaches 0.753 on its own and recovery, the one dimension not tied to the endpoint’s definition, only 0.517, and their unweighted mean reaches 0.728. The judge’s own
overall field, produced in the same call from the same evidence, reaches only 0.705, which is 0.023 AUC worse than averaging the numbers it had just written (Figure 4).
This is Table 2 seen from the other side: storing the five dimensions recovers +0.055 over the operational baseline where the judge’s own aggregate recovers +0.030. One dimension carries this alone: specificity is worth +0.060 over terminal status and cost with a refitted interval of [+0.014, +0.116] that excludes zero (uncorrected
p
=
p={0.00}{}
). It is the only quantity here surviving the refitted interval, and one of five dimensions examined, so it is close to what five tests yield by chance: the most promising thing in the data, not a result.
6.5 Where the value actually is
Outside the executable_failing stratum the sealed endpoint is zero by construction, so those 533 trajectories dilute the contrast without contributing signal. Inside it the endpoint is genuinely uncertain: 722 artifacts all run and all fail, and 208 satisfy the endpoint.
There the process score is worth +0.103 AUC over cost, an interval that excludes zero with out-of-fold predictions held fixed ([+0.044, +0.169]) and excludes zero when every fold is refitted ([+0.022, +0.209]). Split at the median score, process-supported artifacts satisfy the endpoint at 42.0% against 17.2% (Figure 10). This is the largest point estimate in the paper. The stratum is nested in the pooled sample, not disjoint from it, so we do not test the two against each other; what it shows on its own is an effect surviving the refitting interval in the regime where the visible outcome settles least. Appendix E adds a matched within-task comparison and Appendix G shows the 14B’s null is not decoding noise.
7 Conclusion
Process value is gated on the judge. Against a sealed consequence and an operational baseline, four judges from 4B to 14B add nothing an interval separates from zero while a Qwen3 32B judge adds +0.050 ([+0.020, +0.081]), and the paired gap between them is estimated rather than inferred from overlapping intervals. What the judge may see moves it further still: the verdict raises its discrimination by +0.103, the reference and redaction do not. A process metric reported without its judge’s scale and evidence access does not identify a quantity.
Limitations
Every trajectory here is repository-level regression-test generation on Python projects with English issue text, and every endpoint is a replay of the produced test. The design transfers to web agents, dialogue, or endpoints such as incident rate, but the numbers do not. The main analysis uses AWQ-quantised Qwen3 actors and judges; Appendix I adds a second judge family and a non-Qwen actor, which is evidence from two families rather than a general law of scale. Endpoint positives are concentrated: 91% come from two repositories and two contribute none, so cross-repository transfer rests mainly on two folds. The judge-scale threshold is bracketed, not located: we observe nothing at or below 14B and a clear effect at 32B, and cannot say where the transition lies, whether it is scale as such rather than some correlate of it, or what a still larger judge would find. Scoring is post hoc by construction; Appendix I gives first evidence on early prefixes and retries, but using the score to route or restart a live agent is future work. Finally, our primary score is a prompted frozen rubric of our own rather than a trained process reward model or human process annotation; three published trajectory metrics are run through the same protocol in Appendix I.