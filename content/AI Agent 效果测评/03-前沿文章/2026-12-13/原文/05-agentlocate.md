# 原文存档｜Who Broke the System? Failure Localization in LLM-Based Multi-Agent Systems

> 来源：arXiv:2607.07989v1（cs.AI）　｜　日期：2026-07-08
> 原文链接：https://arxiv.org/abs/2607.07989
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Large language model (LLM) based multi-agent systems enable complex problem solving through coordinated reasoning and action, but their distributed structure also introduces new challenges in diagnosing system-level failures. When an execution fails, identifying which agent is responsible and at what point the trajectory first becomes irreversibly misdirected is difficult due to long-horizon interactions and tightly coupled agent behaviors. In this paper, we study the problem of failure localization in LLM-based multi-agent systems and present AgentLocate, a framework that attributes failures to both a specific agent and the earliest decisive step. AgentLocate combines an LLM-based judging mechanism with multi-perspective verification by independent evaluators, whose assessments are aggregated using a confidence-aware strategy. The resulting feedback is further used to adapt the judge through lightweight fine-tuning, improving attribution quality. We evaluate AgentLocate on two complementary benchmarks covering diverse tasks, agent configurations, and trajectory lengths. Experimental results show that AgentLocate consistently outperforms existing failure localization methods in identifying both responsible agents and failure steps, while remaining efficient in terms of token usage and running time.

1 Introduction
Large language model (LLM) based multi-agent systems (Li et al., 2024; Hong et al., 2024; Li et al., 2023; Wu et al., 2024; Han et al., 2024; Talebirad & Nadiri, 2023) have recently gained prominence as an effective framework for tackling problems that exceed the capabilities of a single language-model-driven agent. By distributing responsibilities across specialized components, these systems enable richer forms of reasoning, more flexible planning, and coordinated workflows that span diverse domains. They have been applied to areas such as software engineering (Qian et al., 2024; Tufano et al., 2024), scientific discovery (Boiko et al., 2023; Ferraro et al., 2025), information gathering (Shen et al., 2023; Sun et al., 2025), and complex web-based tasks (Zhou et al., 2023; Mialon et al., 2023), where collaborative agent behaviors can yield stronger performance than isolated models. This growing adoption highlights the potential of multi-agent architectures as a foundation for building increasingly capable AI systems.
Despite these advantages, the increasing adoption of LLM-based multi-agent systems has also revealed a growing set of reliability concerns. The very features that make multi-agent architectures powerful, such as distributed decision making, role specialization, and tool-mediated interactions, also create new pathways for failures to arise (Zhang et al., 2025d; Cemri et al., 2025; Kong et al., 2025). Unlike single-agent pipelines, where errors typically stem from a localized misprediction, multi-agent systems introduce interdependent behaviors in which a subtle mistake by one component can ripple across subsequent steps, distort shared state, or derail collaborative planning. These intertwined execution paths make it difficult to determine not only when a failure occurs but also which agent or interaction first pushed the system off course. As multi-agent workflows become more intricate and are deployed in increasingly realistic environments, understanding and diagnosing these failure dynamics becomes essential for ensuring dependable operation.
Automatic failure localization in LLM-based multi-agent systems has recently attracted growing attention, with several methods (Zhang et al., 2025c; Zhang et al., 2025d; Banerjee et al., 2025; Kong et al., 2025) proposed to attribute failures to a responsible agent and a decisive step. However, our empirical results suggest that existing approaches remain only partially effective, largely because multi-agent failures emerge from long-horizon, intertwined execution paths where causal responsibility is diffuse and difficult to isolate. For example, counterfactual replay methods like AgenTracer (Zhang et al., 2025c) are closer to causal testing in principle, yet their conclusions can be unstable in multi-agent settings because altering one step often changes subsequent prompts, tool outcomes, and coordination patterns, making the failure-inducing action hard to pin down consistently across variants. In contrast, template- or taxonomy-driven methods like AEGIS (Kong et al., 2025) infer agent responsibility by matching behaviors to predefined error patterns, but this reliance on curated categories limits coverage for emergent reasoning and coordination breakdowns that do not align cleanly with pre-specified error patterns. Another straightforward solution is to apply existing poisoning forensics approaches (Zhang et al., 2026; Zhang et al., 2025a) to failure localization in multi-agent systems. However, as demonstrated in our later experiments, these poisoning forensics approaches are not effective in localizing failures in multi-agent systems because they are tailored to attacks that often leave detectable traces even when engineered to remain stealthy, whereas failures in multi-agent systems typically emerge from incremental missteps and coordination drift, leaving no clear traceable origin.
Our contributions: In this paper, we aim to bridge this gap by enabling reliable failure localization in LLM-based multi-agent systems. We propose AgentLocate, a practical framework that pinpoints both the responsible agent and the step at which the trajectory first becomes decisively misdirected. The core motivation is that a single attribution pass is often brittle for long, tool-mediated trajectories, so localization should be treated as a process that can be challenged, verified, and improved rather than a one-shot decision. Concretely, AgentLocate begins by having an LLM Judge produce an explicit hypothesis about the failure location, and it supports both an all-at-once inspection of the full trajectory and a step-by-step protocol that examines the growing prefix to surface the earliest decisive point as soon as sufficient evidence appears. This design makes the method compatible with real multi-agent logs, while keeping the overall pipeline simple enough to run repeatedly during debugging.
AgentLocate then turns this initial hypothesis into a more reliable localization through a Judge-Evaluator refinement stage. After the Judge proposes a candidate agent-step pair, multiple independent Evaluators re-analyze the same trajectory conditioned on that hypothesis, each producing its own predicted location along with a rationale and a self-reported confidence. AgentLocate aggregates these assessments via a confidence-weighted voting scheme, yielding a verified estimate that is less sensitive to the quirks of any single model run or prompt. Importantly, the Evaluators are prompted with diverse styles (e.g., base, concise, and evidence-focused) to encourage complementary reasoning behaviors during verification. Finally, AgentLocate converts the Judge prediction, evaluator feedback, and the aggregated decision into fine-tuning instances and adapts the Judge via parameter-efficient fine-tuning, so that the Judge incorporates the evaluators’ critiques as supervision, improving localization fidelity.
We summarize our main contributions in this paper as follows:
•	• We introduce AgentLocate, a practical framework for failure localization in LLM-based multi-agent systems that identifies both the responsible agent and the earliest decisive step leading to system-level failure.

•	• We design a Judge-Evaluator refinement mechanism that verifies and aggregates independent localization hypotheses using confidence-aware voting, and leverages evaluator feedback to improve the Judge via parameter-efficient fine-tuning.

•	• We perform extensive evaluations on two representative benchmarks, Who&When and Aegis-Bench, showing that AgentLocate consistently outperforms existing failure localization and poisoning forensics approaches across different models, datasets, and evaluation settings, while remaining efficient in token usage and running time.

2 Preliminaries and related work
2.1 LLM-based multi-agent systems: a primer
We consider an LLM-based multi-agent system
ℳ
\mathcal{M}
whose agents jointly respond to a user query
q
q
. Let
𝒩
=
{
…
N
}
\mathcal{N}=\{1,\dots,N\}
be the index set of agents. Following Zhang et al. (2025d); Cemri et al. (2025), we adopt a turn-based protocol, i.e., the interaction unfolds in discrete decision steps, and at each step only a single agent is allowed to act. The multi-agent system
ℳ
\mathcal{M}
is formalized as
ℳ
=
⟨
𝒩
𝒮
{
𝒜
i
}
i
∈
𝒩
ℱ
ρ
⟩
\mathcal{M}=\langle\mathcal{N},\mathcal{S},\{\mathcal{A}_{i}\}_{i\in\mathcal{N}},\mathcal{F},\rho\rangle
, where
𝒮
\mathcal{S}
is the collection of admissible states,
𝒜
i
\mathcal{A}_{i}
is the action space of agent
i
i
ℱ
\mathcal{F}
is the environment transition function, and
ρ
\rho
is a scheduler that specifies which agent acts at each decision step. Formally, we take
ρ
:
{
…
}
→
𝒩
\rho:\{0,1,2,\dots\}\to\mathcal{N},
so that
ρ
⁡
t
\rho(t)
denotes the index of the agent that is allowed to act at time
t
t
. If the active agent at time
t
t
is
ρ
⁡
t
\rho(t)
and it takes action
a
t
∈
𝒜
ρ
⁡
t
a_{t}\in\mathcal{A}_{\rho(t)}
in state
s
t
s_{t}
, then the next state is drawn from
ℱ
⋅
∣
s
t
a
t
ρ
t
\mathcal{F}(\cdot\mid s_{t},a_{t},\rho(t))
Each agent
i
∈
𝒩
i\in\mathcal{N}
follows a policy
π
i
\pi_{i}
that maps the observed state, the user query, and a portion of the past interaction to an action. Let
ℋ
t
⊆
{
a
…
a
t
−
}
\mathcal{H}_{t}\subseteq\{a_{0},\dots,a_{t-1}\}
denote the action history visible at step
t
t
, where
a
a_{0}
is the initial action; then the action taken at time
t
t
by the active agent
ρ
⁡
t
\rho(t)
can be represented as
a
t
=
π
ρ
⁡
t

s
t
ℋ
t
q
a_{t}=\pi_{\rho(t)}(s_{t},\mathcal{H}_{t},q).
We formalize the overall trajectory produced by the multi-agent system
ℳ
\mathcal{M}
in responding to the user query
q
q
as
τ
=
s
a
s
a
…
s
T
\tau=(s_{0},a_{0},s_{1},a_{1},\dots,s_{T})
, where
s
s_{0}
is the initial state, and
T
T
denotes the step at which execution terminates, either because a predefined stopping condition is met or because a terminal state is encountered.
2.2 Related work
LLM-based multi-agent systems: LLM-based multi-agent systems (Li et al., 2024; Hong et al., 2024; Li et al., 2023; Wu et al., 2024; Han et al., 2024; Talebirad & Nadiri, 2023) have emerged as a powerful approach for solving complex tasks through coordinated reasoning and action among multiple agents (Wu et al., 2024; Li et al., 2023; Qian et al., 2024). Prior work studies a range of coordination mechanisms, including role specialization (Talebirad & Nadiri, 2023), structured communication (Li et al., 2023; Qian et al., 2024), deliberative interactions (Du et al., 2023), and adaptive agent topologies (Zhuge et al., 2024; Hu et al., 2024), as well as the integration of external tools for web interaction (Zhou et al., 2023), code execution (Wang et al., 2024), and file manipulation (Chen et al., 2024). Existing systems span different levels of automation, from manually designed frameworks (Wu et al., 2024) to partially (Chen et al., 2025; Yue et al., 2025; Yuksekgonul et al., 2024; Zhuge et al., 2024) and fully automated agentic pipelines (Zhang et al., 2025b; Nie et al., 2025; Gao et al., 2025). Despite steady progress, system-level failures (Zhu et al., 2025; Zhang et al., 2025d; Kong et al., 2025) can still occur due to miscoordination or compounding inaccuracies across agents, motivating the need for methods that improve reliability and analysis in diverse multi-agent settings.
Failure localization for LLM-based multi-agent systems: Failure localization for LLM-based multi-agent systems has gained attention as these systems grow more complex, introducing system-level failures through multi-agent coordination, tool use, and structured interactions. Recent studies (Zhang et al., 2025c; Zhang et al., 2025d; Banerjee et al., 2025; Kong et al., 2025) frame automated failure localization as identifying the responsible agent and the earliest decisive step in an execution trajectory, a task that remains challenging even for strong reasoning models. Representative baselines include AgenTracer (Zhang et al., 2025c), which uses counterfactual trajectory replay to localize responsibility, and AEGIS (Kong et al., 2025), which relies on curated error patterns for agent-level localization. Despite their progress, existing methods still face limitations in localization accuracy and efficiency, motivating further research on precise failure attribution for complex multi-agent systems.
Note that poisoning forensics (Shan et al., 2022; Cheng et al., 2023; Hammoudeh & Lowd, 2022; Jia et al., 2025; Rose et al., 2024; Zhang et al., 2026; Zhang et al., 2025a; Jia et al., 2026; Perry et al., 2019; Gao et al., 2026) addresses a distinct problem, focusing on detecting adversarial manipulations such as corrupted training data or maliciously injected retrieval content that induce incorrect model behavior. In contrast, failure localization aims to identify execution-time failures that arise naturally during system operation. A detailed comparison is provided in Appendix A.
3 The AgentLocate algorithm
Let
t
⋆

τ
t^{\star}(\tau)
denote the decisive failure step (the earliest step at which a single corrected action would reverse the failure outcome) and let
i
⋆

τ
i^{\star}(\tau)
denote the failure-responsible agent scheduled at that step. The full definition of these quantities is provided in Appendix B. We now formally define the multi-agent systems failure localization problem below.
Definition 1 (Multi-agent systems failure localization problem).
Given a query
q
q
and an observed failed trajectory
τ
\tau
that does not successfully fulfill
q
q
, the goal of multi-agent systems failure localization is to infer the pair
i
⋆

τ
t
⋆

τ
(i^{\star}(\tau),\,t^{\star}(\tau))
, which identifies the agent and the earliest step whose misaction is decisive for the system-level failure.
To address this problem, we propose AgentLocate, a framework that performs reliable failure localization through a three-stage iterative cycle of hypothesis generation, multi-perspective verification, and adaptive refinement. To infer
i
⋆
t
⋆
(i^{\star},t^{\star})
reliably, AgentLocate treats localization as a verifiable and improvable process rather than a one-shot decision. An LLM-based Judge first hypothesizes both the responsible agent and the earliest decisive step that causes system-level failure. A set of independent Evaluators with diverse reasoning styles then re-examine the same trajectory, each producing an alternative prediction with a rationale and confidence score. AgentLocate consolidates these via confidence-weighted voting and feeds the resulting assessments back to refine the Judge through parameter-efficient fine-tuning. Through this Judge-Evaluator refinement cycle, AgentLocate achieves accurate failure localization across diverse multi-agent settings.
3.1 Decisive failure hypothesis generation
As noted in prior work (Zhang et al., 2025d; Kong et al., 2025; Banerjee et al., 2025), attributing failures in multi-agent systems requires identifying subtle causal dependencies between actions of heterogeneous agents and the global outcome. The annotation burden for humans is substantial, and agreement among annotators is often low. The LLM-as-a-judge paradigm (Zheng et al., 2023; Kocmi & Federmann, 2023; Chiang & Lee, 2023; Li et al., 2025; Son et al., 2024), developed in recent evaluation research, demonstrates that LLMs can provide structured assessments of complex behaviors by synthesizing long-range dependencies and applying flexible reasoning patterns.
In this work, we operationalize failure localization with an LLM-based Judge that reasons over the logged trajectory and the user query to infer the responsible agent and the earliest decisive step. Let
p
p
denote a prompt specifying a reasoning protocol for interpreting a trajectory
τ
\tau
under a decisive-error criterion. Concretely, we seek a timestep
t
^
\hat{t}
such that replacing the action at
t
^
\hat{t}
with an ideal action would reverse the failure outcome, i.e., the corrected trajectory
ℜ
⁡
τ
t
^
\mathfrak{R}(\tau,\hat{t})
succeeds on query
q
q
. Because
ℜ
\mathfrak{R}
involves an idealized counterfactual intervention, the Judge does not execute
ℜ
\mathfrak{R}
directly. Instead, it approximates this criterion by reasoning over the logged trajectory and the query, and returns the step and corresponding acting agent that it believes best satisfies the counterfactual reversal property. With
i
^
=
ρ
⁡
t
^
\hat{i}=\rho(\hat{t})
as in Eq. (9) (in Appendix B), the hypothesis generation procedure is:

i
^
t
^
=
Judge

p
τ
q
\displaystyle(\hat{i},\hat{t})=\text{Judge}(p,\tau,q).

Since trajectories may span many steps, the reasoning protocol can expose the sequence to the Judge in different ways. In the all-at-once setting (Zhang et al., 2025d), the Judge is given the full trajectory
s
a
s
a
…
s
T
(s_{0},a_{0},s_{1},a_{1},\ldots,s_{T})
together with the query and must directly identify both the agent responsible for the failure and the timestep at which the decisive error occurred. A complementary option is the step-by-step setting (Zhang et al., 2025d), where the Judge observes only the growing prefix
s
a
…
s
t
a
t
(s_{0},a_{0},\ldots,s_{t},a_{t})
at each timestep
t
t
. After each partial reveal, the Judge evaluates whether the current action already satisfies the counterfactual criterion above. If so, it outputs
ρ
⁡
t
t
(\rho(t),t)
; if not, it continues to the next step. This incremental process enables the Judge to identify the earliest decisive event as soon as sufficient evidence appears in the trajectory. The prompts
p
p
used for all-at-once and step-by-step are provided in Appendix C. This module produces a single hypothesis
i
^
t
^
(\hat{i},\hat{t})
based solely on the Judge’s internal reasoning. This dependence motivates an external mechanism that can independently assess, critique, and, when necessary, correct the hypothesis, which leads to the second component of our method.
3.2 Evaluator verification
The decisive failure hypothesis generation module provides a tentative hypothesis
i
^
t
^
(\hat{i},\hat{t})
for the decisive failure location based on the Judge’s internal reasoning. The goal of the evaluator verification module is to scrutinize this hypothesis using multiple independent views of the same trajectory, and to transform the single Judge output into a robust, aggregated label that can subsequently guide adaptive improvement.
To this end, AgentLocate instantiates a set of Evaluators indexed by
h
∈
ℋ
h\in\mathcal{H}
. Each Evaluator receives
τ
q
(\tau,q)
together with the Judge’s hypothesis
i
^
t
^
(\hat{i},\hat{t})
. Evaluator
h
∈
ℋ
h\in\mathcal{H}
is conditioned on its own prompt and reasoning protocol, such as base, concise, or evidence-focused styles. The prompts for these three protocols are shown in Appendix D. The evaluator then re-analyzes the failure and proposes the agent-step pair that it believes best satisfies the decisive-error criterion, without being forced to agree with the Judge. Formally:

i
h
t
h
r
h
c
h
=
Evaluator
h

e
h
τ
q
i
^
t
^
\displaystyle(i_{h},t_{h},r_{h},c_{h})=\text{Evaluator}_{h}(e_{h},\tau,q,\hat{i},\hat{t}),

where
i
h
t
h
(i_{h},t_{h})
is the decisive failure location predicted by Evaluator
h
h
r
h
r_{h}
is a natural-language justification derived from its reasoning process,
c
h
∈
[
]
c_{h}\in[0,1]
reflects its self-reported confidence in this assessment, and
e
h
e_{h}
is the prompt used by Evaluator
h
h
, such as the Base, Concise, or Evidence prompts defined above. Passing
i
^
t
^
(\hat{i},\hat{t})
as an input allows Evaluators to explicitly comment on or depart from the Judge’s proposal, yielding explanations that directly highlight agreement or disagreement with the initial inference.
To consolidate the
H
H
independent judgments, AgentLocate defines a confidence-weighted support function over candidate agent-step locations:

A
i
t
=
∑
h
∈
ℋ
c
h
{
i
h
t
h
=
i
t
}
\displaystyle A(i,t)=\sum_{h\in\mathcal{H}}c_{h}\mathbf{1}\{(i_{h},t_{h})=(i,t)\}.

The verification module then selects the agent-step pair with the highest aggregate support as its final estimate:

i
eval
t
eval
=
arg
⁡
max
i
t
⁡
A
⁡
i
t
\displaystyle(i_{\text{eval}},t_{\text{eval}})=\arg\max_{(i,t)}A(i,t).

This stage therefore produces two complementary outputs: (1) an evaluator-aggregated decisive failure location
i
eval
t
eval
(i_{\text{eval}},t_{\text{eval}})
, and (2) the set of rationales and confidence scores
{
r
h
c
h
}
h
∈
ℋ
\{(r_{h},c_{h})\}_{h\in\mathcal{H}}
that explain and qualify the aggregate decision. The adaptive Judge improvement module uses both the comparison between
i
^
t
^
(\hat{i},\hat{t})
and
i
eval
t
eval
(i_{\text{eval}},t_{\text{eval}})
and the accompanying evaluator feedback to construct training signals that refine the Judge’s future inferences. Our experiments show that treating the Judge’s hypothesis
i
^
t
^
(\hat{i},\hat{t})
or the Evaluators’ aggregated output
i
eval
t
eval
(i_{\text{eval}},t_{\text{eval}})
as the final output leads to poor localization accuracy.
3.3 Adaptive Judge improvement
Because the decisive failure hypothesis generation module depends entirely on the Judge’s internal reasoning process, systematic deviations between the Judge’s predictions and the causal definition of decisive failure would persist unless the Judge is updated accordingly. The verification module in Section 3.2 exposes such deviations and provides explanations indicating where the Judge’s reasoning diverges from the decisive-error criterion. If
i
^
t
^
=
i
eval
t
eval
(\hat{i},\hat{t})=(i_{\mathrm{eval}},t_{\mathrm{eval}})
, then the Evaluators’ analyses support the Judge’s hypothesis, and their rationales can still reveal missing evidence, unclear causal links, or overly late attribution that can be corrected in future reasoning. Conversely, if
i
^
t
^
≠
i
eval
t
eval
(\hat{i},\hat{t})\neq(i_{\mathrm{eval}},t_{\mathrm{eval}})
, the discrepancy highlights a misalignment between the Judge’s assessment and the trajectory’s causal structure. In both cases, the adaptive improvement mechanism uses the evaluator feedback to refine the Judge and reduce future reasoning errors.
To translate these signals into systematic model improvement, we construct explicit training instances that encode the Judge’s prediction, the Evaluators’ assessments, and the aggregated decisive failure location. Specifically, for query
q
q
, AgentLocate constructs an instance:

z
q
=
{
τ
q
i
^
t
^
{
i
h
t
h
r
h
c
h
}
h
∈
ℋ
i
eval
t
eval
}
\displaystyle z_{q}=\{\tau,q,\hat{i},\hat{t},\{i_{h},t_{h},r_{h},c_{h}\}_{h\in\mathcal{H}},i_{\mathrm{eval}},t_{\mathrm{eval}}\}.

The fine-tuning dataset is then defined as
𝒟
=
{
z
q
}
q
∈
𝒬
\mathcal{D}=\{z_{q}\}_{q\in\mathcal{Q}},
which collects instances from a designated refinement set
𝒬
\mathcal{Q}
of failed trajectories that is kept disjoint from the trajectories used for evaluation. After constructing
𝒟
\mathcal{D}
, we fine-tune the Judge on these instances with LoRA (Hu et al., 2022) to better align its reasoning with the causal definition of decisive failure. Let
Judge
ft
\text{Judge}_{\text{ft}}
denote the resulting fine-tuned Judge. For any query
q
q
with trajectory
τ
\tau
, including previously unseen queries at evaluation time, the final decisive failure location is obtained by:

i
final
t
final
=
Judge
ft

p
τ
q
\displaystyle(i_{\text{final}},t_{\text{final}})=\text{Judge}_{\text{ft}}(p,\tau,q).

This adaptive improvement module establishes a feedback-driven refinement cycle: Decisive Failure Hypothesis Generation produces a hypothesis, Evaluator Verification critiques and aggregates external assessments, and Adaptive Judge Improvement updates the Judge to promote increasingly accurate and causally aligned failure attribution over time. The cycle may be repeated on successive batches of failures, improving the Judge as more verified instances are accumulated.
Algorithm 1 in the Appendix shows the pseudocode of our proposed AgentLocate algorithm. For each failed query
q
∈
𝒬
q\in\mathcal{Q}
with trajectory
τ
q
\tau_{q}
, the algorithm first invokes the Judge to generate an initial failure hypothesis
i
^
t
^
(\hat{i},\hat{t})
. Conditioned on this hypothesis, each Evaluator
h
∈
ℋ
h\in\mathcal{H}
independently produces a candidate failure location
i
h
t
h
(i_{h},t_{h})
, together with a rationale
r
h
r_{h}
and a confidence score
c
h
c_{h}
. These evaluator outputs are combined using a confidence-weighted aggregation mechanism to obtain a verified failure location
i
eval
t
eval
(i_{\text{eval}},t_{\text{eval}})
. The Judge hypothesis, evaluator feedback, and aggregated result are then packaged into a refinement instance
z
q
z_{q}
, and the collection of all such instances forms the fine-tuning dataset
𝒟
\mathcal{D}
. Fine-tuning the Judge on
𝒟
\mathcal{D}
yields
Judge
ft
\mathrm{Judge}_{\mathrm{ft}}
, which is then used to localize failures for any query at inference time via Eq. (6).
4 Experiments
4.1 Experimental setup
Datasets and comparison methods: We evaluate on two benchmark datasets: Who&When (Zhang et al., 2025d), comprising Algorithm-Generated and Hand-Crafted subsets, and Aegis-Bench (Kong et al., 2025). For Who&When, we use 50% for training, 10% for validation, and 40% for testing; for Aegis-Bench, we follow the original setting (Kong et al., 2025) with 600 samples for testing and the remaining 8,933 for training. In our method, refinement uses failed training trajectories, and evaluation uses the test split. Full dataset details are provided in Appendix E. We compare AgentLocate against four failure-localization baselines: WhichAgent (Zhang et al., 2025d), AgenTracer (Zhang et al., 2025c), ECHO (Banerjee et al., 2025), and AEGIS (Kong et al., 2025). We additionally compare against two poisoning forensics methods, RAGOrigin (Zhang et al., 2026) and RAGForensics (Zhang et al., 2025a), in Section 5. Full descriptions of all baselines are provided in Appendix F.
Evaluation metrics and parameter settings: For Who&When, we report agent-level accuracy (proportion of failures with the responsible agent correctly identified) and step-level accuracy (proportion with the decisive error step correctly localized). For Aegis-Bench, which lacks step-level annotations, we report agent-level accuracy and pair-level accuracy (both the faulty agent and its predefined error mode correctly identified). The Judge is instantiated as one of Qwen2.5-7B-Instruct (Alibaba Cloud, 2025) (Qwen-7B), Llama-3.1-8B-Instruct (Grattafiori et al., 2024) (Llama-8B), Mistral-7B-Instruct-v0.3 (Mistral AI, 2023) (Mistral-7B), or GPT-4o (Achiam et al., 2023), and evaluated under both an all-at-once mode and a step-by-step mode (prompts in Appendix C); all experiments are conducted without access to ground-truth answers. Three Evaluators with distinct prompt styles (base, concise, evidence; see Appendix D) review each Judge output, using the same underlying LLM as the Judge. The Judge is fine-tuned via LoRA (Hu et al., 2022) with rank 64, scaling factor 128, dropout 0.05, 3 epochs, effective batch size 16. GPT-4o is fine-tuned via the OpenAI platform with equivalent settings. Unless otherwise specified, we use Qwen-7B in the all-at-once mode, and code will be released upon acceptance.
4.2 Experimental results

All-at-once
Step-by-step
Model
Method
Agent-level
Step-level
Agent-level
Step-level
Qwen-7B
WhichAgent
AgenTracer
ECHO
AEGIS
AgentLocate
Llama-8B
WhichAgent
AgenTracer
ECHO
AEGIS
AgentLocate
Mistral-7B
WhichAgent
AgenTracer
ECHO
AEGIS
AgentLocate
GPT-4o
WhichAgent
AgenTracer
ECHO
AEGIS
AgentLocate
Table 1: Localization performance on the Who&When Algorithm-Generated subset. Higher agent-level and step-level accuracy (%) indicate better localization performance.
Our proposed AgentLocate is effective: Table 1 reports the localization performance of AgentLocate on the Algorithm-Generated subset under all-at-once and step-by-step protocols, compared against four baselines across four LLMs. AgentLocate achieves the strongest overall performance compared with all baselines at both agent-level and step-level accuracy across all model and evaluation configurations, reaching average agent-level accuracy above 50%. Notably, while WhichAgent and AgenTracer show competitive agent-level performance in certain settings, their step-level accuracy degrades substantially in the step-by-step protocol. AEGIS, limited to agent-level attribution, exhibits instability across models. AgentLocate maintains stable and generalizable localization quality across all settings. Results on the more complex Hand-Crafted subset and on Aegis-Bench, where AgentLocate similarly achieves the strongest agent-level performance, are provided in Table 2 and Table 3 (Appendix) with detailed discussion in Appendix G.
How does the failure propagate through the multi-agent system?: Fig. 1 (Appendix) presents an illustrative case of how failure emerges and propagates in a multi-agent system, drawn from the Algorithm-Generated subset of the Who&When dataset. A user requests an estimate of bottle-collecting earnings using Wikipedia. Three domain specialists (an algorithm design expert, a recycling expert, and a validation expert) collaborate with a computer terminal to handle the query. The algorithm design expert first outlines the solution steps. From Step ❷ to Step ❺, the recycling expert fails to retrieve bottle pricing data from Wikipedia. The earliest decisive failure occurs at Step ❻, where the validation expert mistakenly uses an assumed price rather than the extracted value. Although the validation expert later flags the need to recheck Wikipedia at Step ❾, the terminal concludes the interaction based on the earlier incorrect assumption, yielding a wrong final output. This example illustrates how a single erroneous decision at Step ❻ redirects the entire trajectory toward failure, underscoring the importance of pinpointing the earliest decisive error and the agent responsible for it.
Granular analysis of step-level localization: Fig. 2 (Appendix) measures the deviation between predicted and true failure steps under Qwen-7B (all-at-once). AgentLocate yields the most predictions within small deviation ranges on both subsets (most of the cases within 0 to 2 steps on Algorithm-Generated) and the fewest in large deviation ranges on the more challenging Hand-Crafted subset. We discuss in detail in Appendix H.
Step-level accuracy under different tolerances: Fig. 3 (Appendix) evaluates tolerance-based step-level accuracy under Qwen-7B (all-at-once), counting a prediction as correct if it falls within a given step tolerance window of the true failure step. AgentLocate achieves the highest accuracy across all tolerance values on both subsets, with a particularly clear advantage on the Hand-Crafted subset as the window widens. Details are in Appendix I.
Impact of trajectory length on localization accuracy: We analyze localization accuracy across four token-length categories under Qwen-7B (all-at-once). As shown in Tables 4 and 5 (Appendix), AgentLocate remains the strongest overall method across length ranges on both subsets, showing no clear monotonic degradation on Algorithm-Generated and retaining the strongest relative performance on Hand-Crafted trajectories, where other methods deteriorate. Detailed results and discussion are in Appendix J.
AgentLocate is computationally efficient and cost-effective: Tables 6, 7 and 8 (Appendix) compare token usage, monetary cost and running time under Qwen-7B, with training overhead included for both AgentLocate and AgenTracer. AgentLocate achieves efficiency comparable to training-free baselines (e.g., 451K vs. 249K tokens for WhichAgent on Algorithm-Generated, all-at-once) while running over
×
20\times
faster than AgenTracer (315 vs. 6,752 seconds on Hand-Crafted, all-at-once) at a fraction of the cost ($0.148 vs. $3.204), demonstrating a clearly superior efficiency-performance trade-off.
Impact of different LLMs used as Evaluators: Table 9 (Appendix) presents the performance of AgentLocate when the Judge is fixed to Qwen-7B and the Evaluators vary among Qwen-7B, Llama-8B, Mistral-7B, and GPT-4o. The differences across evaluator models are modest. For instance, in the Algorithm-Generated and all-at-once mode, agent-level accuracy remains within a narrow range of 52% to 69%, and step-level accuracy falls between 23% and 38%. A similar degree of stability is observed on the Hand-Crafted dataset.
Impact of the number of Evaluators: Table 10 (Appendix) reports agent-level and step-level accuracy under Qwen-7B (Algorithm-Generated) as the number of Evaluators varies from 1 to 7. Increasing from 1 to 3 Evaluators yields a notable accuracy gain (e.g., 35.71%
→
\to
69.05% for agent-level accuracy under all-at-once mode), while further increasing to 5 or 7 brings no consistent improvement. Three Evaluators thus provide the best trade-off between performance and efficiency.
Impact of refinement rounds: Tables 11 and 12 (Appendix) report localization accuracy under 1 to 3 Judge-Evaluator refinement rounds on both subsets. Core performance is already established after round 1 (e.g., Qwen-7B achieves 69.05% agent-level on Algorithm-Generated, all-at-once), with additional rounds yielding only marginal and inconsistent gains. A single refinement round is thus sufficient in practice.
5 Discussion
Different variants of AgentLocate: Table 13 (Appendix) reports an ablation analysis of three variants of our proposed AgentLocate. Variant I directly adopts the output of the Decisive Failure Hypothesis Generation stage as the final prediction, using
i
^
t
^
(\hat{i},\hat{t})
without any further verification or refinement. Variant II relies solely on the Evaluator Verification stage and outputs the aggregated evaluator decision
i
eval
t
eval
(i_{\text{eval}},t_{\text{eval}})
as the final result. Variant III removes the iterative feedback mechanism and instead fine-tunes the Judge directly on the original benchmark data, such as the Who&When dataset. As shown in Table 13 (Appendix), the complete AgentLocate consistently outperforms all three variants, indicating that each component of the framework contributes to strong failure localization performance. In particular, the relatively strong performance of Variant II indicates not only the effectiveness of multi-Evaluator diversity aggregation itself, but also the high quality of the Evaluator-generated supervision later used for Judge adaptation. Although Variant III is trained directly on the original benchmark trajectories with ground-truth labels
i
⋆

τ
t
⋆

τ
(i^{\star}(\tau),t^{\star}(\tau))
, its performance still remains below that of the full AgentLocate. A likely reason is that one-shot fine-tuning on final labels provides only limited supervision, especially for long trajectories, since it offers little learning signal beyond the final answer. In contrast, AgentLocate adopts a verify-and-refine framework that converts failed trajectories into Evaluator-enriched training instances and adapts the Judge accordingly, supplying richer corrective signals that support reliable localization.
Comparison between AgentLocate and poisoning forensics approaches: Table 14 (Appendix) compares AgentLocate against RAGOrigin (Zhang et al., 2026) and RAGForensics (Zhang et al., 2025a) on the Algorithm-Generated subset. Both forensics methods perform substantially worse, with agent-level accuracy below 34% under both evaluation modes, compared to AgentLocate’s 69.05%. This gap stems from a fundamental mismatch: poisoning forensics methods are designed to detect adversarial perturbations that leave identifiable traces, whereas failures in multi-agent systems arise from benign yet complex interactions, subtle reasoning errors or coordination breakdowns that produce no such detectable signatures. These results confirm that failure localization requires dedicated methods beyond repurposed forensics approaches. Full method descriptions and analysis are in Appendix K.
Analysis of frequently mislocalized agents: Table 15 (Appendix) reports the agents most frequently mislocalized by different methods under the Qwen-7B model in the all-at-once mode. Across methods and datasets, several agents repeatedly appear among the most frequently mislocalized ones, such as Verification_Expert in the Algorithm-Generated dataset and WebSurfer in the Hand-Crafted dataset. Fig. 5 (Appendix) shows that these agents are also among the most common true failure sources. This overlap suggests a close connection between high-frequency failure agents and frequent mis-attribution targets. These agents typically occupy late-stage verification or retrieval roles, where upstream mistakes first become visible, causing the Judge to misattribute downstream symptoms as root causes. This visibility bias is amplified in longer trajectories. A natural future direction for AgentLocate is to model error propagation more explicitly, separating the true upstream source from the point where the failure surfaces.
6 Conclusion
We study failure localization in LLM-based multi-agent systems, where system-level errors arise from complex, long-horizon interactions among multiple agents. We present AgentLocate, a Judge-Evaluator framework that localizes failures by identifying the responsible agent and the earliest decisive step in a failed execution. By treating localization as a verifiable process rather than a one-shot decision, AgentLocate combines hypothesis generation, multi-perspective verification, confidence-aware aggregation, and evaluator-guided Judge refinement. Experiments on two complementary benchmarks show that AgentLocate achieves stronger localization accuracy than existing attribution and forensics-based methods, while remaining efficient in token usage, cost, and running time.
Acknowledgments
We thank the reviewers for their constructive comments.
Ethics Statement
This work investigates failure localization in LLM-based multi-agent systems to improve the reliability, transparency, and debuggability of multi-agent workflows by identifying the responsible agent and the earliest decisive step associated with a system-level failure. Our framework follows the LLM-as-a-judge paradigm: an LLM-based Judge analyzes a failed trajectory and the user query to infer the failure location, while independent Evaluators re-examine the same trajectory for verification and refinement. We envision this approach being used in research and development settings involving real multi-agent logs, long-horizon interactions, and debugging workflows, particularly as such systems are applied to software engineering, scientific discovery, and web-based tasks.