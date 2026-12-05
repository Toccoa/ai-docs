# 原文存档｜MOV-Evol: Evolving Procedural Memory for Agents

> 来源：arXiv 2612.01258　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.01258
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

MOV-Evol’s memory stores instructions the agent writes from its own
experience and can consult on later tasks. One ALFWorld procedure for examining an
object tells the agent to pick it up before turning on the desk lamp.
During Maturation, the agent chooses which task records to combine
and proposes when the resulting procedure applies. Its procedural memory
keeps each procedure with the records it came from.
Orchestration assigns roles to
selected entries. Primary entries guide action, while supporting entries
qualify instructions or flag unresolved conflicts. Offline Valuation assesses later
uses of each exact version, discounting redundant positive evidence and
tracking reuse quality and harm separately.
On 134 unseen ALFWorld games, MOV-Evol solves 130 with GLM-5.3
and 123 with Qwen3.8 using frozen GLM-derived memories. With Qwen3.8,
No Memory solves 101 games. Half of the 22-game difference comes from
two-object tasks, where MOV-Evol solves 15 of 17 and No Memory solves four.
Memento-Skills solves 122 games with the same actor.
Only the comparison with No Memory clears the threshold after correction
for five Qwen3.8 comparisons.
Separate memory-removal and fixed-role ablations remain inconclusive.
We compared Maturation with a one-pass control that wrote procedures
directly from the same episodes. Maturation retained one more rule in
five of six matched bank pairs (one tie, exact p=0.0625p=0.0625).
In a separate study, the actor received Maturation’s placement procedure
on all 12 unseen games and the control’s on 10.
Both agents solved all 12.

Figure 1: Three complementary interfaces, illustrated with separate cases.
Through Maturation the agent builds a lamp-use procedure from earlier
tasks and keeps its sources available (Figure 4). Orchestration
combines a sealed set and current facts in the constructed held-object task;
support qualifies the primary action. Completed logs inform later bank updates
and independent offline Valuation of an exact version. The constructed
comparison uses five equal positive contributions totaling 11 and one harmful
impact of −0.2-0.2: mutually dissimilar versus identical positive uses yield
Neff=5N^{eff}=5 versus 11 and breadth 0.740.74 versus 00 at
τ=3=3. Figures 5–6
detail the interfaces and arithmetic; these examples do not establish a
behavioral benefit.

### 1 Introduction

An ALFWorld agent’s memory contained three records about examining a
pillow or a newspaper under a desk lamp. Each task required the agent
to hold the object before turning on the light. During training, the
agent combined those records into a procedure for
examining a portable object (Figure 4).
Its procedural memory kept the original examples alongside the shared
instruction. On a new task, the agent must decide which parts still apply.

Agents can save feedback from earlier attempts (Shinn et al., 2023)
and extract lessons across tasks (Zhao et al., 2024). Agent Workflow
Memory extracts reusable routines (Wang et al., 2025b), and MemP retrieves
procedures with their source trajectories (Fang et al., 2026).
EverMemOS preserves links to source experiences (Hu et al., 2026).
MSCE and BASM specify when a skill applies (Tang et al., 2026; Lin et al., 2026).
When several entries guide one task, its outcome alone says little about
which instruction helped. We ask how an agent builds procedures from its
own experience, how those procedures work together on a new task, and
what later uses reveal about their value.

In MOV-Evol, the agent writes and revises memory during training
(Figure 1). Before acting, it receives written guidance
from selected entries and current observations. The system logs the
versions the agent saw and how the task ended.

RQ1. Can an agent write procedures that remain useful on later
tasks? During Maturation, an agent-written procedure can
become a source for another procedure. Our one-pass
control writes each procedure directly from the same episodes under the
same budget. We check which requirements each method preserves, which
procedures reach the agent, and how often it solves unseen tasks.

RQ2. How should several memory entries guide the same decision?
MemWeaver retrieves memories with their source
passages (Ye et al., 2026), and XSkill adapts retrieved
experience to the current task (Jiang et al., 2026).
In Orchestration, primary entries and current observations guide
the initial plan. A supporting entry can say when a step needs to change
or flag a disagreement. System failures limited our comparison of role
policies on identical memory versions. A separate test would hold the
roles fixed and vary how the same entries are combined.

RQ3. Does evidence from different situations help predict when a
procedure will be useful again? Skill-Pro and Memento-Skills use
outcomes to revise stored skills (Mi et al., 2026; Zhou et al., 2026).
Valuation treats repeated positive uses in similar situations as
overlapping evidence about a particular version. Its offline score
accounts separately for the quality of positive uses and for harm.
We propose testing whether it predicts later usefulness better than
reuse counts or the ordinary credit assigned from earlier outcomes.

We evaluate six systems on the same 134 unseen ALFWorld games. With
GLM-5.3, MOV-Evol solves 130 games and MemP solves 128. With Qwen3.8
and frozen GLM-derived memories, MOV-Evol solves 123 and Memento-Skills
solves 122 (Figure 2).
Only the 22-game net gain over No Memory is significant after Holm
correction for the five Qwen3.8 comparisons.
Tasks that require finding and placing two objects account for 11 of those games
(Table 10).
Separate memory-removal and fixed-role ablations are inconclusive.
In the placement study, the agent received Maturation’s procedure on
all 12 unseen games and the one-pass procedure on 10. Both agents solved
all 12 (Section 5.4). The procedure’s usefulness after
further rounds of learning remains open.

#### Proposed contributions.

• 
Evidence-Guided Maturation. Each procedure links to
the records the agent selected and states when the agent expects it
to apply. The source records remain available (RQ1).

• 
Situation-Adaptive Orchestration. Role assignment
determines which entries guide the plan. A separate composition step
links qualifications to particular instructions, so each decision can
be tested on the same selected evidence (RQ2).

• 
Transfer-Horizon Valuation. The score weights the
quality of a version’s positive uses by how much the situations
differ. Evidence of harm carries a separate penalty (RQ3).

### 2 Related Work

#### Experience formation and applicability (RQ1).

MemP compares trajectories, abstract scripts, their combination, and retrieval
and update policies for procedural memory (Fang et al., 2026).
EverMemOS consolidates source-linked memory cells into thematic scenes
(Hu et al., 2026), while Nemori combines episodic integration and
prediction-error distillation (Ma et al., 2026). MSCE grounds policies and use
boundaries in evidence (Tang et al., 2026); BASM represents applicability,
avoidance, and repair conditions and separately tests boundary prompting and
runtime repair (Lin et al., 2026). Source retention, abstraction,
and explicit conditions are established comparison points. MOV-Evol’s narrower
proposal separates source-derived stage labels from the conditions proposed
for each version. Testing its value requires a same-evidence comparison with flat and
one-shot formation, including a condition-aware comparator. The conditions
alone cannot show whether building on earlier records helps.

#### Selection and joint use (RQ2).

MemWeaver combines linked facts, induced experience, source identifiers, and
original passages in its retrieval context (Ye et al., 2026).
Memory-R1 trains memory-management and answer agents
(Yan et al., 2026); AgeMem jointly controls short- and long-term
memory (Yu et al., 2026). MemRL learns episodic retrieval utility
(Zhang et al., 2026), XSkill adapts retrieved experience
(Jiang et al., 2026), and SkillSmith models interactions among co-activated
skills (Wei et al., 2026). MOV-Evol studies how experience is expressed after selected identities and exact
versions are fixed. Role interventions
hold the composition rule fixed; composition interventions hold roles fixed.
Candidate quality, context length, record order, and computation must also be
controlled as alternative explanations.

#### Outcome evidence and revision (RQ3).

Memento-Skills and Skill-Pro revise external procedures using later outcomes
(Zhou et al., 2026; Mi et al., 2026); ASSAY uses exposure interventions
to estimate skill effects (Wang et al., 2026). MOV-Evol’s Valuation proposal asks whether an exact version’s diversity of positive
support improves prediction of later reuse beyond counts and ordinary credit
when quality and harm remain separate. The current score is
offline and summarizes version-associated evidence. Observational prediction
does not identify causal contribution under joint exposure, and a score alone
does not qualify a revision for deployment.

#### Related adaptation and evaluation settings.

Agent-Pro uses gradient-free prompt optimization and belief calibration
(Zhang et al., 2024); Agentic Reasoning organizes within-episode
reasoning context as a graph (Wu et al., 2025). Failure-aware text-agent learning
examines failed actions and task-family outcomes in ALFWorld
(Kruengkrai and Yoshino, 2025), while ImplicitMemBench separates
learning, interference, and first-attempt procedural testing
(Qin et al., 2026). They inform evaluation design, but their
training regimes and budgets differ from our 20-action frozen evaluation.
Appendix O retains additional comparison targets.

### 3 Method

MOV-Evol addresses the three questions through source-linked
formation (RQ1), post-selection roles and composition (RQ2), and offline
version assessment (RQ3; Figure 1). We describe the current
design. The archived ALFWorld outcomes do not establish that every current
relation interface was exercised or improved behavior. Algorithms and
implementation boundaries appear in
Appendix A.

#### 3.1 Problem setting

An agent encounters tasks xtx_{t} with a goal, observations, and an action
interface. Its actor can receive guidance before acting. Execution yields
a trace yty_{t}, task utility Jt∈[0,1]J_{t}[0,1], and separately measured costs.
The log identifies the memory versions presented to the actor. Our
implementation supplies textual guidance to a frozen language model.
In ALFWorld, JtJ_{t} is binary goal completion. Memory and its control policy
can change during formation. We freeze both for evaluation.

The bank ℬtB_{t} contains exact versions
v=(i,r,ℓ,c,a,𝒮,m)v=(i,r,ℓ,c,a,S,m): identity, revision, derivation stage, content,
proposed applicability, source versions, and usage/review metadata.
The selector seals 𝒞t⊆ℬtC_{t}eqB_{t}, with at most one
version per stage in the reported configuration. A primary/support role map
ztz_{t} determines initial actor guidance:

| gt=Compose⁡(𝒞t,zt,xt).g_{t}=Compose(C_{t},z_{t},x_{t}). |
| (1) |
Current observations supply authoritative task facts, separately from stored
records. Maturation updates the bank after execution; Orchestration expresses
the sealed set before execution; Valuation reads completed-use logs offline.
The role controller’s shaped reward RtR_{t} and the offline version score hvh_{v}
are distinct from evaluation utility JtJ_{t}.

#### 3.2 Maturation

Maturation lets the agent build its own procedural memory as it works.
After a successful interaction it can write a task record (ST). Once
enough related records accumulate, the agent can select a group of ST
records and consolidate them into an MT procedure. It can do the same
with MT procedures to form an LT procedure, or defer either consolidation.
The source records remain available alongside the new procedure. These
stages describe how a record was formed. Its useful lifetime depends on
what happens on later tasks.

Given a source set 𝒮S, the agent proposes both the procedure
cc and its conditions of use aa, or abstains. A deterministic validator
accepts or rejects (c,a,𝒮)(c,a,S) without rewriting it. The writing
prompt withholds the stage label, and initial bind and transfer scores
are stage-blind means over sources (or 0.50.5 without sources). A derived
procedure can therefore propose narrower conditions than its sources.

Eligibility and usage scores determine when consolidation can be attempted.
A successful recovery can supply an ST record. A terminally unsuccessful
recovery chain yields none. Later review can keep, rewrite, retire or
defer an exposed record, committing only against a fresh revision and
usage snapshot. The archived lamp procedure illustrates how an agent
can build on earlier episodes (Figure 4).
Algorithms 1 and 3 give the execution order.

#### 3.3 Orchestration

Nomination and selection precede role assignment. Once exact-version
membership is sealed, the controller assigns primary or support roles without
adding or replacing records. Seven templates cover the nonempty subsets of
ST/MT/LT as primary stages; a template is admissible only when those stages
are occupied. Stage labels enter the role vocabulary but do not determine applicability.

Four pre-action features summarize local dependency, pattern reuse,
generalization need, and recovery need. A disjoint linear bandit selects an
admissible template zz using

| zt=arg⁡maxz⁡[θz⊤​ϕt+α​ϕt⊤​Az−1​ϕt],z_{t}=_{z}[_{z}^{p}_{t}+{_{t}^{p}A_{z}^{-1}_{t} }], |
| (2) |
where θz=Az−1​bz_{z}=A_{z}^{-1}b_{z}. Formation updates the played arm with
Az←Az+ϕt​ϕt⊤A_{z}arrow A_{z}+_{t}_{t}^{p} and
bz←bz+Rt​ϕtb_{z}arrow b_{z}+R_{t}_{t}; frozen evaluation disables optimism and updates.
The shaped reward combines utility/cost, stage credit, and pre-action alignment
(Appendix C). Hand-set stage weights affect nomination budgets
and credit; they are not attention weights or Composer inputs. Their usefulness
requires separate validation.

The Composer synthesizes a primary path from primary records and current
facts, excluding support records. It then attaches source-grounded relations:

| Pt P_{t} |
| =SynthesizePrimary⁡(𝒞tP⁡(zt),xt),=SynthesizePrimary(C_{t}^{P(z_{t})},x_{t}), |
| (3) |
| ℛ^t{R}_{t} |
| =Relate⁡(Pt,𝒞t,xt),=Relate(P_{t},C_{t},x_{t}), |
| (4) |
| gt g_{t} |
| =Join⁡(Pt,ℛ^t,E⁡(𝒞t)).=Join(P_{t},{R}_{t},E(C_{t})). |
| (5) |
Here EE renders each selected source card exactly once; relation notes may
cite a card repeatedly. Each relation records source identities, a target span
(or no target for support detail), an open-vocabulary label, a qualification
flag, and an unresolved flag. A qualification marks a primary instruction that
must not be applied unchanged; an unresolved flag preserves a disagreement.
For each primary span, flags are combined by logical OR, so later notes cannot
erase them. Local notes use one source; global links require multiple sources
and at least two validated note-bearing shards.

The host checks source identity, attachment structure, and duplicate slots.
These checks establish neither semantic correctness nor actor compliance. The
Composer cannot change membership or roles, and this configuration composes
only initial guidance. Figure 5 is a constructed
example, not a measured effect. Candidate-fixed role interventions and
role-fixed composition interventions test different decisions
(Appendix B).

#### 3.4 Valuation

Valuation summarizes evidence associated with an exact version, independently
of the acting system. For evaluated use ii, let ωv​i∈[0,1]_{vi}[0,1] be a
weight and Δ^v​i∈[−1,1]_{vi}[-1,1] an estimated impact. With margin
κ, positive and harmful evidence are

| uv​i u_{vi} |
| =ωv​i​[Δ^v​i−κ]+,=_{vi}[_{vi}-]_{+}, |
| (6) |
| wv​i w_{vi} |
| =ωv​i​[−Δ^v​i−κ]+.=_{vi}[-_{vi}-]_{+}. |
| (7) |
Impact labels are observational unless matched exposure interventions identify
an effect. Define pi=uv​i/∑juv​jp_{i}=u_{vi}/_{j}u_{vj} over positive support and an
outcome-blind similarity matrix KK from character-ngram TF–IDF cosine
similarity of situation texts, fitted on source texts only. Its entries lie
in [0,1][0,1]. For nvn_{v} evaluated uses, nonredundant support is
(Leinster and Cobbold, 2012)

| Nveff=min⁡{nv,max⁡{1,(p⊤​K​p)−1} },N_{v}^{eff}=\{n_{v},\{1,(p^{p}Kp)^{-1}\}\}, |
| (8) |
with default 11 when there is no positive support. This is a diversity index,
not a statistical effective sample size. For
Ωv=∑iωv​i>0_{v}=_{i}_{vi}>0, let
Qv+=∑iuv​i/ΩvQ_{v}^{+}=_{i}u_{vi}/_{v} and
Qv−=∑iwv​i/ΩvQ_{v}^{-}=_{i}w_{vi}/_{v}. The score is

| hv=[1−e−(Nveff−1)/τ]Qv+−λQv−.h_{v}=[1-e^{-(N_{v}^{eff}-1)/}]Q_{v}^{+}- Q_{v}^{-}. |
| (9) |
The current settings use τ=3=3, λ=1=1, κ=0=0, and unit weights.
Identical positive-use situations yield Nveff=1N_{v}^{eff}=1 and zero
breadth, without erasing harmful evidence. A version without evaluated use
remains unknown rather than receiving a measured zero.

The constructed example in Figure 6 illustrates
this behavior. Predictive validity for later reuse remains unestablished. The score
does not update live memory or policies, and cannot explain online success
differences. Role-conditioned scoring and qualified self-correction remain
registered extensions (Appendices D
and F).

### 4 Experimental Setup

#### 4.1 Completed ALFWorld evaluation

ALFWorld (Shridhar et al., 2021) presents household goals from
ALFRED (Shridhar et al., 2020) through textual observations and actions.
Tasks require navigation, object manipulation, and state changes. The official
split contains 3,553 training tasks, 140 seen evaluation tasks, and 134 unseen
tasks across six families (Table 8). The current comparison
uses all 134 unseen tasks with a 20-action cap and read-only memory and policy
state. The outcome is binary environment goal completion.

#### Systems and formation provenance.

We compare MOV-Evol with the reward-valued episodic memory of
MemRL (Zhang et al., 2026) and the read–write skill library of
Memento-Skills (Zhou et al., 2026). All three use the same GLM-5.3
actor for evaluation. Their formation protocol draws 300 training tasks,
although the logs do not establish identical training identities. This
cohort includes inherited stores (Appendix I).

We also evaluate three controls from MemRL’s ALFWorld transfer comparison.
All use the same ReAct prompt (Yao et al., 2023b) and one demonstration
for the current task family. No Memory uses that demonstration
and the current game history.
Standard RAG retrieves the three most similar training episodes.
MemP retrieves learned procedures with their source
trajectories (Fang et al., 2026).
We test these controls with GLM-5.3. For transfer to Qwen3.8-27B-FP8,
we evaluate all five baselines. MemRL and Memento-Skills reuse the
frozen stores from their GLM evaluation. Appendix P
gives the formation sources and actor settings.

#### Outcomes, uncertainty, and cost.

Every evaluated game remains in the denominator. In the Qwen3.8 transfer,
we resume interrupted MOV-Evol decisions at the same state. Only an
accepted environment action uses a step (Appendix P).
We report success counts and Wilson 95% intervals. For paired differences,
we resample the same game identities 50,000 times.
We use exact two-sided McNemar tests. Holm correction covers the two
original GLM-5.3 contrasts, the three added GLM-5.3 controls, or all five
Qwen3.8 comparisons. The intervals describe variation across these games.

We report environment actions over all tasks and over successful tasks, and
describe completion by action count using the original 20-step trajectories.
This profile is retrospective; it does not evaluate agents at smaller budgets.
Common-success comparisons are explicitly conditioned on both systems’
outcomes. Calls, tokens, and latency are separate costs; the available
cross-system records do not yet support a common computational-cost claim.

#### Completed exploratory ablations.

A separate frozen-bank cohort, denoted R10, compares full MOV-Evol with removal
of the memory mechanism and a fixed-balance role policy. All three variants
use GLM-5.3, the same 134 unseen games, and a 20-action cap. Each scheduled
task–variant cell has one primary attempt; system failures remain in the
denominator. Paired intervals use 10,000 game resamples. Calibration and
outcome-selected recovery attempts remain separate. The cohort has its own
runtime snapshot and full-system reference
(Section 5.4; Appendix N.1).
Appendix N also reports WebShop interventions
and a SkillEvolBench credit-assignment pilot.

Figure 2: Games solved on the 134 unseen ALFWorld tasks. On Qwen3.8,
MOV-Evol solves 22 more games than No Memory (paired 95% interval,
11–33 games) and one more than Memento-Skills. On GLM-5.3, it solves
two more games than MemP, the closest baseline.

#### Remaining mechanism evaluation.

The Maturation studies trace agent-written procedures into guidance on
unseen games and score the requirements retained during formation (Section 5.4). A separate role-policy study
reuses the same selected records in both arms (Appendix N.3).
The remaining controls vary composition at fixed roles and test whether
Valuation predicts later outcomes at matched exposure
(Appendix B).

### 5 Results

We compare six systems on the same 134 unseen games under GLM-5.3 and
Qwen3.8-27B-FP8. The Qwen3.8 transfer uses GLM-derived memories, including the
frozen R10 bank for MOV-Evol. The GLM-5.3 system comparison uses its
archived MOV-Evol run. R10 has a separate GLM-5.3 full-system reference (Section 5.4).

#### 5.1 ALFWorld system comparison

Table 1: ALFWorld goal completion on 134 unseen games per system. Intervals
are Wilson 95% intervals. Mean steps cover successful episodes (succ.) or all
games (all). For Qwen3.8, MOV-Evol uses its frozen GLM-derived R10 bank. Appendix P
gives the memory sources and retry rules.

| Actor |
| Method |
| Unseen success |
| 95% CI |
| Steps (succ.) |
| Steps (all) |
| GLM-5.3 |
| MOV-Evol |
| 130/134 (97.01%) |
| [92.58, 98.83] |
| 8.38 |
| 8.73 |
| GLM-5.3 |
| MemRL |
| 122/134 (91.04%) |
| [85.00, 94.80] |
| 8.34 |
| 9.39 |
| GLM-5.3 |
| Memento-Skills |
| 127/134 (94.78%) |
| [89.61, 97.45] |
| 8.41 |
| 9.01 |
| GLM-5.3 |
| No Memory |
| 123/134 (91.79%) |
| [85.90, 95.35] |
| 8.27 |
| 9.23 |
| GLM-5.3 |
| Standard RAG |
| 121/134 (90.30%) |
| [84.11, 94.24] |
| 7.88 |
| 9.06 |
| GLM-5.3 |
| MemP |
| 128/134 (95.52%) |
| [90.58, 97.93] |
| 7.96 |
| 8.50 |
| Qwen3.8 |
| MOV-Evol |
| 123/134 (91.79%) |
| [85.90, 95.35] |
| 8.82 |
| 9.74 |
| Qwen3.8 |
| MemRL |
| 119/134 (88.81%) |
| [82.35, 93.10] |
| 8.24 |
| 9.55 |
| Qwen3.8 |
| Memento-Skills |
| 122/134 (91.04%) |
| [85.00, 94.80] |
| 9.17 |
| 10.14 |
| Qwen3.8 |
| No Memory |
| 101/134 (75.37%) |
| [67.44, 81.89] |
| 8.57 |
| 11.39 |
| Qwen3.8 |
| Standard RAG |
| 114/134 (85.07%) |
| [78.07, 90.13] |
| 7.68 |
| 9.52 |
| Qwen3.8 |
| MemP |
| 116/134 (86.57%) |
| [79.76, 91.33] |
| 7.75 |
| 9.40 |

#### Goal completion.

MOV-Evol has the highest observed count with each actor
(Figure 2, Table 1).
With GLM-5.3, it solves 130 games, compared with 128 for MemP, 127 for
Memento-Skills, and 122 for MemRL. The eight-game difference against
MemRL comprises ten games solved only by MOV-Evol and two solved only by
MemRL. Its paired 95% interval spans two to 15 additional games
(Holm-adjusted p=0.0771p=0.0771). Against Memento-Skills the corresponding
counts are four and one (Table 9).

With GLM-5.3, No Memory solves 123 games and Standard RAG solves 121.
The smallest adjusted pp among the three additional GLM-5.3 controls
is 0.0674, against Standard RAG (Table 16).

#### Transfer to Qwen3.8.

With frozen GLM-derived memories, MOV-Evol solves 123 games,
Memento-Skills 122, MemRL 119, MemP 116, and Standard RAG 114. Against
Memento-Skills, eight games are solved only by MOV-Evol and seven only
by Memento-Skills. Against MemRL, the counts are 11 and seven. Both
paired intervals include zero. The clearest difference is against No
Memory, which solves 101 games. MOV-Evol alone solves 29 games and
No Memory alone solves seven, a net gain of 22 (16.42 percentage
points, paired 95% interval 8.21 to 24.63 points). Only this contrast
clears the five-comparison Holm threshold (adjusted p=0.0016p=0.0016).
Fourteen of the 123 goals came from 16 interrupted games resumed at
their original states (Appendix P).

Table 2: Separate R10 exploratory ablations with GLM-5.3 on 134 unseen
ALFWorld games per variant. Task and system failures both remain in the
denominator. Differences compare this cohort’s full MOV-Evol with each control;
brackets give registered paired 95% bootstrap intervals in percentage points
(pp), using 10,000 game resamples.

| Variant |
| Success |
| Task failures |
| System failures |
| Full −- control (pp) |
| Full MOV-Evol |
| 124/134 (92.54%) |
| 7 |
| 3 |
| — |
| No memory mechanism |
| 118/134 (88.06%) |
| 16 |
| 0 |
| +4.48 [−2.24-2.24, +11.19] |
| Fixed-balance roles |
| 122/134 (91.04%) |
| 7 |
| 5 |
| +1.49 [−3.73-3.73, +6.72] |

#### 5.2 Which tasks account for the gain?

Under Qwen3.8, MOV-Evol and No Memory both solve four of the 17 Pick Two & Place
games. MOV-Evol alone solves 11, and both miss the remaining two. These 11 games account for half the net gain. The other 11 are spread across all five remaining
families. Memento-Skills also solves 15 of the 17 two-object games and
MemRL solves 16. With GLM-5.3, MOV-Evol and No Memory both solve 16
two-object games. The largest contribution to their seven-game difference
comes from Heat & Place (23 versus 19), while No Memory solves one more
simple Pick & Place game (23 versus 22). These retrospective counts
describe where the systems differ. Figure 8
compares the three principal memory systems by family, and
Table 10 gives the counts for all six systems.

#### 5.3 Completion by action count and residual failures

Figure 9 counts games solved within
the first kk recorded actions, with all 134 games in the denominator.
With Qwen3.8, MOV-Evol, MemRL, and Memento-Skills solve 18, 29, and 21
games by action five, and 94, 94, and 86 by action ten. Across the 112
games that both MOV-Evol and MemRL solve, MOV-Evol uses 0.61 more
actions on average. Across the 115 it shares with Memento-Skills, it
uses 0.26 fewer. Successful trajectories therefore give no consistent
speed advantage.

With GLM-5.3 the three systems solve 24, 25, and 27 games by action five,
and 101, 94, and 97 by action ten. Their mean actions on successful
episodes lie between 8.34 and 8.41 (Table 1).
These profiles reuse trajectories collected under the 20-action cap.
Counting completions earlier in a trajectory measures neither performance
under a shorter budget nor model-call cost.

#### Residual search failures.

Two GLM-5.3 games defeat all three principal memory systems. In one,
MOV-Evol searches for a watch and in the other it searches for a tomato.
Both searches exhaust the action budget before the agent locates its
target (Appendix I).

#### 5.4 Procedural memory ablations

Figure 3: Rules retained by Maturation and the one-pass control. Each bar
counts how many of six banks retained the rule. A rule counted when both
GLM-5.3 ratings, blind to how the bank was built, cited explicit support
in its broader procedures. The exact sign-flip test compares four-rule
totals within each pair.

Maturation lets an agent build procedures from its own experience for
long-term reuse. The agent chooses which records to combine.

#### Do the procedures reach later tasks?

We compared Maturation with a one-pass control. Both used GLM-5.3 and
the same eight ALFWorld episodes to build a memory bank. With Maturation,
the agent could consult its task records when writing four family
procedures, then consult those procedures when writing one placement
procedure for all four families. The control wrote each of the five
procedures directly from the relevant episodes.

We froze both banks. A retrospective check found Maturation’s placement
procedure in the actor’s guidance on all 12 unseen games across simple
placement, cleaning, heating and cooling. The control’s procedure
appeared on 10. Both agents solved all 12. On one heating task, the actor
also cleaned the apple with Maturation and skipped that extra step with
the control. The procedure’s contribution to success remains open.

#### Which rules do the procedures retain?

For a task that asks for a hot object in the fridge, the procedure must
retain the heating step. We built six new pairs of banks from the same
eight episodes. We put the same eight task records in both banks of each
pair and matched the limits on calls and tokens. For each of four
prespecified rules, we checked whether both blinded ratings found
explicit support in the bank’s five broader procedures
(Figure 3).

Maturation retained one more rule than the control in five pairs. The
sixth tied (exact two-sided p=0.0625p=0.0625). Four of the six Maturation
banks and one of the six control banks retained the heating requirement.
All twelve retained the final placement check. On four other held-out
games, the agent solved 10/24 attempts with Maturation and 17/24 with the
control. System failures interrupted the remaining 14 and seven attempts,
respectively.

#### Memory access and role assignment.

On R10’s 134 unseen games, full MOV-Evol solves 124, the memory-removal
variant 118, and fixed-balance roles 122 (Table 2).
Both paired 95% intervals include zero. Memory removal also disables
the broader mechanism, and the fixed-role variant selects its own records.
The 130/134 in Table 1 comes from a separate
GLM-5.3 full-system run.

Holding the selected records fixed gave 76 verified successes in 268
scheduled attempts with adaptive roles and 72 in 268 with fixed LT-heavy
roles. System failures interrupted 382 attempts, leaving the benefit of
adaptive roles unresolved (Appendix N.3).

#### 5.5 WebShop and SkillEvolBench

On WebShop, selecting memory after the first search raised mean reward by
0.217 on eight development goals. On 64 new goals the difference was
−0.003-0.003 (paired 95% interval [−0.038,+0.032][-0.038,+0.032];
Appendix N.2).
On SkillEvolBench, both agents solved the third acquisition task without
a recorded read of the selected skill. Only the earlier training rule
credited that skill. Each agent then passed one of three frozen tasks
in the family we tested
(Appendix N.4).

### 6 Conclusion

Maturation lets an agent build its own procedures. Orchestration brings
them into the current task, and Valuation assesses their later use offline.
On 134 unseen ALFWorld games, MOV-Evol solves 130 with GLM-5.3 and
123 with Qwen3.8. The closest baselines solve 128 (MemP) and 122
(Memento-Skills), respectively. With Qwen3.8, the 22-game gain over
No Memory clears the five-comparison threshold.

A placement procedure the agent wrote through Maturation reached the actor
on new tasks in four families. How long such procedures help as the agent
continues to learn remains open. System failures limit the role-policy
comparison. The effects of composition at fixed roles and the predictive
value of offline Valuation also require further tests.

### Limitations

We tested text guidance with language-model actors. Other actors would
need an adapter that delivers guidance and logs the versions they receive.
The ALFWorld evaluation covers 134 unseen games, a 20-action cap, and
frozen memory and policies. WebShop and SkillEvolBench provide narrower component tests.
The system comparisons use one formation run per system, and R10 uses
one frozen parent bank. Game-level intervals therefore omit variation
across formation runs. Transfer to other actor architectures, domains,
languages, and longer budgets remains untested.

Within each actor setting, all systems use the same actor model. Their archived
formation histories and controller pipelines are not fully matched, so the
comparison describes the recorded systems without isolating Maturation, role
assignment, or composition effects. The Maturation studies share one
eight-episode source corpus. The six-pair study tests four rules and four
held-out games. The separate 12-game study uses one bank per builder and
both agents solve every game. The guidance logs identify which procedures
reached the actor. To measure long-term utility, we would need to retest
comparable tasks after increasing numbers of intervening learning episodes
and compare outcomes with and without the procedure.
In the matched-candidate role comparison, 382 primary attempts ended in
system failures.
The Qwen3.8 transfer reuses GLM-derived stores. Actor-specific formation
could give a different result. The MemRL and Memento-Skills action calls
allowed 2,048 output tokens on Qwen3.8 and 16,384 in the archived GLM
runs. We introduced MOV-Evol’s Qwen3.8 retry rules after inspecting
interrupted games. Its score includes the extra inference at those states.

The R10 removal contrasts also have intervals including zero. Their different
system-failure counts and broader intervention scope limit mechanism
attribution. The WebShop cohorts use operational configurations and distinct
goals. Revisit feedback changed the reward on only four of 32 goals.
The SkillEvolBench credit comparison uses one procedural family and one
training run per rule. Independent model draws can affect both banks.

Valuation is an offline diagnostic. Its predictive validity for future reuse
remains unestablished. It does not update the acting system or explain the
reported success differences. Constructed examples illustrate its intended
behavior rather than supplying empirical validation.

Action counts do not measure total computational cost. R10 worker times and
WebShop token subtotals cover only their stated measurement scopes; comparable
end-to-end token, call, and latency measurements remain unavailable. Retaining original
experience also does not provide privacy guarantees; published attacks show
that agent memories can expose stored information
(Wang et al., 2025a). MOV-Evol has not been evaluated for such
deployment risks.

### AI Assistance Disclosure

We used generative AI for literature searches, hypothesis and protocol
design, mathematical formulation, coding and review, drafting, translation,
editing, and figure design. The author selected the generated method
illustrations and retains editable reconstructions. Python draws the result
figures from game records and blinded ratings of memory banks. AI coding agents helped run the ALFWorld
controls, reconstruct frozen inputs, recover interrupted decisions, and
replay actions. The ALFWorld simulator supplied the goal labels.
For the supplementary analyses we used AI assistance to reconcile archived
attempts and check tables against WebShop rewards and SkillEvolBench
verifier records. The author takes
responsibility for the text, code, figures, and claims. They will verify
these against primary sources, versioned code, protocols, and experiment
records before submission.
