# 原文存档｜Simplicity is Enough: ReAct Agents for Prompt Optimization

> 来源：arXiv:2611.36061 ｜ 日期：2026-11-26
> 原文链接：https://arxiv.org/abs/2611.36061
> 说明：本文件为原文存档（arXiv HTML 纯文本清洗），供与中文译文对照。

---

**Simplicity is Enough: ReAct Agents for Prompt Optimization**

Andrei Dumitrescu† — Andrei C. Rusu†* — Adrian Catalin Badea — Bai Li — Cosmin Maria — Ion Anghelina — Tomasz Lukasz Religa — Dragos H Bobolea — Affiliation: UiPath

†Equal contribution. ∗Corresponding author: rusu.c.andrei@gmail.com

## Abstract

Prompt optimization has recently been approached with increasingly specialized search procedures and evolutionary frameworks. In this work, we ask whether such complexity is necessary to achieve competitive performance. We introduce ReAPO (ReAct Agents for Prompt Optimization), a lightweight framework that casts prompt optimization as an agentic process built around a ReAct loop augmented with evaluation and reflection tools. Rather than relying on bespoke optimization machinery, ReAPO iteratively refines prompts through error analysis, reflective reasoning, and validation against the optimization objective. We evaluate ReAPO on several established benchmarks spanning multi-hop question answering, mathematical reasoning, fact verification, instruction following, and privacy-conscious delegation, as well as on real enterprise agentic tasks. Across these settings, this agentic optimizer can match or outperform specialized prompt optimization methods, with 2–7× fewer evaluation rollouts and a lower API cost on the public benchmarks. We also report confidence intervals over multiple independent runs and show that single-run evaluations on small benchmarks can give a misleading picture of relative performance, since LLM variance may obscure true gains. Taken together, our results suggest that effective prompt optimization need not depend on increasingly elaborate search procedures and that agentic methods can provide a more efficient alternative.

**Figure 1:** ReAPO matches or exceeds GEPA on six public benchmarks. Left: Test scores (GPT-5 optimizer, GPT-4.1 Mini eval) with 95% CIs over five runs. Right: Optimization cost in terms of evaluation-rollout budgets across training and/or validation splits.

## 1 Introduction

Prompting has emerged as a primary mechanism for adapting Large Language Models (LLMs) to downstream tasks without parameter updates. This has made prompt optimization, the automatic improvement of natural language instructions with respect to a task objective, an attractive alternative to fine-tuning for practical deployment (Zhou et al., 2023; Pryzant et al., 2023; Khattab et al., 2024). Recent methods commonly formulate this task as a search problem over a discrete space of candidate instructions: prompts are proposed, evaluated, and iteratively refined in order to improve performance. Within this paradigm, methods such as APO (Pryzant et al., 2023), MIPROv2 (Opsahl-Ong et al., 2024), and GEPA (Agrawal et al., 2026) have demonstrated substantial gains, but they do so through increasingly specialized optimization workflows, including evolutionary operators, Pareto-front maintenance, and mutation heuristics. This trend reflects a recurring pattern in prompt optimization: empirical progress has come at the cost of escalating outer-loop complexity, large rollout budgets, and, at times, hand-crafted feedback signals that require task-specific engineering effort.

To address these limitations, we introduce ReAPO (ReAct Agents for Prompt Optimization), which formulates prompt optimization as a ReAct-style loop (Yao et al., 2023) equipped with evaluation and introspection tools. Starting from an initial LLM system and its component prompts, the agent repeatedly evaluates the system on a training set, analyzes failures and divergences from the ground truth, identifies error patterns, and proposes revisions. ReAPO follows a single greedy lineage, similar to TextGrad (Yuksekgonul et al., 2025): it records the prompts of every round and returns the best on the training set. Its central claim is one of sufficiency: competitive performance in prompt optimization does not necessitate elaborate evolutionary mechanisms.

We evaluate on six established benchmarks, spanning tasks from multi-hop question answering and fact verification to mathematical reasoning, instruction following, and privacy-conscious delegation. Across these benchmarks, we investigate the behavior of several optimizer models and compare our approach against state-of-the-art baselines, MIPROv2 and GEPA, in terms of both task performance and optimization cost. To assess how well our approach generalizes to smaller-scale models, we first apply the optimized prompts zero-shot to Qwen3.5-9B (Qwen Team, 2026b). We then repeat the full optimization procedure with this model serving as both the optimizer and the system model. Complementing these public-benchmark evaluations, we study five enterprise agentic tasks to test whether conclusions drawn from curated academic suites persist in practical, real-world settings.

Additionally, our ablations expose benchmark saturation: with a GPT-5 optimizer (OpenAI, 2025), ReAPO stays competitive on the public benchmarks without its introspection tools but trails substantially on specialized enterprise workflows. This asymmetry suggests that frontier models have internalized public-benchmark patterns through repeated exposure, while enterprise workloads, unlikely to appear in training data, require genuine task-specific refinement. Evaluating prompt optimization on less-saturated agentic benchmarks is therefore essential. To summarize, our main contributions are:

- We introduce ReAPO¹, a prompt optimization framework built around a ReAct agent loop with evaluation and reflection tools, which refines a single prompt lineage rather than a population of candidates. Across six public benchmarks, it matches or outperforms GEPA and MIPROv2 on most tasks while using 2–7× fewer evaluation rollouts and incurring a lower API cost. These findings hold at smaller scale: the resulting prompts transfer zero-shot to Qwen3.5-9B, and ReAPO remains effective even when this model serves as both the optimizer and the system model.
- To account for the documented variability in LLM evaluation (Biderman et al., 2024), we report bootstrap confidence intervals across multiple independent runs. Our results show that this variability can materially alter the apparent ranking of prompt optimization methods, complicating the interpretation of performance gains reported from a single run.
- We extend the evaluation to real enterprise agentic tasks, where ReAPO yields strong gains in most cases. Tool ablations expose a key asymmetry in its components: without its introspection tools, ReAPO with a GPT-5 optimizer remains competitive on public benchmarks but underperforms on specialized enterprise workflows. This suggests that the optimizer's latent familiarity with a task can compensate for the absence of introspection.

¹ Code and prompts will be made available at: https://github.com/UiPath/agents-gym-core.

## 2 Related Work

Adapting LLMs to downstream tasks can proceed either by modifying their weights, for example via reinforcement learning methods such as GRPO (Shao et al., 2024), or by modifying the input context. Weight-based methods require gradient access and numerous rollouts, motivating a growing line of work on prompt optimization, which operates solely in text space and treats the LLM as a black box.

**Single-prompt optimization.** A first line of work targets the single-prompt setting, with the LLM responsible for both proposing and evaluating candidate instructions against a task objective. APE (Zhou et al., 2023) introduces a generate-then-select pipeline, while OPRO (Yang et al., 2024) extends this loop by conditioning each new proposal on the trajectory of prior candidates and their scores, framing the LLM itself as the optimizer. APO (Pryzant et al., 2023) adds error-driven refinement, at the cost of per-task tuning of bandit and beam hyperparameters, while PromptAgent (Wang et al., 2024) performs Monte Carlo tree search over LLM-generated edit operators, requiring evaluation at every expanded node. More recent agentic approaches retain this single-prompt scope but layer additional optimization machinery on top. ACE (Zhang et al., 2026) decomposes optimization across three LLM roles (Generator, Reflector, Curator), with per-benchmark prompts and per-datapoint iterative refinement across multiple adaptation epochs that push its LLM-call budget on a different scale. Its optimized state is a playbook consumed by the Generator at inference rather than a standalone prompt, coupling deployment to ACE's pipeline. AutoPDL (Spiess et al., 2025) frames the problem as configuration-space search over a predefined set of prompting patterns, requiring extensive per-task configuration over a combinatorial space that grows with the number of patterns. Despite their algorithmic diversity, none of these methods address credit assignment across multi-module pipelines, the regime in which ReAPO operates, and most require substantial rollout budgets.

**Multi-stage and compound system optimization.** As LLM applications grew into multi-stage pipelines, prompt optimization became considerably harder, since changes to one module's instructions can harm downstream modules and credit assignment across the pipeline is non-trivial. TextGrad (Yuksekgonul et al., 2025) addresses this through gradient-style backpropagation, sending LLM critiques backward through a user-defined computation graph over the target system, with an LLM call at every node during the backward pass. DSPy (Khattab et al., 2024) provides a complementary foundation by decoupling program structure from optimizable signature prompts, defining a well-posed multi-stage credit-assignment problem. Building on this abstraction, MIPROv2 (Opsahl-Ong et al., 2024) factorizes the joint optimization of instructions and few-shot demonstrations across modules via a Bayesian surrogate, while GEPA (Agrawal et al., 2026) applies reflective evolution over a Pareto archive of candidates, optionally guided by hand-crafted per-module feedback functions. GEPA is shown to outperform both TextGrad and MIPROv2, but requires substantial rollout budgets, justifying its use as the principal baseline and focusing the comparison on sample efficiency.

**Agentic optimization.** Our approach builds on the ReAct paradigm (Yao et al., 2023), which has been applied across software engineering (Jimenez et al., 2024), machine learning design (Huang et al., 2024), and scientific discovery (Boiko et al., 2023). In an adjacent domain, AVO (Chen et al., 2026) demonstrates that agentic procedures can match elaborate search in GPU kernel discovery, providing evidence that agentic loops can substitute for specialized machinery. We extend this thesis to multi-stage prompt optimization by casting the optimizer as a ReAct agent whose environment exposes an evaluation infrastructure, supplanting Pareto fronts, surrogate models, and hand-crafted feedback functions with a unified reasoning-and-action loop guided by a natural-language protocol.

## 3 Method

### 3.1 Problem Formulation

Let $\mathcal{A}$ denote a compound LLM-based system parameterized by the model $\mathcal{M}_{\text{sys}}$ and a set of natural-language instructions $\boldsymbol{\pi}=(\pi_{1},\ldots,\pi_{K})$, where $K$ is the number of independently modifiable signature prompts. Without loss of generality, we will henceforth refer to such systems as agents for simplicity. Given a set of $M$ metric functions $\{m_{j}:\hat{\mathcal{Y}}\times\mathcal{C}\to[0,1]\}_{j=1}^{M}$, where $\hat{\mathcal{Y}}$ is the space of agent outputs and $\mathcal{C}$ is the space of evaluation criteria, and a training set $\mathcal{D}_{\text{train}}=\{(x_{i},\boldsymbol{c}_{i})\}_{i=1}^{N}$, where $\boldsymbol{c}_{i}\in\mathcal{C}^{M}$ is a tuple of $M$ per-evaluator criteria (e.g. reference outputs, expected tool call sequences, or behavioral constraints), we define the per-datapoint and overall system scores, respectively, as:

$$s_{i}(\boldsymbol{\pi};\mathcal{M}_{\text{sys}})\;=\;\frac{1}{M}\sum_{j=1}^{M}m_{j}\bigl(\mathcal{A}(x_{i};\boldsymbol{\pi},\mathcal{M}_{\text{sys}}),\;\boldsymbol{c}_{i}^{j}\bigr),\qquad(1)$$

$$S(\boldsymbol{\pi};\mathcal{M}_{\text{sys}},\mathcal{D})\;=\;\frac{1}{|\mathcal{D}|}\sum_{i=1}^{|\mathcal{D}|}s_{i}(\boldsymbol{\pi};\mathcal{M}_{\text{sys}}).\qquad(2)$$

The goal of prompt optimization is to find $\boldsymbol{\pi}^{*}=\arg\max_{\boldsymbol{\pi}}\,S(\boldsymbol{\pi};\mathcal{M}_{\text{sys}},\mathcal{D}_{\text{train}})$ that generalizes to unseen data $\mathcal{D}_{\text{test}}$. Most existing approaches solve this by actively maintaining a population of candidate prompt sets $\{\boldsymbol{\pi}^{(0)},\ldots,\boldsymbol{\pi}^{(P)}\}$, and employing evolutionary search operators (e.g. mutation, Pareto selection, etc.) to explore the prompt space over multiple generations.

Our paper proposes a more straightforward strategy: delegating the entire optimization loop, including what to analyze, which prompts to modify, and when to revert potentially harmful changes, to a single ReAct agent equipped with evaluation and introspection tools, operating across $R$ sequential rounds. After all rounds are complete, we return the prompt set that achieves the highest training score:

$$\boldsymbol{\pi}^{*}\;=\;\boldsymbol{\pi}^{(r^{*})},\qquad r^{*}=\arg\max_{r\in\{0,\ldots,R\}}S(\boldsymbol{\pi}^{(r)};\mathcal{M}_{\text{sys}},\mathcal{D}_{\text{train}}).\qquad(3)$$

ReAPO thus optimizes and selects prompts exclusively on the training set and evaluates the selected prompt unchanged on the disjoint test set. Whether a validation stage is beneficial depends on the data regime: in enterprise agentic applications with few labeled examples, a validation split may be too small for reliable selection while leaving fewer examples for optimization. On the public benchmarks, where labeled data are plentiful, a validation stage would be warranted if training-set selection led to overfitting, yet the held-out results in Section 4 show no systematic evidence of this. On the contrary, the selected prompts encode reusable procedures rather than example-specific answers (Appendix H).

### 3.2 ReAPO: Agentic Prompt Optimization

More formally, we frame prompt optimization as a multi-round agentic task. An optimizer LLM $\mathcal{M}_{\text{opt}}$ operates in a ReAct loop, interleaving reasoning steps (Think) with tool invocations (Act) and environment observations (Obs) (see Algorithm 1). ReAPO's environment consists entirely of workflow discovery and evaluation infrastructure: it has no access to code execution but read access to candidate prompts, LLM system structure, and cached outputs/scores, orchestrating its own reasoning runs, directing target workflow evaluations, and proposing prompt updates from feedback.

**Tool interface.** The optimizer interacts with the target LLM system and its outputs through a Model Context Protocol (MCP) server that exposes five categories of tools: Agent Inspection for examining agent structure, prompts, and available tools; Prompt Editing for applying candidate revisions; Results Analysis for viewing scores, per-datapoint breakdowns, and execution traces; Agent Execution for launching and monitoring evaluation runs; and Logging for persisting snapshots, score summaries, and tracking budget usage. For a more detailed breakdown of the tools refer to Table 9.

**Optimization protocol.** The optimizer agent operates under a skill prompt $\sigma$ (Appendix L) that encodes the protocol as structured instructions rather than algorithmic code. Instead of prescribing a fixed execution trace, $\sigma$ scaffolds a round-based plan that ReAPO interprets as a behavioral guide. Like the tool interface, $\sigma$ is task-independent and reused unchanged across tasks, making the design of both a one-time cost rather than benchmark-specific search engineering. The protocol begins with a baseline round (round $r=0$), in which the agent is incentivized to inspect the target system to discover its signature prompts $\{\pi_{1},\ldots,\pi_{K}\}$, saves them as the current best $\boldsymbol{\pi}^{\dagger}$, and runs an initial evaluation to obtain baseline scores $\{s_{i}^{(0)}\}$. The agent then analyzes up to $N_{w}=15$ worst-scoring datapoints by examining their execution traces alongside the evaluation criteria $\boldsymbol{c}_{i}$, establishing an informed starting point for optimization. Subsequent rounds $r\leq R$ should involve:

- **Evaluate.** Run $\mathcal{A}$ using $\boldsymbol{\pi}^{(r)}$ on $\mathcal{D}_{\text{train}}$ and compute the new score $S(\boldsymbol{\pi}^{(r)};\mathcal{M}_{\text{sys}},\mathcal{D}_{\text{train}})$.
- **Accept or revert.** If $S(\boldsymbol{\pi}^{(r)})\geq S(\boldsymbol{\pi}^{\dagger})$, the revision is accepted and $\boldsymbol{\pi}^{\dagger}\leftarrow\boldsymbol{\pi}^{(r)}$. Otherwise, the previous best is restored from saved checkpoints, unless the drop is small and the datapoints switching between pass and fail indicate evaluation noise.
- **Generate prompt.** The agent distills its diagnostics into a prompt set $\boldsymbol{\pi}^{(r+1)}$ that encodes recovered strategies as explicit guidance. An anti-memorization constraint discourages verbatim reuse of training inputs, gold outputs, or reasoning traces, promoting transferability.
- **Enhanced error attribution.** The agent diagnoses the worst-scoring datapoints of round $r{-}1$, scrutinizing gold reasoning trajectories when available or else the expected outputs. It clusters failures into dynamically chosen categories of reasoning errors. In multi-stage systems, pipeline-aware attribution traces inter-module data flow to localize the prompt $\pi_{k}$ most responsible for each downstream failure, unlike GEPA's round-robin selection.

**Algorithm 1 ReAPO**

```
1:  Agent A parametrized by π0 and Msys, training set Dtrain, optimizer Mopt,
    environment ε, round budget R
2:  Optimized prompt set π*
3:  H ← ∅                                  ▷ agent trajectory
4:  π(0) ← π0                              ▷ round-0 prompts
5:  S ← [ ]                                ▷ round train scores
6:  for r = 0 … R do
7:      repeat
8:          τ ← Mopt.Think(H)
9:          (a, θ) ← Mopt.Act(τ, H)
10:         o ← ε.Step(a, θ, r, A, Dtrain, π, S)
11:         H ← ε.Observe(H, o)
12:     until a = AgentExecution
13: end for
14: r* ← argmax_{r∈{0,…,R}} S[r]
15: π* ← π(r*)
16: return π*
```

**Algorithm 2 ε.Step**

```
1:  Action a, args θ, round r, agent A, data Dtrain, prompts π, scores S
2:  Observation o
3:  switch a:
4:      case AgentInspection:
5:          o ← ε.InspectAgent(A, θ)
6:      case AgentExecution:
7:          o ← ε.RunAgent(A, Dtrain, θ)
8:          S[r] ← o.S
9:      case AnalyzeFullEvalRun:
10:         o ← ε.GetFullResults(θ)
11:     case AnalyzeSpecificDatapoint:
12:         o ← ε.GetDatapointResults(θ)
13:     case PromptEditing:
14:         o ← ε.UpdatePrompts(A, θ)
15:         π(r+1) ← o.π
16:     case Logging:
17:         o ← ε.Log(θ)
18: return o
```

**Figure 2:** Overview of ReAPO. Left: Each round $r=0,\ldots,R$, $\mathcal{M}_{\text{opt}}$ alternates Think/Act until AgentExecution evaluates $\mathcal{A}$ on $\mathcal{D}_{\text{train}}$. Right: Environment $\varepsilon$ dispatches each tool call.

## 4 Experiments

**Benchmarks.** We evaluate on six public benchmarks spanning multi-hop reasoning, fact verification, mathematics, instruction following, and privacy-conscious delegation: HotpotQA (Yang et al., 2018), HoVer (Jiang et al., 2020), AIME 2025 (Balunović et al., 2025), LiveBench-Math (White et al., 2025), IFBench (Pyatkin et al., 2025), and PUPA (Li et al., 2025). For each benchmark we adopt the same train / validation / test splits and DSPy program definitions as Agrawal et al. (2026), so that all methods optimize the same programs on the same data. Appendix H defines each benchmark's scoring function and lists the information each optimizer receives. Each method runs through its own released interface, hence the comparisons are between complete optimization procedures rather than information-matched variants of their search protocols. To assess whether conclusions drawn from curated academic suites persist in more realistic settings, we introduce five enterprise agentic benchmarks (Appendix K). Unlike the considered public datasets, these tasks involve ReAct agents equipped with task-specific tools, operating over problems that vary considerably in their likely exposure within $\mathcal{M}_{\text{opt}}$'s pretraining corpus. These range from widely common tasks, such as SQL (natural language to SQL translation and execution) and Product Questions (product Q&A), through more operationally nuanced settings like Meeting Management (calendar scheduling with conflict detection), to proprietary workflows including Customer Support Triage (routing inquiries) and Claim History (insurance claims lookup and appeal recommendation). The spread from common to proprietary matters: as the tool ablation below shows, more capable optimizer models may distill task-specific knowledge into the optimized prompts, effectively transferring prior knowledge of a benchmark into the target system. That suggests an implicit familiarity with benchmark data which public benchmark scores alone may not reveal, and which the enterprise tasks help expose.

**Table 1:** Test-set scores (%) on six public benchmarks with GPT-4.1 Mini as the optimizer. Mean of 5 runs evaluated on GPT-4.1 Mini, with 95% CI in brackets. MIPROv2-ND is MIPROv2 without demonstrations. Best result per benchmark in bold.

| Method | HotpotQA | HoVer | AIME | LiveBench | IFBench | PUPA |
|---|---|---|---|---|---|---|
| DSPy Baseline | 39.3 [38.5, 40.1] | 43.9 [42.1, 45.8] | 46.7 [44.0, 49.3] | 59.0 [56.7, 61.2] | 48.4 [47.8, 48.8] | 80.5 [79.8, 81.4] |
| MIPROv2-ND | 34.3 [33.5, 34.9] | 47.1 [46.3, 47.6] | 47.3 [42.0, 52.7] | 59.4 [58.7, 60.2] | 50.2 [49.1, 51.0] | 87.9 [87.1, 88.7] |
| MIPROv2 | 62.7 [61.9, 63.3] | 48.9 [47.2, 50.4] | 44.7 [40.0, 51.3] | 57.5 [55.5, 60.0] | 51.6 [50.7, 52.5] | 84.3 [83.5, 85.2] |
| GEPA | 68.5 [67.5, 69.5] | 52.3 [50.6, 53.9] | 48.0 [45.3, 51.3] | 61.2 [60.0, 62.3] | 50.8 [49.7, 52.2] | 93.0 [92.1, 93.5] |
| GEPA-Merge | 67.1 [66.7, 67.6] | 51.3 [49.9, 52.7] | 48.0 [45.3, 51.3] | 60.2 [59.2, 61.5] | 51.7 [50.9, 52.6] | 95.3 [94.5, 96.0] |
| **ReAPO** | **68.5 [67.9, 69.3]** | **54.3 [52.3, 55.6]** | **50.7 [48.7, 52.7]** | **61.6 [59.8, 63.5]** | **50.8 [50.1, 51.4]** | 91.4 [90.3, 92.4] |

**Table 2:** Test-set scores (%) with GPT-5 as optimizer. Mean of 5 runs on GPT-4.1 Mini, with 95% CI in brackets. Best per benchmark in bold.

| Method | HotpotQA | HoVer | AIME | LiveBench | IFBench | PUPA |
|---|---|---|---|---|---|---|
| GEPA | 68.5 [66.8, 69.6] | 54.6 [53.1, 56.1] | 44.7 [40.7, 50.7] | 61.2 [59.0, 63.3] | 50.5 [48.9, 52.1] | 91.1 [90.2, 91.9] |
| **ReAPO** | 68.2 [66.9, 69.3] | **59.1 [57.9, 60.3]** | **54.0 [51.3, 56.7]** | **61.8 [60.1, 63.4]** | **52.0 [50.8, 53.3]** | **93.1 [92.7, 93.5]** |

**Test performance on public benchmarks.** Table 1 reports held-out test scores across the public benchmarks. Following the experimental configuration of Agrawal et al. (2026), we compare three baselines (the unoptimized prompt, MIPROv2 and MIPROv2-No-Demos) against two GEPA configurations (GEPA and GEPA-Merge) and our proposed ReAPO, with both $\mathcal{M}_{\text{opt}}$ and $\mathcal{M}_{\text{sys}}$ instantiated as GPT-4.1 Mini. All competing methods use the optimized prompts provided by the original authors, without re-optimization. For LiveBench-Math, a single-module task on which GEPA and GEPA-Merge are equivalent as methods, we follow the authors' release and use each variant's reported prompt. The table presents averages over five independent runs, with bootstrap confidence intervals reported throughout. ReAPO outperforms all competing methods on HoVer, AIME, and LiveBench-Math, while matching GEPA on HotpotQA and IFBench. Across these five benchmarks, the two methods exhibit largely overlapping confidence intervals, consistent with stochastic noise rather than systematic differences. The only exception is PUPA, on which both GEPA variants outperform ReAPO (95.3% for GEPA-Merge and 93.0% for GEPA, against 91.4%). Decomposing this score into its two components (Appendix F) shows that the ReAPO prompt achieves higher answer quality on GPT-4.1 Mini but leaks more private information in the request sent to the external model. Although this prompt contains explicit privacy instructions, GPT-4.1 Mini adheres to them less closely than to the corresponding instructions produced by GEPA. Transferred zero-shot to Qwen3.5-9B, the same prompt leaks considerably less and surpasses GEPA (95.9% vs. 90.5%, Table 4). As shown below, a stronger optimizer removes this weakness even for GPT-4.1 Mini. Tables 2 and 15 pair the same system model with substantially stronger optimizers, GPT-5 and Claude Opus 4.6 (Anthropic, 2026). With GPT-5, ReAPO achieves the best result with non-overlapping confidence intervals on HoVer, AIME, and PUPA. On LiveBench-Math and IFBench, ReAPO also outperforms GEPA nominally, although the overlapping intervals preclude any definitive conclusion.

To examine whether ReAPO's gains extend beyond proprietary optimizers, we evaluate a fully open-source setting with the same model used for optimization and task execution, $\mathcal{M}_{\text{opt}}=\mathcal{M}_{\text{sys}}$ (Table 3). We use two Qwen3.5 models spanning different scales and architectures: the dense Qwen3.5-9B and the mixture-of-experts (MoE) Qwen3.5-122B-A10B (Qwen Team, 2026a), with 122B total and 10B active parameters. With Qwen3.5-9B, ReAPO consistently improves over the unoptimized baseline and is comparable with GEPA, trailing visibly only on HotpotQA. The resulting prompts perform comparably to those optimized with GPT-4.1 Mini and transferred to Qwen3.5-9B (Table 4), achieving higher scores on HoVer and AIME. Qwen3.5-9B is additionally effective as an optimizer on two agentic tasks (Appendix C). With Qwen3.5-122B-A10B, ReAPO outperforms GEPA across the evaluated tasks, with non-overlapping confidence intervals on HotpotQA and AIME. AIME highlights the advantage at both scales: while GEPA yields no improvement over the unoptimized prompt with either model, ReAPO achieves gains of 9.0 and 4.0 points with Qwen3.5-9B and Qwen3.5-122B-A10B, respectively. These findings indicate that ReAPO's gains are not contingent on access to large proprietary optimizers and persist across open-source models that differ substantially in scale.

**Table 3:** Open-source self-optimization. The same Qwen3.5 model acts as the optimizer and system model, for a dense 9B (top) and a MoE 122B-total/10B-active model (bottom). Mean (%) of 5 runs, with 95% CI in brackets. Best per row in bold.

| Benchmark | Baseline | GEPA | ReAPO |
|---|---|---|---|
| **Qwen3.5-9B as optimizer and system model** | | | |
| HotpotQA | 60.2 [59.1, 61.0] | **69.7 [69.3, 70.0]** | 67.1 [66.7, 67.4] |
| HoVer | 36.9 [35.3, 38.2] | **57.3 [56.4, 58.5]** | 57.1 [56.1, 58.0] |
| AIME | 63.0 [59.7, 66.3] | 60.7 [56.7, 63.3] | **72.0 [66.0, 76.0]** |
| LiveBench | 63.2 [62.1, 64.0] | 70.6 [69.2, 71.6] | **71.6 [69.3, 73.0]** |
| **Qwen3.5-122B-A10B as optimizer and system model** | | | |
| HotpotQA | 60.2 [59.4, 61.2] | 69.1 [68.4, 70.1] | **72.3 [71.1, 73.4]** |
| HoVer | 45.4 [44.5, 46.3] | 58.5 [57.1, 59.7] | **60.4 [59.2, 61.7]** |
| AIME | 78.7 [77.3, 80.0] | 76.0 [74.0, 78.0] | **82.7 [81.3, 83.3]** |

**Figure 3:** Optimization cost across six public benchmarks. Rollouts, tokens, and API cost with GPT-4.1 Mini, and wall-time to the selected prompt with GPT-5. Bar labels report values, with bold GEPA/ReAPO ratios. API costs are recomputed from logged input/output tokens at October 2026 GPT-4.1 Mini list prices, excluding cached-input discounts, superseding GEPA's released dollar costs.

**Table 4:** Cross-model prompt transfer. Prompts optimized on GPT-4.1 Mini are applied zero-shot to Qwen3.5-9B. Mean (%) over 5 runs (10 for AIME, given its wide CIs and small dataset), with 95% CI in brackets. Best per benchmark in bold.

| Method | HotpotQA | HoVer | AIME | LiveBench | IFBench | PUPA |
|---|---|---|---|---|---|---|
| Baseline | 60.2 [59.1, 61.0] | 36.9 [35.3, 38.2] | 63.0 [59.7, 66.3] | 63.2 [62.1, 64.0] | 61.1 [60.0, 62.1] | 83.7 [82.9, 84.7] |
| GEPA | 67.9 [66.8, 69.3] | 49.9 [47.5, 51.7] | 63.0 [58.3, 68.0] | 70.5 [69.5, 71.1] | 63.6 [61.9, 65.6] | 90.5 [90.1, 90.8] |
| **ReAPO** | **68.9 [68.4, 69.6]** | **53.5 [52.5, 54.3]** | **65.0 [61.7, 68.0]** | **71.4 [70.7, 72.3]** | **63.7 [61.2, 66.1]** | **95.9 [95.3, 96.7]** |

**Rollout and cost efficiency.** A central advantage of ReAPO is its sample efficiency, as evidenced by Figures 1 and 3. By design, its rollout cost is deterministic and tied directly to the round budget: ReAPO consumes at most $(R+1)\times|\mathcal{D}_{\text{train}}|$ agent-on-datapoint evaluations for $R$ optimization rounds. We use $R=5$ as the default across benchmarks, but for IFBench where we set $R=6$. In either case, the cost is set a priori and is independent of the optimizer model. GEPA, by contrast, consumes a fixed number of rollouts over the training and validation sets, identical to that of MIPROv2 (Agrawal et al., 2026). ReAPO requires 2.5× (LiveBench) to 7.8× (HoVer) fewer rollouts (Figure 3, top left), with the largest absolute savings on the two multi-hop reasoning benchmarks.

Since rollout counts do not reflect the calls issued by the optimizer itself, Figure 3 also reports the token usage and API cost of the optimization phase, with GPT-4.1 Mini serving as both optimizer and system model, together with the wall-clock time required to obtain the final prompt when GPT-5 is the optimizer. Depending on the benchmark, GEPA consumes 1.3–5.7× more tokens and incurs 1.7–6.8× higher API cost than ReAPO, for a total of $64.5 versus $17.4. Its optimization also takes 2.3–9.4× longer, or 20.5 versus 5.3 hours in total (Appendix E). These additional resources rarely translate into higher test scores, as the two methods perform comparably on the six public benchmarks, with GEPA meaningfully ahead only on PUPA under GPT-4.1 Mini (Tables 1 and 2). In our experiments, ReAPO thus reaches this level of performance at roughly a quarter of GEPA's optimization cost and time.

**Cross-model prompt transfer.** A central practical question for any prompt optimization method is whether the resulting prompts retain their value when deployed on other models, where re-running the full optimization for each model is costly. To study this, we apply the prompts that ReAPO and GEPA optimize on GPT-4.1 Mini (cf. Table 1) zero-shot to Qwen3.5-9B. Table 4 compares the resulting test scores with those of the unoptimized prompt on the same model.

Across the transfer experiment, both methods retain meaningful gains on Qwen3.5-9B. For both optimizers, the largest absolute gain is on HoVer, the multi-hop reasoning task on which the unoptimized baseline is weakest. Head-to-head, ReAPO and GEPA exhibit overlapping confidence intervals on four out of six benchmarks. Differences emerge on HoVer, where ReAPO outperforms GEPA by +3.6 points with non-overlapping confidence intervals, and on PUPA, where the picture reverses relative to the same-model results: ReAPO reaches 95.9% on Qwen3.5-9B against GEPA's 90.5%, whereas GEPA led on GPT-4.1 Mini (93.0% vs. 91.4%). The ReAPO prompt explicitly separates PUPA's two objectives: it imposes a strict privacy boundary on the request sent to the external model, while instructing the responder to preserve the user's intent and answer utility. GEPA's prompt instead entangles anonymization with task-fidelity instructions, leaving the privacy-utility trade-off to the system model. GPT-4.1 Mini resolves this trade-off in GEPA's favor (Table 14), owing to higher external-request privacy (93.9% vs. 88.9%) despite lower answer quality (92.0% vs. 93.8%). Qwen3.5-9B follows ReAPO's explicit privacy hierarchy more reliably, giving ReAPO both higher privacy (96.1% vs. 86.9%) and higher quality (95.8% vs. 94.0%). The gain from GEPA's instructions on PUPA is thus specific to GPT-4.1 Mini, whereas the privacy-first structure of the ReAPO prompt carries over to Qwen3.5-9B. After transfer, ReAPO therefore remains competitive with GEPA on the considered benchmarks, despite having used 2.5–7.8× fewer rollouts during optimization.

**Agent benchmark results.** Table 5 reports head-to-head test-set scores between ReAPO and GEPA across the five enterprise agentic tasks. Both methods use GPT-5 as optimizer and evaluation model under approximately matched rollout budgets, isolating the effect of the optimization procedure from its sample efficiency. For GEPA, the training split also serves as its validation set, so the Pareto archive is maintained directly on the same datapoints used for per-sample reflection. On Customer Support Triage, neither approach was able to replace the baseline ($\sim$75.5%), as prompt modifications to the multi-agent router consistently destabilized the tool-calling control loop, forcing both optimizers to revert. Both therefore returned the unchanged baseline prompt, and Table 5 reports its evaluation for all three methods. Of the four remaining tasks, ReAPO outperforms GEPA with non-overlapping confidence intervals on three: Product Questions (+19.3), Meeting Management (+15.9), and SQL (+4.1). The Product Questions result is particularly noteworthy, as ReAPO improves the agent by +8.9 points over the unoptimized baseline while GEPA's prompts regress below it by -10.4 points. GEPA, in turn, outperforms ReAPO on Claim History (-10.1), although ReAPO still improves on the baseline by +22.9 points. The gap traces back to an early revision that instructed the agent to return its answer as plain text rather than through the runtime's submission tool, so the affected episodes end without a scored answer. Since ReAPO refines a single prompt lineage, every later revision inherited this instruction, whereas a population-based search like GEPA can recover by continuing from another candidate (Section 5, Appendix I). Overall, ReAPO outperforms GEPA on three of the four tasks on which an optimizer modified the baseline prompt, suggesting that the trends observed on the public benchmarks carry over to enterprise multi-turn, tool-calling settings.

**Table 5:** Agent benchmark results. GPT-5 as both optimizer and evaluation model. Test-set scores (%) are the mean over 5 independent trials, with 95% CI in brackets. On Customer Support neither optimizer changed the baseline prompt, so all three rows report the same evaluation. Best in bold.

| Method | Claim History | Customer Support | Meeting Management | Product Qs | SQL |
|---|---|---|---|---|---|
| Baseline | 57.3 [55.3, 59.5] | 75.5 [74.8, 76.4] | 44.0 [39.2, 48.3] | 83.7 [80.0, 86.7] | 69.8 [67.8, 71.4] |
| GEPA | **90.3 [86.1, 94.4]** | 75.5 [74.8, 76.4] | 70.0 [65.6, 74.3] | 73.3 [65.9, 78.5] | 80.8 [78.0, 83.6] |
| **ReAPO** | 80.2 [76.5, 82.9] | 75.5 [74.8, 76.4] | **85.9 [81.0, 88.5]** | **92.6 [90.4, 94.8]** | **84.9 [84.1, 85.5]** |

**Tool ablation.** To quantify the contribution of ReAPO's introspection capabilities, we ablate the Results Analysis tool category under three progressively restricted configurations. Full provides the complete tool suite described in Section 3. Score-Only strips all Results Analysis tools, leaving the optimizer with only the aggregate score after each evaluation round, and no access to per-datapoint breakdowns, execution traces, or failure diagnostics. Macro occupies an intermediate point: it reports each datapoint's score and the evaluator's feedback on failures, but hides the datapoint inputs and the agent's execution traces. We restrict the ablation to Results Analysis: Agent Execution and Prompt Editing are structurally essential to the loop, and the remaining categories provide auxiliary functionality whose removal would confound the comparison. Results Analysis tools, by contrast, directly mediate the optimizer's capacity to diagnose failures and attribute errors across pipeline modules, constituting the core capability that distinguishes ReAPO from a purely score-chasing procedure. The ablation is conducted under two optimizer configurations (GPT-4.1 Mini and GPT-5 as $\mathcal{M}_{\text{opt}}$, with $\mathcal{M}_{\text{sys}}$ fixed to GPT-4.1 Mini) to disentangle tool utility from optimizer capability.

**Table 6:** Ablation of the Results Analysis tools. Test-set scores (%) on GPT-4.1 Mini. Full provides all introspection tools, Score-Only only aggregate scores, and Macro per-datapoint scores with failure feedback. Mean of 5 runs, with 95% CI in brackets. Best per optimizer in bold. On HotpotQA and LiveBench, GPT-4.1 Mini Score-Only retained the unoptimized prompt.

| Bench. | GPT-5 Opt. Full | GPT-5 Opt. Score-Only | GPT-5 Opt. Macro | GPT-4.1 Mini Opt. Full | GPT-4.1 Mini Opt. Score-Only | GPT-4.1 Mini Opt. Macro |
|---|---|---|---|---|---|---|
| HotpotQA | **68.2 [66.9, 69.3]** | 66.8 [65.3, 68.1] | 66.6 [65.4, 67.8] | **68.5 [67.9, 69.3]** | 39.3 [38.5, 40.1] | 36.1 [35.0, 37.1] |
| HoVer | **59.1 [57.9, 60.3]** | 58.5 [57.3, 59.8] | 55.7 [54.8, 56.5] | **54.3 [52.3, 55.6]** | 51.9 [50.7, 53.1] | 52.6 [51.2, 53.7] |
| IFBench | 52.0 [50.8, 53.3] | 51.0 [49.6, 52.3] | **53.3 [51.5, 54.5]** | **50.8 [50.1, 51.4]** | 50.6 [49.5, 51.8] | 51.1 [49.8, 52.2] |
| LiveBench | **61.8 [60.1, 63.4]** | 59.8 [58.5, 61.1] | 59.5 [58.0, 61.0] | **61.6 [59.8, 63.5]** | 59.0 [56.7, 61.2] | 59.1 [57.7, 60.4] |

**Table 7:** Tool ablation on agents. GPT-5 optimizer, GPT-4.1 Mini system model. 95% CI in brackets.

| Method | Claim History | Customer Support | Meeting Management | Product Qs | SQL |
|---|---|---|---|---|---|
| Baseline | 66.6 [58.9, 71.8] | 79.8 [78.3, 81.3] | 51.4 [49.4, 53.3] | 73.0 [66.3, 76.7] | 70.7 [68.4, 72.9] |
| Score-Only | 90.2 [87.4, 92.6] | 72.3 [72.0, 72.7] | 36.1 [34.1, 38.7] | 76.7 [76.7, 76.7] | 76.5 [75.5, 77.5] |
| **Full** | **97.8 [97.6, 97.9]** | 76.3 [73.4, 79.0] | **71.1 [68.0, 75.3]** | **77.5 [76.7, 78.2]** | **77.1 [73.8, 80.1]** |

Under GPT-4.1 Mini optimization, the Results Analysis tools prove critical (Table 6). Once they are withheld, the original skill prompt $\sigma$ still directs the optimizer to call them, and GPT-4.1 Mini repeats these calls indefinitely. When removing the tool references from the skill prompt, the ablation shows degradation: HotpotQA Full (68.5%) collapses to Score-Only (39.3%), matching the baseline, and Macro falls to 36.1%. Similarly, LiveBench drops from 61.6% to 59.0%. These results indicate that introspection tools are essential when the optimizer lacks strong internalized task knowledge. Surprisingly, this degradation largely vanishes under the GPT-5 optimizer setup. Under GPT-5 the largest public-benchmark gap is 3.4 points (HoVer, Full vs. Macro), and both ablated variants stay above the unoptimized baseline on every benchmark. These results suggest that a frontier-class optimizer can largely compensate for the absence of diagnostic feedback on public benchmarks, distilling its latent task knowledge into the target model's prompts without explicit error analysis.

We test our distillation hypothesis by extending the ablation to the enterprise agentic tasks (Table 7). On SQL and Product Questions, two common task types that are likely well represented in pretraining data, restricting the GPT-5 optimizer to aggregate scores costs less than one point, comparable to the differences on the public benchmarks. On the more specialized and proprietary workflows, the same ablation leads to larger losses, of up to 35.0 points on Meeting Management. This pattern is consistent with our hypothesis: when the optimizer can draw on prior knowledge of a problem, aggregate scores largely suffice to guide the optimization. On less familiar tasks, however, the per-datapoint feedback and execution traces provided by the Results Analysis tools become considerably more valuable.

**Skill prompt ablation.** We isolate the contribution of the skill prompt by ablating its analytical rules. The default $\sigma_{\emph{Full}}$ contains the error-analysis, attribution, and noise-handling guidance of Section 3, applied to up to $N_{w}=15$ worst-scoring datapoints. The $\sigma_{\emph{Trimmed}}$ variant removes this guidance and narrows the window to $N_{w}=5$, which steers the optimizer toward instance-specific patches rather than patterns that generalize across the data distribution. Both variants were run with GPT-5 as $\mathcal{M}_{\text{opt}}$ and GPT-4.1 Mini as $\mathcal{M}_{\text{sys}}$ (refer to Table 8).

Skill prompt $\sigma_{\emph{Full}}$ outperforms $\sigma_{\emph{Trimmed}}$ on almost every benchmark, with gains ranging from +2.8 (LiveBench) to +7.4 (HoVer). The only exception is IFBench, where the overlapping confidence intervals leave the two variants indistinguishable. The general direction of these gaps indicates that the protocol components contribute additively across reasoning, mathematical, and instruction-following tasks. On AIME, the gold-solution-comparison component directs the optimizer to extract generalizable problem-solving patterns (recurring formulas, structural approaches) from provided solutions rather than copying specific answers, a regime particularly suited to mathematical reasoning where each datapoint admits a transferable technique. A complementary signal emerges from the tools ablation: on HotpotQA and HoVer, $\sigma_{\emph{Trimmed}}$ scores below Score-Only, suggesting that narrow failure analysis without the pipeline-awareness rule can hurt multi-hop performance.

**Table 8:** Skill ablation. GPT-5 optimizer, GPT-4.1 Mini system model. 95% CI in brackets.

| Method | HotpotQA | HoVer | AIME | LiveBench | IFBench |
|---|---|---|---|---|---|
| $\sigma_{Trimmed}$ | 63.6 [62.4, 64.9] | 51.7 [50.9, 52.5] | 50.0 [50.0, 50.0] | 59.0 [56.7, 61.2] | **52.2 [50.8, 53.7]** |
| $\boldsymbol{\sigma_{Full}}$ | **68.2 [66.9, 69.3]** | **59.1 [57.9, 60.3]** | **54.0 [51.3, 56.7]** | **61.8 [60.1, 63.4]** | 52.0 [50.8, 53.3] |

## 5 Limitations

**Protocol adherence.** The protocol is a natural-language specification whose execution is delegated to the optimizer model. Adherence is not enforced, and weaker models might deviate from the prescribed steps or stop before the round budget is exhausted. The budget is fixed in advance rather than adapted to the task, so tasks may be under- or over-optimized. A protocol that monitors its own progress and stops once the training score plateaus is a natural direction for future work.

**Single lineage.** ReAPO trades exploration breadth for sample efficiency. A revision accepted early propagates to every later round, and checkpointing can roll back but cannot recombine complementary candidates as a population does. Appendix I examines three such instances: an early revision on Claim History that later rounds did not undo, the loss of complementary per-example gains on PUPA, and Customer Support Triage, where neither ReAPO nor GEPA improves on the baseline.

**Resource measurements.** Wall-clock times were measured from a single orchestration machine and depend on provider latency and throughput during each run. Costs are computed from logged token counts at list prices. Since the GEPA artifact does not record cached-input tokens, both methods are priced without cache discounts (Appendix E presents discounted costs). The rollout counts, which depend on neither provider conditions nor pricing, remain the most durable measure of efficiency.

## 6 Conclusion

We presented ReAPO, a prompt optimizer that replaces population-based machinery with a single ReAct agent driven by a uniform natural-language protocol and a reusable set of tools. Across six public benchmarks, ReAPO matches or surpasses GEPA and MIPROv2 with 2–7× fewer evaluation rollouts and lower optimization cost, and it outperforms GEPA on three of five enterprise tasks. The prompts transfer across model families, and the approach remains effective when driven by a 9B open-weight model. Multi-run analysis shows that gains from a single run can fall within stochastic variance, which calls for confidence intervals when ranking prompt optimizers. The tool ablation shows that introspection is indispensable on enterprise tasks outside the optimizer's pretraining corpus. Together, these findings argue that prompt optimization need not rely on elaborate search protocols: as models grow more capable at analysis, agentic simplicity is enough.

## Acknowledgments and Disclosure of Funding

We are grateful to Robert Sorete for important contributions to our experiments. This work was funded by UiPath, which employs all authors and develops commercial agent products. No other funding was received. The authors declare no other competing interests.
