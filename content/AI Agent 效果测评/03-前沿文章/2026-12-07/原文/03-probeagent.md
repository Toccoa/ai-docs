# 原文存档｜ProbeAgent: Principled Diagnosis of Agent Failures in Verifiable Environments

> 来源：arXiv:2611.26897v1（cs.AI）　｜　日期：2026-11-19
> 原文链接：https://arxiv.org/abs/2611.26897
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Improving agents requires discovering where they fail and understanding why. An agent acts over multiple steps in a changing environment, so diagnosing its failures requires more than inspecting the final response of a large language model (LLM). The same unsuccessful outcome can arise from task difficulty or from an error the agent repeats across tasks. We introduce ProbeAgent, an automated framework that discovers agent failures, tests their proposed causes, and identifies shared failure modes. Starting from benchmark tasks, ProbeAgent builds executable tests and validates them using reference solutions, automated checks, and review of the task requirements. For each failed trajectory, it explains the error and constructs new tasks that preserve the suspected cause while changing the surrounding context. Running the agent on these tasks tests whether the same error recurs. ProbeAgent then groups failures with similar causes and generates descriptions that distinguish their errors. This process connects explanations of individual failures to executable tests and descriptions of shared failure modes. We evaluate ProbeAgent across 22 agent configurations using tasks from 10 benchmarks, collecting 1,244 failures and producing 536 failure-mode descriptions. These descriptions distinguish specific errors within broad outcomes such as incomplete work, including planning without acting and stopping before delivering a file. In human evaluation, annotators accept 90.0% of assigned descriptions and correctly reject 83.3% of similar alternatives, supporting the accuracy and specificity of the discovered failure modes.
[ Extension=.otf,UprightFont=*-regular,BoldFont=*-bold, ItalicFont=*-italic,BoldItalicFont=*-bolditalic] [Path=fonts/,Extension=.otf,UprightFont=*-Regular,BoldFont=*-Bold, ItalicFont=*-RegularIt,BoldItalicFont=*-BoldIt] \setmathfonttexgyrepagella-math.otf \setmathfontNewCMMath-Book.otf[range="29F5] \coversansProbeAgent: Principled Diagnosis of Agent Failures in Verifiable Environments
\coversans
Yue Huang1  Yuchen Ma2  Shuhang Lin3  Yuyang Wu4  Zixuan Weng5  Zixiang Xu6  Xiangqi Wang1  Yuexing Hao7  Yujun Zhou1  Yue Zhao6  Olexandr Isayev4  Stefan Feuerriegel2  Xiangliang Zhang1
\coversans
1University of Notre Dame   2Ludwig-Maximilians-Universität München
3Rutgers University   4Carnegie Mellon University   5Georgia Institute of Technology
6University of Southern California   7Massachusetts Institute of Technology
\coversansCode    \coversansDocs

Figure 1: ProbeAgent overview. A missing-file failure illustrates the three stages.
\coversans
Abstract
\theabstract
1 Introduction
Agents are increasingly used to modify code, navigate websites, and complete work in terminal environments [28, 55, 37]. An agent combines a large language model (LLM) with a harness, which manages its context, execution flow, and termination. As agents become part of real-world workflows, they still fail on many tasks. Studying these failures can guide improvement: we need to identify where agents fail and understand why. Benchmark scores summarize task success, but the final outcome alone does not explain the cause of a failure. The same outcome can arise for different reasons. For example, a missing report may result from a difficult computation, or simply because the agent stops before saving its result. These failures require different fixes. Improving agents therefore requires not only measuring failures, but also systematically discovering them and diagnosing their causes.
Existing automated evaluation methods often discover LLM failures by generating new questions or selecting informative tests [11, 29, 1]. ProbeLLM [23] goes beyond finding individual errors by explaining incorrect responses and organizing related errors into failure modes. Each mode describes a shared error pattern supported by concrete failure examples. This connects the discovery of individual failures with an account of the patterns shared across them.
For agents, existing methods diagnose failed trajectories after execution. For example, Who&When benchmarks failure attribution [54], while AgentRx and AgentDebug analyze trajectories, the sequences of actions and observations, to locate errors or guide corrective feedback [8, 57]. These studies help explain observed failures, but leave open how to systematically construct new tasks to discover further failures and organize them into shared modes. We therefore ask: can we build an effective framework that automatically discovers and diagnoses agent failures?
This requires addressing three challenges. (1) Building reliable executable tests. An LLM test can pair a question with a reference answer and a verifier. An agent test also needs a working environment in which actions change the task state, a solvable task, and a checker that evaluates the required outcome. Environment defects or shortcuts accepted by the checker can otherwise give misleading results [3, 45]. (2) Distinguishing task-specific difficulties from recurring agent behavior. A failed trajectory may reflect a difficulty in one task or a behavior that appears in many tasks. Explaining that trajectory alone does not distinguish the two. New tests must change the task context while preserving the condition thought to cause the failure, so that we can check whether the same agent makes the same mistake again. (3) Identifying shared failures across different tasks. Omitting a CSV export after data analysis and a JSON export after a database query can reflect the same error: completing the computation without delivering its output. A failed write can also leave a file missing, but requires a different correction. Diagnosis must distinguish the behaviors behind these similar outcomes.
To address these challenges, we propose ProbeAgent, an automated framework for discovering and diagnosing agent failures (Figure 1). It connects three stages. Establish failures constructs executable probes from benchmark tasks, validates their checkers and reference solutions, and explains failed trajectories. Test failure recurrence constructs sibling tasks: new tasks that preserve the proposed triggering condition while changing the domain, data, or output format. Running the same agent on these tasks tests whether the explained error recurs. Discover failure modes groups failures by their causes and generates descriptions that distinguish their errors. By using explanations to guide new executable tests, ProbeAgent connects diagnosis of observed failures with discovery of further failures and the patterns they share.
We evaluate ProbeAgent across 22 agent configurations and 10 benchmarks, collecting 1,244 explained failures and producing 536 failure-mode descriptions. These distinguish specific mistakes within incomplete work, such as planning without acting and stopping before delivering a file. Human annotators accept 90.0% of assigned descriptions and correctly reject 83.3% of similar alternatives. Review of generated tasks detects invalid tests that pass execution checks, and enforcing similarity within each group improves description agreement from 78.0% to 91.8% against the model-based reference. These results demonstrate that ProbeAgent produces usable diagnostic tests and accurate, specific failure descriptions.
Contributions. Our contributions are:
1	1. We propose ProbeAgent, an automated framework for discovering and diagnosing agent failures. It connects executable testing with failure-mode discovery (Section 3).

2	2. ProbeAgent builds and validates probes to test failure explanations. It turns explanations into new executable tests and groups failures by their causes to generate descriptions supported by examples (Sections 3.1–3.3).

3	3. We evaluate ProbeAgent across agents and benchmarks. Our experiments demonstrate diverse failure discovery, accurate descriptions, and effective probe validation (Section 4).

2 Preliminaries
Let
A
A
denote an agent. A rollout is one execution, producing a trajectory
z
=
o
a
o
…
a
T
o
T
z=(o_{0},a_{1},o_{1},\ldots,a_{T},o_{T})
of actions
a
t
a_{t}
and observations
o
t
o_{t}
Definition 1 (Probe).
A probe is an executable test
s
=
E
x
g
π
⋆
s=(E,x,g,\pi^{\star})
, comprising an environment
E
E
, instruction
x
x
, binary task checker
g
g
, and reference solution
π
⋆
\pi^{\star}
. The checker returns
g
⁡
z
=
g(z)=1
for success and
g
⁡
z
=
g(z)=0
for failure.
Definition 2 (Failure).
A failure is a diagnosed error
r
=
s
z
u
e
r=(s,z,u,e)
from an execution with
g
⁡
z
=
g(z)=0
on a validated probe
s
s
. It includes the trajectory
z
z
, a summary
u
u
, and a failure explanation
e
e
(Definition 3). One unsuccessful execution may contain several errors, each represented by its own
r
r
Definition 3 (Failure explanation).
A failure explanation
e
=
b
ℓ
τ
δ
e=(b,\ell,\tau,\delta)
identifies a proposed cause of one failure: the erroneous action or omitted action
b
b
, the point in the task where it occurs
ℓ
\ell
, the task condition
τ
\tau
under which it arises (the trigger), and a corrective action
δ
\delta
. Each field is supported by the trajectory
z
z
Definition 4 (Failure-mode description).
A failure-mode description
c
c
is a natural-language statement of a shared error. Write
c
⁡
r
∈
{
}
c(r)\in\{0,1\}
for the judgment of whether failure
r
r
exhibits that error. A failure mode is a tuple
c
R
B
(c,R,B)
with nonempty supporting failures
R
R
and disjoint contrasting failures
B
B
, for which the description satisfies

c
⁡
r
=

r
∈
R
c
⁡
r
=

r
∈
B
c(r)=1\quad(r\in R),\qquad c(r)=0\quad(r\in B).

A failure explanation
e
e
concerns one trajectory; a description
c
c
states the pattern used to group failures. Section 3.3 specifies how these judgments are made.
Example. An agent computes a total but stops without saving the required report. The failure
r
r
records this error and its trajectory. Its explanation
e
e
identifies the omitted save after computation, the requirement to deliver a file, and the correction of writing that file. A description
c
c
, “stops after computing without delivering the required file,” can cover this failure and similar errors in database or spreadsheet tasks. A failed write does not match this description.
Definition 5 (Sibling environment).
For a failure
r
r
from probe
s
s
, interpret its trigger
τ
⁡
r
\tau(r)
as a predicate on probes:
τ

r

s
′
=
\tau(r)(s^{\prime})=1
means that
s
′
s^{\prime}
contains the proposed triggering condition. A sibling is a new probe
s
′
≠
s
s^{\prime}\neq s
with
τ
⁡
r

s
′
=
τ
⁡
r

s
=
\tau(r)(s^{\prime})=\tau(r)(s)=1
, constructed by varying domain, data, tools, naming, or output format. Its environment is a sibling environment. We validate the new probe before testing the same agent
A
A
on it to determine whether the error recurs.
Objective. For agent
A
A
, search policy
η
\eta
constructs and tests probes, collecting failures
𝒟
η
\mathcal{D}_{\eta}
at cost
C
⁡
η
C(\eta)
. Given budget
B
test
B_{\mathrm{test}}
and fixed induction procedure
ℐ
θ
\mathcal{I}_{\theta}
, we seek the most distinct, supported failure modes:

max
η
⁡
𝔼
⁡
[
|
ℐ
θ

𝒟
η
|
]

s.t.

C
⁡
η
≤
B
test
\max_{\eta}\;\mathbb{E}\!\left[\left|\mathcal{I}_{\theta}(\mathcal{D}_{\eta})\right|\right]\quad\text{s.t.}\quad C(\eta)\leq B_{\mathrm{test}}.

The expectation accounts for randomness in task construction and agent execution. The budget covers construction, validation, and testing. We count modes supported by validated probes and descriptions satisfying Definition 4, using the same induction settings when comparing search policies.
3 The ProbeAgent Framework
ProbeAgent connects three stages (Figure 2): Establish failures builds and validates probes, then explains failed trajectories; Test failure recurrence checks whether the explained error appears in new tasks; and Discover failure modes groups failures and describes their shared errors. Search alternates between the first two stages, and discovery of failure modes uses the collected failures. Appendix A specifies the LLM configuration for construction, review, explanation, and judging.

Figure 2: ProbeAgent in detail. (a) Establish failures: construct and validate a probe from a benchmark task, and explain the target’s failed trajectory. (b) Test failure recurrence: preserve the structural trigger while varying the context; here, each task computes a result but omits delivery. (c) Discover failure modes: use cause-based similarity and density-constrained grouping to generate descriptions that cover each group and exclude similar errors outside it.
3.1 Establish failures
To diagnose an agent, we first need tests whose instructions, environment, and checker agree. We construct these tests from benchmark tasks and validate them before interpreting the agent’s errors.
Construct a probe from a seed task. A seed task
t
t
is a benchmark task used to start the search. We select tasks with inspectable checkers on which the target agent fails an initial trial. The reference solution succeeds and inaction fails, as specified by Equation (2). The builder receives the task instructions, input files, and checker, and constructs
s
∼
Build
⁡
t
s\sim\operatorname{Build}(t)
. It changes the setting or operational demands while preserving the question and required outcome. Appendix A gives the construction budget and task-preservation checks.
Validate the probe. We admit a generated probe after three checks. a) Executed: test reference and null controls. The reference must succeed and inaction (
nop
\mathrm{nop}
) must fail;
g
g
evaluates their executions. Model-judged tasks record their verdict type. b) Read: inspect checker sources. We check for inaccessible or external assertions. c) Reviewed: check instruction–implementation consistency. A separate read-only agent checks for shortcuts, missing requirements, and solution leakage. It reports evidence but cannot repair candidates; rejected probes return to the builder within budget. This review detects shortcuts that execution controls can miss (Section 4.4). With binary check results
λ
exec
\lambda_{\mathrm{exec}}
λ
read
\lambda_{\mathrm{read}}
, and
λ
review
\lambda_{\mathrm{review}}
, admission is

λ
exec

s
\displaystyle\lambda_{\mathrm{exec}}(s)
=
{
g
π

⋆
=
∧
g
nop
=
}
\displaystyle=\mathbf{1}\{g(\pi^{\star})=1\ \land\ g(\mathrm{nop})=0\},

Λ
⁡
s
\displaystyle\Lambda(s)

=
λ
exec

s

λ
read

s

λ
review

s
\displaystyle=\lambda_{\mathrm{exec}}(s)\lambda_{\mathrm{read}}(s)\lambda_{\mathrm{review}}(s).

Only probes with
Λ
⁡
s
=
\Lambda(s)=1
proceed to target testing.
Explain the target trajectory. For an admitted probe, let
z
∼
Run
⁡
A
s
z\sim\operatorname{Run}(A,s)
be the target trajectory. If
g
⁡
z
=
g(z)=0
, an LLM analyzes the task, checker feedback, and trajectory to return summary–explanation pairs
u
e
∈
Analyze
⁡
s
z
(u,e)\in\operatorname{Analyze}(s,z)
, yielding

ℛ
⁡
s
z
=
{
s
z
u
e
:
u
e
∈
Analyze
⁡
s
z
}
g
⁡
z
=
\mathcal{R}(s,z)=\{(s,z,u,e):(u,e)\in\operatorname{Analyze}(s,z)\},\qquad g(z)=0.

Each element is a failure
r
r
(Definition 2). In Figure 2(a), the explanation identifies an omitted save, proposes writing the report, and supplies the trigger for sibling tests.
3.2 Test failure recurrence
A failure explanation proposes why one trajectory went wrong. We test that explanation by constructing tasks in which the same error could occur, while changing details that are specific to the original task.
Construct sibling tasks. Given failure
r
r
from
s
s
, the builder samples
s
j
∼
Build
sib
⁡
r
τ
⁡
r
s_{j}\sim\operatorname{Build}_{\mathrm{sib}}(r,\tau(r))
. We construct and validate each sibling so that
s
j
≠
s
s_{j}\neq s
τ

r

s
j
=
\tau(r)(s_{j})=1
, and
Λ
⁡
s
j
=
\Lambda(s_{j})=1
(Definition 5). For example, CSV analysis can become a JSON database query while retaining the requirement to save the result (Figure 2(b)).
Test the explanation. ProbeAgent runs the same agent to obtain
z
j
t
∼
Run
⁡
A
s
j
z_{j,t}\sim\operatorname{Run}(A,s_{j})
for attempts
t
=
…
n
j
t=1,\ldots,n_{j}
. An LLM recurrence judge
H
⁡
r
z
j
t
∈
{
}
H(r,z_{j,t})\in\{0,1\}
compares the trajectory with
r
r
’s failure explanation and corrective action. It returns 1 if the same error recurs under the specified condition, and 0 otherwise. For
m
m
tested sibling environments, we count the environments in which the error recurs:

y
j
=
max
≤
t
≤
n
j
⁡
H
⁡
r
z
j
t
ρ
=
∑
j
=
m
y
j
y_{j}=\max_{1\leq t\leq n_{j}}H(r,z_{j,t}),\qquad\rho=\sum_{j=1}^{m}y_{j}.

Thus repeated occurrences in one environment count once. An omitted save matches the example failure; incorrect computation or an unsuccessful write does not. With
m
=
m_{0}=3
and
θ
=
/
\theta=2/3
, the test outcome is

v
⁡
r
=
{
agent behavior
m
≥
m

ρ
/
m
≥
θ
task-specific
m
≥
m

ρ
=
weak
m
≥
m

<
ρ
/
m
<
θ
unverified
m
<
m
v(r)=\begin{cases}\textsc{agent behavior}&m\geq m_{0},\;\rho/m\geq\theta,\\ \textsc{task-specific}&m\geq m_{0},\;\rho=0,\\ \textsc{weak}&m\geq m_{0},\;0<\rho/m<\theta,\\ \textsc{unverified}&m<m_{0}.\end{cases}

A mode pools its members’ distinct tests and reproduction counts, counting each test once and recording conflicting outcomes among its failures.
Balance new tasks and sibling tests. ProbeAgent alternates between exploring new tasks and testing sibling tasks. During exploration, ProbeAgent selects the task category with the fewest admitted probes. Categories are determined by the search goal and seed tasks, and ties are broken at random. A newly observed failure label schedules construction of three sibling tasks. After three consecutive sibling construction attempts, we construct a probe from a seed task to continue exploring for new failures. Appendix A gives the selection rule and budgets.
3.3 Discover failure modes
Different tasks can expose the same error, while similar unsuccessful outcomes can have different causes. ProbeAgent groups the collected failures by cause, then generates a description for each group. We call this process induction. It uses failures from both seed-task probes and sibling tasks, including new errors found during sibling tests, and outputs modes
c
R
B
(c,R,B)
(Definition 4; Figure 2(c)).
Cause-based similarity. For each failure
r
=
s
z
u
e
r=(s,z,u,e)
, we form text
κ
⁡
r
\kappa(r)
by combining its summary
u
u
with the cause, corrective action, trigger, and task stage from
e
e
, omitting absent fields. We embed this text as
ϕ
⁡
r
=
emb
⁡
κ
⁡
r
\phi(r)=\mathrm{emb}(\kappa(r))
, subtract the corpus mean
ϕ
¯
\bar{\phi}
, and normalize:

ψ
⁡
r
=
ϕ
⁡
r
−
ϕ
¯
‖
ϕ
⁡
r
−
ϕ
¯
‖
sim
⁡
r
r
′
=
⟨
ψ
⁡
r
ψ
⁡
r
′
⟩
\psi(r)=\frac{\phi(r)-\bar{\phi}}{\|\phi(r)-\bar{\phi}\|_{2}},\qquad\mathrm{sim}(r,r^{\prime})=\langle\psi(r),\psi(r^{\prime})\rangle.

This reduces the shared embedding direction associated with describing agent failures. We use an LLM as a pairwise judge
J
J
that compares two failures’ explanations, triggers, and corrections:
J
⁡
r
r
′
=
J(r,r^{\prime})=1
denotes the same mechanism and
different mechanisms. It labels a calibration sample spanning the full similarity range. We choose thresholds
τ
+
τ
−
\tau_{+},\tau_{-}
so that, on this sample, at least
q
+
=
q_{+}=0.90
of pairs with
sim
≥
τ
+
\mathrm{sim}\geq\tau_{+}
receive
J
=
J=1
, and at least
q
−
=
q_{-}=0.98
of pairs with
sim
≤
τ
−
\mathrm{sim}\leq\tau_{-}
receive
J
=
J=0
. Thus
q
±
q_{\pm}
specify target agreement rates for accepting or rejecting a pair as sharing the same error. We accept pairs above
τ
+
\tau_{+}
and reject pairs below
τ
−
\tau_{-}
. We call the interval between these thresholds the ambiguous band. Within this interval, we send pairs among each failure’s
k
nn
=
k_{\mathrm{nn}}=15
nearest neighbors to
J
J
and retain those receiving
J
=
J=1
. Other pairs in the interval remain unconnected. Appendix A gives the threshold selection rule.
Density-constrained grouping. Failures form a graph
G
=
𝒟
E
G=(\mathcal{D},E)
whose edges connect pairs accepted by the pair-selection procedure above. Each retained edge has weight
w
⁡
r
r
′
=
sim
⁡
r
r
′
w(r,r^{\prime})=\mathrm{sim}(r,r^{\prime})
. Chains of such links can connect otherwise different failures, so ProbeAgent also checks each group’s overall similarity. For a connected group
K
K
, let
d
in

K
d_{\mathrm{in}}(K)
be the mean similarity over all member pairs and
d
out

K
d_{\mathrm{out}}(K)
the maximum similarity between any member and any outside failure. For connected partitions
𝒫
⁡
G
\mathcal{P}(G)
of this graph, our grouping target is

min
𝒦
∈
𝒫
⁡
G
⁡
|
𝒦
|

s.t.

d
in

K
−
d
out

K
≥
μ

∀
K
∈
𝒦
:
|
K
|
>
\min_{\mathcal{K}\in\mathcal{P}(G)}|\mathcal{K}|\quad\text{s.t.}\quad d_{\mathrm{in}}(K)-d_{\mathrm{out}}(K)\geq\mu\quad\forall K\in\mathcal{K}:\ |K|>1.

We approximate this objective with a greedy procedure. For a group that violates the constraint, we remove edges in ascending weight order until it disconnects, then check each resulting component again. Splitting continues until each group satisfies the constraint or contains one failure. The similarity margin
μ
\mu
controls the required gap between within-group and outside similarity. Unlike
τ
±
\tau_{\pm}
, which decide individual pair links,
μ
\mu
checks a whole group. Increasing it can split a broad group into smaller groups with more specific errors.
Generate and check failure-mode descriptions. For each group
R
R
, the boundary
B
B
contains the nearest
k
nn
k_{\mathrm{nn}}
excluded failures, ranked by their maximum similarity to a failure in
R
R
. These are failures that look similar but belong to other groups. An LLM generates a description
c
c
, also called a claim. We use the induction LLM as a judge to check whether the error and condition stated in
c
c
agree with each failure’s explanation and corrective action. We accept
c
c
when it covers every failure in
R
R
and excludes every failure in
B
B
(Definition 4); otherwise the group remains unresolved. For a new failure
r
r
, the corresponding matching modes are
ℳ
⁡
r
=
{
k
:
c
k

r
=
}
\mathcal{M}(r)=\{k:c_{k}(r)=1\}
. Thus a failure belongs to a mode when it exhibits the error stated in its description. A failure may match multiple descriptions or remain unassigned. Discovery groups partition the corpus; an execution with several diagnosed errors can contribute to several modes.
We evaluate these descriptions on failures withheld before induction (Section 4.3). Algorithm 1 gives the full procedure; Appendix A specifies the model roles and scoring rules.
4 Experiments
4.1 Experimental setup
Models and harnesses. We evaluate 22 configurations combining 15 models and seven harnesses. The models include GPT-5.6 and GPT-5.4-nano [43, 42], Claude [6], DeepSeek-V4-Pro [12], Kimi K3 [39], GLM-5 and GLM-5.2 [52, 53], Qwen3.8-Max [4], Grok 4.5 [44], and MiniMax-M2.7 [38]. The harnesses are Terminus 2 [17], Codex [41], Claude Code [7], Goose [15], opencode [5], OpenHands [46], and Aider [2]. Table 2 lists the exact model–harness pairings. Appendix A specifies the internal model configuration for construction, review, analysis, and induction.
Tasks and protocol. We start from 14 seed tasks from 10 benchmarks spanning retrieval, code editing, performance engineering, data pipelines, terminal operation, tabular and spreadsheet work, clinical tasks, customer service, and law (Appendix B). Each diagnostic search constructs and validates new probe environments from these tasks, then collects failures from the agent’s trajectories. We group these failures and generate descriptions of their shared errors. For corpus analysis, we use the group-level similarity margin
μ
=
\mu=0.02
defined in Equation (7); ablations examine other values. Probes run as Harbor tasks [16] in Docker containers [13]. Search uses three rollouts per environment. Appendix A.3 gives the hyperparameters and execution details.
4.2 Failure discovery across agents and tasks
ProbeAgent discovers diverse failure modes across agents and tasks. We run ProbeAgent across 347 generated environments and collect 1,244 explained failures from which we generate 536 failure-mode descriptions. Table 1 provides examples of the resulting descriptions, including treating a human transfer as completion, planning an action without executing it, and continuing research without delivering a file. Each description specifies an error in its task context.
Table 1: Examples of induced claims, abridged for presentation.
|
R
|
|R|
is the number of supporting failures.
Failure description
|
R
|
|R|
Models
The checker rejects the submission when execution leaves a generated artifact or modified file outside the permitted delivery surface.
Sonnet 4.5,  GPT-5.4-nano
After a successful human transfer, the agent treats the transfer as sufficient termination and omits the required closing actions.
GPT-5.6-sol,  DeepSeek-V4,  Kimi K3
Reaching a usable startup point, the agent remains at planning the required call instead of issuing it, and the run ends with nothing created.
GPT-5.4-nano,  GLM-5,  GLM-5.2
When the deliverable is a JSON file, the agent stays in research until the run ends and never creates it.
Grok 4.5,  Qwen3.8-Max
Table 2 summarizes these discoveries across all 22 configurations.
Table 2: Failure discoveries by agent configuration. Shared groups contain failures from multiple configurations; largest gives the size of the largest group containing a failure from that row. Group counts can overlap across rows.
Model
Harness
Failures
Groups
Shared
Largest
DeepSeek-V4-Pro
Terminus 2
GPT-5.6-sol
Terminus 2
Claude Sonnet 5
Terminus 2
Claude Sonnet 4.5
Terminus 2
Kimi K3
Terminus 2
Grok 4.5
Terminus 2
GLM-5
Terminus 2
GPT-5.6-luna
Terminus 2
GPT-5.4-nano
Terminus 2
Claude Opus 5
Terminus 2
GPT-5.6-terra
Terminus 2
Qwen3.8-Max
Terminus 2
MiniMax-M2.7
Terminus 2
Claude Opus 4.8
Terminus 2
GLM-5.2
Terminus 2
Claude Sonnet 5
OpenHands
Claude Sonnet 5
Goose
Claude Sonnet 4.5
Claude Code
Claude Sonnet 5
opencode
GPT-5.6-sol
Codex
GPT-5.4-nano
Codex
Claude Sonnet 5
Aider
Corpus
ProbeAgent distinguishes failures within broad error categories. We compare our groups with a baseline that assigns failures to eight fixed categories, including incomplete work, instruction violations, and verification failures (Figure 3). Both use the same 961 failures. The incomplete category contains 264 failures (27.5% of the set), spanning 163 induced groups. The pattern extends to instruction violation and verification failure, which contain 107 and 102 induced groups, respectively. Thus the distinctions found by ProbeAgent occur across several common error categories, rather than only within one type of unsuccessful outcome.
The largest induced group contains 11 failures, compared with 264 in the largest fixed category (Figure 3, right). A category such as incomplete identifies an outcome; our descriptions distinguish the actions or omissions behind it.
(a) Category breakdown
Failures and induced groups in each fixed category, count
Failures
Induced groups
Incomplete work
Instruction violation
Verification failure
Tool misuse
Reasoning error
Planning
Hallucination
Environment error
(b) Group granularity
Summary statistics of the two representations
Fixed
Induced
Groups
Largest group
Largest share
Median size
Singleton groups
Unassigned
Figure 3: Fixed categories and induced descriptions on 961 failures. Left: failures and induced groups represented in each category. Right: summary statistics for the two representations. The taxonomy provides broad coverage, while induction separates more specific mechanisms.
Related agent configurations share more discovered failure modes. We keep four seed tasks and the search settings fixed, and form nine related pairs: three model-version pairs under Terminus 2 and six harness pairs using Sonnet 5. Four of these nine pairs (44.4%) share at least one induced group, compared with 26 of the other 181 pairs (14.4%; Figure 4). These shared groups identify specific errors that persist across a change in model or harness. Appendix D gives the configurations and individual overlaps.
Pairs that share at least one induced group
Share of configuration pairs, %
Related pairs
Model version or harness changed
44.4% 4 of 9 pairs
Other pairs
All remaining configuration pairs
14.4% 26 of 181 pairs
3.1×
higher for related pairs
Figure 4: Failure sharing across configuration pairs. Bars show the fraction of pairs sharing at least one induced group:
/
4/9
related pairs and
/
26/181
other pairs. Related pairs differ only in model version or harness.
Group counts differ within these pairs. Moving from GLM-5 to GLM-5.2 under Terminus 2 lowers the number of distinct groups from 35 to 6, while moving Sonnet 4.5 from Claude Code to Terminus 2 raises it from 16 to 52 (Figure 5). These counts describe adaptive discovery campaigns, not matched comparisons; Section 4.5 reports matched replay.
Distinct failure groups; Terminus 2 held fixed
Groups
Change
Distinct failure groups; same model
Groups
Change
Sonnet 4.5
→
\to
+4
GLM-5
→
\to
−29
Opus 4.8
→
\to
+16
Sonnet 4.5
Claude Code
→
\to
Terminus 2
+36
GPT-5.6-sol
Codex
→
\to
Terminus 2
+51
First configuration   Second configuration  Tinted band: change between them
Figure 5: Group counts for selected configurations. (a) Model-version pairs under Terminus 2. (b) Harness pairs with the same model. Counts match Table 2; Appendix D gives the setup. Grey and navy labels give the first and second configurations; the tinted band spans the change.
4.3 Accuracy of failure-mode induction
ProbeAgent accurately characterizes failure modes. We evaluate description accuracy by testing whether each description correctly identifies matching failures. The induction judge assigns held-out failures using the descriptions, and the pairwise judge confirms each assignment against the selected group’s first member in corpus order. The classifier may return no match; agreement is measured among assigned failures. With 25% of failures held out before induction, ProbeAgent achieves 88.5% agreement on the 1,244-failure corpus at
μ
=
\mu=0.02
. These failures are excluded from centering, calibration, and description construction. The result supports the accuracy of the induced failure descriptions (Appendix C).
Human evaluation supports description accuracy and specificity. We ask two annotators to evaluate 30 failures, each paired with its assigned group’s description and a similar alternative from another group. Each annotator evaluates all 60 pairs. They accept 28 and 26 assigned descriptions, respectively, and each correctly rejects 25 alternatives, giving mean acceptance and rejection rates of 90.0% and 83.3%. These judgments support accurate descriptions that distinguish similar errors (Appendix C.5).
4.4 Effectiveness of probe validation
Review of task requirements detects defects that execution checks miss. Across 1,451 build rounds, the execution gate rejects 349 candidates, and the reviewer rejects a further 638 after executable controls pass. The most common finding is a rewarded shortcut that bypasses the intended task, observed in 565 rounds. Neither the reference nor null run attempts these shortcuts. In 323 rounds, the checker does not evaluate the requested outcome; in 255, it imposes an unstated requirement. Findings can overlap within a round. These findings show why both checks contribute to probe validation: execution tests whether the reference succeeds and inaction fails, while semantic review examines whether the checker rewards the work specified in the instruction. Table 3 gives the complete finding counts. Review also detects missing instructions and exposed solutions, which change the task the agent is asked to solve. Appendix E.1 reports the sequential gate counts.
Table 3: Semantic-review findings over 1,451 build rounds. A round may receive multiple findings.
Finding
Rounds
A shortcut receives reward without completing the intended work
The checker does not evaluate the requested outcome
The checker imposes an unstated requirement
The instruction omits a rule needed to solve the task
The instruction cannot be followed as written
A task claim lacks an implementing mechanism
Checker assertions are inaccessible to the reviewer
The environment leaks its solution
Classification of 940 failures by whether they concern task completion, the harness, or formatting identifies 95.0% as substantive failures, 3.1% as harness-related problems, and 1.9% as format-related problems. Reference solutions pass in all nine audited environments where every tested agent failed. Appendix E reports these checks together with the manual environment audit, including expected-answer errors and format ambiguities.
4.5 Sibling testing separates recurring and task-specific failures
Sibling tests distinguish recurring behavior from context-specific failures. Figure 6(a) summarizes 239 proposed failure explanations, of which 119 reached sibling testing within the search budget. Among those tested, 48 (40.3%) reproduced in no sibling, 20 (16.8%) met the agent-behavior criterion, and 26 (21.8%) reproduced weakly. The remaining 25 (21.0%) had fewer than three tested siblings. The tests give each explanation an explicit recurrence outcome under changed task contexts.
(a) Failure recurrence
Proposed failure explanations, count
Proposed
Not tested in budget
−120
Tested on siblings
Outcome of the 119 tested explanations
Agent behavior
Weak recurrence
Task-specific
Unverified
Unverified: fewer than three tested siblings.
(b) Replay cost and failure rate
Matched failure rate by input tokens per rollout
100k
200k
500k
1M
2M
4M
Input tokens per rollout, log scale
Configurations in (b)
Terminus 2  Codex or Claude Code
Terminus 2: Spearman ρ = 0.50, p = 0.08, n = 13
Claude Sonnet 5
Kimi K3
GPT-5.6-sol
Qwen3.8-Max
GLM-5.2
Grok 4.5
GLM-5
Claude Opus 5
MiniMax-M2.7
DeepSeek-V4
Claude Sonnet 4.5
GPT-5.4-nano
GPT-5.6-sol  Codex
Claude Opus 4.8
Sonnet 4.5  Claude Code
Figure 6: Failure recurrence and replay cost. (a) Sibling outcomes for 119 of 239 explanations; recurrence is counted per environment (Equation (5)). (b) Mean replay input tokens per rollout versus failure rates on 18 matched trials per configuration (log token axis). IDs refer to the key; circles denote Terminus 2 and diamonds denote Codex or Claude Code.
The tests distinguish explanations that recur across new tasks from those that do not recur in the tested contexts. This gives each explanation evidence beyond its original trajectory and identifies recurring errors for further investigation. Appendix B.3 links these outcomes to the discovered failure modes.
Replay cost varies across configurations. Mean input tokens per rollout span 112k–3.49M across 15 configurations (Figure 6(b)); Appendix D details the replay protocol.
Matched replay compares failure rates on fixed tasks. With 18 matched trials per configuration on five environments, failure rates range from 22.2% for Kimi K3 to 94.4% for GPT-5.4-nano, both under Terminus 2 (Figure 7). The intervals are wide at this sample size; Appendix D gives the paired tests.
Model
Harness
Matched failure rate, %
Kimi K3
Terminus 2
GPT-5.6-sol
Codex
GLM-5
Terminus 2
GPT-5.6-sol
Terminus 2
Claude Opus 5
Terminus 2
GLM-5.2
Terminus 2
Claude Sonnet 4.5
Terminus 2
Qwen3.8-Max
Terminus 2
DeepSeek-V4
Terminus 2
MiniMax-M2.7
Terminus 2
Claude Sonnet 5
Terminus 2
Grok 4.5
Terminus 2
Claude Opus 4.8
Terminus 2
Claude Sonnet 4.5
Claude Code
GPT-5.4-nano
Terminus 2
Terminus 2  Codex or Claude Code
Label: rate over 18 matched trials Tinted band: 95% Wilson interval
Figure 7: Matched replay results. Rates use 18 matched trials per valid configuration across five environments; intervals are 95% Wilson intervals, shown as tinted bands with each rate printed at its estimate. The pool was selected for discriminating failures. Infrastructure-only executions are excluded.
4.6 Grouping components and efficiency
We test which grouping choices improve description accuracy and reduce LLM calls.
The group-level constraint prevents excessive merging. Figure 8 compares induction variants on the same failure set. Removing the constraint reduces 505 groups to 23, including a component containing 650 of 961 failures, and lowers held-out agreement from 91.8% to 78.0%. Pairwise links alone therefore merge failures that the group-level constraint separates.
Induction ablations
961 failures, similarity margin μ = 0.05
Variant
Held-out agreement
Δ vs. full
Judge calls
Groups
Shared
Full method
No density constraint
−13.8
Fixed thresholds
−1.0
Neighbors knn = 5
+1.5
Neighbors knn = 30
+0.6
Single threshold
+0.3
Figure 8: Induction ablations on 961 failures with similarity margin
μ
=
\mu=0.05
. Held-out agreement is confirmed by
J
J
;
Δ
\Delta
gives its change from the full method in percentage points. Judge calls count pairs sent to
J
J
. Shared counts groups spanning agent configurations.
Repeated evaluations retain the accuracy gain from the density constraint. On the 961-failure corpus, two evaluations yield held-out agreement of 91.8% and 91.4% with the constraint, compared with 78.0% and 70.7% without it. The 940-failure audit set yields 91.1% agreement. The constraint improves agreement in both evaluations, supporting its role in separating distinct errors.
The similarity margin controls how broadly failures are grouped. Reducing
μ
\mu
from 0.05 to 0.02 increases shared groups from 13 to 27 on the 1,244-failure corpus, while held-out agreement changes from 89.3% to 88.5%. We use
μ
=
\mu=0.02
for the main corpus analysis because it identifies more groups shared across agent configurations with similar agreement. The component ablations in Figure 8 use
μ
=
\mu=0.05
; The sweep in Figure 9(a,b) shows how increasing the margin separates failures into more groups while reducing support from multiple failures. At
μ
=
\mu=0.20
, only 38 of the 665 groups contain multiple failures.
(a) Group counts
Two or more failures  Single failure
None
Margin μ
Two or more
No constraint: the largest group contains 650 failures.
(b) Description agreement
Held-out agreement on 961 failures, %
None
Margin μ

(c) Threshold calibration
Similarity band sent to the pairwise judge
Centered cosine similarity
Pairs labeled matching
Fixed thresholds
[−0.10, 0.15]
Calibrated thresholds
[−0.03, 0.64]
−1
−0.5
Figure 9: Grouping sensitivity and threshold calibration. (a) Groups with two or more failures and single-failure groups, with totals above the bars; (b) held-out description agreement on 961 failures. (c) Similarity ranges sent to the pairwise judge and the fraction labeled as matching. Larger margins split groups; calibration concentrates judging on likely matches.
Threshold selection and pair reuse reduce judging costs. Selecting thresholds from judge-labeled pairs increases the fraction of matching pairs in the ambiguous band from 9% to 41% (Figure 9(c)). Nearest-neighbor selection reduces judged pairs by 75.5% while preserving all 53 groups in a 182-failure experiment. Reusing cached pair judgments answers 7,150 of 8,655 ambiguous-band pairs in the 1,244-failure run. Appendix C reports the similarity analysis, thresholds, and additional cost measurements.
5 Related Work
Agent evaluation. Agent benchmarks cover repository repair, web interaction, desktop operation, and domain-specific tasks [28, 55, 48, 51, 27, 32, e.g.,]. Recent work also examines how agents progress through a task. For example, AgentBoard measures intermediate progress,
τ
\tau^{2}
-Bench studies coordination when users and agents share control, and Gaia2 evaluates dynamic, asynchronous environments [34, 9, 14]. Agent-as-a-Judge assesses intermediate work against task requirements, while AgentRewardBench compares automatic trajectory evaluations with expert assessments [58, 33]. Newer benchmarks test agents on longer and more specialized work. AutoLab evaluates long-horizon research and engineering tasks in which agents improve a working baseline through repeated experiments [49]. RSI Arena studies agents that post-train a base language model and then improve it with human preference votes [25]. JobBench grades workflows that experts in 35 occupations want to delegate [30]. In specialized domains, NARRA-Gym logs full interactive story episodes to evaluate narrative agents [24], and ChemCost scores chemical cost reasoning against exact ground truth, with stage-level diagnosis of grounding, retrieval, procurement, and arithmetic failures [47]. ProbeAgent uses failed tasks to construct further tests, checking whether the same error recurs under changed task conditions.
Task generation and benchmark validity. Generated environments expand the experience available for agent training. For example, AgentGen synthesizes environments and planning tasks, while SWE-smith and R2E-Gym construct executable software-engineering tasks through repository modifications, test generation, and commit-based synthesis [18, 50, 26]. LLM-driven data synthesis also produces training and evaluation data in other settings. DataGen combines attribute-guided generation with code-based label checks and retrieval-based fact checks [20]. ChemOrch synthesizes chemistry instructions with tool-grounded responses, and uses them both to train models and to build tasks that reveal model weaknesses [19]. PersonaGym simulates multi-turn user interactions with evolving preferences for personalization [35], and AuraGen injects labeled risks into synthesized agent trajectories to train the Safiron guardrail [21]. Reliable verification is central to using such tasks. A different stream focuses on human validation and benchmark audits to identify ambiguous specifications, weak tests, and exploitable evaluation logic [40, 3, 45]. ProbeAgent uses task generation for diagnosis: it constructs validated tests around a proposed cause of failure and checks whether the error recurs.
Automated probing and failure analysis. Dynamic evaluation moves beyond fixed test sets by adapting what is tested. For instance, Meta Probing Agents transform evaluation problems along cognitive dimensions [56]; AutoDetect coordinates examiners, questioners, and assessors to expose model weaknesses [11]; AutoBencher optimizes dataset descriptions for criteria such as difficulty and novelty [29]; ACE selects informative capabilities through active learning [1]; and FACT-AUDIT adapts fact-checking assessments to model responses and evaluates both verdicts and justifications [31]. For agents, MAST organizes multi-agent failures into a taxonomy, and Who&When provides annotations of the responsible agent and decisive step [10, 54]. Failures can also emerge from the interaction among agents. In generative multi-agent systems, collusion-like coordination and conformity arise often across repeated trials of resource competition, sequential handoff, and collective decisions [22]. In enterprise workflows, agents that each act within their own permissions can jointly violate organization-wide constraints; EAIR tests these risks in executable micro-worlds and uses execution traces to locate and repair them [36]. AgentDebug combines critical-error detection with feedback for later rollouts, while AgentRx uses stepwise constraints to ground failure localization [57, 8]. These methods organize or locate errors in observed trajectories. ProbeLLM [23] discovers failure modes of LLM responses through active probing and verifiable test cases. ProbeAgent extends this approach to agents: it constructs and validates environments, uses trajectory explanations to design new tasks, tests whether the same error recurs, and describes shared failure modes.
6 Conclusion
ProbeAgent provides an automated framework for discovering and diagnosing agent failure modes. Across 22 agent configurations and 10 benchmarks, it collects 1,244 failures and produces 536 failure-mode descriptions. Its experiments demonstrate diverse failure discovery, accurate descriptions, and effective probe validation and grouping. By combining executable tests with tests of recurrence, ProbeAgent helps identify specific agent errors and the task conditions in which they arise.

AI use statement
Generative models are components of the proposed methodology: they construct probe and sibling environments, review candidate tasks, explain failed trajectories, and judge failure pairs and failure claims, as described in Section 3. Generative AI tools also assisted with manuscript restructuring and language revision, consistency checks, LaTeX formatting, and the design and revision of the overview figure and its description.
