# 原文存档｜HarnessWeaver: Continual Self-Improvement through Task-Conditioned Harness Composition and Model Routing

> 来源：arXiv:2612.16328v1（cs.AI）　｜　日期：2026-12-10
> 原文链接：https://arxiv.org/abs/2612.16328
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Continual self-improvement requires agents to use accumulated experience on subsequent tasks, yet failures may arise from limited executor capability or from inadequate planning, tool use, and execution control in the harness. We introduce HarnessWeaver, a two-timescale framework for continual self-improvement through task-conditioned model routing and harness composition without training model parameters. At task time, the Weaver uses accumulated evidence to select an executor and compatible components from a typed Living Pool. Between rounds, it proposes model, harness, or joint revisions according to failure mechanisms and uses execution-based validation to admit persistent updates. On ALFWorld and Omni-MATH, pre-adaptation references distinguish first-encounter transfer to new batches from within-batch evolution on repeated tasks. HarnessWeaver raises the equal-weight macro-average first-encounter success from 31.5% for the pre-adaptation reference to 56.8% (+25.3 points), outperforming ACE with the default 9B executor (39.1%) by 17.7 points. In protocol-matched single-surface controls across both benchmarks, Full outperforms both Harness-only and Model-only on first-encounter and final-round success (58.6%/81.4% on ALFWorld and 55.0%/65.0% on Omni-MATH), while also reducing total online tokens on Omni-MATH by 65.5% and 21.9%, respectively. These results show that reusable model–harness assemblies can serve as units of adaptation that connect accumulated experience, selective revision, and subsequent execution into a continual self-improvement process.

††footnotetext: Corresponding author.
1 Introduction
Agent executions produce trajectories and feedback. Self-improvement requires turning these interactions into experience that improves performance on subsequent tasks. Prior work uses self-feedback to iteratively revise the current output within a task (Madaan et al., 2023). Distinct approaches to cross-task accumulation update model parameters from generated rationales or reward signals (Zelikman et al., 2022; Yuan et al., 2024), or retain experience as executable skills, context playbooks, or reasoning strategies (Wang et al., 2023; Zhang et al., 2025; Ouyang et al., 2025). Other work uses execution traces to improve the agent harness (Chen et al., 2026). These lines of work respectively study within-task revision and effects on later tasks through model parameters or external execution state.
Execution feedback, however, may reveal that a task failed without identifying whether the model or the harness should change. A failure may reflect insufficient executor capability, or inadequate planning, tool use, or execution control in the harness. Harness adaptation can narrow the performance gap between smaller and stronger models on some tasks, but its effectiveness still depends on the model’s underlying capabilities (Yang et al., 2026). Routing models according to execution progress and cost can reduce workflow operating costs (Li et al., 2026), but does not by itself determine how the harness should be revised. As tasks continue to arrive with changing requirements, the system must therefore decide whether a failure calls for a different executor, a harness revision, or both. The scope of a revision matters as well: repeatedly applying dense updates to a single global harness can make it brittle on heterogeneous task streams (Liu et al., 2026).
We introduce HarnessWeaver, which treats the model–harness configuration as the object of task-level selection and continual adaptation. We target deployment-time adaptation for users of available executors: experience updates reusable components and configurations without a parameter-training pipeline. When a task arrives, the system uses task characteristics and historical evidence to select an executor and assemble compatible harness components, favoring low-cost configurations. After each round, it groups failures by mechanism and proposes model-only, harness-only, and joint revisions. Successful executions contribute reusable model–harness assemblies and performance evidence; failure-driven revisions must pass execution-based validation before they can be retained and reused within an appropriate scope. The system thus need not apply every local repair to all tasks or assume that every failure requires a stronger model.
Whether these updates constitute cross-task self-improvement cannot be determined from repeated attempts on previously encountered tasks alone. Prior work has noted that reporting final performance on the same task set used to search for a harness may overstate generalization to held-out tasks (Wang et al., 2026). Evaluating continual learning also requires examining whether experience transfers across tasks and whether irrelevant experience causes interference (Shu et al., 2026); observed gains on later tasks should be examined for evidence that they follow the intended save, retrieve, and update pathway (Xue et al., 2026). On ALFWorld and Omni-MATH, we distinguish first-encounter performance on subsequent tasks from recovery through repeated attempts, using frozen pre-adaptation baselines while tracking resource costs and checking source recovery and native-peer success during candidate validation. Full HarnessWeaver raises the equal-weight macro-average first-encounter success from 31.5% for the frozen reference to 56.8% and exceeds ACE with the default 9B executor by 17.7 points; independently rerun single-surface controls on both benchmarks further compare Full, Harness-only, and Model-only adaptation surfaces.
Our main contributions are:
•	• We frame continual adaptation around task-conditioned model–harness combinations: improving a failed execution requires deciding which part to change and which part to preserve. This perspective makes successful pairings and their task applicability part of the experience accumulated for future tasks.

•	• We introduce a two-timescale framework that selects an executor and assembles compatible components for each task, then proposes model-only, harness-only, and joint revisions between rounds. Candidate executions provide the performance and resource evidence used to decide which revisions are retained for reuse.

•	• We develop a continual evaluation protocol with frozen pre-adaptation baselines to distinguish first-encounter transfer to later tasks from repeated-task recovery, while measuring resource cost and checking source recovery and native-peer success during candidate validation.

2 Related Work
Experience-based agent self-improvement.
Agent experience can be incorporated into model parameters or retained outside the model for use on later tasks. STaR iteratively updates model parameters using generated rationales (Zelikman et al., 2022), while self-rewarding language models train with model-generated reward signals (Yuan et al., 2024). Non-parametric approaches retain experience in different forms: Reflexion uses verbal reflections to guide subsequent attempts (Shinn et al., 2023), and ExpeL extracts transferable natural-language insights from task experience (Zhao et al., 2024). Dynamic Cheatsheet retains strategies and code snippets across queries (Suzgun et al., 2026); ACE incrementally updates context playbooks (Zhang et al., 2025); and ReasoningBank distills reasoning strategies from self-judged execution outcomes (Ouyang et al., 2025). These approaches primarily study how experience is generated, organized, and reused. HarnessWeaver additionally uses cases and performance evidence to select executors and harness components, and retains exact assemblies that succeeded in execution for later reuse.
Harness adaptation and model selection.
Improvement can also target the system that organizes a model’s execution. SICA explores edits to an agent implementation (Robeyns et al., 2025), the Darwin Gödel Machine iteratively modifies and empirically tests its own code (Zhang et al., 2026c), and Hyperagents makes the meta-level modification procedure itself editable (Zhang et al., 2026d). Among methods focused more directly on the harness, Self-Harness proposes small, trace-informed edits and tests them for regressions (Zhang et al., 2026b). HarnessX assembles typed harness primitives and adapts harnesses from execution traces through AEGIS (Chen et al., 2026); AutoSaddler combines failure diagnosis, structured patches, and validation-based selection in an offline optimization process (Park et al., 2026); and JIT-Agent trains a dedicated model to generate and repair task-adaptive harnesses (Zhang et al., 2026a). Adaptive Auto-Harness addresses open-ended task streams through a persistent harness tree and solve-time routing, enabling sustained harness construction and task-wise adaptation (Liu et al., 2026). Model selection provides a related line of work: Better Harnesses, Smaller Models shows that harness adaptation can narrow the gap between smaller and stronger models on some tasks, subject to the smaller model’s underlying capabilities (Yang et al., 2026), while ProgRouter routes LLM agents according to workflow progress and time–cost budgets (Li et al., 2026). Building on these directions, HarnessWeaver treats executor selection and harness composition as coupled decisions and explicitly compares model-only, harness-only, and joint revisions for an identified failure mechanism.
Validation and evaluation of continual improvement.
Repairing a source-task failure does not by itself establish that a revision will improve later tasks. Self-Harness and AutoSaddler already incorporate regression testing or validation-based selection into harness revision (Zhang et al., 2026b; Park et al., 2026). Work on evaluating harness evolution further notes that searching and reporting final performance on the same task set risks task-set-specific gains, motivating matched feedback and inference budgets and evaluation on held-out tasks (Wang et al., 2026). AgentCL uses controlled task streams to examine experience reuse and interference from irrelevant experience (Shu et al., 2026). PAST-Bench measures later-task gains alongside evidence that they follow the intended save, retrieve, and update pathway (Xue et al., 2026). Informed by these concerns, HarnessWeaver distinguishes source failures from native same-family tasks excluded from candidate generation during admission. Its continual evaluation separately reports first-encounter performance on new batches and recovery through repeated attempts on previously encountered tasks, against a frozen pre-adaptation reference, while recording resource cost and checking source recovery and native-peer success during candidate validation.
Unlike adaptation approaches that require parameter training or fine-tuning, HarnessWeaver keeps the weights of available executors fixed and uses execution evidence to update harness components, routing rules, and scoped configurations. Users can thus accumulate and reuse execution experience during deployment without maintaining an additional model-training pipeline.
3 Method

Figure 1: Overview of HarnessWeaver. The task-level loop (Steps 1–5) selects an executor and compatible harness components from the current state, executes the resulting assembly, and evaluates its outcome. Successful executions contribute reusable assemblies and performance evidence. The round-level loop (Steps 6–11) attributes and clusters eligible failures, proposes revisions, and validates them before tiered admission. Selected updates become available to subsequent rounds.
3.1 Problem Setup and Overview
Let
𝒳
=
x
…
x
N
\mathcal&#123;X&#125;=(x_&#123;1&#125;,\ldots,x_&#123;N&#125;)
be an ordered task stream,
ℳ
\mathcal&#123;M&#125;
the executor pool, and
B
B
…
B_&#123;1&#125;,B_&#123;2&#125;,\ldots
consecutive batches, each executed for
R
R
rounds. After
t
t
adaptation rounds, state
H
t
H_&#123;t&#125;
is used for round
t
+
t+1
on batch
j
⁡
t
=
⌊
t
/
R
⌋
+
j(t)=\lfloor t/R\rfloor+1
. A frozen snapshot
H
¯
t
\bar&#123;H&#125;_&#123;t&#125;
ensures that current outcomes affect only later rounds. For
x
i
∈
B
j
⁡
t
x_&#123;i&#125;\in B_&#123;j(t)&#125;
, the Weaver selects
m
i
A
i
ρ
i
p
i
=
W
⁡
x
i
ϕ
⁡
x
i
H
¯
t
(m_&#123;i&#125;,A_&#123;i&#125;,\rho_&#123;i&#125;,p_&#123;i&#125;)=W(x_&#123;i&#125;,\phi(x_&#123;i&#125;),\bar&#123;H&#125;_&#123;t&#125;)
, giving

h
i
:=
m
i
Compile
⁡
h
base
A
i
ρ
i
p
i
τ
i
∼
π
⁡
h
i
x
i
ξ
i
y
i
=
V
⁡
x
i
τ
i
h_&#123;i&#125;:=(m_&#123;i&#125;,\operatorname&#123;Compile&#125;(h_&#123;\mathrm&#123;base&#125;&#125;,A_&#123;i&#125;),\rho_&#123;i&#125;,p_&#123;i&#125;),\;\tau_&#123;i&#125;\sim\pi(h_&#123;i&#125;,x_&#123;i&#125;,\xi_&#123;i&#125;),\;y_&#123;i&#125;=V(x_&#123;i&#125;,\tau_&#123;i&#125;).

Here
m
i
m_&#123;i&#125;
is the executor,
A
i
A_&#123;i&#125;
the compatible component set, and
ρ
i
p
i
\rho_&#123;i&#125;,p_&#123;i&#125;
optional matched routing-rule and playbook records. Features
ϕ
⁡
x
i
\phi(x_&#123;i&#125;)
are observable before execution and cannot uniquely identify a task;
ξ
i
\xi_&#123;i&#125;
is the seed and
V
V
the verifier.
Let
E
t
E_&#123;t&#125;
be audited evidence from round
t
+
t+1
and
E
t
beh
E_&#123;t&#125;^&#123;\mathrm&#123;beh&#125;&#125;
its reproducible behavioral failures. Failure-derived updates pass proposal, validation, and admission:
Δ
t
=
Gate
⁡
Validate
⁡
Evolve
⁡
E
t
beh
\Delta_&#123;t&#125;=\operatorname&#123;Gate&#125;(\operatorname&#123;Validate&#125;(\operatorname&#123;Evolve&#125;(E_&#123;t&#125;^&#123;\mathrm&#123;beh&#125;&#125;)))
. The next state is
H
t
+
=
Commit
⁡
H
¯
t
Learn
⁡
E
t
Δ
t
H_&#123;t+1&#125;=\operatorname&#123;Commit&#125;(\bar&#123;H&#125;_&#123;t&#125;,\operatorname&#123;Learn&#125;(E_&#123;t&#125;),\Delta_&#123;t&#125;)
. Here
Learn
⁡
E
t
\operatorname&#123;Learn&#125;(E_&#123;t&#125;)
updates execution cases and success/resource statistics, and derives exact-assembly playbooks from successful executions. Figure 1 illustrates the resulting two-timescale loop.
3.2 Task-Conditioned Composition with a Living Pool
The Living Pool stores typed prompts, skills, processors, and tool controls; playbooks store executor–component configurations. The Weaver selects components using applicability and aggregated outcomes, with persistent scopes restricted to non-identifying pre-execution features. The persistent state is
H
t
=
𝒞
t
ℛ
t
𝒫
t
𝒬
t
𝒮
t
ℰ
t
H_&#123;t&#125;=(\mathcal&#123;C&#125;_&#123;t&#125;,\mathcal&#123;R&#125;_&#123;t&#125;,\mathcal&#123;P&#125;_&#123;t&#125;,\mathcal&#123;Q&#125;_&#123;t&#125;,\mathcal&#123;S&#125;_&#123;t&#125;,\mathcal&#123;E&#125;_&#123;t&#125;)
. Here
𝒞
t
ℛ
t
𝒫
t
𝒬
t
\mathcal&#123;C&#125;_&#123;t&#125;,\mathcal&#123;R&#125;_&#123;t&#125;,\mathcal&#123;P&#125;_&#123;t&#125;,\mathcal&#123;Q&#125;_&#123;t&#125;
store components, routes, playbooks, and candidate/validation records;
𝒮
t
ℰ
t
\mathcal&#123;S&#125;_&#123;t&#125;,\mathcal&#123;E&#125;_&#123;t&#125;
store usage statistics and execution cases. Asset-state definitions are in Appendix H.
Let
ℓ
t

a
\ell_&#123;t&#125;(a)
denote the lifecycle state of asset
a
a
in
H
t
H_&#123;t&#125;
, and let
compat
⁡
a
x
\operatorname&#123;compat&#125;(a,x)
indicate that its applicability conditions match the pre-execution features of task
x
x
. The initially eligible asset set for the current task is

𝒜
t
x
=
&#123;
a
∈
𝒞
t
∪
ℛ
t
∪
𝒫
t
:
ℓ
t
a
∈
&#123;
Active
Probation
&#125;
compat
a
x
=
&#125;
\mathcal&#123;A&#125;_&#123;t&#125;(x)=\left\&#123;a\in\mathcal&#123;C&#125;_&#123;t&#125;\cup\mathcal&#123;R&#125;_&#123;t&#125;\cup\mathcal&#123;P&#125;_&#123;t&#125;:\ell_&#123;t&#125;(a)\in\&#123;\textsc&#123;Active&#125;,\textsc&#123;Probation&#125;\&#125;,\ \operatorname&#123;compat&#125;(a,x)=1\right\&#125;.

Assembly also checks model availability, dependencies, and conflicts, with
m
i
∈
ℳ
t
⊆
ℳ
m_&#123;i&#125;\in\mathcal&#123;M&#125;_&#123;t&#125;\subseteq\mathcal&#123;M&#125;
A
i
⊆
𝒜
t

x
i
∩
𝒞
t
A_&#123;i&#125;\subseteq\mathcal&#123;A&#125;_&#123;t&#125;(x_&#123;i&#125;)\cap\mathcal&#123;C&#125;_&#123;t&#125;
, and
|
A
i
|
≤
K
|A_&#123;i&#125;|\leq K
for component limit
K
K
(Appendix B). For eligible components, the following weight summarizes reliability, validation value, and context overhead:

ω
t

a
=
A
t

a

R
t

a

clip
⁡
+
v
t

a

+
h
t

a
−
\omega_&#123;t&#125;(a)=A_&#123;t&#125;(a)R_&#123;t&#125;(a)\!\operatorname&#123;clip&#125;\!\left(1+v_&#123;t&#125;(a),0.5,1.5\right)\!\left(1+\frac&#123;h_&#123;t&#125;(a)&#125;&#123;4000&#125;\right)^&#123;-1&#125;,

A
t
R
t
v
t
h
t
A_&#123;t&#125;,R_&#123;t&#125;,v_&#123;t&#125;,h_&#123;t&#125;
denote lifecycle factor, smoothed reliability, validation marginal value, and marginal token overhead. The Weaver uses
ω
t
\omega_&#123;t&#125;
as selection evidence; constants are in Appendix B.
3.3 Evidence-Driven Adaptation
Execution auditing separates behavioral failures from infrastructure/protocol faults. Attribution assigns a mechanism to behavioral failures but does not choose the intervention. For example, repeated search may reflect procedural guidance, executor planning, or their interaction. Audited evidence is partitioned as

E
t
=
E
t
succ
∪
˙
E
t
beh
∪
˙
E
t
quar
E
t
beh
=
&#123;
e
∈
E
t
:
y
e
&lt;
θ
valid
e
=
repro
e
=
&#125;
E_&#123;t&#125;=E_&#123;t&#125;^&#123;\mathrm&#123;succ&#125;&#125;\;\dot&#123;\cup&#125;\;E_&#123;t&#125;^&#123;\mathrm&#123;beh&#125;&#125;\;\dot&#123;\cup&#125;\;E_&#123;t&#125;^&#123;\mathrm&#123;quar&#125;&#125;,\quad E_&#123;t&#125;^&#123;\mathrm&#123;beh&#125;&#125;=\&#123;e\in E_&#123;t&#125;:y(e)&lt;\theta,\ \operatorname&#123;valid&#125;(e)=1,\ \operatorname&#123;repro&#125;(e)=1\&#125;.

Only reproducible behavioral failures enter adaptation; quarantined faults await diagnosis. The attributor assigns mechanism
z
i
z_&#123;i&#125;
and clusters failures by a stage–mechanism key
κ
\kappa
:
G
k
=
&#123;
e
i
∈
E
t
beh
:
κ
⁡
z
i
=
k
&#125;
G_&#123;k&#125;=\&#123;e_&#123;i&#125;\in E_&#123;t&#125;^&#123;\mathrm&#123;beh&#125;&#125;:\kappa(z_&#123;i&#125;)=k\&#125;
. For each cluster
G
k
G_&#123;k&#125;
, the Evolver proposes one candidate per enabled surface: model-only, harness-only, or joint:

𝒬
k
=

\displaystyle\mathcal&#123;Q&#125;_&#123;k&#125;=&#123;&#125;
&#123;
δ
M
∅
:
δ
M
∈
𝒟
M

G
k
&#125;
⏟

model-only
\displaystyle\underbrace&#123;\&#123;(\delta_&#123;M&#125;,\varnothing):\delta_&#123;M&#125;\in\mathcal&#123;D&#125;_&#123;M&#125;(G_&#123;k&#125;)\&#125;&#125;_&#123;\text&#123;model-only&#125;&#125;

∪
&#123;
∅
δ
H
:
δ
H
∈
𝒟
H

G
k
&#125;
⏟

harness-only
\displaystyle\cup\underbrace&#123;\&#123;(\varnothing,\delta_&#123;H&#125;):\delta_&#123;H&#125;\in\mathcal&#123;D&#125;_&#123;H&#125;(G_&#123;k&#125;)\&#125;&#125;_&#123;\text&#123;harness-only&#125;&#125;

∪
&#123;
δ
M
δ
H
:
δ
M
δ
H
∈
𝒟
M

H

G
k
&#125;
⏟

joint
\displaystyle\cup\underbrace&#123;\&#123;(\delta_&#123;M&#125;,\delta_&#123;H&#125;):(\delta_&#123;M&#125;,\delta_&#123;H&#125;)\in\mathcal&#123;D&#125;_&#123;MH&#125;(G_&#123;k&#125;)\&#125;&#125;_&#123;\text&#123;joint&#125;&#125;.

𝒟
M
𝒟
H
𝒟
M

H
\mathcal&#123;D&#125;_&#123;M&#125;,\mathcal&#123;D&#125;_&#123;H&#125;,\mathcal&#123;D&#125;_&#123;MH&#125;
contain surface-specific modifications. Candidates cite cluster evidence, cover all cluster tasks within their declared scope, and undergo the same validation protocol.
3.4 Counterfactual Validation and Persistent Update
The Validator evaluates candidate
c
c
on cited, in-scope source failures
𝒮
⁡
c
\mathcal&#123;S&#125;(c)
with replayable incumbent records and same-family native peers
𝒫
⁡
c
\mathcal&#123;P&#125;(c)
withheld from proposal generation. Thus
𝒱
⁡
c
=
𝒮
⁡
c
∪
𝒫
⁡
c
\mathcal&#123;V&#125;(c)=\mathcal&#123;S&#125;(c)\cup\mathcal&#123;P&#125;(c)
Let
y
i
y_&#123;i&#125;^&#123;0&#125;
be the immutable source outcome and
y
i
c
y_&#123;i&#125;^&#123;c&#125;
the candidate outcome. Source recovery and peer success are

R
S
c
=
|
𝒮
⁡
c
|
∑
i
∈
𝒮
⁡
c
𝕀
[
y
i
&lt;
θ
∧
y
i
c
≥
θ
]
R
P
c
=
|
𝒫
⁡
c
|
∑
j
∈
𝒫
⁡
c
𝕀
[
y
j
c
≥
θ
]
R_&#123;S&#125;(c)=\frac&#123;1&#125;&#123;|\mathcal&#123;S&#125;(c)|&#125;\sum_&#123;i\in\mathcal&#123;S&#125;(c)&#125;\mathbb&#123;I&#125;[y_&#123;i&#125;^&#123;0&#125;&lt;\theta\wedge y_&#123;i&#125;^&#123;c&#125;\geq\theta],\qquad R_&#123;P&#125;(c)=\frac&#123;1&#125;&#123;|\mathcal&#123;P&#125;(c)|&#125;\sum_&#123;j\in\mathcal&#123;P&#125;(c)&#125;\mathbb&#123;I&#125;[y_&#123;j&#125;^&#123;c&#125;\geq\theta].

R
P
R_&#123;P&#125;
is success on a nonempty peer set. Source comparisons use cached trajectories matched by verifier, task, incumbent assembly, seed, and rollout.
The Gate first checks complete validation without infrastructure errors and the type, safety, and resource limits. Let
F
⁡
c
F(c)
mean that these conditions hold,
N
S

c
N_&#123;S&#125;(c)
be the number of recovered source tasks, and
Δ
S

c
=
|
𝒮
⁡
c
|
−

∑
i
∈
𝒮
⁡
c
y
i
c
−
y
i
\Delta_&#123;S&#125;(c)=|\mathcal&#123;S&#125;(c)|^&#123;-1&#125;\sum_&#123;i\in\mathcal&#123;S&#125;(c)&#125;(y_&#123;i&#125;^&#123;c&#125;-y_&#123;i&#125;^&#123;0&#125;)
. Initial admission is

g
⁡
c
=
&#123;
Active
R

S
c
=
R

P
c
=
|
𝒫
c
|
>
F
c
Probation
N

S
c
≥
n

min
Δ

S
c
>
δ

min
F
c
Shadow
schema-valid but not admitted
Reject
otherwise
g(c)=\begin&#123;cases&#125;\textsc&#123;Active&#125;,&R_&#123;S&#125;(c)=R_&#123;P&#125;(c)=1,\ |\mathcal&#123;P&#125;(c)|>0,\ F(c),\\ \textsc&#123;Probation&#125;,&N_&#123;S&#125;(c)\geq n_&#123;\min&#125;,\ \Delta_&#123;S&#125;(c)>\delta_&#123;\min&#125;,\ F(c),\\ \textsc&#123;Shadow&#125;,&\text&#123;schema-valid but not admitted&#125;,\\ \textsc&#123;Reject&#125;,&\text&#123;otherwise&#125;,\end&#123;cases&#125;

Defaults are
n
min
=
n_&#123;\min&#125;=1
δ
min
=
\delta_&#123;\min&#125;=0
; exploratory candidates may enter PROBATION. Among Gate-passing candidates
𝒬
G
+
\mathcal&#123;Q&#125;_&#123;G&#125;^&#123;+&#125;
sharing an evidence scope, select
c
G
∗
=
arg

min
c
∈
𝒬
G
+
lex

Ψ

c
c_&#123;G&#125;^&#123;*&#125;=\operatorname*&#123;arg\,min&#125;^&#123;\mathrm&#123;lex&#125;&#125;_&#123;c\in\mathcal&#123;Q&#125;_&#123;G&#125;^&#123;+&#125;&#125;\Psi(c)
using

Ψ
⁡
c
=
r
adm
r
evid
−
R
S
−
R
P
−
R
all
−
Δ
S
C
$
C
GPU
L
T
K
int

c
\Psi(c)=\bigl(r_&#123;\mathrm&#123;adm&#125;&#125;,r_&#123;\mathrm&#123;evid&#125;&#125;,-R_&#123;S&#125;,-R_&#123;P&#125;,-R_&#123;\mathrm&#123;all&#125;&#125;,-\Delta_&#123;S&#125;,C_&#123;\$&#125;,C_&#123;\mathrm&#123;GPU&#125;&#125;,L,T,K_&#123;\mathrm&#123;int&#125;&#125;\bigr)(c).

R
all
R_&#123;\mathrm&#123;all&#125;&#125;
is success over
𝒱
⁡
c
\mathcal&#123;V&#125;(c)
;
r
adm
r
evid
r_&#123;\mathrm&#123;adm&#125;&#125;,r_&#123;\mathrm&#123;evid&#125;&#125;
rank admission and evidence levels. The remaining terms are monetary cost, GPU time, latency, tokens, and intervention complexity. Validation evidence precedes resource tie-breakers; an absent peer contributes zero to the ranking, not positive evidence. Subsequent use updates asset statistics and status (Appendix A).
3.5 Continual Evaluation Protocol
Batch
j
j
is first executed under
H
j
−

R
H_&#123;(j-1)R&#125;
and last executed under
H
j

R
−
H_&#123;jR-1&#125;
. State
H
j

R
H_&#123;jR&#125;
is produced after that last execution and becomes available to the next batch. Scores refer to recorded execution rounds, not an additional evaluation of the post-update state.
Figure 2: Continual evaluation schedule with a frozen baseline, first encounters, and within-batch rounds. Frozen
H
H_&#123;0&#125;
evaluates development and every future batch before adaptation. Batch 1 reuses its frozen trajectory as Round 1; later batches begin with a first encounter under the evolved state. Read-only development evaluation occurs every two rounds.
We first freeze
H
H_&#123;0&#125;
and execute every future batch
B
j
B_&#123;j&#125;
before any adaptation, obtaining
S
⁡
H
B
j
S(H_&#123;0&#125;,B_&#123;j&#125;)
. The frozen trajectories of
B
B_&#123;1&#125;
are promoted directly as round-1 evidence, avoiding stochastic discrepancies from redundant execution; evolution then continues on
B
B_&#123;1&#125;
through round 5. Round 6 is the first execution of
B
B_&#123;2&#125;
under the evolved system. Since Round 1 reuses frozen trajectories,
Δ
FE
=
S
⁡
H
B
−
S
⁡
H
B
=
\Delta_&#123;\mathrm&#123;FE&#125;&#125;^&#123;(1)&#125;=S(H_&#123;0&#125;,B_&#123;1&#125;)-S(H_&#123;0&#125;,B_&#123;1&#125;)=0
by design. Evidence of cross-batch transfer therefore begins with Batch 2; subsequent rounds on each batch measure within-batch recovery.
For batch
j
j
, first-encounter transfer gain is

Δ
FE
j
=
S
⁡
H
j
−

R
B
j
−
S
⁡
H
B
j
\Delta_&#123;\mathrm&#123;FE&#125;&#125;^&#123;(j)&#125;=S(H_&#123;(j-1)R&#125;,B_&#123;j&#125;)-S(H_&#123;0&#125;,B_&#123;j&#125;).

Within-batch gain is
Δ
WB
j
=
S
⁡
H
j

R
−
B
j
−
S
⁡
H
j
−

R
B
j
\Delta_&#123;\mathrm&#123;WB&#125;&#125;^&#123;(j)&#125;=S(H_&#123;jR-1&#125;,B_&#123;j&#125;)-S(H_&#123;(j-1)R&#125;,B_&#123;j&#125;)
. The overall prequential metric counts only the first time each task is encountered by the online system; later repetitions are reported separately as learning curves and are not conflated with generalization. Let
𝒟
\mathcal&#123;D&#125;
be a fixed development set disjoint from both the evolution stream and peer bank, and write
D
t
=
S
⁡
H
t
𝒟
D_&#123;t&#125;=S(H_&#123;t&#125;,\mathcal&#123;D&#125;)
. We measure
D
D_&#123;0&#125;
before adaptation and then evaluate
D
D
…
D_&#123;2&#125;,D_&#123;4&#125;,\ldots
on the latest committed state every two rounds. These scores diagnose whether persistent updates transfer beyond the active batch and reveal performance regressions. They neither contribute to the primary metric nor drive proposal generation, validation, the Gate, checkpoint selection, or hyperparameter selection, and they are never written back to cases, KPIs, routes, components, or peer retrieval.
4 Experiments and Results
4.1 Experimental Setup
Tasks and evaluation.
We evaluate HarnessWeaver on embodied textual interaction using the ALFWorld valid-unseen split (Shridhar et al., 2020), and on mathematical reasoning using the legacy 478/100 split distributed in an early EvoAgentBench-compatible release, derived from Omni-MATH (Gao et al., 2025; Gao et al., 2026). ALFWorld is scored by environment-goal completion, whereas Omni-MATH uses a pinned Omni-Judge checkpoint. Table 1 summarizes dataset sizes and batching. Section 3.5 and Figure 2 define the evaluation protocol; Appendix D gives the detailed splits and implementation settings.
Table 1: Evaluation protocol and data splits.
Benchmark
Evolution
Batch plan
Rounds/batch
Development
Peers
ALFWorld
20/20/20/10
Omni-MATH
×
5\times 20
Models.
The default task executor is Qwen3.5-9B, and the Weaver uses Qwen3.8-27B. The selectable executor pool also includes models such as GLM-5.3-Flash, Qwen3.8-Flash, and DeepSeek-V4-Flash. Appendix Tables 8, 9, and 7 give the complete model pool, role-specific generation settings, and runtime protocol, respectively.
4.2 Main Results
Figure 3: Fixed-development success; legend
D
D_&#123;0&#125;
values are pre-adaptation references.
Table 2 compares the frozen reference, single-pass external baselines, and the HarnessWeaver family. Baseline comparison uses first-encounter success over the complete stream, counting each task once. Continual methods additionally report task-weighted final-round success and its change from first encounter. Macro averages weight the two benchmarks equally. First-encounter comparisons evaluate each method on newly arriving tasks under its respective online update protocol, rather than matching cumulative historical interaction budgets. Full HarnessWeaver delivers substantial gains on both benchmarks. On ALFWorld, first-encounter success rises from 50.0% under frozen
H
H_&#123;0&#125;
to 58.6% (+8.6 points), and task-weighted final-round success further reaches 81.4% (+22.9 points). Figure 4 shows that Batches 2–4 improve over their respective frozen references by 5, 15, and 20 points at first encounter and finish at 75%, 90%, and 70%. On Omni-MATH, first-encounter success increases from 13.0% to 55.0% (+42.0 points) and reaches 65.0% on final rounds; Appendix Figure 8 shows first-encounter gains of 60, 75, 30, and 45 points in Batches 2–5, respectively. On Omni-MATH, adaptation couples learned model routing with task-conditioned component composition: Qwen3.7-Flash handles 446 of 500 online executions while the Weaver dynamically composes the four mathematical seed components per task. Within the HarnessWeaver family, Full serves as the complete reference configuration, retaining native-peer validation, lifecycle management, KPI feedback, and the counterfactual performance Gate; the lightweight variants selectively remove one mechanism to characterize the trade-offs among effectiveness, cost, and control strength. Appendix Table 18 reports these variants separately, with cost-and-control analysis in Section 4.4.
Table 2: Success rates (%).
Δ
FE
\Delta_&#123;\mathrm&#123;FE&#125;&#125;
is first encounter minus the shared frozen reference in the first row for each benchmark;
Δ
WB
\Delta_&#123;\mathrm&#123;WB&#125;&#125;
is final minus first encounter. For frozen and single-pass methods, Final equals First and
Δ
WB
=
\Delta_&#123;\mathrm&#123;WB&#125;&#125;=0
by protocol. Green/red denotes positive/negative change. Best and second-best values in each column are bolded and underlined, respectively; ties share the same formatting.

ALFWorld
Omni-MATH
Macro avg.
Method
First
𝚫
𝑭𝑬
\bm&#123;\Delta_&#123;\mathit&#123;FE&#125;&#125;&#125;
Final
𝚫
𝑾𝑩
\bm&#123;\Delta_&#123;\mathit&#123;WB&#125;&#125;&#125;
First
𝚫
𝑭𝑬
\bm&#123;\Delta_&#123;\mathit&#123;FE&#125;&#125;&#125;
Final
𝚫
𝑾𝑩
\bm&#123;\Delta_&#123;\mathit&#123;WB&#125;&#125;&#125;
First
𝚫
𝑭𝑬
\bm&#123;\Delta_&#123;\mathit&#123;FE&#125;&#125;&#125;
Final
𝚫
𝑾𝑩
\bm&#123;\Delta_&#123;\mathit&#123;WB&#125;&#125;&#125;
Frozen reference
Qwen3.5-9B + Initial Weaver
External baselines (matched default executor: Qwen3.5-9B)
DC (Suzgun et al., 2026)
+5.7
−
−
ACE (Zhang et al., 2025)
+17.1
−
+7.6
HarnessWeaver
Full HarnessWeaver
+8.6
+22.9
+42.0
+10.0
+25.3
+16.4
Results on the fixed development sets in Figure 3 further show that persistent updates transfer beyond the active evolution batch. ALFWorld starts from
D
=
D_&#123;0&#125;=70\%
and finishes at 75%. Omni-MATH rises rapidly from 40%, remains near 80% at most checkpoints, and reaches 90% at Round 24. These results align with the gains on the primary stream and indicate that HarnessWeaver’s learned updates transfer across tasks.
Figure 4: Round-wise ALFWorld success across six configurations. Gray dashes mark Full’s frozen reference; each batch starts with first encounter, followed by repeated evaluations of the same tasks.
4.3 Ablation Study
Figure 5: Adaptation-surface controls on ALFWorld (70 tasks) and Omni-MATH (100 tasks). Gray, gold, and blue denote each run’s frozen reference, first-encounter success, and final-round success, respectively.
We isolate the object of adaptation with two independently rerun internal controls. Harness-only fixes the executor and permits only harness updates, whereas Model-only freezes the initial component set and permits only model-routing updates. Figure 5a shows first-encounter success of 54.3% and 48.6%, respectively, compared with 58.6% for full HarnessWeaver in Table 2. The 4.3-point gap between Harness-only and Full is smaller than the 10.0-point gap for Model-only, while Full also achieves the highest final-round success (81.4%, versus 62.9% and 75.7%, respectively). Full leads on both metrics in these runs, supporting the design choice to retain both adaptation capabilities; the figure displays each run’s own frozen starting point to contextualize the comparison. Appendix G.2 specifies the mutable state and retained protocol of each control.
On Omni-MATH, Full achieves 55%/65% first/final success, compared with 47%/56% for Model-only and 11%/9% for Harness-only (Figure 5b). Model-only substantially outperforms Harness-only, indicating a prominent role for executor selection in this environment. Together, ALFWorld and Omni-MATH illustrate complementary adaptation demands in the evaluated runs: harness adaptation plays a larger role on embodied interaction, whereas executor selection plays a larger role on mathematical reasoning, and Full outperforms both single-surface controls on both benchmarks, supporting the retention of both adaptation capabilities.
4.4 Cost and Efficiency
Figure 6: Online tokens (M): execution (blue), evolution and replay (red). All = Unconditional Admission.
The four variants remove native-peer validation, lifecycle transitions, KPI feedback, or the counterfactual performance Gate (Appendix G.3). Appendix Table 18 compares these cost-oriented control policies that trade off adaptation performance, validation expenditure, and persistent-state management, with Full retaining all controls as a reference. On ALFWorld, Source-Only Validation, Persistent Retention, and Unconditional Admission reduce total online tokens by 14.4%, 10.5%, and 34.0%, respectively. Relaxed control policies thus provide lighter-weight operating points on shorter streams, whereas Full enforces stricter admission and lifecycle safeguards (Appendix Table 18). Figure 6 and Appendix Table 16 give the corresponding costs.
These policies also change how accumulated experience is managed. Native peers supply applicability evidence beyond repaired source tasks; on Omni-MATH, Full reaches 55% first-encounter success versus 45% for Source-Only Validation. As skills, tools, and configurations accumulate, lifecycle management maintains execution eligibility and dependencies, addressing longer-term selection and context-budget pressure. Outcome-Agnostic Selection yields 52.4%/68.4% macro first/final success versus Full’s 56.8%/73.2%, supporting the value of historical feedback for selection. Unconditional Admission saves validation but reaches 67.1% ALFWorld final success versus Full’s 81.4%. These results motivate choosing a control policy jointly by accuracy, resource expenditure, and reuse requirements (Appendix G.3).
Under the matched five-round-per-batch protocol, Table 3 compares accuracy and total online tokens across the adaptation-surface controls. On ALFWorld, Full achieves the highest first-encounter and final-round success while using 8.1% fewer total tokens than Harness-only; Model-only spends fewer tokens but trails Full by 10.0 points at first encounter and 5.7 points at final round. On Omni-MATH, Full achieves higher accuracy than both single-surface controls while using fewer total online tokens, reducing total tokens by 65.5% relative to Harness-only and by 21.9% relative to Model-only. Exact per-category token breakdowns appear in Appendix Tables 16 and 17.
Table 3: Protocol-matched (five rounds/batch) accuracy (%) and total online tokens (M) for adaptation-surface controls. Best value in each column is bolded (
↑
\uparrow
higher is better;
↓
\downarrow
lower is better).

ALFWorld
Omni-MATH
Method
First
↑
\uparrow
Final
↑
\uparrow
Tokens (M)
↓
\downarrow
First
↑
\uparrow
Final
↑
\uparrow
Tokens (M)
↓
\downarrow
Harness-only
Model-only
Full HarnessWeaver
4.5 Choosing Model, Harness, or Joint Revisions
Harness changes target procedural failures, such as repeated search, omitted subgoals, and unverified termination on ALFWorld, or premature submission, malformed answers, and omitted answer checks on Omni-MATH. Model changes target capability bottlenecks that persist despite adequate procedural support, such as recurring failures in multi-step action planning or key mathematical derivations; these motivate testing a better-suited executor rather than adding further procedural constraints.
Joint changes should be compared when procedural and reasoning difficulties interact: the harness supplies search, subgoal, or answer-checking support, while the executor performs the corresponding planning and derivation. When neither single-surface revision sufficiently recovers the tasks, but a joint candidate provides stronger evidence on the same source tasks and peers while satisfying resource constraints, the system selects both changes. Logged ALFWorld trial selections include 13 routing, 7 harness, and 3 joint selections, confirming that all three surfaces are used in practice. Asset-count and lifecycle statistics are provided in Appendix D.3.
4.6 Configuration Reuse and Cross-Task Transfer
To examine whether retained configurations continue to be reused, we select one representative executor–component configuration from each benchmark and trace its subsequent online selections and outcomes. The ALFWorld configuration handles tasks requiring the agent to retrieve a specified object and examine it using a designated lamp; the Omni-MATH configuration handles combinatorics problems, such as counting and arrangements. Table 4 records 24 successes in 30 uses and 109 in 140, respectively. These counts include repeated-task rounds and illustrate continued reuse of the retained configurations.
Table 4: Two retained configurations and their recorded subsequent online use. Selections include repeated-task rounds.
Task scope
Executor
Uses
Successes
Rate
ALFWorld: examine under light
9B
Omni-MATH: combinatorics
Flash
To further examine cross-task generalization, we cross the round-12 original harness and its retained search revision with 27B and Flash on 25 ALFWorld cooling tasks not encountered in the original run. All four configurations use the same tasks, seed, environment, and execution budgets, with online updates disabled. Original and Revised in Table 5 refer to the two harnesses, with the executor held fixed within each row.
With executor identity fixed, the retained revision solves one additional task with 27B and two with Flash, increasing success point estimates by 4 and 8 percentage points. This provides evidence of harness transfer beyond the tasks used to generate and admit the revision, complementing the online reuse records.
Table 5: Crossed replay on 25 tasks not encountered in the original run, with each executor held fixed.
Executor
Original
Revised
Change
Qwen3.8-27B
17/25 (68%)
18/25 (72%)
+4 pts
Qwen3.7-Flash
13/25 (52%)
15/25 (60%)
+8 pts
4.7 Case Studies
Observed failure  ALFWorld salt-shaker task
9B places the object in drawer 1 instead of drawer 2, then repeats 21 actions in 30 steps.
Model-only
Executor: 9B
→
\rightarrow
27B Keep the existing component assembly.
Harness-only
Keep the executor. Propose revised execution controls.
Joint
Propose a new executor together with revised execution controls.
Compare execution evidence on the same failure scope
Replay on the source failure and a matched native peer using the environment verifier.
Recorded selection  Model-only
Source and peer solved; 24.5% of incumbent tokens and 21.8% of latency. Retain an ACTIVE route and exact-assembly playbook with applicability evidence.
Figure 7: Three candidate intervention surfaces for the ALFWorld salt-shaker case (Appendix C.1). The reported outcome is the selected model-only update.
From a failed action sequence to a reusable configuration.
The task in Appendix C.1 asks the agent to place the salt shaker beside the coffee machine in the second drawer. Despite observe-first and verify-before-finish components, 9B places it in the first drawer and repeatedly examines, opens, and closes that drawer. Repetition consumes 21 of the 30 allowed steps, and the final reward is zero. Because the tool protocol and environment remain valid, the trajectory enters adaptation as a behavioral failure. Attribution groups the wrong-goal choice and repetitive recovery into a shared mechanism, defining the failure scope for the three candidate directions in Figure 7.
Validation finds that replacing 9B with 27B while retaining both components solves the source task and a same-family native peer, using 24.5% of the incumbent tokens and 21.8% of its latency. The system therefore selects the model-only revision and saves an ACTIVE routing rule and exact-assembly playbook. The retained record links the executor, existing components, applicability scope, and execution evidence for subsequent task-conditioned selection. This case makes the transition from failure diagnosis, through execution testing, to a persistent configuration explicit.
Head-to-head selection of joint and harness-only interventions.
Logged validation traces also illustrate how applicability evidence and lexicographic ranking govern selection among competing candidates on the same failure scope. Table 6 compares all three candidate surfaces on a Round 20 ALFWorld pick_two failure cluster (two failed source tasks and two matched native peers). All three candidates recover 1/2 source tasks, but they separate on native-peer transfer: revising only the search skill solves 0/2 peers and switching only the executor solves 1/2 peers, whereas the joint candidate combining the revised search skill with Qwen3.8-27B solves both native peers (3/4 overall) at
×
0.59\times
incumbent per-attempt tokens and
×
0.81\times
latency, winning selection into PROBATION under the ranking rule. Conversely, on a Round 18 pick_two carry-order failure (CD-Safe), both the carry-workflow skill (Harness-only) and a competing joint candidate solve 1/1 source task and 1/1 native peer; the harness-only candidate is selected into ACTIVE under the predefined lexicographic ranking because it incurs no API monetary charge and uses fewer per-attempt tokens (
×
0.82\times
vs.
×
0.97\times
), whereas the joint candidate has lower latency (
×
0.35\times
vs.
×
0.43\times
). Appendix C.2 provides a complementary Omni-MATH recovery trace.
Table 6: Head-to-head validation on the same ALFWorld Round 20 pick_two failure scope (2 source tasks, 2 native peers). Ratios use the archived per-attempt resource normalization relative to the incumbent.
Candidate surface
Source
Peer
Overall
Tokens
Latency
Outcome
Harness-only
1/2
0/2
1/4
×
0.91\times
×
0.80\times
Not selected
Model-only
1/2
1/2
2/4
×
0.55\times
×
0.79\times
Not selected
Joint
1/2
2/2
3/4
×
0.59\times
×
0.81\times
Selected (PROBATION)
5 Conclusion
HarnessWeaver treats task-scoped model–harness combinations as the unit of continual adaptation and experience reuse. By evaluating executor changes, harness changes, and joint changes through execution, it determines which parts of the current configuration to change or preserve, and retains validated combinations for subsequent tasks. In the completed runs, ALFWorld first-encounter success improves by 8.6 points over the frozen baseline and reaches 81.4% on task-weighted final rounds; Omni-MATH rises from 13.0% to 55.0% at first encounter and reaches 65.0% on final rounds. Across both benchmarks in the evaluated runs, Full outperforms both Harness-only and Model-only on first-encounter and final-round success—while also using fewer total online tokens than both controls on Omni-MATH—supporting the value of retaining both model-routing and harness-adaptation capabilities under evidence-constrained selection.
Limitations
We evaluate HarnessWeaver on ALFWorld and Omni-MATH, covering environmental interaction and mathematical reasoning. Online adaptation requires candidate validation and multiple rounds of task evaluation, so expanding task streams, executor combinations, and independent repetitions incurs substantial inference and environment-interaction costs. The current experiments focus on model and harness adaptation choices, cross-task transfer, and within-batch evolution. Longer runs are needed to examine selection efficiency, maintenance costs, and performance stability as components continue to accumulate. Future work will broaden the range of tasks and executors and assess these long-term behaviors through multiple independent runs.