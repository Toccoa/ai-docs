# 原文存档｜ASSAY: Testing Harness Edits Where the Agent Fails

> 来源：arXiv 2612.17171　｜　日期：2026-12-10（arXiv 提交）
> 作者：Yang Meng、Jiachun Li、Qizheng Zhang、Zhenya Liu、Zhuokai Zhao、Yuxin Chen（芝加哥大学 / MIT / 斯坦福大学）
> 原文链接：https://arxiv.org/abs/2612.17171
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照；参考文献与附录已截去。

---

## Abstract

Automatic harness evolution improves LLM agents by editing the prompts, tools, memory, and control logic around a frozen model. Each round uses failed trajectories to guide edits and tests whether those edits help, but trajectory outcomes serve neither step well. An outcome does not say where the run went wrong, since it arrives only at the end of the episode; nor does a pass say the edit helped, since a rerun may succeed with the original harness or along a path where the edit never activates. We introduce Assay, which treats each candidate edit as a hypothesis about
what would happen if the harness intervened at a particular execution state.
Assay organizes trajectories into a prefix tree to identify states
where successful and failed runs diverge. It then branches from the same state
and conducts paired counterfactual runs with and without the edit. Finally, a sequential test repeats these paired runs on held-out states unseen during
proposal generation and keeps the edit only if it still helps. Across WebShop,
ScienceWorld, AppWorld, and GAIA2 with Qwen3.8-27B and DeepSeek V4.1-Flash, Assay achieves the highest test score among the evolution methods in all eight
settings we evaluate, on average 5.6 points above the strongest baseline under the same rollout budget.

#### Keywords:
LLM agents, harness evolution, sequential experimentation, paired evaluation, self-evolving agents

††affiliationnotice: Equal contribution† advising

## 1 Introduction

Figure 1: Two problems with evolving a harness from trajectory outcomes (Qwen3.8-27B).
(1) Where does the agent fail? Twelve runs of one WebShop task: the failing runs part from the passing ones
at step 3 but are labelled failed only at step 15. (2) Did the edit help where it acts? A re-run can pass
along a path the edit never reaches (top), and re-running the unchanged H0H_{0} flips outcomes both ways (bottom).
Details in Section B.1.

Automatic harness evolution improves an LLM agent without touching its model: a proposer reads the agent’s
trajectories, edits the harness (the instructions, tools, memory and control logic around the frozen
model (Yao et al., 2023; Shinn et al., 2023; Wang et al., 2024; Yang et al., 2024)), evaluates the candidates, and keeps
the best for the next
round (Lee et al., 2026; Lin et al., 2026a; Zhang et al., 2026c; Wang et al., 2026a; Agrawal et al., 2026; Zhang et al., 2026e; Liu et al., 2026; Wang et al., 2026c; Xia et al., 2026).
Since the harness decides much of what a frozen model can do (Sclar et al., 2024; Yang et al., 2026a),
this line of work has grown quickly. Besides how to write a modification, each round makes two decisions from
execution evidence: where the current harness should be changed, and whether a candidate change should
be kept. Existing methods make both from trajectory outcomes: which trajectories failed, and whether the score went up.

Recent work has improved both decisions. Some work makes failures more useful to the proposer, through
failure-conditioned recovery (Ji et al., 2026), selection of representative evidence (Liu et al., 2026),
execution-grounded attribution (Wang et al., 2026c; Chen et al., 2026; Zhang et al., 2026d), and
clustering of failures before repair (Zhang et al., 2026b).
Other work strengthens the admission decision, with held-out confirmation (Zhu et al., 2026; Wang et al., 2026b),
regression (Zhang et al., 2026f; Xia et al., 2026) or recoverability (Sah et al., 2026) constraints,
uncertainty-aware promotion (Qian et al., 2026), and verifier-based acceptance (Xu et al., 2026).
These methods change which evidence the proposer sees and how strict the threshold is, but not the evidence itself:
both decisions still rest on trajectory outcomes.

Trajectory outcomes are inadequate evidence for either decision (Figure 1). First, a trajectory outcome
does not tell where the agent fails. Execution is
stochastic (Bjarnason et al., 2026; Miller, 2024; Madaan et al., 2024) and trajectories are noisy and
incomplete (Cemri et al., 2025; Chen et al., 2026), yet most methods run each task only once and read each failed run on its
own (Agrawal et al., 2026; Zhang et al., 2026e; Yang et al., 2026b; Liu et al., 2026; Wang et al., 2026c): in
Figure 1(1) the unchanged harness passes one WebShop task in 9 of 12 runs, and on ScienceWorld and
AppWorld 44–47% of failed trajectories fall on tasks that the same harness passes in another run. The outcome is also
delayed: the failing runs part from the passing ones at step 3 but are labelled failed only at the step limit, 12
steps later. Second, a trajectory outcome does not tell whether a change helps where it acts. Under stochastic
execution, a re-run can take a different path, never reach the state the change was written for, and still pass,
and the pass is credited to the change (Figure 1(2), top). In Figure 1(2), bottom, simply re-running the unchanged harness turns
24–29% of failing tasks into passes and 18–21% of passing tasks into failures, so selecting by score can select the
candidate whose noise was most favorable (Smith & Winkler, 2006). Neither line of work states what a candidate
claims, where it acts and what it changes there, and so neither tests it where it acts.

We argue that each candidate should be treated as a hypothesis: at a specific execution state, a specific
change raises the chance that the trajectory succeeds. Testing it requires a location, the state at which passing and failing runs
of the same harness part, and a controlled comparison there, in which parent and candidate act from the same
state and differ only in the change. Assay instantiates this view in three stages (Figure 2).
Locate: it runs each task multiple times per round, merges the runs into a prefix tree, and ranks failures by the state
at which passing and failing runs part. Test: it replays the logged prefix to that state and continues once
with the change and once without, so a pass reached along another path is not credited to the change.
Admit: candidates that win locally are inherited only after a sequential test on states the proposer never
saw.

Across WebShop, ScienceWorld, AppWorld and GAIA2, with two models (Qwen3.8-27B and DeepSeek
V4.1-Flash), Assay returns the best harness among the evolution methods in all eight benchmark–executor settings, on average 5.6 points above
the strongest evolution baseline at the same rollout budget (Table 1), while replaying the shared prefix cuts
the tokens per on/off pair by 35–52%.

#### Contributions.

- 1.

We identify two failure modes of evolving a harness from trajectory outcomes, which reveal neither where passing
and failing runs part nor whether a change helps where it acts (Figure 1), and we recast each candidate as a
hypothesis that must be located at a state and tested there.

- 2.

We propose Assay, which locates failures at the states where passing and failing runs of a task part,
using a prefix tree over multiple runs, and tests each candidate by paired on/off continuations from the state
where it activates, first in-sample and then sequentially on unseen states.

- 3.

On four benchmarks with two models, Assay outperforms harness-evolution baselines within the
same rollout budget; ablations and an audit against reference effects further support its main design
choices.

## 2 Related Work

Figure 2: One round of Assay. (1) Locate: runs of the current harness are merged into a
prefix tree; the state where failing runs part from passing ones (under the lens) becomes the case for a candidate
edit. (2) Test: the edit is screened offline on the logged runs, then run with and without it from the
same replayed state. (3) Admit: surviving edits are tested the same way on unseen tasks in batches, and
inherited only when the evidence is clear.

#### Locating failures.

Harness evolvers turn failures into reflections or rules (Shinn et al., 2023; Zhao et al., 2024), or cluster and
rank failed trajectories before proposing a
change (Liu et al., 2026; Wang et al., 2026c; Chen et al., 2026), often with a failure
taxonomy (Cemri et al., 2025). Failure-attribution methods look for the step that decided an agent’s outcome, in
annotated or replayed trajectories (Zhang et al., 2025; Zhang et al., 2026a). Debugging tools have long compared
passing and failing program runs: delta debugging isolates the state where the two runs
diverge (Zeller, 2002), and statistical fault localization ranks the conditions that hold more often in
failing runs (Jones & Harrold, 2005; Liblit et al., 2005). Harness evolvers usually read each failed run on its own,
so they cannot tell a reproducible failure from an unlucky one, nor the step at which it was decided. We compare the
passing and failing runs of the same task and locate the state where they part.

#### Testing from intermediate states.

Restarting from a saved state is a common way to estimate what follows it, both for
exploration (Ecoffet et al., 2021) and for the value of a reasoning
prefix (Luo et al., 2024; Kazemnejad et al., 2025). Some harness evolvers also verify a change by execution: they
replay failures and perturb steps (Wang et al., 2026c), run the original and the edited skill
downstream (Shen et al., 2026), or reset to a shared state to try each action
family (Zhou et al., 2026). These checks compare whole runs after a replayed failure or on a downstream task,
not continuations from each state where the edit first acts.
We use restarts to test an edit: from each state where it acts, we run one continuation with the edit and one
without, so a pass reached along another path is not credited to it.

#### Admitting under noise.

Agent scores vary from run to run (Bjarnason et al., 2026; Miller, 2024), so keeping the candidate with
the best search score favors lucky ones (Smith & Winkler, 2006; Wang et al., 2026b). Lin et al. (2026b)
find that the ability to improve a harness is nearly flat across model tiers, which puts the burden on the procedure
rather than on the proposer. Harness evolvers guard admission with bootstrap support over repeated
runs (Qian et al., 2026), a noise floor from the unchanged harness (Xia et al., 2026), racing against the
parent (Liu et al., 2026), per-task regression bounds (Zhang et al., 2026f) or counterfactual
protocols (Zhu et al., 2026). Statistics offers related tools for
racing (Maron & Moore, 1994; Birattari et al., 2002; López-Ibáñez et al., 2016), sequential
testing (Wald, 1945; Johari et al., 2022; Howard et al., 2021; Lee & Liu, 2008) and holdout
reuse (Dwork et al., 2015; Blum & Hardt, 2015). These checks ask whether a gain is real, not whether it comes from
where the candidate acts: a re-run can pass along a path the change never touched. We admit a candidate by a
sequential test on its paired effects at held-out states the proposer never saw.

## 3 Method: Hypothesis-Driven Harness Evolution

Figure 3: Locating failures across tasks. The runs of each task are merged into a prefix tree; a node
shows how many runs through it pass and is shaded by its priority (Equation 3). Each ringed state, where
passing and failing runs part, gives a case, ranked across tasks by priority (red tag).

Assay (Figure 2) runs harness evolution as a sequence of experiments. Each round locates the states
where passing and failing runs of a task part (Section 3.2), tests each candidate by paired
continuations from the state where it activates (Section 3.3), and admits the candidates that win
locally only after a sequential test on unseen states (Section 3.4).

### 3.1 Problem Setup

A frozen executor interacts with an environment through a harness HH: the agent loop of the starting harness H0H_{0}
plus the edits admitted so far. Running the agent once on a task, a rollout,
produces a trajectory: the sequence of its observations and actions, which ends in success or failure. Each edit
is an intervention δ=(c,a) with a trigger cc and an action aa. The trigger reads the executed prefix of a
trajectory; the action changes what the agent sees or does next, for example by adding a note, blocking an action or
rewriting an observation. Evolution admits edits one round at a time, producing H0→H1→⋯H_{0} H_{1}
Evolution uses two task sets: the discovery tasks (in-sample), whose trajectories are the only ones the proposer ever
sees, and the validation tasks (held-out), used only for admission. The proposer is the executor model itself, so
no gain comes from a stronger model’s knowledge. The proposer prompt and pseudocode are in Appendix A.

#### Candidates as hypotheses.

Let ss denote an execution state, that is, the executed prefix of a
trajectory, and Y∈{0,1}Y the trajectory’s outcome. For a harness HH and a candidate edit δ the effect of δ
at ss is

|
| Δδ(s)=Pr[Y=1∣s,Hδ]−Pr[Y=1∣s,H], s, s,
|
| (1)

where both terms continue the trajectory from ss: one with δ added to HH, one without. This effect matters
only where the trigger activates. Let FδF_{ be the distribution of the state at which δ first activates,
taken over the trajectories of HH in which it activates at all. A candidate is the hypothesis that δ raises the
chance of success on average over these states,

|
| Δ¯δ=𝔼s∼Fδ​[Δδ​(s)]>0, F_{
|
| (2)

together with the mechanism mm that the proposer gives for it. The hypothesis does not claim that δ
helps at every state: it may hurt at some, and a single observed regression does not refute it. What is tested is
the average net gain. The mechanism mm guides proposal and screening but is not itself tested: a positive
estimate shows that δ raises the chance of success where it acts, not that it does so through mm.

### 3.2 Locate: Where Passing and Failing Runs Part

For each discovery task (Figure 2, panel 1), we merge the trajectories of the current harness across all
seeds into a prefix tree. Each node is an executed prefix, represented by an action and the first 200 characters
of its observation. If wvw_{v} passing and lvl_{v} failing trajectories go through node vv, the node carries the
posterior pv∼Beta⁡(1+wv,1+lv)p_{v} on success from that state, with mean μv and standard deviation
σv The posterior distinguishes a state that consistently fails from one whose outcome varies or that is rarely
visited.

We rank nodes by how much failure they hold and how uncertain they remain:

|
| priority⁡(v)=gv2hv+λ+κ​σv,λ=0.25,κ=0.5. 
|
| (3)

with gv=μv−1g_{v}= and hv=μv​(1−μv)h_{v}= The first term, the Newton gain of gradient
boosting (Friedman, 2001; Chen & Guestrin, 2016), is large where failure is frequent and consistent; the second
keeps uncertain nodes in view.

Figure 4: One on/off pair (WebShop). Both
continuations start from the same replayed state (first column). With the rule off, the agent
pages on until the step limit (second column); with the rule on, its first action is rewritten to open the top hit,
and it buys the target item (last column).

A case pairs a failing trajectory with the passing trajectory of the same task that shares the longest prefix
with it. The node where the two runs part is the state the case’s hypothesis will be about, and the case takes
that node’s priority; a failing trajectory with no passing run to compare against keeps half its priority.
Figure 3 illustrates the ranking. The proposer receives the top 20 cases by priority (at most two per
task), plus one case for every task that passes under one seed and fails under another. The proposer first writes a diagnosis and then at most
two edits. Each edit must compile and, when replayed offline, must activate on the failing trajectory
but not on its closest passing run; violations are returned to the proposer for up to two revisions. Because
triggers may read only the executed prefix, an edit cannot use information the agent does not have at that
step. The output is a set of candidates {(δi,mi,ℰi)} each paired with the case ℰi that
motivated it.

### 3.3 Test: An Intervention at the State

Table 1: Test results of the harness each method returns; best result per column in bold, second best underlined.

|
| WebShop
| ScienceWorld
| AppWorld
| GAIA2

|
| Success (%) ↑
| Score (0–100) ↑
| Success (%) ↑
| Success (%) ↑

| Method
| 27B
| V4.1-Flash
| 27B
| V4.1-Flash
| 27B
| V4.1-Flash
| 27B
| V4.1-Flash

| H0H_{0} (starting harness)
| 15.5
| 39.0
| 74.1
| 81.2
| 14.0
| 40.3
| 45.9
| 52.8

| Hand-written reference
| 16.8
| 24.5
| 41.6
| 21.7
| 57.3
| 82.1
| 45.6
| 55.0

| GEPA (Agrawal et al., 2026)
| 41.0
| 53.5
| 82.7
| 82.6
| 65.8
| 69.0
| 43.4
| 57.5

| SkillOpt (Yang et al., 2026b)
| 45.1
| 50.1
| 85.2
| 89.3
| 68.2
| 78.0
| 49.7
| 53.1

| Meta-Harness (Lee et al., 2026)
| 51.5
| 50.8
| 81.0
| 85.4
| 60.1
| 69.6
| 43.4
| 53.1

| Best-of-N
| 45.3
| 45.6
| 82.5
| 86.3
| 56.3
| 75.3
| 45.9
| 54.7

| Assay (ours)
| 60.0
| 58.6
| 89.2
| 92.4
| 78.6
| 83.1
| 54.5
| 62.3

Offline Screen Before any new execution (Figure 2, panel 2), we replay each
candidate’s trigger over the logged in-sample trajectories to see where it
would act (this requires no model calls). We rank candidates by two
criteria: how consistently they activate on failing rather than passing
runs of the same task, and how many failing trajectories they reach while
sparing passing ones. We drop near-duplicates and advance about eight
candidates per round (see Section A.4 for the formulas and quotas).

The screen checks whether a candidate acts where its hypothesis suggests
it should. The intuition is that an edit can change an outcome only where
it acts. If a candidate activates on a failing run but leaves a passing
run of the same task untouched, it targets a difference between the two
runs even though both face the same task difficulty. A candidate that
reaches many failures and few passes has more failures it could turn into
passes and fewer successes it could disrupt.

Paired ON/OFF Test Whether a candidate helps where it acts is tested by intervention, which estimates
Equation 1 directly at sampled states. A candidate can change a trajectory only from the step kk at which its
trigger first activates. We therefore re-create the state ss at step kk by replaying the logged prefix, and run
two continuations from it: one with
δ and one without. The pair gives D=Yon−Yoff∈{−1,0,+1}D=Y^{ which we call a
rescue, a regression or no change; Figure 4 shows a rescue. This design has two
benefits. First, the two arms share the path up to ss and differ only in δ so a pass reached along a path
on which δ never acts cannot be credited to it; re-running the whole task has exactly this confound
(Figure 1). Second, because the prefix is replayed rather than executed, a pair costs only its two
continuations. Candidates that act from the first step are tested as paired whole trajectories on the same tasks.

Each candidate that passes the screen is tested at up to 20 of its activation states in the in-sample trajectories,
with two pairs per state; a candidate whose mean effect is not positive after 10 states is stopped. At each tested
state s∈𝒮s we place an independent Beta posterior psap^{a}_{s} on the success rate of each arm
a∈{on,off}a The test reports

|
| Ploc=Pr[1|𝒮|∑s∈𝒮(pson−psoff)>0],P_{
|
| (4)

the posterior probability that the average effect over the tested states is positive. It also reports a¯
the observed difference in success rate between the two arms (Equation 7). a¯ is the point estimate of Δ¯δ and measures how large the effect is; PlocP_{ measures how
certain its sign is. A candidate proceeds to admission if Ploc≥0.9P_{ 0.9, a¯>0 and it has at least four states.
Section A.4 gives both statistics in full.

### 3.4 Admit: A Sequential Test on Unseen States

A candidate that passes the local test has shown that it works on in-sample states, but not that its effect holds
elsewhere. Admission therefore tests Equation 2 again, this time on the held-out tasks
(Figure 2, panel 3); at most three candidates per round enter it, in order of PlocP_{ Its held-out states are
found offline by replaying its trigger over the logged held-out trajectories of HtH_{t}: one per task where the
trigger first activates, and each is tested with one on/off pair. With n10n_{10} rescues and n01n_{01} regressions among nn pairs,

|
| Padm=Pr[π10>π01],P_{
|
| (5)

the posterior probability that the average net gain on held-out states is positive. Unlike the local test, the gate runs one pair per state to spread its budget over more
unseen states. With one pair, each arm’s per-state posterior is dominated by its prior, so the gate instead places a
Dirichlet posterior on each pair’s joint outcome: as in McNemar’s test (McNemar, 1947), whether the effect is
positive then depends only on the rescues and regressions (Section A.4). A candidate is admitted if Padm≥0.9P_{ 0.9,
a¯=(n10−n01)/n>0 and n≥4n 4.

How much evidence a decision needs varies by candidate: a large effect, helpful or harmful, is clear after a few
states, while a small one needs many. Rather than test every candidate on a fixed number of states, we therefore
check the admission rule after every batch of five, against a plan of 20, and stop once the predictive probability
that the rest of the plan would change the decision falls below 1% (Lee & Liu, 2008). A candidate still
undecided at the plan may be extended, up to 120 states (Section A.4). This is a Bayesian decision rule and does not control a frequentist error rate; Section 4.3 measures its errors against reference effects.

Every candidate that passes is admitted, Ht+1=Ht∪{δ}H_{t+1}=H_{t} if none passes, Ht+1=HtH_{t+1}=H_{t}. Edits admitted
in the same round are tested separately against HtH_{t}; their joint effect is reflected only in the next round, which
builds its tree from fresh trajectories of Ht+1H_{t+1}.

## 4 Experimental Evaluation

Figure 5: The decisions of an evolution run (WebShop, Qwen3.8-27B).

### 4.1 Experimental Setup

Benchmarks and models. We evaluate on four interactive agent benchmarks: web shopping by search and clicks (WebShop (Yao et al., 2022)), simulated science experiments by text
commands (ScienceWorld (Wang et al., 2022)), app tasks solved by writing API code
(AppWorld (Trivedi et al., 2024)) and multi-app assistant scenarios by tool calls (GAIA2 (Froger et al., 2025)).
The executors are Qwen3.8-27B and DeepSeek V4.1-Flash, both frozen. Each benchmark has a discovery and a validation
set, which are all a search method may use, and a test set that no method sees during search (400, 224, 168 and
160 tasks). We report the success rate on WebShop, AppWorld and GAIA2 (decided by the benchmark’s judge on GAIA2) and
the mean score (0–100) on ScienceWorld. Set sizes, step limits, output limits and sampling temperatures are in
Appendix B.

Protocol. Within a benchmark all methods start from the same harness H0H_{0}, a plain observe–act loop,
use the executor model as their proposer, and search under the same budget of executor rollouts (2,000;
1,400 on GAIA2), to which every executed rollout is charged; the constants of Assay are in Table 4. A method returns the harness it holds when the
budget is spent or its next round would exceed it; that harness is evaluated twice on the test set, and we report the mean.

Baselines. We compare against methods that differ in what they may edit and how they use execution
experience. GEPA (Agrawal et al., 2026) evolves the instruction prompt from minibatches of trajectories, keeping a
Pareto front of candidates; SkillOpt (Yang et al., 2026b) evolves a skill document from scored rollouts,
accepting an edit only if it improves a selection set; Meta-Harness (Lee et al., 2026) rewrites the whole
harness source from the code, scores and trajectories of all previous candidates.
Best-of-N uses our proposer to write NN independent single edits and returns the one that scores best on the
discovery tasks. We also report H0H_{0}
and a hand-written reference, the published agent of each benchmark. Details are in Appendices B and B.2.

### 4.2 Main Results

Table 1 reports the test result of the harness each method returns. Under the same rollout budget, Assay
returns the best harness among the evolution methods in all eight benchmark–executor cells, ahead of the strongest
baseline in each cell by 3.1 to 10.4 points (5.6 on average), and it spends fewer rollouts than every baseline in
seven of the eight settings (Section 4.4). No baseline is consistently the strongest: SkillOpt is the
strongest baseline on ScienceWorld and AppWorld, GEPA or Meta-Harness on WebShop, and SkillOpt or GEPA on GAIA2.
Best-of-N, which draws single edits from our proposer on the same cases but does not test them, trails Assay by
6.1 to 22.3 points (10.7 on average): the proposer alone does not account for the gain. The gains over H0H_{0} are
largest on WebShop and AppWorld (+19.6+19.6 to +64.6+64.6 points), where H0H_{0} is weakest; they are smaller on
ScienceWorld (+11.2+11.2 and +15.1+15.1), where H0H_{0} already scores 74 and 81, and on GAIA2 (+8.6+8.6 and +9.5+9.5), where no
baseline gains more than 4.7 points over H0H_{0}. The hand-written reference, run as published under our frozen runner
(Section B.2), is below Assay in every cell.

### 4.3 Analysis and Ablation

We examine the two decisions of each round, where to change the harness and whether to keep a change.
Table 2 groups the ablation variants by the decision they change. Each replaces one stage of Assay,
keeps everything else including the proposer.

Figure 6: Held-out estimates against test effects. The 42 WebShop candidates that passed the local test;
y-axis: each candidate’s paired effect on the 400 test goals. Bars: 95% intervals; grey: within 4 points of zero.

Table 2: Ablation with Qwen3.8-27B. Each variant changes one stage of Assay and runs one round; in parentheses,
the relative change against Assay.

WebShop
ScienceWorld

Success (%) ↑
Score (0–100) ↑

H0H_{0}
15.5
74.1

Assay
60.0
89.2

Where to change

w/o tree, random failures
47.0 (−-21.7%)
80.2 (−-10.1%)

w/o tree, single run
15.3 (−-74.5%)
75.4 (−-15.5%)

Whether to keep

whole trajectories, no replay
50.1 (−-16.5%)
82.3 (−-7.7%)

score before vs. after
53.4 (−-11.0%)
84.2 (−-5.6%)

fixed-size held-out test
57.0 (−-5.0%)
85.1 (−-4.6%)

Figure 7: Where the evaluation budget is saved, per benchmark (WS / SW / AW / G2).
(a) Proposals per round and candidates tested. (b) Executor tokens per on/off pair with the prefix
replayed, relative to running from step 0. (c) Variance of the effect estimate, relative to a whole-trajectory
comparison. (d) Held-out states per sequential decision; dashed: fixed tests.

Table 3: Executor rollouts spent in search, 27B / V4.1-Flash.

Method
WebShop
ScienceWorld
AppWorld
GAIA2

GEPA
1,860 / 1,920
1,993 / 1,970
1,965 / 1,950
1,343 / 1,361

SkillOpt
2,000 / 1,920
1,926 / 1,935
1,994 / 1,994
1,395 / 1,400

Meta-Harness
1,952 / 1,950
1,590 / 1,950
1,930 / 1,932
1,386 / 1,388

Best-of-N
1,592 / 1,952
1,352 / 1,712
1,752 / 1,932
1,236 / 1,311

Assay (ours)
1,250 / 1,330
1,477 / 1,682
1,651 / 1,262
1,207 / 1,232

Where to change. We compare two variants with Assay. The first removes the tree: the proposer receives
failed trajectories sampled at random instead of the ranked cases, and each task is run several times as before. It
still writes candidates that pass the tests, but only two are admitted, and success on WebShop falls from 60.0% to
47.0%. The second also runs each task once: one of 53 candidates survives the screen, none reaches the held-out test,
and the harness stays at the level of H0H_{0} (15.3%). The tree ranks a state by how consistently runs through it
fail (Figure 3): a task that mostly passes, such as task C, ranks low, and one whose runs fail through the same
state, such as task B, ranks high. Random sampling draws failures from both kinds of task alike, including failures that a
rerun of the same task would not repeat, and these leave the proposer little to fix. Repeated runs and the
ranking of cases are what make the proposer’s candidates testable.

Whether to keep. We compare three variants that keep the tree, the proposer and the screen and change only
how candidates are tested. The first runs both tests on whole trajectories from step 0, paired by task, instead of
from the replayed state: it admits three weaker edits, and success reaches 50.1%. The second replaces the held-out
test by the change in whole-trajectory score before and after the edit and reaches 53.4%. The third keeps both tests
but decides admission after a fixed 20 states, which spends more held-out rollouts per decision and cannot extend a
test that is still undecided. It reaches 57.0%.

Effect of controlled comparison. Testing an edit where it acts keeps far more of the edits that help than
comparing outcomes. Figure 6 shows this, decision by decision, for the second variant: each of the 42 WebShop
candidates that reached the held-out test is plotted against its paired effect on the 400 test goals. At the same
number of rollouts, the held-out test admits 27 of the 31 edits with a significant positive effect. Comparing
whole-trajectory success before and after the edit admits only 12 (rings), all with effects above 20 points. An edit
acts in only some trajectories, and the others add noise that hides smaller effects. The cost is precision: the held-out test also admits 6 of
the 11 edits without effect, though none of the 42 has a significant negative effect. End to end, admitting by
outcomes reaches 53.4% against 60.0% (Table 2).

Case study. We follow the first edit admitted in Figure 5: on a task asking
for a men’s dress shirt in bright aqua blue, both runs of H0H_{0} fail. In the one the proposer sees, the target is the
first search result, but the agent clicks “next >>” and pages on until the step limit. Since no run of the task
passes, its states rank high, and the run becomes a case. From it, the proposer writes a rewrite: when the agent is
about to leave a results page without opening any product, the harness opens a listed product instead and tells the
agent to check its options and price. Tested from the states where it acts, the edit turns failures into passes, in-sample and on held-out states, and is admitted (Figure 4 shows a pair for an edit of the same
kind). Added to H0H_{0}, it raises test success from 15.5% to 44.5%. A later edit of another kind, a note shown at every
step once the agent has searched several times without buying, raises test success from 46.0% to 53.8%
(Figure 5).

### 4.4 Cost and Efficiency

Search cost. Table 3 counts the executor rollouts spent in search, the test evaluation excluded.
All methods share the budget (2,000 rollouts; 1,400 on GAIA2; charging rules in Appendix B). Assay
spends fewer rollouts than every baseline in seven of the eight settings. Tokens spent in search are in Table 6.

Where the cost is saved. Four mechanisms keep the cost low (Figure 7; range over
benchmarks). (1) The offline screen, which replays triggers over the logs, removes
85–88% of the valid proposals before any rollout is spent. (2) Prefix replay, which executes only the
continuation, saves 35–52% of the executor tokens per on/off pair, more the later the edit activates.
(3) Pairing, which starts both arms where the edit activates, removes the noise of the trajectories it never
touches: the variance of the effect estimate falls to 0.07–0.54 of a whole-trajectory comparison.
(4) Sequential admission stops early on clear candidates and extends undecided ones; against a fixed 20-state test
it uses fewer states and admits more edits that help.

## 5 Conclusion and Limitations

#### Conclusion.

Each round of harness evolution decides where to change the harness and whether to keep a change, yet trajectory
outcomes answer neither. Assay treats each candidate as a hypothesis: it locates the state at which passing and
failing runs part, using a prefix tree over multiple runs, and tests the candidate by paired on/off continuations
from the states where it acts, first in-sample and then sequentially on unseen states.

#### Limitations.

Assay tests candidates but does not make them better: when no proposal captures what
an expert would write, a reliable test can only reject. It is also less suited to environments that cannot be
restored from a logged prefix.

## Acknowledgements

We gratefully acknowledge the support of the U.S. National Science Foundation via grants IIS-2332475, IIS-2543755, ITE-2607613, and
the NSF Simons AI-Institute for the Sky (SkAI) via grants NSF AST-2421845 and Simons
Foundation MPS-AI00010513.
