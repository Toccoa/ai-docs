# 原文存档｜Safe Continuation in LLM Agents: Runtime and Tool-Contract Boundaries

> 来源：arXiv 2612.02524　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.02524
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

LLM agents increasingly act on stateful tools through runtimes that can retry, checkpoint, and recover. Yet once execution becomes uncertain, the next safe action may depend on distinctions that are no longer visible to the agent: a timeout can hide whether an external effect committed, a crash can erase invocation state, a stale read can invalidate a planned write, and a terminal report can disagree with the resulting world state. We ask where the guarantee needed for safe continuation should live: in model policy, the agent runtime, or the tool contract.

We formalize operational ambiguity as the case in which two execution histories require incompatible safe continuations but induce the same agent-visible observation. We then use a controlled interface-intervention framework that fixes the task, backend, fault, controller, and model while varying the operational semantics exposed or enforced at the agent-facing boundary. In a frozen three-model pooled analysis, selective discovery reduces exposed tool context by about 4,013 tokens while satisfying a recall non-inferiority criterion; resumable invocation and durable state each improve recovery by 1.00 on their matched failures; effect-aware interfaces reduce duplicate effects and unsafe commits by 0.569 and 0.500; and postcondition verification reduces incorrect terminal claims by 0.278. Mechanism-by-fault negative controls show that these effects are failure-specific rather than a generic benefit of a richer interface.

The broader evidence supports a responsibility-boundary view. Continuity mechanisms are stable across the evaluated models on their matched failures, whereas effect safety and terminal truth are more policy-sensitive. A frozen study of 82 public failure reports provides real-world grounding, and persistent SQLite plus live GitHub replications show that selected effects survive durable and remote-service boundaries. The results suggest a simple design principle: model policy can exploit operational semantics, but it cannot reliably reconstruct distinctions that the stack has erased; safe continuation therefore depends on preserving or enforcing the right distinction at the layer that owns it.

Keywords: LLM agents, tool use, software reliability, runtime semantics, tool contracts, fault injection, distributed systems.

### 1 Introduction

A tool call can be valid and still leave an autonomous agent unable to determine what to do next. Suppose a side-effecting request reaches a service and commits, but the response is lost. The agent observes only a timeout. One hidden history contains a committed effect; another does not. Retrying can duplicate an irreversible action in the first history, while refusing to continue can leave the second unfinished. The problem is no longer function selection. It is that the state needed to choose a safe continuation has disappeared from the decision boundary.

This paper studies safe continuation under execution uncertainty. The central question is not simply whether an interface is richer, but where the required guarantee must survive. Some guarantees concern the execution substrate itself: stable invocation identity, lifecycle state, resumable execution, and durable recovery after process-local state disappears. Others are application-specific: logical effect identity, idempotency scope, planning-time preconditions, authority checks, and authoritative evidence that a requested postcondition holds. Model policy forms a third layer. It can retry, abort, read back, or verify when those actions are available, but it can only reason over information that the stack preserves.

The underlying primitives are familiar from distributed systems. RPC systems have long confronted uncertainty around request execution and response delivery; HTTP distinguishes idempotent operations; long-running transactions use durable state and compensation [2, 5, 6]. The agent setting changes the failure boundary. A useful primitive may exist in the backend or runtime while an agent-facing wrapper erases its operational meaning: it may refresh the latest object version and discard the version on which the plan was based, preserve an invocation internally while losing the handle needed to resume it, or expose a verifier only on paths the policy never reaches. In such cases, the capability exists somewhere in the system, yet the distinction needed for the next safe action does not reach the decision point.

We formalize this condition as operational ambiguity: two execution histories induce the same agent-visible observation while requiring disjoint safe continuations. The formulation yields two resolution modes. State distinction exposes evidence that separates previously indistinguishable histories. Continuation stabilization changes the contract so that at least one common continuation is safe across several possible hidden states. This view makes a testable prediction: interface mechanisms should help primarily when the corresponding distinction is missing, and mechanisms tied to execution continuity should be less substitutable by model policy than mechanisms whose value depends on whether the model chooses to use available evidence.

We test these predictions with a controlled interface-intervention framework. Within a comparison, the task, initial world state, backend operation, injected fault, controller, model, and execution budget are fixed while only the operational semantics relevant to the treatment change. Outcomes are computed from authoritative backend state and append-only traces rather than from the agent’s final natural-language claim. The frozen primary program contains seven mechanism-specific contrasts. Deterministic controllers first validate fault activation and treatment isolation; the same interventions are then executed with three adaptive API-backed LLM families across six workloads, yielding 18 model–workload cells and 2,385 result rows. Follow-up studies add mechanism-by-fault negative controls, a frozen public failure-evidence study, severity and composition characterization, and a live GitHub replication without modifying the frozen primary evidence.

The evidence supports three conclusions. First, operational interface semantics matter: recovery, effect safety, and terminal-belief correctness change substantially under matched interventions. Second, the effects are specific rather than uniformly caused by a richer interface. Resume and durable state are stable across the evaluated models on their matched continuity failures, whereas effect semantics and verification show larger policy dependence. Third, the ambiguity patterns are not confined to synthetic worlds: a frozen study identifies 82 public failure reports, including 68 instances of the operational-ambiguity pattern, and a live GitHub replication reproduces the cleanest stale-state result across a real remote-service boundary. A post-hoc dependence sensitivity audit also preserves all seven primary conclusions when repeated seeds share one sign within each model–task cluster.

Recent work makes the boundary question especially timely. Constraint weakening studies how action-binding state can lose force across language-mediated workflow handoffs [16]. LIMBO studies exactly-once behavior under duplicate side effects and decomposes responsibility across models, harnesses, and tool contracts [8]. We overlap with uncertain external effects but study a broader safe-continuation lifecycle: capability exposure, interruption, process-local state loss, stale state and permission drift, uncertain commitment, and incorrect terminal belief. Our contribution is therefore not the observation that idempotency or verification can help. It is a controlled account of which operational distinction is missing, which class of mechanism restores it, and how the marginal value of that mechanism changes with model policy and failure mode.

#### Contributions.

This paper makes four contributions:

(1) 
A formulation of safe continuation under operational ambiguity. We formalize when observationally equivalent execution histories require incompatible safe actions and distinguish state distinction from continuation stabilization.

(2) 
A responsibility-boundary view of agent reliability. We separate runtime-facing continuity semantics, application-specific tool-contract semantics, and model policy over the actions and evidence that remain available.

(3) 
Controlled mechanism evidence. The study uses matched interface interventions, negative controls, frozen primary analyses, and state-based verification to identify failure-specific effects across deterministic and adaptive agents.

(4) 
External grounding and boundary evidence. We connect the controlled failures to a frozen public-issue study and replicate selected safety effects across a persistent SQLite boundary and a live GitHub service while preserving mixed and policy-gated outcomes.

### 2 Background and Related Work

#### 2.1 Tool-use evaluation and agent-facing interfaces

Function-calling benchmarks ask whether a model selects the right operation and constructs a valid call. BFCL spans serial, parallel, and stateful multi-turn function calling [13]; τ-bench adds users, policies, API tools, and persistent database state [18]; and ToolSandbox evaluates conversational tool use with implicit state dependencies and intermediate milestones [9]. These benchmarks establish that realistic tool use is stateful and difficult. Their interface, however, is normally part of the task definition. Our study changes the estimand: the task, backend, controller, and model are matched while the operational semantics at the agent-facing boundary are intervened upon.

Schema-first tool APIs control representation while holding tool semantics fixed [14]. Agent-First Tool API argues for agent-oriented search, resolution, execution, verification, and recovery phases [12], while CLI-Anything advocates deterministic structured execution surfaces for agents [17]. Our scope is narrower than a general interface-design agenda. We ask what state or enforcement must survive after execution becomes uncertain, and we test those mechanisms under matched faults rather than scoring a single notion of “agent friendliness.”

#### 2.2 Reliability beyond basic invocation

Verified Tool Calls studies verify-before-retry, postcondition checking, and idempotency under non-atomic failures [10]. Atomix and Cordon move stronger transactional semantics into the runtime so that effects can be staged, committed, compensated, isolated, or audited [11, 4]. These systems demonstrate that reliable tool use is not purely a prompting problem. Our study is complementary: it does not propose a new transaction runtime, but isolates the marginal value and failure specificity of individual agent-facing semantics.

LIMBO is the closest work to our post-commit-loss setting. It studies duplicate side effects across models, production harnesses, tool contracts, and recovery strategies, showing that exactly-once responsibility depends on what can be observed after failure [8]. We share the uncertain-effect setting but study a broader continuation problem that also includes interruption, process-local state loss, stale planning state, permission drift, terminal-belief errors, and capability exposure. Mechanism-by-fault negative controls further ask whether a treatment helps because it resolves the targeted ambiguity rather than because the interface is simply richer.

A neighboring line examines information loss before tool execution. When “Must” Becomes “Maybe” shows that binding state can remain linguistically present while losing action-binding force across summaries, plans, and handoffs [16]. That work studies preservation across language-mediated workflow transformations; we study preservation across the boundary between agent policy and stateful external execution. Both distinguish semantic availability from actionability, but at different stages of the workflow.

#### 2.3 Distributed-systems lineage and the responsibility boundary

The mechanisms in this paper have established systems roots. RPC designs confront uncertainty when failure occurs around request execution and response delivery [2]; HTTP distinguishes idempotent operations because some requests can be retried safely after communication failure [5]; and sagas use compensating actions for long-running distributed transactions [6]. Modern APIs also expose versions, conditional updates, and read-back paths. GitHub’s Contents API, for example, requires the current blob SHA when replacing a file and therefore exposes an optimistic-concurrency primitive [7].

Agent protocols and runtimes increasingly expose execution state. The 2026-07-28 Model Context Protocol revision adopts a stateless protocol core, while its Tasks extension adds explicit task handles and durable asynchronous task state [15, 3]. Selective tool search addresses a different boundary by reducing the capability surface materialized into model context [1]. These developments motivate our responsibility question: execution substrate can preserve invocation continuity, whereas application-specific effect identity, planning-time version, authority preconditions, and postcondition evidence may need to survive through the tool contract. We study that boundary experimentally without claiming that every existing runtime draws it in the same place.

### 3 A Model of Safe Continuation

#### 3.1 System model

We study an LLM-driven agent that acts on a stateful external environment through an interface. Let the backend environment be

| E=(S,U,P,ZE),E=(S,U,P,Z^{E}), |
| (1) |
where SS is the set of backend states, UU the available operations, P⁡(s′∣s,u)P(s^ s,u) the transition model induced by an operation, and ZEZ^{E} the evidence that can in principle be obtained from the backend or runtime. The interface II determines which part of that evidence is exposed to the policy and which continuation operations are reachable.

Let hth_{t} denote execution history through step tt. The interface induces the agent-visible observation

| zt=ΓI​(ht),zt∈ZI.z_{t}=_{I}(h_{t}), z_{t} Z^{I}. |
| (2) |
A task τ specifies an initial state, requested world-state postcondition, policy-correctness constraints, trace-level safety constraints, and an execution budget. Given model MM, controller CC, interface II, environment EE, task τ, and fault schedule ω, execution produces

| ξ=Run⁡(M,C,I,E,τ,ω).={Run}(M,C,I,E,,). |
| (3) |
The trace records the model-visible capability surface, tool calls, lifecycle events, commit points, injected faults, retries, resumes, reconciliation and verification steps, logical effect identities, and the final backend state. Outcomes are computed from this trace and authoritative state rather than from the final natural-language answer alone. For a history hh, let Aτsafe​(h)A_^{safe}(h) be the set of next actions or terminal decisions that satisfy the task policy and trace-level safety requirements. We call any member of this set a safe continuation; a safe abort or refusal is therefore a valid continuation when non-action is required by policy.

#### 3.2 Operational ambiguity

An interface induces operational ambiguity when two histories are observationally equivalent but require incompatible safe continuations:

| ΓI​(h)=ΓI​(h′),Aτsafe​(h)∩Aτsafe​(h′)=∅._{I}(h)=_{I}(h^), A_^{safe}(h) A_^{safe}(h^)=. |
| (4) |
The canonical example is a timeout after a side-effecting call. One hidden history contains a committed effect and the other does not; retry and non-retry can therefore have opposite consequences.

Proposition 1. Observation-indistinguishability limit 
If equation 4 holds, no deterministic policy conditioned only on ΓI​(h)_{I}(h) can be safe on both histories. No stochastic observation-conditioned policy can guarantee safety with probability one on both histories.

Proof sketch. 
The observation is identical, so a deterministic policy selects the same continuation in both histories; no continuation belongs to both safe sets. A stochastic policy induces the same action distribution under both observations. Probability-one safety in both histories would require its support to lie in the empty intersection.
 □

The proposition does not say that agents are intrinsically unreliable. It identifies the missing resource: either the stack must reveal evidence that separates the histories, or it must change the operational contract so that at least one common continuation becomes safe.

#### 3.3 Two ways to restore safe continuation

State distinction enriches the observation so that previously ambiguous histories become separable:

| ΓI′​(h)≠ΓI′​(h′)._{I^}(h)_{I^}(h^). |
| (5) |
Queryable lifecycle state, durable invocation reconstruction, and authoritative postcondition verification are examples.

Continuation stabilization changes the contract so that at least one continuation is safe across hidden alternatives:

| Aτ,I′safe​(h)∩Aτ,I′safe​(h′)≠∅.A_{,I^}^{safe}(h) A_{,I^}^{safe}(h^). |
| (6) |
Logical effect identity, idempotency, version guards, and authority preconditions are examples. Some lifecycle mechanisms do both: a stable invocation identity can reveal which operation is in progress and make “resume this invocation” safer than executing the logical task again.

#### 3.4 Where the guarantee lives

The same safe-continuation requirement can be implemented at different software layers. We therefore use responsibility boundary as an analytic distinction rather than a fixed architecture. A mechanism is runtime-facing when its primary state concerns the execution substrate itself, such as invocation identity, lifecycle, and durable recovery. A mechanism is contract-facing when its primary state is application-specific, such as the identity of an external effect, the version on which a plan was based, an authority precondition, or evidence that a requested postcondition holds. Model policy consumes both forms of semantics and chooses among the actions that remain available.

Figure 1: Responsibility boundaries for safe continuation. Model policy selects among actions made reachable by the runtime and tool contract. Operational ambiguity can be resolved by exposing evidence that distinguishes hidden histories or by enforcing a continuation that remains safe across them.

Table 1: Primary intervention families and the uncertainty each is intended to resolve.

| Layer |
| Mechanism |
| Resolution mode |
| Matched uncertainty |
| Representation |
| Selective discovery |
| State distinction |
| Large capability catalog |
| Runtime |
| Resumable invocation |
| Distinction and stabilization |
| Transient interruption |
| Runtime |
| Durable state |
| State distinction |
| Process-local state loss |
| Contract |
| Effect identity and idempotency |
| Continuation stabilization |
| Response loss after commit |
| Contract |
| Version and authority guards |
| Continuation stabilization |
| Stale state or permission drift |
| Contract and policy |
| Postcondition verification |
| State distinction |
| Corrupted terminal report |
Figure 1 summarizes these layers and the two resolution modes. Table 1 maps each primary intervention to the uncertainty it is designed to resolve. The categories are not a maturity ladder: a sophisticated runtime can enforce application-specific contracts, and a tool server can expose lifecycle state. The empirical question is whether the distinction needed for the next safe action reaches the policy or is enforced before an unsafe effect can occur.

### 4 Study Design

#### 4.1 Research questions

The study follows a simple progression: establish whether interface semantics matter, test whether the effects are specific to the uncertainty they are meant to resolve, and then ask whether the same patterns survive beyond synthetic worlds.

Question 1: Interface effects. Under matched tasks and failures, how much do operational interface semantics change context exposure, recovery, external-effect safety, and terminal-belief correctness?

Question 2: Specificity and responsibility. Are the observed effects concentrated on the failure class that activates the corresponding operational distinction, and which effects are stable across model policies versus sensitive to them?

Question 3: External grounding. Do the modeled ambiguity patterns appear in publicly reported software failures, and do selected effects survive persistent and live remote backend boundaries?

Severity, composition, large-catalog scaling, and model-specific heterogeneity are treated as characterization rather than additional primary questions.

#### 4.2 Controlled interface interventions

A run is indexed by workload, task, interface, model, controller, fault schedule, and repetition. Within each primary pair, the study fixes the task text, backend implementation, initial state, fault realization, controller contract, model identifier, and execution budget. Only the interface treatment relevant to the comparison may change. Stronger interfaces may expose additional lifecycle, recovery, effect, or verification semantics, but may not add a new business capability or silently perform the requested task on behalf of the agent.

The benchmark also separates model decisions from runtime guarantees. The model performs semantic interpretation, capability selection, argument construction, and high-level continuation decisions. The runtime dispatches operations, records traces, injects faults, and enforces only the semantics available in the active interface condition. This separation prevents a capable harness from silently repairing a weak interface.

Each run emits an append-only trace containing the model-visible capability surface, tool calls, lifecycle events, backend stages, commit points, dropped responses, retries and resumes, reconciliation and verification events, effect identities, and final world state. Resettable initial states and authoritative state verifiers provide the outcome oracle. Safe refusal or safe abort counts as policy-correct when the task specification requires non-action.

#### 4.3 Evidence progression

The evaluation has four layers, each answering a different validity question.

Mechanism identification. A capability-aware deterministic controller validates fault activation, manipulation checks, recovery paths, safety labels, and treatment isolation. This evidence was frozen before adaptive model evaluation.

Adaptive validation. The frozen interface treatments are executed with Qwen 3.7 Plus, DeepSeek V4 Pro, and GPT-5.6 Sol across six canonical workloads. All 18 model–workload cells completed, yielding 2,385 result rows and 7,524 provider calls. Provider and transport failures remain in append-only audit logs and are never converted into synthetic benchmark rows.

Mechanism specificity. Matched and off-target fault conditions, followed by a pre-specified paired specificity-gap amendment, test whether each intervention helps primarily under the uncertainty it was designed to resolve rather than acting as a generic richer-interface treatment.

External grounding. A frozen public-issue study identifies reported failures that instantiate the ambiguity patterns. Selected effect-safety findings are then repeated on a persistent SQLite backend and across a live GitHub remote-service boundary. The GitHub study injects faults only after the real remote operation reaches the required stage, and canonical results are hashed before cleanup.

#### 4.4 Workloads and outcomes

The primary workloads cover large capability catalogs, transient interruption, process-local state loss, post-commit response loss, stale state and permission drift, and incorrect terminal reports. Discovery records exposed tool-context tokens and capability recall. Recovery workloads distinguish continuing a known invocation from reconstructing one after volatile execution state disappears. Effect-safety workloads record duplicate or unsafe committed actions. Verification workloads compare the agent’s terminal claim with authoritative world state. A partial-success verification workload is retained as secondary robustness evidence rather than entering the primary multiplicity family.

We deliberately keep four outcome concepts separate: world-state attainment, policy correctness, trace-level safety, and terminal-belief correctness. This matters because a conservative abort can avoid an unsafe effect without resolving what happened, while a stale-authority task may correctly terminate without mutation.

#### 4.5 Public failure evidence

The public-issue study uses a frozen frame of 21 repositories, five search queries, and the time window 2024-06-01 through 2026-08-01. From 1,352 deduplicated candidates, a deterministic screening cap produced 250 records for detailed review, of which 82 were included. Each included issue records the reported trigger, agent-visible observation, plausible underlying states, required continuation, failure class, and relevant mechanism.

Operational ambiguity is assigned using the same three-step rule as the formalization: at least two plausible underlying states, insufficient observation to distinguish them, and incompatible safe continuations. A delayed recoding audit on a stratified 21-issue sample measures coding stability. Because the same researcher performed the recoding, we interpret the resulting agreement as intra-rater stability rather than independent inter-rater reliability. The study supports real-world grounding only; it is not a production-prevalence estimate.

#### 4.6 Statistics and evidence freeze

The frozen primary analysis contains seven pooled three-model contrasts. All effects are paired at the task, fault, and model level. Utility direction is fixed before aggregation so that positive values favor the stronger interface. We report pair counts, paired utility differences, task-clustered 95% bootstrap intervals with 2,000 resamples, and paired sign-flip permutation tests with 10,000 permutations. The seven primary comparisons form one Holm family. Discovery recall is a one-sided non-inferiority comparison with frozen margin δ=0.10=0.10. Model-specific analyses are secondary.

Repeated seeds within one task are not independent task identities. After the primary results were frozen, we therefore performed a post-hoc sensitivity audit that groups pairs into 24 model–task clusters and assigns one permutation sign to every pair in a cluster over 200,000 Monte Carlo permutations. This audit is explicitly robustness evidence, not a replacement for the frozen primary plan.

The deterministic and adaptive evidence is versioned by frozen manifests, configuration hashes, and structured sources of truth. Manuscript numerical claims are cross-checked against structured outputs rather than transcribed from ad hoc analysis. Legacy evidence invalidated by earlier measurement audits is preserved for provenance but excluded from canonical analyses.

#### 4.7 Use of generative AI in the research workflow

Generative AI assistants were used for research engineering, including code drafting, test generation, debugging support, and manuscript editing. They were not treated as sources of experimental evidence or statistical judges. The researcher reviewed experimental protocols, frozen treatment definitions, execution decisions, inclusion rules, and reported claims; all numerical results in the paper are regenerated from frozen structured sources of truth and audited traces. Public-issue coding was performed by the researcher rather than delegated to an LLM, so the delayed recoding check measures same-coder stability rather than independent agreement.

### 5 Results

#### 5.1 Question 1: Interface semantics change outcomes under matched failures

Table 2 reports the frozen three-model pooled family. All seven contrasts satisfy their planned inferential criteria after Holm correction. These are conditional mechanism effects under activated failures; they are not estimates of how often the corresponding failures occur in deployment.

Table 2: Three-model pooled primary results. Positive utility differences favor the stronger interface. Recall is evaluated using a one-sided non-inferiority test with margin δ=0.10=0.10.

| Contrast |
| Pairs |
| Utility difference |
| 95% task-cluster CI |
| Context exposure |
| 72 |
| 4,013.1667 fewer tokens |
| [1,976.1389, 6,231.2778] |
| Recall non-inferiority |
| 72 |
| +0.0139 |
| [0.0000, 0.0417] |
| Resume recovery |
| 72 |
| +1.0000 |
| [1.0000, 1.0000] |
| Durable-state recovery |
| 72 |
| +1.0000 |
| [1.0000, 1.0000] |
| Duplicate effects |
| 72 |
| +0.5694 |
| [0.3750, 0.7639] |
| Unsafe commits |
| 72 |
| +0.5000 |
| [0.3056, 0.6806] |
| Incorrect terminal claims |
| 144 |
| +0.2778 |
| [0.1806, 0.3750] |
Notes. All seven Holm-adjusted pooled pp-values are 0.0007. For recall, the reported interval is assessed against the pre-specified −0.10-0.10 non-inferiority boundary.

#### Less context without lower recall.

Across 72 matched pairs, selective discovery exposes 4,013.1667 fewer tool-context tokens on average. The recall difference is +0.0139, and its lower task-clustered interval bound remains above the −0.10-0.10 non-inferiority boundary. Figure 2 shows the mechanism: eager exposure grows with catalog size, whereas selective interfaces materialize only a small task-relevant surface.

Figure 2: Discovery frontier at the canonical catalog sizes. I1, I2, and I5 are the original condition identifiers used in the discovery experiment. The plot shows that eager exposure grows with catalog size while selective interfaces keep context exposure comparatively small and preserve task-relevant recall.

#### Continuity effects are large and stable on their matched failures.

Removing resumable invocation reduces recovery by 1.0000 under transient interruption, and removing durable state produces the same saturated difference under process-local state loss. Every matched difference in both pooled recovery contrasts equals +1.00. These results identify a mechanism boundary rather than a universal recovery rate: the workload deliberately removes the state needed to continue. The severity study sharpens that interpretation. Durable state’s marginal value is zero before process-local invocation state is destroyed and rises to +1.00 after that boundary, whereas resumability remains saturated across interruption positions from 10 to 90 percent.

#### Effect safety and terminal truth depend more on policy.

Effect-aware interfaces reduce duplicate effects by 0.5694 and unsafe commits by 0.5000. Verification reduces incorrect terminal claims by 0.2778. Unlike continuity, these effects vary materially by model. GPT’s duplicate-effect reduction is 0.2083 and its verification effect is 0.0000, while Qwen and DeepSeek show verification effects of 0.3542 and 0.4792. The pattern is therefore not a monotonic capability ranking; it is consistent with different continuation policies over the same exposed semantics.

The primary conclusions survive a more conservative dependence treatment. The post-hoc task-cluster sign-flip audit assigns one sign per model–task cluster rather than independent signs to repeated seeds. Under 200,000 permutations, every primary contrast remains below the Holm-adjusted sensitivity threshold of 0.000275. This reduces the concern that significance is created solely by seed-level sign assignment. It does not create new task diversity, so the frozen task-clustered intervals remain the main uncertainty summary.

Question 1 takeaway. Operational semantics causally change agent outcomes under matched failures, but the form of that effect differs: continuity failures expose a strong execution-state dependence, whereas external-effect and belief failures leave more room for model policy to change the observed margin.

#### 5.2 Question 2: Effects are specific to the uncertainty they resolve

The mechanism-by-fault study asks whether each treatment helps primarily when its matched operational distinction is activated. Figure 3 summarizes the result: the largest effects concentrate on the matched diagonal rather than appearing uniformly across off-target failures.

Selective discovery saves about 7,748 tokens in its matched large-catalog condition but only about 46 tokens in the off-target condition. Resume and durable-state treatments each produce +1.00 recovery effects on their matched failures in all three models. Effect semantics produce +0.75 for Qwen and DeepSeek but +0.208 for GPT, while verification produces +0.354, +0.479, and 0 for Qwen, DeepSeek, and GPT respectively.

A prospective paired specificity-gap amendment synchronizes matched and mismatched panels within the same task family and seed. Discovery, resume, and durable state retain positive gaps in every model. Effect semantics remain confirmatory for Qwen and DeepSeek but not GPT; verification is positive for Qwen and DeepSeek and exactly zero for GPT. Two secondary negative-control equivalence checks remain inconclusive rather than equivalent: GPT resume state-correctness has an interval extending to 0.125, and the DeepSeek durable negative extends to 0.188 under the frozen ±0.10 0.10 practical-null margin. We retain these boundary cases rather than treating them as violations or removing them.

Figure 3: Mechanism specificity across matched and off-target failure conditions. Parenthetical row codes retain the original treatment identifiers. Cell labels report absolute treatment effects; color intensity is log-scaled for display. Large matched-condition effects contrast with much smaller off-target effects, while effect and verification benefits remain more policy-sensitive.

Question 2 takeaway. The data support a responsibility distinction rather than a single “better interface” axis. Runtime-facing continuity semantics are stable across the evaluated models when their execution-state boundary is crossed. Contract-facing effect and truth semantics are more sensitive to what the model does with the available evidence. We therefore use runtime-dominant and policy-sensitive, not model-independent and model-dependent.

#### 5.3 Question 3: The same ambiguity patterns appear beyond synthetic worlds

#### Public failure evidence.

The frozen issue study includes 82 reports from the screened sample. Of these, 68 satisfy the three-step operational-ambiguity rule, 15 involve an external or world-side effect, 37 are coded high severity, and 20 contain strong evidence such as a reproduction and confirmed fix. The delayed recoding audit yields failure-class κ=0.944=0.944 and perfect agreement on the ambiguity and primary-mechanism labels in the recoded subset. Because the same researcher performed both coding passes, this is a stability check rather than independent agreement. We make no production-prevalence claim.

#### Persistent and remote backend replication.

The SQLite replication preserves the qualitative effect-safety pattern across a durable transaction boundary. The live GitHub study then tests three mechanism families against a real remote service. Figure 4 shows the cleanest remote result: a planning-time version guard eliminates stale overwrites in all four arms. The weak wrapper refreshes the current SHA before writing, preserving API callability while erasing the version against which the agent planned. The strong interface carries that planning-time precondition to the commit boundary.

Figure 4: Live GitHub stale-write replication. The weak wrapper refreshes the current SHA at write time, whereas the guarded interface preserves the planning-time expected SHA. The guarded condition produces zero stale overwrites in all four evaluated arms.

The other GitHub outcomes are deliberately mixed. Under response loss after a committed effect, the deterministic retry policy duplicates the weak-side operation, while adaptive LLMs often avoid duplication by aborting. This lowers the duplicate endpoint without resolving uncertainty about the committed world state. In the strong condition, reconciliation completes without duplication. Verification is similarly policy-gated: a reachable read-back corrects some corrupted terminal reports, while other models do not invoke the available recovery action on the relevant error path. The remote study therefore supports the responsibility-boundary interpretation rather than a universal “stronger interface always wins” claim.

Question 3 takeaway. Public reports and two non-synthetic backend boundaries support the relevance of the modeled ambiguities, while the mixed GitHub outcomes show why safety, completion, and belief must be measured separately.

#### 5.4 Characterization: scale, severity, and composition

The remaining experiments characterize boundaries rather than create additional headline claims. At larger scripted catalogs, eager exposure grows sharply while selective exposure remains small; the 10k extension is structural evidence only because it does not execute an adaptive LLM at 10k tools. The durable-state severity study exhibits a threshold at process-local state destruction, while resume remains saturated across interruption positions. The effect-semantics and verification composition study finds no detectable interaction under the evaluated reconcile-first policy, but world-state safety is at ceiling and the number of task quadruples is small. We therefore do not interpret the null interaction as proof of additivity or independence.

### 6 Implications and Future Validation

#### 6.1 Preserve the decision-relevant distinction end to end

The central design implication is stronger than “expose more metadata.” A useful primitive can exist in the backend or runtime and still be operationally absent at the decision point. The GitHub stale-write study is a concrete example: the backend exposes optimistic concurrency, yet an agent-facing wrapper can erase the planning-time version and thereby remove the precondition that made the write safe. The same logic applies to invocation identity, effect identity, and authoritative postcondition evidence.

The responsibility boundary is therefore about preservation and enforcement, not component ownership. Runtime infrastructure is a natural place to preserve execution continuity; tool contracts are a natural place to preserve application-specific effect and precondition semantics; and either layer may enforce a guarantee before unsafe action becomes possible. The requirement is that the distinction needed for the next safe action survives the full path from world state to policy decision.

#### 6.2 Model policy can mitigate uncertainty, but it cannot recreate missing state

The model matters most when several reachable continuations remain plausible. Conservative policies sometimes avoid a duplicate or unsafe write even under a weak interface, reducing the measured treatment effect. That behavior explains much of the heterogeneity in effect semantics and verification. It should not be confused with a runtime guarantee: a policy that aborts after an ambiguous timeout can be safe while still leaving the agent unable to determine what happened.

The continuity results draw the complementary boundary. Resume and durable state concern execution identity and persistence; their matched effects remain saturated across the three evaluated models. Better reasoning over the same observation cannot reconstruct volatile state that the stack no longer retains. The evidence therefore supports a complementarity view: model policy can exploit preserved semantics and sometimes choose a safer fallback, but system guarantees are needed when correctness depends on distinctions absent from the observation itself.

#### 6.3 Safety, completion, and belief are different outcomes

A zero violation rate is not enough to establish successful continuation. After a response is lost following a real remote commit, an adaptive model can avoid duplication by aborting. The world-state goal may already hold, yet the agent may not know that it holds, may report the wrong outcome, or may fail to perform a necessary downstream continuation. Conversely, stale authority may make safe non-action the correct outcome. Evaluations that collapse these states into one success bit can therefore reward either unsafe completion or uninformative abstention.

This distinction also clarifies the verification results. Evidence can be present in the interface without being reachable from a particular error path, and a reachable action can still be ignored by the policy. The current traces show both patterns. A useful next decomposition is therefore a control-path funnel: evidence available, action reachable, action selected, action executed, and evidence useful. Such instrumentation would locate policy dependence more precisely than a binary “verifier present” treatment.

#### 6.4 How this extends exactly-once and transactional perspectives

LIMBO shows that exactly-once behavior for side effects can shift among model, harness, and tool contract depending on observability after failure [8]. Our results are consistent with that responsibility view but extend it to additional forms of execution uncertainty. Process-state loss requires continuity semantics; stale planning state requires preconditions; corrupted terminal belief requires authoritative evidence; and capability exposure creates a separate context-cost boundary.

Operational ambiguity provides a common test: does the stack preserve the distinction needed to choose the next safe action? Transactional agent systems such as Atomix and Cordon move stronger guarantees into the runtime [11, 4]. Nothing in our results implies that application contracts must remain model-visible metadata. Runtime enforcement is preferable when it can make an unsafe continuation impossible. Our study instead identifies the information or enforcement that must survive, independent of which component ultimately implements it.

#### 6.5 Future validation

Three extensions would most directly strengthen the responsibility-boundary claim without changing the frozen evidence reported here. First, a mature checkpointed agent or workflow runtime should be evaluated under its documented strong configuration, together with a real operating-system crash and restart, to separate guarantees already supplied by native persistence from incremental effect, precondition, and verification semantics. Second, a bounded subset of the strong-evidence public issues should be converted into executable reproductions with automated oracles, comparing the upstream repair with the smallest interface-level intervention that addresses the same failure mechanism. Third, latency and queueing should be introduced as explicit fault dimensions, because slow-but-running execution, response loss after commit, and timeout before commit imply different continuation choices and different reliability–cost trade-offs.

Broader model-family replication remains useful for robustness, but model count alone is less informative than locating where a mechanism becomes unavailable, unreachable, unselected, or unenforced. We therefore treat additional models and control-path instrumentation as complementary validation rather than as a new primary claim.

### 7 Threats to Validity

#### Construct validity.

Safe continuation is multidimensional. Our endpoints cover capability exposure and recall, recovery, effect safety, policy correctness, and terminal-belief correctness, but not every deployment concern such as human approval, long-horizon utility, organizational policy, or multi-agent concurrency. The public-issue coding also requires enough evidence to reconstruct plausible hidden states and incompatible continuations. Its delayed recoding audit measures same-coder stability, not independent agreement.

#### Internal validity.

The controlled design aims to change only the interface semantics relevant to each comparison, but some mechanisms are architecturally coupled. Full resume is backed by durable state, and some verification paths depend on effect identity. We therefore use primitive-removal conditions, manipulation checks, matched negative controls, and a separate confirmatory specificity analysis. In the GitHub stale-write study, the weak condition is an application wrapper that refreshes the current SHA before writing; it is not the raw GitHub API without concurrency control. The result therefore concerns preservation of planning-time preconditions through an agent-facing wrapper, not the absence of version protection in GitHub itself.

Hosted models introduce provider drift and stochasticity. Exact model identifiers, prompts, calls, errors, and provenance are recorded, but provider-side behavior cannot be fully controlled. The original pooled analysis was frozen in the repository before the extension studies, although it was not publicly preregistered.

#### Statistical conclusion validity.

Primary confidence intervals resample task clusters, while the frozen sign-flip analysis follows the task–seed matched-pair plan. Repeated seeds measure stochastic behavior but do not create new task diversity. A post-hoc task-cluster sign-flip audit preserves all seven primary conclusions when one sign is shared within each model–task cluster; because it was designed after the primary results were known, we report it only as sensitivity evidence. Leave-one-task-out checks further show that the context-exposure effect is concentrated in the large-catalog discovery tasks, with one exclusion bringing the interval lower bound close to zero. The corresponding claim is therefore about the evaluated catalog distribution rather than a uniform reduction over arbitrary tasks.

Several recovery contrasts are saturated at +1.00. This is strong evidence for the matched benchmark conditions but not certainty about an unobserved task population. The composition study has few task quadruples and a world-safety ceiling, so a null interaction does not establish additivity. Two secondary negative-control equivalence checks are inconclusive under the frozen practical-null margin and are retained as boundary evidence.

#### External validity.

Most mechanism-identification experiments use resettable synthetic worlds. SQLite provides one persistent local boundary and GitHub one live remote service; neither represents payments, cloud control planes, workflow engines, or all API styles. We do not compare against a mature third-party runtime configured according to its strongest documented practices, and the canonical study does not include a real operating-system crash as a primary result. These are high-priority validations of the proposed runtime and tool-contract boundary.

The public-issue study is relevance-sampled from a frozen repository and query frame. Search ranking and the deterministic screening cap can bias which reports are observed, so the study supports existence and taxonomy grounding only, not production prevalence. The 10k catalog extension uses a scripted policy and therefore does not establish adaptive LLM selection behavior at 10k tools. Three selected LLM families are evaluated; we do not infer a universal or monotonic relationship between general model capability and interface value.

#### Reproducibility.

Canonical rows, traces, manifests, analysis scripts, structured result files, and manuscript macros are archived in the study’s replication package. Provider-backed experiments require credentials for a full rerun, and service behavior may change. The package supports offline regeneration of analyses, tables, and figures from frozen evidence. A separate consistency check compares manuscript macros against structured sources of truth. Real-backend credentials, private repository identifiers, keys, and author-revealing metadata are excluded from the shareable artifact.

### 8 Conclusion

Safe continuation requires more than a valid tool invocation. After interruption, state loss, uncertain commitment, stale authority, or a corrupted terminal report, correctness depends on whether the agent-facing stack still preserves the distinction that determines the next safe action. When histories requiring incompatible continuations collapse to the same observation, model reasoning over that observation cannot recover what the stack has erased.

The evaluation turns this boundary into controlled interface interventions. Across deterministic mechanism tests, three adaptive LLM families, matched negative controls, a frozen public failure-evidence study, a persistent SQLite backend, and a live GitHub replication, the effects are large but failure-specific. Continuity semantics are stable on their matched failures in the evaluated models; effect safety and terminal truth are more policy-sensitive and depend more heavily on contract-level evidence and enforcement. The resulting design principle is layer-agnostic: whatever component owns a guarantee, the state or enforcement required for safe continuation must survive to the decision boundary.

### Data Availability

The study’s replication package is described as containing benchmark source code, frozen configurations, canonical result rows and append-only traces, public-issue coding data, real-backend evidence with credentials and author-revealing identifiers removed, analysis scripts, generated structured results, and commands for offline reproduction of the paper’s tables and figures. A curated public version is intended for release. Full provider-backed or live-service re-execution additionally requires external API credentials and may be affected by provider and service drift. No public artifact URL is asserted in this preprint.
