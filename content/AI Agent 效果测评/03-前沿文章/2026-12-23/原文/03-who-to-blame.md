# 原文存档｜When Agents Fail: Model or Harness--Who's to Blame?

> 来源：arXiv:2610.32483v1（cs.AI）　｜　日期：2026-10-23
> 原文链接：https://arxiv.org/abs/2610.32483
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

LLM agents combine models with execution harnesses, so agentic benchmark performance reflects their joint behavior. We argue that harnesses should therefore be evaluated through their interactions with underlying models. We develop a framework combining five complementary measures: (i) Valid Completion Rate (VCR), how reliably agents finish normally and deliver evaluable results, irrespective of task correctness; (ii) Model–Harness Fit, how well a harness supports task achievement through valid completion for a given model; (iii) Cross-Model Fit, a harness’s overall suitability across evaluated models; (iv) Interaction Residuals, pairing-specific execution strengths and weaknesses hidden by component-level summaries; and (v) Token Load, the token demands of agent execution, including failed attempts. We evaluate four general-purpose harnesses (OpenCode, Codex CLI, Pi CLI, and DeepAgents) with four core models, plus two fixed native model–harness systems, on six benchmarks covering context management, tool use, long-context planning, multimodal interaction, and artifact handoff. Including native references and stress conditions, 111 evaluation settings yield 52,168 trajectories. Harness rankings vary across models and benchmarks; task performance and valid completion can favor different pairings, and similar task scores can accompany distinct execution profiles. OpenCode ranks first in cross-model performance, while DeepSeek V4 Flash Preview maintains consistently high Mean VCR across harnesses on the shared four-benchmark panel. These findings support evaluating model–harness interactions, training transferable harness-use capabilities in models, and harness designs adapted to the model and task.
1 Introduction
Figure 1: Overview of the model–harness evaluation framework.
Classical views describe intelligent agents as goal-oriented systems that continuously perceive their environment, maintain internal state, select actions, and improve behavior through feedback (Wooldridge and Jennings, 1995; Wang et al., 2024). An LLM agent implements this paradigm by integrating a large language model (LLM) into an executable system for perception, reasoning, and action in external environments (Yao et al., 2023). At the system level, an LLM agent combines its model with an execution layer, the agent harness, that connects the model to the environment (Guo et al., 2026; Kwa et al., 2025; Yao et al., 2026). The harness provides mechanisms for observation processing, context management, tool and action interfaces, workflow control, state management, execution, evaluation, and error handling. By controlling how information is presented to the model and how its outputs are executed, the harness shapes agent behavior and task performance (Zhang et al., 2025b).
Under this system view, end-to-end benchmark performance reflects the joint behavior of the model–harness system rather than model capability alone (Yang et al., 2024; Yao et al., 2026). Yet most benchmarks remain task-centric, evaluating fixed model–harness configurations by task success or aggregate reward while treating the harness as part of the setup. These evaluations summarize system-level success; execution diagnostics and crossed comparisons provide complementary views of performance sources. Failures may reflect insufficient model capability, ineffective harness use, or harness limitations in observation processing, action interfaces, state management, or recovery (Ma et al., 2024; Zhu et al., 2026; Yao et al., 2026). An empirical issue study reports failures occurring only when particular model behaviors interact with harness parsing, control flow, or context handling (Chen et al., 2026). Conversely, high performance may partly reflect the harness’s task-specific workflows or additional computation (Lou et al., 2026; Lee et al., 2026). Controlled studies show that changing harnesses can alter performance and rankings with models and tasks fixed (Zhu et al., 2026; Yao et al., 2026). Understanding agent failure therefore requires examining the model, the harness, and their particular pairing through crossed comparisons and execution evidence. This assessment distinguishes failure to solve the task from abnormal termination or invalid evaluator handoff: a run may complete validly without solving the task, or earn task credit despite abnormal termination.
The missing object of evaluation lies at the model–harness boundary. A model’s harness-use capability depends on how effectively it can interact with a given harness: the same interface, action space, or feedback mechanism may be easy for one model to use but challenging for another, while the same model may behave differently under different harness designs (Yang et al., 2024; Yao et al., 2026). Accordingly, harness difficulty should be understood as a model-dependent interaction cost introduced by the harness’s observation format, action interface, state management, control flow, and recovery mechanisms. When this cost exceeds the model’s harness-use capability, the harness may prevent the model from realizing its underlying capabilities; when the harness provides extensive task-specific support, it may improve performance by contributing part of the task-solving process. Existing task-level evaluations conflate these effects into a single outcome, making it difficult to distinguish model capability from harness effects (Messick, 1995; Zhu et al., 2026; Yao et al., 2026). Therefore, evaluating agents requires examining both task achievement and valid completion, together with how these outcomes vary across model–harness pairings.
We develop metrics to analyze model–harness interaction through task performance and operational validity. Valid Completion Rate (VCR) measures how often attempts terminate normally with valid evaluator handoff, regardless of task correctness. Model–harness Fit and Cross-Model Fit summarize task performance from valid completions for individual models and across models. We analyze their diagnostic value and robustness, failure patterns, and resource use. We implement a common agent adapter for this study, preserving native execution loops under matched tasks and controlled execution conditions. We cross four general-purpose harnesses—DeepAgents, OpenCode, Pi CLI, and Codex CLI—with multiple models on six benchmarks: SWE-bench-45 (Jimenez et al., 2024; Chowdhury et al., 2024), Terminal-Bench 2 (Merrill et al., 2026), VitaBench (He et al., 2026), LOCA-Bench (Zeng et al., 2026), ClawMark (Meng et al., 2026), and AgentSkillOS (Li et al., 2026). Fixed native systems add complete-system references. Figure 1 summarizes the evaluation framework.
Harness rankings vary across models and benchmarks in both task performance and operational validity, which can favor different harnesses for one model. Their joint distribution distinguishes execution profiles among configurations with similar success rates: clean runs may leave tasks unsolved, while non-clean runs may succeed or earn continuous-score credit. Pair-specific VCR deviations beyond model and harness averages also change sign across benchmarks. Resource use varies across models and tasks: the lightest harness changes across configurations, and lower token use can accompany lower outcomes. Low use can reflect premature termination; high use can include repeated failed actions. Cross-Model Fit identifies a stable aggregate leader on the evaluated panel, but model-specific preferences and intermediate ranks depend on its models and benchmarks.
These findings motivate joint assessment of task performance and operational validity: their joint distribution identifies task progress achieved through valid completion, while resource use describes its cost. Harness use should be trained and evaluated as a transferable capability across interfaces, including action construction, feedback use, recovery, and stopping. Harness design should adapt observation, recovery, and resource-control policies to the model and task.
2 Related Work
Harness design and optimization.
LLM agents couple a model to an execution layer that constructs observations, exposes actions, maintains state, and closes the feedback loop. ReAct made this loop explicit, while SWE-agent and OpenHands showed how interfaces and runtime infrastructure shape agent behavior (Yao et al., 2023; Yang et al., 2024; Wang et al., 2025). A parallel line treats the surrounding system as an optimization target: GPTSwarm optimizes agent graphs, and ADAS and AFlow search over code-defined agent systems and workflows (Zhuge et al., 2024; Hu et al., 2025; Zhang et al., 2025a). More recent methods optimize constraints, context, full harness implementations, or editable agent code from execution feedback (Lou et al., 2026; Lee et al., 2026; Xu et al., 2026b; Zhang et al., 2026a; Zhang et al., 2026b; Lin et al., 2026). These methods show that the surrounding program can substantially change fixed-model performance. These methods focus on agent-system optimization. Evaluating interaction difficulty, task-solving structure, and pairing-specific compatibility is a complementary objective.
Harness evaluation.
Most agent benchmarks report task outcomes for a complete system (Liu et al., 2024; Mialon et al., 2024; Yao et al., 2025; Fu et al., 2026); AgentBoard adds progress and trajectory diagnostics but remains task-centered (Ma et al., 2024). Recent work addresses execution-layer confounding by crossing native harnesses and models or using shared adapters with standardized traces (Yao et al., 2026; Zheng et al., 2026; Wang et al., 2026a). Harness-Bench and harness-evolution analyses further show that harness effects are model-dependent (Zhang et al., 2026a). Other studies recommend reporting harness–model pairs, resource use, and failure profiles, and matching feedback budgets and held-out tasks (Vats and Golev, 2026; Wang et al., 2026b). Trace-level scaling work further distinguishes useful feedback from raw resource expenditure (Zhang et al., 2026c). These studies complement final-success measurements with rankings and diagnostics of complete configurations. Our work measures task performance and operational validity across model–harness pairings, evaluates their joint contribution to effective operation, and quantifies pairing-specific deviations from additive component averages.
3 Preliminaries
Interpreting agent scores requires specifying the model, harness, and task conditions that produced them (Messick, 1995). We first describe how a model and harness form an executable agent, then distinguish task performance from operational validity and explain how their joint assessment characterizes effective operation. We also establish conditions for comparing model–harness pairings.

Figure 2: Model–harness composition and execution loop. The harness prepares model context and executes approved actions; model outputs
y
t
y_{t}
and executed actions
a
t
a_{t}
are distinct.
3.1 Model–Harness Configurations
An LLM agent combines a language model with an execution harness to interact with an external environment, which holds task state such as repository files or application records. The model proposes text or tool use; the agent harness prepares model context and manages action execution (Guo et al., 2026; de Macedo, 2026). Model proposals are distinct from executed actions, whose results and errors feed back into subsequent steps (Yao et al., 2023; Yang et al., 2024). For a model
M
m
M_{m}
and harness
H
h
H_{h}
, indexed by
m
m
and
h
h
, the executable agent is
𝖠𝗀𝖾𝗇𝗍
m
h
=
H
h

[
M
m
]
\mathsf{Agent}_{m,h}=H_{h}[M_{m}]
. The environment and task success criteria remain outside the harness. Figure 2 summarizes this loop; Section 3.2 defines its interfaces.
3.2 Formal Runtime Interfaces
At interaction step
t
t
, the environment has state
e
t
e_{t}
, exposes a raw signal
x
t
∼
Ω
⋅
∣
e
t
x_{t}\sim\Omega(\,\cdot\mid e_{t}\,)
, accepts an executable action
a
t
a_{t}
, and evolves as
e
t
+
∼
T
⋅
∣
e
t
a
t
e_{t+1}\sim T(\,\cdot\mid e_{t},a_{t}\,)
, where
Ω
\Omega
and
T
T
are the observation and transition kernels. This partially observed interaction model (Kaelbling et al., 1998) specifies the environment interface. The model
M
m
M_{m}
is a conditional generator whose output proposal
y
t
y_{t}
may contain text, structured tool-use proposals, or control suggestions.
We define the harness as a stateful runtime with six interfaces:

H
h
=
⟨
Observe
h
Context
h
Control
h
Act
h
Update
h
Govern
h
⟩
H_{h}=\langle\operatorname{Observe}_{h},\operatorname{Context}_{h},\operatorname{Control}_{h},\operatorname{Act}_{h},\operatorname{Update}_{h},\operatorname{Govern}_{h}\rangle.

Observe
h
\operatorname{Observe}_{h}
converts raw feedback into model-usable observations;
Context
h
\operatorname{Context}_{h}
selects and formats instructions, history, tool descriptions, memory, and artifacts;
Control
h
\operatorname{Control}_{h}
coordinates generation, retries, recovery, delegation, requests for input, and stopping;
Act
h
\operatorname{Act}_{h}
maps model proposals to tool or environment operations;
Update
h
\operatorname{Update}_{h}
persists runtime memory and artifacts; and
Govern
h
\operatorname{Govern}_{h}
enforces permissions, budgets, validation, verification, and handoff. This decomposition treats the harness as a runtime substrate rather than a prompt wrapper (Guo et al., 2026; de Macedo, 2026).
The harness maintains runtime memory
μ
t
\mu_{t}
: selected interaction information retained across steps as summaries, memory entries, artifact references, and execution bookkeeping. This implementation-level record is distinct from the external environment state
e
t
e_{t}
. For task goal
g
g
, the observation, context, and generation interfaces are

o
t
=
Observe
h
x
t
μ
t
c
t
=
Context
h
g
o

≤
t
μ
t
y
t
∼
M
m
⋅
∣
c
t
o_{t}=\operatorname{Observe}_{h}(x_{t},\mu_{t}),\qquad c_{t}=\operatorname{Context}_{h}(g,o_{\leq t},\mu_{t}),\qquad y_{t}\sim M_{m}(\,\cdot\mid c_{t}\,).

Here
o

≤
t
o_{\leq t}
denotes the observation history through step
t
t
. The harness interprets and governs
y
t
y_{t}
, executes approved actions, and incorporates environment feedback into memory updates
μ
t
→
μ
t
+
\mu_{t}\to\mu_{t+1}
. A model invocation may lead to zero or more executed actions, whereas the environment transition equation describes a single action
a
t
a_{t}
. Repeated and parallel generations, subagents, persistent memory, and adaptive runtime memory are all instances of this same composition.
3.3 Operational Dimensions and Controlled Comparisons
Building on this execution loop, we distinguish two dimensions of model–harness operation: task performance, how well the final state satisfies the task’s success criterion, and operational validity, whether execution terminates normally with an evaluator-consumable state, regardless of correctness. The same interface can impose different demands across models and tasks (Cronbach et al., 1972). Task success and intermediate-action correctness describe the task-solving process, and task credit may survive abnormal termination. We therefore assess the two dimensions separately for diagnosis and jointly to characterize effective operation: task performance achieved through valid completion of the same attempt.
Crossed comparisons vary the model and harness independently, holding one fixed while changing the other. Task instances and external conditions, including tool access and resource limits, are matched to separate pairing effects from changes in task conditions (Fisher, 1935). Each harness retains its native execution loop and bundled design choices, so the unit of comparison is the complete model–harness system (Holland, 1986).
4 Metric Design
We first measure task performance and operational validity, then compare harnesses on each dimension and jointly through Fit. Interaction residuals describe VCR deviations beyond model and harness averages, while resource metrics quantify execution cost. Cross-benchmark summaries use a balanced panel: the same models and harnesses evaluated in every combination on all included benchmarks. The panel and repetition count used in this study are specified in Section 5.
Task performance and operational validity.
Official evaluator outcomes, averaged over
R
R
repetitions, measure task performance. For operational validity on task
i
i
and repetition
r
r
, let
N
i
r
N_{i,r}
indicate normal termination and
V
i
r
V_{i,r}
an evaluator-consumable submission or final state. A clean run achieves valid completion,
U
i
r
=
N
i
r

V
i
r
=
U_{i,r}=N_{i,r}V_{i,r}=1
, irrespective of correctness. For each model–harness pair with benchmark task set
𝒯
\mathcal{T}
, the Valid Completion Rate (VCR) is

VCR
=
|
𝒯
|

R

∑
i
∈
𝒯
∑
r
=
R
U
i
r
\mathrm{VCR}=\frac{1}{|\mathcal{T}|\,R}\sum_{i\in\mathcal{T}}\sum_{r=1}^{R}U_{i,r}.

Mean VCR averages these rates equally across the included benchmarks for each model–harness pair. We report VCR and Mean VCR as percentages. Section 6.2.2 separates abnormal termination from invalid handoff after normal termination.
Outcome Win Rate and VCR Win Rate.
To compare each dimension across benchmarks, we score harness
h
h
against
h
′
≠
h
h^{\prime}\neq h
within each model–benchmark block using the indicator function

⋅
\mathbf{1}(\cdot)
:

w
h
h
′
=

s
h
>
s
h
′
+
⋅

s
h
=
s
h
′
w_{h,h^{\prime}}=\mathbf{1}(s_{h}>s_{h^{\prime}})+0.5\cdot\mathbf{1}(s_{h}=s_{h^{\prime}}).

Here,
s
h
s_{h}
is the primary outcome for Outcome Win Rate or VCR for VCR Win Rate. Win rates summarize pairwise ordering across benchmarks; aggregation and reporting conventions are given in Section A.4.
Model–harness Fit and Cross-Model Fit.
For a joint assessment, Fit compares task scores earned through valid completion across harnesses for the same model. Let
S
i
r
m
h
b
∈
[
]
S_{i,r}^{m,h,b}\in[0,1]
be the normalized official task score for model
m
m
, harness
h
h
, and benchmark
b
b
, retaining partial credit. Valid attempts contribute their task scores; invalid attempts contribute zero. The mean over all scheduled attempts is

J
m
h
b
=
|
𝒯
b
|

R

∑
i
∈
𝒯
b
∑
r
=
R
U
i
r
m
h
b

S
i
r
m
h
b
J_{m,h,b}=\frac{1}{|\mathcal{T}_{b}|R}\sum_{i\in\mathcal{T}_{b}}\sum_{r=1}^{R}U_{i,r}^{m,h,b}S_{i,r}^{m,h,b}.

For each model and benchmark, let
J
m
b
⋆
=
max
h
′
⁡
J
m
h
′
b
J^{\star}_{m,b}=\max_{h^{\prime}}J_{m,h^{\prime},b}
be the best observed harness score in the candidate panel (Dolan and Moré, 2002). Model–harness Fit, reported as

F
m
h
100F_{m,h}
, averages
J
m
h
b
/
J
m
b
⋆
J_{m,h,b}/J^{\star}_{m,b}
equally over benchmarks
ℬ
\mathcal{B}
; Cross-Model Fit takes the geometric mean across evaluated models
ℳ
\mathcal{M}
:

F
m
h
=
|
ℬ
|

∑
b
∈
ℬ
J
m
h
b
J
m
b
⋆
Cross

Model

Fit

h
=

∏
m
∈
ℳ
F
m
h
/
|
ℳ
|
F_{m,h}=\frac{1}{|\mathcal{B}|}\sum_{b\in\mathcal{B}}\frac{J_{m,h,b}}{J^{\star}_{m,b}},\qquad\mathrm{Cross\text{-}Model\ Fit}(h)=100\left(\prod_{m\in\mathcal{M}}F_{m,h}\right)^{1/|\mathcal{M}|}.

Both indices range from 0 to 100. For example, a model–harness Fit of 80 means reaching 80% of the best observed score from valid completions for that model, averaged equally across benchmarks. Cross-Model Fit ranks harnesses across the evaluated models; its geometric mean penalizes low model-specific Fit (Fan et al., 2023).
Joint-score interpretation and aggregation.
For binary benchmarks,
J
J
is the fraction of scheduled attempts that both succeed and achieve valid completion; for continuous benchmarks, it is the mean task-score contribution from valid completions. When VCR is positive,
J
=
VCR
×
𝔼
⁡
[
S
∣
U
=
]
J=\mathrm{VCR}\times\mathbb{E}[S\mid U=1]
, using VCR as a fraction. The identity
𝔼
⁡
[
S
]
=
𝔼
⁡
[
U

S
]
+
𝔼
⁡
[
−
U

S
]
\mathbb{E}[S]=\mathbb{E}[US]+\mathbb{E}[(1-U)S]
decomposes the official score into contributions from valid completions and other attempts.
Interaction residuals.
Let
v
m
h
v_{m,h}
denote Mean VCR (%) on the balanced panel. We quantify panel-dependent deviations from additive model and harness averages in percentage points as

Δ
m
h
=
v
m
h
−
v
m
⋅
−
v
⋅
h
+
v
⋅
⋅
\Delta_{m,h}=v_{m,h}-v_{m,\cdot}-v_{\cdot,h}+v_{\cdot,\cdot}.

Here, dots denote equal-weight averaging over the corresponding dimensions. Positive values indicate higher VCR than the additive baseline predicts.
Resource metrics.
Token Load is mean token consumption over all scheduled attempts, including failures. Tokens per Clean Run and Tokens per Success divide total consumption by the respective counts. Comparisons require 100% token coverage in matched model–benchmark blocks. Token-use wins favor lower load; outcome-preserving wins require no higher load and no lower official outcome, with at least one strict inequality. Pareto-frontier share measures the fraction of blocks where a harness is undominated. Relative load summarizes token demand within matched model–benchmark blocks; its aggregation is detailed in Section A.4. Tokens quantify logical volume (Section D.7).
Uncertainty and sensitivity.
We use 2,000 paired task-cluster bootstrap replicates, stratified by benchmark and by environment within VitaBench. Sampled tasks retain all repetitions and model–harness observations. Each replicate recomputes outcome, operational validity, interaction, Fit, and matched resource statistics, including each Fit block’s best-harness reference and Token Loads from provider-token records. We report pointwise percentile 95% intervals without multiplicity adjustment; cell-level resource summaries remain descriptive. Intervals summarize task-level sampling variation within the evaluated benchmark suite. Leave-one-benchmark-out analyses assess dependence on benchmark composition.
5 Experimental Setup
We evaluate model–harness pairings on matched tasks using the metrics in Section 4. Implementation and evaluator details are provided in Appendix A.
5.1 Benchmark Suite
We select benchmarks requiring closed-loop action in an external environment or persistent artifact, matched replay from prescribed states with official evaluators, and complementary harness-sensitive demands. Table 1 summarizes their task counts and interaction demands.
Table 1: Benchmark coverage and harness-sensitive interaction demands.
Benchmark
Tasks
Key interaction demands
SWE-bench-45 (Jimenez et al., 2024; Chowdhury et al., 2024)
Repository editing, testing, patch handoff
Terminal-Bench 2 (Merrill et al., 2026)
Stateful terminal interaction
VitaBench (He et al., 2026)
Multi-turn services, domain APIs
LOCA-Bench (Zeng et al., 2026)
Long-context planning, exact-state completion
ClawMark (Meng et al., 2026)
Multi-day workflows, state changes, multimodal inputs
AgentSkillOS (Li et al., 2026)
Skill selection, artifact handoff
5.2 Models and Harnesses
We evaluate four general-purpose harnesses: DeepAgents (LangChain, n.d.), OpenCode (Anomaly, 2026), Pi CLI (Earendil Inc. and Contributors, n.d.), and Codex CLI (OpenAI, 2025). The core models are DeepSeek V4 Flash Preview (DeepSeek-AI, 2026b), MiniMax M3 (MiniMax, 2026), Kimi K2.7 (Moonshot AI, 2026), and Qwen3.6-35B-A3B (Qwen Team, 2026). Two fixed native references complement the crossed panels: GPT-5.5 xhigh (OpenAI, 2026) with Codex CLI, and DeepSeek V4 Pro 0813 (DeepSeek-AI, 2026c) with DeepSeek Harness (DeepSeek-AI, 2026a).
5.3 Evaluation Protocol
Matched execution.
Our common agent adapter initializes tasks and connects models through each harness’s native interface. It matches tool permissions, resource budgets, and termination conditions while preserving native prompts, observation and action interfaces, context management, and execution loops, including recovery and stopping. Original benchmark evaluators score results under unchanged task semantics and success criteria.
Evaluation panels.
Within each benchmark, all supported configurations run the same tasks with
R
=
R=4
repetitions; comparisons fix the task and repetition while varying one component. Four benchmarks use full
×
4\times 4
model–harness panels; ClawMark and AgentSkillOS use
×
3\times 4
panels because DeepSeek V4 Flash Preview lacks the required multimodal support. Cross-benchmark summaries use the common three-model, four-harness panel of 35,472 scheduled attempts in 72 configurations. The primary AgentSkillOS condition is used in this panel; fixed references and stress conditions are reported separately. Fixed native systems provide matched complete-system references outside the crossed indices (Section B.3). Across all core panels, fixed references, and the AgentSkillOS stress condition, we analyze 52,168 trajectories.
Scoring and aggregation.
The primary outcome is the mean official task score over four repetitions, with binary success or continuous credit as appropriate for each benchmark. Operational validity requires normal termination and a valid evaluator handoff, irrespective of task correctness. Benchmark-specific scoring and cross-benchmark aggregation are given in Sections A.3 and A.4.
6 Results and Implications
To understand agent failures, we examine task achievement, valid completion, and resource use across model–harness pairings. We address three research questions:
•	RQ1: Model–Harness Interaction. How do task performance, valid completion, and resource use vary across model–harness pairings and benchmarks?

•	RQ2: Cross-Model Fit. How do harnesses compare across models when task performance and valid completion are evaluated jointly?

•	RQ3: Metric Validity and Robustness. What information do the proposed metrics add beyond task scores, and how sensitive are their conclusions to aggregation choices and the evaluated models and benchmarks?

Table 2: Main outcomes (0–100; scoring in Section A.3). Best/Mean: Best-of-4/Mean-of-4; ClawMark: continuous scores; AgentSkillOS: Task Score (skill_200). Bold/underlined: best/second-best harness per core model and metric, including ties. Fixed references are excluded from highlighting and crossed analyses. Dashes: unevaluated; both DeepSeek models lack multimodal support for ClawMark and AgentSkillOS.
Model
Harness
SWE- bench-45
Terminal- Bench 2
VitaBench
LOCA-Bench
ClawMark
AgentSkill OS
Best
Mean
Best
Mean
Best
Mean
Best
Mean
Best
Mean
DeepSeek V4 Flash Preview
DeepAgents
OpenCode
Pi CLI
Codex CLI
MiniMax M3
DeepAgents
OpenCode
Pi CLI
Codex CLI
Kimi K2.7
DeepAgents
OpenCode
Pi CLI
Codex CLI
Qwen3.6- 35B-A3B
DeepAgents
OpenCode
Pi CLI
Codex CLI
GPT-5.5 xhigh + Codex CLI
DeepSeek V4 Pro 0813 + DeepSeek Harness
6.1 Model–Harness Interaction
Task performance and operational validity favor different pairings.
Harness changes can reverse model rankings within a benchmark (RQ1). On SWE-bench-45, DeepSeek V4 Flash Preview outperforms MiniMax with Codex CLI, while MiniMax leads with OpenCode (Table 2). Harness preferences also depend on the metric: for Kimi, OpenCode leads Outcome Win Rate and Pi CLI leads VCR Win Rate; for Qwen, Codex CLI and OpenCode lead, respectively (Figure 3). On LOCA-Bench, MiniMax–Codex also outperforms both native references (Section B.3).
Figure 3: Task performance and operational validity on the balanced six-benchmark panel, summarized by Outcome Win Rate and VCR Win Rate. Each point represents a model–harness pairing; horizontal and vertical whiskers give the respective pointwise 95% task-cluster bootstrap intervals. Dashed lines: 50% (neutral).
Consistent valid completion across harnesses.
DeepSeek V4 Flash Preview maintains high Mean VCR across all four harnesses on SWE-bench-45, Terminal-Bench 2, VitaBench, and LOCA-Bench: 91.30%–93.98%, a range of 2.68 percentage points. Task outcomes still depend on the harness and benchmark (Table 2).
Pairing-specific deviations complement component averages.
MiniMax–OpenCode and Kimi–Pi exceed additive VCR baselines, with positive aggregate residuals whose pointwise bootstrap intervals exclude zero (Figure 4). Deviations vary by benchmark: Kimi–Codex is below baseline on SWE-bench-45 but above it on LOCA-Bench. Opposing deviations can cancel in aggregate, so benchmark-level profiles reveal interactions hidden by aggregate summaries.

Figure 4: Additive VCR interaction residuals (pp) for the balanced three-model panel.
∗
*
marks pointwise 95% task-cluster bootstrap intervals excluding zero. Benchmark cells report benchmark-specific point estimates.
Cross-model fit complements model-specific choice.
OpenCode has the highest Cross-Model Fit and similar Fit across all three models (RQ2; Figure 5). Codex CLI leads for Qwen, but its lower Kimi Fit reduces its aggregate. Each Fit is relative to that model’s best observed harness on each benchmark: the aggregate supports a shared harness choice, while model-specific profiles guide selection for a known model.
Figure 5: Model–harness Fit and Cross-Model Fit on the balanced six-benchmark panel (0–100). Whiskers: pointwise 95% paired task-cluster bootstrap intervals. Higher values retain more of the best observed joint score.
Table 3: Fit on the balanced six-benchmark panel (0–100). Brackets give pointwise 95% paired task-cluster bootstrap intervals.
Harness
MiniMax M3
Kimi K2.7
Qwen3.6
Cross-model
OpenCode
86.86 [85.11, 88.50]
87.06 [83.02, 90.94]
88.55 [80.84, 93.36]
87.48 [84.06, 89.99]
Pi CLI
73.73 [69.87, 77.73]
76.16 [71.99, 80.27]
81.70 [74.88, 84.98]
77.13 [73.49, 79.62]
Codex CLI
72.37 [68.59, 76.61]
60.45 [56.84, 63.91]
91.21 [85.55, 93.44]
73.62 [70.54, 75.82]
DeepAgents
60.56 [56.35, 64.62]
61.29 [57.11, 65.48]
71.29 [63.99, 76.22]
64.20 [60.57, 66.94]
6.2 Joint Outcomes and Execution Diagnostics
Task achievement and valid completion can diverge.
Non-clean attempts can earn task credit, while clean attempts can leave a task unsolved (Figures 6 and 7). We examine this divergence through continuous-score contributions, execution stages, and a ClawMark action-realization audit.
Figure 6: Joint outcome–validity shares for all 64 configurations (
n
n
: attempts per pairing). Bars sum to 100%; NCS gives non-clean success (%). Four repetitions per task; fixed references are excluded.
6.2.1 Continuous-Score Decomposition
For ClawMark and AgentSkillOS (skill_200), we decompose Mean Score into clean and non-clean contributions. Let
z
i
z_{i}
be attempt
i
i
’s official score on a 0–100 scale,
U
i
U_{i}
its clean-run indicator, and
n
n
the number of scheduled attempts:

Mean
Score
=
n
∑

i
:
U
i
=
z

i
⏟
clean
+
∑

i
:
U
i
=
z

i
⏟
non-clean
\mathrm{Mean\ Score}=\frac{1}{n}\Bigl(\underbrace{\sum_{i:U_{i}=1}z_{i}}_{\text{clean}}+\underbrace{\sum_{i:U_{i}=0}z_{i}}_{\text{non-clean}}\Bigr).

The clean and non-clean contributions sum to the original Mean Score (Figure 7).
Figure 7: Clean/non-clean contributions summing to Mean Score. Right column: VCR (%). ClawMark: 400 attempts per configuration; AgentSkillOS (skill_200): 120. Four repetitions per task; fixed references are excluded.
On ClawMark, Kimi–DeepAgents exceeds the fully clean Kimi–Codex by 46.7 Mean Score points, with nearly a third of its score coming from non-clean attempts. On AgentSkillOS, MiniMax–Codex’s mean within clean attempts exceeds its overall Task Score by 58.4 points, but clean attempts cover just over a third of scheduled runs.
6.2.2 Execution-Stage Decomposition
We partition non-clean runs into pre-normal loss (abnormal termination) and post-normal handoff loss (normal termination without a valid evaluator state). These exclusive stages and VCR sum to 100% (Figure 8).
Figure 8: Exclusive execution stages on the balanced three-model panel: clean completion, pre-normal loss, and post-normal handoff loss sum to 100%. Panels report means by (a) harness and (b) benchmark. Fixed references are excluded.
DeepAgents loses nearly ten times as many runs before normal termination as at post-normal handoff. OpenCode and Pi CLI show the same pattern at lower rates; Codex CLI’s losses are roughly balanced between the two stages.
Terminal-Bench 2, LOCA-Bench, and ClawMark mainly expose pre-normal failures, whereas VitaBench is near ceiling. SWE-bench-45 and AgentSkillOS also expose handoff losses; AgentSkillOS loses 3.4 percentage points more attempts at this stage than SWE-bench-45.
Pre-normal losses direct diagnosis toward interface adherence, timeouts, and recovery; handoff losses toward stopping, finalization, and submission validation. Low scores after clean completion direct trajectory inspection toward planning, action realization, and task-specific support.
6.2.3 Case Study: Action Realization and Clean Completion
We audit Kimi K2.7 on ClawMark to examine whether stated action intent becomes executable actions. Codex CLI and Pi CLI achieve 100.00% and 99.25% VCR, yet score only 11.96 and 11.93. OpenCode scores 58.4 points above Codex CLI with 88.00% VCR; DeepAgents scores 58.65 with 53.25% VCR (Table 4).
A scripted indicator identifies strict action-realization gaps: prospective action intent in reasoning with neither a structured action nor non-whitespace visible text in the same accepted response. Provider retries and no-tool context-compaction generations are treated separately. Native records and control flow classify all 400 attempts per harness; for 48 timed-out OpenCode attempts, its no-fallback control flow establishes no strict gaps in unrecorded stages.
Table 4: Strict Kimi K2.7 action-realization audit on ClawMark. Each harness has 400 attempts. Brackets show pointwise 95% task-cluster bootstrap intervals. For no-event cells, [0,0] reflects zero empirical bootstrap variation within the observed sample. Dashes denote undefined ratios.
Harness
Score Mean
VCR
Affected attempts % [95% CI]
Events per affected attempt
Codex CLI
6.75 [4.50, 9.25]
DeepAgents
0.00 [0.00, 0.00]
OpenCode
0.00 [0.00, 0.00]
Pi CLI
40.50 [36.25, 44.75]
Strict gaps affect 6.75% of Codex CLI attempts and 40.50% of Pi CLI attempts, with none in OpenCode or DeepAgents. Pi has six times as many affected attempts and recurring events; Codex has one event per affected attempt. This pattern coincides with the score split across harnesses, while affected attempts score less than 1.3 points below unaffected attempts within each of Codex and Pi.
Recovery policies differ: Codex retries malformed-action JSON, Pi restarts only after continuation-role errors, OpenCode has no external fallback, and DeepAgents runs a finalization pass. All but one Codex event and every Pi event have no linked later response; the remaining Codex retry is unresolved. High VCR can thus coexist with action-realization gaps. Trajectory-level diagnostics therefore complement VCR.
6.3 Metric Validation and Robustness
For RQ3, we compare Fit components and assess ranking sensitivity to sampling, normalization references, and panel composition.
Table 5: Comparison metrics and Fit ablations on the common three-model panel. Outcome-only replaces
U

S
US
with
S
S
; arithmetic replaces the cross-model geometric mean. Aggregation details: Section A.4.

Win rate (%)
Fit variants (0–100)
Harness
Outcome
VCR
Outcome-only
Arithmetic
Cross-model
OpenCode
Pi CLI
Codex CLI
DeepAgents
Fit components and diagnostic value.
The outcome-only variant removes the valid-completion gate; the arithmetic variant replaces the cross-model geometric mean (Table 5). Joint and official scores coincide in 37 of 72 benchmark-level cells; counting credit only from valid completions reduces scores in the other 35. For MiniMax on SWE-bench-45, this reverses the DeepAgents–Codex ordering: DeepAgents scores 31.11 officially and 25.56 jointly, whereas Codex scores 30.56 under both measures. On ClawMark, non-clean attempts contribute 17.43 points to Kimi–DeepAgents’ score, the largest cell-level gap.
Geometric aggregation lowers Codex CLI’s index by 1.06 points relative to the arithmetic variant, the largest reduction among the four harnesses. Both substitutions preserve the overall ordering; the outcome-only variant also preserves each model’s harness ordering.
Uncertainty and panel sensitivity.
The Pi–Codex Cross-Model Fit difference is 3.50 points, with a pointwise 95% paired bootstrap interval of
[
−
]
[-0.26,7.05]
(resampling in Section 4).
Table 6: Cross-model Fit after omitting one model or benchmark. Calculation details: Section A.4. DA: DeepAgents; OC: OpenCode; Pi: Pi CLI; CX: Codex CLI.
Omitted

DA
OC
Pi
CX
Order
Model
MiniMax
O

C
>
P

i
>
C

X
>
D

A
OC>Pi>CX>DA
Model
Kimi
O

C
>
C

X
>
P

i
>
D

A
OC>CX>Pi>DA
Model
Qwen
O

C
>
P

i
>
C

X
>
D

A
OC>Pi>CX>DA
Benchmark
SWE-45
O

C
>
C

X
>
P

i
>
D

A
OC>CX>Pi>DA
Benchmark
TB2
O

C
>
P

i
>
C

X
>
D

A
OC>Pi>CX>DA
Benchmark
Vita
O

C
>
P

i
>
C

X
>
D

A
OC>Pi>CX>DA
Benchmark
LOCA
O

C
>
P

i
>
D

A
>
C

X
OC>Pi>DA>CX
Benchmark
Claw
O

C
>
P

i
>
C

X
>
D

A
OC>Pi>CX>DA
Benchmark
Skill
O

C
>
C

X
>
P

i
>
D

A
OC>CX>Pi>DA
Omitting any harness preserves the survivors’ relative ordering, but changes their scores when the omitted harness supplied a best-score reference. Recomputing Fit after omitting any single model or benchmark leaves OpenCode first (Table 6). Intermediate ranks vary: omitting Kimi places Codex CLI above Pi CLI, while omitting LOCA-Bench places it below DeepAgents.
Leave-one-model-out selection diagnostic.
For each held-out model, we select a harness using the two remaining models and evaluate its Fit against the held-out model’s full harness panel. Outcome Win Rate, VCR Win Rate, outcome-only Fit, and joint Fit all select OpenCode in all three folds. It is the best harness for MiniMax and Kimi; its Qwen Fit is 2.66 points below Codex CLI (Table 7). This retrospective diagnostic compares selection across the observed models.
Table 7: Leave-one-model-out selection diagnostic. Fit, outcome-only Fit, Outcome Win Rate, and VCR Win Rate all select OpenCode using the two remaining models. Regret is the difference, in Fit points, between the held-out model’s best single-harness Fit and the selected Fit.
Held-out model
Selected Fit
Best harness
Best Fit
Regret
MiniMax M3
OpenCode
Kimi K2.7
OpenCode
Qwen3.6
Codex CLI
6.4 Resource Use and Repeated-Run Behavior
Resource use informs harness choice.
Across complete primary comparison blocks, Pi CLI leads token-use win rate, while OpenCode leads outcome-preserving win rate and Pareto-frontier share (Table 8). Codex CLI has the highest outcome and lowest tokens per success for every model on LOCA-Bench. On ClawMark, OpenCode outperforms DeepAgents with fewer tokens for all three models, whereas Kimi’s low-load Pi and Codex runs score only 11.93 and 11.96. Token Load must be read alongside outcomes: low load can reflect early failure, and high load can include repeated ineffective actions.
Table 8: Matched resource comparisons (18 complete primary model–benchmark blocks; 72 cells). First three columns: %; brackets: pointwise 95% bootstrap intervals; bold/underlined: best/second-best. Definitions and resampling: Section 4.
Harness
Token-use win rate
Outcome-preserving win rate
Pareto-frontier share
Relative load
DeepAgents
51.85 [44.44, 53.70]
14.81 [11.11, 22.22]
50.00 [27.78, 55.56]
1.095 [1.043, 1.159]
OpenCode
44.44 [40.74, 51.85]
35.19 [31.48, 44.44]
61.11 [50.00, 72.22]
1.150 [1.112, 1.202]
Pi CLI
55.56 [50.00, 61.11]
24.07 [20.37, 33.33]
50.00 [38.89, 66.67]
0.906 [0.827, 0.967]
Codex CLI
48.15 [44.44, 51.85]
24.07 [16.67, 27.78]
55.56 [44.44, 61.11]
0.877 [0.838, 0.927]
6.4.1 Repeated-Run Outcomes and Stress Conditions
Figure 9: Repeated-run gaps and resource tails. (a) Best-of-4 minus Mean-of-4 for 76 core crossed configurations; thick segments: interquartile ranges; filled points: medians. (b) Mean versus median Token Load for 90 fully covered primary cells with both statistics; dashed line: equality. The three most skewed cells are highlighted.
Best-of-4 exceeds Mean-of-4 in all 76 configurations in Figure 9(a). VitaBench has the largest median gap, about 14 percentage points above LOCA-Bench’s smallest gap. MiniMax–OpenCode’s gap on SWE-bench-45 is 19.4 points. Fixed references show the same pattern on SWE-bench-45, Terminal-Bench 2, and VitaBench. Run-to-run variation in task success persists alongside reliable protocol completion.
Under stress, VitaBench’s Cross environment is harder than every single-domain environment for every configuration. Increasing AgentSkillOS’s skill pool from 200 to 900 reduces GPT-5.5–Codex Task Score more than VCR.
6.4.2 Resource Profiles and Failure Tails
Token Load is strongly right-skewed: means exceed medians in 89 of 90 fully covered primary cells, and the three highlighted means are roughly seven to twelve times their medians (Figure 9(b)). Within a model–benchmark block, harness loads can differ by more than an order of magnitude; the lightest harness changes across models and benchmarks. Table 30 reports Token Load, tokens per success, and coverage for all 111 primary, stress-condition, and fixed-reference cells.
Failure tails and fixed systems.
The highest-token 5% of Qwen–Pi SWE runs consume about 83% of that configuration’s tokens, and failed attempts account for almost all its token use. Fixed systems also show large benchmark differences: GPT-5.5–Codex uses about fourteen times as many tokens per attempt on ClawMark as on VitaBench. DeepSeek V4 Pro 0813–DeepSeek Harness uses over two orders of magnitude more on LOCA-Bench than on VitaBench, with complete token coverage in both cells; failed attempts consume over three-quarters of its Terminal-Bench 2 tokens.
6.5 Implications for Evaluation, Training, and Harness Design
Evaluation.
Ranking reversals motivate crossed evaluation on matched tasks. Use model-conditioned outcomes, VCR, and execution diagnostics to distinguish task failure from execution or handoff failure. Cross-Model Fit supports a harness shared across models; benchmark profiles, uncertainty, and resource use reveal pairing differences and their costs.
Model training.
Native- and mixed-harness RL provide trajectories from diverse execution interfaces (Xu et al., 2026a; Song et al., 2026; Wei et al., 2026). Our ranking reversals motivate pairing the same training tasks with multiple harnesses to develop transferable action realization, feedback use, recovery, and stopping. Non-clean successes motivate combining task rewards with execution validity feedback. Evaluate outcomes, VCR, and Fit on held-out tasks and unseen harnesses under matched training budgets.
Harness design.
Use model-specific Fit and VCR profiles to guide interface, recovery, and context-management choices. Feedback should distinguish rejected from executed operations, and compression should retain task-relevant state. Adapt resource limits to the model and task, bound failed retries, and detect stagnation and repeated actions. Reserve verification and handoff budgets. Component ablations can assess which mechanisms improve outcomes.
7 Conclusion
We presented a framework for evaluating model–harness interaction through task performance, valid completion, and resource use. Across six benchmarks, harness rankings depend on the model and task, and similar task scores can accompany different execution profiles. These findings show that interpreting agent failures requires examining both components and their particular pairing. Task failure must be distinguished from execution or handoff failure: valid completion can leave a task unsolved, while abnormal termination can coexist with task credit. Model–harness Fit and Cross-Model Fit summarize task performance achieved through valid completion, while VCR and trajectory diagnostics provide information on execution failures beyond task scores. These findings support evaluating model–harness pairs and designing harnesses for reliable, efficient operation across models. They also motivate treating harness-use capability as a training objective, with the goal of sustaining strong task performance and valid completion across diverse execution interfaces, including harnesses unseen during training.