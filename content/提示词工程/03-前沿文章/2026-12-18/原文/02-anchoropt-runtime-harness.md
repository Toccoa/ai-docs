# 原文存档｜AnchorOpt: Structured Runtime Optimization in Agent Harnesses

> 来源：arXiv 2612.25069（IBM Research / MIT）　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.25069
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

###### Abstract

Agent harnesses govern consequential runtime decisions around language models, including tool invocation, persistent-state modification, and error recovery. Optimizing these decisions jointly is challenging: intervention placement determines what can be observed and executed, signals and policies must be designed together, and local modifications interact through downstream trajectories. We introduce AnchorOpt, a structured runtime optimization framework that decomposes this coupled runtime-control problem into tractable local decisions within a fixed agent loop. First, backward localization identifies consequential decisions from residual failures, while runtime boundaries constrain observable signals and feasible interventions. Second, the optimizer searches for local policies under available signals and expands the signal representation when search stalls. Third, accepted controllers are installed sequentially, with residuals re-mined and candidates evaluated against the evolving incumbent by their downstream task value. The resulting controllers have explicit runtime activation and execution semantics. Experiments on BFCL Agent Memory and AppWorld demonstrate improvements across multiple host models and environments. We further show that local runtime optimization can complement global prompt optimization, yielding additional gains when composed with GEPA. Finally, we evaluate optimization and deployment costs, cross-host transfer, repeated-execution reliability, and constraint-mitigation trade-offs.

## 1 Introduction

LLM agents repeatedly make consequential runtime decisions: whether to invoke tools, modify persistent state, retrieve information, recover from errors, or terminate. These decisions are interdependent: an inappropriate memory write may cause a retrieval failure several steps later, while a locally sensible recovery action may degrade subsequent performance. Improving agent performance and reliability therefore requires optimizing not only the language model, but also the execution system governing its interactions with tools, state, and the environment.

Recent approaches have demonstrated the value of optimizing prompts and compound LM programs (Khattab et al., 2024; Agrawal et al., 2025), workflows (Zhang et al., 2025a), and increasingly the agent harness itself (Lee et al., 2026; Zhang et al., 2026; Lin et al., 2026). Yet harness optimization presents a challenging sequential decision problem. Agent execution may involve stochastic generation, large action spaces, and long horizons, with earlier actions changing the states and decisions encountered later. Failures may become observable only long after the decisions responsible for them. Moreover, the information available and corrective actions feasible at any point depend on when intervention occurs: a proposed tool call can be modified before execution, whereas its realized result is observable only afterward. Optimizing a harness thus requires jointly determining \_where\_ to intervene, \_what\_ to observe, \_how\_ to act, and which interventions to deploy together. The resulting search over interacting runtime policies and their possible continuations can become computationally prohibitive.

We introduce AnchorOpt, a framework that makes harness optimization more tractable by representing runtime control as constrained local decision problems. As illustrated in Figure 1, each decision boundary restricts both observable information and feasible interventions, eliminating invalid signal–action combinations before evaluation. The resulting controllers implement executable conditional control flow rather than merely modifying the host model’s instructions: the runtime evaluates locally observable conditions, dispatches the prescribed intervention when applicable, and otherwise preserves native execution.

We focus on runtime harness optimization rather than open-ended harness architecture design. AnchorOpt retains the underlying agent loop and its components, and optimizes conditional interventions at exposed runtime decision boundaries. Within this constrained space, AnchorOpt improves tractability in two additional ways. First, it alternates between searching for local intervention policies under a fixed signal representation and expanding that representation only when no further improvement can be found. Second, it constructs the controller portfolio sequentially rather than optimizing all interacting controllers jointly. Each accepted controller updates the incumbent harness, after which residual failures are re-mined to guide subsequent search. Together, these design choices replace a large, coupled harness-design problem with a sequence of smaller, empirically evaluated optimization problems, while retaining end-to-end task performance as the criterion for accepting interventions.

Figure 1:  Baseline agent execution (left) and AnchorOpt runtime control (right). Each runtime boundary constrains the observable signals and feasible interventions of its local controller. The operator choice shown separately in the figure is part of the executable policy μ\mu in Eq. (1). 

A central component is backward localization: the point where a failure becomes visible need not be the most effective place to intervene. AnchorOpt traces residual failures to earlier consequential decisions and searches for locally observable conditions under which feasible interventions improve downstream outcomes. In this way, the framework provides structured, decision-local control without requiring an explicit model of the agent’s transition dynamics or exhaustive search over possible harnesses. Our contributions are:

  * •

A structured formulation of runtime harness optimization. We represent harness adaptation as optimization over boundary-conditioned local decision spaces, in which observability and feasible actions are jointly constrained by runtime location. This formulation prunes infeasible interventions and decomposes a coupled runtime-control problem into a collection of mechanically valid local search spaces.

  * •

A decomposed optimization algorithm. We combine backward failure localization, alternating signal–policy search, and sequential portfolio construction against a moving incumbent. This avoids unrestricted joint search over signal representations, local policies, and interacting controllers, while retaining empirical downstream value as the criterion for accepting improvements.

  * •

An empirical investigation of effectiveness, structure, and portability. Across tool-use and memory-intensive agent benchmarks, we study controller effectiveness, intervention placement, and optimization and deployment costs. We further examine frozen composition with global prompt optimization, zero-shot transfer across compatible BFCL hosts, reliability, and constraint mitigation.

## 2 Related Work

#### Optimization around fixed language models.

TextGrad (Yuksekgonul et al., 2024), DSPy (Khattab et al., 2024), and GEPA (Agrawal et al., 2025) optimize instructions or compound LM programs, while ACE (Zhang et al., 2025b) adapts evolving contexts. Automated agent design further searches over workflows and agent architectures, including AFlow (Zhang et al., 2025a) and ADAS (Hu et al., 2025), alongside related approaches (Ye et al., 2026a; Shang et al., 2025; Yuan et al., 2025). Recent work extends optimization to the execution harness itself. Self-Harness (Zhang et al., 2026) mines failures, proposes harness modifications, and regression-tests changes. Other approaches search executable harness programs or guide harness evolution through failure attribution, persistent refinement, retrospective trajectories, and structured patching (Lee et al., 2026; Lin et al., 2026; Karten et al., 2026; Pan et al., 2026; Park et al., 2026). AnchorOpt complements these approaches by structuring the runtime-control search space around boundary-conditioned observation and action sets, alternating signal–policy search, and sequential controller selection.

#### Runtime control and failure localization.

Reflexion (Shinn et al., 2023) uses failure feedback to guide subsequent attempts. Related work introduces runtime enforcement and conditional guardrails (Wang et al., 2025; Chen and Cong, 2025), while execution-level evaluation and trace analysis investigate agent risks, failure taxonomies, intermediate-step assessment, and error localization (Ruan et al., 2024; Cemri et al., 2025; Deshpande et al., 2025; Zhuge et al., 2024). AnchorOpt distinguishes failure diagnosis from intervention optimization: the observed failure need not identify the most effective decision boundary for correction, and a mechanically valid repair need not improve downstream task performance.

#### Sequential optimization and credit assignment.

Backward localization relates to hindsight and counterfactual credit assignment (Foerster et al., 2018; Harutyunyan et al., 2019; Mesnard et al., 2021) and trajectory-level agent learning (Luo et al., 2025). Recent work also advocates Bayesian decision-making at the agent orchestration layer (Papamarkou et al., 2026). Building on a decision-centric perspective (Tsiourvas et al., 2025; Sun, 2026), AnchorOpt optimizes feasible runtime controllers around a fixed model through empirical downstream evaluation, without requiring an explicit environment model.

## 3 Structured Runtime Optimization

### 3.1 From Global Harness Optimization to Local Decisions

Given a native harness with a fixed host model, optimization tasks and evaluation criteria, a runtime adapter, an optimization model, and a search budget, AnchorOpt returns an ordered portfolio of learned runtime rules, which we refer to as \_anchors\_. The adapter exposes where the agent can be observed and intervened upon, and what actions are executable there; the learned anchors specify when and how to intervene.

Let H0H\_\{0\} denote the native harness. A portfolio 𝒫=(A1,…,AK)\mathcal\{P\}=(A\_\{1\},\ldots,A\_\{K\}) is an ordered collection of anchors installed into it; H0⊕𝒫H\_\{0\}\oplus\mathcal\{P\} denotes the resulting execution system. The objective is to improve downstream task reward subject to applicable safety and resource constraints. Our experiments primarily use task success; latency, execution cost, and intervention frequency can also enter the objective.

#### Boundaries define feasible local decision problems.

At each exposed runtime boundary, an anchor can use only information available at that point and actions executable in the current state. Thus, selecting a boundary jointly restricts what an anchor can observe and what it can still change. Table 1 illustrates three generic boundaries; their formal observation and action spaces are defined in Appendix A.1.

Boundary |  Available information |  Possible control semantics  
---|---|---  
Pre-generation |  Current context and persistent state; no proposed call yet |  Change/augment context or request a new generation; cannot inspect a future proposed call  
Post-generation / pre-execution |  Proposed response or tool call and its arguments, plus current state |  Pass through, request reconsideration, suppress or replace a pending call when executable  
Post-execution |  Realized tool result/error and updated state |  Route recovery or transform the observation/state for future decisions; cannot undo completed execution merely by suppressing it  
Table 1:  Runtime boundaries constrain observable information and feasible interventions. 

#### Boundary-conditioned anchors.

An anchor is a local controller

| A=(ℓ,ϕ,μ),z=ϕ⁡(o),u=μ⁡(z),A=(\ell,\phi,\mu),\qquad z=\phi(o),\quad u=\mu(z), |  | (1)  
---|---|---|---  
  
where ℓ\ell specifies the runtime boundary, ϕ\phi extracts a decision-relevant representation zz from the local observation, and μ\mu maps that representation to a runtime action executable at that boundary. The representation may include both triggering conditions and typed information needed to parameterize the intervention.

Typical operator types preserve native execution (NoOp), reprompt the model (Reprompt), suppress a pending call (Suppress), substitute a pending call (Substitute), or transform intermediate information (Transform). These denote executed behavior rather than instructions or telemetry labels. Their feasibility depends on the boundary and realized local state; we assume NoOp is always feasible.

#### The constrained controller space.

At each boundary, the available signal extractors and executable actions delimit which anchors can be proposed. This boundary-conditioned representation eliminates invalid observation–action combinations before empirical evaluation. The formal feasible controller space is defined in Appendix A.1.

#### The remaining optimization challenge.

Feasibility pruning alone does not solve the runtime-control optimization problem. Even within the constrained space, signal representations and intervention policies are coupled, controllers interact through downstream execution, and their effects must be evaluated over stochastic trajectories. Jointly optimizing these choices and the resulting portfolio remains computationally challenging. AnchorOpt therefore combines boundary-conditioned search with alternating signal–policy optimization and sequential portfolio improvement, as developed next.

### 3.2 Decomposing Harness Search

Runtime harness optimization couples intervention placement, signal representation, local policy design, and controller interactions. AnchorOpt makes this search more tractable through three complementary decompositions.

#### 1\. Boundary-conditioned search and backward localization.

AnchorOpt restricts search to a small operator vocabulary at three types of runtime boundary: pre-generation, post-generation/pre-execution, and post-execution. Each boundary jointly constrains observable information and executable actions, eliminating infeasible signal–action combinations before evaluation. Backward localization further focuses search on consequential decisions implicated by residual failures, rather than every possible intervention point. Together, these restrictions replace open-ended harness modifications with smaller, mechanically feasible local decision problems. Each candidate specifies executable conditional control, allowing its activation, downstream value, and interactions with the incumbent portfolio to be evaluated explicitly.

#### 2\. Alternating signal and policy search.

Even at a fixed boundary, controller design couples the representation ϕ\phi with the response policy μ\mu. Searching over all representations and policies jointly can require evaluating many combinations.

AnchorOpt instead searches feasible policies using the currently available signals. If completed, budgeted search yields no accepted controller while consequential residuals remain, it holds the portfolio fixed and expands the set of checkable signals. This separates policy improvement from representational expansion, rather than repeatedly restarting an unrestricted joint search.

Changing the boundary and expanding signals are distinct: the former changes the feasible local decision problem, whereas the latter changes what can be represented within it. We use “block-coordinate-style” to describe this discrete alternating search, not continuous coordinate descent.

#### 3\. Sequential portfolio optimization and counterfactual evaluation.

Local controllers interact through trajectories and persistent state, so their effects depend on the installed portfolio. AnchorOpt builds the portfolio one controller at a time. Backward localization identifies intervention points implicated in residual failures. Forward evaluation estimates the marginal value of adding candidate AA to the incumbent 𝒫k\mathcal\{P\}\_\{k\} as

| Δ^d​(A∣𝒫k)=J^d​(𝒫k⊕A)−J^d​(𝒫k),d∈\{train,dev\},\widehat\{\Delta\}\_\{d\}(A\mid\mathcal\{P\}\_\{k\})=\widehat\{J\}\_\{d\}(\mathcal\{P\}\_\{k\}\oplus A)-\widehat\{J\}\_\{d\}(\mathcal\{P\}\_\{k\}),\qquad d\in\\\{\mathrm\{train\},\mathrm\{dev\}\\\}, |  | (2)  
---|---|---|---  
  
where J^d\widehat\{J\}\_\{d\} estimates JJ on split dd. In our experiments, for models which exhibit high run-to-run variability, we average five evaluations per candidate to obtain more stable estimates of candidate performance. Promotion of a candidate requires passing the validity checks (Appendix A.3) and satisfying

| Δ^train​(A∣𝒫k)>0,Δ^dev​(A∣𝒫k)≥0.\widehat\{\Delta\}\_\{\mathrm\{train\} \}(A\mid\mathcal\{P\}\_\{k\})>0,\qquad\widehat\{\Delta\}\_\{\mathrm\{dev\} \}(A\mid\mathcal\{P\}\_\{k\})\geq 0. |   
---|---|---  
  
After accepting AA, AnchorOpt sets 𝒫k+1=𝒫k⊕A\mathcal\{P\}\_\{k+1\}=\mathcal\{P\}\_\{k\}\oplus A, regenerates trajectories under the updated portfolio, and re-mines residual failures. This makes runtime harness optimization more tractable by limiting each round to evaluating single-controller additions to the current portfolio.

#### Optimization procedure.

Starting from the native harness, AnchorOpt executes the agent, examines residual failures, localizes consequential boundaries, and proposes candidate anchors. It evaluates each candidate against the current portfolio and, upon acceptance, regenerates trajectories and re-mines residual failures. When no candidate is accepted, it can expand the checkable signals within the remaining budget. Full pseudocode is in Appendix A.4 (Algorithm 1).

### 3.3 Autonomous Learning Architecture and Deployment

AnchorOpt separates a reusable optimization core from an environment-specific runtime adapter. The core orchestrates failure attribution, signal–policy search, counterfactual evaluation, and sequential portfolio construction. The adapter exposes the host agent’s runtime boundaries, observable information, feasible actions, and executable intervention semantics. This separation allows the same optimization procedure to operate within different agent environments while constraining proposals to feasible local controllers. The adapter defines available capabilities, whereas AnchorOpt learns their conditional use; implementation and integration details appear in Appendix A.2.

#### Structured failure attribution and proposal.

An optimization model supports autonomous learning in two roles. As a failure attributor, it analyzes residual trajectories and identifies consequential runtime decisions, including earlier decisions implicated in downstream failures. As a controller proposer, it constructs candidate anchors A=(ℓ,ϕ,μ)A=(\ell,\phi,\mu) subject to the feasibility constraints at the localized runtime boundaries. The same model may perform both roles.

Unlike open-ended harness-edit proposals, each candidate must specify where control is exercised, which locally observable conditions determine its activation, and what executable intervention follows. The optimization model proposes these conditional controllers, but the runtime evaluates their conditions and enforces their control flow. Their downstream value is established through empirical evaluation, not the optimization model’s assessment.

#### Host model and deployment.

The host model is the fixed language model whose agent behavior is being optimized; it may be identical to or different from the optimization model. After learning, the deployed system consists of the host model, runtime adapter, and accepted controller portfolio. The optimization core and optimization model are not required during ordinary inference unless explicitly invoked by a deployed controller.

## 4 Experiments

We first evaluate end-to-end task performance on BFCL Agent Memory (Patil et al., 2025) and AppWorld (Trivedi et al., 2024), using BFCL as a running example to examine learned controllers and their relationship to global prompt and harness optimization. We also test zero-shot transfer of learned BFCL controllers across host models. We then investigate repeated-execution reliability on τ\tau-bench (Yao et al., 2024), constraint compliance and intervention cost on CCTU (Ye et al., 2026b), and autonomous versus human-guided controller discovery.

#### Experimental setup.

We compare the native harness H0H\_\{0\}, GEPA (Agrawal et al., 2025) (global prompt optimization), Self-Harness (Zhang et al., 2026) (open-ended harness edits), and AnchorOpt (structured local controllers).

We study MiniMax M2.5 (Chen et al., 2026), Qwen3.6-35B-A3B (Qwen Team, 2026), Gemma 4 12B (Gemma, 2026), and Granite 4.1-8B and 4.1-30B (IBM Research, 2026b) and 4.2-8B and 4.2-30B (IBM Research, 2026a). The host model executes the agent, while the optimization model diagnoses failures and proposes modifications. Unless otherwise specified, the same model serves both roles; “Opus →\to Granite 4.1-8B” denotes Claude Opus 5 (Anthropic, 2026) as the optimization model and Granite as the host.

### 4.1 End-to-End Task Performance on BFCL and AppWorld

Tables 2 and 3 compare AnchorOpt with the native harness H0H\_\{0\}, GEPA, and Self-Harness on BFCL Agent Memory and AppWorld. We report task success and percentage-point changes relative to each method’s own native reference, emphasizing frozen test evaluation. “H0H\_\{0\} retained” means that no candidate modification was deployed, while “H0H\_\{0\} returned” means that GEPA selected its original prompt unchanged. Experimental configurations and per-arm provenance are detailed in Appendix B.

Model Split H0H\_\{0\} GEPA Self-Harness AnchorOpt MiniMax M2.5 TRAIN+DEV 23.7%23.7\% 34.0%34.0\% (+10.3​pp)(+10.3\,\mathrm\{pp\}) H0H\_\{0\} retained 26.0%26.0\% (+2.2​pp)(+2.2\,\mathrm\{pp\}) TEST 42.7%42.7\% 58.7%58.7\% (+16.0​pp)(+16.0\,\mathrm\{pp\}) H0H\_\{0\} retained 46.7%46.7\% (+4.0​pp)(+4.0\,\mathrm\{pp\}) Qwen3.6-35B TRAIN+DEV 39.8%39.8\% 39.3%39.3\% (−0.5​pp)(-0.5\,\mathrm\{pp\}) H0H\_\{0\} retained H0H\_\{0\} retained TEST 19.1%19.1\% 35.7%35.7\% (+16.7​pp)(+16.7\,\mathrm\{pp\}) H0H\_\{0\} retained H0H\_\{0\} retained Gemma 4 12B TRAIN+DEV 25.4%25.4\% 36.0%36.0\% (+10.6​pp)(+10.6\,\mathrm\{pp\}) H0H\_\{0\} retained 45.7%45.7\% (+20.3​pp)(+20.3\,\mathrm\{pp\}) TEST 19.0%19.0\% 29.8%29.8\% (+10.8​pp)(+10.8\,\mathrm\{pp\}) H0H\_\{0\} retained 30.0%30.0\% (+11.0​pp)(+11.0\,\mathrm\{pp\}) Opus →\to Granite 4.1-8B TRAIN+DEV 30.0%30.0\% 31.0%31.0\% (+1.0​pp)(+1.0\,\mathrm\{pp\}) 31.9%31.9\% (+1.9​pp)(+1.9\,\mathrm\{pp\}) 37.6%37.6\% (+7.6​pp)(+7.6\,\mathrm\{pp\}) TEST 16.7%16.7\% 19.1%19.1\% (+2.4​pp)(+2.4\,\mathrm\{pp\}) 19.8%19.8\% (+3.1​pp)(+3.1\,\mathrm\{pp\}) 21.4%21.4\% (+4.8​pp)(+4.8\,\mathrm\{pp\}) Granite 4.2-8B TRAIN+DEV 38.9%38.9\% H0H\_\{0\} returned H0H\_\{0\} retained 49.8%49.8\% (+10.9​pp)(+10.9\,\mathrm\{pp\}) TEST 19.0%19.0\% H0H\_\{0\} returned H0H\_\{0\} retained 28.6%28.6\% (+9.5​pp)(+9.5\,\mathrm\{pp\}) Granite 4.2-30B TRAIN+DEV 35.6%35.6\% 47.9%47.9\% (+12.2​pp)(+12.2\,\mathrm\{pp\}) 48.2%48.2\% (+12.5​pp)(+12.5\,\mathrm\{pp\}) 48.8%48.8\% (+13.2​pp)(+13.2\,\mathrm\{pp\}) TEST 25.0%25.0\% 35.7%35.7\% (+10.7​pp)(+10.7\,\mathrm\{pp\}) 38.1%38.1\% (+13.1​pp)(+13.1\,\mathrm\{pp\}) 34.5%34.5\% (+9.5​pp)(+9.5\,\mathrm\{pp\})

Table 2: BFCL v4 Agent Memory strict task success (%). We report means over five matched runs for Gemma TEST H0H\_\{0\} and AnchorOpt (Table 12) and single-run scores for all other configurations. Full provenance is in Appendix B.1.

Model Split H0H\_\{0\} GEPA Self-Harness AnchorOpt MiniMax M2.5 TRAIN+DEV 65.6%65.6\% 71.1%71.1\% (+5.5​pp)(+5.5\,\mathrm\{pp\}) 68.9%68.9\% (+3.3​pp)(+3.3\,\mathrm\{pp\}) 70.6%70.6\% (+5.0​pp)(+5.0\,\mathrm\{pp\}) TEST 54.4%54.4\% / 55.2%55.2\% 62.8%62.8\% (+8.3​pp)(+8.3\,\mathrm\{pp\}) 61.7%61.7\% (+7.2​pp)(+7.2\,\mathrm\{pp\}) 60.6%60.6\% (+5.4​pp)(+5.4\,\mathrm\{pp\}) Qwen3.6-35B TRAIN+DEV 75.6%75.6\% 71.7%71.7\% (−3.9​pp)(-3.9\,\mathrm\{pp\}) H0H\_\{0\} retained H0H\_\{0\} retained TEST 58.9%58.9\% 51.1%51.1\% (−7.8​pp)(-7.8\,\mathrm\{pp\}) H0H\_\{0\} retained H0H\_\{0\} retained Granite 4.1-30B TRAIN+DEV 30.0%30.0\% H0H\_\{0\} returned H0H\_\{0\} retained 33.3%33.3\% (+3.3​pp)(+3.3\,\mathrm\{pp\}) TEST 26.7%26.7\% H0H\_\{0\} returned H0H\_\{0\} retained 30.0%30.0\% (+3.3​pp)(+3.3\,\mathrm\{pp\})

Table 3: AppWorld task-goal completion (TGC, %). Further details appear in Appendix D.1.

#### Optimization cost and deployment overhead.

We compare AnchorOpt, GEPA, and Self-Harness by total student and optimizer tokens. Full-run costs partly reflect repeated candidate evaluations on Gemma and MiniMax, whose generations are more variable than Granite’s greedy outputs. At matched optimization-token budgets, AnchorOpt achieves higher TRAIN+DEV success in five of six comparisons. Self-Harness scores higher in its Granite 4.2-30B comparison. TEST scores evaluate the final frozen harnesses at their full-run costs.

We also measure the inference cost of deploying learned controllers. Evaluating their activation conditions introduces negligible overhead (approximately 4​μ4\,\mus per decision), while additional model calls primarily arise when interventions trigger retrieval or verification. Across the three BFCL hosts studied, end-to-end input-token consumption increases by 18–43% relative to the native harness, accounting for both processing prior conversations into memory and answering subsequent queries. These results characterize the trade-off between improved task success and additional inference expenditure. Detailed comparisons and cost accounting appear in Appendix B.4.

#### Comparison with Self-Harness: Why structured runtime optimization matters.

Self-Harness is our closest conceptual comparison: both methods optimize the execution harness around a fixed language model. However, Self-Harness searches open-ended source-level modifications, whereas AnchorOpt restricts search to boundary-conditioned controllers with explicitly observable signals and feasible actions.

The results illustrate the value of this structured search space. Across six BFCL hosts, Self-Harness produces successful harness modifications on only two, retaining the native harness on the other four. On BFCL with MiniMax, Self-Harness retains the native harness, while AnchorOpt improves strict test success by 4.04.0 percentage points. On AppWorld with Granite 4.1-30B, Self-Harness again retains H0H\_\{0\}, while a learned AnchorOpt controller improves test TGC by 3.33.3 points.

By restricting proposals to consequential runtime boundaries and executable local actions, AnchorOpt avoids searching over arbitrary source edits and can evaluate controller activation and downstream value against the current incumbent. The AppWorld controllers illustrate this mechanism: both act after generation but before tool execution, addressing proposed actions that could otherwise produce incomplete data or target nonexistent APIs. The detailed intervention comparisons appear in Appendix D.1.

#### Comparison with GEPA: Why local control matters.

GEPA provides a different and complementary optimization surface: it learns a shared prompt that can substantially improve overall agent behavior. On Gemma 4 12B, the five-block AnchorOpt TEST mean (30.0%30.0\%) is close to GEPA’s single-run score (29.8%29.8\%). On BFCL with Qwen, GEPA raises test success from 19.1%19.1\% to 35.7%35.7\%. However, this aggregate improvement conceals heterogeneous effects across memory backends. Recursive-summary improves from 7/207/20 to 17/2017/20 and vector memory from 6/406/40 to 11/4011/40, while key–value memory falls from 3/243/24 to 2/242/24. On Qwen’s TRAIN split, opposing backend changes of −13-13, +10+10, and +2+2 cases nearly cancel in the aggregate.

These results motivate finer-grained control rather than showing that global prompt optimization is ineffective. GEPA’s learned prompt can itself contain backend-specific instructions, but the shared prompt is applied across queries and its execution is mediated by the host model. In contrast, an AnchorOpt controller specifies a runtime boundary and an explicit activation condition, allowing an intervention to be dispatched only in the local states for which it was designed. Other states follow native execution unless affected indirectly through subsequent trajectory or state changes. Thus, local control offers a way to target heterogeneous residual failures without requiring the same intervention to be applied throughout the agent’s execution.

#### When do global and local optimization complement each other?

GEPA optimizes a globally applied prompt, whereas AnchorOpt learns conditional runtime controllers. We first combine independently optimized, frozen GEPA prompts and AnchorOpt portfolios, without further learning or selection (Table 4). On Granite 4.2-30B, composition reaches 36/8436/84 test successes, versus 30/8430/84 for GEPA and 29/8429/84 for AnchorOpt alone. On Gemma 4 12B, the corresponding single-execution scores are 38/8438/84, 25/8425/84, and 27/8427/84.

Host | Split | H0H\_\{0\} | GEPA | AnchorOpt | Combined  
---|---|---|---|---|---  
Granite 4.2-30B | TRAIN+DEV (303) | 108 | 145 | 148 | 150  
| TEST (84) | 21 | 30 | 29 | 36  
Gemma 4 12B | TRAIN+DEV (303) | 77 | 109 | 137 | 133  
| TEST (84) | 11 | 25 | 27 | 38  
Table 4: Complementarity study of GEPA and AnchorOpt on BFCL. The combined configuration pairs the GEPA-optimized prompt with the frozen AnchorOpt controller portfolio. 

Combining AnchorOpt with GEPA does not always produce additive gains. On TRAIN+DEV, the combination improves over GEPA by only five cases on Granite, while on Gemma it performs four cases worse than AnchorOpt alone. This suggests substantial overlap in the improvements made by the two methods. On test, the combination is more promising: adding AnchorOpt to GEPA yields six additional successes on Granite (paired-bootstrap 95%95\% interval [−2,+14][-2,+14]) and 13 on Gemma ([+7,+20][+7,+20]). However, Granite’s gain is not statistically significant, and Gemma’s result is based on a single stochastic execution.

The overlap can be explained partly by changes in runtime behavior. On Granite’s TRAIN+DEV queries, GEPA reduces the number of episodes activating pre-execution controllers from 3535 to 00 (key–value), 4343 to 44 (vector), and 6161 to 1515 (recursive-summary), suggesting that GEPA already addresses some of the same failures. MiniMax experiments show a similar pattern: a vector retrieval controller adds no benefit to GEPA, while interventions targeting memory capacity and write-side failures provide additional gains.

These findings suggest that AnchorOpt and GEPA are complementary when they address different remaining failures, but their improvements can overlap. This motivates AnchorOpt’s approach of identifying residual failures and optimizing against the current harness. The composition experiments use frozen controllers without re-optimization against GEPA (Appendix C.4).

#### Zero-shot cross-host portability.

To evaluate whether learned controllers generalize across models, we install Granite 4.2-30B’s frozen 11-controller BFCL portfolio unchanged on four other hosts, without relearning or target-specific selection (Table 5). For Gemma and MiniMax, we average five matched TEST blocks to reduce the effect of run-to-run variability. For Granite 4.2-8B and Qwen, native reruns reproduced the archived per-query outcomes, and the two transfer runs agreed on every query, so we report one TEST result per configuration. Across the same five Gemma TEST blocks, the transferred portfolio gains 19.019.0 percentage points and the Gemma-trained portfolio gains 11.011.0 (Table 2). Granite 4.2-8B also benefits, with a smaller TEST gain. Results on MiniMax are mixed, and Qwen shows no net TEST improvement.

These results demonstrate that controllers learned on one host can improve another without additional optimization, but transfer is not universally beneficial. Its effectiveness depends on whether the target host encounters similar failures and runtime conditions. Thus, portability concerns the reuse of learned interventions across compatible hosts, rather than guaranteed performance gains across models. Experimental details can be found in Appendix C.5.

| TRAIN+DEV (303) | TEST (84)  
---|---|---  
Target host | H0H\_\{0\} (%) | Δ\Delta (pp) | H0H\_\{0\} (%) | Δ\Delta (pp)  
Granite 4.2-8B | 38.9 | +12.5+12.5 | 19.0 | +4.8+4.8  
Gemma 4 12B | 27.1 | +16.7+16.7 | 19.0 | +19.0+19.0  
MiniMax M2.5 | 41.5 | +4.4+4.4 | 29.3 | +3.3+3.3  
Qwen3.6-35B | 28.4 | +2.6+2.6 | 32.1 | +0.0+0.0  
Table 5: Zero-shot transfer of Granite 4.2-30B’s frozen BFCL portfolio. See Appendix C.5.

### 4.2 Repeated-Execution Reliability on τ\tau-bench

End-to-end task success does not reveal whether an agent succeeds consistently across repeated executions. On τ\tau-bench (Yao et al., 2024), we measure passk\mathrm\{pass\}^\{k\}, the fraction of tasks successful in all kk repeated trials.

Table 6 illustrates the reliability benefit of learned runtime control. On Granite 4.1-30B airline tasks, AnchorOpt raises single-run success by 16.216.2 percentage points and four-run reliability by 35.035.0 points. Seven of twenty tasks succeed in all four trials under AnchorOpt, compared with none under the native harness. Across nine matched host–domain cells, AnchorOpt improves mean single-run success by 3.63.6 percentage points. Full per-cell results and comparisons with GEPA and Self-Harness appear in Appendix D.2.

Metric | H0H\_\{0\} | AnchorOpt | Gain (pp)  
---|---|---|---  
pass1\mathrm\{pass\}^\{1\} | 0.188 | 0.350 | +16.2  
pass4\mathrm\{pass\}^\{4\} | 0.000 | 0.350 | +35.0  
Table 6: Repeated-execution reliability on τ\tau-bench with Granite 4.1-30B on airline tasks (n=20n=20). passk\mathrm\{pass\}^\{k\} measures success in all kk executions of the same task.

### 4.3 Constraint Mitigation and Intervention Cost on CCTU

Task success alone does not capture whether an agent respects constraints along the way. In consequential workflows, an invalid action may incur costs or irreversible effects even if the agent eventually completes the task. CCTU (Ye et al., 2026b) provides a setting to examine whether runtime control can mitigate violations before a proposed response is committed.

We conduct a focused ablation with one state-conditioned controller on Qwen3.6-35B. At the post-generation/pre-execution boundary, the controller detects a drafted response that exceeds its length limit and selects an intervention based on the agent’s tool-use state. This local intervention reduces total constraint violations by 11.6%11.6\% on training episodes and 8.8%8.8\% on test episodes, including reductions in some untargeted constraint classes.

#### Why intervention frequency matters.

More frequent intervention does not necessarily produce a better runtime policy. On the training set, limiting each controller branch to one activation per episode removes 188188 response-length violations while introducing 2323 redundant identical tool calls. Intervening on every eligible turn removes 326326 violations but introduces 409409 redundant calls. Thus, the additional violation reduction comes with substantially greater execution overhead.

The experiment illustrates an important feature of decision-local optimization: intervention policies must be evaluated by their downstream consequences, not merely by the number of local violations they prevent. Task solve rate and perfect solve rate remain unchanged in this ablation, so the results demonstrate selective constraint mitigation rather than complete constraint enforcement or improved end-to-end task success. They motivate extending the optimization objective to account jointly for task reward, constraint violations, and intervention cost. The full results and controller specification appear in Appendix E.

### 4.4 Autonomous Discovery and Human Guidance

We investigate whether AnchorOpt can autonomously identify consequential runtime decisions and construct effective local controllers. Our BFCL study includes a human-guided progression, in which an author proposes conditions and interventions from residual trajectories, and a blind autonomous progression, in which the learner receives no prior controller identities, signals, policies, or reported gains. Both progressions yield improvements, with the human-guided progression achieving a larger training gain. Their distinct evaluation results are reported in Appendix F.

#### Different failure mechanisms discovered.

Human-guided search identified a broad range of failures, including capacity limitations, missing or duplicate identifiers, destructive operations, and weak retrieval similarity. Many of these conditions correspond to explicit errors or recognizable execution patterns. The autonomous learner independently discovered a thin-retrieval-content condition, which arises when a tool call succeeds but returns insufficient evidence for the downstream task. It learned to invoke an existing cross-container merge selectively, addressing a failure that produces no explicit tool error.

The autonomous learner also rediscovered an archived no-tool-call controller without being given its original condition or intervention. These results illustrate partly overlapping but distinct discovery paths: human-guided search explored a broader collection of failure mechanisms, while autonomous search independently recovered useful controller structures and identified a condition based on the quality of a successful operation. The thin-content condition is related to the human-guided weak-similarity condition, rather than an entirely unprecedented failure category.

#### Human–AI collaboration and deployment.

At the present stage, the two approaches are complementary. An optimization model can repeatedly analyze residual trajectories, propose local controllers, and evaluate alternatives against the evolving incumbent. Human guidance remains valuable for interpreting unexpected results, identifying missing adapter capabilities, and distinguishing ineffective interventions from controllers that never executed. Our audits uncovered boundary mismatches, unavailable signals, and unsupported actions that could otherwise appear as unsuccessful policy proposals.

Crucially, this collaboration need not increase the cost of every subsequent agent execution. In our heterogeneous BFCL setting, Claude Opus supports failure attribution and controller proposal for Granite 4.1-8B. Once the controllers are learned and installed, the optimization model is no longer required during ordinary inference: the runtime evaluates their conditions and dispatches interventions around the fixed Granite host. Depending on the application’s execution volume, cost structure, and stability of its failure distribution, this separation may make frontier-model-assisted optimization attractive even when deploying the frontier model for every agent interaction would be impractical.

## 5 Discussion and Conclusion

AnchorOpt offers a structured approach to agent harness optimization by treating consequential runtime decisions as the units of optimization and deployment. Boundary-conditioned feasibility, alternating signal–policy search, and residual-driven sequential portfolio construction decompose runtime-control optimization into smaller, executable decision problems evaluated by downstream task performance.

Across agent benchmarks, learned controllers improve task success on several hosts and, in a repeated-execution study, reliability. At common token budgets, AnchorOpt achieves higher TRAIN+DEV success in five of six comparisons; frozen composition with GEPA shows further test gains on two hosts, though neither result establishes uniform superiority. A focused constraint-mitigation ablation illustrates the need to weigh intervention costs alongside local benefits. Human-guided and autonomous discovery identify partly distinct failure mechanisms.

AnchorOpt optimizes runtime control within an existing harness rather than redesigning its underlying architecture, such as memory systems, agent orchestration, or the agent loop itself. The structured controller space also limits expressiveness, and sequential optimization may miss beneficial joint modifications. Empirical acceptance does not guarantee safety or generalization; adaptive selection requires an untouched final evaluation. Some cross-method BFCL results use different native configurations, and autonomous discovery remains constrained by the adapter’s available signals and actions.

An important practical consequence is the separation of optimization from deployment: a stronger model can assist controller discovery offline, while the accepted portfolio runs around a fixed host without that model at inference time. Beyond initial deployment, agents must evolve as host models, workflows, and task distributions change. Each controller exposes an interpretable activation condition, intervention boundary, and action, making individual behavioral corrections amenable to inspection, revalidation, or retirement. Our cross-host results demonstrate reuse without relearning in some settings, while showing that a compatible interface alone does not ensure benefit. Systematic portfolio maintenance under model and environment drift remains future work.
