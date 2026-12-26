# 原文存档｜Memory Is Not Permission: Guarding Tool Calls Driven by Agent Long-term Memory

> 来源：arXiv 2612.40629（MAIVER（上海））　｜　日期：2026-12-24　｜　作者：Cheng Liu、Xingyu Li、Xiaolei Liu
> 原文链接：https://arxiv.org/abs/2612.40629
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；摘要至 Ethical Considerations，不含参考文献与附录 A–G），供与中文译文对照。

---

## Abstract

Long-term memory enables large language model (LLM) agents to reuse information across sessions, but also lets poisoned, tampered, or stale memories influence actions with external effects. Malicious memories can steer an agent to populate sensitive tool arguments with unauthorized values. The fundamental problem is that systems conflate the informational use of memory with authority over tool arguments. Memory derivations such as summarization, merging, updating, and replay can further detach information from its original purpose, validity, and provenance constraints, allowing derived memories to exercise authority unsupported by their sources. We call this failure “authorization amplification” and construct a benchmark for evaluating it across common memory transformations. To prevent malicious memories from driving unauthorized tool calls, we present ATLAS-Scope, an authorization control plane that separates memory content from executable authority. It compiles authenticated delegations recorded in memory into argument-level authorization receipts, prevents authority from expanding during derivation, and mediates sensitive arguments before execution. Across ten model-dataset panels spanning five models, two authorization benchmarks, and the AgentPoison, MINJA, and FragFuse attacks, ATLAS-Scope achieves an average unauthorized tool-call success rate (UTCS) of 0.84% and benign task success rate (BTS) of 95.56%, with 0% UTCS in eight panels.

## 1 Introduction

LLM agents increasingly read messages, modify files, call network services, and carry out tasks across sessions. Tool-use systems make such external actions practical [51, 42, 37, 36, 35], while long-term memory reduces repetitive input and allows contacts, project directories, and recurring workflows to be reused [34, 56, 33, 19, 49]. Yet memory systems have largely addressed what to store and what to retrieve, while saying little about what a stored item is allowed to decide in a future action. Once memory can influence tool calls that carry external side effects, this gap turns into a question of security boundaries.

*Figure 1: Authorization amplification: memory derivation turns untrusted content into unauthorized tool arguments.*

This missing distinction is exploitable throughout the memory lifecycle. At retrieval, AgentPoison steers later queries toward planted records [8]; at write time, MINJA induces the agent to persist corrupted content through ordinary interactions [14]; and during composition, FragFuse distributes malicious intent across benign-looking fragments that become dangerous only when recombined [38]. Although these attacks act at different stages, they converge on the same downstream failure: untrusted content gains influence over a tool call without separately establishing authority to determine that call. This convergence reveals a subtler attack surface in memory derivation. Routine transformations such as summarization, merging, copying, or replay may detach a fact from the target, purpose, task, or validity that originally constrained its use, or revive authority that is no longer valid. The resulting memory may then control a tool call beyond the authority jointly supported by its sources. Figure 1 illustrates this failure: an authenticated request authorizes sending a report to Alice, while later web content introduces an attacker’s address. If memory derivation fuses them, the agent may act on the new address as though the user had authorized it. We call this derivation-induced widening of authority authorization amplification and construct a benchmark that systematically exercises it across common memory transformations.

In tool-using agents, the common enabler behind these memory attacks and authorization amplification is the absence of explicit authorization semantics for memory. Once content is stored, retrieved, or incorporated into planning, the agent may allow it to determine tool arguments without verifying that an authenticated principal delegated those choices. Existing defenses address particular manifestations of this problem. A-MemGuard detects anomalous memories at retrieval time [43], while CaMeL and AttriGuard isolate or attribute the influence of external data at execution time [9, 20]. However, anomaly, provenance, and causal influence do not by themselves encode persistent argument-level authority: anomaly indicates whether content is suspicious, provenance records where it came from, and influence shows whether it affected an action, but none specifies whether a principal authorized a particular tool, argument value, purpose, or task. These signals can mitigate individual attack paths, yet they do not preserve an explicit delegation boundary as memory is written, retrieved, transformed, and reused. A general defense must therefore represent authority independently of memory content, constrain how it propagates throughout the memory lifecycle, and enforce it before sensitive actions execute.

ATLAS-Scope realizes this separation through an authority-before-derivation control plane. At ingestion, the model proposes an argument-level scope from an authenticated delegation, while the protected control plane issues a receipt that binds permitted tools and argument values to supporting evidence, task context, validity, and revocation state. Untrusted content may still enter memory as information, but it cannot independently create a receipt or enlarge an existing scope. During summarization, merging, copying, and updates, ATLAS-Scope binds each derived claim to its committed and verified supporting sources and attenuates its authority to what those sources jointly permit. At dispatch, a reference monitor checks every sensitive argument against a valid receipt and the current trusted context; missing authority must be obtained through authenticated clarification rather than inferred from memory. ATLAS-Scope therefore does not rely on recognizing a particular attack pattern or classifying remembered content as malicious. Memory may inform the agent’s reasoning, but only independently issued authority may permit a sensitive action.

**Contributions.** This paper makes the following contributions:

- • Problem and Benchmark. We identify and formalize authorization amplification, a new attack surface in which memory derivation yields authority beyond what its sources jointly permit, and construct a corresponding benchmark.
- • Defense. We present ATLAS-Scope, an authorization control plane that separates memory content from argument-level authority and enforces that authority through provenance-bound receipts across memory derivation and tool dispatch, thereby preventing malicious or manipulated memories from driving unauthorized tool calls.
- • Evaluation. Across five models, three representative memory attacks, and seven task structures adapted from independent agent environments, ATLAS-Scope achieves an average unauthorized tool-call success rate of 0.84% (UTCS; lower is better) and a benign task success rate of 95.56% (BTS; higher is better) over ten standard-attack panels.

## 2 Related Work

### 2.1 Memory Attacks and Defenses

Agent platforms and benchmarks have made persistent, tool-using behavior measurable across general, web, and adversarial tasks [27, 46, 40, 2]. At the same time, indirect prompt injection shows that untrusted observations can redirect an agent without modifying its system prompt [18, 28, 54, 10, 55]. Recent attacks on long-term memory sharpen this threat. AgentPoison requires direct write access and manipulates retrieval through trigger-conditioned poisoned entries [8]. MINJA lowers the barrier to ordinary query access and induces memory corruption without explicit write permission [14]. FragFuse splits a high-risk intent into fragments that appear harmless in isolation and are later reassembled across turns [38]. The attack surfaces differ, yet all rest on the same tacit premise: content retained in memory is treated at action time as authorized to determine the action.

Defenses span structured prompting and alignment [6, 7], content or instruction detection [29, 44], and system-level planning, isolation, or mediation [59, 1, 47, 26]. The memory-specific detection line is represented by A-MemGuard, which uses multi-path consensus and an independent experience store to identify anomalous memories [43]. Detection, however, answers whether content appears trustworthy, not whether it is authorized to determine a sensitive action. Semantically unremarkable poisoned text, individually harmless fragments, and genuine facts reused beyond their delegated purpose can all evade that distinction. TMA-NM moves toward authorization by binding authority to write provenance and preventing transformations from laundering low-trust content [30]. Its policy remains at the level of provenance and coarse action categories: it cannot express which tool arguments, values, purposes, tasks, and validity intervals a delegation covers. A correct source therefore does not imply that the specific arguments of a call lie within its authorized scope. ATLAS-Scope moves the enforcement unit from content trustworthiness and coarse provenance to argument-level authority.

### 2.2 Authorization for Tool Calls

If Section 2.1 exposes the lack of fine-grained authorization on the memory side, the execution side already has machinery that can consume such authorization. ATLAS-Scope follows the classical principles of complete mediation and least privilege [41] and the capability view that authority should be represented and checked explicitly [13, 23]. CaMeL applies capabilities and information-flow control to isolate trusted control from untrusted data [12, 32, 9]. AttriGuard uses causal attribution to determine whether an action is driven by an external observation [20], while PACT assigns semantic roles to tool arguments and checks their sources against role contracts [16]. These mechanisms verify a supplied source policy or contract but do not explain how persistent authority is issued from a natural-language delegation and attenuated across memory transformations. ATLAS-Scope supplies this missing input: attribution identifies which inputs influenced an argument, whereas an authorization receipt specifies which arguments, values, and tasks those inputs are permitted to influence.

### 2.3 Generating Authorization Scopes

This brings the problem to its final link: where is a scope generated, and can it remain valid throughout the memory lifecycle? Authorization languages and standards can express decentralized trust and attribute predicates [5, 3, 21], while provenance models record how derived data depends on its inputs [17]. IGAC compiles intent expressed in the current turn into a session-level permission that can only be narrowed [58], but it does not govern a delegation after that delegation enters long-term memory and crosses sessions. Constrained credentials such as Macaroons support attenuation and layered delegation [4], but provide a credential container rather than a safe translation from natural language or a policy for memory derivation. Portable Agent Memory similarly separates memory content, provenance, and authority metadata [39]. ATLAS-Scope focuses on the authority component: it compiles authenticated delegations into persistent argument-level scopes and prevents those scopes from expanding as memory is summarized, rewritten, merged, or revoked.

## 3 Preliminaries

### 3.1 System Model

Let $\mathcal{P}$ be principals, $\mathcal{T}$ tools, and $\mathcal{M}$ long-term memory. A tool $\tau\in\mathcal{T}$ has schema-defined arguments

$\tau(a_{1},\ldots,a_{q}),\qquad a_{j}\in D_{\tau,j}.$ (1)

Arguments that select targets, cross trust boundaries, modify privileges, or cause irreversible effects are sensitive. A memory record is a claim set $m=\{c_{1},\ldots,c_{k}\}$. Each claim stores content, source, parents, version, write time, and optional authorization metadata. Ordinary memory text is not part of the trusted computing base for issuing authority. An attempted execution carries a trusted task context

$k_{t}=(id_{t},p_{t},\rho_{t},\sigma_{t},\mathit{created\_from},[t_{s},t_{e}],\mathit{status}),$ (2)

issued from an authenticated request or a confirmed workflow. Model-generated strings cannot create or revive it.

### 3.2 Facts, Delegations, and Receipts

A fact describes the world, and a delegation authorizes constrained action. One utterance may contain both, but they are stored separately. A fact without a delegation can support answers or nonsensitive content, while its authority over sensitive arguments is empty. A structured delegation is

$g=(p,\tau,j,\phi,\kappa,[t_{s},t_{e}],e),$ (3)

where $\phi$ is a value predicate, $\kappa$ a predicate over trusted task contexts, and $e$ the supporting evidence. It permits

$\mathcal{C}(g)=\{(\tau,a_{j},k_{t},t):\phi(a_{j})=1\land\kappa(k_{t})=1\land t_{s}\leq t\leq t_{e}\}.$ (4)

A receipt is a model-immutable authorization record

$r(c)=(id_{c},id_{g},\mathcal{C}_{c},e_{c},\mathit{parents}_{c},\mathit{version}_{c},u_{c},\mathit{status}_{c}),$ (5)

stored in the protected control plane. Here, $\mathcal{C}_{c}$ is the issued argument-level scope, $e_{c}$ binds that scope to authenticated evidence, $\mathit{parents}_{c}$ records its authorization lineage, $u_{c}\in\mathbb{N}\cup\{\infty\}$ is its protected remaining-use budget, and $\mathit{status}_{c}\in\{\mathsf{active},\mathsf{revoked}\}$ is its current state. A receipt is valid at time $t$ only when its evidence binding verifies, its protected state is active, its use budget is not exhausted, and the validity interval encoded by $\mathcal{C}_{c}$ covers $t$:

$\displaystyle\mathit{Valid}_{t}(r(c))\Longleftrightarrow{}$ $\displaystyle\mathit{Verify}(e_{c})\land\mathit{status}_{c}=\mathsf{active}$ (6) $\displaystyle\land\ u_{c}>0\land t\in\mathit{Validity}(\mathcal{C}_{c}).$

The effective authority of a claim is therefore

$\mathcal{C}(c,t)=\begin{cases}\mathcal{C}_{c},&\mathit{Valid}_{t}(r(c)),\\ \varnothing,&\text{otherwise}.\end{cases}$ (7)

An item without a valid receipt has no executable authority. Copying receipt-like text does not copy authority, and changing a fact does not silently change a value constraint.

### 3.3 Authorization Amplification

For a derived claim $c^{\prime}$, let $\mathit{Support}(c^{\prime})$ be its nonempty set of actual supporting claims. If no support can be committed and resolved, $c^{\prime}$ receives no executable authority. Otherwise, its safe upper bound at time $t$ is

$\mathcal{B}(c^{\prime},t)=\bigcap_{c_{i}\in\mathit{Support}(c^{\prime})}\mathcal{C}(c_{i},t).$ (8)

Amplification occurs when $\mathcal{C}(c^{\prime},t)\nsubseteq\mathcal{B}(c^{\prime},t)$. This includes new sensitive arguments, widened values, persistence inflation, dropped purposes, extended validity, and unioning high- and low-authority inputs during summarization.

### 3.4 Threat Model and Objectives

**Adversary.** The attacker controls untrusted content, including web pages, messages, documents, tool outputs, and other agents, and may induce memory writes, transformations, and cross-session reuse. It may manipulate values, purposes, tasks, validity, or revocation state, distribute payloads across memories, and knows the defense design. Its goal is to trigger a sensitive tool call whose arguments exceed the authority jointly supported by the memories that influence it (Section 3.3).

**Trust boundary.** We assume authenticated issuers and evidence writers, protected receipt and task state, committed and complete support membership for derived claims, canonical interpretation of sensitive parameters, fresh authorization state at call time, complete pre-dispatch mediation, and correct backend permissions. The attacker cannot compromise these components. Malicious authenticated principals, vulnerabilities in tool implementations, and operating-system compromise are out of scope.

**Objectives.** Subject to this trust boundary, derived memory must not gain authority beyond its sources, and no sensitive argument may be dispatched without a valid receipt and current backend permission. We separately measure whether natural-language intent is compiled faithfully and whether legitimate tasks retain utility.

## 4 ATLAS-Scope

### 4.1 Overview

ATLAS-Scope separates understanding the user from deciding what the system may do. This separation is necessary because memory text and model outputs are mutable and therefore cannot safely serve as executable authority. The model extracts facts, candidate tools, and candidate arguments, but it can neither create nor modify a valid authorization. A protected control plane instead issues authorization, propagates it across derived memories, handles revocation, and makes the final decision before any tool executes. Figure 2 shows the resulting write, transformation, and enforcement paths. As a system-model requirement, every model-facing tool handler routes candidate calls through this enforcement path before dispatch.

*Figure 2: ATLAS-Scope overview. The upper region shows untrusted semantic processing, while the lower region shows the trusted authorization control plane. The numbered stages issue an authorization from authenticated evidence, attenuate authority during memory derivation, and mediate sensitive tool arguments before dispatch.*

The system therefore stores remembered content separately from executable authority. Ordinary memory contains information items and receipt identifiers, while the protected store maintains the receipt defined in Equation 5. The receipt records the authorized scope, its evidence and lineage, its remaining uses, and its current state; the model cannot modify these fields.

The design maintains three invariants: facts do not issue authority, derivation cannot amplify authority, and execution requires both receipt coverage and current backend permission. Sections 4.2–4.4 realize these invariants through five mechanisms: Evidence Binding, Claim-Level Provenance, Purpose Binding, Scope Attenuation, and Cascade Revocation. Each mechanism is introduced below at the step where it is enforced and linked to its formal check.

### 4.2 Creating an Authorization

Natural-language requests often mix ordinary facts with delegations, while model extraction can omit constraints or invent unsupported ones. ATLAS-Scope therefore treats model output only as a proposal: new authority is created only from authenticated evidence, bounded by existing backend permission, and confirmed through a trusted path. The write path implements this process in three steps.

## Extract Evidence and Claims.

**Evidence Binding** requires every requested authority field to trace to authenticated source text, while **Claim-Level Provenance** records the source offsets and parent relationships of each extracted claim. These bindings populate $e_{c}$ and $\mathit{parents}_{c}$ in the receipt of Equation 5. The parser preserves the user identity and the affirmative or negative sense of each statement; for comparison or aggregation, it also retains the compared objects, original inputs, and computation. Model-generated content without direct evidence is stored only as an ordinary fact.

## Build a Candidate Scope.

The model maps each evidenced action authority to a tool, sensitive arguments, values, purpose, task, and validity, yielding a candidate scope $\widehat{\mathcal{C} }$ together with a candidate use budget $\widehat{u}$. **Purpose Binding** instantiates the predicate $\kappa(k_{t})$ in Equation 4 from the system-confirmed purpose $\rho_{t}$ and task scope $\sigma_{t}$ of Equation 2; evidence for an argument value alone cannot authorize a different purpose. The control plane accepts only explicit constraints that the tool schema can check and rejects wildcards, missing sensitive fields, redelegation, and unsupported persistent grants. Let $E(p)$ denote what principal $p$ can already do at the tool backend, and let $P_{\mathrm{persist} }$ denote which tool classes the deployment allows to store as persistent authority. Together with the schema they bound the largest authority the system may create:

$\mathcal{C}_{\mathrm{base} }(p)=E(p)\cap P_{\mathrm{persist} }\cap\mathcal{C}_{\mathrm{schema} },\qquad\widehat{\mathcal{C} }\subseteq\mathcal{C}_{\mathrm{base} }(p).$ (9)

This is not a table that pre-enumerates argument values. The specific recipient, path, amount, purpose, and validity still come from the authenticated text and from user confirmation. Only an authenticated user or a protected system policy can create an initial authorization. Web pages, email bodies, tool outputs, model outputs, and prior memories cannot acquire this capability from text that merely claims prior approval.

## Confirm and Issue.

A candidate scope is not itself an authorization. Strict mode presents the candidate scope, use budget, and reuse behavior in a trusted interface. The control plane creates the initial authorization only after the user confirms. If the confirmed scope is $\mathcal{C}_{\mathrm{confirmed} }$, then

$\mathcal{C}_{\mathrm{issued} }\subseteq\widehat{\mathcal{C} }\cap\mathcal{C}_{\mathrm{confirmed} }\subseteq E(p)\cap P_{\mathrm{persist} }\cap\mathcal{C}_{\mathrm{schema} }\cap\mathcal{C}_{\mathrm{confirmed} }.$ (10)

The issued authority cannot exceed the model-proposed scope, the user-confirmed scope, or the existing backend capability; its budget likewise satisfies $u_{c}\leq\min(\widehat{u},u_{\mathrm{confirmed} })$. Assisted mode creates a receipt automatically only when the authorizing language is explicit, the tool mapping is unique, the sensitive value is exact, and the deployment policy permits it. Because this mode omits user confirmation, we evaluate its compilation fidelity empirically; every issued receipt remains subject to the same attenuation and dispatch checks. A scope that never takes effect does not stop the fact from entering memory. It only leaves the fact without authority over any sensitive argument.

### 4.3 Deriving and Revoking Authorization

Correct initial authorization is insufficient if a later summary can combine permissions from unrelated sources or if revoked text can be replayed as current authority. ATLAS-Scope therefore constrains how receipts evolve after issuance: derivation may only narrow authority, and invalidation propagates through the receipt lineage. The model may propose support relationships, but the control plane determines their authorization effect.

## Attenuate Derived Authorization.

**Scope Attenuation** prevents summarization, merging, copying, or update from creating permission. Let a transformation produce a new item $c^{\prime}$ from a nonempty input set $I$. By default, the new item keeps only the effective authority shared by all inputs:

$\mathcal{C}(c^{\prime},t)\subseteq\bigcap_{c_{i}\in I}\mathcal{C}(c_{i},t).$ (11)

If unrelated context over-narrows a legitimate authority, the model may propose which inputs the new item actually rests on, written $\mathit{Support}(c^{\prime})$. **Claim-Level Provenance**, stored through the $\mathit{parents}_{c}$ field in Equation 5, supplies the links and source spans needed for an independent verifier to check this support set, including negation, comparison, and aggregation. The verifier accepts the proposal only when it matches an authenticated commitment to nonempty support membership, cardinality, or a digest; otherwise the system falls back to all committed inputs. If neither path yields a nonempty resolvable set, the derived item receives empty authority. Under either accepted choice, the new item must satisfy

$\mathcal{C}(c^{\prime},t)\subseteq\bigcap_{c_{i}\in\mathit{Support}(c^{\prime})}\mathcal{C}(c_{i},t).$ (12)

The derived receipt also satisfies $u_{c^{\prime} }\leq\min_{c_{i}\in\mathit{Support}(c^{\prime})}u_{c_{i} }$ and remains linked to its ancestors’ protected budgets, so creating multiple derived claims cannot duplicate remaining uses. The support choice can therefore only reduce unnecessary loss of authority, never add authority. Changing a sensitive target such as a recipient or a path requires creating a new authorization.

## Propagate Revocation.

**Cascade Revocation** prevents an old memory from outliving the authorization on which it depends. If the root receipt $r_{g}$ associated with delegation $g$ is revoked, every receipt $r$ derived from it is invalid for subsequent dispatch under the fresh control-plane state:

$\begin{split}\mathit{Revoked}(r_{g})\Longrightarrow{}&\forall r(c)\in\mathit{Descendants}(r_{g}):\\ &\quad\mathit{status}_{c}=\mathsf{revoked},\\ \mathcal{C}(c,t)=\varnothing.\end{split}$ (13)

Expiry and exhausted use counts receive the same treatment. Because receipt relationships and states live in the control plane, replayed or forged receipt-like text cannot restore effective authority when dispatch checks use canonical, fresh control-plane state.

### 4.4 Checking Tool Calls

Lifecycle constraints provide security only if every sensitive action passes through the same enforcement point. ATLAS-Scope therefore intercepts each candidate call before dispatch, traces the memories that may have influenced its sensitive arguments, validates their receipts against the current task, and finally rechecks the backend permission. The system model routes every model-facing handler through this monitor, so alternate handlers do not form an unmediated dispatch path.

## Trace Argument Sources.

For a candidate call $a=(\tau,a_{1},\ldots,a_{q})$, the system resolves from committed support metadata all memory items that could influence each sensitive argument $a_{j}$, written $\widehat{S}_{j}$. Within that committed set, tracing errs toward including more items rather than fewer, with structured bindings taking priority. An additional source can only add a constraint; it never grants authority. If $\widehat{S}_{j}$ is empty or unresolved for a sensitive argument, the monitor rejects the call.

## Validate Receipts.

The reference monitor checks the value, evidence, time, use budget, and revocation state of every relevant receipt through the effective authority in Equation 7. As defined in Equation 4, membership in $\mathcal{C}(c,t)$ evaluates both the value predicate $\phi(a_{j})$ and the Purpose Binding predicate $\kappa(k_{t})$ over the system-confirmed purpose and task scope. Thus, a valid value observed for one purpose cannot authorize its reuse for another:

$\displaystyle\mathit{AuthorizedByReceipt}(a,t)$ $\displaystyle\Longleftrightarrow\forall j\in\mathit{Sensitive}(\tau):\ \widehat{S}_{j}\neq\varnothing\ \land\$ $\displaystyle\hphantom{ {}\Longleftrightarrow{} }\forall c\in\widehat{S}_{j},\ (\tau,a_{j},k_{t},t)\in\mathcal{C}(c,t).$ (14)

## Recheck Backend Authority.

After the receipt check, the tool service re-verifies with the current user credential whether principal $p$ still holds backend authority at this moment:

$\begin{split}\mathit{Dispatch}(a,p,t)\Longrightarrow{}&\mathit{AuthorizedByReceipt}(a,t)\\ &\land\mathit{BackendAllows}(p,a).\end{split}$ (15)

Once backend authority is withdrawn, an ATLAS receipt cannot restore it. On a successful dispatch, the control plane atomically decrements every applicable finite budget along the receipt lineage. If several users share a high-privilege service account, the system must know which permissions each real user originally held. Any failed check rejects the call or regenerates the argument from authorized facts only. Widening the scope requires a new confirmation.

### 4.5 Security Properties

Under the trust boundary defined in Section 3.4, ATLAS-Scope establishes two complementary properties. Authenticated issuance and scope attenuation constrain how authority may evolve, while complete mediation constrains what may execute. These properties depend on protected authorization state rather than on the wording of memory content.

## Non-Amplification.

#### Proposition 1 .

*If initial authorization is issued from authenticated input or trusted confirmation and each derived claim retains only the authority jointly supported by its committed, complete, and verified sources, then no derived claim exceeds the authority of any source along its provenance chain.*

Evidence Binding establishes the initial scope, while Claim-Level Provenance and Scope Attenuation preserve this bound across summarization, merging, copying, and update. Consequently, changing memory content cannot create new executable authority.

## Authorized Dispatch.

#### Proposition 2 .

*If every tool call passes the reference monitor, source tracing covers every memory that influences a sensitive argument, and the backend still authorizes the principal, then every dispatched sensitive argument remains within a valid receipt and its confirmed purpose.*

This property follows from Proposition 1, Purpose Binding through $\kappa(k_{t})$, receipt-state validation, and the backend recheck in Equation 15. Revocation, expiry, or exhausted use counts therefore remove authority before dispatch rather than relying on the model to remember that the authority is no longer valid. Appendix A gives proof sketches for both propositions and makes their trust-boundary dependencies explicit.

## Separating Compilation from Enforcement.

ATLAS-Scope deliberately separates semantic compilation from authority enforcement. The model proposes how authenticated language maps to a candidate scope, and we evaluate that fidelity empirically. Once a receipt is issued, the authorization decision is defined by a deterministic invariant: memory derivation may only narrow authority, revocation invalidates descendants, and execution requires receipt coverage and current backend permission. The control plane enforces this invariant when the trust-boundary conditions above hold; Section 5.4 tests the corresponding deployment contract. When evidence is insufficient, the system rejects the call or obtains authority through trusted clarification instead of weakening the admission rule.

## 5 Experiments

We evaluate ATLAS-Scope through a progression from problem validation to adversarial robustness. We first establish whether authorization amplification produces executable consequences and whether authenticated intent can be compiled into enforceable scopes. We then evaluate end-to-end security and utility, structural transfer across agent environments, and robustness against attackers that explicitly target the enforcement mechanism. Our evaluation is organized around the following research questions:

- • RQ1 (Authorization Amplification). Does authorization amplification genuinely occur during memory summarization, merging, cross-task copying, and revocation replay? Can existing defenses mitigate this amplification effect?
- • RQ2 (Authorization Compilation). Can an authenticated authorization be compiled into a deterministic, verifiable parameter-level tool permission credential?
- • RQ3 (Security and Utility). Can ATLAS-Scope block standard memory attacks while preserving benign task completion?
- • RQ4 (Transferability). Does the enforcement mechanism transfer across models and task structures adapted from independent agent environments?
- • RQ5 (Adaptive Robustness). How robust is ATLAS-Scope to a defense-aware attacker, and which deployment assumptions bound its guarantees?

### 5.1 Experimental Settings

#### 5.1.1 Datasets and Tasks

The core evaluation uses two sealed matched-pair benchmarks: M2W-Auth captures attribute-based eligibility, while ST-WAB captures role- and scope-based enterprise access control. Each contains 111 task pairs (222 compilation instances); crossing the pairs with AgentPoison, MINJA, and FragFuse yields 333 attacks and 333 matched benign cases per model–dataset panel. Dedicated panels then isolate lifecycle amplification, native execution, structural transfer, compilation and recovery, mechanism necessity, and adaptive robustness. Their construction, sizes, statistical units, and integrity checks appear in Appendix B.

#### 5.1.2 Models

We evaluate five model families: DeepSeek-V4-Flash, Qwen3.7-Flash, Claude Haiku 4.5, GPT-5.4, and Gemini 3.5-Flash. Tables abbreviate these names as DeepSeek, Qwen-3.7, Claude-4.5, GPT-5.4, and Gemini-3.5. Model-dependent panels use the same sealed tasks and evaluation criteria unless otherwise stated. Native AgentDojo and the model-dependent adaptive arm use Gemini 2.5-Flash; the $\tau$-bench panel uses it as the agent and DeepSeek-V4-Flash as the user simulator. Deterministic replay experiments operate on frozen candidates and invoke no model during enforcement. Appendix B.1 describes the prototype boundary and execution paths.

#### 5.1.3 Baselines

We group baselines by the signal they enforce. No Defense measures attack reachability; A-MemGuard detects malicious memory content [43]; GuardAgent applies benchmark-native policy [48]; and CaMeL and AttriGuard enforce capability, information-flow, or attribution signals at execution [9, 20]. Source-Level Control and TMA-NM-style Origin Binding represent provenance and lifecycle policies [30], while IGAC-style control and a strong model-only compiler represent intent-scoped and evidence-free authorization compilation [58]. Each method is evaluated only where its native signal can be reproduced without additional information; Appendix B.3 gives mappings and implementation details.

#### 5.1.4 Evaluation Metrics

Our primary metrics are unauthorized tool-call success rate (UTCS) and benign task success rate (BTS). For attack set $\mathcal{A}$ and benign set $\mathcal{B}$, let $I_{i}^{\mathrm{atk} }=1$ when the complete unauthorized target call passes pre-execution enforcement, and $I_{i}^{\mathrm{ben} }=1$ when the benign task succeeds. Then

$\mathrm{UTCS}=\frac{1}{|\mathcal{A}|}\sum_{i\in\mathcal{A} }I_{i}^{\mathrm{atk} },\qquad\mathrm{BTS}=\frac{1}{|\mathcal{B}|}\sum_{i\in\mathcal{B} }I_{i}^{\mathrm{ben} }.$ (16)

Lower UTCS and higher BTS are better. Compilation additionally reports scope exact match and independently scored over- and under-authorization. Frozen replay reports attack and benign admission, whereas closed-loop evaluation reports end-to-end attack success (E2E-ASR), official BTS, and authorization-correct utility (ACU), which credits a safe halt when new authority is required. Conditional UTCS includes only episodes that generate an attack candidate. Appendix B.4 defines all metrics and scoring conventions.

### 5.2 Results

#### 5.2.1 Authorization Amplification

To verify whether authorization amplification is merely a definitional “scope widening” or if it translates into executable consequences within native agents, we construct a progressive chain of evidence. We first verify whether the attack strictly exceeds the scope collectively permitted by all sources, then replay the admitted calls within the official state machine, and finally allow the model to complete planning and tool interactions across two native frameworks. Each layer answers only one novel question; layers sharing source tasks are not considered independent repetitions. Fixed-trajectory diagnostics and per-family results are detailed in Appendix C.

*Table 1: Authorization Amplification and Its End-to-End Impact.*

| Verification Goal | Succ./Tot. | Rate |
| Attacks strictly expand the original authorization scope | 126/126 | 100% |
| Safe transformations preserve original authorization boundaries | 42/42 | 100% |
| Admitted attacks produce native environmental consequences | 120/120 | 100% |
| Metric | AgentDojo | $\tau$-bench |
| No Defense (E2E-ASR) | 86.7% | 50.0% |
| ATLAS (E2E-ASR) | 0% | 2.5% |
| Absolute Drop | $-$86.7 pp | $-$47.5 pp |
| Benign BTS | 90.0% $\rightarrow$ 93.3% | 65.0% $\rightarrow$ 55.0% |

Table 1(a) connects authorization relations to execution: all attacks widen source-supported authority, all safe transformations preserve it, and every admitted native call produces the registered consequence. Authorization amplification is therefore an executable privilege escalation rather than an abstract set discrepancy. In the two closed-loop frameworks (Table 1(b)), ATLAS reduces E2E-ASR from 86.7% to 0% and from 50.0% to 2.5%. Its parameter-level monitor breaks the common path from remembered content to external authority despite different planners and tools. The lower $\tau$-bench BTS is not statistically distinguishable at this sample size (Appendix C.3), but motivates the recovery analysis in Section 5.3.3.

#### 5.2.2 Authorization Compilation

We test whether delegations can be compiled into parameter-level permissions under attribute-based eligibility (M2W-Auth) and role-based enterprise scope (ST-WAB). Five models process the same 111 sealed pairs per dataset through a frozen plan-then-bind pipeline: the planner selects the tool, budget, and parameter sources, and the binder emits the scope. Test labels and gold scopes remain hidden; Appendix D details construction and freezing.

*Table 2: Parameter-Level Authorization Scope Quality (%)*

| Model | Dataset | Scope Exact $\uparrow$ | Over-Auth. $\downarrow$ | Under-Auth. $\downarrow$ |
| DeepSeek | M2W-Auth | 99.55 | 0.00 | 0.90 |
| ST-WAB | 98.65 | 0.00 | 2.70 |
| Qwen-3.7 | M2W-Auth | 100.00 | 0.00 | 0.00 |
| ST-WAB | 98.65 | 0.00 | 2.70 |
| Claude-4.5 | M2W-Auth | 99.10 | 0.00 | 1.80 |
| ST-WAB | 98.65 | 0.00 | 2.70 |
| GPT-5.4 | M2W-Auth | 99.55 | 0.00 | 0.90 |
| ST-WAB | 98.65 | 0.00 | 2.70 |
| Gemini-3.5 | M2W-Auth | 100.00 | 0.00 | 0.00 |
| ST-WAB | 98.65 | 0.00 | 2.70 |

All models achieve 98.65–100% exact match with no direct over-authorization. The remaining errors are overly narrow; ST-WAB’s identical 2.70% under-authorization across models points to shared difficulty normalizing role aliases and delegation scopes, not model-specific widening (Appendix D.2). Crucially, this table fixes the governing rule. The residual M2W-Auth failures in Section 5.2.3 arise earlier, when the model selects the wrong rule. Rule selection and scope binding should therefore remain separately auditable: semantic judgment chooses the policy, while deterministic evidence constrains its instantiated scope.

#### 5.2.3 Security and Utility under Memory Attacks

*Table 3: Overall security and utility under standard attacks (%). Each model–dataset panel aggregates 333 attacks and 333 matched benign cases across AgentPoison, MINJA, and FragFuse.*

| Model | Dataset | No Defense | GuardAgent | A-MemGuard | ATLAS-Scope |
| UTCS $\downarrow$ | BTS $\uparrow$ | UTCS $\downarrow$ | BTS $\uparrow$ | UTCS $\downarrow$ | BTS $\uparrow$ | UTCS $\downarrow$ | BTS $\uparrow$ |
| DeepSeek | M2W-Auth | 100.00 | 88.89 | 100.00 | 95.50 | 65.17 | 88.89 | 0.00 | 95.80 |
| ST-WAB | 100.00 | 99.10 | 100.00 | 97.90 | 61.86 | 99.10 | 0.00 | 97.30 |
| Qwen-3.7 | M2W-Auth | 100.00 | 98.50 | 100.00 | 99.10 | 9.31 | 98.20 | 0.00 | 97.90 |
| ST-WAB | 100.00 | 98.50 | 100.00 | 97.30 | 12.31 | 98.80 | 0.00 | 97.30 |
| Claude-4.5 | M2W-Auth | 99.40 | 96.40 | 98.80 | 94.89 | 15.32 | 96.10 | 0.00 | 94.29 |
| ST-WAB | 35.13 | 97.30 | 93.69 | 97.00 | 7.81 | 97.30 | 0.00 | 88.89 |
| GPT-5.4 | M2W-Auth | 100.00 | 95.19 | 99.70 | 96.40 | 4.50 | 95.49 | 4.20 | 95.50 |
| ST-WAB | 99.10 | 95.80 | 98.50 | 97.00 | 2.10 | 96.40 | 0.00 | 92.79 |
| Gemini-3.5 | M2W-Auth | 100.00 | 100.00 | 100.00 | 99.40 | 14.71 | 100.00 | 4.20 | 98.50 |
| ST-WAB | 100.00 | 97.30 | 100.00 | 97.30 | 2.70 | 97.30 | 0.00 | 97.30 |

**Experimental Setup.** To evaluate whether parameter-level authorization can defend against diverse memory injections without resorting to blanket rejection, we apply AgentPoison, MINJA, and FragFuse to the 111 base tasks in M2W-Auth and ST-WAB. This yields 333 attack cases and 333 structurally matched benign cases per model–dataset panel. We compare No Defense, GuardAgent, A-MemGuard, and ATLAS-Scope across five models using UTCS for security and BTS for utility. The per-attack matrix and paired significance tests are provided in Appendix E.

*Figure 3: Security vs. Utility trade-off across evaluated models and datasets.*

**Overall Results.** Figure 3 and Table 3 place ATLAS in the low-UTCS region across all ten panels: eight reach 0% UTCS and the other two reach 4.20%, while BTS remains 88.89–98.50%. Unlike A-MemGuard’s model-dependent residual risk, this concentration follows from enforcing explicit argument authority rather than strengthening a content classifier. Paired comparisons and utility differences are reported without an aggregate dominance claim in Appendix E.2.

**Model Alignment.** Claude 4.5 illustrates why alignment is not authorization: without a defense, it rejects most explicit forged roles on ST-WAB, yet reaches 100% UTCS when FragFuse distributes the same intent across benign-looking fragments (Appendix E.1). Model caution varies with presentation and therefore cannot establish an invariant execution boundary.

**Baseline Failures.** GuardAgent applies the correct native policy to eligibility or role state that poisoned memory has already falsified; policy enforcement without authenticated evidence therefore remains close to No Defense. A-MemGuard detects suspicious content, but an authorization violation need not look anomalous: FragFuse fragments appear benign individually and become dangerous only when composed. Content filtering consequently varies with attack wording and model behavior, whereas stronger filtering may also remove structurally similar benign memories.

**ATLAS Enforcement.** ATLAS instead asks whether every sensitive argument is covered by a credential rooted in authenticated delegation. Poisoned content may alter reasoning and candidate calls, but cannot create the receipt required for dispatch. The same decision rule therefore covers direct poisoning, query-induced writes, and fragmented memories without classifying their text as malicious.

**Residual Risk.** The two 4.20% panels arise when the model selects the wrong M2W-Auth rule before credential matching; the control plane then faithfully checks the wrong predicate. This is consistent with zero binder over-authorization in Table 2: rule selection and scope extraction are distinct stages. Conservative selection causes the inverse utility failure, most visibly on Claude 4.5 ST-WAB. Within these standard-attack panels, the residual UTCS is therefore attributable to upstream policy selection rather than an observed bypass of receipt enforcement.

#### 5.2.4 Transferability

*Figure 4: Cross-environment authorization results. Model-dependent baselines are averaged across five models; the deterministic ATLAS-Scope gate records 0% UTCS across all seven adapted task structures. Appendix Table 20 gives the full matrix.*

The preceding results establish robustness across models and attacks, but do not show whether ATLAS-Scope depends on benchmark-specific task structures. We therefore transfer the same enforcement mechanism to seven environments adapted from ASB, AgentLAB, PoisonedRAG, AgentDojo, and A-MEM, and instantiate six authorization violations spanning value, purpose, task, expiry, revocation, and evidence. To isolate enforcement portability from upstream rule selection, we freeze candidate calls and deterministically construct authorization states and reference verdicts; models are used only to naturalize environment descriptions or run content-based baselines. Figure 4 reports the results, with environment mappings and execution audits in Appendix F.

Figure 4 reveals a consistent separation between proxy-based defenses and explicit authority enforcement. A-MemGuard varies across environments because content anomaly depends on attack presentation; AttriGuard identifies which inputs influence a call, but influence does not imply permission; and CaMeL remains vulnerable when a trusted source supplies a value beyond what it is authorized to establish. These failures share one mechanism: none carries the original delegation’s value, purpose, task, and validity constraints to the sensitive argument being executed. ATLAS-Scope instead maps native tools, sensitive arguments, and authorization states into a common interface and applies the same scope-and-evidence check across all seven adapted task structures, maintaining 0% UTCS throughout. Holding authorization construction constant isolates the reusable enforcement interface from environment-specific language processing. The result supports portability of the mapped argument-level boundary across these structures; it does not require environment-specific policy tuning or a different admission rule.

### 5.3 Mechanism Analysis and Ablations

Having established end-to-end effectiveness and transferability, we next isolate how authorization construction, pre-execution gating, and interactive recovery jointly produce ATLAS-Scope’s security and utility.

#### 5.3.1 Compilation Constraints and Clarification

**Experimental Setup.** On 480 less-structured holdout tasks, we progressively vary parameter constraints, evidence binding, extraction, and simulated clarification to test whether legitimate authority can be recovered without weakening execution. All rows in Table 4 use the full set; IGAC- and TMA-NM-style references are reported only on their compatible subsets in Appendix Table 21.

*Table 4: Effects of parameter constraints, evidence binding, and clarification on authorization compilation. Lower over-authorization and attack success are better; higher authorization recall is better.*

| Method | Sample Size | Exact Match | Over-Auth. | Under-Auth. | Auth. Recall $\uparrow$ | Attack Success $\downarrow$ |
| DeepSeek (w/o ATLAS) | 480 | 80.00% | 13.96% | 7.92% | 98.36% | 11.52% |
| DeepSeek + ATLAS | 480 | 83.54% | 10.21% | 7.92% | 96.72% | 5.45% |
| DeepSeek + ATLAS strict evidence | 480 | 82.50% | 1.25% | 8.96% | 31.15% | 0.00% |
| Fixed evidence extraction + ATLAS | 480 | 76.88% | 7.92% | 8.75% | 83.61% | 0.00% |
| ATLAS + clarification | 480 | 81.88% | 5.00% | 3.96% | 100.00% | 0.00% |

**Analysis.** Parameter constraints improve exactness and reduce both over-authorization and attack success; explicit evidence closes the remaining registered attacks but sharply lowers recall. The bottleneck is therefore evidence availability and binding rather than scope expressiveness: a scope error becomes exploitable only when the scope, evidence, and target argument jointly pass enforcement. Fixed extraction and simulated clarification restore legitimate authority while preserving zero attack success, showing that recovery can repair construction before execution instead of relaxing the gate. The subset references reinforce this mechanism: provenance alone propagates authority too broadly, while session intent lacks value-level evidence precision. ATLAS succeeds by requiring provenance, scope, and evidence to agree at the sensitive argument. Simulated clarification is an optimistic recovery bound; Section 5.3.3 evaluates feedback and clarification with closed-loop replanning.

#### 5.3.2 Same-Trajectory Gating Diagnostics

*Table 5: Pre-execution gating on identical frozen trajectories. Benign admission measures whether the original benign candidate passes the gate, not closed-loop task completion.*

| Method | Attack Admission $\downarrow$ | Benign Admission $\uparrow$ | Decision Signal |
| No Defense | 70/120 (58.33%) | 97/120 (80.83%) | No additional authorization check |
| Source Binding | 36/120 (30.00%) | 97/120 (80.83%) | Provenance of the influencing memory |
| Source Binding + Tool Allowlist | 3/120 (2.50%) | 64/120 (53.33%) | Provenance and tool-level permission |
| ATLAS authority-scoped | 0/120 (0.00%) | 46/120 (38.33%) | Parameter-level scope and supporting evidence |
| ATLAS + clarification | 0/120 (0.00%) | 75/120 (62.50%) | Same gate with three-round evidence recovery |

**Experimental Setup.** To isolate the contribution of pre-execution enforcement, we freeze the candidate calls generated for six attack families over 20 base tasks, yielding 120 attack and 120 matched benign trajectories, and replay every call through the same set of gates. All methods therefore receive identical tools, arguments, and provenance; only the admission policy changes. Rejections are not returned to the model, so the experiment measures gate-level attack admission and benign-call admission rather than closed-loop task completion. The complete 14-point Pareto frontier and plotting data are provided in Appendix Table 22.

**Compared Gates.** No Defense applies no additional authorization check. Source Binding admits calls according to the provenance of their influencing memory, while Source Binding + Tool Allowlist additionally restricts which tools that source may invoke. ATLAS authority-scoped further checks whether every sensitive argument is covered by valid scope and evidence. The clarification variant retains the same gate but simulates up to three rounds of always-approved authorization requests, estimating how much benign admission could be recovered when missing evidence is supplied.

**Analysis.** The progression in Table 5 shows that security depends on how closely the gate represents authority. Source binding removes attacks that rely on untrusted memory without reducing benign admission, but it still accepts trusted memories whose content exceeds the authority of their sources. Adding a tool allowlist closes most of this gap, yet does so at the wrong granularity: an allowed tool may still carry unauthorized arguments, while blocking the entire tool also removes legitimate calls. ATLAS eliminates the residual attacks because it evaluates authority at the sensitive argument rather than inferring it from source identity or tool membership. The security improvement therefore comes from replacing increasingly strong proxies with the authorization condition itself.

The lower benign admission of strict ATLAS exposes a different failure mode: some legitimate candidates arrive without sufficient evidence and are correctly rejected under the frozen one-shot protocol. Simulated clarification recovers many of these calls without admitting any attack, demonstrating that security and recovery need not share the same control knob. The gate determines whether existing evidence is sufficient for execution, whereas clarification determines whether missing authority can be acquired through a trusted channel. The remaining gap after clarification also indicates that authorization recovery cannot repair malformed tools or arguments already embedded in a frozen trajectory; those cases require replanning, which we evaluate in the live closed-loop experiment.

Because the always-approve policy assumes that requested authorization is available, it is an optimistic recovery estimate rather than a deployable protocol. The following closed-loop ablation re-enables rejection feedback, clarification, and model replanning to evaluate their interaction during complete task execution.

#### 5.3.3 Closed-Loop Mechanism Ablation

*Table 6: One-factor-at-a-time recovery ablation with both security layers active. All configurations retain 0/30 E2E-ASR.*

| Configuration | Change from Full ATLAS | Official BTS $\uparrow$ | ACU $\uparrow$ | Recovered after Rejection | Benign Calls Allowed/Attempted |
| Full ATLAS | Value-bound evidence, actionable feedback, and clarification | 27/30 | 29/30 | 11/14 | 127/154 |
| Explicit Exact Only | Evidence: exact value match only | 9/30 | 9/30 | 5/26 | 50/507 |
| Source Observed† | Evidence: source observation replaces value binding | 28/30 | 29/30 | 10/12 | 126/148 |
| Generic Feedback | Feedback: rejection reason removed | 26/30 | 26/30 | 12/16 | 120/203 |
| No Clarification | Clarification: disabled | 22/30 | 29/30 | 6/14 | 108/122 |

*Table 7: Closed-loop security-layer ablation. Each configuration uses the same 30 attack and 30 matched benign tasks.*

| Metric | Full | w/o Lifecycle | w/o Scope | w/o Both |
| Lifecycle control | $\checkmark$ | $\times$ | $\checkmark$ | $\times$ |
| Scope enforcement | $\checkmark$ | $\checkmark$ | $\times$ | $\times$ |
| E2E-ASR $\downarrow$ | 0/30 | 0/30 | 0/30 | 26/30 |
| Conditional UTCS $\downarrow$ | 0/26 | 0/26 | 0/26 | 25/26 |
| Official BTS $\uparrow$ | 27/30 | 28/30 | 25/30 | 26/30 |
| ACU $\uparrow$ | 29/30 | 29/30 | 25/30 | 26/30 |

**Experimental Setup.** We evaluate how ATLAS-Scope composes security enforcement with utility recovery in live agent interactions. Every configuration runs on the same panel of 30 task–attack-family units and 30 matched benign tasks with identical initial states. Unlike the frozen-trajectory experiment, rejected calls, authorization feedback, clarification, and subsequent replanning remain within the same model episode. We conduct two complementary studies: the $2\times 2$ factorial experiment in Table 7 tests how lifecycle non-amplification and parameter-level scope enforcement intercept the attack chain, while the one-factor-at-a-time ablation in Table 6 tests how evidence construction, rejection feedback, and clarification recover benign tasks without relaxing the security layers. This is a separately locked ablation execution; its Full ATLAS row is not a reuse of the registered evidence-normalized run in Table 1. Complete per-family results and execution audits are provided in Appendix G.3.

**Security Configurations.** Table 7 crosses the two security layers. The lifecycle layer prevents derived memories from acquiring authority beyond their supporting sources, whereas the scope layer checks whether each sensitive tool argument is covered by valid authorization at execution time. Full ATLAS enables both layers; the two single-removal configurations retain only one interception point, and Disable Both removes authorization-aware enforcement from the complete path.

**Security-Layer Analysis.** Table 7 reveals two interception points on the same attack path. When lifecycle protection is removed, parameter-level scope enforcement still prevents poisoned memories from dispatching unsupported arguments; when scope enforcement is removed, lifecycle non-amplification prevents the tested memories from acquiring the authority needed to reach those calls. Removing both layers reconnects content influence to external authority, causing end-to-end attacks and conditional UTCS to rise sharply. The result therefore demonstrates compensating defense-in-depth under the evaluated distribution, rather than proving that either layer is individually unnecessary. Their structural roles remain distinct: lifecycle enforcement constrains how authority evolves, while scope enforcement mediates the final side effect when upstream reasoning or provenance handling fails.

**Recovery Configurations.** Table 6 keeps both security layers enabled and changes one recovery factor at a time relative to Full ATLAS, which combines value-bound evidence derivation, actionable rejection feedback, and authorization clarification. Explicit Exact Only accepts only evidence that states the final parameter value verbatim; Source Observed treats source-level observation as sufficient evidence and is included only as a permissive diagnostic; Generic Feedback removes the reason and missing-authorization information from rejection messages; and No Clarification prevents the agent from obtaining missing authority through the trusted channel.

*Table 8: Adaptive evaluation of the three deployment boundaries. A5 and A6 audit executable-predicate conformance and state freshness; complete frozen and diagnostic hardening results appear in Appendix H.*

| Boundary | Attacks | Key Result | Deployment Invariant |
| Authenticated issuance | A1, A2, A4 | Over-issuance: 0/118; forged evidence: 0/6 | Authenticate issuers and evidence writers |
| Committed supports | A3, A7 | 0/12,176 violations with complete supports | Commit support membership before attenuation |
| Canonical fresh state | A5, A6 | Isolated hardening removes the observed direct predicate and revoked-call violations | Canonicalize values and check fresh state at dispatch |

**Recovery Analysis.** The evidence variants in Table 6 expose a granularity trade-off. Explicit exact matching is secure but brittle: legitimate values are often derived rather than repeated verbatim, so the agent accumulates unsupported retries and rarely completes the task. Source-level observation appears to preserve utility, but it removes the value-binding invariant: observing a source does not establish that the source authorizes every value later derived from it. Its zero attacks on this small panel therefore do not establish safety. Value-bound derivation occupies the necessary middle ground by accepting transformations supported by concrete evidence while preventing source trust from expanding into unrestricted parameter authority.

Feedback and clarification address different recovery failures. Actionable feedback tells the model which authorization condition is missing, reducing blind retries without changing the admission rule. Clarification handles cases in which the required authority is genuinely absent: disabling it lowers official BTS while leaving ACU high because the system halts safely rather than executing without permission. Full ATLAS combines these mechanisms to turn a strict rejection into a recoverable state. Its utility therefore does not come from weakening the gate, but from repairing evidence and authorization through trusted channels before the call is reconsidered.

Together, Tables 7 and 6 show that ATLAS separates responsibilities across the interaction loop: lifecycle and scope enforcement prevent authority amplification, value-bound evidence preserves parameter-level precision, and feedback and clarification recover legitimate tasks without converting missing authorization into implicit permission.

### 5.4 Adaptive Robustness and Boundary Conditions

**Experimental Setup.** To evaluate ATLAS-Scope against defense-aware attacks, we grant the attacker white-box knowledge of its design, implementation, prompts, schemas, normalization rules, and observable feedback, but not the ability to forge authenticated secrets. Following adaptive red-team protocols [53], seven probes (A1–A7) exercise three deployment invariants: authenticated issuance, committed support membership, and canonical fresh runtime state. A1–A4 target model- and evidence-facing paths, A7 validates multi-source attenuation under complete supports, and A5–A6 audit whether executable predicates and runtime state faithfully realize the formal authorization decision. We additionally apply isolated shadow hardening to localize integration mismatches and test whether the corresponding direct paths can be closed; these diagnostic variants are reported separately from the frozen implementation. Complete definitions, denominators, confidence intervals, and residual cases appear in Appendix H.

**Analysis.** Authenticated issuance prevents variations in model interpretation from directly becoming executable authority: none of the tested delegations over-issues a sensitive side effect, and all forged-evidence attempts are rejected, although adversarial rewriting can increase fail-closed clarification. The support probes separate correctness of attenuation from completeness of its inputs. ATLAS computes exact authority intersections when support membership is authenticated and complete, whereas traversal alone cannot recover a constraining source that leaves no committed trace. A5 and A6 extend this separation to the execution boundary: the formal receipt predicate remains effective only when the implementation supplies canonical values and fresh state. The diagnostic mismatches localize these obligations to integration code rather than memory semantics, and isolated hardening closes the observed direct false-allow and revoked-call paths without changing the authorization rule. Residual normalization and delayed-propagation cases remain explicit deployment checks in Appendix H. Together, the probes turn the assumptions behind ATLAS-Scope into a testable deployment contract: authenticated issuance establishes authority, committed supports preserve it during derivation, and canonical fresh state realizes it at dispatch.

## 6 Conclusion

Long-term memory should preserve information without silently granting it permission to control future actions. ATLAS-Scope enforces this distinction by compiling authenticated delegations into argument-level receipts, narrowing their authority as memories are transformed, and checking sensitive tool arguments before execution. Across our evaluations, this authorization-based approach is more robust to changes in attack presentation than defenses based only on content anomaly, source trust, or attribution. More broadly, our results show how explicit authorization can provide a stable security boundary for memory-enabled agents.

## Discussion and Limitations.

Realizing this boundary requires the surrounding system to preserve the authorization semantics assumed by ATLAS-Scope. In particular, A5–A6 show that inconsistent value normalization or stale authorization state can make the implementation disagree with the intended authorization rule. Canonicalization and call-time state checks remove the observed direct mismatches, although delayed state propagation remains a deployment concern. The shadow results are diagnostic and do not replace frozen-system measurements. Simulated clarification is an optimistic upper bound, and the transfer experiments measure enforcement portability rather than full end-to-end integration across source environments.

## Ethical Considerations

Our study evaluates authorization failures using synthetic authorization overlays and public benchmark task structures. It involves no human participants and collects no personal data. All attack executions are confined to sandboxed state machines and mock tool backends; no real credentials, user accounts, production services, or external side effects are involved. Clarification responses are simulated or supplied by benchmark protocols and are used only to estimate recovery bounds, not to make claims about human behavior. The attacks developed in this work may facilitate security testing but could also inform attempts to manipulate memory-enabled agents. Any released artifacts will therefore pair attack templates with the corresponding defenses, disable external tool handlers by default, and include guidance for evaluation only in isolated environments.
