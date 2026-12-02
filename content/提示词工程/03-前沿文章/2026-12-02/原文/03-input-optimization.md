# 原文存档｜To Optimize or Not to Optimize: When Input Optimization Helps and Hurts LLM Agents

> 来源：arXiv:2611.37373 ｜ 日期：2026-11-27
> 原文链接：https://arxiv.org/abs/2611.37373
> 说明：本文件为原文存档（arXiv HTML 纯文本清洗），供与中文译文对照。

---

## Abstract

LLM agents consume heterogeneous requests, retrieved evidence, and interaction histories whose usefulness depends on how they are prepared for the task. Comparing alternative input interventions therefore requires accounting for both the task state and the execution setting. We introduce AgentInputLab, an open and extensible toolkit that turns input optimization from a collection of isolated techniques into a controlled decision problem: which eligible intervention, if any, should be applied to the current agent state? Within this toolkit, we organize 23 representative algorithms into a five-family taxonomy. Our empirical study evaluates these operations across three interactive arenas on multiple local and hosted LLM backbones. We evaluate each intervention against a standard unoptimized baseline for its arena and backbone, as well as conducting state-matched comparisons for representative interventions. The central finding is that input optimization is conditional rather than uniformly beneficial: leading choices shift across arenas and execution stacks, gains vary with the observed input state, and stronger intervention intensity can reverse local gains. These setting-dependent patterns hold consistently across both Official and Valid scoring. Seven selectors built on our decision framework show how observable input signals and selective non-intervention shape routing performance relative to matched random and fixed-policy baselines. By coupling shared state and intervention interfaces with common-support paired comparisons, AgentInputLab provides reusable infrastructure for task-aware input preparation and evidence for selecting operations by their downstream utility.

Index Terms: data engineering, LLM agents, prompt intervention, task-aware input preparation, conditional routing

## I Introduction

Large language model (LLM) agents extend text generation into sustained interaction: they search, call tools, update environments, maintain memory, and coordinate multi-step workflows [1, 2, 3]. Before taking an action, an agent observes an agent-visible state comprising the request, retrieved evidence, and interaction history. In practice, this state can suffer from poor retrieval vocabulary, obscured multi-step dependencies, missing evidence or decision variables, or an overloaded context budget. Such states can be repaired before the next action through request rewriting [4, 5], planning [6], evidence retrieval [7], clarification [8], or context curation [9, 10]. We refer to these operations as input intervention: modifying the information or structure presented to the agent within declared task and permission boundaries. Because the goal of this task-aware preparation is to improve task execution, we evaluate this task-aware input preparation through downstream task outcomes. A general research toolkit should therefore decouple intervention logic from models, serving backends, retrieval stacks, tools, and dataset interfaces.

(a) Leaders across settings.

(b) Task-level selection headroom.

(c) Task-level outcome changes.

*Fig. 1: Setting-dependent leaders and task-level outcomes. (a) Top-performing pipelines (highest Valid scores, ties retained) among 23 methods and the unoptimized baseline (OPT0) across five backbones. (b) Task-wise Oracle versus a development-selected fixed action on Qwen3-4B (Q4) and GPT-OSS-20B (O20), where labels show score gaps and whiskers denote pointwise 95% confidence intervals. (c) Valid-score gains, ties, and losses over paired OPT0 across 5,070 method–task pairs. Panels (b) and (c) evaluate one representative per family (Section IV-B).*

The literature offers many effective repairs across distinct intervention roles. Query2doc [11] and Rewrite–Retrieve–Read [12] reshape retrieval requests. Decomposed Prompting [13] and LLMCompiler [14] expose task structure. Adaptive-RAG [15] and IRCoT [16] acquire evidence adaptively. Likewise, Ask or Assume? [17] resolves consequential ambiguity, while LongLLMLingua [9] curates long context. Although these improvements are compelling within their native setups, they are not directly comparable across studies. Individual papers vary the retriever, the reader or call budget, or the user simulator and success criterion. Consequently, reported gains leave open the practical decision an agent developer faces: under matched task states, dependencies, declared resource profiles, and scorers, which intervention pipeline helps, which hurts, and when should the system leave the input untouched?

As illustrated in Fig. 1(a), (b) and Table III, this decision problem is governed by setting-dependent utility. Not only does the best-performing pipeline shift across arenas and backbones, but the task-wise Oracle also reveals substantial variation in recorded outcomes beyond a development-selected fixed policy. At the task level, most paired outcomes remain unchanged, whereas aggregate averages often mask offsetting gains and losses across individual instances, as depicted in Fig. 1(c). A unified evaluation bridges this gap by linking outcome differences back to the initial state, intervention execution, and downstream task result, thereby pinpointing where input preparation actually pays off. Yet establishing such a credible comparison remains difficult for four reasons that existing benchmarks address only in part. Scope heterogeneity: rewriting a query, adding evidence, asking a user, and deleting context modify different state fields and are not applicable in every state. QueryGym [5] is an important step toward reproducible query-reformulation research: it standardizes nine reformulators across datasets, retrievers, and LLMs, and a follow-up study demonstrates substantial sensitivity to these choices [18]. Its controlled scope, however, remains a retrieval query rather than the broader interactive state altered across intervention families. Dependency confounding: even within retrieval, chunking, indexing, the retriever, top-k, and resource budgets can reverse a conclusion, making it difficult to attribute gains to the intervention alone. Our retriever results in Section IV-C4 show that the same query-expansion method yields markedly different gains across retrieval stacks, while Fig. 7 reveals distinct budget responses across methods and arenas. State and execution consistency: general agent benchmarks such as AgentBoard [19] and ToolSandbox [20] evaluate end-to-end trajectories, yet they do not isolate the pre-action intervention as a paired treatment. Without restoring both runs from a shared checkpoint, environmental drift can confound the measured difference. The gaps between Official and Valid scores in Table III also separate task success from intervention completion. For example, an InfoCQR run failed to rewrite the request and returned it unchanged, yet the downstream agent still received full task credit, as detailed in Supplement EC.C. Conditional utility: existing routing methods select retrieval strategies or reasoning paradigms [15, 21], but they do not address choosing among heterogeneous, sometimes ineligible interventions without leaking post-decision outcomes. They also leave open when to abstain via OPT0, an identity action that leaves the input unchanged. Fair comparison therefore demands more than a shared leaderboard: it requires a common state contract, controlled dependencies, paired execution, and an explicit decision boundary.

AgentInputLab addresses these four challenges through a coordinated design. To handle scope heterogeneity, it organizes 23 representative algorithms into five intervention families: reformulation, decomposition, evidence acquisition, clarification, and context curation, as summarized in Table I. Each intervention returns a typed patch recording its input changes and runs only when the required information and interfaces are available. We compare interventions on the same task groups. Dependency confounding is addressed through native, controlled, and factorial evaluation profiles, introduced in Section III-C, where controlled comparisons match models, retrieval stacks, tools, declared resource profiles, and scorers, while factorial profiles vary one dependency at a time. To ensure state and execution consistency, paired runs independently restore from the same checkpoint and link task scores to intervention-completion and information-access traces, as described in Equation. 2. Finally, conditional utility is modeled through seven selectors that rely only on pre-action features, enforce intervention eligibility, and retain OPT0 as a valid action. Beyond this core setup, the toolkit also reuses its interfaces across task-specific retrieval, document-QA, and summarization settings in Section IV-C1 and Supplement EC.E, whose setting-dependent gains align with our main findings. Among the benchmarks introduced in Section III-D, STATE-Bench [22], ToolSandbox [20], and ToolTalk [23] offer task instances where all five families can operate, enabling cross-family comparison on common task groups.

Across our experiments, rankings remain task-dependent under both Official and Valid scoring (Section IV-C4), while the fixed-task repeats in Section IV-C2 distinguish recurring gain directions from run-to-run sensitivity. As Fig. 6 illustrates, higher intervention intensity can reverse an improvement, showing that simply dialing up intervention is no substitute for picking the right method and operating point. Building on these patterns, the routing analysis in Fig. 9 ties task-level utility to observable input signals, positioning non-intervention as a core routing choice rather than a fallback exception. Our contributions are fourfold:

• We develop a unified evaluation protocol whose comparison unit links an agent-visible state, an eligible intervention pipeline, a declared execution profile, and a downstream task outcome. Implemented in AgentInputLab with 23 method adapters, the protocol supports both aggregate pipeline comparisons and task-level comparisons against state-matched OPT0. It links task scores to intervention completion, resource usage, and execution traces.

• We establish an operational taxonomy of five input-intervention families, specifying their target fields, capability requirements, and comparison boundaries. Typed patches and eligibility checks make interface compatibility explicit, allowing the applicability of an operation to be distinguished from its measured downstream benefit.

• We formulate conditional intervention as a selection problem and use seven development-calibrated policies as diagnostic baselines. Task-group-disjoint splits, rate-matched random controls, development-selected fixed actions, and feature-block ablations support evaluation of whether observable input signals justify varying interventions across tasks.

• Our empirical study identifies three practical distinctions: downstream task success can coexist with incomplete intervention execution; increasing transformation strength under a fixed total budget can reduce utility; and retrospective selection headroom can coexist with fixed policies that match or outperform learned selectors. These findings inform integration checks, intervention calibration, and the choice between fixed and input-dependent policies.

The project website provides tutorials, while the public repository and PyPI package provide the toolkit source and installation entry points.

## II Related Work

AgentInputLab sits at the intersection of agent input intervention and unified evaluation.

| Family | Method | Year | Changed object | Core mechanism |
|---|---|---|---|---|
| Reformulate | Query2doc [11] | 2023 | Query | Append a generated pseudo-document. |
| Reformulate | Rewrite-Retrieve-Read [12] | 2023 | Query | Rewrite before retrieval. |
| Reformulate | InfoCQR [24] | 2023 | Conversational query | Make a dialogue query standalone. |
| Reformulate | ReFormeR [25] | 2026 | Query | Apply learned rewrite patterns. |
| Decompose | Plan-and-Solve [26] | 2023 | Plan | Plan before solving. |
| Decompose | Decomposed Prompting [13] | 2023 | Subtasks | Delegate subtasks to handlers. |
| Decompose | Self-Ask [27] | 2023 | Follow-up questions | Alternate follow-up queries and search. |
| Decompose | LLMCompiler [14] | 2024 | Execution graph | Compile a graph of function calls. |
| Decompose | Plan-and-Budget [28] | 2026 | Plan and budget | Allocate computation across steps. |
| Acquire | IRCoT [16] | 2023 | Evidence chain | Alternate reasoning and retrieval. |
| Acquire | Adaptive-RAG [15] | 2024 | Retrieval route | Choose retrieval depth by complexity. |
| Acquire | R2AG [29] | 2024 | Retrieval representation | Inject retrieval features. |
| Acquire | Q-RAG [30] | 2026 | Long-context evidence | Select evidence using learned values. |
| Clarify | Active Task Disambiguation [31] | 2025 | Clarification question | Choose questions by information gain. |
| Clarify | Ask or Assume? [17] | 2026 | Clarification state | Ask when an assumption is risky. |
| Clarify | UDCS [32] | 2026 | Clarification state | Ask targeted uncertainty questions. |
| Curate | LongLLMLingua [9] | 2024 | Long context | Compress context around the query. |
| Curate | LLMLingua-2 [33] | 2024 | Prompt tokens | Classify tokens for retention. |
| Curate | RECOMP [10] | 2024 | Retrieved context | Select and compress retrieved evidence. |
| Curate | ACON [34] | 2026 | Agent context | Learn long-task context compression. |
| Curate | ACE [35] | 2026 | Context policy | Update context from feedback. |
| Curate | MCE [36] | 2026 | Context skills | Refine context-engineering skills. |
| Curate | SkillOpt [37] | 2026 | Executable skill context | Optimize reusable agent skills. |

### II-A Input Intervention for LLM Agents

Input intervention alters the information shown to an LLM agent before its next action through request, evidence, interaction, or context updates [11, 5, 12]. Defined by its pre-action timing rather than a fixed mechanism, it seeks to strengthen the agent’s decision state without violating user intent, permissions, or constraints.

Prior work has evolved largely within isolated, task-specific threads. Retrieval-focused approaches reshape query–evidence interfaces: Query2doc [11] appends pseudo-documents, Rewrite–Retrieve–Read [12] couples rewriting with retrieval, and HyDE [38] and R²AG [29] synthesize or inject stronger retrieval signals. Reasoning-focused approaches restructure execution via planning, subproblem delegation, or dependency graphs, exemplified by Plan-and-Solve [26], Decomposed Prompting [13], Self-Ask [27], and LLMCompiler [14]. Conversational query rewriting methods such as InfoCQR [24] make dialogue-dependent requests self-contained, while interactive clarification methods such as Ask or Assume? [17] and UDCS [32] seek missing information from the user. Context-curation methods such as LongLLMLingua [9], LLMLingua-2 [33], RECOMP [10], and ACON [34] manage scarce context budgets. Related work also examines how knowledge and context can be prepared for generation. Frameworks integrating LLMs with knowledge graphs treat external knowledge as an inference resource [39], while finer-grained methods decompose outputs into atomic facts for evidence retrieval and revision [40] or inject verified knowledge at each mathematical reasoning step [41]. Work on context compression [10] and demonstration valuation [42] further ties input selection to downstream performance, underscoring the need to evaluate prepared inputs within the consuming task and system.

Although these studies share a pre-action intervention point, they differ in their objectives, system configurations, and evaluation settings. To enable such comparison, AgentInputLab introduces an operational five-family taxonomy organized by the modified agent-visible object and required capabilities (Table I and Supplement EC.A). Heterogeneous methods are mapped to typed patches with explicit eligibility checks, while adapters expose their internal stages and declared dependency settings. Paired execution in Section IV-C2 compares each of the five representative interventions with OPT0 from the same restored state under matched dependencies, bringing otherwise fragmented results into a unified comparative framework.

| Toolkit | Focus | Plugins | 5F | Paired | Select. |
|---|---|---|---|---|---|
| HELM [43] | LMs/scenarios | ✓ | ✗ | ✗ | ✗ |
| AgentBench [1] | Agents | △ | ✗ | ✗ | ✗ |
| AgentBoard [19] | Trajectories | △ | ✗ | ✗ | ✗ |
| WebArena [2] | Web agents | △ | ✗ | ✗ | ✗ |
| QueryGym [5] | Reformulation | ✓ | R | ✗ | ✗ |
| QueryRoute [44] | Reformulation selection | △ | R | ✗ | ✓ |
| Select-then-Solve [21] | Paradigm routing | △ | ✗ | ✗ | ✓ |
| AgentInputLab | Interventions | ✓ | ✓ | ✓ | ✓ |

### II-B Benchmarking and Conditional Selection

Evaluation toolkits facilitate reproducible model and agent comparisons by standardizing tasks, interfaces, metrics, and reporting [19, 1]. Such standardization is especially important for agents, whose outcomes depend on multi-step trajectories, tool calls, mutable environments, and resource constraints. Conditional intervention introduces further demands: benchmarks must provide comparable alternative actions, explicit eligibility rules, and leakage-free pre-intervention selection. Separately, fine-grained evaluation research highlights the value of decoupling process fidelity from final answers, such as separating answer correctness from explanation quality and distinguishing evidence-selection errors from reasoning errors in logical reasoning [45]. This perspective aligns closely with our distinction between downstream task outcomes and intervention completion, which AgentInputLab embeds directly into its paired evaluation protocol.

Existing toolkits extend standardized evaluation from language models to interactive agents. HELM [43] introduced broad multi-scenario and multi-metric evaluation for models, while AgentBench [1], AgentBoard [19], and WebArena [2] evaluate end-to-end agents in interactive environments. ToolSandbox [20] and BFCL [46] focus on stateful tool use and function calling, respectively. QueryGym [5] offers a close software precedent for input optimization by integrating nine query-reformulation methods with pluggable retrievers, multiple retrieval datasets, and reproducible run schemas. Its follow-up reproducibility study [18] further demonstrates that reformulator rankings shift across model families, scales, retrievers, and datasets. Related work also examines conditional selection, including retrieval-strategy selection in Adaptive-RAG [15], reasoning-paradigm selection in Select-then-Solve [21], query-variant selection via QPP [47], and risk-aware abstention in MERA [48]. QueryRoute [44] evaluates query-reformulation selection using frozen retrieval outcomes.

AgentInputLab provides a common framework for comparing different types of input intervention by their downstream task performance. General agent benchmarks evaluate complete systems, while QueryGym and QueryRoute focus on query reformulation and Select-then-Solve on reasoning paradigms. Our toolkit covers reformulation, decomposition, evidence acquisition, clarification, and context curation, enabling cross-family comparisons on common task groups. We further use selection baselines to examine whether information available before intervention can guide the choice among applicable methods and OPT0, which leaves the input unchanged. This allows us to study both when different forms of input preparation help or hurt and when task-dependent selection adds value over a fixed strategy. Table II summarizes these differences.

## III AgentInputLab

AgentInputLab identifies which interventions can run in a given task state and evaluates their downstream task performance under specified execution settings. The framework supports comparisons with OPT0 and intervention selection using only information available before intervention.

*Fig. 2: AgentInputLab. Plugins connect through typed interfaces. The runtime checks intervention requirements, restores task states for paired comparisons, and runs interventions and downstream agents under specified settings. Execution logs support evaluation, selection analysis, and reporting.*

### III-A Problem Definition

We index tasks by i and candidate interventions by m. Let x_i denote the observable pre-action state, including the request, dialogue history, visible context, available tools, permitted knowledge sources, and remaining budget. Let z_i denote the protected environment snapshot and task specification. A comparison profile θ specifies the shared model, retrieval stack, tools, decoding settings, and scorer, as well as each arm’s resource limits fixed within a comparison block.

For an eligible method m, let I_m denote its intervention operator. Applying I_m to x_i under profile θ yields a typed patch Δ_{i,m}, which summarizes input changes across one or more internal steps and records modified fields, provenance, dependencies, and resource usage. The operator ⊕ applies this patch to the original state, and x̃_{i,m} denotes the resulting intervened state:

```
Δ_{i,m} = I_m(x_i; θ),    x̃_{i,m} = x_i ⊕ Δ_{i,m},    I_0(x_i; θ) = ∅.        (1)
```

Here, m = 0 denotes the identity intervention, or OPT0, whose patch is empty. Each Δ_{i,m} records the fields modified by the intervention along with its provenance, dependencies, and resource use. The eligible action set ℰ(x_i) contains methods whose capability requirements are satisfied by state x_i, with OPT0 always included. Interventions may modify only the observable state and cannot directly mutate the protected snapshot z_i. Let π_{θ,m} denote the downstream policy associated with method m under comparison profile θ. For each method–reference pair, both arms independently restore the same protected snapshot, denoted by z_i within that pair. The intervention arm receives x̃_{i,m} and produces τ_{i,m} = π_{θ,m}(x̃_{i,m}, z_i); the unchanged-input arm receives x_i and uses the ReAct policy π_{θ,0} to produce τ_{i,0}. When initial environments differ across methods, the snapshot and reference are indexed within each pair. We instantiate the unchanged-input action, OPT0, with ReAct [49]: its tool-feedback loop provides an executable reference without an input-optimization stage. We use OPT0 for this reference below. For instance, InfoCQR inspects the request and dialogue history and returns a request-field patch, after which the downstream agent runs from the restored snapshot and the native scorer grades the resulting trajectory.

Let Y^O_{i,m} denote the official task score. We set G_{i,m} = 1 if an accepted score is available, the method reports no algorithmic failure, and the recorded checks detect no leakage of privileged information; otherwise, G_{i,m} = 0. Documented failed runs without an accepted score are included in aggregate scores as zeros. We term Y^T_{i,m} the Valid score and define it alongside the paired system difference δ_m as

```
Y^T_{i,m} = Y^O_{i,m} G_{i,m},    δ_m = 𝔼[ Y^T_{i,m} − Y^T_{i,0} | m ∈ ℰ(x_i) ].        (2)
```

As an example, a failed rewrite can return the original request and still yield a successful tool action. Official scoring awards credit for that action, while G_{i,m} = 0 zeros out the Valid score owing to incomplete intervention execution. In the paired analysis, the difference δ_m averages valid-score gains or losses over paired states where m ∈ ℰ(x_i), comparing the intervention pipeline with OPT0 across their respective downstream policies and resource profiles. Every paired execution further records the official score, execution flags, latency, token counts, model and tool calls, and estimated cost, following the scoring and resource rules in Section IV-B.

### III-B Taxonomy of Input Interventions

We introduce an operational taxonomy that classifies each method by its primary semantic operation on the agent-visible state and the capabilities it requires. This distinguishes interventions that modify similar state fields but serve different roles. Hybrid methods may keep secondary mechanism tags, while their primary family determines the typed patch, eligibility conditions, and method-specific input-demand criterion. OPT0 remains a benchmark action rather than an intervention family. We represent the agent-visible state as x = (q, h, c, 𝒯, 𝒦, b), denoting the current request, interaction history, visible context, available tools, permitted knowledge sources, and remaining budget, respectively. For each family F, g_F denotes its transformation operator. We use x[s ← v] to replace field s with v, and ⊕ for typed append or composition. The five intervention families are formalized as follows:

```
Reformulate:  q′ = g_R(q, h),                 x^R = x[q ← q′];                        (3)
Decompose:    p = g_D(q, h, 𝒯),               x^D = x[c ← c ⊕ p];                     (4)
Acquire:      r = g_A(q, h, 𝒦),               x^A = x[c ← c ⊕ r];                     (5)
Clarify:      (u, a) = g_C(q, h),             x^C = x[h ← h ⊕ (u, a)];                (6)
Curate:       c′ = g_U(c; q, h),              x^U = x[c ← c′].                        (7)
```

Above, q′, p, r, (u, a), and c′ denote the reformulated request, task structure, acquired evidence, clarification exchange, and curated context, respectively. Reformulation targets the request. Decomposition primarily adds task structure, whereas acquisition primarily augments evidence from declared knowledge sources. Clarification may add an interaction turn, and curation may remove, compress, or reorder context. These boundaries determine intervention eligibility in each benchmark state, with Table I listing the inventory and Supplement EC.A detailing the interfaces.

### III-C System and Evaluation Protocol

Fig. 2 summarizes the implementation. The toolkit provides typed interfaces for methods, datasets, model backends, retrievers, metrics, and selectors. Adapters convert the shared task state into each method’s input format and return patches for the specified state fields. Models, retrievers, and other dependencies are configured separately from method implementations, allowing them to be held fixed in controlled comparisons.

Interchangeable dependencies. AgentInputLab separates intervention logic from replaceable execution dependencies. Its language-model interface supports local Transformers inference [50], vLLM serving [51], other OpenAI-compatible servers, and native provider APIs through a shared request and response schema, so compatible backends can be selected through configuration. Retrieval-dependent methods use explicit embedding, sparse and dense retrieval, reranking, and vector-search interfaces, with matched profiles for BM25 [52], BGE [53], E5 [54], and Qwen3-Embedding [55]. Controlled comparisons fix the corpus, chunking, index, retriever, reranker, top-k, and reader. Benchmark adapters separately declare available tools, permissions, reset operations, knowledge snapshots, and scorers, ensuring that methods request only supported capabilities in Section IV-B. Optional upstream repositories run in fixed worker or Docker environments [56]. Each execution records model, data, retriever, prompt, budget, and code identities alongside token and call usage, latency, memory, failures, and the resulting patch. Fixed run records and hash-linked logs then connect every run to its tables, figures, and leaderboard entries, supporting one-command execution and verification of paired comparisons. For usability, the installable Python package connects dependency setup, configuration, execution, and native scoring for supported combinations, while a web interface exposes run controls and preflight checks catch missing inputs or unsupported setups before execution begins.

Fairness by design. Three evaluation profiles serve distinct purposes in our framework. The native profile retains each method’s released dependencies for upstream-conformance checks. The controlled profile standardizes the dependency stack for matched cross-method comparisons. The factorial profile varies a single dependency while keeping the remaining ones fixed to isolate its sensitivity.

Experiment-specific profile choices appear in Section IV-B, and Supplement EC.A formalizes the execution boundary along with the settings fixed inside controlled comparison blocks. Component-level verification across Q4 and O20 on all three arenas is summarized in Table XI, covering executed rewrites, planning triggers, document selection, clarification transitions, and frozen skill content, with detailed traces and fixed-task repeats in Supplement EC.C. Fig. 12 in Supplement EC.A connects the capability interfaces to our comparison blocks, each binding a task checkpoint, visible state, model configuration, intervention, resource budget, and scorer.

### III-D Dataset and Evaluation Interfaces

AgentInputLab uses dataset plugins to normalize static examples and restorable interactive episodes into a shared task contract, exposing visible fields, capabilities, provenance, and official scorers without altering method adapters. Table VI in Supplement EC.A summarizes the supported interfaces across interactive agents, retrieval, multi-hop and long-document QA, and summarization, distinguishing the seven evaluated settings from other registered benchmarks. Task selection balances computational cost against comparable support across the interventions under study. Our primary study focuses on STATE-Bench [22], ToolSandbox [20], and ToolTalk [23], where prespecified instances support all five intervention families. Cross-family comparisons are restricted to these common-support instances, with eligibility and execution status logged explicitly. By contrast, the remaining interfaces support subsets of the intervention families and serve separate task-specific evaluations, including the retrieval, document question answering, and summarization studies reported in Supplement EC.E.

Evaluation combines official task metrics, where applicable [57, 58, 59, 60, 61, 62], with automated process checks. We report the official task score Y^{O} and the Valid score Y^{T}. Exact matching of entities, numbers, and constraint spans measures lexical retention of protected text. The process checks also record algorithm failure types, adapter stops, and leakage-check results. Additional measurements include runtime failures, resource usage, latency, memory use, and estimated cost. Metric plugins define how to aggregate results, handle missing values, and record the source of each result. Interface details are summarized in Supplement EC.A.

## IV Experiments

In our empirical experiments, we compare aggregate pipeline scores, use paired runs to examine task-level gains and losses, and evaluate conditional routing.

### IV-A Research Questions and Study Logic

Our empirical study investigates five research questions: RQ1 How do the 23 evaluated methods compare within each arena–backbone setting under the declared execution profiles? RQ2 Starting from the same task state, when does a pipeline improve over OPT0, and does it yield larger gains when an input exhibits its targeted need (Matched) rather than on other inputs (Off-target)? RQ3 How do task scores change when a method plans more steps, retrieves more evidence, or compresses more aggressively, and how do token and call budgets shape these outcomes? RQ4 How do method rankings vary across backbones and arenas, and how sensitive are outcomes to retrieval and resource configurations? RQ5 Does selecting a pipeline from the input outperform random selection at the same intervention rate, and which pre-action signals guide that choice across arenas and backbones?

These questions follow a progressive study logic: RQ1 establishes setting-specific pipeline performance, while RQ2 uses restored-state pairs to uncover task-level gains and losses masked by aggregate averages. RQ3 and RQ4 then examine how intervention intensity and execution dependencies alter those comparisons. Building on these findings, RQ5 tests whether pre-action input signals support conditional selection beyond random baselines under matched intervention rates.

### IV-B Experimental Setup

Datasets, backbones, and deployment. We evaluate 23 intervention pipelines on STATE-Bench’s enterprise workflows alongside the stateful conversational tool-use tasks in ToolSandbox and ToolTalk in Table III. Four additional static benchmarks assess methods compatible with their retrieval, document-QA, or summarization interfaces, as detailed in Supplement EC.E.

AgentInputLab supports local Transformers inference [50], vLLM [51] and other OpenAI-compatible servers, as well as native provider APIs. Our experiments span four locally served backbones across a parameter-scale gradient: Qwen3-4B [63] (Q4), Gemma4-12B (G12), GPT-OSS-20B (O20; MXFP4), and Qwen3.8-27B (Q27; FP8), supplemented in the main table by DeepSeek-V4.1-flash (version 10-17; DS). This yields 23 × 3 × 5 = 345 method–arena–model configurations and 15 reference entries, executed with prespecified seed 17 and deterministic decoding where supported. Following the STATE-Bench task inventory [22], we use 450 task groups, assigning 100 to selector fitting, 50 to calibration, and 300 to primary evaluation, while ToolSandbox and ToolTalk contribute 129 and 78 evaluation groups, respectively. Whereas Table III reports a standard OPT0 reference per arena–backbone setting, the paired analysis in Section IV-C2 and the fixed-task repeats in Supplement EC.C restore OPT0 to each method’s exact starting state and average within-pair score differences. Model revisions, prompts, tokenizer and chat-template hashes, reasoning settings, dependencies, hardware, and resource budgets are recorded in experiment manifests. Across all three arenas, main-table and rank analyses cover all five backbones, paired and routing analyses evaluate five family representatives on Q4 and O20, and the intensity study evaluates a separate five-method set with adjustable parameters listed in Table VIII of Supplement EC.A.

Fair comparison and inference. Our local inference resources included eight NVIDIA L20 GPUs, while the hosted backbone used its provider API. Intervention profiles use a standard budget of up to 4,096 tokens and eight calls. In paired comparisons, the intervention and OPT0 runs share the same starting state, backbone, seed, tools, and scorer. Each pipeline runs under its declared resource profile. Supplement EC.A provides the full execution and accounting details.

Official captures the task outcome, allowing a successful fallback to earn credit even when an intervention fails. Valid, written as 100

100Y^{T}, preserves that credit only when the intervention finishes and recorded checks confirm no use of privileged information, following Equation 2. A graded downstream truncation retains its native score under the same rule. Aggregate scores map to a 0–100 scale while preserving each arena’s native criterion, including ToolSandbox’s continuous score, with all method comparisons performed within each arena. Confirmed failed runs without an accepted native score are assigned zero credit when computing aggregates over all planned runs, rather than being excluded from the denominator. Unless noted otherwise, interactive-arena gains, rankings, and routing targets rely on Valid. In the paired analysis, we evaluate one eligible pipeline per family across five operations on restorable task states: InfoCQR rewrites requests, Plan-and-Solve organizes steps, Q-RAG retrieves evidence, Ask or Assume? seeks clarification, and SkillOpt provides skill context. Running OPT0 from each pipeline’s initial state produces 2,535 paired comparisons over 507 task groups per backbone on Q4 and O20. Fig. 5 partitions these eligible inputs by pre-action need into Matched cases, where the input shows the targeted need such as missing user information for Ask or Assume?, and Off-target cases for remaining eligible inputs. The same criteria hold across backbones, and subgroup gains average equally across all three arenas. Pointwise 95% intervals in Fig. 1(b) and Fig. 5 use 2,000 task-group bootstrap draws. Routing and feature-ablation intervals in Fig. 9, and benchmark-heldout intervals in Fig. 11, use 5,000 draws conditional on the fitted policies. Aggregate scores are reported for the intensity analysis, while Supplement EC.A details the grouping and resampling procedures.

Selector policy and validation. Selector analyses rely on Valid scores, the five family representatives, and disjoint task-group splits, while the benchmark-heldout study refits the same policies and feature representation as detailed in Section IV-D. Routing uses task-group outcome tables constructed from the paired-analysis runs, separately from the main-table cohort, with OPT0 aggregation defined in Supplement EC.B. In ToolSandbox, selection is evaluated offline over recorded pipeline outcomes from method-specific restored environments grouped by task identity. Fig. 9 compares Threshold rule, Direct ridge, Ridge T, Logistic T, GBDT T, KNN, and Guardrail. These models pair standard linear, logistic, nearest-neighbor, and tree-based learners [64, 65] with per-action outcome modeling under the T-learner framework [66], alongside Threshold rule and Guardrail as rule-based and cost-aware baselines. Before execution, each policy chooses among the five representative pipelines and OPT0 from 14 observable channels organized into seven blocks: request length, request form, constraint anchors, entity and numeric anchors, ambiguity signals, planning signals, and evidence demand, documented in Table IX of Supplement EC.B. These pre-action counts and lexical proxies strictly omit model and arena identities, gold answers, future states, and outcome signals.

In Fig. 9, policies are trained on 100 STATE-Bench development groups, calibrated on 50 held-out groups, and evaluated across all three arenas, with ToolSandbox and ToolTalk used strictly for evaluation. Separate splits for the benchmark-heldout study appear in Table V. Three reference policies contextualize routing performance: Random-five selects OPT0 at the fitted policy’s rate and distributes the remaining probability uniformly across the five methods, a fixed-action reference applies a single development-selected action to every test task, and the Oracle picks the highest-scoring recorded action on each task. Feature ablations drop an entire feature block before refitting and recalibrating the same learner, and Supplement EC.B specifies normalization, controls, and the paired bootstrap procedure.

### IV-C Main Results

We report results for the five research questions in sequence.

**TABLE III: Each cell shows smaller gray Official scores above larger black Valid scores. Amber intensity indicates the gap. Model abbreviations follow Section IV-B.** (每格为 Official / Valid)

*Table III — STATE-Bench（每格为 Official / Valid）*

| Family | Method | Q4 | G12 | O20 | Q27 | DS |
|---|---|---|---|---|---|---|
| B | OPT0 [49] | 4.0 / 4.0 | 11.0 / 11.0 | 7.3 / 7.3 | 12.3 / 12.3 | 13.0 / 13.0 |
| R | InfoCQR [24] | 12.0 / 12.0 | 29.0 / 29.0 | 22.0 / 21.3 | 30.7 / 30.7 | 38.7 / 38.7 |
| R | Query2doc [11] | 14.3 / 14.3 | 26.0 / 26.0 | 22.7 / 22.7 | 29.0 / 29.0 | 39.3 / 39.3 |
| R | RRR [12] | 13.0 / 12.7 | 25.3 / 25.3 | 20.7 / 19.7 | 30.3 / 30.3 | 37.3 / 36.0 |
| R | ReFormeR [25] | 10.3 / 10.3 | 20.3 / 20.3 | 15.3 / 8.0 | 25.0 / 25.0 | 30.0 / 30.0 |
| D | Plan-and-Solve [26] | 13.0 / 13.0 | 32.7 / 32.7 | 23.3 / 23.3 | 30.3 / 30.3 | 43.0 / 43.0 |
| D | Decomp [13] | 10.7 / 5.3 | 14.7 / 13.3 | 18.7 / 10.7 | 12.3 / 10.3 | 27.0 / 27.0 |
| D | Self-Ask [27] | 10.3 / 10.0 | 14.7 / 14.7 | 16.3 / 4.3 | 25.0 / 25.0 | 14.7 / 14.7 |
| D | LLMCompiler [14] | 13.0 / 13.0 | 28.3 / 28.3 | 17.3 / 1.3 | 29.3 / 28.7 | 38.7 / 38.7 |
| D | Plan-and-Budget [28] | 12.3 / 12.3 | 19.7 / 19.7 | 12.3 / 11.0 | 25.0 / 25.0 | 33.0 / 33.0 |
| A | Q-RAG [30] | 13.7 / 13.7 | 35.0 / 35.0 | 26.0 / 26.0 | 35.3 / 35.3 | 49.7 / 49.7 |
| A | IRCoT [16] | 14.3 / 14.3 | 14.7 / 14.7 | 18.3 / 11.0 | 15.7 / 15.7 | 22.0 / 22.0 |
| A | Adaptive-RAG [15] | 15.0 / 15.0 | 30.0 / 30.0 | 27.0 / 25.7 | 33.0 / 33.0 | 44.3 / 44.3 |
| A | R2AG [29] | 13.7 / 10.7 | 27.3 / 21.3 | 22.0 / 17.3 | 31.3 / 26.0 | 47.0 / 41.7 |
| C | Ask or Assume? [17] | 14.7 / 4.0 | 29.7 / 29.7 | 17.3 / 13.7 | 29.3 / 17.7 | 40.7 / 40.3 |
| C | UDCS [32] | 13.7 / 13.7 | 30.0 / 30.0 | 21.0 / 10.7 | 30.3 / 7.0 | 42.7 / 42.0 |
| C | ATD [31] | 11.7 / 11.7 | 7.7 / 7.7 | 2.7 / 2.7 | 31.0 / 31.0 | 36.7 / 36.7 |
| U | SkillOpt [37] | 12.7 / 12.7 | 32.0 / 32.0 | 23.3 / 23.3 | 32.7 / 32.7 | 47.3 / 47.3 |
| U | LongLLMLingua [9] | 12.3 / 12.3 | 32.0 / 32.0 | 21.3 / 21.3 | 32.7 / 32.7 | 45.7 / 45.7 |
| U | LLMLingua-2 [33] | 12.3 / 12.3 | 35.0 / 35.0 | 23.7 / 23.7 | 33.3 / 33.3 | 40.0 / 40.0 |
| U | RECOMP [10] | 11.7 / 11.7 | 31.7 / 31.7 | 23.0 / 23.0 | 28.0 / 28.0 | 41.7 / 41.7 |
| U | ACON [34] | 14.3 / 14.3 | 27.7 / 27.7 | 20.7 / 20.7 | 28.3 / 28.3 | 41.0 / 41.0 |
| U | ACE [35] | 13.0 / 13.0 | 32.7 / 32.7 | 25.0 / 25.0 | 32.7 / 32.7 | 43.7 / 43.7 |
| U | MCE [36] | 13.0 / 13.0 | 33.3 / 33.3 | 22.0 / 22.0 | 33.3 / 33.3 | 47.0 / 47.0 |

*Table III — ToolSandbox（每格为 Official / Valid）*

| Family | Method | Q4 | G12 | O20 | Q27 | DS |
|---|---|---|---|---|---|---|
| B | OPT0 [49] | 22.4 / 22.4 | 25.9 / 25.9 | 19.7 / 19.7 | 22.1 / 22.1 | 63.1 / 63.1 |
| R | InfoCQR [24] | 21.5 / 21.5 | 26.2 / 26.2 | 14.9 / 14.5 | 25.9 / 25.9 | 70.7 / 70.7 |
| R | Query2doc [11] | 20.7 / 20.7 | 27.6 / 27.6 | 14.2 / 14.2 | 26.1 / 26.1 | 74.5 / 74.5 |
| R | RRR [12] | 19.2 / 19.2 | 24.8 / 24.8 | 22.1 / 18.0 | 23.6 / 23.6 | 66.1 / 66.1 |
| R | ReFormeR [25] | 20.7 / 18.2 | 27.4 / 27.4 | 23.4 / 14.4 | 25.1 / 25.1 | 72.7 / 72.7 |
| D | Plan-and-Solve [26] | 20.7 / 20.7 | 24.1 / 24.1 | 12.0 / 12.0 | 23.2 / 23.2 | 74.6 / 74.6 |
| D | Decomp [13] | 20.7 / 14.2 | 24.7 / 7.4 | 24.9 / 12.4 | 24.3 / 15.7 | 69.2 / 67.3 |
| D | Self-Ask [27] | 19.2 / 19.2 | 25.1 / 16.2 | 13.1 / 8.5 | 23.9 / 23.9 | 64.8 / 64.8 |
| D | LLMCompiler [14] | 16.1 / 15.6 | 25.5 / 20.8 | 23.7 / 3.1 | 22.3 / 20.7 | 72.4 / 69.3 |
| D | Plan-and-Budget [28] | 19.2 / 17.6 | 24.6 / 24.6 | 13.6 / 13.4 | 24.7 / 24.7 | 73.6 / 73.6 |
| A | Q-RAG [30] | 17.6 / 17.6 | 23.1 / 23.1 | 8.9 / 8.9 | 22.1 / 22.1 | 69.9 / 69.9 |
| A | IRCoT [16] | 19.2 / 19.2 | 22.8 / 12.2 | 23.5 / 6.2 | 23.5 / 23.5 | 58.7 / 58.7 |
| A | Adaptive-RAG [15] | 18.4 / 18.4 | 22.8 / 21.2 | 13.4 / 10.9 | 21.8 / 21.8 | 66.9 / 66.9 |
| A | R2AG [29] | 18.4 / 18.4 | 22.1 / 18.8 | 11.3 / 11.3 | 23.3 / 23.3 | 66.6 / 66.6 |
| C | Ask or Assume? [17] | 22.6 / 17.1 | 26.0 / 26.0 | 13.5 / 13.5 | 24.5 / 11.0 | 75.9 / 74.5 |
| C | UDCS [32] | 24.6 / 24.6 | 27.0 / 27.0 | 11.6 / 9.8 | 25.2 / 6.2 | 74.5 / 72.4 |
| C | ATD [31] | 25.9 / 25.9 | 7.7 / 7.7 | 11.2 / 11.2 | 20.4 / 20.4 | 69.8 / 69.8 |
| U | SkillOpt [37] | 20.0 / 20.0 | 26.0 / 26.0 | 13.3 / 13.3 | 25.1 / 25.1 | 77.6 / 77.6 |
| U | LongLLMLingua [9] | 20.7 / 20.7 | 25.3 / 25.3 | 10.6 / 10.6 | 24.5 / 24.5 | 73.0 / 73.0 |
| U | LLMLingua-2 [33] | 21.5 / 21.5 | 26.5 / 26.5 | 12.0 / 12.0 | 25.1 / 25.1 | 72.9 / 72.9 |
| U | RECOMP [10] | 20.7 / 20.7 | 26.3 / 26.3 | 23.0 / 23.0 | 24.7 / 24.7 | 74.0 / 74.0 |
| U | ACON [34] | 20.7 / 20.7 | 26.9 / 26.9 | 14.1 / 13.5 | 24.6 / 24.6 | 77.7 / 77.7 |
| U | ACE [35] | 19.2 / 19.2 | 26.2 / 26.2 | 13.4 / 13.4 | 23.6 / 23.6 | 74.3 / 74.3 |
| U | MCE [36] | 21.5 / 21.5 | 26.3 / 26.3 | 14.0 / 14.0 | 25.0 / 25.0 | 74.6 / 74.6 |

*Table III — ToolTalk（每格为 Official / Valid）*

| Family | Method | Q4 | G12 | O20 | Q27 | DS |
|---|---|---|---|---|---|---|
| B | OPT0 [49] | 28.2 / 28.2 | 37.2 / 37.2 | 38.5 / 38.5 | 39.7 / 39.7 | 42.3 / 42.3 |
| R | InfoCQR [24] | 28.2 / 28.2 | 52.6 / 52.6 | 50.0 / 48.7 | 46.2 / 46.2 | 56.4 / 56.4 |
| R | Query2doc [11] | 23.1 / 23.1 | 52.6 / 52.6 | 50.0 / 50.0 | 56.4 / 56.4 | 60.3 / 60.3 |
| R | RRR [12] | 24.4 / 24.4 | 37.2 / 37.2 | 35.9 / 26.9 | 37.2 / 37.2 | 34.6 / 34.6 |
| R | ReFormeR [25] | 26.9 / 26.9 | 50.0 / 50.0 | 38.5 / 23.1 | 48.7 / 48.7 | 55.1 / 55.1 |
| D | Plan-and-Solve [26] | 33.3 / 33.3 | 57.7 / 57.7 | 44.9 / 44.9 | 60.3 / 60.3 | 66.7 / 66.7 |
| D | Decomp [13] | 30.8 / 15.4 | 43.6 / 17.9 | 42.3 / 6.4 | 37.2 / 20.5 | 47.4 / 47.4 |
| D | Self-Ask [27] | 20.5 / 20.5 | 34.6 / 34.6 | 34.6 / 19.2 | 52.6 / 52.6 | 38.5 / 38.5 |
| D | LLMCompiler [14] | 28.2 / 21.8 | 52.6 / 52.6 | 48.7 / 21.8 | 47.4 / 42.3 | 53.8 / 53.8 |
| D | Plan-and-Budget [28] | 30.8 / 30.8 | 51.3 / 51.3 | 38.5 / 37.2 | 50.0 / 50.0 | 50.0 / 50.0 |
| A | Q-RAG [30] | 30.8 / 30.8 | 59.0 / 59.0 | 51.3 / 51.3 | 48.7 / 48.7 | 65.4 / 65.4 |
| A | IRCoT [16] | 24.4 / 24.4 | 38.5 / 38.5 | 38.5 / 24.4 | 38.5 / 38.5 | 44.9 / 44.9 |
| A | Adaptive-RAG [15] | 26.9 / 26.9 | 56.4 / 56.4 | 48.7 / 48.7 | 53.8 / 53.8 | 62.8 / 62.8 |
| A | R2AG [29] | 35.9 / 35.9 | 59.0 / 57.7 | 47.4 / 47.4 | 55.1 / 55.1 | 62.8 / 62.8 |
| C | Ask or Assume? [17] | 29.5 / 25.6 | 48.7 / 46.2 | 34.6 / 34.6 | 57.7 / 42.3 | 53.8 / 53.8 |
| C | UDCS [32] | 19.2 / 19.2 | 60.3 / 60.3 | 41.0 / 39.7 | 57.7 / 30.8 | 56.4 / 56.4 |
| C | ATD [31] | 12.8 / 12.8 | 1.3 / 1.3 | 6.4 / 6.4 | 12.8 / 12.8 | 17.9 / 17.9 |
| U | SkillOpt [37] | 30.8 / 30.8 | 59.0 / 59.0 | 50.0 / 50.0 | 60.3 / 60.3 | 70.5 / 70.5 |
| U | LongLLMLingua [9] | 26.9 / 26.9 | 61.5 / 61.5 | 46.2 / 46.2 | 50.0 / 50.0 | 60.3 / 60.3 |
| U | LLMLingua-2 [33] | 30.8 / 30.8 | 60.3 / 60.3 | 47.4 / 47.4 | 56.4 / 56.4 | 61.5 / 61.5 |
| U | RECOMP [10] | 29.5 / 29.5 | 55.1 / 55.1 | 46.2 / 46.2 | 52.6 / 52.6 | 61.5 / 61.5 |
| U | ACON [34] | 28.2 / 28.2 | 61.5 / 61.5 | 50.0 / 35.9 | 57.7 / 57.7 | 57.7 / 57.7 |
| U | ACE [35] | 32.1 / 32.1 | 60.3 / 60.3 | 50.0 / 50.0 | 61.5 / 61.5 | 70.5 / 70.5 |
| U | MCE [36] | 30.8 / 30.8 | 56.4 / 56.4 | 47.4 / 47.4 | 60.3 / 60.3 | 64.1 / 64.1 |

### IV-C1 RQ1: Method rankings depend on the arena and backbone

This evaluation tests whether a method chosen in one setting stays effective when the task environment or backbone changes. In Table III, acquisition shows a recurring advantage on STATE-Bench, leading or tying across every backbone, while conversational tool-use arenas exhibit a wider set of leading families. DeepSeek-V4.1-flash highlights this shift: Q-RAG leads on STATE-Bench, ACON leads on ToolSandbox, and ACE and SkillOpt tie on ToolTalk, with its OPT0 also far surpassing local-model baselines on ToolSandbox. While the hosted DS backbone reaches higher peak scores in every arena, changing leaders confirm that pipeline choice depends heavily on the task.

Reading these rankings also calls for distinguishing task outcome from intervention completion. For ToolTalk under O20, Decomp reaches 42.3 Official but only 6.4 Valid because a downstream agent can still fulfill the task after decomposition reports failure, leaving task credit in Official that Valid strips away. Deleting a meeting successfully, for instance, can still earn task credit despite an earlier decomposition failure, whereas Q-RAG achieves 51.3 on both metrics. Table IV compares Official and Valid on the same natively scored tasks for each method, with equal weight across methods. The largest average gap occurs on O20–ToolTalk. On O20–ToolSandbox, 21 methods score above the standard OPT0 reference on their shared scored-task subsets under Official, compared with 13 under Valid. These comparisons isolate the effect of the scoring rule on observed outcomes; Table III reports performance over all planned tasks. Supplement EC.D examines the corresponding full-task rankings.

**TABLE IV: Official and Valid scores on the same natively scored tasks for each method, averaged equally over the 23 methods. The final column counts methods outperforming OPT0 on their shared scored-task subsets. S, X, and T denote STATE-Bench, ToolSandbox, and ToolTalk.**

| Model | Arena | Official | Valid | Above OPT0, O / V (of 23) |
|---|---|---|---|---|
| Q4 | S | 12.88 | 12.03 | 23 / 22 |
| Q4 | X | 20.63 | 19.91 | 3 / 2 |
| Q4 | T | 27.61 | 26.49 | 11 / 9 |
| G12 | S | 27.32 | 27.00 | 23 / 23 |
| G12 | X | 25.48 | 23.46 | 11 / 11 |
| G12 | T | 51.14 | 49.86 | 20 / 19 |
| O20 | S | 20.95 | 17.66 | 23 / 21 |
| O20 | X | 22.26 | 18.64 | 21 / 13 |
| O20 | T | 43.66 | 37.76 | 16 / 13 |
| Q27 | S | 28.95 | 27.08 | 22 / 21 |
| Q27 | X | 24.20 | 22.34 | 22 / 18 |
| Q27 | T | 50.58 | 47.79 | 19 / 18 |
| DS | S | 38.77 | 38.44 | 23 / 23 |
| DS | X | 71.65 | 71.28 | 22 / 22 |
| DS | T | 55.35 | 55.35 | 20 / 20 |

Task dependence extends beyond the interactive arenas as well. Under DeepSeek-V4.1-flash in Table XV of Supplement EC.E, Query2doc leads on BRIGHT Earth Science, FiQA-dev, and MultiFieldQA-en, whereas RRR achieves the highest observed ROUGE-L on QMSum. Plan-and-Budget’s point scores sit above OPT0 on BRIGHT and document-QA benchmarks but below it on FiQA and QMSum. The choice of input preparation therefore depends on the task, output requirements, and system configuration.

Higher       Equal       Lower

(a) STATE-Bench.

(b) ToolSandbox.

(c) ToolTalk.

*Fig. 3: Task-level gains and losses relative to OPT0. Blue, gray, and gold denote higher, equal, and lower Valid scores relative to the paired OPT0 run from the same initial state. Bars retain failed tasks; labels are percentages computed before rounding. Q4 and O20 are shown separately.*

### IV-C2 RQ2: Benefits depend on the observed input and support set

Task-level differences show whether an average gain is broadly shared or combines benefits on some inputs with harm on others. Fig. 3 shows broad improvements for the five representatives on STATE-Bench alongside a very different balance on ToolSandbox. On Q4, paired mean differences keep all five pipelines below their OPT0 references on ToolSandbox while remaining nonnegative on STATE-Bench. This reversal matters more than a minor rank shift: a pipeline that helps a workflow can still disrupt a stateful conversational task. Fixed-task repeats over a prespecified 30-task subset per setting in Table XII of Supplement EC.C separate recurring task dependence from execution-sensitive differences. On Q4, InfoCQR and Q-RAG raise STATE-Bench scores and lower ToolTalk point scores across all three runs under both metrics, whereas their gains on ToolSandbox change sign. Across all three runs on O20, all five methods also improve STATE-Bench scores. These consistent directions support task-specific configuration choices, while sign-changing results point to settings where repeated runs are needed to identify a reliable operating point.

*Fig. 4: One rewriter, opposite outcomes. Two InfoCQR cases on ToolTalk with Q4, each paired with OPT0 from the same restored checkpoint under the declared pipeline profiles. Requests are paraphrased, Official and Valid scores lie on a 0 to 1 scale, and both score differences recur across all three executions of these tasks.*

A zero average gain can mask opposing effects across individual tasks. Across the full Q4 ToolTalk set, InfoCQR raises 8 of 78 Valid scores, lowers 8, and leaves 62 unchanged, as illustrated in Fig. 4. In the reminder case, preserving both payment reminders and the Friday reference lifts native action recall from 0.50 to 1.00, where action recall tracks required-action coverage and partial completion receives no native task-success credit. In the meeting case, keeping the supplied ID while turning a deletion request into a confirmation question passes the lexical contract check yet drops action recall from 1.00 to 0.00. This failure shows that rewrite checks must verify both the requested action and its referenced entities. Across the 5,070 paired method-task comparisons for the five representatives over Q4 and O20 and all three arenas, Valid scores increase in 557 cases, or 11.0%, decrease in 310 cases, or 6.1%, and remain unchanged in 4,203 cases, or 82.9%. These Valid-score losses include both lower task scores after completed interventions and failures to complete the intervention. Paired task scores and execution records help distinguish the two.

(a) Q4.

(b) O20.

*Fig. 5: Input-demand gain stratification relative to OPT0. Bars show the equal-weight mean of arena-specific Matched and Off-target Y^{T} gains (pp) across STATE-Bench, ToolSandbox, and ToolTalk. Error bars indicate 95% task-cluster bootstrap intervals.*

While Fig. 3 tracks how frequently scores change, Fig. 5 compares average gain magnitudes across input-demand groups using equal arena weights. Magnitude is essential alongside frequency because ToolSandbox uses a continuous score. Both InfoCQR and Ask or Assume? attain higher Matched-group mean gains across both backbones, and Ask or Assume? shows Matched-minus-Off-target gaps of 14.5 pp on Q4 and 8.4 pp on O20. Under Q4, Plan-and-Solve is nearly even across groups with 4.5 pp versus 4.7 pp, whereas SkillOpt achieves larger gains on Off-target inputs with 4.7 pp versus 0.4 pp. Demand alignment is informative for some interventions but does not consistently order gains across methods and backbones. These patterns favor method-specific use of demand signals rather than treating a nominal demand as sufficient reason to intervene. Execution traces also help explain why an apparent demand may not translate into a task gain: in ToolTalk, asking a clarification question can terminate the evaluated turn before a tool call. Supplement EC.C provides the component checks.

(a) Qwen3-4B (Q4).

(b) GPT-OSS-20B (O20).

*Fig. 6: Method-intensity responses for Q4 and O20. Cells show Valid scores; colors show change from Low. Bold marks the best level, including ties. Levels are method-specific configurations under a fixed total budget.*

### IV-C3 RQ3: Intensity effects are method- and arena-dependent

This experiment tests whether applying a stronger intervention reliably raises its utility, which shapes how a method is configured after selection. In Fig. 6, responses can move in opposite directions even within the same arena under fixed total budgets. On STATE-Bench, IRCoT scores drop from 15.3 to 14.0 to 10.3 under Q4 and from 24.3 to 15.0 to 10.7 under O20, whereas O20 UDCS rises from 1.0 to 8.3 to 11.7. Useful operating points also shift across arenas. O20 Decomp peaks at Moderate on STATE-Bench and ToolSandbox with 11.3 and 13.1 points, while peaking at High on ToolTalk with 10.3 points. Query2doc likewise favors an intermediate setting: its O20 STATE-Bench score peaks at Moderate, and the same Moderate peak appears on ToolTalk for both backbones. By contrast, O20 UDCS improves across all three intensity levels on ToolTalk. These patterns support method- and arena-specific calibration rather than a single aggressive default.

The intensity levels correspond to the configurations in Table VIII of Supplement EC.A, and where both retrieval depth and step count vary, the comparison reflects their joint setting rather than either parameter in isolation. Fig. 7 addresses the separate question of resource availability by varying token and call limits while keeping method-specific settings intact.

*Fig. 7: Resource-budget responses for Q4 and O20. Cells show average Valid scores (100 Y^T) over all planned groups, including failures, under the respective 0.5×, 1×, and 2× profiles. Method-intensity settings remain fixed.*

*Fig. 8: Ranking agreement across five backbones. Spearman correlations over the 23 methods, excluding OPT0, use unrounded Valid scores and average ranks for ties. (a) Backbone pairs within each arena. (b) Arena pairs within each backbone.*

(a) Cross-backbone rank agreement.

(b) Cross-arena rank agreement.

### IV-C4 RQ4: Method rankings depend on deployment conditions

Sensitivity analyses test whether a ranking can guide deployment beyond the configuration in which it was measured. Fig. 8 shows that neither backbone nor arena changes preserve rankings uniformly. Across backbones within an arena, Spearman’s ρ ranges from 0.15 to 0.84, with Q4 and O20 agreeing more closely on ToolTalk than on ToolSandbox. Across arenas within a backbone, correlations range from 0.02 to 0.87, where Q4’s near-zero ToolSandbox and ToolTalk agreement contrasts with O20’s strong STATE-Bench and ToolTalk agreement. Rankings can therefore transfer across some settings while shifting markedly across others, so pipeline selection should be checked for the target arena and backbone pair. This pattern persists under Official scoring. Table XIII of Supplement EC.D ranks all 23 interventions using the same main-table denominators: the top-scoring set matches Valid in 13 of 15 settings, while correlations still range from −0.31 to 0.86. The two leader shifts occur on O20 and are detailed in Supplement EC.D. Furthermore, on the shared scored-task subsets in Table IV, 87 of the 115 cross-arena reversals observed under either metric recur under both. Here, a reversal means that the score difference from the standard OPT0 reference changes sign across two arenas for the same backbone, using the scored-task subsets in Table IV. Score gaps like those in Table IV alter specific intervention choices, yet the broader task dependence also appears in native task scores.

The BRIGHT Earth Science comparison in Table XIV of Supplement EC.D and the resource-budget study in Fig. 7 show how execution choices change the size of a benefit. Query2doc increases nDCG@10 across all eight settings for each model, with paired changes from 0.047 to 0.156 for Q4 and from 0.057 to 0.269 for O20. RRR gains from larger budgets across all three arenas, with its O20 score rising from 3.0 to 33.3 on STATE-Bench while gains taper between the standard and larger budgets on ToolSandbox and ToolTalk. These findings place retriever choice, retrieval depth, and resource limits within the deployment decision, as benefit size varies with the execution setting even when its direction holds.

*Fig. 9: Routing gains and feature contributions for Q4 and O20. (a) Valid-score gain over Random-five at the same intervention rate. (b) Each bar compares Direct ridge using all seven feature blocks with the same policy refitted and recalibrated without the indicated block. Positive values mean that retaining the block yields a higher Valid score. Differences are in percentage points. Whiskers show 95% paired-bootstrap confidence intervals for each comparison, with fitted policies held fixed. A dot replaces the whisker when the two endpoints coincide.*

### IV-C5 RQ5: Routing gains depend on policy and input signals

We use the seven selectors to examine how pre-action information supports choices among eligible pipelines and OPT0. Three references answer different questions. Rate-matched random selection controls intervention frequency and tests whether a policy’s action allocation improves on uniform selection among the five pipelines. A development-selected fixed action tests whether varying the choice across inputs adds value over a constant policy. The observed-outcome Oracle in Fig. 1(b) gives a retrospective limit within the recorded outcome table; its gap does not establish that the available pre-action features can realize that improvement. These comparisons distinguish variation among recorded outcomes from the utility achieved by fitted selectors. Supplement. EC.F provides an information-and-prediction framework for interpreting this distinction.

Across all six arena and backbone pairs, GBDT T achieves positive point estimates over frequency-matched Random-five, ranging from +0.58 to +4.36 percentage points, abbreviated as pp. Policy ordering shifts with the arena as well: Threshold rule reaches +6.67 pp on ToolTalk under O20, while recording − 1.76 -1.76 pp on ToolSandbox under Q4 and − 1.00 -1.00 pp under O20. The Fallback share in Fig. 10 records how often the router selects OPT0 before any intervention runs. On STATE-Bench, Guardrail selects OPT0 more frequently than Direct ridge, showing lower absolute Valid scores even though its gains over matched random choices remain positive. Feature ablations in Fig. 9(b) show which observations support these decisions. Request form is the most consistent feature block, yielding nonnegative point estimates across all six settings with a mean gain of 1.16 pp and a paired 95% interval of [0.34, 2.08] [0.34,2.08]. Evidence demand and planning signals are less portable across settings; for example, evidence demand helps on ToolTalk under Q4 but shows the opposite sign under O20. The ablations favor retaining request-form signals in the evaluated policy representation, while the contributions of evidence-demand and planning signals vary across settings. Pointwise intervals summarize individual differences, and small changes do not establish a fixed ranking among feature blocks. Section IV-D evaluates benchmark-heldout transfer using the same 14-channel policy definitions and held-out arena refits.

*Fig. 10: Action composition of the routing policies. Stacked bars show the five representative pipelines and OPT0 shares for the policies in Fig. 9, fitted to Y^{T} outcomes, across Q4 and O20 evaluation cohorts.*

### IV-D Benchmark-Heldout Evaluation

We test transfer by refitting policies for each held-out arena: STATE-Bench is evaluated after fitting on ToolSandbox, ToolSandbox is evaluated after fitting on STATE-Bench, and ToolTalk is evaluated after fitting on both. The 14 pre-action channels, seven policy definitions, and calibration grids remain unchanged. Normalization constants and policy parameters are refitted separately for each backbone and fold using its training groups, while thresholds are set on separate calibration groups. Here, training refers to the policy-fitting partition. In each fold, eligible non-held-out STATE-Bench and ToolSandbox groups are divided into training and calibration sets under the same seed-2027 two-to-one rule. For each backbone, the test sets of the three held-out folds jointly cover 657 distinct task groups: 450 from STATE-Bench, 129 from ToolSandbox, and 78 from ToolTalk. Table V reports the disjoint fitting, calibration, and held-out memberships. ToolTalk’s evaluation set stays outside every fitting and calibration pool to provide a consistent cross-arena transfer test, and the STATE-Bench held-out fold evaluates all 450 groups, including the 150 development groups from the primary routing study.

Transfer shifts preferred routing behavior: Guardrail and Threshold rule attain the highest observed learned-policy scores on STATE-Bench for Q4 and O20, respectively. In the ToolSandbox offline task-group comparison, the aggregated OPT0 reference scores highest for Q4, while Ridge T leads for O20. Logistic T reaches the highest observed learned-policy score on ToolTalk for both backbones. Even with a common feature representation, preferred decision rules still vary across environments, so deployment requires checking both action selection and fallback behavior on the target task distribution. On O20 STATE-Bench, the fixed-action reference scores 23.6, compared with 20.9 for the highest-scoring learned policy, whereas on O20 ToolTalk Logistic T ties it at 51.3. Beating frequency-matched random selection does not guarantee beating a development-selected fixed pipeline, so the two references compare routing against random action selection and a strong fixed pipeline, respectively.

| Heldout arena | Training | Calibration | Test |
|---|---|---|---|
| STATE-Bench | 86 | 43 | 450 |
| ToolSandbox | 300 | 150 | 129 |
| ToolTalk | 386 | 193 | 78 |

*Fig. 11: Benchmark-heldout routing across three arenas. Policies are refitted on the development arenas, with ToolTalk always test-only. Horizontal bars show Valid scores for Q4 (above) and O20 (below), alongside OPT0 and a training-selected fixed action. Whiskers show pointwise 95% task-group bootstrap intervals.*

## V Discussion

Conditional intervention makes non-intervention part of the decision. Keeping OPT0 alongside active intervention candidates elevates leaving the input unchanged to an explicit decision evaluated under the exact same task criterion. Rather than assuming that every input benefits from preprocessing, a selector can leave the input unchanged whenever intervention is unnecessary or counterproductive.

Intervention intensity and resource budgets have distinct effects. Separating intervention intensity from resource allocation clarifies two different configuration choices: intensity comparisons indicate how aggressively an operation should transform the input, whereas budget comparisons determine the token and call limits available to carry out that execution.

Fixed actions remain competitive. Our held-out results show that learned selectors do not consistently outperform development-selected fixed actions. Evaluations should therefore include both fixed and rate-matched random baselines to assess the added value of input-dependent selection.

Execution profiles separate upstream integration from controlled comparison. Shared interfaces make upstream configuration choices explicit and reproducible across backends. Reporting profile-specific outcomes further distinguishes whether a method can be reliably integrated and executed from how well it performs under a specific deployment budget.

Evidence strength and scope. Our analysis combines checks on scoring sensitivity, execution repeatability, and task-sampling uncertainty. Official and Valid scoring retain the same leading-method set in 13 of 15 settings and share 87 of the 115 cross-arena gain reversals observed under either metric. Three executions of 30 prespecified tasks per backbone–arena setting further assess the repeatability of paired pipeline gains on those tasks. These checks support conclusions about recurring gain directions and cross-setting reversals within the evaluated configurations. The routing bootstrap intervals are pointwise and conditional on the fitted policies and recorded outcomes; they quantify task-sampling uncertainty without incorporating variability from policy refitting or repeated execution. Fine-grained rankings, local intensity optima, and small routing gains therefore remain exploratory. Further evaluation can examine policy-refitting variability and prospective transfer to new task distributions.

## VI Conclusion

AgentInputLab offers a unified toolkit for task-aware input preparation in LLM agents, supporting both aggregate pipeline evaluation and paired task-level analysis. Across locally served and hosted backbones, top-performing methods vary by arena, and cross-arena rankings can be nearly uncorrelated under both Official and Valid scoring. Fixed-task repeats distinguish consistent gain directions from execution-sensitive fluctuations, while task-specific experiments show that preferred methods also shift across retrieved evidence, answers, and summaries. These results support three concrete evaluation practices: report intervention completion alongside native task success, calibrate transformation strength under an explicit execution budget, and compare input-dependent policies with both OPT0 and a development-selected fixed action. By linking task outcomes to execution records, AgentInputLab provides a reusable basis for assessing input preparation under declared execution profiles and identifying settings in which fixed choices remain competitive.
