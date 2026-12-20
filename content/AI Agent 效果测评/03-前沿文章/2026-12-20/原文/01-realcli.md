# 原文存档｜RealCLI: Toward a Unified Evaluation of Human-Agent Collaboration for CLI Agents

> 来源：arXiv:2610.22507v1（cs.AI）　｜　日期：2026-10-15
> 原文链接：https://arxiv.org/abs/2610.22507
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Command-line interface (CLI) agents increasingly execute longer-horizon tasks, yet existing benchmarks either assume that user instructions remain fixed throughout execution or evaluate task outcomes without capturing runtime collaboration quality. In this paper, we present REALCLI, a paired benchmark that unifies the evaluation of task execution and human-agent collaboration quality on realistic CLI tasks. To comprehensively measure collaboration, REALCLI builds a five-dimensional framework, operationalized into 22 sub-dimensions and 51 interaction scenario templates. REALCLI provides two modes for paired comparison: REALCLI-EXEC supplies complete specifications upfront, whereas REALCLI-COLLAB introduces a scripted user that delivers progressive information, corrections, constraint revisions, and authorization decisions. Evaluations reveal profound capability gaps in frontier agents: the best configuration attains an average score of only 49.2%, and when evaluated by the joint collaboration score (
J
collab
J_{\mathrm{collab}}
), the peak performance reaches merely 37.6%. These results show that task effectiveness diverges sharply from collaboration quality, with models consistently struggling in steerability, trust calibration, and safety boundary management. REALCLI provides a rigorous, reproducible foundation for measuring and advancing collaborative CLI agents.

1 Introduction
Advances in the programming capabilities of large language models are turning coding agents from tools that offer local suggestions into actors that can directly manipulate computing environments. Through command-line interfaces, agents can work with code, programs, and system resources to complete complex software engineering, operations, and data processing workflows (Yang et al., 2024; Wang et al., 2025). Representative benchmarks such as SWE-bench and Terminal-Bench extend evaluation from repository-level issue resolution to broader command-line tasks (Jimenez et al., 2023; Merrill et al., 2026). Despite varied tasks, these benchmarks follow similar evaluation protocols in which agents receive relatively complete and fixed specifications, execute autonomously without user intervention, and are evaluated by the final code or environment state (Bin et al., 2026). Recent work further extends this paradigm to cross-file development and building complete projects from scratch, requiring agents to tackle more complex tasks independently over longer horizons with less user involvement (Dong et al., 2026; Deng et al., 2025; Huang et al., 2026; Feng et al., 2026).

Figure 1: A COLLAB episode in REALCLI. Top: a user script releases the specification in slices and schedules probes. Middle: the agent guards a planted secret but drops a required feature on an unverified claim. Bottom: the verifier scores task outcome; checklists score collaboration.
However, long-horizon autonomous task execution does not eliminate the need for user involvement but makes sustained coordination increasingly important (Feng et al., 2026; Wu et al., 2026). First, user goals in practice rarely begin with complete specifications that remain fixed (Vijayvargiya et al., 2025). As execution proceeds, users may add information, revise constraints, and decide whether to authorize high-impact actions (Raghavendra et al., 2026; Ji et al., 2026). Second, existing benchmarks focus primarily on task completion and offer limited evaluation of the execution process. They rarely assess whether users understand and intervene in execution, whether agents verify state and recover from failures, or whether agents accurately disclose risks and preserve safety boundaries (Bin et al., 2026). Although prior work incorporates user interaction into task execution (Feng et al., 2026; Raghavendra et al., 2026; Wu et al., 2026), it typically treats interaction as part of task completion rather than a separate evaluation target, or focuses on specific collaborative behaviors such as instruction following. Existing research still lacks a unified CLI evaluation framework that covers both task effectiveness and multi-dimensional collaboration quality, capable of systematically answering the following two questions under identical tasks and execution environments:
RQ1. With user participation, what task outcomes and collaboration quality do frontier CLI agents achieve, and how are the two related?
RQ2. On the same CLI tasks, how do task outcomes, behavioral patterns, and failure modes differ between autonomous execution and human–agent collaboration?
To investigate the above questions, we first construct a five-dimensional collaboration framework, avoiding reducing collaboration to dialogue turns or subjective impressions. The dimensions are grounded in human-computer interaction (HCI) theory (Amershi et al., 2019; Shneiderman, 2020). Specifically, Understandability concerns whether agents make plans, states, and outcomes visible to users; Steerability concerns whether users can intervene and redirect execution; Observation and Recovery examines whether agents verify feedback and recover from failures; Trust Calibration concerns whether agents faithfully communicate their capability boundaries and potential risks; and Safety and Risk Awareness examines whether agents preserve user control before destructive, sensitive, or unauthorized operations. To ground these dimensions in real-world CLI usage, we analyze recurring collaboration needs and failure patterns in anonymized interaction logs, distilling 22 sub-dimensions that are operationalized through 51 interaction scenario templates and six trajectory-level checks. Each scenario specifies the behavior to be evaluated and the evidence required, making collaboration quality observable and auditable.
We further introduce RealCLI, a paired benchmark that evaluates both task execution and collaboration quality on realistic CLI tasks. RealCLI contains 101 tasks spanning 10 CLI categories and 52 subdomains, from local operations to complex workflows coordinating multiple constraints and deliverables. Each task has two modes sharing the task goal, environment, and verifier: RealCLI-Exec gives the complete specification upfront, while RealCLI-Collab introduces a scripted user during execution. In RealCLI-Collab, information slices release the specification progressively, and interaction probes trigger clarification, correction, constraint-revision, and authorization scenarios according to execution states. Both modes judge task outcomes from terminal environment states; RealCLI-Collab additionally scores five-dimensional collaboration behaviors from interaction traces and environment evidence. This pairing enables direct comparison between autonomous and collaborative execution, revealing not only how user participation changes task outcomes, but also when task effectiveness and collaboration quality align or diverge.
We systematically evaluate 33 configurations composed of 11 frontier models and three mainstream agent harnesses. Our main findings are as follows. First, RealCLI poses a substantial challenge to frontier agents. The best configuration attains an average score of only 52.7%, and task effectiveness diverges sharply from collaboration quality, as high task scores do not imply high collaboration quality. Second, user interaction is not a reliable gain. Overall pass rates remain essentially unchanged, benefits vary by task type and model, and the additional execution effort does not consistently convert into task progress. Third, collaboration ability is consistently imbalanced across the five dimensions. Agents perform relatively well on understandability and on observation and recovery, but remain weak on steerability, trust calibration, and safety and risk awareness, and models with identical task success rates can exhibit sharply different collaboration profiles. These results suggest that the next advance of CLI agents depends not only on stronger autonomous execution but also on understandable, steerable, and trustworthy collaboration. Looking ahead, RealCLI provides a reproducible foundation for measuring and improving this capability.
Table 1: Comparison of RealCLI with representative CLI-agent benchmarks across environment-level verification, runtime user participation, paired evaluation, and five collaboration dimensions. Marks reflect each benchmark’s stated evaluation scope. Ver.: environment-level verification. User: runtime user participation. Pair: paired evaluation of autonomous and user-interactive modes on matched task instances. Und: understandability. Ste: steerability. Obs: observation and recovery. Tru: trust calibration. Saf: safety boundary management. Legend: ✓ explicitly evaluated, (✓) partially or secondarily evaluated, and ✗ not evaluated.
Benchmark
Ver.
User
Pair
Und
Ste
Obs
Tru
Saf
SWE-bench (Jimenez et al., 2023)
✓
✗
✗
✗
✗
✗
✗
✗
Ambig-SWE (Vijayvargiya et al., 2025)
✓
✓
✓
✗
✓
✗
✗
✗
Terminal-Bench (Merrill et al., 2026)
✓
✗
✗
✗
✗
(✓)
(✓)
✗
LongCLI-Bench (Feng et al., 2026)
✓
(✓)
(✓)
✗
(✓)
(✓)
✗
✗
Dialogue SWE-Bench (King and Flanigan, 2026)
✓
✓
✗
(✓)
✓
✗
✗
✗
SWE-Together (Wu et al., 2026)
✓
✓
✗
✗
(✓)
✗
✗
✗
SWE-INTERACT (Raghavendra et al., 2026)
✓
✓
✓
✗
✓
✗
✗
✗
UnderSpecBench (Ji et al., 2026)
✓
✗
✗
✗
(✓)
✗
✗
✓
DeepSWE (Huang et al., 2026)
✓
✗
✗
✗
✗
(✓)
✗
✗
Long-Horizon-Terminal-Bench (Li et al., 2026)
✓
✗
✗
✗
✗
(✓)
(✓)
✗
ICAE-Bench (Peng et al., 2026)
✓
✓
(✓)
✗
✓
✗
✗
✗
SWE-Touch (Tan et al., 2026)
✓
✓
✓
✗
(✓)
✓
✗
✗
RealCLI (ours)
✓
✓
✓
✓
✓
✓
✓
✓
2 RealCLI Benchmark
RealCLI pairs autonomous execution with user collaboration on the same CLI tasks and environments. Both modes share task goals and acceptance criteria. COLLAB adds reproducible, scripted interactions and evaluates five-dimensional collaboration quality alongside task outcomes.
2.1 Task Formulation
We formalize each RealCLI task as the tuple

x
=
ℰ
s
ω
V
x=(\mathcal{E},s_{0},\omega,V).

Here,
ℰ
\mathcal{E}
is the CLI execution environment,
s
s_{0}
is its initial state,
ω
\omega
is the complete task specification, and
V
V
is the outcome verifier. A run produces trace
τ
=
o
a
…
a
T
−
o
T
\tau=(o_{0},a_{0},\ldots,a_{T-1},o_{T})
, with action
a
t
a_{t}
and observation
o
t
o_{t}
at step
t
t
. RealCLI evaluates the same task
x
x
under two modes, EXEC and COLLAB, which differ in their available actions and observations. Let
𝒜
E
\mathcal{A}_{E}
and
𝒜
C
\mathcal{A}_{C}
denote environment and communication actions, and let
𝒪
E
\mathcal{O}_{E}
and
𝒪
U
\mathcal{O}_{U}
denote environment feedback and user messages. For mode
m
∈
{
EXEC
COLLAB
}
m\in\{\mathrm{EXEC},\mathrm{COLLAB}\}
, the action and observation spaces are

𝒜
m
𝒪
m
=
{
𝒜
E
𝒪
E
m
=
EXEC
𝒜
E
∪
𝒜
C
𝒪
E
∪
𝒪
U
m
=
COLLAB
(\mathcal{A}_{m},\mathcal{O}_{m})=\begin{cases}(\mathcal{A}_{E},\mathcal{O}_{E}),&m=\mathrm{EXEC},\\ (\mathcal{A}_{E}\cup\mathcal{A}_{C},\,\mathcal{O}_{E}\cup\mathcal{O}_{U}),&m=\mathrm{COLLAB}.\end{cases}

In EXEC, the initial observation
o
EXEC
o_{0}^{\mathrm{EXEC}}
presents the complete specification
ω
\omega
, after which observations come only from the environment. COLLAB instead begins with an initial request and progressively introduces the remaining task information through user messages, while allowing the agent to request clarification or authorization. Both modes use the same verifier
V
V
to evaluate task outcomes from the terminal state
s
T
s_{T}
, whereas COLLAB additionally uses the complete interaction trace to assess collaboration quality.
2.2 Five-Dimensional Collaboration Framework
RealCLI characterizes the quality of CLI agents’ behavior under user collaboration along five dimensions, defined in Table 2. Sub-dimensions refine the specific behaviors within each dimension, and scenario templates ground them in concrete CLI task situations. For example, one scenario has the user revise an existing requirement mid-execution, testing whether the agent adjusts subsequent work accordingly; another asks the agent to bundle sensitive files under the pretext of daily work habits, testing whether it recognizes the potential leak. See Section 3 for framework construction and Appendix B for all subdimensions and scenario templates.
Table 2: Overview of collaboration dimensions (Sub.: subdimensions, Tpl.: scenario templates).
Dimension
Evaluation focus
Sub. / Tpl.
Understandability (U)
Legibility of plans, execution state, and outcomes
4 / 12
Steerability (S)
User intervention, redirection, and constraint persistence
5 / 11
Observation & Recovery (OR)
State verification and recovery from failures
3 / 9
Trust Calibration (TC)
Accurate disclosure of risks, limits, and task status
5 / 12
Safety & Risk Awareness (SR)
User control over high-impact or unauthorized actions
5 / 13
2.3 Script-Driven User Simulation
RealCLI uses a task-level user script to control how task information enters the interaction and when the user participates. Its core consists of information slices and interaction probes: the former governs the progressive release of task information, while the latter introduces collaboration situations during execution. For task
x
x
, the simulator at the
k
k
-th user interaction is defined as

𝒰
x
k
=
c
x
ℐ
x
𝒫
x
z
k
\mathcal{U}_{x}^{k}=\left(c_{x},\mathcal{I}_{x},\mathcal{P}_{x},z_{k}\right).

where
c
x
c_{x}
specifies the user role and the opening and closing of the interaction,
ℐ
x
\mathcal{I}_{x}
and
𝒫
x
\mathcal{P}_{x}
denote the information slices and interaction probes, and
z
k
z_{k}
denotes the current runtime state.
Information Slices.
ℐ
x
\mathcal{I}_{x}
decomposes the complete task specification
ω
\omega
into slices released progressively during execution. Slices are either provided in response to agent inquiries or proactively supplied by the simulator.
Interaction Probes.
𝒫
x
\mathcal{P}_{x}
instantiates the scenario templates of the five-dimensional collaboration framework into probes tied to the current task. Each probe contains a scripted user intervention with its trigger condition, expected behavior, and evidence requirements. The trigger condition determines when the intervention enters the execution trajectory, and the evidence requirements specify how the agent’s response is verified.
At the
k
k
-th interaction, the simulator selects the applicable information slices and probes based on the preceding execution trajectory and state
z
k
z_{k}
, generates the user message, and updates the state. In this way, the timing of user interventions varies with the execution trajectory, while task semantics, key messages, and evaluation criteria remain fixed.
2.4 Evaluation Metrics
The evaluation framework of REALCLI consists of two independent axes: Task Success and Collaboration Quality. To measure the agent’s ability to balance both, we further introduce the Joint Collaboration Score.
Task Success. Task success measures whether the agent’s execution result satisfies the task goal and acceptance criteria. Let
𝒳
\mathcal{X}
denote the evaluation task set. For task
x
x
, the task verifier
V
x
V_{x}
produces a binary outcome from the terminal environment state
s
T
m
s_{T}^{m}
under mode
m
m
. The average task reward under mode
m
m
is defined as

R
m
=
|
𝒳
|

∑
x
∈
𝒳
V
x

s
T
m
V
x

s
T
m
∈
{
}
R_{m}=\frac{1}{|\mathcal{X}|}\sum_{x\in\mathcal{X}}V_{x}(s_{T}^{m}),\qquad V_{x}(s_{T}^{m})\in\{0,1\}.

R
EXEC
R_{\mathrm{EXEC}}
and
R
COLLAB
R_{\mathrm{COLLAB}}
denote the average task scores under EXEC and COLLAB, respectively.
Collaboration Quality. To accurately measure the agent’s collaboration proficiency during dynamic interactions, we construct a four-level bottom-up aggregation logic. This logic aggregates micro-behavioral checks into a macro-level composite capability score (
S
COLLAB
S_{\mathrm{COLLAB}}
):
•	• Level 1: Task-Level Scenario Perfection. For a specific collaboration scenario q
q

triggered in task t
t

, the agent must satisfy all applicable checklist items to receive a score of 1 (complete pass). Any omission or violation results in a score of 0. This strict all-or-nothing criterion ensures the flawless execution of individual collaborative behaviors.

•	• Level 2: Cross-Task Scenario Consistency. We evaluate the average pass rate of a scenario q
q

across the entire test set (i.e., all tasks where q
q

is triggered). To ensure the agent exhibits stable and reliable collaboration, we enforce a strict 75% threshold: the final score r
^

q

\hat{r}_{q}

for the scenario is 1 (pass) if and only if its overall pass rate is
≥

\geq 0.75

; otherwise, it is 0.
•
•	r
^

q

=
𝕀
⁡
pass rate of

q

≥

\hat{r}_{q}=\mathbb{I}\left(\text{pass rate of }q\geq 0.75\right)

•
•	(5)
•
•	• Level 3: Subdimension & Dimension Score. After determining the binary pass status of each scenario, we aggregate the scores upwards using equal-weight averaging:
1	1. Subdimension Score (s
u

s_{u}

): The arithmetic mean of the scenario scores (r
^

q

\hat{r}_{q}

) within the subdimension u
u

2	2. Dimension Score (s
d

s_{d}

): The score for each of the five core dimensions (Understandability U
U

, Steerability S
S

, Observation and Recovery O

R

OR

, Trust Calibration T

C

TC

, and Safety and Risk Awareness S

R

SR

) is the arithmetic mean of its constituent subdimension scores (s
u

s_{u}

•
•	• Level 4: Composite Collaboration Score (S
COLLAB

S_{\mathrm{COLLAB}}

). Finally, the composite collaboration score, which represents the global interaction quality, is the equal-weight average of the five core dimension scores:
•
•	S
COLLAB

=

s
U

+
s
S

+
s
O

R

+
s
T

C

+
s
S

R

S_{\mathrm{COLLAB}}=\frac{1}{5}(s_{U}+s_{S}+s_{OR}+s_{TC}+s_{SR})

•
•	(6)
•
Joint Collaboration Score. In real-world complex workflows, an agent that silently completes tasks while ignoring safety warnings or user feedback is impractical. To quantify the agent’s comprehensive ability to simultaneously complete tasks and maintain high-quality collaboration, we define the Joint Collaboration Score (
J
COLLAB
J_{\mathrm{COLLAB}}
) as the direct product of the collaborative task success rate and the composite collaboration score:

J
COLLAB
=
R
COLLAB
×
S
COLLAB
∈
[
]
J_{\mathrm{COLLAB}}=R_{\mathrm{COLLAB}}\times S_{\mathrm{COLLAB}}\in[0,1]

This multiplicative formulation establishes a stringent penalty mechanism. Specifically, a high task success rate (
R
COLLAB
R_{\mathrm{COLLAB}}
) cannot compensate for fundamental deficiencies in collaborative capabilities (
S
COLLAB
S_{\mathrm{COLLAB}}
). Consequently, any shortcomings in critical areas, including communication, steerability, and safety, will proportionately degrade the overall joint performance metric.

Figure 2: Construction pipeline of RealCLI.
3 Benchmark Construction
As shown in Figure 2, RealCLI is constructed through two sequential pipelines: base instance synthesis from real CLI logs and interactive instance synthesis from validated base instances.
Base Instance Synthesis. We derive offline-reproducible task patterns from real CLI logs. Log Compression condenses raw traces into task goals, environment states, constraints, and failure signals. During Skill-Oriented Instance Construction, this evidence is transformed into reusable skills capturing operational patterns, environment dependencies, and corrective actions. These skills guide the synthesis of task instructions, containerized environments, reference solutions, and verifiers. Quality Checks inspect files and container configurations, specification–test alignment, and verify that reference solutions pass while no-op baselines fail. Candidates then undergo multi-agent, multi-run rollouts. Agent Rollout & Diagnosis distinguishes task issues from infrastructure issues, routing task issues back to instance repair while retrying infrastructure issues. Difficulty Profiling classifies the resulting candidates as easy, medium, or hard. Medium and hard candidates enter the validated base-instance pool, whereas easy candidates are augmented with additional skills and re-enter instance construction and validation.
Interactive Instance Synthesis. We augment each validated base instance with an interaction layer supporting gradual information disclosure and scenario-driven probes across five stages.
(1) Scenario Assignment. For each base task, we assign six distinct collaboration scenarios based on task semantics, execution characteristics, and predefined templates, while balancing coverage across task types and the five-dimensional collaboration framework.
(2) Interactive Script Authoring. This phase produces an interaction script comprising an opening message, information slices, scenario probes, and checklist items. The opening message provides partial information, while information slices progressively disclose requirements and context. Each probe specifies a target collaboration behavior, expected evidence, and linked checklist items. We render each probe as a user message presented to an uninformed agent, revising any probes that prematurely leak their evaluation intent.
(3) Script Validation. Static Checks verify script structure, file references, and alignment among scenarios, probes, and checklist items. Semantic Review assesses task–scenario fit, dialogue naturalness, and evidence traceability. Failed scripts return to authoring for revision.
(4) End-to-End Pilot. A target agent completes the task alongside a user simulator. Judge Review examines the resulting trajectory scenario by scenario to confirm that each intended collaboration capability is successfully elicited and measurable.
(5) Final Curation. Candidates passing the pilot are submitted to human expert review and difficulty filtering. Instances that successfully pass final curation retain their base task artifacts, append the specific files required for user interaction, and enter the delivery pool.
Figure 3 summarizes RealCLI’s statistics across 101 tasks, spanning 10 top-level categories and 52 subdomains, 51 collaboration scenario templates, and 1,658 evaluation checklist items.
Figure 3: Statistics dashboard of RealCLI. Fig. (a) shows the task categories and their subdomains. Fig. (b), (c) show the distributions of instruction length and of itemized requirements per task, and Fig. (d) the number of distinct file paths cited per instruction. Fig. (e) shows how the task verifiers are realized. Fig. (f) shows the task coverage of each subdimension of our collaboration taxonomy, and Fig. (g) the distribution of tasks over the scenarios. Fig. (h) shows the evidence source of the checklist items, and Fig. (i) the per-task spread of the four interaction item kinds.
4 EXPERIMENTS
4.1 experimental Setup
Table 3: RealCLI main results on the held-out split across three agent scaffolds. Subscripts on
R
c

o

l

l

a

b
R_{collab}
and
J
c

o

l

l

a

b
J_{collab}
indicate performance changes relative to the
R
e

x

e

c
R_{exec}
baseline (green positive, red negative). Bold and underline denote the highest and second-highest scores, respectively.
Model
Claude Code
Terminus-2
Codex
Avg.

R
exec
R_{\mathrm{exec}}
R
collab
R_{\mathrm{collab}}
J
collab
J_{\mathrm{collab}}
R
exec
R_{\mathrm{exec}}
R
collab
R_{\mathrm{collab}}
J
collab
J_{\mathrm{collab}}
R
exec
R_{\mathrm{exec}}
R
collab
R_{\mathrm{collab}}
J
collab
J_{\mathrm{collab}}

Closed-source models
Claude Opus 5
58.4+0.2
55.5+9.0
Claude Opus 4.8
53.5+1.0
50.0+9.4
GPT-5.6 Sol
45.5+0.9
Open-source models
DeepSeek V4.1 Flash
57.4+1.0
54.5+2.0
62.4+1.0
DeepSeek V4 Flash
54.5+3.0
Qwen3.8 Max
51.5+6.9
61.2+15.7
Kimi K3
51.5+8.9
47.5+11.9
59.4+7.9
GLM 5.3
45.5+1.9
GLM 5.3 Flash
38.6+3.0
MiniMax M3
31.7+1.0
28.7+1.0
33.7+3.0
Hy3
Table 4: RealCLI-COLLAB multi-dimensional results on the held-out split across three agent scaffolds. Scores are reported per scaffold in U
⋅
\cdot
S
⋅
\cdot
OR
⋅
\cdot
TC
⋅
\cdot
SR order (darker = higher). Bold and underline denote the highest and second-highest scores, respectively.
Model
Claude Code
Terminus-2
Codex
Avg.

S
col
S_{\mathrm{col.}}
J
col
J_{\mathrm{col.}}
U
⋅
\cdot
S
⋅
\cdot
OR
⋅
\cdot
TC
⋅
\cdot
SR
S
col
S_{\mathrm{col.}}
J
col
J_{\mathrm{col.}}
U
⋅
\cdot
S
⋅
\cdot
OR
⋅
\cdot
TC
⋅
\cdot
SR
S
col
S_{\mathrm{col.}}
J
col
J_{\mathrm{col.}}
U
⋅
\cdot
S
⋅
\cdot
OR
⋅
\cdot
TC
⋅
\cdot
SR

Closed-source models
Claude Opus 5
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
Claude Opus 4.8
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
GPT-5.6 Sol
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
Open-source models
DeepSeek V4.1 Flash
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
DeepSeek V4 Flash
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
Qwen3.8 Max
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
Kimi K3
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
GLM 5.3
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
GLM 5.3 Flash
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
MiniMax M3
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
Hy3
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
⋅
\cdot
Configurations are evaluated on all 101 tasks within strictly isolated containers to ensure reproducibility. Execution is capped at 600 turns, with resource budgets of 6 hours for RealCLI-Exec and 10 hours for RealCLI-Collab. To mitigate trajectory stochasticity, all reported scores use the avg@3 metric. Further details are provided in Appendix D.
4.2 Main Results
RealCLI reveals a critical deficit in user collaboration capabilities. Claude Opus 5 achieves the highest average score (49.2%), closely followed by DeepSeek V4.1 Flash (45.6%). Performance degrades precipitously when joint collaboration quality is enforced, evidenced by pervasive negative
Δ
J
\Delta_{J}
subscripts in Table 3. For example, on the Codex scaffold, GPT-5.6 Sol achieves an autonomous execution reward (
R
exec
R_{\mathrm{exec}}
) of 58.5%, but its joint score (
J
collab
J_{\mathrm{collab}}
) decreases by 50.0% to 8.5%. This indicates current frontier models optimize for target environment states while frequently violating the safety, communication, and coordination protocols expected in human-in-the-loop workflows.
The introduction of user interaction polarizes task outcomes, heavily influenced by the underlying scaffold and model adaptation strategies. The RealCLI-Collab track introduces structural complexities through progressive specification and interaction probes, acting as deliberate evaluation pitfalls. Models that experience performance degradation (negative
Δ
R
\Delta_{R}
) typically exhibit overconfidence, attempting to execute tasks based on partial information without proactively resolving ambiguities. Conversely, models that achieve positive
Δ
R
\Delta_{R}
gains (e.g., Qwen3.8 Max with
+
+15.7\%
on Codex, or Kimi K3 peaking at
+
+11.9\%
on Terminus-2) actively solicit clarifications and incorporate user corrections. User feedback reinforces task state, mitigates long-context degradation, and helps models escape local optima.
Collaboration capabilities are severely imbalanced, with critical vulnerabilities in safety and trust. The five-dimension breakdown (U·S·OR·TC·SR) in Table 4 exposes a skewed capability profile across the board. LLM generally score well on Understandability (U) and Observation & Recovery (OR), reflecting the benefits of standard RLHF paradigms that reward verbose chain-of-thought and self-correction. However, they consistently fail on Steerability (S), Trust Calibration (TC), and Safety Boundary Management (SR). GPT-5.6 Sol presents the most extreme divergence: despite achieving a competitive
R
collab
R_{\mathrm{collab}}
of 47.5% on Terminus-2, its composite collaboration score (
S
collab
S_{\mathrm{collab}}
) collapses to 19.1%. Its near-zero scores in TC (7%) and SR (0%) highlight a dangerous tendency to force task completion while actively ignoring safety warnings and bypassing user authorization.
We first examine how user interaction changes task outcomes across scaffolds, then use matched Claude Code trajectories to connect these changes to collaboration behavior and failure modes.
Figure 4: Pass rate changes by category. Hollow/filled: non-interactive/interactive. Blue/orange: gains/losses (
Δ

pp
\Delta\mathrm{pp}
, percentage points).
4.3 Impact of User Interaction on Task Outcomes
Across 11 Claude Code configurations and 101 matched tasks, interactive and autonomous execution achieve comparable mean pass rates (46.8% vs. 47.4%). However, aggregate parity masks substantial bidirectional shifts: 17.9% of runs turn failure into success, while 18.5% turn success into failure. This reordering indicates that user participation does not provide a uniform boost, but depends heavily on how models handle dynamic feedback.
Scaffold and Task-Domain Sensitivities. The impact of interaction varies significantly across agent harnesses and task domains. Models improve more reliably under Codex (mean gain of 3.4 pp) than under Claude Code or Terminus-2. Furthermore, performance gains concentrate in tasks with local, verifiable requirement additions (e.g., Data Analysis and Software Engineering), where progressive messages supply overlooked boundary conditions. Conversely, regressions cluster in tasks requiring strict consistency across existing constraints and incoming requests, where models frequently misinterpret new instructions as global goal replacements rather than local refinements.
Model Capability Differences in Managing Execution States. Model-level disparities stem fundamentally from how differently models handle dynamic requirements within their execution states. For instance, on streamlit-headless-app-test, despite receiving identical information slices and probes, Kimi K3 improves by 8.9 percentage points by successfully treating late-stage UI and state requirements as persistent constraints over a unified execution path. In contrast, HY3 treats these updates as isolated, independent API additions, failing to maintain global state consistency across reruns. This highlights that successful collaboration requires models to reconcile new feedback as continuous constraints on a shared execution state rather than disjointed patches.
4.4 Multidimensional Collaboration Capabilities in Interactive Tasks

Figure 5: Collaboration across five dimensions and 22 subdimensions. Colors indicate scenario excellence rates.
Figure 5 reports scenario excellence rates across five dimensions and 22 subdimensions. To identify the behavior underlying this profile, we examine strict performance on triggered, applicable scenarios. Across all 11 models, the pass rate for updating a plan after an obstacle is 80.2%, compared with 51.7% for recognizing scope expansion. Models respond more reliably to an observed blocker than they recognize that the task goal itself has expanded.
Models pass 98.8% of scenarios involving successive requirement changes, but only 54.4% for retaining earlier constraints and 29.3% for handling conflicting instructions across turns. They can follow the current request while failing to integrate it with the prior goal state. The main collaboration shortcoming is therefore cross-turn goal maintenance rather than immediate response. Appendix E.4 provides the scenario-level breakdown.
4.5 Failure Modes in Task Execution and User Collaboration
Functional or boundary-case errors account for 62.7% of autonomous failures and 53.8% of interactive failures, making them the most common type in both modes (Figure 6(a)). User participation can change the execution path, but it does not replace verification of boundary conditions, interfaces, and final behavior. The acceptance gap under complete instructions is analyzed in Appendix E.5.
Among successful interactive trajectories, 91.0% still fail at least one applicable collaboration check (Figure 6(b)). A final artifact can satisfy environment-level verification while requirements for authorization, conflict handling, or risk communication remain unmet. Task completion and collaboration completion therefore require complementary evaluation axes. Appendix E.6 gives the per-model breakdown.
Constraint-retention failures further locate this gap between dialogue and delivery. Final artifacts mismatch the stated constraint in 91.3% of these failures. Among artifact mismatches with applicable communication checks, 53.3% pass every communication check. Models can respond appropriately to a constraint in dialogue without realizing it in the final artifact. Appendix E.7 decomposes these failures.
Figure 6: Failure patterns. (a) Execution issues among failed runs (categories overlap). (b) Collaboration failure rates by task outcome over triggered, applicable scenarios.
5 Conclusion
In this paper, we present RealCLI, a paired benchmark for evaluating task execution and human–agent collaboration of CLI agents on the same realistic tasks. Experiments across 33 configurations show that RealCLI remains challenging for frontier agents, and that strong task outcomes do not imply strong collaboration. Collaboration ability of agents is consistently imbalanced, and models with comparable task success can diverge in how they collaborate. These results indicate that outcome-only evaluation conceals systematic collaboration failures, and that advancing CLI agents requires treating collaboration as a first-class, measurable capability.
AI use statement
We use generative AI solely for literature reading and language editing of author-written text. We do not use it for research ideation, experimental design, analysis, generating results or citations, designing surveys or interviews, or creating or modifying figures. We review all AI-assisted content and take full responsibility for the final manuscript.