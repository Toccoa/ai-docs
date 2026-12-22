# 原文存档｜How Do Developers Refactor Agents? Types, Technical Debt, and Effects in LangGraph Systems

> 来源：arXiv 2612.08565　｜　日期：2026-12-05
> 原文链接：https://arxiv.org/abs/2612.08565
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

LLM-based agents are rapidly moving into production. Their behavior is governed by an orchestration layer that defines the tools a model can invoke, the state carried between steps, and the conditions under which execution stops. This layer is written and maintained by developers and, like any code, accumulates technical debt. Yet existing refactoring catalogs do not apply to it: its structural primitives have no counterpart in traditional code, and the stochastic output of an agent challenges the notion of behavior preservation. This paper presents the first empirical study of refactoring in LLM-based agent systems. From 36,293 candidate changes in 14,585 LangGraph repositories, we manually validate a stratified sample of 800 candidates and confirm 237 refactoring changes comprising 273 refactoring instances. From this corpus, we derive a catalog of 18 agent-specific refactoring types, organized into five architectural dimensions and associated with five categories of technical debt. Five types account for 49.1% of the instances, and maintainability (41.4%) and reliability (38.1%) are the debts most often addressed. Using controlled execution, structural analysis, fault injection, and blinded pairwise judgment, we show that these refactorings pay off: at the median, they cut latency by 43.7% and monetary cost by 59.8%; 72.9% of the maintainability refactorings improve the structural metric they target; and 81.8% of the reliability refactorings improve failure behavior under injected faults. These benefits hold under preconditions that depend on the workload, the model, and the deployment. We consolidate these preconditions and derive implications for practitioners and tool builders.

#### Index Terms:

### I Introduction

Software built on large language models (LLMs) has evolved rapidly. Early
applications followed a stateless request–response pattern, in which the
application assembles a prompt, issues one model call, and post-processes the
completion. LLM-based agents generalize this pattern in three
ways [1, 2]: the model is granted tools that it
requests through structured function calls; the interaction becomes iterative,
with the model alternating between reasoning and tool invocation until it
judges the task complete [3]; and multiple specialized agents
are composed to solve a task jointly. Such systems are being adopted quickly:
a recent industry survey of 1,340 practitioners reports that 57% of
respondents already run agents in production [4].

Each of these generalizations moves a decision that traditional software
encodes statically (which tool to call, whether to iterate again, which branch
to take) to the model, which makes it at run time. The code that surrounds the
model, which we refer to as the orchestration layer, must accommodate
these decisions: it defines the tools the model can reach, the state carried
between steps, and the conditions under which execution stops. Agent
frameworks commonly express this layer as a directed graph over a shared
state [5], in which nodes are computational steps, such as a
model call or a tool invocation, edges specify which step may follow, and the
state carries intermediate results from one step to the next. A run-time
decision of the model then appears as a conditional edge; for instance, after
a model call, execution proceeds to a tool node if the model has requested a
tool, and terminates otherwise. It is this layer, and not the model, that
developers write, maintain, and evolve.

Evidence from machine-learning (ML) systems suggests that such code deserves
attention. Sculley et al. [6] showed that the technical
debt of an ML system resides predominantly in the code surrounding the model,
and not in the model itself, and later work found that ML systems exhibit debt
of their own kind in addition to classic debt [7]. The
orchestration layer of an agent is code of the same nature, and it is
reasonable to expect that it accumulates debt in the same way. Across software
engineering, the established means of repaying technical debt is
refactoring, i.e., restructuring code to improve its internal quality
while preserving its external behavior [8]. Two
decades of empirical research have shown that each software paradigm gives
rise to its own catalog of refactorings and of the smells they remove, because
its structural primitives and quality trade-offs differ: object-oriented
code [8, 9], mobile
applications [10], ML systems [7, 11], and containerized
infrastructure [12, 13].

While this body of work covers the paradigms that precede agents, refactoring
in agent systems remains, to the best of our knowledge, unexplored. Empirical
studies of agent development have so far examined the challenges that
developers face [14] and the frameworks that they
adopt [15], but not how developers restructure agent code.
Existing catalogs cannot fill this void, for two reasons. First, the
primitives of agent code (orchestration graphs, state schemas, and model and
tool configurations) have no counterpart in the code from which these catalogs
were derived. Second, the output of an agent is stochastic, so that behavior
preservation, the defining criterion of refactoring, can no longer be equated
with identical output. As a result, it is not known which refactorings
developers apply to agent code, which technical debt these refactorings
address, and whether they deliver the improvements for which they are applied.

In this paper, we fill this gap with the first large-scale empirical study of
the refactorings that developers apply to agent code. We conduct the study on
LangGraph [5], the graph-based orchestration framework of
LangChain, the most widely adopted open-source toolchains for LLM
application development [16], because it makes the
orchestration layer explicit in the code. We
construct a corpus of 36,293 candidate changes from
14,585 repositories using developer-authored change
descriptions indicative of refactoring. Three authors
independently validate a stratified sample of 800 candidates,
identifying 237 confirmed refactoring changes containing
273 refactoring instances. Using this corpus, we investigate
three questions: (i) which agent-specific refactoring types
recur and what technical debt they address; (ii) how these
types are distributed and co-occur across projects; and
(iii) to what extent these refactorings deliver their
intended improvements while preserving agent behavior.

In summary, this paper makes the following contributions:

• 
We derive a catalog of 18 agent-specific refactoring types, organized into 5 architectural dimensions and 5 technical debts. Our catalog is available online.11
 1
 
 
 
 https://magenta-biscochitos-5a48a9.netlify.app/

• 
We characterize how developers apply these refactorings: how often each type occurs, which types are applied together, and which technical debt they target.

• 
We evaluate whether the refactorings repay the debt they target, with a dedicated instrument for each debt category: controlled execution, structural analysis, fault injection, and blinded pairwise judgment.

• 
We derive the preconditions under which a refactoring preserves behavior and repays its debt, and turn them into guidance for practitioners and tool builders.

### II Background

This section introduces the programming model of LLM-based agents through example and explains why agent code differs from both traditional and machine-learning code.

#### II-A Anatomy of an Agent

Listing 1 presents a LangGraph agent, a flight-booking assistant implemented in the ReAct style [3], and Figure 1 shows the StateGraph that it constructs. Markers (a)–(h) cross-reference each code region in the listing with its counterpart in the figure.

class AgentState(TypedDict): # (a) state schema messages: Annotated[list, add_messages] # append-merge itinerary: dict # last-write@tooldef search_flights(origin: str, dest: str) -> list: # (b) tool 1 """Search available flights between two airports.""" return flights_api.query(origin, dest)@tooldef book_flight(flight_id: str) -> dict: # (b) tool 2 """Book the flight with the given identifier.""" return flights_api.book(flight_id)llm = ChatOpenAI(model="gpt-4o").bind_tools( # (c) binding [search_flights, book_flight])def assistant(state: AgentState) -> dict: # (d) reasoning node reply = llm.invoke(state["messages"]) # one billed call return {"messages": [reply]}def finalize(state: AgentState) -> dict: # (e) processing node booking = state["messages"][-1].content # newest ToolMessage return {"itinerary": parse(booking), "messages": [AIMessage(content=confirm(booking))]}def route_from_assistant(state: AgentState) -> str: # (f) router 1 last = state["messages"][-1] # newest AIMessage return "tools" if last.tool_calls else ENDdef route_after_tools(state: AgentState) -> str: # (g) router 2 last = state["messages"][-1] # which tool ran? return "finalize" if last.name == "book_flight" else "assistant"builder = StateGraph(AgentState)builder.add_node("assistant", assistant)builder.add_node("tools", ToolNode([search_flights, book_flight]))builder.add_node("finalize", finalize)builder.add_edge(START, "assistant") # entry edgebuilder.add_conditional_edges("assistant", route_from_assistant)builder.add_conditional_edges("tools", route_after_tools)builder.add_edge("finalize", END)agent = builder.compile(checkpointer=MemorySaver()) # (h) persist

Listing 1: A single-agent flight-booking assistant in LangGraph. Markers (a)–(h) map each code region to its counterpart in Figure 1: state schema (a), tool definitions (b), model binding (c), reasoning node (d), processing node (e), routing functions (f, g), and checkpointed compilation (h).

Fig. 1: The agent of Listing 1 as a StateGraph. Markers (a)–(h) map graph elements to the code; solid, dashed, and dotted lines denote unconditional edges, conditional edges, and state access.

Execution model. A run begins when a user request, e.g., “find me a flight to Lisbon and book the cheapest option”, enters the agent’s working memory. The model is invoked on that memory and either answers, terminating the run, or requests a tool, whose result is appended to the memory before the model is invoked again [3]. Hence the number of iterations is determined by what the model emits at each step, not fixed by the developer, and the working memory grows monotonically. LangGraph represents each part of this loop as an explicit program element.

Nodes. The example contains all three kinds of node. Reasoning nodes such as assistant (d) invoke an LLM through a model binding (c) that fixes the provider, model, parameters, and available tools; each execution incurs a metered, per-token charge. Tool nodes such as tools (b) execute the external capability that the model requested, each exposed to the model through a declarative schema derived from the function’s name, signature, and docstring. Processing nodes such as finalize (e) are deterministic code, here parsing the booking payload into a structured record, and invoke no model.

State schema and Messages. The AgentState class (a) is a typed structure that flows through the graph and is the only communication channel between nodes: nodes read from the shared state and write updates back, which the framework merges through per-field reducers that determine how a new value combines with the existing one. Within the state, the conversation is a list of message objects (e.g., human, model, and tool messages) that are simultaneously the agent’s data, its memory, and its control signal: router (f) reads the tool-call annotations of the newest model message, and router (g) the metadata of the newest tool message. Because model APIs are stateless, each model call transmits the entire accumulated history as its prompt, so earlier messages are re-sent, and re-billed, on every subsequent call.

Persistence. By default, state lives only for a single execution. Compiling with a checkpointer (h) (last line of Listing 1) persists the state after every step, which enables multi-turn memory and interruption for human review and, when the store is durable, recovery after a crash.

Graph and edges. The StateGraph connects the nodes into a directed topology, the agent’s control-flow skeleton. Unconditional edges (add_edge) transfer control to a fixed successor, whereas conditional edges (add_conditional_edges) delegate the choice to a routing function that inspects the current state and returns the name of the next node, which is the mechanism by which model output determines control flow. Router (f) sends control to tools if the model requested a tool and otherwise terminates the run; router (g) returns a search result to assistant for a further reasoning step, whereas a completed booking exits through finalize. A single static topology therefore hosts several qualitatively distinct executions (a direct answer, an open-ended search loop, and a booking path), and the path taken determines how many model invocations, and hence how much latency and metered cost, a request incurs. A compiled graph can itself be added as a node of a parent graph, yielding sub-agents.

#### II-B Why Agent Code Is a Distinct Engineering Artifact

Machine-learning systems required their own structural-quality research because the surrounding pipeline code exhibits failure modes (entanglement, hidden feedback loops, configuration debt) that object-oriented catalogs do not capture [6, 7]. Agent orchestration code stands at a similar distance from both predecessors. Table I summarizes the contrast, which we distill into five properties of agent code.

TABLE I: How LLM-based agent systems differ from traditional software and conventional ML systems along six engineering facets.

| Facet |
| Traditional software |
| ML systems |
| LLM-based agent systems |
| Structural primitives |
| Classes, methods, modules, interfaces |
| Data/feature pipelines, training and serving stages, model configuration. |
| Orchestration graph, edges, nodes, shared state schema, messages, tool/model bindings. |
| Control flow (P1) |
| Primarily specified by the developer; deterministic under fixed inputs and state. |
| Primarily specified by the pipeline; inference behavior is deterministic or controlled under fixed model/configuration and inputs. |
| May be partially decided at run time by model outputs: tool selection, branching, and termination can depend on model decisions. |
| Execution cost (P2) |
| Typically low and relatively predictable per invocation |
| Often concentrated in training; inference cost depends on model size and deployment. |
| Each model/tool step can incur inference or tool cost; repeated calls, branching, fan-out, and context size can multiply cost. |
| Interface semantics (P3) |
| Identifiers generally do not carry intrinsic semantics for program execution; renaming is usually behavior-neutral. |
| Feature and configuration names are generally not semantically interpreted by the model. |
| Tool names, descriptions, schemas, prompts, and node labels are exposed to the model and can influence its behavior. |
| State (P4) |
| Encapsulated in objects, databases, files, or other explicit storage. |
| Model parameters and feature stores. |
| Conversational and execution state may persist across steps and turns; relevant context/state is supplied to subsequent model calls. |
| Behavioral oracle (P5) |
| Deterministic tests and exact/property-based assertions. |
| Statistical metrics on held-out or evaluation data. |
| Outputs may be nondeterministic; evaluation often considers task intent, trajectory, tool use, state changes, and outcome rather than exact token equality. |
(P1) Control flow is model-directed. Which path executes, and whether execution terminates, depends on stochastic model outputs (routers (f) and (g) in Listing 1), so control-flow structure cannot be validated by inspection alone, and structural weaknesses (e.g., a missing exit condition) manifest as runtime phenomena such as runaway loops.
(P2) Execution is metered. Each reasoning-node invocation carries a per-token monetary charge [17], and iterative patterns multiply the billed calls per user request [3], so structural decisions (whether calls run sequentially or in parallel, how much accumulated context each call carries, when loops stop) translate directly into latency and operating cost.
(P3) Interfaces are natural language. The LLM reads tool names, docstrings, schemas, and prompts to decide what to invoke, so naming and specification are functional interfaces: a misleading tool name can cause the model to select the wrong capability.
(P4) State is accumulative. The message history grows monotonically and is re-sent on every call, so state-management shortcuts that are benign in session-scoped traditional code (an extra field, a duplicated list) compound into token-cost growth and, under concurrent branches, into lost or duplicated history.
(P5) Behavior is probabilistic. The same input may yield differing outputs across runs, so any quality claim that presupposes exact-output equality, including the classical notion of behavior preservation, must be re-operationalized for agent code (Section IV).

Together, (P1)–(P5) change both what “structure” means in agent code and what the consequences of poor structure are. They do not reveal how practitioners restructure agent code in response: which transformations recur, what concerns motivate them, and what effects they have. The remainder of this paper addresses these questions empirically.

### III Related Work

#### III-A Refactoring and Technical Debt Across Software Domains

Refactoring, defined as behavior-preserving structural improvement [8, 18], is one of the most widely studied maintenance activities: developers refactor primarily to improve maintainability and reduce design complexity [9, 19], and three decades of research confirm that the practice pervades every major software paradigm [20]. Each paradigm gives rise to its own refactoring catalog, because the structural primitives and quality trade-offs differ. Fowler’s catalog [8] targets the classes, methods, and inheritance hierarchies of object-oriented systems; Hecht et al. [10] identify performance-specific code smells tied to Android framework constraints; Sculley et al. [6] show that technical debt in machine-learning systems concentrates around data dependencies, pipeline configuration, and glue code, and Tang et al. [7] derive 14 ML-specific refactoring types and 7 new technical debt categories from open-source ML projects; and Ksontini et al. [12, 13] catalog Docker-specific refactorings targeting build processes, image size, and deployment configuration. LLM-based agent systems are the latest paradigm lacking such a catalog.

#### III-B LLM-Based Agent Systems as Software Engineering Artifacts

Asgari et al. [21] analyze developer-reported challenges in AI agent systems, identifying recurring difficulties in runtime integration, dependency management, and orchestration. Xue et al. [22] characterize 1,026 bugs across three major agent frameworks, finding that errors concentrate in workflow coordination and execution logic. Chen et al. [14] catalog developer challenges around prompt design and API usage, and Wang et al. [15] analyze 1,575 agent projects and their developer discussions to compare ten agent frameworks and derive a taxonomy of lifecycle challenges. Selvanayagam et al. [23] conduct the first empirical study of self-admitted technical debt in LLM software, comparing 477 repositories across LLM, ML, and non-ML categories and identifying three new debt forms: Model-Stack Workaround Debt, Model Dependency Debt, and Performance Optimization Debt. These studies document bugs, challenges, and debt symptoms in agent orchestration code, not the recurring structural improvements that developers apply to address them; our work complements them with the first refactoring taxonomy for LLM-based agent systems.

#### III-C Effects of Refactoring and Behavior Preservation

Whether refactoring delivers the improvement it aims for is a long-standing empirical question. Stroggylos and Spinellis [24] found that changes marked as refactorings did not necessarily improve the quality metrics of the open-source systems they examined, and the systematic review of Al Dallal and Abdin [25] shows that the reported effects vary with the refactoring scenario and the quality attribute considered. Behavior preservation is likewise less clear-cut in practice than in the definition: Opdyke [18] tied preservation to preconditions from the outset, Kim et al. [26] report that developers do not confine the term refactoring to semantics-preserving transformations, and refactoring has been extended to non-functional goals, notably the retrofitting of parallelism, which preserves functional behavior while changing performance [27]. Our study brings both questions, whether a refactoring delivers its intended improvement and whether it preserves behavior, to agent code.

### IV Refactoring and Technical Debt in Agent Code

In classical software engineering, refactoring denotes a transformation that improves the internal structure of code without changing its externally observable behavior [8, 18]. Transposing this definition to LLM-based agents requires fixing what constitutes the structure being transformed and what behavior preservation means when the system is inherently stochastic.

The agent structure. An agent’s structure comprises the architectural elements described in Section II-A: the nodes and their model and tool bindings, the state schema, the message flow carried in the state, the persistence configuration, and the graph topology formed by the edges connecting the nodes. Agent-specific refactorings operate on these elements.

The agent behavior. We characterize an agent’s externally observable behavior by its contract 𝒞A=⟨I,E,O⟩C\_{A}= I,E,O: the input space II, i.e., the agent’s entry point together with the state fields a caller must supply (state fields written only by nodes during execution are internal); the classes of external effects EE reachable through its tools, such as the databases it queries and the APIs it calls, so that performing the same class of operation more or less often, as when a cached result eliminates a query or a fallback provider serves an inference call, leaves EE unchanged; and the informational intent OO of the final responses that its terminal nodes emit. Because the same input may yield different surface-level outputs across invocations, behavior preservation cannot mean exact output identity. We therefore operationalize preservation of 𝒞AC\_{A} as intent preservation, in the spirit of semantic rather than textual equivalence used in testing non-deterministic and LLM-based systems [28]: the refactored agent accepts the same inputs, performs the same classes of external operations, and produces final responses whose informational substance remains equivalent.

Agent-specific refactoring. We accordingly define an agent-specific refactoring as a structural transformation applied to one or more of the agent’s architectural elements, undertaken with the intent of improving the internal quality of the system, that preserves its contract 𝒞AC\_{A}. In our study, improvement intent is evidenced by the developer’s own self-affirmation in the change text, while the structural transformation and contract preservation are established from the corresponding change evidence.

Technical debt. We use the term technical debt in Cunningham’s original sense: expedient design decisions that speed up delivery today at the price of compounding future cost [29, 30]. In this study, an instance of technical debt is a structural decision that was adequate when introduced but whose continued presence imposes growing costs, “interest”, on the system’s quality as the agent scales or evolves; refactoring is a mechanism for repaying such debt.

### V Study Design

Figure 2 presents an overview of our study design, outlining the multi-stage analysis conducted to answer three research questions.

Fig. 2: Overview of the study design.

#### V-A Data Collection

#### V-A1 Candidate Retrieval

We queried the GitHub API for self-affirmed refactoring activity in LangGraph projects, in commit messages and in the titles and bodies of merged pull requests, over the study window from January 2024 through July 10, 2026. The retrieval vocabulary comprises seven stems drawn from AlOmar et al.’s catalog of self-affirmed refactoring expressions [31], organized as a two-tier query set. The core is the single expression refactor, the definitional term of the construct under study and an explicit self-affirmation of refactoring activity. The high-recall periphery comprises the six remaining stems, namely, cleanup, optimize, restructure, reorganize, simplify, and tidy. Each query conjoins the base form of a stem, matching the imperative mood of commit subjects, with the framework keyword langgraph. Retrieval yielded 21,274 candidate commits and 17,810 merged pull requests across 16,757 distinct repositories. We rely on keyword retrieval with manual validation because automated refactoring detectors recognize object-oriented transformations [32] and are, by construction, blind to the agent-layer transformations whose catalog this study derives.

#### V-A2 Repository and Change Filtering

To retain only projects that represent genuine agent-engineering activity, we excluded (i) repositories with fewer than 10 commits (1,705); (ii) forks of an upstream project (332); (iii) tutorial and documentation repositories (119), i.e., those whose full name and description match two or more terms of a 16-term marker list (e.g., tutorial, course, bootcamp, cookbook, playground); and (iv) repositories no longer publicly available at analysis time (16). This excluded 2,172 repositories and retained 14,585 repositories. At the change level, a merged pull request is a single candidate, represented by its squashed diff against the merge base together with its title and description, and is not decomposed into its constituent commits. A retrieved commit that also belongs to a retrieved pull request is dropped in favor of the pull request, remaining commits are deduplicated by SHA, and merge commits and bot-authored candidates are excluded. The filtered sampling frame comprises 36,293 candidates: 19,513 commits and 16,780 pull requests.

#### V-B Refactoring Identification

#### V-B1 Inclusion and Exclusion Criteria

Validation asks whether the retrieval signal of a candidate corresponds to an agent-specific refactoring. A candidate is a true positive (TP) only if it satisfies four criteria: (T0) the change metadata provides positive evidence of the developer’s intent to undertake an improvement associated with refactoring; (T1) the diff modifies LangGraph agent code, that is, at least one of the architectural elements of Section II-A; (T2) the modification is a structural transformation of that element (e.g., adding, removing, or splitting an element); and (T3) the transformation preserves the contract 𝒞AC\_{A} by design. It is a false positive (FP) if (F0) the metadata uses a retrieval term without expressing an intent to improve the code, so T0 fails; (F1) the diff contains no agent artifact edits, so T1 fails; (F2) the message proposes or announces a refactoring, but the diff contains no structural transformation of an agent element, so T2 fails; (F3) the structural transformation changes 𝒞AC\_{A}, so T3 fails; or (F4) the available evidence is insufficient to establish T2 or T3. When a change interleaves a contract-preserving structural transformation with a separate behavioral edit in unrelated hunks, the change is a TP and only the structural transformation is recorded as a refactoring instance; when the two cannot be separated, F3 applies.

#### V-B2 LLM-Assisted Screening

Keyword retrieval is recall-oriented: most retrieved candidates use a refactoring-related term without performing an agent-level refactoring, so validating a uniform sample would spend most of the annotation budget on likely non-refactorings. We therefore interpose an automated screening pass before human validation, following the logic of two-phase (double) sampling [33], in which an inexpensive first-phase measurement of every frame member informs the allocation of the expensive second-phase measurement, here, human annotation. For each of the 36,293 candidates, we retrieved the available change evidence via the GitHub API (the complete message and per-file patches for commits; the title, description, and squashed per-file patches for pull requests), and a large language model (gpt-4o-mini, temperature 0, fixed prompt), chosen because its cost permitted screening the entire frame with full diffs, classified the candidate as screen-positive, plausibly an agent-level refactoring, or screen-negative. The prompt operationalizes the criteria of Section V-B1 and instructs the model to return positive when uncertain, since a false positive only adds review effort, whereas a false negative may remove relevant evidence. Candidates whose change evidence could no longer be retrieved at screening time, such as deleted commits or branches (approximately 0.1% of the frame), were recorded as screen-negative and included in the negative audit. Screening classified 16,523 candidates (45.5% of the frame) as screen-positive. The model, prompt, and raw classification results are archived in the replication package [34].

#### V-B3 Stratified Sampling

Because exhaustive validation is not feasible at this scale, we validate a stratified probability sample, consistent with mining studies [35, 23], with the annotation budget fixed at 800 items before sampling. The frame was partitioned into four disjoint strata by the intersection of the screening verdict and retrieval provenance: (1) screen-positive commits whose message contains the core term refactor (N1=8,198N\_{1}=8{,}198); (2) screen-positive commits retrieved only through the peripheral vocabulary (N2=2,460N\_{2}=2{,}460); (3) screen-positive merged pull requests, regardless of vocabulary (N3=5,865N\_{3}=5{,}865); and (4) all screen-negatives, commits and pull requests together (N4=19,770N\_{4}=19{,}770). We allocated 319, 90, and 211 items to strata (1)–(3), i.e., 620 items at similar sampling fractions of 3.89%, 3.66%, and 3.60%, and 180 items to stratum (4) as a negative audit that estimates the extent to which the automated screen missed genuine refactorings. All items were selected uniformly without replacement within their strata.

#### V-B4 Manual Validation

Each sampled item was independently labeled by all three authors: two researchers with experience in refactoring and technical debt and one industry practitioner with expertise in LLM-based agents. Items were presented in randomized order, and the authors were blinded to the screening verdict, its rationale, and the item’s sampling stratum. Each author judged every candidate solely on its available change evidence, including the message and diff, and first decided whether it was a refactoring under the criteria of Section V-B1. For each candidate judged to be one, the author named every refactoring instance it contained, described the transformation in one sentence, and localized it to the file(s) and code region(s) realizing the change.

Agreement on the independent labels, measured before any disagreement was resolved, was Fleiss’s κ=0.87=0.87 [36] for the binary refactoring decision. The authors then resolved every remaining disagreement by consensus. Disagreements concentrated in three recurring situations: (i) changes interleaving a structural transformation with a behavioral adjustment in the same hunks, where the authors differed on whether criterion T3 was met (the T3/F3 boundary); (ii) changes whose messages announced a refactoring while the diff touched only non-agent code (the F1/F2 boundary); and (iii) granularity, i.e., whether an edit constituted one or two distinct instances.

#### V-C Catalog Construction

After labeling, the authors consolidated the free-text names and descriptions into a catalog, merging closely related names into canonical verb-phrase types aligned with established refactoring conventions [8]. The mapping from each free-text name to a canonical type was recorded in a lookup table, through which each author’s original labels were translated mechanically, without altering which instances an author had identified. A type was retained in the catalog only if it was observed in at least three changes across at least three projects. Type agreement was measured on the translated labels, before any disagreement was resolved: because a candidate may carry several types, it was measured per type as a presence/absence decision on each refactoring candidate, yielding a pooled Fleiss’s κ of 0.83.

#### V-D Prevalence Estimation

Retrieval and screening enumerate the whole frame, so each stratum’s size NsN\_{s} is known exactly, and each sample size nsn\_{s} was fixed before annotation; under uniform sampling without replacement, each labeled item represents Ns/nsN\_{s}/n\_{s} items of its stratum. Let p^s{p}\_{s} be the fraction of sampled items in stratum ss that the authors confirmed as genuine refactorings, which we report with a 95% Wilson interval. The estimated number of genuine refactoring changes in the frame is T^=∑sNs​p^s{T}=\_{s}N\_{s}{p}\_{s}, whose interval is derived from the stratified sampling variance of a total under sampling without replacement, with a finite-population correction within each stratum [33]. Because the sum includes the screen-negative stratum, the estimator accounts for refactorings that the automated screen failed to flag. The same estimates evaluate the screen: its recall, the proportion of all genuine refactoring changes in the frame that are screen-positive, is estimated by R^=∑s∈𝑝𝑜𝑠Ns​p^s/T\^{R}=\_{s{pos} }N\_{s}{p}\_{s}/{T}, with a 95% confidence interval obtained by nonparametric bootstrap resampling, and its precision, the proportion of screen-positive candidates that are genuine refactorings, by P^=∑s∈𝑝𝑜𝑠Ns​p^s/∑s∈𝑝𝑜𝑠Ns{P}=\_{s{pos} }N\_{s}{p}\_{s}/\_{s{pos} }N\_{s}.

Sample outcome. Of the 800 sampled candidates, the authors confirmed 237 as refactoring changes: 123 of the 319 sampled from the core stratum (0.386 [0.334, 0.440]), 33 of the 90 sampled from the peripheral stratum (0.367 [0.274, 0.470]), 76 of the 211 sampled from the pull-request stratum (0.360 [0.298, 0.427]), and 5 of the 180 sampled in the negative audit (0.028 [0.012, 0.063]). Applying the sampling weights Ns/nsN\_{s}/n\_{s} gives an estimated 6,176 genuine refactoring changes among screen-positive candidates and a frame-level estimate of T^=6,725​[5,945,7,504]{T}=6{,}725~[5{,}945,~7{,}504]. The screen’s estimated precision is P^=0.374​[0.336,0.412]{P}=0.374~[0.336,~0.412], and its estimated recall is R^=6,176/6,725=0.92​[0.85,0.98]{R}=6{,}176/6{,}725=0.92~[0.85,~0.98].

#### V-E Intent Extraction and Technical Debt Mapping

This step recovers why developers made refactoring changes. Intent is extracted at the level of the confirmed change, from its commit message or pull-request title and description, and attached to each refactoring instance the change contains; where a message states distinct goals for distinct edits, each goal is attached only to the instances it describes. An intent phrase is the minimal verb–object expression that captures the developer’s stated goal. A deterministic protocol identifies goals stated directly through purpose markers (e.g., “to reduce,” “so that,” “because”) and goals expressed through common development conventions, such as a goal verb opening the subject line (e.g., simplify, prevent), a perf conventional-commit type, a quality attribute named in the subject line (e.g., latency, robustness), or an explicit motivation section in a pull-request description (e.g., “Why,” “Background”); each goal is reduced to the shortest verb–object expression that preserves its meaning. Three authors independently annotated the 237 validated refactoring changes; agreement on whether a change message states an intent was κ=0.95=0.95, and the extracted spans were reconciled by consensus. Of the 273 refactoring instances, 125 (45.7%) carry a developer-stated intent, while 148 were assigned an imputed intent: when intent was missing or underspecified, we assigned a canonical intent label using phrasing observed for the same refactoring type within the project, or otherwise the corpus-level canonical phrasing, following prior work [9, 13].

The three authors then reviewed the intent phrases and refactoring types together. Equivalent intent phrases were grouped into common intent categories, while phrasings with different underlying mechanisms were kept separate even when they addressed a similar concern (e.g., reduce blocking latency versus prevent message overwrite under concurrency). The intent categories were associated with technical-debt categories based on the underlying concern expressed by the developers, with disagreements resolved by consensus, and the debt labels were propagated to refactoring types through their associated intents. The resulting type-to-debt associations are empirical properties of our corpus: they describe the concerns developers reported when applying each type, not intrinsic properties of the types, and the same transformation may serve different goals in other contexts.

### VI RQ1: What refactoring patterns recur in LLM-based agent systems, and what technical debt do they address?

#### VI-A Motivation.

Named refactoring catalogs are foundational for detection, developer guidance, and maintenance analysis across software paradigms [8]. Catalogs of refactorings and of the smells they remove exist for object-oriented [8], mobile [10], machine-learning [7, 11], and containerized systems [12], but not for LLM-based agents. This question addresses that gap by identifying recurring agent refactoring types and linking them to their motivating technical debt concerns.

#### VI-B Approach.

Following the methodology in Section V, we qualitatively analyze the 273 validated refactoring instances across 237 changes. For each refactoring type we define its structural transformation and rationale (Table II); for each technical debt category we synthesize a structured characterization from developer-stated intents (Table III). We complement the catalog with representative before→after diff examples drawn from real commits, each condensed to the lines that realize the transformation; the complete changes, and further examples per type, are in our replication package [34].

#### VI-C Results.

The analysis yielded 18 agent-specific refactoring types, each associated with one or more of five technical debt categories. Table II defines each type and organizes them along five dimensions that capture what aspect of the agent system a refactoring transforms: the typed message flow through the graph (State & Messages), the mechanisms that persist state beyond a single execution (Persistence Layer), the topology of nodes and sub-agents (Graph Structure), the scheduling and termination strategy of the execution engine (Execution Flow), and the binding of external models and tools to the workflow (Model & Tool Configuration).

TABLE II: Taxonomy of 18 agent-specific refactoring types with their definitions, associated technical debt, observed frequency (273 instances across 237 changes), and a representative commit. Debt associations are empirical (Section V-E): they reflect developer-stated intents in our corpus.

Refactoring Type
Definition
Technical Debt
#
%
Example
State & Messages .66 (24.2%)
Generalize Agent Messages
Generalize message processing to handle heterogeneous message types (e.g, AI, tool, and multimodal) by replacing string-only assumptions with type-aware content extraction, enabling consistent handling across agent reasoning and tool interactions.
Reliability, Maintainability
8
2.9
e14e02a
Move Message Accumulation Logic to State
Move message accumulation logic from node-level code into the shared state schema so that concurrent updates are merged consistently and nodes no longer implement their own history composition.
Reliability, Maintainability
18
6.6
c373419
Trim or Summarize Context
Reduce carried conversation history by trimming older turns or summarizing earlier content before model invocation, bounding the linear growth of prompt tokens.
Cost, Performance
15
5.5
4587797
Introduce Prompt Template
Replace manually assembled prompt strings with reusable templates that preserve role structure and support parameterization, decoupling prompt content from orchestration logic.
Maintainability
15
5.5
eec24c6
Replace Full-State Return with State Delta
Replace full-state returns with delta-based returns where nodes report only the state fields they changed, preventing stale-state overwrites under concurrent execution.
Reliability, Maintainability
10
3.7
974fd0e
Persistence Layer .44 (16.1%)
Introduce Graph Checkpointing
Introduce persistent checkpointing into the execution graph so workflow state can be saved and execution can resume or recover after interruptions or across runs.
Reliability
36
13.2
088b1b4
Introduce Query Cache
Cache repeated prompt or model results so identical requests reuse prior outputs, eliminating redundant model invocations for the same input.
Cost, Performance
8
2.9
32c4957
Graph Structure .78 (28.6%)
Extract Sub-Agents
Split a monolithic agent into specialized sub-agents coordinated by a supervisor or router, enabling independent development, testing, and scaling of each sub-agent.
Maintainability
15
5.5
cebcade
Extract Node
Decompose a node that performs multiple responsibilities by extracting part of its logic into a separate workflow node connected through graph edges, isolating single-responsibility units.
Maintainability
32
11.7
39886fe
Inline Node
Simplify a workflow graph by removing intermediate nodes whose logic can be absorbed into adjacent nodes, reducing unnecessary graph complexity.
Maintainability
15
5.5
41cdd77
Rename Node
Rename workflow nodes so identifiers align with their actual behavior, improving readability of execution traces and debugging output.
Understandability
16
5.9
b79137f
Execution Flow .66 (24.2%)
Introduce Async Invocation
Replace synchronous node invocation with asynchronous execution to avoid blocking on model or tool calls, overlapping network I/O for independent operations.
Performance
26
9.5
14b7f37
Introduce Parallel Execution
Replace sequential execution of independent workflow steps with parallel dispatch and combine their outputs before subsequent processing.
Performance
22
8.1
9fcb309
Introduce Termination Guard
Add termination conditions to an iterative workflow so execution stops once sufficient results are obtained or a predefined limit is reached, preventing runaway loops and token exhaustion.
Cost, Performance, Reliability
18
6.6
301b06d
Model & Tool Configuration .19 (7.0%)
Difficulty-Based Model Routing
Introduce routing logic that selects among multiple models based on the perceived difficulty of a query, directing simpler requests to lighter models and complex requests to stronger ones.
Cost
5
1.8
b1b2180
Extract Tool Schema
Replace loosely specified tool definitions with structured input/output schema definitions, enabling validation, reuse, and consistent tool binding across agents.
Reliability, Understandability
6
2.2
12d2aea
Introduce Model Fallbacks
Add alternative models or providers that activate when primary model execution fails or degrades, improving availability under rate limits or outages.
Reliability
3
1.1
66b291f
Rename Tool
Rename tools so identifiers more accurately reflect their purpose, giving both the model that selects among tools and the developer who reads the code an accurate cue.
Reliability, Understandability
5
1.8
30a457a
Total
273
100

We summarize, for each dimension, the context that gives rise to its refactorings and the relationships between them.

State & Messages (5 types). Inter-node communication flows through typed messages (AIMessage, ToolMessage, HumanMessage) accumulated in a shared state schema, yet agents often treat outputs as plain strings and let each node maintain its own conversation history. As the graph scales to multiple concurrent nodes, these shortcuts produce silent data corruption: untyped messages are misrouted, and node-local accumulation leads to duplicated or lost history under parallel execution. Generalize Agent Messages, Move Message Accumulation Logic to State, and Replace Full-State Return with State Delta make the type, the accumulation point, and the update granularity explicit at the schema level (Reliability, Maintainability). The remaining two address how accumulated state is consumed: Trim or Summarize Context bounds its growth across turns (Cost, Performance), and Introduce Prompt Template allows prompts to be revised without touching the graph (Maintainability).

Persistence Layer (2 types). By default, an agent’s state exists only for the duration of a single graph execution, and any interruption discards the entire conversation. Both refactorings extend the agent’s memory beyond a single run but persist different artifacts: Introduce Graph Checkpointing the execution state at node boundaries (Reliability), and Introduce Query Cache the model and tool responses, keyed by input (Cost, Performance).

Graph Structure (4 types). As an agent’s responsibilities grow, a single monolithic graph becomes difficult to test, reason about, and extend. Extract Sub-Agents, Extract Node, and Inline Node transpose the classic Extract Method / Inline Method duality [8] to graph topology, at the granularity of sub-agent graphs and of single nodes (Maintainability). Rename Node is a small code change with outsized impact, since node names propagate into tracing dashboards, error logs, and visualization tools (Understandability).

Execution Flow (3 types). These refactorings preserve what the agent computes but restructure how it executes. Introduce Async Invocation acts within a node and leaves the graph topology unchanged, whereas Introduce Parallel Execution rewires the edge topology into a fan-out (both Performance). Introduce Termination Guard addresses when the agent stops: in ReAct-style iterative loops [3], the default exit condition is syntactic (the LLM stops calling tools), so that without an explicit stopping rule the loop runs until the model stops on its own or the framework’s recursion limit aborts the run (Cost, Performance, Reliability).

Model & Tool Configuration (4 types). This dimension targets the outermost layer of the agent: which model processes each query and how tools are exposed to the LLM. Difficulty-Based Model Routing triages queries by complexity through a classifier (Cost), Introduce Model Fallbacks handles rate limits and outages through a fallback chain (Reliability), and Extract Tool Schema enables automated validation of inputs before a tool is invoked (Reliability, Understandability). Rename Tool matters to the model as well as to the developer, because LLMs read tool names as cues during function calling, and noisy or misleading names degrade tool selection [37] (Reliability, Understandability).

Technical debt characterization. Table III characterizes the five debt categories derived from developer-stated intents. Eight of the 18 types are associated with more than one debt category (e.g., Introduce Termination Guard with Cost, Performance, and Reliability), reflecting the tightly coupled nature of agent architectures, where a structural shortcoming in one layer manifests as quality degradation across multiple attributes.

TABLE III: Characterization of the five technical debt categories addressed by agent refactorings. The # and % columns report how many of the 273 refactoring instances have a type that addresses each debt (Table II); a type may address several debts.

| Debt Category |
| # |
| % |
| Goal |
| Situation |
| Consequence |
| Reliability |
| 104 |
| 38.1 |
| Ensure the agent produces correct, consistent outputs across runs and configurations. |
| Message-type mismatches silently corrupt state; unguarded loops overwrite correct solutions; concurrent nodes produce race conditions on shared state. |
| Silent data corruption, non-deterministic failures across LLM providers, state inconsistencies that surface only at scale or under concurrent sub-agent execution. |
| Maintainability |
| 113 |
| 41.4 |
| Make the agent codebase amenable to modification, extension, and comprehension. |
| Monolithic graphs with tightly coupled nodes; prompt strings hardcoded inside orchestration logic; accumulation logic duplicated across nodes. |
| Adding a new capability requires modifying multiple nodes; prompt changes break orchestration; onboarding new developers is prohibitively slow. |
| Performance |
| 89 |
| 32.6 |
| Minimize end-to-end latency experienced by users. |
| Sequential LLM calls that could run concurrently; redundant iterations after task completion; bloated context windows at later conversation turns. |
| Unacceptable response times for interactive applications; timeouts in CI/CD pipelines; user abandonment in real-time deployments. |
| Cost |
| 46 |
| 16.8 |
| Reduce monetary expenditure on LLM API calls. |
| Every query routed to the most expensive model; identical queries re-sent to the API; context windows carry thousands of redundant tokens. |
| Monthly API bills exceeding operational budgets; cost-prohibitive scaling; inability to justify deployment in cost-sensitive environments. |
| Understandability |
| 27 |
| 9.9 |
| Improve the readability and discoverability of the agent’s structure for both developers and the LLM itself. |
| Nodes and tools named with opaque identifiers (e.g., node_1, tool_a); schemas defined inline; graph structure not self-describing. |
| Developers cannot trace execution paths; LLMs select wrong tools due to misleading names, degrading output quality silently. |
Illustrative examples. Listing 2 illustrates Introduce Graph Checkpointing, the most frequent type in the corpus (36 instances). The original code compiled the graph without a checkpointer, so the execution state lived only in memory: the surrounding try block could only log a failure, and when any node raised, the results of every completed node were lost. The refactoring compiles the same graph with an AsyncSqliteSaver, which writes a snapshot of the state after every node under the thread_id of the invocation config, and extends the except branch to read the most recent snapshot (ck.aget(cfg)) and save it, so that a crash leaves behind a state from which execution can resume. The same commit adds a recovery test that simulates a crash and asserts that the recovered state equals the last checkpoint (Reliability).

1    cfg = {"configurable": {"thread_id": "studio-v1"} }   2   - orch = Orchestrator()   3   - try:   4   - final = await orch.app.ainvoke(state, cfg)   5   - save_state(final)   6   - except Exception as e:   7   - log.critical(f"Crash in orchestration: {e}")   8   + async with AsyncSqliteSaver.from_conn_string(DB) as ck:   9   + orch = Orchestrator(checkpointer=ck)   10   + try:   11   + final = await orch.app.ainvoke(state, cfg)   12   + manager.save(final)   13   + except Exception as e:   14   + log.critical(f"Crash in orchestration: {e}")   15   + snap = await ck.aget(cfg) # last good node   16   + if snap:   17   + manager.save(snap["channel_values"])   18    # Orchestrator._setup_graph()   19   - self.app = self.workflow.compile()   20   + self.app = self.workflow.compile(checkpointer=ck)

Commit message (excerpt): “Implement SQLite Checkpointer and Unify State Persistence … for per-node checkpointing in the Orchestrator, ensuring that state is not lost in the event of a crash. … Implemented crash recovery logic to restore state from the SQLite checkpointer if the loop fails.”

Listing 2: #77e46d3 from jonaschen/ai-bsp-agent: Introduce Graph Checkpointing

Listing 3illustrates Extract Sub-Agents in a code-analysis agent. The original graph wired six nodes (plan, read_vault, hypothesize, validate, fix, report) into a single flat topology in which one router, placed after validate, made every control decision (retry with a new hypothesis, proceed to the fix, or give up and report), so that the retry loop and the hand-off to the fix stage could not be exercised or changed independently. The refactoring regroups the six nodes into three compiled subgraphs that match the roles the system was designed around: a Navigator (plan → read_vault), an Analyst (hypothesize → validate), which now owns the retry loop, and a Fixer (fix). The parent graph composes the three subgraphs as nodes and keeps a single decision: whether a validated finding exists. The three-way router thus becomes two routers with one responsibility each, and each role is tested in isolation by a test module added in the commit, whose message also states the preserved property, namely unchanged LLM calls and verified token parity (Maintainability).

1   - def _wire_graph_guided(b, deps, shared):   2   - b.add_node("plan", shared["plan"])   3   - ... # read_vault, hypothesize, validate, fix, report   4   - b.add_edge("plan", "read_vault")   5   - ...   6   - b.add_conditional_edges("validate", route,   7   - {"fix": "fix", "hypothesize": "hypothesize",   8   - "report": "report"})   9   + def build_analyst(deps): # one of 3 subgraphs   10   + s = StateGraph(AgentState)   11   + s.add_node("hypothesize", make_hypothesize(deps))   12   + s.add_node("validate", make_validate(deps))   13   + s.add_edge("hypothesize", "validate")   14   + s.add_conditional_edges("validate", _loop,   15   + {"retry": "hypothesize", "done": END})   16   + return s.compile()   17   + def _wire_graph_guided(b, deps, shared):   18   + b.add_node("navigator", build_navigator(deps))   19   + b.add_node("analyst", build_analyst(deps))   20   + b.add_node("fixer", build_fixer(deps))   21   + ...   22   + b.add_edge("navigator", "analyst")   23   + b.add_conditional_edges("analyst", _gate,   24   + {"fixer": "fixer", "report": "report"})

Commit message (excerpt): “Restructure the graph-guided route from one flat StateGraph into the three specialist agents … Behaviour-preserving: only plan/fix call the gatekeeper, so regrouping the six nodes into three subgraphs leaves every LLM call and the per-node context unchanged. Token parity verified identical …”

Listing 3: #cebcade from eyalsht/ex04-graphify-agent: Extract Sub-Agents

Listing 4illustrates Introduce Termination Guard in a security-analysis agent that follows the ReAct pattern. In the original graph, an unconditional edge (add_edge("tools", "agent")) returned control to the LLM after every tool execution, so the decision to stop rested entirely with the model, which in practice re-invoked tools on threats it had already analyzed until it hit the framework’s recursion limit. The refactoring adds one conditional edge after the tools node, whose predicate (_should_continue_after_tools()) counts successful tool observations and routes directly to synthesis once enough evidence has been gathered, with a hard limit of five iterations as a backstop; the nodes and prompts are unchanged. The commit message quantifies the goals: 75% fewer API calls (Cost), 60% faster processing (Performance), and hard iteration limits against infinite reasoning (Reliability).

1    wf.add_conditional_edges("agent", ...)   2   - wf.add_edge("tools", "agent") # always back to LLM   3   + wf.add_conditional_edges("tools",   4   + self._should_continue_after_tools,   5   + {"agent": "agent", "synthesize": "synthesize"})   6   + def _should_continue_after_tools(self, state):   7   + ok = (scratchpad.count("Observation:")   8   + - scratchpad.count('"error"'))   9   + if ok >= 2 or iteration >= 1:   10   + return "synthesize" # enough evidence   11   + if iteration > 5:   12   + return "synthesize" # hard limit   13   + return "agent"

Commit message (excerpt): “Optimize ReAct workflow API calls … Reduce OpenAI API calls by 75% (from 4–8+ to 1–2 calls per analysis); implement smart synthesis routing after sufficient tool results; …; 60% faster processing time; hard iteration limits to prevent infinite reasoning.”

Listing 4: #0760805 from chintamanil/cybershield: Introduce Termination Guard

Listing 5illustrates Rename Node in a chat assistant that classifies each incoming message and routes it to one of three handlers. The original graph registered the handlers as chatbot, other, and database, labels that neither say what each node does nor distinguish the three from one another. The refactoring renames the node functions and their graph identifiers to converse_with_fred_bot, handle_unsupported_function, and query_fred, and updates the routing table and tests accordingly; no node body or edge changes. Because the same labels are the categories the intent-classification prompt asks the model to emit, the rename changes what the LLM reads as well as what the developer reads, which is why we treat node and tool names as part of the model-facing interface (Understandability).

Commit message (excerpt): “Rename intent nodes for clarity: rename enum members and LangGraph nodes to converse/query/fallback terminology; align chat service routing and prompts with new intent labels; …”

1   - def chatbot_node(state: GraphState):   2   + def converse_with_fred_bot(state: GraphState):   3    ...   4   - def other_node(state: GraphState):   5   + def handle_unsupported_function(state: GraphState):   6    ...   7   - def database_node(state: GraphState):   8   + def query_fred(state: GraphState):   9    ...   10   - graph.add_node("chatbot", chatbot_node)   11   - ... # "other", "database"   12   + graph.add_node("converse_with_fred_bot_node",   13   + converse_with_fred_bot)   14   + ... # likewise for the other two nodes

Listing 5: #b79137f from unfoldingWord/fred-zulip-bot: Rename Node

### VII RQ2: How are these refactoring patterns and technical debt categories distributed across agent projects?

#### VII-A Motivation.

RQ1 identifies what refactoring patterns exist; this question asks how prevalent each is in practice. Frequency distributions reveal which pain points developers encounter most acutely and which transformations should be prioritized for automated support, and co-occurrence patterns provide co-change evidence about which agent components developers restructure together, informing the design of composite tooling. Such distributional evidence has shaped tool design for object-oriented systems [9, 19] but does not yet exist for LLM-based agents.

#### VII-B Approach.

From the 237 confirmed refactoring changes, we perform two analyses. (1) Frequency analysis: we count instances per refactoring type and dimension, compute the cumulative distribution, and decompose the five debt categories by dimension, using the type-to-debt mapping of Table II. (2) Co-occurrence analysis: for multi-refactoring changes, we enumerate all pairwise type combinations, which we interpret as co-change evidence that is suggestive of architectural coupling between the corresponding components.

#### VII-C Results.

Table II presents the complete distribution.

Refactoring activity centers on restructuring agent workflows and making their execution durable: the two most frequent types, Introduce Graph Checkpointing and Extract Node, together account for a quarter of all instances. The most active dimension is Graph Structure (78 of 273 instances, 28.6%), followed by Execution Flow and State & Messages (66 each, 24.2%), Persistence Layer (44, 16.1%), and Model & Tool Configuration (19, 7.0%). With Introduce Graph Checkpointing (36, 13.2%), developers retrofit persistence so that a long agent run survives a crash or restart instead of losing all accumulated state; with Extract Node (32, 11.7%), they decompose overloaded nodes into single-responsibility units wired through explicit edges. The prominence of these two types suggests that as agent projects mature, the dominant maintenance concerns shift from getting the agent to work toward making it robust and modular.

Refactoring activity is heavily concentrated: five types account for roughly half of all instances. The top three types, which include Introduce Async Invocation (26), account for 94 instances (34.4%), and the top five for 134 (49.1%); fifth place is shared by Introduce Termination Guard and Move Message Accumulation Logic to State with 18 instances each, and counting both brings six types to 152 instances (55.7%). The cumulative distribution crosses the 80% threshold at the eleventh type, leaving seven types that together contribute only 45 instances (16.5%), down to Rename Tool (5) and Introduce Model Fallbacks (3). Automated detection and recommendation tools that target just the top five types would therefore already cover about half of the maintenance activity we observed.

Fig. 3: Co-occurrence of refactoring types in the 237 confirmed changes.
Each cell gives the number of changes that contain both types; labels are
colored by taxonomy dimension.

Most changes apply a single refactoring, but a meaningful minority bundle several, providing co-change evidence of coupling between agent components. Of the 237 changes, 205 (86.5%) apply a single refactoring, 28 (11.8%) apply two, and 4 (1.7%) apply three, an average of 1.15 instances per change. Among the 32 multi-refactoring changes (Figure 3), two pairs tie as most frequent (4 occurrences each), and both are consistent with a structural change in one dimension prompting a coordinated change in another. Extract Node + Introduce Parallel Execution reads as a cascading pair: once a monolithic node is decomposed into independent single-responsibility nodes, those nodes become eligible to run concurrently and are wired for parallel dispatch in the same change. Introduce Graph Checkpointing + Move Message Accumulation Logic to State couples durability with state design: a checkpointer persists whatever the state holds, which gives developers a reason to move message accumulation out of node-local code and into the shared, reducer-merged state. More broadly, cross-dimension pairs outnumber within-dimension pairs (25 vs. 15), but most of them fall into two pairings: Execution Flow with Graph Structure (10) and Persistence Layer with State & Messages (8). Pairs that connect one of these clusters to the other are less common (6 of the 40 pairs), and Model & Tool Configuration co-occurs with another dimension only once.

Developers refactor agents to control complexity and failures first, and cost and speed second: Maintainability (41.4%) and Reliability (38.1%) dominate the debt addressed.
Table III shows that 113 of the 273 instances (41.4%) have a type that addresses Maintainability and 104 (38.1%) one that addresses Reliability, ahead of Performance (89, 32.6%), Cost (46, 16.8%), and Understandability (27, 9.9%). The primary motivation for restructuring agent code thus appears to be not optimization but keeping the growing system modular and robust under composition: as agents grow from single-node prototypes to multi-agent graphs, the structural assumptions that were adequate at smaller scale (monolithic nodes, node-local state, non-recoverable execution) cease to hold, and developers restructure them before turning to performance or cost concerns. Most instances address a single debt category (185, 67.8%), while 70 (25.6%) address two and 18 (6.6%) address three; the multi-debt types are those where one mechanism serves several goals at once, such as Trim or Summarize Context (cost and performance) and Introduce Termination Guard (cost, performance, and reliability).

Each part of an agent carries its own kind of debt: graph structure is refactored for maintainability (79%), execution flow for performance (100%), and persistence for reliability (82%). Graph Structure is almost purely about maintainability (62 of its 78 instances, 79%), with understandability covering the rest (16, 21%). All Execution Flow types are associated with performance (66 of 66 instances), with cost and reliability as secondary concerns in the termination-guard cases (18 each, 27%). Persistence Layer is dominated by reliability (36 of 44, 82%). State & Messages mixes maintainability (51 of 66, 77%) with reliability (36, 55%). Only Model & Tool Configuration, the smallest dimension (19 instances), has no single dominant debt: reliability (14, 74%), understandability (11, 58%), and cost (5, 26%) all feature.

### VIII RQ3: To what extent do agent-specific refactorings repay the technical debt they target?

#### VIII-A Motivation

RQ1 and RQ2 establish which refactorings developers apply to agent code, how often, and which technical debt each is meant to repay. Because we recover the debt categories from developers’ stated motivations, this link captures intent, and intent does not guarantee effect: research on classical refactoring has shown that refactorings do not necessarily improve the quality attributes they target [20, 24]. For agent code, to our knowledge, such evidence is missing. RQ3 therefore asks whether the refactorings identified in RQ1–RQ2 produce the improvements implied by the debt they target while preserving the agent’s externally observable behavior.

#### VIII-B Approach

Evaluating repayment requires observing each debt where its consequences manifest. Performance and Cost debt materialize at runtime through latency and monetary expenditure, and are evaluated through controlled execution of real projects; Maintainability debt manifests in structural properties of the agent’s graphs, nodes, and shared state, and is evaluated through paired structural analysis of validated corpus changes; Reliability debt becomes visible when faults such as crashes, provider outages, non-terminating loops, or concurrent state updates occur, and is evaluated through controlled fault injection; and Understandability debt concerns the effort required to comprehend orchestration code and its model-facing abstractions, and is evaluated through blinded pairwise judgments of real before/after pairs.

#### VIII-C RQ3.1: Performance and Cost

#### VIII-C1 Approach

The six refactoring types that target Performance or Cost change how much model computation an agent performs, when it occurs, or which model performs it, so their effect is observable only at run time. We therefore execute the before and after versions of real projects under controlled conditions.

Subjects.
The validated corpus contains 94 instances of the six types. To attribute measured differences to individual refactorings, we considered the 68 changes containing exactly one refactoring instance, of which 62 remained publicly retrievable. Within each type, we ranked candidates by feasibility using repository and change attributes. Declared Python dependencies, a container recipe, and a framework entry point increased the score, while larger changes reduced it. We began with the three highest-ranked candidates. When a candidate could not be built or run, or when validation showed that the target refactoring could not be isolated or exercised, we considered the next candidate in rank order. We continued until three candidates per type passed these checks, yielding 18 projects with one refactoring each (14 commits and four pull requests).

Versions.
For each subject, the before version is the parent of the refactoring commit (or the merge base of the pull request), and the after version adds only the hunks that implement the refactoring, so that unrelated edits in the same change cannot affect the comparison.

Execution environment.
Both versions run in the same container image, built from the project’s dependency specification, with external services replaced by local stubs. A gateway routes all model calls to one of two model families, OpenAI GPT-4o (gpt-4o-2024-11-20) or Meta Llama-3.3-70B-Instruct, forces temperature t=0t{=}0, and records token usage, cost, and latency; for Difficulty-Based Model Routing, calls that request a smaller model are mapped to GPT-4o-mini or Llama-3.1-8B-Instruct. Every run starts from a fresh container, so no state or cache carries over between runs.

Procedure.
Each subject is exercised with inputs taken from the project’s tests, examples, and documentation that reach the refactored code path. Each input is executed three times on each version under each model, that is, twelve runs per input.

Metrics.
Latency is the end-to-end time from input submission to final output, and cost the monetary cost of all model calls, computed from the tokens each call consumes and the provider’s per-token prices. Output quality serves as the check on behavior preservation: because outputs vary even at temperature zero, exact equality is not meaningful, so an LLM judge (Claude Opus, claude-opus-5-5) receives the task and the anonymized before and after responses, in an order fixed by a hash of the pair, and scores each independently from 1 to 5 for relevance, completeness, and correctness [38].

Analysis.
For each subject and model, we average the three repetitions of each input and compare the paired before/after means using the percentage change with a 95% bootstrap confidence interval (10,000 resamples), the exact Wilcoxon signed-rank test [39], and Cliff’s δ [40]; the coefficient of variation across repetitions quantifies run-to-run noise. Because a subject has only two to six inputs, we also pool the relative changes of all inputs of a refactoring type, separately per model, and repeat each pooled test while leaving out one subject at a time. We judge repayment on effect size, consistency across inputs, type-level evidence, and agreement between the two model families [41].

TABLE IV: Performance and Cost results for the 18 subjects on the matched expected-behaviour runs. nn: inputs analyzed, with the before/after runs per model. Δ and Δ: change of the mean over inputs (negative = improvement), with raw means in parentheses; green: a targeted metric whose mean decreased. Quality: the judge’s mean score (1–5), before→after. Average: mean of the subjects’ percentage changes, with the type’s pooled number of inputs; its quality is averaged over all of the type’s judged pairs. Inferential statistics are in Table V.

| Project |
| nn (runs) |
| Δ (%) |
| Δ (%) |
| Quality (B→A) |
| GPT-4o |
| Llama-70B |
| GPT-4o |
| Llama-70B |
| GPT-4o |
| Llama-70B |
| R1: Introduce Async Invocation |
| affiliate |
| 6 (17/18) |
| –13.7 (48.5→41.9s) |
| –2.2 (105→103s) |
| +2.2 ($0.057→$0.059) |
| –2.8 ($0.0022→$0.0022) |
| 3.92→3.92 |
| 3.71→3.80 |
| biostat |
| 6 (16/16) |
| –34.5† (13.3→8.7s) |
| –13.8† (24.9→21.5s) |
| –2.4 ($0.016→$0.015) |
| –1.4 ($0.00046→$0.00046) |
| 1.12→1.10 |
| 1.88→1.83 |
| tarka |
| 6 (18/18) |
| –50.2† (7.3→3.7s) |
| –36.1† (7.5→4.8s) |
| –5.5 ($0.018→$0.017) |
| –0.0 ($0.0028→$0.0028) |
| 4.74→4.72 |
| 3.22→3.28 |
| Average |
| 18 |
| –32.8 |
| –17.4 |
| –1.9 |
| –1.4 |
| 3.42→3.41 |
| 3.01→3.05 |
| R2: Introduce Parallel Execution |
| b2b-leads |
| 6 (17/17) |
| –80.8 (59.7→11.5s) |
| –61.9 (231→88s) |
| –0.1 ($0.305→$0.304) |
| –0.8 ($0.054→$0.053) |
| 3.29→3.33 |
| 2.77→2.77 |
| news_feed |
| 5 (15/15) |
| –75.1 (12.6→3.1s) |
| –71.3 (31.0→8.9s) |
| +0.1 ($0.038→$0.038) |
| +0.0 ($0.0063→$0.0063) |
| 4.40→4.40 |
| 4.27→4.27 |
| questfoundry |
| 3 (5/7) |
| –40.6 (8.7→5.2s) |
| –41.8 (8.2→4.8s) |
| –16.5 ($0.088→$0.074) |
| n/mb |
| 3.60→3.60 |
| 2.33→2.33 |
| Average |
| 14 |
| –65.5 |
| –58.3 |
| –5.5 |
| –0.4 |
| 3.78→3.80 |
| 3.39→3.39 |
| R3: Introduce Termination Guard |
| cybershield |
| 6 (18/18) |
| –77.8 (28.2→6.3s) |
| –85.8 (54.5→7.7s) |
| –87.1 ($0.069→$0.0089) |
| –94.8 ($0.013→$0.00069) |
| 2.93→3.02 |
| 3.22→3.00 |
| evangelista |
| 3 (9/9) |
| –76.4 (55.5→13.1s) |
| –71.5 (68.4→19.5s) |
| –72.7 ($0.081→$0.022) |
| –73.2 ($0.018→$0.0047) |
| 1.00→5.00 |
| 1.00→4.67 |
| rymovac |
| 4 (9/6) |
| –38.9 (43.1→26.3s) |
| –33.8 (83.0→55.0s) |
| –37.4 ($0.071→$0.044) |
| –20.6 ($0.0019→$0.0015) |
| 1.00→4.00 |
| 1.00→1.50 |
| Average |
| 13 |
| –64.4 |
| –63.7 |
| –65.8 |
| –62.9 |
| 2.08→3.73 |
| 2.29→3.29 |
| R4: Trim or Summarize Context |
| Erofaxxx |
| 4 (11/10) |
| –14.4 (22.6→19.3s) |
| +5.5 (48.0→50.6s) |
| –38.6 ($0.394→$0.242) |
| –35.3 ($0.137→$0.089) |
| 3.80→3.33 |
| 3.07→3.10 |
| FAIRiAgent |
| 2 (6/3) |
| –1.8 (106→104s) |
| –7.9 (489→450s) |
| –13.2 ($1.176→$1.021) |
| –32.9 ($2.020→$1.356) |
| 3.78→4.11 |
| 3.56→3.44 |
| kraya |
| 4 (12/12) |
| –4.5 (9.1→8.7s) |
| –5.3 (17.8→16.9s) |
| –12.6 ($0.046→$0.040) |
| –2.9 ($0.016→$0.016) |
| 4.47→4.33 |
| 4.47→4.69 |
| Average |
| 10 |
| –6.9 |
| –2.5 |
| –21.5 |
| –23.7 |
| 4.12→3.91 |
| 3.80→3.91 |
| R5: Introduce Query Cache |
| cric-insights |
| 6 (18/18) |
| –65.5 (10.0→3.4s) |
| –70.0 (19.0→5.7s) |
| –66.5 ($0.018→$0.0062) |
| –66.6 ($0.0023→$0.00078) |
| 4.22→4.20 |
| 4.04→4.04 |
| index |
| 6 (18/18) |
| –47.3 (5.0→2.6s) |
| –45.5 (10.1→5.5s) |
| –53.0 ($0.074→$0.035) |
| –52.9 ($0.022→$0.010) |
| 4.93→4.93 |
| 4.44→4.41 |
| RAGents |
| 5 (15/15) |
| –46.4 (16.0→8.6s) |
| –51.4 (28.7→14.0s) |
| –48.1 ($0.026→$0.013) |
| –49.2 ($0.0044→$0.0022) |
| 4.67→4.67 |
| 4.60→4.60 |
| Average |
| 17 |
| –53.0 |
| –55.6 |
| –55.9 |
| –56.2 |
| 4.60→4.59 |
| 4.35→4.33 |
| R6: Difficulty-Based Model Routinga |
| culi |
| 5 (15/15) |
| –4.3 (4.8→4.6s) |
| –70.1 (7.4→2.2s) |
| –82.4 ($0.0092→$0.0016) |
| –81.3 ($0.0015→$0.00028) |
| 4.82→4.80 |
| 4.33→3.80 |
| erp-chatbot |
| 3 (9/9) |
| –74.5 (2.8→0.7s) |
| –84.3 (5.3→0.8s) |
| –82.2 ($0.0043→$0.00076) |
| –74.1 ($0.00073→$0.00019) |
| 1.67→4.52 |
| 1.67→4.56 |
| squire |
| 5 (15/15) |
| –51.1 (3.1→1.5s) |
| –74.5 (2.3→0.6s) |
| –98.9 ($0.041→$0.00044) |
| –98.2 ($0.0072→$0.00013) |
| 4.67→4.20 |
| 4.20→4.20 |
| Average |
| 13 |
| –43.3 |
| –76.3 |
| –87.8 |
| –84.5 |
| 4.03→4.50 |
| 3.67→4.13 |
• 
† Makespan of three concurrent requests, the workload specified for these two subjects before any run.

a 
Easy requests go to the family’s small model (GPT-4o-mini in GPT-4o runs, Llama-3.1-8B-Instruct in Llama runs); erp-chatbot routes simple requests past its LLM intent parser altogether.

b 
Not measured: during these runs the endpoint returned many calls without token usage, so their cost is not captured.

TABLE V: Inferential statistics for the targeted metrics of Table IV, per subject and model (G = GPT-4o, L = Llama-3.3-70B): exact Wilcoxon signed-rank pp on the paired input means / Cliff’s δ. Pooled: exact Wilcoxon signed-rank pp on the relative changes of all of the type’s inputs (inputs improved / inputs). ∗p<0.05\^{*}p{<}0.05.

| Project |
| nn |
| pGlatp\^{lat}\_{G} / δGlat\^{lat}\_{G} |
| pLlatp\^{lat}\_{L} / δLlat\^{lat}\_{L} |
| pGcostp\^{cost}\_{G} / δGcost\^{cost}\_{G} |
| pLcostp\^{cost}\_{L} / δLcost\^{cost}\_{L} |
| R1 (targeted: latency) |
| affiliate |
| 6 |
| .312 / –0.17 |
| .844 / +0.00 |
| — |
| — |
| biostat |
| 6 |
| .031∗ / –0.72 |
| .438 / –0.17 |
| — |
| — |
| tarka |
| 6 |
| .031∗ / –1.00 |
| .031∗ / –0.78 |
| — |
| — |
| pooled |
| 18 |
| <<.001∗ (16/18) |
| .034∗ (14/18) |
| — |
| — |
| R2 (targeted: latency) |
| b2b-leads |
| 6 |
| .031∗ / –1.00 |
| .031∗ / –1.00 |
| — |
| — |
| news_feed |
| 5 |
| .062 / –1.00 |
| .062 / –0.92 |
| — |
| — |
| questfoundry |
| 3 |
| .250 / –0.56 |
| .250 / –1.00 |
| — |
| — |
| pooled |
| 14 |
| <<.001∗ (14/14) |
| <<.001∗ (14/14) |
| — |
| — |
| R3 (targeted: latency + cost) |
| cybershield |
| 6 |
| .031∗ / –1.00 |
| .031∗ / –1.00 |
| .031∗ / –1.00 |
| .031∗ / –1.00 |
| evangelista |
| 3 |
| .250 / –1.00 |
| .250 / –1.00 |
| .250 / –1.00 |
| .250 / –1.00 |
| rymovac |
| 4 |
| .125 / –1.00 |
| .125 / –0.75 |
| .125 / –1.00 |
| .125 / –1.00 |
| pooled |
| 13 |
| <<.001∗ (13/13) |
| <<.001∗ (13/13) |
| <<.001∗ (13/13) |
| <<.001∗ (13/13) |
| R4 (targeted: latency + cost) |
| Erofaxxx |
| 4 |
| .125 / –0.38 |
| .875 / –0.12 |
| .125 / –0.50 |
| .125 / –0.50 |
| FAIRiAgent |
| 2 |
| 1.0 / +0.00 |
| 1.0 / +0.00 |
| 1.0 / –0.50 |
| .500 / –1.00 |
| kraya |
| 4 |
| .625 / –0.12 |
| .625 / –0.12 |
| .125 / –0.50 |
| .875 / –0.12 |
| pooled |
| 10 |
| .160 (8/10) |
| .770 (6/10) |
| .004∗ (9/10) |
| .014∗ (9/10) |
| R5 (targeted: latency + cost) |
| cric-insights |
| 6 |
| .031∗ / –1.00 |
| .031∗ / –0.94 |
| .031∗ / –1.00 |
| .031∗ / –0.89 |
| index |
| 6 |
| .031∗ / –0.89 |
| .031∗ / –0.83 |
| .031∗ / –0.83 |
| .031∗ / –0.83 |
| RAGents |
| 5 |
| .062 / –0.92 |
| .062 / –0.84 |
| .062 / –1.00 |
| .062 / –1.00 |
| pooled |
| 17 |
| <<.001∗ (17/17) |
| <<.001∗ (17/17) |
| <<.001∗ (17/17) |
| <<.001∗ (17/17) |
| R6 (targeted: cost) |
| culi |
| 5 |
| — |
| — |
| .062 / –0.84 |
| .062 / –0.84 |
| erp-chatbot |
| 3 |
| — |
| — |
| .250 / –1.00 |
| .250 / –1.00 |
| squire |
| 5 |
| — |
| — |
| .062 / –1.00 |
| .062 / –1.00 |
| pooled |
| 13 |
| — |
| — |
| <<.001∗ (13/13) |
| <<.001∗ (13/13) |

#### VIII-C2 Results

Table IV reports the per-subject measurements, and Table V reports the corresponding inferential statistics.

Concurrency refactorings (R1,R2) cut latency by up to 80.8% under GPT-4o and 71.3% under Llama without materially affecting cost or output quality; parallel execution yields consistent gains, whereas asynchronous invocation pays off primarily under concurrent workloads.
Introduce Parallel Execution produced large and consistent gains, with all 14 inputs improving under both models (pooled p<0.001p{<}0.001); the largest occurred in b2b-leads, where a sequential loop was replaced with bounded concurrent execution. The benefit of Introduce Async Invocation was more conditional. In tarka and biostat, moving blocking work off the event loop reduced the makespan of three concurrent requests by 13.8–50.2%, while single-request latency changed little; three of the four makespan reductions had 95% bootstrap intervals excluding zero, the exception being biostat under Llama. In affiliate, the observed reductions remained within run-to-run variation. Pooled, R1 reduced latency on 16 of 18 inputs under GPT-4o (p<0.001p{<}0.001) and 14 of 18 under Llama (p=0.034p{=}0.034). Thus, asynchronous invocation does not make the underlying operation faster; it reduces latency when blocking operations would otherwise serialize concurrent requests. Across R1 and R2, cost stayed within 6% in every comparison but one (questfoundry under GPT-4o, −16.5%-16.5\%) and output quality differed by at most 0.1 points.

Introduce Termination Guard (R3) cuts latency by up to 85.8% and cost by up to 94.8%; preserving output quality depends on whether the agent has gathered sufficient information when the guard terminates execution.
In evangelista, the unguarded refinement loop never terminated on the targeted inputs and was stopped by our harness after 67 model calls, so the measured savings are lower bounds, and quality increased because the guarded agent produced an answer whereas the unguarded one did not. In rymovac, limiting a drafting loop to five iterations recovered a completed poem under GPT-4o (1.00→4.00), but under Llama often stopped before the model had converged (1.00→1.50). In cybershield, routing to synthesis after sufficient tool observations reduced model calls by 83–87% at comparable average output quality; when the first tool round had not yet collected the required evidence, however, the guard produced incomplete reports that later unguarded iterations recovered. Across R3, all 13 analyzed inputs improved in both latency and cost under both models (pooled p<0.001p{<}0.001).

Introduce Query Cache (R5) consistently repays Performance and Cost debt, reducing latency by 45.5–70.0% and cost by 48.1–66.6% across subjects and models.
Each R5 workload contains repeated or near-duplicate requests that exercise the caching behavior for which the refactoring was introduced. All 17 inputs became both faster and cheaper under both model families (all pooled p<0.001p{<}0.001), with the largest gains in cric-insights, and judge scores changed by at most 0.04 points. The magnitude of repayment depends on workload reuse: when requests do not recur, the cache cannot eliminate model calls and contributes only its lookup overhead.

Trim or Summarize Context (R4) reduces cost by up to 38.6%, but yields no consistent latency improvement; its benefit scales with the amount of removable context and depends on preserving information needed by later steps.
Trimming reduces the context reprocessed on subsequent model calls, and 9 of 10 inputs became cheaper under each model (p=0.004p{=}0.004 and p=0.014p{=}0.014). The size of the saving reflects how much context can be removed: Erofaxxx accumulates large tool outputs (35.3–38.6%), whereas kraya’s short conversations leave little history to prune (2.9–12.6%). These savings did not translate into consistent latency reductions (p=0.16p{=}0.16 and p=0.77p{=}0.77): trimming reduces input-token processing, while end-to-end latency also includes output generation and other execution costs. The only latency increase, Erofaxxx under Llama, was driven by one run in which the model took a longer execution path (30 model calls versus 19 in the other repetitions); excluding this run, latency decreased by 6%. Quality moved in both directions: the judge’s mean score fell by 0.47 points for Erofaxxx under GPT-4o and rose by 0.33 for FAIRiAgent under GPT-4o, while the other four subject–model pairs stayed within a quarter of a point. Trimming preserves the response only when the removed context is not needed by later steps.

Difficulty-Based Model Routing (R6) delivers the largest cost reductions in the study, 74.1–98.9%, but preserving output quality depends on whether the cheaper route can handle the requests assigned to it.
All 13 R6 inputs became cheaper under both model families (pooled p<0.001p{<}0.001): culi routed simple requests to a smaller model, squire’s fast lane replaced a planning-and-tool loop with a single small-model call, and erp-chatbot bypassed its LLM intent parser for selected requests. Latency also decreased when routing eliminated multiple calls or substituted a faster path, although this was not the targeted debt. Quality was not uniformly preserved: culi remained stable with GPT-4o but declined with Llama (4.33→3.80; p=0.002p{=}0.002), and squire omitted a required rule on one input, whereas erp-chatbot’s quality improved because bypassing its original intent parser avoided unnecessary clarification requests. Thus, routing consistently repays Cost debt when requests take the cheaper path, but its quality impact depends on the capability of that path.

The improvements in targeted Performance and Cost outcomes are large and consistent across refactoring types.
Of the 54 subject–model comparisons of a targeted latency or cost metric (Table V), 53 improved, with a median improvement of 48.7% (43.7% over the 30 latency comparisons and 59.8% over the 24 cost comparisons) against a median run-to-run variation of 6.7%. Effects were large (median |δ|=0.92||=0.92), and 44 comparisons had 95% bootstrap intervals excluding zero. At the type level, 16 of 18 pooled tests were significant; all 16 survive the Benjamini–Hochberg correction [42], 14 survive the stricter Holm correction [43], and 13 remain significant when any one subject is removed. The exceptions all concern the latency of Trim or Summarize Context, which the catalog associates with both Performance and Cost (Table II): its two pooled latency tests were not significant, and it accounts for the one comparison that did not improve (Erofaxxx under Llama, +5.5%+5.5\%), so the evidence supports repayment of Cost debt but only weakly that of Performance debt.

Refactoring repays Performance and Cost debt consistently across model families, suggesting that its runtime effects are largely model-independent.
Among subject–metric pairs measured under both models, 26 of 27 changed in the same direction, with percentage changes differing by 7.2 points on average; the sole disagreement was Erofaxxx’s latency. This agreement reflects where the evaluated refactorings act: they primarily alter the orchestration around model calls rather than the model computation itself. Whether the refactored mechanism is triggered and whether output quality is preserved can nevertheless depend on the model: Difficulty-Based Model Routing produced similar cost savings across model families, yet routing to the smaller model preserved quality under GPT-4o but degraded it under Llama.

#### VIII-D RQ3.2: Maintainability

#### VIII-D1 Approach

The seven Maintainability-targeting refactorings change the internal organization of agent code, not its runtime behavior, so we assess repayment by comparing structural properties of the before and after source code.

Subjects.
Structural measurement requires no execution, so we analyze every validated instance of the seven types (113 instances), excluding 28 that modify no Python code and four whose repositories are no longer public, which leaves 81 instances from 76 repositories. As in RQ3.1, the after version is the before version plus only the edits that implement the refactoring.

Measurement.
For each version, we statically analyze the Python source to recover the agent’s structure: workflow graphs (StateGraph and prebuilt agents such as create_react_agent), their nodes and edges, the functions that implement the nodes, state schemas and reducers, message handling, and prompt construction. Measurement is restricted to the code affected by the refactoring, that is, the directories that contain the change and the graphs built or implemented there.

Metrics.
For each type, we define a metric that captures the structural property the refactoring is meant to improve, together with the direction in which it should move (Table VI). Each metric adapts an established maintainability attribute, such as size, modularity, or coupling, to an agent-specific construct [44, 45, 25]. For example, two modules are stamp-coupled when one passes the other a whole data structure although only some of its fields are needed [46]; a node that returns the entire state although it changed only a few fields is likewise tied to the complete state schema, so we measure Replace Full-State Return with State Delta by the number of full-state returns, which should decrease.

Analysis.
For each type, we test the paired before/after values of every instance in which the metric can be measured with the exact two-sided Wilcoxon signed-rank test [39] and report the number of instances in which the metric increases, decreases, or stays the same, together with paired Cliff’s δ, the proportion of instances that increase minus the proportion that decrease. We report unadjusted exact pp-values and state which results survive correction for multiple tests across the seven types [42, 43].

TABLE VI: RQ3.2 metrics and results on the 81 isolated refactorings. Expected: predicted direction; nn: instances in which the metric is defined in both versions; +/−/=+/-/=: instances in which it increases, decreases, or stays the same; δ: paired Cliff’s δ; pp: exact Wilcoxon signed-rank test, ∗p<0.05\^{*}p{<}0.05.

| Type |
| Metric: what is counted |
| Classical attribute |
| Expected |
| nn |
| Median |
| +/−/=+/-/= |
| δ |
| pp |
| Extract Node |
| Mean node size: mean non-blank lines of the functions that implement nodes |
| Unit size [45]; Long Function [8] |
| ↓ |
| 19 |
| 40.0→29.7 |
| 4/14/1 |
| −-0.53 |
| 0.007∗ |
| Inline Node |
| Graph size: nodes plus edges of the workflow graph |
| System size [45] |
| ↓ |
| 11 |
| 12→12 |
| 0/10/1 |
| −-0.91 |
| 0.002∗ |
| Extract Sub-Agents |
| Agent graphs: workflow graphs and prebuilt agents |
| Modularity [44] |
| ↑ |
| 11 |
| 1→2 |
| 7/1/3 |
| ++0.55 |
| 0.039∗ |
| Largest-graph share: share of the agent’s nodes in its largest graph |
| Component balance [47] |
| ↓ |
| 9 |
| 1.00→0.56 |
| 0/7/2 |
| −-0.78 |
| 0.016∗ |
| Move Message Accumulation |
| Reducer fields: state fields declared with a reducer |
| Move Function [8] |
| ↑ |
| 10 |
| 0→1 |
| 8/0/2 |
| ++0.80 |
| 0.008∗ |
| Unreduced share: share of the state’s list fields without a reducer |
| Feature Envy [8] |
| ↓ |
| 8 |
| 0.73→0.19 |
| 0/6/2 |
| −-0.75 |
| 0.031∗ |
| Replace Full-State Return |
| Full-state returns: node returns of the whole state |
| Stamp coupling [46] |
| ↓ |
| 7 |
| 3→0 |
| 0/5/2 |
| −-0.71 |
| 0.062 |
| Generalize Agent Messages |
| Typed handling: constructions of LangChain message classes and isinstance checks |
| Replace Primitive with Object [8] |
| ↑ |
| 5 |
| 2→3 |
| 3/0/2 |
| ++0.60 |
| 0.25 |
| Introduce Prompt Template |
| Hand-built prompts: string-building expressions used as a prompt |
| Information hiding [48] |
| ↓ |
| 7 |
| 2→0 |
| 0/4/3 |
| −-0.57 |
| 0.125 |

#### VIII-D2 Results

Maintainability refactorings deliver the structural improvements they aim for: nodes shrink by a quarter, monolithic agents split in two, and graphs become smaller.
Table VI reports the results for the 81 isolated refactorings. Overall, the first metric reported for a type moves in the expected direction in 51 of the 70 instances in which it is defined (72.9%). Extract Node reduced mean node size in 14 of 19 instances (p=0.007p=0.007), and Inline Node reduced graph size in 10 of 11 instances and increased it in none (p=0.002p=0.002); its median is unchanged (12 elements) because the reductions are small relative to the spread of graph sizes. Extract Sub-Agents increased the number of agent graphs in 7 of 11 instances (p=0.039p=0.039), and Move Message Accumulation Logic to State added state reducers in 8 of 10 instances and removed them in none (p=0.008p=0.008). The results for Inline Node, Extract Node, and Move Message Accumulation Logic to State survive both the Holm and the Benjamini–Hochberg correction across the seven types; that for Extract Sub-Agents does not. The three less frequent types move in the same direction: full-state returns, hand-built prompts, and type-aware handling changed as intended in 5 of 7, 4 of 7, and 3 of 5 instances, and in no instance the other way. With so few changing instances, their tests cannot reach p<0.05p<0.05 (p=0.062p=0.062, 0.1250.125, and 0.250.25), so this evidence is directional.

Developers reorganize agents step by step rather than rebuild them: the original graph keeps about half of the nodes instead of all of them, and state fields without a reducer fall from 73% to 19%.
After Extract Sub-Agents, the original graph usually remains, with part of its responsibilities moved into new sub-agent graphs: the share of nodes in the largest graph decreased in 7 of 9 measurable instances (δ=−0.78=-0.78; p=0.016p=0.016). Move Message Accumulation Logic to State shows the same pattern: it does not always give every list field a reducer, but the share of fields without one fell in 6 of 8 instances (δ=−0.75=-0.75; p=0.031p=0.031).

#### VIII-E RQ3.3: Reliability

#### VIII-E1 Approach

Reliability refactorings are intended to change how an agent behaves in the presence of a fault. We therefore inject the same fault into the before and after versions of a project and compare the resulting failure behavior.

Scope.
Four of the eight types associated with Reliability target a failure mode that can be injected identically into both versions: process crashes (Introduce Graph Checkpointing), provider outages (Introduce Model Fallbacks), non-terminating loops (Introduce Termination Guard), and concurrent state updates (Move Message Accumulation Logic to State). Among the remaining four, Rename Tool is associated with reliability through tool selection, which is assessed in Section VIII-F. For Generalize Agent Messages, Replace Full-State Return with State Delta, and Extract Tool Schema, the targeted faults depend on the data that an agent receives and would require a project-specific fault model; their reliability association is not evaluated in this study.

Subject selection.
As in RQ3.1, candidate projects of each type are considered in decreasing order of feasibility score, and the first three that can be built and executed are retained. For Introduce Graph Checkpointing, the selected subjects cover both persistent and in-memory checkpoint stores; for Introduce Model Fallbacks, the corpus contains only two Python implementations. The resulting test bed comprises 11 projects, each exercised with three inputs extracted from the project’s tests, examples, and documentation.

Record and replay.
A fault introduced at a given step must affect the same execution point in every trial, which live model calls do not guarantee, because model outputs may vary even at temperature zero and thereby alter the execution path. For each input and version, we therefore execute the agent once with GPT-4o (t=0t{=}0), record every model response through the gateway, and replay the recorded responses during fault-injection trials. A single model is used because the injected faults concern the orchestration surrounding model calls rather than the content generated by the model.

Fault injection and predictions.
One failure mode is exercised per refactoring type. The expected before and after behavior was specified prior to the trials and refined for each subject on the basis of its implementation.

• 
Crash (Introduce Graph Checkpointing). The container is terminated while the agent awaits a model response and is then restarted. Execution resumes through the application’s native recovery mechanism when one is available; otherwise, the interrupted turn or task is resubmitted. Crashes are injected at every model call except the first and, for multi-turn conversations, between turns. Expected: with a persistent store, the original version starts over or loses its state and forgets earlier turns, whereas the refactored version resumes from the last completed step, with the fault-free output, and keeps earlier turns; with an in-memory store, both versions lose their state, because the crash wipes the store.

• 
Outage (Introduce Model Fallbacks). Calls to the primary model that are covered by the fallback are forced to fail with HTTP 503, HTTP 429, a timeout, or a refused connection, beginning either at the first protected call or midway through the execution. Expected: the original version fails; the refactored version completes on the backup model when the fallback catches the error, and fails otherwise.

• 
Endless loop (Introduce Termination Guard). A stub model repeatedly requests a further tool invocation or revision, such that the targeted loop cannot terminate without an explicit stopping condition. Expected: the original version runs until an outside limit stops it; the refactored version stops at the guard’s bound.

• 
Parallel writes (Move Message Accumulation Logic to State). Concurrent branches, added identically to both versions, update the refactored state field within the same execution step. Expected: the original version fails because concurrent writes are rejected; the refactored version completes because the reducer merges the writes.

Observed outcomes.
After a crash, we record whether the agent resumes from the point of interruption, restarts the task, or loses previously accumulated state; whether it completes with the fault-free output; and the number of model calls that are repeated. Under an outage, we record whether the run completes on the backup model, returns a degraded answer, fails, or hangs. For endless loops, we record the mechanism that terminates the execution and the number of model calls performed. Under parallel writes, we record whether the execution completes and how many of the concurrent updates are retained. Outcomes are reported per subject, fault, and version and compared against the predictions.

TABLE VII: RQ3.3 results for the 11 subjects: outcomes of the injected faults in the original (before) and refactored (after) versions.

| Project |
| Description |
| Fault |
| nn (trials) |
| before |
| after |
| Introduce Graph Checkpointing |
| protoPen |
| Security and pen-testing agent; SQLite store |
| Kill at call kk |
| 3 (7/9) |
| Turn re-sent; completes |
| Resumes at the interrupted call; completes |
| Restart between turns |
| 3 (6/6) |
| Keeps no history at all |
| Earlier turns preserved |
| Go-PR-Bot |
| Fixes GitHub issues in Go projects; SQLite store |
| Kill at call kk |
| 3 (20/20) |
| Restarts the run; completes |
| Resumes inside the graph (10); restarts at setup calls before it (10); completes |
| etendo |
| ERP copilot; SQLite store in process memory |
| Kill at call kk |
| 3 (33/33) |
| Turn re-sent; completes |
| Restarts in turn 1 (9); earlier turns lost later (24) |
| Restart between turns |
| 3 (6/6) |
| Keeps no history at all |
| Earlier turns lost |
| Introduce Model Fallbacks |
| Vertice |
| Gender-bias analysis of Spanish song lyrics |
| 503, 429, timeout, refused |
| 3 (24/24) |
| Degraded answer |
| Completes on the backup |
| hughes-ai |
| Lending-analytics assistant |
| 503, 429, timeout, refused |
| 3 (24/24) |
| Fails (18) or hangs (6) |
| As committed, fails before first model calla. Repaired: completes on backup under 429 (5); stops at step limit (1); fails (12) or hangs (6) under other errors |
| Introduce Termination Guard |
| evangelista |
| Corrective-RAG assistant |
| Endless loop |
| 3 (3/3) |
| Stopped by call budget (65 calls) |
| Stopped by guard (16 calls) |
| rymovac |
| Poem writer |
| Endless loop |
| 3 (3/3) |
| Recursion limit (41 calls) |
| Stopped by guard (27 calls) |
| cybershield |
| Multi-agent security analysis |
| Endless loop |
| 3 (3/3) |
| Existing cap (11 calls) |
| Stopped by guard (1 call) |
| Move Message Accumulation Logic to Stateb |
| competitionops |
| AI project manager |
| Parallel writes |
| 3 (15/15) |
| Fails: concurrent writes rejected |
| Completes; every update kept |
| bili-core |
| Compiler of multi-agent systems |
| Parallel writes |
| 3 (15/15) |
| Fails: concurrent writes rejected |
| Completes; field keeps 1 of 5 updates |
| geode |
| Rates media IP |
| Parallel writes |
| 3 (15/15) |
| Fails: concurrent writes rejected |
| Completes; every update kept |
a 
Once switched on, the committed fallback stops every run before the first model call, so no injected provider fault is reached; the reported fault trials use the repaired version.

b 
Parallel writers were added identically to both versions.

#### VIII-E2 Results

Table VII reports the fault-injection outcomes across the 11 subjects. In 9 of the 11 subjects (81.8%), the refactored version as committed improves the behavior under the injected fault; the exceptions are etendo and hughes-ai.

Introduce Graph Checkpointing enables an agent to resume interrupted execution after a crash, provided that the failure occurs within the checkpointed workflow and the checkpoint persists across process restarts.
In protoPen, the original agent restarted the interrupted turn, whereas the refactored version resumed from its persistent SQLite checkpoint at the interrupted model call and preserved earlier conversation turns across restarts. Go-PR-Bot similarly recovered from all crashes occurring inside the checkpointed workflow graph, but restarted when crashes occurred in setup code executed before the graph. In contrast, etendo stores its SQLite checkpoints in process memory; restarting the process erased them and prevented recovery across restarts.

Introduce Model Fallbacks allows execution to continue after provider failures, but only for failures handled by the fallback implementation.
In Vertice, the original version returned a degraded analysis when the guarded calls failed, whereas the refactored version switched to its backup provider and completed under all injected faults. hughes-ai exposed two limits, which we keep apart. As committed, the fallback could not execute: once switched on, it stopped every run before the first model call, so the refactoring as applied provided no protection and none of the injected faults was reached. To examine the mechanism the developer intended, we repaired that defect and ran the same faults against the repaired version (Table VII, note a): it switched to the backup under HTTP 429 but continued to fail or hang under the other fault classes, which its fallback logic does not handle.

Introduce Termination Guard prevents the targeted agent loop from running indefinitely.
Without the refactoring, evangelista continued until our external call budget, rymovac reached LangGraph’s recursion limit, and cybershield reached a looser cap already present in the workflow. With the refactoring, all three agents stopped at the bound introduced by the guard.

Move Message Accumulation Logic to State prevents concurrent-write failures, but preserving every update depends on the reducer’s merge semantics.
All three original versions failed because LangGraph rejected concurrent writes to the plain field, whereas all three refactored versions completed. The list-concatenating reducers in competitionops and geode preserved every concurrent update, whereas the shallow dictionary-merge reducer of bili-core retained only one of five updates on the shared field. This case also shows a risk that the refactoring introduces: a write that the framework used to reject with an error now succeeds, and under a merge function that keeps one value per key, four of the five updates are lost without any signal. The observed outcomes match the expected behavior stated above for every subject, with one exception: in one trial of the repaired hughes-ai version under HTTP 429, the fallback was activated but the backup model did not answer within the agent’s step limit.

#### VIII-F RQ3.4: Understandability

#### VIII-F1 Approach

Rename Node, Rename Tool, and Extract Tool Schema are intended to make agent code easier to understand. Static metrics are not suited to assessing this property, since identifier length and code size correlate poorly with perceived readability [49, 50]. We therefore rely on two instruments: a blinded pairwise comparison, in which judges indicate which version of a real before/after pair is easier to understand, and a tool-choice test, which examines whether renaming a tool alters the tool selected by the model that reads its name.

Subject selection.
We consider all validated corpus instances of the three types: 21 instances of the two renaming types and 6 of Extract Tool Schema. Three repositories are no longer public, which leaves 24 pairs: 15 Rename Node, five Rename Tool, and four Extract Tool Schema instances. As before, the after version consists of the before version plus only the edits that implement the refactoring.

Pairwise comparison.
The judges are LLM agents (Claude Opus), which we use as a proxy for developer judgment (Section X). A judge is shown the two versions of a pair side by side, labeled X and Y, and indicates which is easier to understand for a developer maintaining the agent (X, Y, or neither), together with a one-sentence justification. The judge is told only that both versions are intended to behave identically and differ in how parts of the code are named or defined, not which is the original, and starts from a fresh context, without knowledge of the study or of other judgments. Because LLM judges may favor a candidate according to its position [38, 51], every pair is presented in both orders: eight judges each assess 12 of the 24 pairs, such that every pair receives four judgments from four different judges, two for each presentation order (96 judgments in total).

Tool-choice test.
For the five Rename Tool pairs, we additionally examine whether the rename changes which tool the model calls. GPT-4o receives a user request together with the tools that the agent exposes to its model, and must call exactly one tool; where the tools are not bound to a model at the commit in question, the project’s tool list is used. The test comprises 90 requests, three for each of the 30 renamed tools, generated by an LLM agent (Claude Opus) from the tool definitions with the tool names hidden, so that no request contains a tool name; one author then verified manually that each request calls for the intended tool and no other. Each request is issued under the original and the new tool names, once with the tool descriptions and once with the names alone.

Metrics.
The preference score of a pair is the number of its judgments that prefer the refactored version minus the number that prefer the original, divided by four; it ranges from −1-1 to +1+1. Tool-choice accuracy is the number of requests for which the model calls the intended tool.

Analysis.
Preference scores are tested with the exact Wilcoxon signed-rank test, with paired Cliff’s δ as the effect size, separately for the renaming types and for Extract Tool Schema. The stability of the verdicts is characterized by the agreement among the four judgments of a pair (Krippendorff’s α [52]) and between its two presentation orders; since the four judgments originate from independent runs of a single model, α reflects the consistency of the judge’s verdicts rather than agreement among distinct raters. To identify the factors that determine a verdict, we examine the justifications given for the pairs on which all four judgments agree.

TABLE VIII: RQ3.4 results. Pairwise comparison: number of pairs whose judgments favor the refactored version, the original, or neither. Tool choice: requests (of 90) for which GPT-4o calls the intended tool under the original and the new names. pp: exact Wilcoxon signed-rank test; δ: paired Cliff’s δ.

| Measure |
| Result |
| pp |
| Cliff’s δ |
| Side by side: pairs preferring after / before / neither |
| Renames (20 pairs) |
| 7 / 10 / 3 |
| 0.53 |
| −-0.15 |
| Rename Node (15) |
| 6 / 8 / 1 |
| 0.58 |
| −-0.13 |
| Rename Tool (5) |
| 1 / 2 / 2 |
| 1.00 |
| −-0.20 |
| Extract Tool Schema (4) |
| 2 / 2 / 0 |
| 1.00 |
| −-0.00 |
| Tool choice: correct calls of 90, original→new names |
| With descriptions |
| 82→83 |
| 1.00 |
| −-0.00 |
| Names only |
| 81→81 |
| 1.00 |
| −-0.20 |

#### VIII-F2 Results

A rename improves understandability only when it is complete: renames carried through the surrounding code were preferred unanimously, whereas those that left the old vocabulary in place were rejected.
Across the 24 pairs, the judges prefer the refactored version in 9, the original in 12, and neither in 3 (Table VIII). The verdicts are stable: all four judgments agree for 21 pairs (Krippendorff’s α=0.87=0.87, above the 0.80 threshold for reliable data [52]), and 22 pairs receive the same verdict in both presentation orders. In the six renames preferred by all four judgments, the new name states what the step does or matches its sibling names and implementing function (e.g., recall→build_context, clarify→clarify_fields). The nine renames rejected by all four judgments were mostly incomplete: handlers, routing keys, state fields, and tests around the renamed element retained the old vocabulary; in the remaining cases, the new name was vaguer (push_to_feishu→publish) or promised more than the code does. The two schema extractions preferred unanimously are those that leave each tool defined in a single place. Because several of the studied renames are incomplete, no overall preference emerges for the renames (δ=−0.15=-0.15; p=0.53p=0.53), and the four schema pairs are split evenly (p=1.00p=1.00). This is consistent with prior work on naming: developers rarely choose the same name for the same entity [53], and what improves comprehension is consistency, with each concept carrying a single name [54].

A tool’s name can determine which tool the model selects for an individual request, but renaming tools for readability left overall tool-selection accuracy unchanged.
With the tool descriptions, the intended tool is called for 82 of the 90 requests under the original names and for 83 under the new ones; with the names alone, for 81 under either set (p=1.00p=1.00 in both settings). The rename changed the selected tool in only seven calls: in four, the new name corrected the selection (e.g., requests to display a file or to count the occurrences of a term were answered with a file-listing call under read_file and grep, but with the intended tool under Read and Grep); in three, only the original name led to the intended tool. Renaming for readability thus did not impair tool selection overall, which, with respect to our definition, constitutes evidence that Rename Tool preserved the contract of these agents. It does not demonstrate the improvement in tool selection with which the type is also associated (Table II), since accuracy was already high under the original names. Finally, because the judges are LLMs, these results do not rule out a benefit for developers; the comparison forms are released to support such a study.

### IX Discussion and Implications

This section interprets the results across the three research questions and derives their implications.

#### IX-A Applicability Conditions of Agent-Specific Refactorings

The results of RQ3 indicate that agent-specific refactorings largely achieve their intended improvement, although this improvement is contingent on specific conditions. We distinguish two types of conditions: a preservation condition, which must be satisfied for the refactored agent to continue honoring its contract, and a repayment condition, which must be satisfied for the refactoring to yield the improvement it targets. Table IX summarizes both conditions for each refactoring type evaluated in RQ3.1, RQ3.3, and RQ3.4. Certain conditions are inherent to the mechanism of the refactoring type and were satisfied by all subjects, whereas others emerged because at least one subject did not satisfy them. Three observations can be drawn from this analysis.

TABLE IX: Applicability conditions of the refactoring types evaluated in RQ3, and what was observed when a condition was not satisfied (—: none identified, or satisfied by all subjects).

| Type |
| Preservation condition |
| Repayment condition |
| Observed when unsatisfied |
| Performance and Cost (RQ3.1) |
| Introduce Async Invocation |
| — |
| Requests or operations overlap in time |
| Single-request latency largely unchanged |
| Introduce Parallel Execution |
| The parallelized steps are independent |
| Sequential steps dominate latency |
| — |
| Introduce Termination Guard |
| The bound is not reached before the agent has gathered sufficient information |
| The loop would otherwise overrun |
| Incomplete reports (cybershield); early termination (rymovac) |
| Trim or Summarize Context |
| The removed context is not required by later steps |
| Sufficient removable context accumulates |
| Lower output quality (Erofaxxx); marginal savings (kraya) |
| Introduce Query Cache |
| Requests sharing a cache entry warrant the same answer |
| Requests recur |
| — |
| Difficulty-Based Model Routing |
| The cheaper route can handle the requests assigned to it |
| Enough requests qualify for the cheaper route |
| Lower output quality (culi, squire) |
| Reliability (RQ3.3) |
| Introduce Graph Checkpointing |
| — |
| The store survives a process restart, and the failure occurs inside the checkpointed graph |
| State lost on restart (etendo); restart for crashes outside the graph (Go-PR-Bot) |
| Introduce Model Fallbacks |
| — |
| The fallback is reachable and handles the error class that occurs |
| Fallback not executed (hughes-ai) |
| Move Message Accumulation Logic to State |
| The reducer retains every concurrent update |
| Concurrent writers exist |
| One of five updates retained (bili-core) |
| Understandability (RQ3.4) |
| Rename Node, Rename Tool |
| The new name is at least as accurate a cue for the model |
| The rename is propagated to related identifiers, and the new name is not vaguer |
| Refactored version not preferred (nine renames) |
| Extract Tool Schema |
| — |
| Each tool is defined in a single place |
| Refactored version not preferred (two extractions) |
The conditions are not visible in the change. A persistent and an in-memory checkpointer, or a reducer that concatenates and one that overwrites, may differ in a single argument, while the capability of a routed model and the recurrence of requests are not expressed in the code at all. Inspection of a diff therefore cannot establish whether a condition holds; it has to be tested.

An unsatisfied condition does not raise an error. When a preservation condition is not met, the agent still produces an answer, faster and at lower cost. When a repayment condition is not met, the deficiency remains latent until the corresponding fault occurs. In both situations, no failure signals the problem to the developer.

The conditions distinguish agent-specific from classical refactoring. Classical preconditions are properties of the program and can be checked statically [18]. The conditions of Table IX depend on the workload, the model, and the deployment, that is, on the properties P1–P5 that characterize agent code (Section II-B). As in classical refactoring, a transformation applied outside its preconditions is not expected to preserve behavior; what differs for agents is that these preconditions must be validated empirically.

#### IX-B Refactoring Practice versus Measured Benefit

RQ2 and RQ3 answer different questions, and their comparison is informative. The types applied most frequently target maintainability and reliability, whereas the largest measured gains belong to types that are rare in the corpus: Difficulty-Based Model Routing and Introduce Query Cache together account for 13 of the 273 instances. Efficiency-oriented refactorings thus appear to be applied less often than their measured benefit would suggest. We see two plausible explanations. First, efficiency debt is less visible: a crash or an entangled graph demands attention, whereas an agent that consumes more tokens than necessary still returns a correct answer. Second, the types with the largest savings are also those whose preservation condition depends on the workload or the model, so that developers may reasonably hesitate to apply them without a means of verifying that condition.

#### IX-C Implications

For practitioners.
Three recommendations follow from our findings. First, the catalog can serve as a review checklist: its most frequent types (Table II) identify the structures that agent projects most often retrofit, and addressing them early avoids that effort. Second, a refactoring that targets a non-functional quality should be validated against its applicability condition rather than accepted on inspection of the change, since the conditions of Table IX are neither visible in a diff nor signalled by an error when unsatisfied. Third, efficiency-oriented refactorings merit more attention: model routing and query caching yielded some of the largest gains in our evaluation, yet are among the least applied types.

For tool builders.
Existing refactoring detectors operate on object-oriented program elements [32] and do not recognize transformations of graphs, state schemas, or model and tool bindings. The concentration of refactoring activity in a few types makes their detection and recommendation a tractable first objective. With respect to verification, several conditions are amenable to static analysis, such as an in-memory checkpointer where durability is intended or a state field written by parallel branches without a suitable reducer. The remaining conditions depend on runtime behavior; the before/after execution of RQ3.1 and the record-and-replay fault injection of RQ3.3 provide the basis for an automated regression-testing procedure for agent refactorings.

### X Threats to Validity

Construct validity.
Deciding whether a change is an agent-specific refactoring involves judgment, particularly for criterion T3. We mitigated this threat through independent labeling by three authors, blinding to the screening verdict, and consensus resolution (κ=0.87=0.87 for the decision and 0.830.83 for the type). The language-model screen never excludes a candidate, and the negative audit estimates its recall at 0.92; the refactorings it misses are nevertheless under-represented in the type frequencies of RQ1 and RQ2. The catalog retains only types observed in at least three changes from three projects and is therefore not exhaustive. Developer intent is only partly observable: Of the 237 refactoring changes, 125 state an intent; these contain 141 of the 273 refactoring instances (51.6%), while the remaining 132 (48.4%) were assigned an imputed intent. In RQ3, output quality and understandability are assessed by LLM judges; anonymization, independent scoring, and presentation in both orders ensure the consistency of these judgments, but not their agreement with human assessment. The structural metrics of RQ3.2 capture the targeted structural property, not maintainability as experienced by developers.

Internal validity.
Isolating a refactoring from the unrelated edits of its change is a manual step, and a residual edit could contribute to a measured difference. External services are replaced by local stubs, so that the measured latency reflects model calls and local computation only. Model outputs vary even at temperature zero, which we address by executing each input three times and reporting run-to-run variation (median 6.7%). In RQ3.3, record and replay fixes the model’s responses, the parallel writers were introduced by the experiment, and the hughes-ai fallback was evaluated both as committed and after a repair of our own.

External validity.
The corpus consists of open-source LangGraph projects retrieved through self-affirmed refactoring messages; unannounced refactorings, large industrial codebases, and other frameworks such as AutoGen [55] and CrewAI [56] may exhibit different patterns. RQ3 relies on 18 projects for the runtime evaluation and 11 for fault injection, with few inputs per subject and at most two model families; its results show what the refactorings achieve on real projects and are not population estimates. The reliability association of three types is not evaluated, and maintainability instances that modify no Python code are excluded from RQ3.2.

Conclusion validity.
With two to six inputs per subject, exact tests cannot reach conventional significance for most individual subjects. We therefore rely on type-level tests, leave-one-subject-out analyses, and agreement between model families, and report the results that survive correction for multiple comparisons. The type-level tests pool inputs from different subjects, which are not independent, and three maintainability types have only five to seven measurable instances.

### XI Conclusion and Future Work

This paper presented the first empirical study of refactoring in LLM-based agent systems. From a sampling frame of 36,293 candidate changes drawn from 14,585 LangGraph repositories, we manually validated a stratified sample of 800 candidates, confirmed 237 refactoring changes comprising 273 refactoring instances, and estimated that the frame contains 6,725 such changes. On this basis, we derived a catalog of 18 agent-specific refactoring types, organized into five architectural dimensions and associated with five categories of technical debt.

Three main conclusions emerge from our results. First, refactoring activity in agent code is concentrated on durable execution and on the structure of the workflow graph; the most frequently applied types address maintainability (41.4% of the instances) and reliability (38.1%) rather than performance or cost. Second, agent-specific refactorings largely repay the technical debt they target. Performance-targeting refactorings reduced latency by a median of 43.7%, and cost-targeting refactorings reduced monetary cost by a median of 59.8%. Maintainability refactorings improved the targeted structural metric in 72.9% of the instances, and 81.8% of the reliability refactorings improved failure behavior under fault injection. Third, these benefits hold under applicability conditions that depend on the workload, the model, and the deployment. As these conditions cannot be established by inspecting the change, they require empirical validation.
