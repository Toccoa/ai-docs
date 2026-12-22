# 原文存档｜MARGENT: Measuring the Marginal Value of Delegation in Agentic Systems

> 来源：arXiv 2612.33775　｜　日期：2026-12-21
> 原文链接：https://arxiv.org/abs/2612.33775
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Agentic systems increasingly rely on specialized agents to improve reasoning,
but each additional interaction consumes computation and may leave an answer
unchanged or even corrupt a correct one. Existing systems often follow fixed
interaction patterns or select calls using query features and model confidence.
These signals do not directly establish whether another agent can improve the
candidate answer already under consideration. This raises a fundamental
question: When is additional intelligence worth it?
We introduce MARGENT, a trainable framework for a manager that must either
commit to its current answer or delegate to a sub-agent. By comparing
commitment and delegation from the same manager-generated state, MARGENT measures the marginal value of a call and distills shortest successful
branches into supervision for useful delegation and timely stopping.
Re-collecting these branches after manager updates extends the same principle
to recursive self-improvement. Across four reasoning benchmarks, the best
single-call oracle captures 91.7% of the measured multi-call oracle gain
on average. Trained managers improve their own pre-delegation accuracy by
17.1 percentage points with 0.53 sub-agent calls per question. On development
data, roughly one selected call matches three forced calls on MMLU-Pro and
outperforms them on AQuA-RAT. Iterative experiments further examine how
refreshing supervision adapts delegation to a changing manager.
These results support allocating additional computation according to its
marginal value at the current reasoning state, with both useful calls and
timely commitment learned from measured outcomes.

### 1 Introduction

Agentic systems coordinate specialized components to improve reasoning
(Wu et al., 2024; Hong et al., 2024; Du et al., 2024).
Each delegation, however, consumes computation and can introduce errors:
a sub-agent may repeat existing work, supply misleading evidence, or
overturn a correct answer (Cemri et al., 2025; Eo et al., 2025).

Figure 1: MARGENT measures, distills, and applies the value of delegation.
Top left: commitment and sub-agent calls branch from the same
manager state; after each call, the manager updates its candidate.
Bottom left: the shortest successful path supplies a training
trajectory, including immediate commitment when the candidate is already
correct. The commit-to-rescue ratio controls the training mixture.
Right: the learned manager chooses whether to commit or delegate to
an unused sub-agent, with at most three calls. Gold answers are used for
branch selection during collection, not at inference.

Many systems follow fixed interaction patterns. Selective methods adapt
teams, prune communication, route queries, or gate interactions using
confidence (Liu et al., 2024; Zhang et al., 2025; Yue et al., 2025; Eo et al., 2025).
Yet these signals do not establish whether a call will improve the answer
already under consideration. A low-confidence answer may be beyond the
available sub-agents, while a confident answer may contain a repairable
error. This raises a fundamental question: When is additional
intelligence worth it?

We study this question through a manager that either commits to its current
candidate or delegates to a sub-agent, revises the candidate, and decides
again. We introduce MARGENT to measure delegation value by comparing commitment
and delegation branches from the same question, history, and candidate
(Figure 1). Their correctness reveals whether a call
repairs, preserves, or damages the answer. Gold labels score branches during
collection and are never available to the deployed manager.

Turning these measurements into supervision requires distinguishing useful
calls from unnecessary ones. Terminal correctness alone cannot do so when
both commitment and delegation succeed. MARGENT selects a shortest
successful path: a correct candidate supplies a direct-commit target;
an incorrect candidate supplies a shortest measured rescue when one exists.
Only the manager is fine-tuned, learning both delegation and stopping while
the sub-agents remain frozen. As an updated manager may need different
assistance, we extend this procedure to recursive self-improvement by
re-collecting branches and refreshing the same supervision.

Across MedQA, MMLU-Pro, GPQA, and AQuA-RAT, the best single-call oracle
captures 91.7% of the measured multi-call gain on average. Trained managers
improve their own pre-delegation accuracy by 17.1 percentage points with
0.53 calls per question on collection-disjoint evaluations. Behavioral and iterative analyses examine how candidate information, stopping
supervision, and refreshed trajectories shape this accuracy–cost trade-off.

Our contributions are:

• 
A paired intervention procedure that measures the marginal value of
delegation relative to commitment from the same candidate state.

• 
A trainable delegate-or-commit framework that distills shortest
successful trajectories and refreshes them as the manager changes.

• 
Empirical evidence on short-path value and learned answer repair,
with analyses of candidate information, call selection, and stopping.

### 2 Related work

#### Selective collaboration.

Debate and role-based workflows organize interactions among language-model
agents (Du et al., 2024; Hong et al., 2024; Chan et al., 2024).
DyLAN adapts team composition, AgentPrune removes redundant communication,
and MasRouter selects collaboration modes and model configurations
(Liu et al., 2024; Zhang et al., 2025; Yue et al., 2025).
Debate Only When Necessary gates interaction using confidence
(Eo et al., 2025). These methods reduce indiscriminate collaboration;
MARGENT targets the supervision signal for deciding whether a particular
call improves an existing candidate answer.

#### Routing and deferral.

Learning to defer selects whether to predict or rely on experts
(Mozannar and Sontag, 2020; Verma et al., 2023); model cascades and LLM routing
balance response quality and cost (Chen et al., 2024; Ong et al., 2025). AgentRouter learns task-aware agent
weights from a graph linking queries, entities, and agents, then aggregates
agent outputs (Zhang et al., 2026). ACE-Router learns
history-aware tool and agent selection from synthesized trajectories
(Yao et al., 2026). We measure the change in correctness between commitment and delegation
from a shared candidate-conditioned state. Sub-agents return intermediate signals, and
the manager retains responsibility for the final answer.

#### Learning and diagnosing interaction.

MALT, MAPoRL, and AgentFlow train components or planners using outcome
feedback (Motwani et al., 2025; Park et al., 2025; Li et al., 2026).
Coordination introduces additional error pathways (Cemri et al., 2025);
AgentAsk uses selective clarification at message handoffs
(Lin et al., 2026), and broader delegation work studies
capability, cost, and monitoring (Tomašev et al., 2026).
MARGENT instead learns when to delegate or commit within a fixed
sub-agent pool, connecting agent selection to answer revision and stopping.

#### Success-filtered self-training.

STaR learns from generated reasoning that reaches correct answers
(Zelikman et al., 2022); ReSTEM alternates generation,
success filtering, and fine-tuning (Singh et al., 2024).
MARGENT uses paired delegate-or-commit branches and shortest-success
selection, including zero-call targets, to supervise calling and stopping
through SFT. Re-collection updates these targets as the manager changes.

### 3 Measuring and learning delegation value

MARGENT has two stages. First, it evaluates commitment and each
available delegation from the same manager-generated reasoning state, measuring
whether a sub-agent changes the correctness of the current candidate answer.
Second, it selects a shortest successful trajectory among the measured branches and distills it
into supervision for learning a delegate-or-commit policy. This design
separates measuring the benefit of delegation from learning when
to delegate (Figure 1).

#### 3.1 Delegate-or-commit interface

For a question xx, let the state at turn tt be
st=(x,ht,y^t,Ut)s\_{t}=(x,h\_{t},{y}\_{t},U\_{t}), containing the interaction history hth\_{t}, the
manager’s current candidate answer y^t{y}\_{t}, and the set UtU\_{t} of
sub-agents already used. The manager policy πθ_ chooses

| ut∈𝒰⁡(st)={commit}∪{delegate​(a):a∈𝒜∖Ut},u\_{t}U(s\_{t})=\{ {commit}\}\{ {delegate}(a):aA U\_{t}\}, |
| (1) |
where 𝒜A is the set of available sub-agents. A commitment terminates
the trajectory and submits y^t{y}\_{t} as the final answer. A delegation adds
the selected sub-agent’s output to hth\_{t}, after which the manager revises its
candidate answer and chooses again.

The interface permits any finite collection of sub-agents. In our experimental
instantiation,
𝒜={Extractor,Reasoner,Verifier}A=\{ {Extractor},{Reasoner},{Verifier}\}.
The Extractor identifies decision-relevant facts and their polarity, the
Reasoner decomposes the problem and identifies missing reasoning steps, and the
Verifier audits the current candidate answer. The sub-agents are frozen and
return structured decision signals rather than a choice label or final answer;
the manager retains control of both answer revision and final commitment.
Each sub-agent can be called at most once, so a trajectory in our setting
contains at most three delegations.

The Extractor and Reasoner receive the question, choices, and optional context.
The Verifier additionally receives the current candidate’s choice key, enabling an audit
of a specific hypothesis. Appendix F gives the core
instructions. The following paired interventions provide the training signal
for deciding when these roles are useful.

#### 3.2 Interventional marginal-value measurement

Let
C⁡(st,commit)∈{0,1}C(s\_{t},{commit})\{0,1\} indicate whether committing the current
candidate answer is correct. For a one-step delegation probe, we force the
manager to delegate to sub-agent aa, expose its response to the manager, and
then force the manager to revise and commit without another delegation. Denote
the correctness of this branch by
C​(st,delegate​(a))C(s\_{t},{delegate}(a)). The marginal value of delegating to aa at
state sts\_{t} is

| Δ⁡(st,a)=C⁡(st,delegate​(a))−C⁡(st,commit)∈{−1,0,+1}.(s\_{t},a)=C(s\_{t},{delegate}(a))-C(s\_{t},{commit})\{-1,0,+1\}. |
| (2) |
A value of +1+1 is a rescue (correction), 00 means that the delegation does not
change correctness, and −1-1 is a corruption. Thus, marginal value is
specific to both the current reasoning state and the selected sub-agent, rather
than being determined by the query or sub-agent identity alone. The quantity
measures the effect of the complete delegation operation—calling the
sub-agent, revising the candidate answer, and committing—under the fixed
revision protocol; it is not an intrinsic measure of sub-agent capability.

For each training question, the manager first uses greedy decoding to produce an
initial candidate answer without delegation. From this shared root state,
data collection forces direct commitment and delegation to each available
sub-agent. The gold answer is used only to score the resulting terminal
branches and is never shown to the manager or sub-agents.

We also evaluate ordered sequences of distinct sub-agents up to depth
D≤3D≤ 3. For an incorrect initial answer, search stops after evaluating
all sequences at the first successful depth. For an initially correct
answer, one-step probes are sufficient to measure corruption, since
commitment is already the shortest successful choice.
Appendix A gives the collection algorithm.

A one-call effect does not determine the value of every longer sequence:
a call with Δ=0=0 can still enable a later rescue. We therefore select
training targets using terminal sequence outcomes.

#### 3.3 Marginal-value distillation

Let Σ⁡(s)(s) contain the measured sequences from root ss, including
immediate commitment ϵ, and let cσc_ denote their terminal
correctness. Define the successful subset and shortest successes as

| Σ+​(s)\^{+}(s) |
| ={σ∈Σ⁡(s):cσ=1},=\{(s):c_=1\}, |
| (3) |
| Σ∗​(s)\^{*}(s) |
| =arg​minσ∈Σ+​(s)⁡|σ|.=*{argmin}\_{\^{+}(s)}||. |
We take the argmin of an empty set to be empty. If commitment is correct,
Σ∗​(s)={ϵ}\^{*}(s)=\{\} because it has length zero. Otherwise,
we sample one shortest successful sequence uniformly from Σ∗​(s)\^{*}(s),
using a fixed example-specific seed for ties.

A correct candidate answer therefore produces a direct-commit target. An
incorrect candidate answer produces one sampled shortest rescue if at least
one measured delegation sequence succeeds. States for which no measured
sequence succeeds do not produce a routing label: the observations establish
neither a successful delegation target nor a correct final answer. This
avoids teaching direct commitment merely because every measured alternative
also fails.

Each selected trajectory supervises the manager’s delegation decisions
and final commitment. To prevent the training set from
being dominated by directly correct examples, we cap the number of commit
trajectories at ρ times the number of rescue trajectories; we treat
ρ as a data-construction hyperparameter and sweep it in
Section 4. Supervised fine-tuning on these selected
trajectories produces the learned manager policy πθ_. The objective supervises the manager’s response tokens, including tool calls
and final commitments; preceding messages and sub-agent responses are masked
(Appendix A). Intermediate drafts are also supervised,
including an incorrect draft before a successful rescue. SFT can therefore
change both the initial candidate and its subsequent revision. The sub-agents remain frozen. The single-pass procedure collects branches
once before manager training; Section 4.5 examines repeated
collection as the manager changes.

This procedure imposes a lexicographic preference over measured successful
trajectories: correctness first, followed by fewer delegations among successful
paths. Unlike a scalarized per-call penalty, the trajectory target does not
require a numeric exchange rate between correctness and calls; ρ still
controls how much direct-commit supervision is retained.

#### 3.4 Refreshing state-dependent supervision

Delegation targets depend on the manager: an update can make a useful call
unnecessary or a failed correction possible. Starting from the first
distilled manager S1S\_{1}, dynamic supervision re-collects branches and
selects shortest successful trajectories for each subsequent SFT round;
static supervision reuses the initial labels. The sub-agent pool and
delegate-or-commit interface remain fixed.

We compare SFT-only iteration with Finite-Action GRPO (FA-GRPO) refinement
after each SFT round, retaining updates through development-set selection.
FA-GRPO computes group-relative advantages directly over finite choice
and routing actions (Appendix E). Section 4.5 tests
whether refreshed targets improve on reused supervision.

### 4 Experiments

We evaluate accuracy and calls (Section 4.2), short-path value
(Section 4.3), selection and stopping
(Section 4.4), iterative supervision
(Section 4.5), and inference tokens (Section 4.6).

#### 4.1 Experimental setup

#### Tasks and models.

We use MedQA (Jin et al., 2021), MMLU-Pro (Wang et al., 2024),
GPQA (Rein et al., 2024), and AQuA-RAT (Ling et al., 2017), covering
medical, broad-knowledge, scientific, and mathematical multiple-choice
reasoning. The manager is Qwen3.5-9B (Qwen Team, 2026). Three role-specific LoRA
sub-agents (Hu et al., 2022)
from the same model family provide extraction, reasoning, and verification.
Branch probes and sub-agent responses use greedy decoding.
Each benchmark has its own collection and manager training run.

#### Data and model selection.

We collect 400 root states per task, except GPQA with 200. Maximum search
depth is three for MedQA and AQuA-RAT, and two for MMLU-Pro and GPQA.
We vary the commit-to-rescue cap ρ∈{0,0.5,1,2,3}\{0,0.5,1,2,3\}, with an additional
condition retaining all commits. Depth, ρ, and checkpoint selection
precede the final MedQA, MMLU-Pro, and AQuA-RAT evaluations.
All four evaluation pools are disjoint from collection; GPQA-Diamond-100
also serves as its development pool. Fixed-role comparisons and ablations use
development data. Appendix B gives pool sizes and the
evaluation protocol.

| Task |
| nn |
| Candidate |
| MARGENT |
| Gain (pp) |
| Calls |
| MedQA |
| 500 |
| 73.4 |
| 79.8 |
| +6.4 |
| 0.460 |
| AQuA-RAT |
| 254 |
| 37.4 |
| 76.8 |
| +39.4 |
| 0.780 |
| MMLU-Pro |
| 500 |
| 49.6 |
| 60.2 |
| +10.6 |
| 0.352 |
| GPQA† |
| 100 |
| 42.0 |
| 54.0 |
| +12.0 |
| 0.510 |
| All four |
| – |
| 50.6 |
| 67.7 |
| +17.1 |
| 0.526 |
| Excluding GPQA |
| – |
| 53.5 |
| 72.3 |
| +18.8 |
| 0.531 |
Table 1: Candidate-to-final accuracy on collection-disjoint pools (single runs). MedQA,
MMLU-Pro, and AQuA-RAT use checkpoints fixed before their final evaluation;
†GPQA-Diamond-100 also serves as its development pool and is excluded from the second macro average.
Accuracy and gains are in percent and percentage points, respectively. “Candidate” is the answer the same manager would submit before its first
delegation. This is a within-policy repair comparison, not a comparison
with an independent no-tool baseline.

#### Comparisons and metrics.

We compare the learned policy with its own pre-call candidate, always
calling the Verifier, and forcing all three roles. The latter two use the
same manager and sub-agent pool; the always-Verifier baseline does not supply
the pre-call candidate to its audit. These are workflow comparisons, not matched-input routing baselines.
Candidate removal holds the calling policy fixed, and replay compares
allocation with the role and call budget fixed.
The oracle selects the best measured branch using gold labels and is used
only to analyze available value. We report exact-match accuracy and mean
sub-agent calls, with equal weighting across tasks. Calls measure delegation
frequency. The iterative study additionally reports input-plus-output tokens
per question (Appendix E.4); latency is not measured.
Appendix B.3 defines the behavioral metrics.

#### 4.2 Accuracy and delegation frequency

#### Improvement over the current candidate.

On collection-disjoint questions (Table 1), accuracy rises
from 50.6% for the manager’s initial candidate to 67.7% after selective
delegation, with 0.526 calls per question. All four tasks improve; AQuA-RAT
has the largest gain, from 37.4% to 76.8%. This within-policy comparison
measures the complete process of selecting calls and revising the same
manager’s candidate. The development comparisons below examine
alternative accuracy–call trade-offs.

#### Comparing selected calls with forced collaboration.

Higher-call policies average 73.2% accuracy at 1.034 calls, compared with
73.6% at three calls for forced-all delegation (Appendix Figure 5).
MMLU-Pro matches the forced-all result with 1.065 calls, and AQuA-RAT
exceeds it by 5.9 points with 1.031 calls. Forced-all accuracy is higher by
1.5 points on MedQA and 6.0 on GPQA. GPQA also has the largest oracle
benefit from a second call, suggesting that early stopping is more costly
on this task. Thus the average result reflects two regimes: short selected
paths are sufficient on some tasks, while others benefit from longer
collaboration. All operating points are selected on development data. Fewer calls may
reflect successful stopping or missed rescues. We next examine short-path
value, then selection, audit quality, and stopping.

#### 4.3 Value of short delegation paths

Figure 2: Most available value is concentrated in short paths, but roles differ.
(a) Questions answered correctly by direct commitment, one call, or
an additional call; the first-call share is the fraction of total measured
oracle gain captured at depth one.
(b) Net accuracy change from one forced role call, relative to
commitment from the same candidate state. The Verifier is strongest on
average, while some roles have negative net value.
Exact values are in Tables 4 and 5.

#### One call captures most oracle gain.

Figure 2(a) compares immediate commitment (A0A\_{0}), the best
one-call branch (A1A\_{1}), and the best branch within the search depth (ADA\_{D}).
The best single-call oracle captures 91.7% of the measured gain on average and over
90% on three tasks. A second call adds 0.5–4.5 accuracy points; a third
adds no oracle gain in the primary MedQA and AQuA-RAT collections.
The concentration of gain at depth one explains why short successful
trajectories can supply effective delegation targets. The oracle uses gold
labels to select branches; the learned manager must make this selection
from its current state.

#### The best role depends on the current problem.

Figure 2(b) shows the net value of each one-step intervention.
The Verifier is strongest on average, but the roles are not interchangeable:
the Reasoner adds 6.8 points on MedQA and loses 4.3 on AQuA-RAT, while the
Extractor is near zero or negative on most tasks. Moreover, the Reasoner
rescues 12 MedQA and 9 MMLU-Pro examples that the Verifier does not.
These rankings depend on the evaluated sub-agent checkpoints and role-specific
inputs: only the Verifier receives the candidate. Complementary rescues
provide alternative successful paths for learning selective delegation.
Appendix A gives the
resulting distribution of commitment and rescue targets.

Figure 3: Refreshing delegation supervision as the manager changes.
Initialization selects shortest successful trajectories for SFT; the
recursive stage repeats search and selection with updated managers.
Static training reuses the initial labels. The GRPO block denotes
finite-action reinforcement learning (FA-GRPO) after SFT; SFT-only
iteration omits it. Proposed FA-GRPO updates undergo development-set selection.
All rounds retain the same sub-agent pool and delegate-or-commit interface.

#### 4.4 Candidate information, selection, and stopping

Useful delegation requires both finding repairable errors and avoiding damage
to correct answers. At the higher-call development points, corrections
account for 19.0–48.0% of examples and corruption for 2.4–4.5%
(Appendix C.1). We examine three components of this process.

#### Selecting useful opportunities.

With the role and call count fixed, the selected subset on MedQA achieves
higher accuracy than the central 95% of 2,000 random-allocation replays.
MMLU-Pro and GPQA fall within their respective ranges
(Appendix C.2). These are allocation distributions, not
trained-policy confidence intervals; evidence for useful selection is
strongest on MedQA.

#### Using the candidate in the audit.

Removing only the candidate supplied to the Verifier on AQuA-RAT reduces
accuracy from 81.1% to 74.0% at the same call budget. Correction decreases
while corruption changes little. Holding routing fixed thus shows that
the current answer helps the Verifier produce useful repair evidence
(Appendix C.1).

#### Learning when to stop.

Increasing the commit cap ρ reduces calls in every controlled pair.
On MedQA at depth two, calls fall from 1.000 to 0.405 while accuracy falls
from 85.0% to 82.0%; on MMLU-Pro at depth one, fewer calls accompany
higher accuracy. The trade-off is task-dependent, and changing ρ
also changes training-set size (Appendix C.3).

Figure 4: Mean inference tokens per question for the base system, the first
distilled manager S1S\_{1}, and round-three dynamic RSI with SFT+FA-GRPO. Counts
include input and output tokens; percentages indicate reductions relative
to the base system. Most of the reduction occurs during initial distillation.
Relative to S1S\_{1}, further RSI reduces token use on MedQA, changes it little
on MMLU-Pro and AQuA-RAT, and increases it on GPQA.

#### 4.5 Refreshing supervision as the manager changes

Because marginal value depends on the current manager, model updates may
change which trajectories should supervise the next update. A recursive
self-improvement (RSI) extension tests this implication of the same
candidate-conditioned formulation (Figure 3).

#### Static versus refreshed supervision.

Starting from a first distilled manager S1S\_{1}, static training reuses
initial labels, while dynamic training re-collects trajectories as the
manager changes. We compare SFT-only with SFT+FA-GRPO iterations; FA-GRPO updates
are retained only after development-set selection. The RSI study uses its own
S1S\_{1} and evaluation configurations (Table 12).

At round three (Appendix Table 12), dynamic SFT improves MMLU-Pro accuracy
by 6.4 points over static SFT (p<0.001p<0.001, paired within one run).
MedQA retains the same accuracy with fewer calls; AQuA-RAT gains accuracy
with slightly more calls. GPQA does not improve. The full comparison
includes a higher-call Success condition with the highest accuracy on
three tasks; it represents a different operating point, not evidence
that dynamic training dominates (Appendix E.1).

Longer iteration is not uniformly beneficial: round-five dynamic SFT
underperforms round three on all three tasks evaluated at that round.
Appendix E gives the full trajectories, fixed-S1S\_{1} label
controls, and paired comparisons.

#### 4.6 Inference token use

Figure 4 reports inference token use. Round-three dynamic
RSI uses 41–87% fewer tokens than the base system; initial distillation
saves 40–81%. Relative to S1S\_{1}, dynamic SFT+FA-GRPO reduces token use
from 2,222 to 1,568 on MedQA and changes it little on MMLU-Pro and
AQuA-RAT, but increases it from 2,807 to 3,053 on GPQA.

Appendix Table 15 pairs the initial reduction with accuracy.
S1S\_{1} has lower accuracy than the base system on three tasks and higher
accuracy on GPQA; the complete round-three accuracies are in
Table 12. Token savings therefore characterize an accuracy–cost trade-off.
Appendix E.4 discusses latency and offline cost.

### 5 Conclusion

MARGENT turns paired commitment and delegation outcomes into supervision
for delegating and committing. With frozen sub-agents, distilled managers
improve their own candidates using fewer than one call per question on
average. The oracle and behavioral analyses explain the value of short
interactions, while supervision refresh extends the approach to managers
whose delegation needs change.

### Limitations

Our experiments focus on multiple-choice reasoning with one manager model
family and three frozen sub-agent roles. Open-ended tasks require richer
success criteria, and larger agent pools may require selective branch
sampling. Most configurations use one training run; the multi-seed analysis
covers one MedQA setting. GPQA’s evaluation pool also serves for development,
as specified in the evaluation protocol.

The resource analysis measures inference calls and tokens. Execution latency
and the offline costs of branch collection and training are outside these
measurements. Deployment-scale efficiency also depends on how these costs
are amortized across subsequent queries.
