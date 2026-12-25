# 原文存档｜Glass-Box Your Compaction: Explaining and Controlling Agent Working Memory with Graph Edits

> 来源：arXiv 2612.37982（University of Wisconsin–Madison）　｜　日期：2026-12-22　｜　作者：Bofeng Cao、Ruqi Yang、Jiatong Yan、Li Lucy、Shixiao Liang、Haotian Ma
> 原文链接：https://arxiv.org/abs/2612.37982
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；摘要至正文末节，不含参考文献与附录），供与中文译文对照。

---

## Abstract
Existing context compaction methods for agents remove or reorganize interaction histories to reduce computational cost while preserving task success as far as possible. However, these methods are primarily evaluated by context length and task success rates, without explicitly describing information retention, removal, and merging. This limits our ability to explain compaction outcomes and control information selection. We represent histories as graphs to control compaction and trace what different methods retain, remove, merge, or rewrite. A risk model trained on teacher-selected edits chooses which nodes to delete or merge at each step. Varying the stopping point lets us compare cost and task success across memory-retention ratios. In our pilot, summarization produced shorter working memories than observation masking. On 38 matched BFCL test questions, learned graph-editing policies used 33%–39% fewer cumulative executor tokens than the full-history baseline (Identity). The object-centric policy matched Identity’s 25 successes, and the state-centric policy achieved 27.
## 1 Introduction
Figure 1: Graph-based context compaction and selectable cost–success operating points. The curve is schematic.
Agent harnesses enable large language models (LLMs) to interact with external environments and perform multi-step tasks by executing tool calls and returning observations (Wang et al., 2024; Yang et al., 2024; Wang et al., 2025; Yao et al., 2023). However, the interaction histories accumulated during task execution increase inference costs and make relevant information harder to use effectively (Levy et al., 2024; Shi et al., 2023). Larger context windows do not eliminate this problem, as model performance remains sensitive to the position of relevant information (Liu et al., 2024).
Working-context compaction addresses this problem by removing historical information or reorganizing it into a more compact representation, reducing inference cost while preserving as much of the agent’s task-execution ability as possible. A simple approach is observation masking: it directly removes older tool outputs while retaining tool-call records (Lindenbauer et al., 2025). Another class of methods uses LLMs to generate summaries, reorganizing historical information into a more compact context (Wu et al., 2025). For example, Agent Context Optimization (ACON) further optimizes the compression guidelines used to generate summaries of tool outputs and interaction histories (Kang et al., 2026). However, these methods are typically evaluated by the resulting context length and task success rates, without explicitly describing how information is retained, removed, or merged during compaction. This lack of transparency leaves an explanatory gap, making it difficult to understand why information selection helps or harms subsequent task execution and to control that selection.
Graphs make information and its dependencies explicit and addressable. Building on graph-based memory designs for LLM agents (Chhikara et al., 2025; Rasmussen et al., 2025; Anokhin et al., 2025), we introduce graphs as an intermediate representation for context compaction (Figure 1). We convert interaction histories into graphs and compact them through recorded node deletions and merges, making information changes traceable. A teacher policy, which we call an Oracle, provides editing trajectories from which a risk model learns to rank candidate edits. Applying edits step by step and stopping at different points produces working memories at different memory-retention ratios, enabling comparison and selection of trade-offs between computational cost and task success rates. We study object-centric, state-centric, and dependency-centric graphs; Section 3 details their construction, editing operations, Oracle supervision, and risk-model training.
Graph representations also provide a common basis for analyzing other compaction methods. For ACON and observation masking, information before and after compaction can be aligned with the graph of the original history to examine what each method retains, removes, and rewrites, and how these choices relate to subsequent tool calls and task outcomes.
We evaluate the framework on multi-turn tool-use tasks from the Berkeley Function Calling Leaderboard (BFCL) (Patil et al., 2025). Within each fixed-point comparison, conditions continue from a shared execution prefix and environment state to evaluate the effect of the memory representation. The separate rule-supervised study has additional protocol differences, described in Appendix E. We report achieved memory-retention ratios rather than requested budgets, and measure task completion, subsequent tool use, and editing overhead.
Our contributions are as follows:
- We formulate context compaction as explicit, traceable graph editing to control trade-offs between computational cost and task success rates.
- We train risk models to learn Oracle preferences over editing operations, enabling stepwise graph editing.
- We provide a framework for comparing computational cost and task success rates, with edit records for analyzing information retention, removal, and merging.

## 2 Related Work
##### Context compaction.
A bounded context window is one of the basic constraints faced by large language models (Brown et al., 2020). As chain-of-thought prompting and in-context learning came into wide use, input sequences grew steadily longer, and context compression gradually developed into a research direction of its own. Early work addresses context limits by selecting information from static inputs or managing external memory (Li et al., 2023; Jiang et al., 2023; Packer et al., 2023; Pan et al., 2024).
An agent’s interaction history accumulates throughout task execution; context compaction must therefore preserve information needed for subsequent actions, rather than merely shorten the input (Yao et al., 2023). Observation masking replaces older tool outputs based on temporal position, offering low overhead and predictable behavior but not distinguishing content by its value for subsequent tasks (Lindenbauer et al., 2025). To address this limitation of removing information solely by temporal position, LLM-based summarization uses task semantics to select and consolidate historical content; research on periodic summarization, subtrajectory folding, and compression-guideline optimization seeks to retain information useful for subsequent actions (Wu et al., 2025; Sun et al., 2025; Ye et al., 2025; Kang et al., 2026). Practical harnesses also adopt these mechanisms: SWE-agent collapses older tool observations (Yang et al., 2024), while OpenHands, Claude Code, and Codex use summaries to manage history, leaving specific information choices to the model (OpenHands, 2026; Anthropic, 2026; OpenAI, 2026).
However, context length and task success rates measure only the outcomes of this information selection, rather than revealing the process or its effects on subsequent execution, motivating an explicit representation of information changes during compaction to support explanation, evaluation, and control.
##### Graph-based memory.
Graphs offer a structured way to organize information and model relations in language-model memory. Early work concentrated on retrieval-augmented generation (RAG): methods such as GraphRAG and HippoRAG build and retrieve over knowledge graphs that explicitly model the entities in a corpus and their associations, supporting global information integration and multi-hop reasoning that conventional chunk-based retrieval handles poorly (Edge et al., 2024; Gutiérrez et al., 2024; Peng et al., 2024). As the focus has extended from static knowledge bases to dynamic interactive environments, graphs have increasingly been used to represent the memory that an agent accumulates during task execution.
Related work adopts different perspectives on graph organization: object-centric representations emphasize entities and their relations (Chhikara et al., 2025; Rasmussen et al., 2025; Anokhin et al., 2025), state-centric representations emphasize states and their transitions (Wu et al., 2024), and dependency-centric representations emphasize dependencies among pieces of history (Wu et al., 2026; Qian et al., 2026).
These perspectives highlight different information relations, using entities, states, and dependencies in graphs to organize memory and graph operations to support information retrieval and subsequent decisions. The evolution of a graph through editing can also explicitly reveal how information is retained, removed, and merged, a capability that remains underused in context compaction. We use this capability to extend the role of graphs from organizing memory to analyzing and controlling compaction, using executable, traceable edits to evaluate information selection and learn compaction decisions. Because the suitability of the three representations for context compaction requires empirical comparison, we retain all three in our framework and treat representation choice as an empirical question.
## 3 Method
### 3.1 From Interaction History to Graphs
At a compaction point, we convert the interaction history $H_{t}$ into a graph:
|  $G=\Phi(H_{t})=(V,E,R).$  |  | (1)
---|---|---|---
The history contains user requests, assistant messages, tool calls, and their returns. Typed nodes $V$ store this information, edges $E$ describe its relations, and roots $R\subseteq V$ identify the current task context. Conversion is deterministic, uses only visible history, and preserves its information. The system prompt, tool definitions, and current user request, denoted $\bar{C}_{t}$ , remain unchanged; the serialized graph replaces the history for continued execution.
We use three representations (Figure 2; Appendix B, Table 4), abbreviated as Object, State, and Dependency. Appendix B provides a complete example, and Appendix B.6 gives update rules and encoding details.
(a) History $q_{3}$ : retrieve ticket 987654 $a_{6}$ : get_ticket(987654) $o_{6}$ : status _open_ , … $q_{4}$ : resolve it $a_{7}$ : resolve_ticket(…) $o_{7}$ : “resolved successfully” (b) Object-centricticket987654 $f_{16}$ status: _open_ $[6,7)$  $f_{20}$ status: _Resolved_ $[7,\infty)$  $a_{6}$  $a_{7}$ describessupportssupersedes(c) State-centric $s_{5}$  $s_{6}$  $s_{7}$ get_ticketresolve_ticket $q_{3}$  $q_{4}$ +ticket, _open_ status _Resolved_(d) Dependency-centric $m_{16}$ call get_ticket $m_{17}$ result $m_{20}$ call resolve_ticket $m_{21}$ result anchor987654 Figure 2: One ticket history (a) represented as object-, state-, and dependency-centric graphs (b–d). Grey denotes a retired fact. Full example: Appendix B.
##### Object-Centric Representation
Nodes represent objects, facts about their properties, and tool-execution events. Each call and return creates an event linked to the objects it concerns and the facts it supports. As observed properties change, new facts supersede earlier versions, preserving both their values and sources.
##### State-Centric Representation
Nodes represent snapshots of observed state; tool-transition edges record calls, arguments, returns, and execution status. Starting from an empty observed state, each completed tool exchange updates the preceding snapshot. User requests link to the snapshots at which they were issued.
##### Dependency-Centric Representation
Nodes represent messages, structured records, and identifiers. Each tool return links to its call, parsed records link to their source messages, and shared identifier anchors connect records across exchanges. The graph records provenance and reuse directly from visible history, without interpreting changes to environment state.
### 3.2 Graph Editing
An edit $e$ maps $G$ to $e(G)$ , producing a compaction trace:
|  $G_{0}\xrightarrow{e_{1} }G_{1}\xrightarrow{e_{2} }\cdots\xrightarrow{e_{N} }G_{N}.$  |  | (2)
---|---|---|---
Nodes have types $\kappa(v)$ and attributes $\phi(v)$ . Let $P$ be the protected user-request nodes; $(u,r,w)\in E_{\mathrm{req} }$ means that $u$ requires $w$ . We formalize the pilot’s node edits below (Figure 3); the rule-supervised study additionally uses field projection and rule-based consolidation (Appendix E).
$G_{0}$  $a_{1}$ ls(d) $\to$ [x] $a_{2}$ ls(d) $\to$ [x, y] $a_{3}$ cat(x) $\to$ text $f$ : content of x $b$ : dir. drequiresDelete( $a_{3}$ )cascaderemoves $f$  $G_{1}$  $a_{1}$ ls(d) $\to$ [x] $a_{2}$ ls(d) $\to$ [x, y] $a_{3}$ cat(x) $\to$ text $f$ : content of x $b$ : dir. dMerge( $a_{1},a_{2}$ )keep sharedfields only $G_{2}$  $\hat{a}$ ls(d)output dropped $b$ : dir. dneutral link Figure 3: Deletion and merge examples; thick arrows mark required dependencies. Full changes: Appendix B.7.
##### Deletion.
For $v\in V$ , let $D_{v}$ include $v$ and every node that transitively requires it:
|  $\displaystyle D_{v}$  |  $\displaystyle=\\{v\\}\cup\\{u:u\xrightarrow{E_{\mathrm{req} }^{*} }v\\},$  |  | (3)
---|---|---|---|---
|  $\displaystyle\textsc{Delete}(v)(G)$  |  $\displaystyle=G[V\setminus D_{v}],$  |
|  $\displaystyle\text{legal}$  |  $\displaystyle\iff D_{v}\cap P=\varnothing.$  |
Here $G[\cdot]$ retains only the indicated nodes, their internal edges, and surviving roots. Thus deletion cascades without creating bypass edges. In Figure 3, $D_{a_{3} }=\\{a_{3},f\\}$ because $f$ requires $a_{3}$ ; neither node is protected, so deletion is legal.
##### Merge.
For distinct existing nodes $S=\\{v_{1},v_{2}\\}$ , merging creates a fresh aggregate $\hat{v}$ with only shared, type-exact attributes:
|  $\displaystyle\phi(\hat{v})=\bigl\\{(p,x):{}$  |  $\displaystyle p\notin F,$  |  | (4)
---|---|---|---|---
|  |  $\displaystyle\phi(v_{1})[p]=\phi(v_{2})[p]=x\bigr\\}.$  |
where $F$ contains fields asserting status, success, or current validity. Legality requires
|  |  $\displaystyle\kappa(v_{1})=\kappa(v_{2}),\quad S\cap P=\varnothing,$  |  | (5)
---|---|---|---|---
|  |  $\displaystyle\nexists(u,r,w)\in E_{\mathrm{req} }:\ u\notin S,\ w\in S.$  |
Internal edges disappear; external edges become neutral, nondependency links to $\hat{v}$ , and roots are redirected accordingly. The aggregate records common content, not entity identity. In Figure 3, the unprotected events $a_{1},a_{2}$ have no external required dependents, so their legal merge retains ls(d) but discards the differing returns.
##### Candidate edits.
Let $\mathcal{D}(G)$ contain legal deletions and $\mathcal{M}(G)$ legal merges of consecutive nodes within each type with at least one shared admissible attribute. With candidate budget $K$ and serialized token length $L(G)=|M(G)|$ , we construct
|  $\displaystyle\mathcal{A}(G)$  |  $\displaystyle=\\{e\in\mathcal{D}(G)\cup\mathcal{M}(G):$  |  | (6)
---|---|---|---|---
|  |  $\displaystyle L(e(G))&lt;L(G)\\},$  |
|  $\displaystyle\mathcal{C}(G)$  |  $\displaystyle=\\{\textsc{Stop}\\}\cup\operatorname{Select}_{K-1}(\mathcal{A}(G)).$  |
$\operatorname{Select}_{K-1}$ deterministically samples at most $K-1$ edits across history and removes duplicate resulting graphs. Stop ends editing; each applied edit logs its parameters, removed nodes and edges, and before/after sizes.
The memory-retention ratio is
|  $\rho(G_{n})=\frac{|M(G_{n})|}{|H_{t}^{\mathrm{tool} }|},$  |  | (7)
---|---|---|---
where $M(G_{n})$ includes the graph, encoding legend, and embedded user requests; $H_{t}^{\mathrm{tool} }$ contains the original calls and observations. Fixed prompts and tool definitions are excluded; this is not the fraction of graph tokens removed.
Figure 4: Oracle trajectory collection (a) and risk-model training (b). The illustrated rollout-verification extension is distinguished from completed experiments in Section 3.3.
### 3.3 Oracle Editing Trajectories
Figure 4(a) follows the collection process from the compaction point to an editing trajectory. From $G_{n-1}$ , we construct $\mathcal{C}(G_{n-1})$ and ask an Oracle to select one candidate. In the fixed-point pilot, this teacher is a strong language model that receives the visible context $\bar{C}_{t}$ , the graph, candidate edit summaries, the target $\rho^{*}$ , and privileged future requests and reference trajectories (Vapnik and Vashist, 2009; Chen et al., 2020). It prioritizes information needed for task completion, then memory reduction. The complementary rule-supervised study uses domain-specific teachers that choose from the visible history without future information.
The selected candidate ID passes to the figure’s _Apply edit_ stage: deterministic code executes the operation, rather than asking the Oracle to rewrite the graph. Thus, future information can guide selection but cannot enter memory. Repeating this step produces the trace in Equation 2, ending at Stop, the retention target within collection tolerance, or the decision limit. Candidate sets and selections provide supervision; written rationales are retained only for auditing. Appendix C specifies the prompts and collection settings.
The figure’s _Resume task_ pass gate is an extension, not used in the completed collection; its GPT 6.2 Astra label is illustrative. Our collected labels reflect the actual teacher’s choices, without per-edit rollout filtering, so they do not certify preserved task success.
### 3.4 Risk Model
Figure 4(b) turns each visited graph and its candidates into training examples. For a decision $d$ , the selected edit $e_{d}^{*}$ receives label 1 and the remaining candidates $N_{d}=\mathcal{C}(G)\setminus\\{e_{d}^{*}\\}$ receive label 0. The risk model predicts this preference using only visible information:
|  $r_{\theta}(e)=f_{\theta}\\!\left(x(\bar{C}_{t},G,e)\right)\in\mathbb{R}.$  |  | (8)
---|---|---|---
Here $f_{\theta}$ is a language model with a scalar scoring head. Following the input blocks in Figure 4(b), the pilot uses $x=(\bar{C}_{t},G,e,e(G),\rho^{*})$ ; the rule-supervised variant uses graph memory, the current native interaction, and the operation, without an explicit edited graph or retention target. Neither input includes future information or Oracle rationales. Higher scores indicate stronger predicted Oracle preference, not a calibrated task-success probability or its change.
##### Training.
We train one model per graph representation, updating low-rank adaptation (LoRA) parameters and the scoring head while freezing the backbone, as shown in Figure 4(b). The displayed score is $\sigma(r_{\theta}(e))$ , with logistic function $\sigma$ . Balanced binary cross-entropy (BCE) gives the selected edit and the negative set equal weight:
|  $\begin{split}\mathcal{L}_{d}={}&-\tfrac{1}{2}\log\sigma\bigl(r_{\theta}(e_{d}^{*})\bigr)\\\ &-\tfrac{1}{2|N_{d}|}\sum_{e\in N_{d} }\log\Bigl(1-\sigma\bigl(r_{\theta}(e)\bigr)\Bigr).\end{split}$  |  | (9)
---|---|---|---
The illustrated protocol selects checkpoints by held-out Oracle agreement; the completed first-pass and rule-supervised runs instead use fixed final checkpoints (Section 4.3; Appendix E).
##### Inference.
The trained model replaces the Oracle in Figure 4(a), choosing
|  $\hat{e}_{n}=\arg\max_{e\in\mathcal{C}(G_{n-1})}r_{\theta}(e)$  |  | (10)
---|---|---|---
and applying it until Stop or a configured stopping limit. For fixed-point evaluation at retention $\rho$ , we select the visited graph whose ratio is closest to $\rho$ and measure task success by continuation. This yields discrete operating points; applying the same selection to the strong-model Oracle’s path provides a privileged reference.
## 4 Experiments
### 4.1 Experimental Setup
##### Agent.
The executor runs in a minimal tool-calling loop, with tool outputs appended to its interaction history as observations. Appendix A illustrates the loop and a compaction point with a recorded trajectory.
##### Compaction point.
For the representation-validation experiments in Section 4.2, when the working history, excluding the system prompt and tool definitions, first exceeds 1,000 tokens, it is replaced once by the serialized graph; later interactions are appended normally. The editing pilot in Section 4.3 instead uses the archived late-trajectory compaction points described there.
##### Benchmarks and models.
We evaluate on BFCL multi-turn tasks (Patil et al., 2025). On BFCL, Qwen3.8-27B and Muse-Glimmer-30B run locally on 50 task families with three seeds, and GPT-4.1 runs on a separate set of 200 task conditions. The rule-supervised study uses 200 BFCL task families across four domains, split into 120 training, 40 validation, and 40 test families. During task execution, the learned policy repeatedly edits the history of completed turns while preserving the current turn’s native interaction. We report results on the common 38-question test subset, with cohort details in Appendix E.
##### Metrics.
_Identity_ is the baseline that retains the original interaction history. We report official whole-task success. The fixed-point studies measure input tokens per request after compaction; the rule-supervised study measures cumulative executor input and output over whole tasks. The representation-validation study uses paired family-bootstrap 95% intervals (Appendix D.1).
### 4.2 Validation of Graph Representation
Before studying graph editing, we first verify whether graph conversion fully preserves the original interaction history and maintains the agent’s ability to carry out the task. We run paired experiments on BFCL multi-turn tasks: when the working history first exceeds 1,000 tokens, the task is continued from the same execution prefix and environment state with either the original history or an unedited graph. The experiments cover three models: Qwen3.8-27B, Muse-Glimmer-30B, and GPT-4.1.
##### Information integrity.
We reconstructed 1,505 serialized object- and state-centric graphs, and every one exactly recovers the original visible interaction history and its message order (Appendix D.2). An integrity audit of the dependency-centric graph likewise confirms that all visible messages and their fields are retained. On the evaluated samples, graph conversion itself therefore causes no loss of information.
Model | Identity | Object | State | Dependency
---|---|---|---|---
_All triggered prefixes_
Qwen | 41.0 | 42.2 | 40.3 | –
Muse | 38.1 | 37.2 | 39.0 | –
GPT-4.1 | 26.3 | 28.0 | – | 28.8
_Mixed-tool prefixes_
Qwen | 60.5 | 51.9 | 48.1† | –
Muse | 49.5 | 50.5 | 54.7 | –
_Mixed-tool prefixes, rerun_
Qwen | 58.0 | 51.9 | 48.1† | –
Muse | 47.4 | 54.7† | 54.7† | –
_Conversion after the first turn_
Qwen | 69.2 | 65.4 | 53.8 | –
Table 1: BFCL task success (%) before editing. †: the paired 95% family-bootstrap interval excludes zero; –: not evaluated. Cohorts and protocols: Appendix D.1.
##### Task performance.
As Table 1 shows, over all triggered prefixes, conversion changes the task success rate by about 2.5 percentage points or less, and the bootstrap 95% confidence intervals of all paired differences contain zero; the same holds when the graphs are serialized in another lossless format (Appendix D.1). On the mixed-tool subgroup, however, the effect depends on the model: Qwen’s success drops with both graphs, significantly with the state-centric graph, whereas Muse’s rises, significantly in the rerun (Appendices D.3 and D.5). An earlier pilot that converts the history after the first user turn also shows a drop for the state-centric graph, although its interval still reaches zero. On the full cohorts, the reported paired intervals do not establish a decrease in whole-task success. This does not demonstrate equivalence or non-inferiority, and the effect is not uniform across models and histories.
These results support using graphs as an intermediate representation for context compaction. Explicitly encoding information and its relations, however, also incurs an additional representational cost: on mixed-tool tasks, unedited graphs increase input tokens by about 27–56% (Appendix D.4). The following experiments therefore examine whether graph editing can remove this overhead and achieve effective context compaction while maintaining task performance.
### 4.3 Graph Editing: Cost, Success, and Transfer
##### Evaluation design.
The fixed-point pilot comprises 1,008 officially scored continuations: 12 held-out BFCL task conditions across filesystem, vehicle, trading, and travel, with three repeats for each of 28 arms. GPT-5.1 continues from shared archived prefixes using Identity, unedited graphs, Oracle or learned edits, an ACON transferred-guideline adaptation, or observation masking. Edited paths are sampled at requested retention ratios 0.30, 0.50, and 0.80, using the nearest achieved ratio without consulting outcomes. Risk models use Qwen3-4B trained on 32 task families. Appendix E.1 provides execution, baseline, and training settings.
| Target 0.30 | Target 0.50 | Target 0.80
---|---|---|---
Method | Success |  $\rho$  | Input | Success |  $\rho$  | Input | Success |  $\rho$  | Input
Object / Oracle | 15/36 | 0.36 | 6,807 | 15/36 | 0.58 | 9,880 | 15/36 | 0.80 | 11,805
State / Oracle | 11/36 | 0.35 | 5,752 | 9/36 | 0.45 | 6,044 | 10/36 | 0.60 | 6,602
Dependency / Oracle | 7/36 | 0.41 | 6,363 | 6/36 | 0.48 | 6,652 | 9/36 | 0.88 | 12,426
Object / risk v1 | 12/36 | 0.38 | 6,749 | 14/36 | 0.59 | 9,865 | 13/36 | 0.86 | 11,754
State / risk v1 | 10/36 | 0.25 | 5,639 | 9/36 | 0.40 | 6,095 | 11/36 | 0.58 | 6,744
Dependency / risk v1 | 9/36 | 0.87 | 9,011 | 10/36 | 0.87 | 9,064 | 9/36 | 1.10 | 13,011
ACON adaptation | 10/36 | 0.15 | 5,599 | 12/36 | 0.14 | 5,442 | 13/36 | 0.18 | 5,475
Observation masking | 12/36 | 0.71 | 8,601 | 12/36 | 0.71 | 8,530 | 12/36 | 0.72 | 8,588
Table 2: Fixed-point pilot. $\rho$ : achieved history retention; Input: complete input tokens per request, averaged within then across trajectories. Risk v1: first-pass models. Only Oracles receive future information.
##### Oracle and learned editing.
Table 2 reports task success, achieved retention, and complete-request input size. Identity succeeds in 14/36 continuations; unedited object-, state-, and dependency-centric graphs succeed in 14/36, 11/36, and 10/36. The object-centric Oracle succeeds in 15/36 at all three targets. At target 0.30, it retains 0.36 of the original tool history and uses 6,807 input tokens per request, versus 13,307 for Identity. The one-success difference does not establish a reliable improvement, and smaller requests do not imply fewer actions: this condition executes 95 tool calls, versus 83 for Identity.
The state-centric and dependency-centric Oracles succeed in 9–11/36 and 6–9/36, respectively. Learned policies achieve 12–14/36 for object-centric, 9–11/36 for state-centric, and 9–10/36 for dependency-centric graphs. Their validation agreement with Oracle choices is also uneven: only the object-centric model exceeds both uniform-choice and smallest-memory references (Appendix E.1). The pilot therefore supports some useful operating points, but not reliable task preservation across all representations and learned policies.
Figure 5: Cost and success (a), token savings (b), and success-rate changes (c). Filled/open markers: learned/Oracle policies; triangle: Identity. Positive changes favor editing.
##### Larger rule-supervised study.
A complementary completed study uses Qwen2.5-1.5B with rank-8 LoRA as the risk model and GPT-4.1 as the executor, compared with Qwen3-4B and GPT-5.1 in the fixed-point pilot. Appendix E (Table 11) compares the state- and dependency-centric risk-model policies with Identity; Figure 5 presents results for all three graph representations, together with restricted Oracle references and domain-level results. Training and evaluation details are given in Appendix E.
Method |  Evidence at the compaction point |  $\rho$  | Calls | Success
---|---|---|---|---
Identity |  Original history, including exact diff | – | 2 / 2 / 2 | 2/3
ACON adaptation |  Diff omitted; summary requests recomputation | 0.26 | 3 / 4 / 3 | 0/3
Observation masking |  Diff return masked; assistant statements retained | 0.90 | 1 / 3 / 1 | 0/3
Object / Oracle |  Exact diff ( $a_{2}$ ) and authentication ( $a_{3}$ ) retained | 0.73 | 2 / 3 / 3 | 3/3
Object / risk model |  Grep ( $a_{1}$ ) retained; $a_{2}$ and $a_{3}$ removed | 0.42 | 4 / 4 / 4 | 3/3
Table 3: Long Context 8 at target 0.30. Calls lists post-compaction executions in three repeats; $\rho$ uses 2,249 tool-history tokens as denominator. Actual memory sizes differ.
Overall, the object-, state-, and dependency-centric graphs combined with risk models achieve executor token savings of 35%, 33.4%, and 38.8%, respectively. The state- and object-centric policies maintain or improve the pass rate relative to Identity (Figure 5a).
Figure 5(b–c) shows that these effects vary across domains. In Trading, the object- and dependency-centric policies both match Identity’s 9/10 successful tasks while saving 57.6% and 66.0% of tokens, respectively. In Vehicle, the state-centric policy increases successful tasks from 3/9 to 7/9 with approximately unchanged token usage. These benefits are not universal: in Filesystem, the state-centric policy maintains 4/9 successful tasks but uses 17.0% more tokens; in Travel, all three policies reduce token usage but complete fewer tasks successfully than Identity.
##### Scope of generalization.
These results evaluate held-out BFCL families and compare behavior across four domains and two executor configurations; they do not establish transfer to a new benchmark. AppWorld (Trivedi et al., 2024) trajectories are available, but no matched graph-edit continuation results are included here. Moreover, the two studies differ in supervision and execution protocol (Appendix E), so their results are not pooled or interpreted as a controlled model comparison.
### 4.4 Explaining Compaction through a Case Study
We audit multi_turn_long_context_8, the lowest-numbered filesystem condition in the test cohort, using the existing target-0.30 runs (Table 3). At the compaction point, the user asks to post the _verbatim_ file differences; a later request asks for a comment. The object-centric graph makes the relevant evidence addressable: $a_{1}$ records grep, $a_{2}$ the exact diff output, and $a_{3}$ authentication.
The Oracle retains $a_{2}$ and $a_{3}$ , whereas the learned policy removes both. Both edited memories pass all three continuations, but the learned policy requires four calls rather than two or three because it reauthenticates and recomputes the differences. This connects a specific deletion to information reacquisition: shorter memory can shift cost into additional tool use. For ACON and masking, we align their retained content with these events without treating either method as executing graph edits.
ACON omits the diff, yet its continuations recompute it and post successfully; they fail the whole task because they omit the later comment. Masking instead produces Twitter-state mismatches. These outcomes show why missing information alone does not explain task failure: analysis must also track recovery and completion of subsequent actions. The three repetitions and unequal memory sizes support a descriptive comparison, not a causal or matched-size ranking.
## 5 Conclusion and Future Work
We present context compaction as explicit, traceable graph editing, extending evaluation beyond context length and task success rates to information selection. Risk models learn teacher-selected deletions and merges, yielding selectable operating points at different memory-retention ratios. In the evaluated configurations, summarization retains less history than observation masking, while learned graph editing reduces cumulative executor tokens and maintains or improves observed task success rates for some representations. The case study shows that deleted information may require additional tool calls to recover: shorter memory need not mean lower execution cost. Future work will use broader tasks and controlled continuations to improve edit selection.
## Limitations
Evaluation is limited to minimal agent harnesses on BFCL; transfer to agents with planning, retrieval, or external memory remains untested. BFCL tasks are shorter than the long-horizon interactions motivating compaction, so we simulate compaction points rather than evaluate naturally exhausted context windows. Risk models learn Oracle preferences, not measured changes in task success rates. The case study traces information and behavior but does not isolate the causal effects of individual edits.
## Ethical Considerations
This work involves no human subjects or personal data. All experiments run on public benchmarks whose tools are simulated in sandboxed environments, so no agent action affects real systems or users.
