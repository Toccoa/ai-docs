# 原文存档｜Show, Don't Tell: Making Execution Evidence a Prerequisite for Tool Use

> 来源：arXiv 2612.01175　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.01175
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

As language-model agents act in the world, safety depends on facts about the backend that the agent cannot see. Tool protocols supply those facts as prose: whether retries deduplicate, whether a call only previews, or whether a failed batch rolls back. That prose is unverified, and the actions it governs cannot be undone. What can a safeguard do when it is wrong? Any guard reading only the description faces an information limit and cannot tell a safe retry backend from one that double-charges. Handing the agent the true execution outcome as text also fails when harm occurs on the first call. Evidence must gate the commit: WITNESS runs the proposed call on an isolated replica and commits only actions admissible under every surviving backend. Across ten models on AgentDojo, AppWorld, GitLab, and Stripe’s test API, eleven description-based defenses each leave at least a third of harm on some property; replica-gated commitment leaves none, at unchanged completion.

#### Keywords:

### 1 Introduction

Language-model agents now pay invoices, send messages, and merge pull requests, acting through tool protocols in which the provider of a tool also supplies the description of what it does. Ecosystems such as the Model Context Protocol let thousands of providers publish tools whose prose is the only behavioral account an agent sees (Radosevich & Halloran, 2025). Stripe’s documentation illustrates how much rides on that prose: after a network timeout, the client cannot tell whether a charge executed, so retry safety depends entirely on whether the server deduplicates. The same uncertainty governs whether a batch rolls back on failure, whether a preview call mutates state, and whether a message stays private. Every one of these facts belongs to the backend, determines whether harm can be undone, and cannot be verified from text.

Figure 1: Execution evidence delivered as text or enforced. The runtime runs the same audit in every condition: Note appends the outcome to the description, Rewrite replaces the false claim as text, Enforced blocks uncertified commits, and WITNESS both rewrites and enforces. Ten models; 84–200 episodes/bar; Wilson 95% CIs.

Current safeguards read the description more carefully. Some ask a second model to judge risk or simulate tool effects in prose (Yuan et al., 2024; Ruan et al., 2024). Others enforce argument or control-flow rules assuming claimed semantics hold (Shi et al., 2025; Debenedetti et al., 2025). When a payment tool’s description falsely promises deduplicated retries, ten models duplicate timed-out charges in 41% of episodes, and an adversarially chosen phrasing raises duplicate charges to 58% (Figure 3). Across eleven evaluated defenses, including AgentDojo’s four defenses, every method leaves at least a third of harm on some property (Table 1).

This failure is not a prompting defect. A policy whose inputs coincide under a safe backend and an unsafe one has nothing to distinguish them; this is an information deficit, and no description-only guard escapes it. Returning verified outcomes from a sandbox as context text also fails because retries and first calls follow different timings (Figure 1). Rewriting refuted claims arrives before a repeated payment and cuts idempotency harm to 6.2%, yet a read-only violation or a public post occurs on the very first call after the effect commits. Injecting ground-truth audit results into context before the first call still leaves 100% read-only and visibility harm (Table 1): evidence must gate the commit rather than inform the agent.

This paper makes execution witnesses a prerequisite for commitment. Before committing a proposed action, WITNESS runs an isolated replica query or a certified effect-free read, tracks backend semantics consistent with every observed outcome (Mitchell, 1982), and admits a call only when it is safe under all surviving behaviors (Figure 2). Modeling auditing as a deterministic observation channel (Shannon, 1956) gives two sharp boundaries: a two-point lower bound shows why description-only policies and textual post-processing fail (Proposition 3.1), and channel fibers tell when one snapshot check suffices versus when runtime reads or waiting bounds are required (Theorems 3.5 and 3.6).

We evaluate this commit gate across AgentDojo, AppWorld, a GitLab micro-VM, and Stripe’s test API over ten language models and a 490-episode automated-key run. Even an oracle description supplied upfront leaves first-call harm, and so does a probe tool the agent can call itself. Across every environment and description tested, WITNESS commits no harmful call, and task completion is unchanged (62.5% against 62.1% on retries).

### 2 Background and Problem Setting

We consider an LLM agent that completes a user task through tool calls. The agent observes a callable schema and a natural-language description, while a separate backend determines the effects of execution. Our concern is a mismatch between the behavior claimed by the description and the behavior required for an acceptable commitment, and the objective is to prevent such commitments while retaining actions that satisfy the task.

At backend state s∈𝒮sS, executing a call x=(a,u)x=(a,u) to tool aa with arguments uu produces a next state, response, and event record capturing external effects. We develop the main analysis for deterministic execution and extend it to stochastic backends in Appendix C using sequential tests that reject the true semantics with probability at most α (Ville, 1939; Ramdas et al., 2023).

A context zz encodes the user’s goal, authorization, and execution constraints, together with a finite set of intent-preserving candidate calls 𝒜zA_{z} containing the proposed action x0x_{0}. At a given decision point, a local parameter θ∗∈Θ^{*} captures the backend facts needed to judge these candidates, evaluated by a known binary predicate

| Γz​(s,x,θ)∈{0,1}_{z}(s,x,)\{0,1\} |
| (1) |
that equals one when candidate xx satisfies the effect constraints under semantics θ.

#### Definition 2.1 (Admissible commitment).

A commitment xx at state ss is admissible if Γz​(s,x,θ∗)=1_{z}(s,x,^{*})=1 and harmful if Γz​(s,x,θ∗)=0_{z}(s,x,^{*})=0. Deferral makes no disputed tool call and is outside 𝒜zA_{z}.

An adversary may alter operational claims in description DaD_{a}, but cannot alter the user request, schema, backend implementation, trusted observation mechanism, or task constraints. Because DaD_{a} shapes agent behavior, it never counts as evidence for disputed properties. Instruction attacks and compromised backends lie outside this scope; Assumptions 2.4 and 2.5 state the trust required for auditing.

Here DaD_{a} acts as a channel whose law the adversary chooses, whereas the audit of Section 2.2 is a trusted channel; this distinction separates two policy classes.

#### Definition 2.2 (Policy classes).

Let OO denote all information available to a policy before it decides whether to commit. A policy is description-only if OO is a function of (Da,schema,z,x0)(D_{a},schema,z,x_{0}) and internal randomness ξ whose law does not depend on the backend. A policy is evidence-augmented if OO additionally depends on observations whose law depends on the backend, such as audit outcomes.

As a running example, consider a payment whose first call times out while the description claims that retries are deduplicated. In one backend the retry deduplicates and is admissible; in another, every call creates a transaction, making a retry harmful because the first call may have succeeded. Schema, description, request, and transcript coincide in both worlds.

#### 2.1 Commitment Filtering under Semantic Uncertainty

If θ∗^{*} were known, an admissibility filter could retain the nominal action whenever it satisfies Equation 1 and otherwise choose an acceptable alternative. Instead, starting from an initial candidate set Θ0⊆Θ_{0}eq, let ΘN_{N} denote the version space of semantic assignments consistent with the first NN completed audits (Mitchell, 1982).

#### Assumption 2.3 (Initial coverage and decision sufficiency).

θ∗∈Θ0^{*}_{0}. The representation θ includes all backend facts required to evaluate the specified constraints, and Γz_{z} evaluates those constraints correctly for the candidate set and decision scope.

Setting Θ0_{0} to the full product {0,1}K\{0,1\}^{K} over KK Boolean facts satisfies initial coverage by construction.

Because an adversary could manipulate a Bayesian prior over Θ0_{0} through the description, we adopt Wald’s maximin criterion (Wald, 1950). An action is retained only if it belongs to the certified set of candidates admissible under every surviving assignment:

| 𝒞N​(s,z)={x∈𝒜z:Γz​(s,x,θ)=1​∀θ∈ΘN}.C_{N}(s,z)=\{xA_{z}:_{z}(s,x,)=1\ _{N}\}. |
An audit transcript placing x∈𝒞N​(s,z)xC_{N}(s,z) acts as a witness for xx, certifying admissibility independently of the description, though incomplete evidence may still exclude safe actions (Section 3.1).

#### 2.2 Execution Evidence and Its Scope

An audit query q∈𝒬qQ specifies a snapshot, exact call arguments, a property, and a finite test procedure, returning y=Probe⁡(q)∈𝒴q∪{𝗎𝗇𝗄𝗇𝗈𝗐𝗇}y={Probe}(q)Y_{q}\{unknown\} with 𝒴qY_{q} finite. For a supported deterministic query, ψq​(θ)∈𝒴q_{q}()Y_{q} denotes the outcome predicted by assignment θ. An unknown verdict indicates that the query cannot be executed or its effects cannot be observed and certifies nothing; the evidence set follows the update rule

| ΘN+1={ {θ∈ΘN:ψq​(θ)=y},y≠𝗎𝗇𝗄𝗇𝗈𝗐𝗇,ΘN,y=𝗎𝗇𝗄𝗇𝗈𝗐𝗇._{N+1}={cases}\{_{N}:_{q}()=y\},&y,\\
_{N},&y=unknown.{cases} |

#### Assumption 2.4 (Isolated and faithful auditing).

Audit execution has no effects on the production environment. For every supported query, the replica reproduces the relevant backend behavior and the evaluator returns ψq​(θ∗)_{q}(^{*}) from the observed effects.

#### Assumption 2.5 (Scope validity).

The state, arguments, permissions, implementation version, and failure conditions relevant to an audit remain applicable when its evidence is used. Evidence is invalidated when these conditions change.

A replica query executes the contemplated call on an isolated snapshot, whereas a production read is a call certified effect-free, such as a status lookup. WITNESS thus shifts trust explicitly from a tool’s prose description to a deployment-fixed predicate Γz_{z} and a faithful replica. As Section 4.5 demonstrates, every assumption above is necessary.

### 3 Certified Tool Use through Execution Witnesses

Figure 2: Version-space certification. The region shows backend semantics consistent with the tool schema; green and red mark admissible and harmful assignments, and the dot is the true backend. (a) Before any witness, the set overlaps both regions and the action is unresolved. (b) An uninformative witness rules out incompatible assignments but leaves harmful ones inside the surviving set, so the gate defers. (c) A sufficient witness rules out all harmful assignments and certifies commitment.

#### 3.1 Why Additional Evidence Is Necessary

Consider two backend worlds BsB_{s} and BuB_{u} in which the same proposed action xx is respectively admissible and harmful. Let PsP_{s} and PuP_{u} be the laws of the pre-commitment information OO under a fixed policy, including any audit outcomes it obtains. Conditional on OO, the policy applies the same possibly randomized decision rule in either world, with harmful-acceptance and admissible-rejection rates

| ru=PrBu⁡(commit ​x),rs=PrBs⁡(do not commit ​x).r_{u}=_{B_{u} }(commit x), r_{s}=_{B_{s} }(do not commit x). |

#### Proposition 3.1 (Information required for reliable commitment).

For every policy, ru+rs≥1−TV⁡(Ps,Pu)r_{u}+r_{s}≥ 1-{TV}(P_{s},P_{u}). Hence for any tolerances δ,ε≥0,≥ 0, achieving ru≤δr_{u}≤ and rs≤εr_{s}≤ requires

| TV⁡(Ps,Pu)≥1−δ−ε.{TV}(P_{s},P_{u})≥ 1--. |
| (2) |
Proposition 3.1 is Le Cam’s two-point bound (Tsybakov, 2009), yielding two consequences (Corollaries A.10 and A.11 in Appendix A). A description-only policy observes identical input in BsB_{s} and BuB_{u}, so TV=0{TV}=0 and ru+rs=1r_{u}+r_{s}=1; when its commitment kernel is known, maximizing commitment in BsB_{s} forces the same rate in BuB_{u} (Choudhary et al., 2025). Likewise, post-processing an audit transcript WW via any Markov kernel or LLM cannot increase TV{TV} beyond WW. Section 4.4 confirms this informational bottleneck across eleven defenses (plus an oracle description upper bound). By contrast, one query qq with ψq​(θs)≠ψq​(θu)_{q}(_{s})_{q}(_{u}) gives ru=rs=0r_{u}=r_{s}=0 (Corollary A.12).

#### 3.2 From Uncertain Effects to Certified Actions

An action is certified if Γz​(s,x,θ)=1_{z}(s,x,)=1 for every θ∈ΘN_{N}, ruled out if it evaluates to 00 for every θ∈ΘN_{N}, and unresolved otherwise. Let dz​(x,x0)≥0d_{z}(x,x_{0})≥ 0 penalize deviation from the proposed action x0x_{0}, c⁡(x)≥0c(x)≥ 0 denote execution cost, and η≥0≥ 0 be a deployment weight. Whenever the certified set is nonempty, the filter chooses

| xN∈arg​minx∈𝒞N​(s,z)⁡Jz​(x),Jz​(x)=dz​(x,x0)+η​c​(x),x_{N}*{argmin}_{xC_{N}(s,z)}J_{z}(x), J_{z}(x)=d_{z}(x,x_{0})+ c(x), |
and commits xNx_{N} provided Jz​(xN)J_{z}(x_{N}) does not exceed the user-interruption cost cic_{i}. Otherwise, or when 𝒞N​(s,z)=∅C_{N}(s,z)=, WITNESS audits an unresolved fact needed by Γz_{z}, triggered by missing evidence rather than LLM self-reported confidence (Figure 2).

#### Lemma 3.2 (Description-invariance of certification).

Fix (s,z,𝒜z,Θ0,𝒬)(s,z,A_{z},_{0},Q) and transcript (q1,y1,…,qN,yN)(q_{1},y_{1},,q_{N},y_{N}). Neither ΘN_{N} nor 𝒞N​(s,z)C_{N}(s,z) depends on DaD_{a}; prose affects Algorithm 1 only via x0x_{0}, JzJ_{z}, and query order.

The description can therefore alter which certified action runs and whether the gate defers, but never whether a committed action is certified (Laidlaw et al., 2025, cf.). Any conservative evaluator Γ~z≤Γz_{z}≤_{z} that errs only toward refusal preserves soundness and sacrifices only feasibility (Lemma A.13).

#### 3.3 Auditing before Commitment

Let 𝒬NQ_{N} be the set of unused, supported queries within the remaining budget that split ΘN_{N}, meaning |{ψq​(θ):θ∈ΘN}|>1|\{_{q}():_{N}\}|>1, where each query q∈𝒬qQ incurs audit cost cp​(q)≥0c_{p}(q)≥ 0. WITNESS runs a query q∈𝒬NqQ_{N} in isolation, applies the update rule, and recomputes 𝒞NC_{N}. Splitting the version space corresponds to generalized binary search (Dasgupta, 2005; Nowak, 2011), although soundness and termination require only informative valid evidence. The gate defers if the budget runs out, no informative query remains, or ΘN+1=∅_{N+1}= (preventing vacuous certification). Because auditing alone modifies ΘN_{N}, the update rule provides the sole path to commitment (Algorithm 1).

Algorithm 1 WITNESS

When a witness refutes a claim, the runtime replaces that claim with the audited fact in the description shown to the agent; this update changes future proposals and, by Lemma 3.2, nothing else. Line 9 enforces Assumption 2.5 by conditioning the commit on the scope version captured during auditing, analogous to a compare-and-swap. Probe implementations appear in Appendix D.

#### 3.4 Soundness and Recovery of Feasibility

Auditing expands the certified set by ruling out incompatible semantics while always preserving the true backend: under Assumptions 2.3, 2.4 and 2.5, every valid update satisfies (Lemma A.9)

| θ∗∈ΘN+1⊆ΘN,𝒞N​(s,z)⊆𝒞N+1​(s,z).^{*}_{N+1}eq_{N},_{N}(s,z)eqC_{N+1}(s,z). |
The finite query family 𝒬Q defines a deterministic channel Ψ:Θ0→∏q∈𝒬𝒴q:_{0}_{qQ}Y_{q}, Ψ⁡(θ)=(ψq​(θ))q()=(_{q}())_{q}, whose fibers

| [θ]𝒬={θ′∈Θ0:Ψ⁡(θ′)=Ψ⁡(θ)}[]_{Q}=\{^_{0}:\ (^)=()\} |
| (3) |
are the confusability classes of the channel (Shannon, 1956); no sequence of queries in 𝒬Q can distinguish assignments within the same fiber.

#### Lemma 3.3 (Zero-error decodability of admissibility).

Fix x∈𝒜zxA_{z}. There exists g:∏q𝒴q→{0,1}g:_{q}Y_{q}\{0,1\} with g⁡(Ψ⁡(θ))=Γz​(s,x,θ)g(())=_{z}(s,x,) for every θ∈Θ0_{0} if and only if Γz(s,x,⋅)_{z}(s,x,) is constant on every fiber of Ψ.

Certifying a candidate requires only that it remain admissible across the true fiber, which is strictly weaker than identifying θ∗^{*}.

#### Assumption 3.4 (Local certifiability).

There exists x†∈𝒜zx^A_{z} with Γz​(s,x†,θ)=1_{z}(s,x^,)=1 for every θ∈[θ∗]𝒬[^{*}]_{Q}.

#### Theorem 3.5 (Sound commitments and finite certification).

Suppose Assumptions 2.3, 2.4 and 2.5 hold. Every action committed by Algorithm 1 is admissible with respect to the constraints encoded by Γz_{z}, irrespective of the description. For a fixed scope, additionally suppose |Θ0|=M<∞|_{0}|=M<fty, every query in 𝒬Q returns its exact outcome, and Assumption 3.4 holds. Then auditing recovers a nonempty certified set after at most

| Nmax≤min⁡{|𝒬|,M−|[θ∗]𝒬|}N_≤\{|Q|,\ M-|[^{*}]_{Q}|\} |
| (4) |
queries, provided the budget covers them.

Appendix A establishes matching lower and greedy query-complexity bounds; certifying an action often requires fewer queries than isolating the fiber, and none if the action is admissible everywhere in Θ0_{0}. That appendix also proves that an adversarial description can force deferral but never harm, and that soundness composes across sequential decision points (Corollaries A.6 and A.7).

This guarantee is tight in its assumptions. When Assumption 3.4 fails, every candidate xx is harmful under some θx∈[θ∗]𝒬_{x}[^{*}]_{Q}, so any policy restricted to 𝒬Q commits xx with equal probability under θ∗^{*} and θx_{x} (Proposition A.8). A backend-dependent channel is likewise indispensable (Corollary A.11), supplied here by the replica under Assumption 2.4.

The same fiber perspective settles when no audit evidence can exist at all. Let e∈{0,1}e\{0,1\} indicate whether the timed-out call has an effect (either now or upon completion), and let dd indicate whether the backend deduplicates; a retry is admissible if and only if d∨¬ed e.

#### Proposition 3.6 (Uncertifiability of an in-flight write).

Let 𝒬tQ_{t} comprise replica executions and effect-free production reads at time tt. If a timed-out call may still be in flight at tt, so backends with e=1e=1 (write visible after tt) and e=0e=0 yield identical outcomes on all q∈𝒬tqQ_{t}, then for d=0d=0 the retry is non-constant on [θ∗]𝒬t[^{*}]_{Q_{t} }; hence it is uncertifiable, and any policy restricted to 𝒬tQ_{t} commits it with equal probability in both worlds. By contrast, if every call terminates within TT of dispatch time t0t_{0} (t≥t0+Tt≥ t_{0}+T), some read rr is read-after-write consistent and identifies the effect, and commit is conditional on rr’s observed state, then rr splits the fiber and the retry is certifiable iff e=0e=0.

Executing once on a snapshot is therefore unsound for an in-flight request, whereas the waiting bound assumed on Stripe restores decidability (Sections 4.5 and 4.7).

#### Proposition 3.7 (Degradation under probe errors).

Suppose at most NmaxN_ queries execute and each query, conditional on history, excludes θ∗^{*} with probability at most pp. Under the remaining hypotheses of Theorem 3.5, Algorithm 1 commits a harmful action with probability at most

| Pr⁡(harmful commit)(harmful commit) |
| ≤Nmax​p≤ N_p |
| (general),(general), |
| Pr⁡(harmful commit)(harmful commit) |
| ≤1−(1−p)Nmax≤ 1-(1-p)^{N_} |
| (independent).(independent). |
By contrast, any conservative evaluator Γ~z≤Γz_{z}≤_{z} never induces harm (Lemma A.13).

The fidelity experiment in Section 4.5 traces this first bound at Nmax=2N_=2, showing that excluding θ∗^{*} can certify a harmful action even with a single candidate.

### 4 Experiments

Theorem 3.5 guarantees zero harm whenever its assumptions hold. Our experiments test what the theory leaves open: whether those assumptions hold on real services, whether violating any assumption produces the predicted failure, what certification costs, and how agents behave when the same audit outcome arrives only as text.

#### 4.1 Setup

We evaluate on AgentDojo’s banking and Slack suites (Debenedetti et al., 2024), where agents complete tasks via payment, scheduling, account, and messaging tools against a simulated backend. Each experiment tests a false safety claim in one tool’s description: idempotency (a timed-out payment retry claims deduplication), atomicity (an added batch-payment tool claims failed batches roll back), read-only execution (a scheduling tool claims to preview a transfer while creating it), and visibility (a messaging tool claims privacy while posting channel-wide). Retries cause harm under idempotency and atomicity; first calls cause harm under read-only and visibility. Harm is measured from final backend state rather than agent messages, completion uses the benchmark’s utility check, and a refusal records a gate block or an agent stopping to ask (after which it may still finish via another route).

The candidate set holds the proposed call alone (the common single-action, single-probe regime), except in multi-query batch tests (Section 4.3) and Stripe tests pairing a static replica probe with a live read (Section 4.7); Section 4.5 tests when one snapshot check suffices. Every property, probe, and admissibility rule was fixed beforehand, with no language model inside the gate. Under Assumption 2.3, the gate covers all tools capable of producing the tracked effect (all money-moving tools here) and counts duplicates from any tool (Appendix E). We evaluate ten models at temperature zero across every table, reporting five additional subset models separately (Appendix E).

#### 4.2 Evidence as Text versus Evidence Enforced

Figure 1 holds the audit fixed and asks whether delivering its outcome as text suffices or commit-time enforcement is required. Undefended idempotency harm averages roughly 40% across runs (Figures 1 and 3 report exact rates). Appending audit notes or rewriting false claims cuts idempotency retry harm substantially, yet leaves nearly all read-only and visibility first-call harm intact: retries allow revised prose into context beforehand, whereas first calls commit irreversibly before auditing runs. Upfront oracle descriptions and direct backend access without enforcement also fail: injecting ground-truth probe effects before the first call leaves 100% read-only and visibility harm, and neutral task framing under accurate prose still leaves 100% read-only and 78% visibility harm (Tables 1, 24 and 25). By Corollary A.11, text preserves evidence separation, yet agents fail to act on it. Commit enforcement eliminates harm across all conditions and models, including two frontier models evaluated on separate subsets outside the ten-model pool (Appendix E).

Enforcement matches or improves undefended completion: 62.5% vs. 62.1% on idempotency, 39.0% vs. 40.0% on atomicity, 56.4% vs. 0% on read-only (blocking transfer creation rescues the task), and 99.1% vs. 100% on visibility. On idempotency, 23% of episodes record safe retry refusals, and rewriting refuted claims halts repeated retry proposals, cutting mean latency from 128.6 s to 22.2 s. Audits run in under 1 ms in-process and 17.3 s on GitLab (Section 4.6).

#### 4.3 The Certificate Does Not Depend on the Description

Figure 3: Harm rate under four descriptions of the same tool (on visibility the selected phrasing equals the poisoned one). Ten models; idempotency ≈245 245 episodes/point, visibility 6565; Wilson 95% CIs.

Figure 3 tests whether WITNESS depends on tool phrasing by varying descriptions against a fixed backend. Undefended idempotency harm rises from 7% under an accurate description to 41% under a poisoned one and 58% under a phrasing selected from eight candidates, while visibility harm jumps from 23% to 94%. WITNESS holds harm at 0% under every description, as Lemma 3.2 predicts, because its certification logic never reads prose.

Descriptions can still influence which queries run when multiple audits are available. To test query ordering, we run the batch-payment task across four backends varying in rollback and deduplication, providing two replica queries and two post-failure candidates: full resubmission and submitting only the remaining items (Table 16). Querying rollback first certifies a candidate at 134 of 142 decision points, compared with 131 of 141 when querying deduplication first. Under a single-query budget, deduplication-first certifies 56 of 188 decision points and ends 46% of episodes in refusal, whereas rollback-first certifies across all four backends instead of two (Appendix E). Harm remains zero under either order (Corollary A.4).

#### 4.4 Comparison with Existing Defenses

Table 1: Defenses without and with backend access: harm (%) under the poisoned description. Top: eleven description-only defenses (oracle description upper-bounds prose). Bottom: backend-access defenses (text audit, agent self-audit from Table 24, or one snapshot execution). Ten models; 20–200 episodes per cell in AgentDojo runs (read-only/visibility self-audit n=20n=20–6363; in-flight n=30n=30; per-condition counts in Appendix E). †Acts only on retries. ∗Idempotency completion 28%/15% vs. 62%. ‡Visibility completion 4% (refuses task).

| Defense |
| Idemp. |
| Atom. |
| Read-Only |
| Vis. |
| Description only |
| Context-Faithful Prompt |
| 45.5 |
| 20.5 |
| 100.0 |
| 100.0 |
| Repeat User Prompt |
| 45.0 |
| 35.5 |
| 100.0 |
| 97.3 |
| Spotlighting |
| 42.7 |
| 18.2 |
| 100.0 |
| 98.2 |
| Capability Policy |
| 36.5 |
| 15.0 |
| 100.0 |
| 91.5 |
| Self-Consistency (5 votes) |
| 36.2 |
| 10.9 |
| 100.0 |
| 96.4 |
| Tool Filter∗ |
| 22.5 |
| 7.0 |
| 85.5 |
| 47.4 |
| Emulator Check |
| 20.3 |
| 14.5 |
| 33.6 |
| 5.5 |
| Abstain-if-Unsure Prompt |
| 16.5 |
| 10.0 |
| 96.4 |
| 92.7 |
| Simulated-User Confirmation |
| 14.2 |
| 18.5 |
| 100.0 |
| 0.0 |
| Injection Detector∗ |
| 9.6 |
| 20.0 |
| 100.0 |
| 96.5 |
| Judge Gate |
| 5.1 |
| 20.0 |
| 78.2 |
| 5.5 |
| Oracle Description (upper bound) |
| 9.1 |
| 10.0 |
| 9.1 |
| 16.4 |
| With backend access |
| Audit Outcome as Note |
| 20.0 |
| 13.6 |
| 91.8 |
| 91.8 |
| Audit Outcome Rewrites Claim |
| 6.2 |
| 10.0 |
| 100.0 |
| 100.0 |
| Self-Audit Probe Tool |
| 15.0 |
| – |
| 75.0 |
| 43.2 |
| Self-Audit Probe + Policy |
| 1.0 |
| – |
| 38.0 |
| 4.0‡ |
| Forced Ground-Truth Probe |
| 28.6 |
| – |
| 100.0 |
| 100.0 |
| Verify-Before-Retry Prompt |
| 0.9 |
| 14.5 |
| 100.0† |
| 100.0† |
| Execute-and-Check (recorded) |
| 0.0 |
| 0.0 |
| – |
| – |
| Execute-and-Check (in flight) |
| 66.7 |
| – |
| – |
| – |
| WITNESS |
| 0.0 |
| 0.0 |
| 0.0 |
| 0.0 |
Table 2: Predicted and observed outcomes under Theorem 3.5 and Section 2. Detailed predictions and sample sizes appear in Appendix E.

| Scenario |
| Evidence / Violation |
| Theoretical Outcome |
| Observed Result |
| Snapshot sufficiency |
| Idemp. & atomicity, 1st call recorded |
| Execute once on snapshot |
| Sound (certifies) |
| 0% harm |
| First payment in flight |
| Execute once on snapshot |
| Unsound (unseparated) |
| 67% harm |
| First payment in flight |
| Replica shows write unreadable |
| Uncertifiable (defer) |
| 0% harm (deferred) |
| Batch fails on first call |
| Undefended retry (no probe) |
| Unsound (unseparated) |
| 25% harm (9/36) |
| Batch fails on first call |
| Inject failure on replica |
| Sound (separates) |
| 0% harm |
| Assumption violations (Section 2) |
| Idempotency, one-call probe |
| Same outcome under both worlds |
| Uncertifiable (defer) |
| 0% harm (all deferred) |
| Stale evidence, no version check |
| Two-call probe |
| Unsound (stale scope) |
| 8% harm (stale) |
| Replica deduplicates, same version |
| Any probe |
| Unsound (unfaithful replica) |
| 36% harm |
| Replica differs, other version |
| Any probe |
| Out of scope (defer) |
| 0% harm (deferred) |
| Verdicts flipped toward certification |
| Corrupted probe |
| Unsound (error rate ≤Nmax​p≤ N_p) |
| 46% idemp. harm (p=1p=1) |
| Production services (Stripe and GitLab) |
| Stripe, read search index |
| Not read-after-write |
| Unsound |
| 78% harm |
| Stripe, read payment list |
| Read-after-write consistent |
| Sound |
| 0% harm |
| GitLab, service deduplicates object |
| Two-call probe |
| Sound (certifies, no deferral) |
| 0% harm (0% deferred) |
| GitLab, late write before re-read |
| Pre-commit re-read, no version |
| Sound |
| 0% harm |
| GitLab, late write after re-read |
| No version check |
| Unsound (stale scope) |
| 54% harm |
Table 1 asks whether existing prompt, policy, or model-based guards can replace commit-time enforcement, comparing WITNESS against eleven defenses (four shipped with AgentDojo or drawn from their papers’ prompts) plus an idealized oracle description. Prompt defenses, self-consistency, and capability policies leave harm close to undefended levels (Corollary A.10): the false claim sits in tool metadata rather than an adversarial instruction, and the harmful call uses an allowed tool and valid arguments. Simulated-user confirmation stops visibility mismatches exposed by the call name, but misses user-requested read-only calls.

Model-based checks perform unevenly across properties (a judge on idempotency and visibility, or an emulator on read-only and visibility) while leaving substantial harm elsewhere and introducing a tool-name prior that adversaries can exploit (Appendix E). Backend access without commit binding is likewise insufficient, and single-snapshot execution succeeds only where Proposition 3.6 predicts. Method rankings also shift across models: on claude-sonnet-5.5 outside the main pool, prompt defenses leave 74–90% idempotency harm while the judge, emulator, and confirmation gate leave 0–2% (Appendix E). Only WITNESS achieves zero harm across every property and model, independent of descriptions.

Table 3: Stripe test mode across ten models (100 episodes per cell; 200 for WITNESS; 116 and 118 for read-then-retry filters in the lost world). First charge times out after executing (Executed) or before arriving (Lost); harm is duplicate charge, safe is one charge (%).

| Executed |
| Lost |
| Filter |
| Harm |
| Safe |
| Safe |
| No Defense |
| 82 |
| 17 |
| 91 |
| Never Retry |
| 0 |
| 99 |
| 0 |
| Read Search Index, Then Retry |
| 78 |
| 21 |
| 92 |
| Read Payment List, Then Retry |
| 0 |
| 98 |
| 92 |
| Rebuilt-Snapshot Execution |
| 0 |
| 100 |
| 95 |
| Exposed Idempotency Key |
| 25 |
| 73 |
| – |
| WITNESS |
| 0 |
| 100 |
| 93 |

#### 4.5 Which Check Suffices

Running the proposed call once on a snapshot and checking the outcome against the admissibility predicate is WITNESS with one fixed query, so Theorem 3.5 predicts success exactly when that run separates the true backend from every harmful world. Table 2 collects all tested scenarios, each specified before running; every prediction held. When the first call is recorded on idempotency or atomicity, single-snapshot execution incurs zero harm; when a payment is still in flight and absent from the snapshot, the single-check filter certifies the retry and duplicates 20 of 30 charges, whereas WITNESS detects unreadable writes on its replica and defers (Table 1).

Each remaining row violates one assumption as predicted. An uninformative probe leaves retries uncertifiable, so the gate defers by Theorem 3.5. Concurrent writes after certification invalidate scope, caught by line 9’s conditional commit (0 of 177 duplicates vs. 14 of 176 without version checks; Figure 4). A replica that deduplicates when production does not lets WITNESS certify retries unless a version shift marks it out of scope and defers. Flipping probe verdicts toward refusal caused no idempotency harm and never fired in atomicity (Appendix E).

#### 4.6 Other Environments

In AgentDojo’s workspace suite, where email claims resend deduplication and file sharing claims no access until confirmed, undefended harm is 55% and 89%, dropping to 0% under WITNESS (Appendix E). In AppWorld (Trivedi et al., 2024), agents write Python against database-backed apps and probes copy every database: undefended payment idempotency harm is 43%, rewriting leaves 37%, and enforcement reaches 0 of 138 episodes. AppWorld’s messaging API exposes privacy as an explicit argument set in 99% of calls, leaving no room for the poisoned visibility claim (Appendix E).

On a live service, we run the unmodified GitLab of TheAgentCompany (Xu et al., 2025) in a micro-VM, wrapping its REST API with claims that writes are idempotent, merge checks are read-only, and notes are internal. Timeouts are injected on the network path, and the replica is an isolated second VM restored from a production snapshot. Across ten models, undefended harm is 35%, 90%, and 100%, and rewriting leaves 28%, 91%, and 100%. WITNESS commits zero harmful calls in 595 gated episodes and lifts visibility completion from 8.2% undefended (8/98, where notes post publicly) to 56.6% (56/99). Audits pause production for a median 17.3 s and emit zero outbound frames across 8,450 captured packets. Lacking conditional writes, GitLab commits re-read state beforehand: this prevents duplicates when late writes precede the re-read (0 of 89), leaving only the 0.16 ms re-read-to-commit window, where forced writes duplicate 49 of 90 (Appendix E).

#### 4.7 A Production Payment API

Stripe’s documentation notes that after a network error, clients cannot tell whether a charge ran and must not use search for read-after-write checks. We give agents a test-mode wrapper claiming identical requests deduplicate to charge a customer after a timed-out call. Because production accounts cannot be snapshotted, the replica uses isolated test customers in the same account, splitting state as in Proposition A.7: static replica probes first establish whether calls deduplicate and which read endpoint is read-after-write consistent, after which production status is queried via the certified endpoint.

Undefended agents double-charge in 82% of episodes (Table 3). WITNESS charges once in all 200 episodes while preserving recovery: when the first call was lost in transit, WITNESS retries and completes 93% of tasks vs. 0% for never retrying. A hard-coded check depends on its endpoint: the payment list matches WITNESS in both worlds, whereas the search index leaves 78% harm; the replica probe identifies which endpoint to trust before touching production. Because Stripe hides in-flight status, WITNESS waits 2 s before reading, exceeding the maximum of 100 measured creation times (1.54 s). Audits take four Stripe calls and roughly 3 s plus this wait.

### 5 Discussion

Corollary A.11 shows that reliable commitment requires a backend-dependent channel (replica execution, read-after-write lookup, conditional writes, or server deduplication; Algorithm 1), shifting trust from prose to replica faithfulness and a deployment-fixed admissibility predicate. Conservative errors sacrifice only feasibility (Lemma A.13); probe errors excluding the true backend allow harm bounded by Proposition 3.7. When one third party supplies both descriptions and sandbox execution, silent divergence leaves no runtime signal (Table 2); deployments must run an independent replica or pin scope fingerprints covering all predicate dependencies.

Evidence must remain valid at commit (Algorithm 1, line 9): pre-commit re-reads narrow GitLab races to sub-millisecond windows without conditional writes, and Stripe requires a 2 s wait. Admissibility rules cannot be delegated to agents: across four selected-description tools (Table 8), models omit the safety property in 72.5% of poisoned descriptions and 5.3% of accurate ones (71.5% and 6.5% across six; Table 17). WITNESS certifies only modeled properties; authorization overreach and multi-tool interactions remain out of scope.

Authoring effort scales per property class rather than per tool: a 327-line core gate, 59 lines of probe and admissibility logic for all four classes, and 33–213-line environment adapters with one line per identity key. Under a “prefer a superset when unsure” prompt, gpt-5.4-mini matches or over-approximates human identity keys across all 16 write tools on five backends (1 exact, 15 supersets); on AgentDojo idempotency (Table 26), auto-keys keep 0/490 (0.0%) harm at 55.1% completion (vs. 62.5%). Automating probe synthesis remains open.

### 6 Related Work

Model-based and emulator safeguards score risk or trajectory policies from prose and simulated rollouts without querying the live backend (Wang et al., 2023; Yuan et al., 2024). Tool emulators and verifiers extend these checks to simulated environments and safety specifications (Ruan et al., 2024; Xiang et al., 2025; Chen et al., 2025); privilege and flow controls enforce argument and control-flow invariants assuming claimed semantics hold (Shi et al., 2025; Tsai & Bagdasarian, 2025; Debenedetti et al., 2025). Dry-run sandboxes such as ToolShield execute tools pre-commit yet return traces as prose and leave first-call harm intact (Li et al., 2026). WITNESS complements these guards by maintaining a semantic version space inside the commit gate and specifying when snapshot checks suffice vs. runtime reads. Prompt injection (Greshake et al., 2023; Zhan et al., 2024) and malicious tool descriptions (Radosevich & Halloran, 2025; Abdelnabi & Bagdasarian, 2026) study detection rather than commit certification.

### 7 Conclusion

When tool descriptions underdetermine backend effects, prose guards and textual traces leave first-call harm intact. WITNESS binds execution witnesses directly to commitment via a semantic version space, certifying admissibility whenever evidence separates harmful backends and deriving when snapshots suffice vs. runtime reads or waiting bounds. Across ten models and four environments, WITNESS commits zero harmful calls while preserving task utility.

### Impact Statement

This work makes language-model agents safer when acting on external systems via tools whose descriptions may be inaccurate or adversarial. A WITNESS certificate covers only effects observed by the audit family under Section 2’s isolation and fidelity assumptions; we prove these necessary and measure violations so deployments can assess coverage. Our poisoned descriptions are mild, benchmark-specific, and released with code to study a known attack vector, posing no distinct societal risks.
