# 原文存档｜When Can a Disconnected Agent Act? Budgeted Policy Leases and Safe Abstention Under Stale State

> 来源：arXiv 2612.41317　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.41317
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

An AI agent may plan offline without current authority to invoke tools. We study sound authorization under stale policy state using time-bounded, authority-enforced predicate commitments (policy leases), not cached verdicts. Budgeted lease selection maximizes weighted certifiable ALLOW and DENY decisions under a flexibility floor; this objective is distinct from action continuation. For independent policy modules with tree-shaped task interactions, adaptive channel-factored inference (ACFI) computes exact messages while retaining feasible signature correlations. We establish exactness, structural complexity and certificate-language boundaries. In nine synthetic configurations (108 timed runs), four exact solvers agree on root exact-budget tables within each configuration. In one dense binary case semantic ACFI takes 50.25 ms versus 477.39 ms for explicit direct interface quotient (9.50-fold), but a matched factored kernel takes 30.84 ms. In a separate scripted-tool-proposal simulation (720 proposals across three episodes), budgeted leases certify 92 ALLOW and 183 DENY decisions with zero false authorizations under enforced commitments. Stale-cache authorization returns 136 false allows under paired attempted updates; blanket fail-closed admits none. The deny-weighted episode yields no certified allows, exposing the difference between certification and continuation. Leases block 13 of 78 attempted policy updates. These results characterize a conditional authorization gate, not end-to-end agent safety: no LLM, production agent, real tool execution or physical device is evaluated.

#### Index Terms:

### I Introduction

An AI agent combines decision-making with actions taken through interfaces to tools, data, and other systems. Moving the planner or language model onto a device solves only one part of offline operation: it does not supply fresh authority to act. A field-service agent may be able to inspect a local record, prepare a recommendation, or request a protected update while disconnected from the enterprise identity and policy services. The cached approval that justified an action before disconnection may no longer be valid. This problem is distinct from errors in planning or tool selection and from prompt injection: even a perfectly reasoned action can lack current authorization. Work on AgentDojo, AgentSpec, and Progent highlights the importance of separating proposed agent actions from trusted enforcement decisions [1, 2, 3].

The specific question is not how to make a language model more confident, but what information makes a policy decision logically sound without a fresh round trip. Two remote histories may give a disconnected agent the same local observations while disagreeing about whether a particular action is allowed. No reasoning algorithm can soundly give a definite answer in both histories without additional enforceable information or a narrower state model. When a current policy decision cannot be established, abstention or reconnection is a legitimate outcome rather than a model failure.

We study a restricted but useful way to supply that information: an authority promises that specified policy predicates remain true until a known expiration. We call such an assertion a policy lease. The term refers here to an enforceable state commitment with a validity interval, not a new credential format, a lock, or an inherently revocable cached approval. This idea has close predecessors. Leases provide time-bounded rights [4]; warranties make time-limited assertions about mutable state and computations [5]; Homeostasis and predictive treaties factor global conditions into local predicates to avoid coordination [6, 7]. We ask which finite set of such commitments should be provisioned before disconnection, given a budget and a minimum degree of retained policy flexibility, to maximize the weight of future policy decisions that the agent can certify.

The design separates two phases (Fig. 1). The connected authority solves the lease-selection problem and issues valid commitments. During disconnection, an independent policy gate evaluates fully specified candidate actions against the states still compatible with those commitments. It returns certified allow, certified deny, or abstain. An allow decision is necessary, but not sufficient, for execution; an independent effect-side check must still enforce scope, resource state, and any additional invariants. The title’s question about acting concerns this policy-authorization boundary. This paper does not claim a new agent planner, security architecture implementation, or unrestricted offline execution.

A methodological difficulty is that the apparent benefit of reusable leases depends on what a competing certificate language is allowed to express. If a baseline can issue arbitrary conjunctions of task answers at unit record cost, a record-count advantage may vanish. We analyze that distinction before developing an exact, structured solver.

#### Contributions

1. 
A formal decision boundary for disconnected agents: sound allow or deny requires agreement across compatible policy states. We connect this boundary to a three-way agent action gate and define a budgeted certification objective with explicit policy-flexibility constraints, counterexample coverage, hardness, and a limitation of greedy selection.

2. 
A certificate-language comparison: unbounded separations in both directions under different catalogues, dominance of unrestricted task bundling, an exact frequent-itemset equivalence for unrestricted bundling, and a tight explicit-syntax cost bound. A targeted originality review distinguishes the constructed comparisons from established principles.

3. 
An exact interface-factored recurrence with correctness proof, structural complexity, and an explicit reduction to established constrained graphical-model inference. Its specialization lies in the offline policy workload, not a new generic message-passing rule.

4. 
Adaptive channel-factored inference (ACFI), which avoids dense signature-pair tables through additive certificate channels and selects direct inference for unsuitable grids; we establish exactness and structural work bounds.

5. 
Fixed synthetic evaluations of DIQ and ACFI, a matched factored kernel and semantic ablation; a logical authority lifecycle including an enforcement-failure case; and a bounded scripted-tool-proposal benchmark comparing stale-cache, blanket fail-closed and budgeted leases. The last separates certified allows, certified denials, incorrect verdicts, abstention and blocked policy updates. No deployed or LLM agent is evaluated.

Fig. 1: Conceptual placement of budgeted policy leases in a disconnected-agent runtime. The authority provisions guarantees before disconnection. The agent generates a candidate, but a trusted gate uses valid commitments to certify the represented permission predicate. A certified allow is passed to a separate effect-side check; deny and abstention do not release the requested action. The architecture is conceptual; the simulations exercise certification, logical authority enforcement and scripted proposals, not an integrated agent runtime or actual effects.

#### Contribution boundary

The paper’s novelty claim is deliberately narrower than a new lease protocol or a generic inference algorithm. The contribution is the joint specification of a finite, enforceable predicate catalogue, a weighted certification objective with an explicit policy-flexibility floor, and exact structured optimization for the restricted policy workload. The certificate-language comparisons specify when record-count advantages are meaningful, while semantic channel compilation preserves feasible tuple correlations and exact-budget witnesses. Logical warranties, observational indistinguishability, constrained message passing, and separable max-sum contraction are established foundations. The present experiments test the resulting formulation and implementations, not priority over those foundations or universal runtime superiority.

### II Related work

#### Agent runtime authorization and shielding

AgentDojo benchmarks attacks and defenses in tool-using agents, including indirect prompt injection [1]. AgentSpec specifies runtime rules with enforcement actions [2], while Progent applies deterministic privilege policies to tool invocations with controlled updates [3]. These lines of work motivate enforcement outside the language model. Our question is orthogonal to selecting the right plan or preventing prompt injection: which authoritative predicates can an enforcement point rely on without live access to changing policy state? We do not evaluate attacks, compare security scores on these benchmarks, or claim these systems cannot be adapted to use leases. Our scripted proposal benchmark tests the policy-authorization boundary in isolation, not those systems.

Shielding in partially observable decision processes also uses possible states to restrict agent actions [8]. It addresses safety of sequential behavior under a transition model. Here the uncertainty is the authoritative policy state, the guarantee is a sound Boolean policy decision at a modeled epoch, and the design variable is which commitments to acquire before disconnection. We do not solve a POMDP, synthesize a temporal-logic winning strategy, or establish safety of complete action trajectories.

#### Disconnected authorization and guarantees that reduce communication

Gray and Cheriton’s leases manage cache consistency through time-bounded rights [4]. Liu et al. generalize the idea to logical warranties about state and computations [5]; this is particularly close to the mechanism assumed here. Mobisnap provides leased reservations for disconnected mobile transactions [9]. Homeostasis uses program analysis to generate locally enforceable conditions implying global workload conditions [6]. Predictive treaties extend such conditions through time-dependent bounds and optimize expected useful duration [7]. Invariant confluence studies when distributed updates can safely avoid coordination [10]. Our criterion counts weighted certified task answers under a finite assertion-catalogue budget and explicit admissible-state requirements; we do not implement those transaction protocols or demonstrate superiority over them. A particular goal is to separate gains from a restricted language from those created by giving only one competitor the ability to bundle claims.

Zanzibar addresses authorization consistency under changes to access-control lists and object content in a connected global authorization service [11]. Offline capability chains with bounded revocation exposure are studied by Stantchev [12]. An individual Internet-Draft on cross-device agent authority continuity also distinguishes operations permitted under bounded offline authority from those requiring live validation; it is work in progress, not an IETF standard [13]. These predecessors indicate that offline rights, revocation limitations, and independent effect enforcement are not new concepts. Our contribution concerns optimizing finite predicate commitments for a weighted workload spanning many policy decisions under an explicit flexibility floor, and analyzing exact computation under structured interactions. We do not implement or benchmark these authorization protocols.

#### Incomplete information and inference

Certain-answer reasoning uses possible-world semantics for incomplete information [14]. Predicate-based caching tests whether cached information suffices for local query answering [15]. Query determinacy formalizes whether available views uniquely determine a query answer [16]. Logical abduction concerns selecting hypotheses that entail desired manifestations, including minimum-cost and shared-assumption explanations [17, 18, 19]. Our Boolean certification condition is a simple entailment specialization. The weakest sufficient condition for a conjunction of target answers is closely related to the bundling construction [20]. Transaction itemset closure and maximum-length frequent itemset mining [21, 22] provide an exact comparison for the cardinality-floor, unrestricted-bundle special case (Proposition 3). Interchangeable CSP values [23], context-specific independence [24], and evidence-specific value abstraction [25] provide precedents for reducing state spaces. Factor graphs admit exact optimization via semiring message passing on trees [26]; cardinality-dependent and globally constrained exact inference are well studied [27, 28]. The expanded factor tree in Section V explains DIQ as a constrained message-passing specialization. Our comparison isolates dense versus factored representation, not an inability of existing inference solvers to exploit the equivalent representation.

### III Budgeted policy leases and safe abstention

#### III-A Authority model and information boundary

Let Ωt\_{t} denote a finite universe of policy states at epoch t∈\{1,…,H\}t\\{1,,H\\} with nominal state ωt0\_{t}\^\{0\}. Commitment jj excludes states Ej,t⊆ΩtE\_{j,t}eq\_{t} while active, and Ej,t=∅E\_{j,t}= when inactive. All candidates preserve the nominal state. The authority must enforce all active commitments; the gate must have authentic, correctly scoped, policy-version-compatible copies and a trustworthy validity check. In the agent interpretation each candidate lease is a commitment in this finite catalogue, with its active epochs determining when it can be relied upon. A stale snapshot alone makes no such promise. These are premises of sound certification; Section III-D provides a logical simulation, not a deployed enforcement mechanism. An authenticity check alone cannot force remote policy compliance.

For selection SS, surviving states are

| Wt​(S)=Ωt∖⋃j∈SEj,t.W\_{t}(S)=\_{t}\_{j S}E\_{j,t}. |
Task qq at epoch t⁡(q)t(q) has Boolean predicate fqf\_{q}, weight wq≥0w\_{q}≥ 0, nominal answer aq=fq​(ωt⁡(q)0)a\_{q}=f\_{q}(\_{t(q)}\^\{0\}), and counterexamples Cq={ω∈Ωt⁡(q):fq​(ω)≠aq}C\_{q}=\{\_{t(q)}:f\_{q}() a\_{q}\}. The task is certified if and only if Wt⁡(q)​(S)∩Cq=∅W\_{t(q)}(S) C\_{q}=. At runtime, the procedure answers aqa\_{q} if its active commitments entail that answer, and otherwise abstains. This applies to both nominal TRUE and nominal FALSE answers; the nominal world prevents vacuous certification over an empty state set.

#### Proposition 1 (Information boundary).

For an offline procedure observing only a task and its commitments, a sound definite answer for every compatible state exists if and only if the task predicate is constant on the allowed-state set.

#### Proof.

If all compatible states agree, return their common value. Otherwise two compatible states induce identical observations and demand opposite answers; any definite answer is wrong in one. Abstention, additional information, or a change to the allowed-state premise is necessary. The obstruction also applies to zero-error randomized answers.
∎

The boundary is decision correctness, not general AI accuracy or safety of subsequent effects. Soundness assumes mutually consistent commitments, actual atomic authority enforcement throughout their validity, time integrity and protected evaluation of fully bound predicates; an effect-side check is additionally required for execution. Immediate remote revocation during disconnection cannot be assumed together with an unconditional nonrevocable promise. At expiry the certificate must no longer be used without replacement assertions. If enforcement cannot be guaranteed, the authority must not issue an unconditional commitment. A client receiving a local failure signal abstains; a fully disconnected client cannot detect an undisclosed breach or revocation. Operations requiring immediate emergency revocation must reconnect or undergo an independently enforced effect-side check. These are trust premises, not properties proved by the gate; no production security or revocation protocol is implemented here.

#### Trust and adversary boundary

The agent planner and proposed tool arguments are untrusted. The guarantee requires an authority that atomically rejects updates contradicting active commitments, authenticated and scope-bound lease records, an integrity-protected local gate, a trustworthy expiration check, and an independent effect-side enforcement point. Before evaluating a permission predicate, the gate must bind the principal, tool, arguments, protected resource, policy version, and applicable epoch; changing any bound field requires reauthorization. Expired, replayed without valid time evidence, malformed, or version-incompatible records cannot support ALLOW. A compromised gate or clock, bypassed effect-side check, or undisclosed authority breach invalidates the premise rather than contradicting the theorem. This work neither implements a trusted hardware boundary nor demonstrates a production revocation protocol.

#### Emergency-revocation eligibility

A policy guard requiring immediate unilateral revocation during disconnection should be excluded from the leasable catalogue unless a separate execution-side mechanism can enforce that revocation. Examples include access following credential compromise and emergency withdrawal of sensitive-resource permissions. Lease eligibility should therefore be classified by maximum tolerable revocation delay and authority-enforcement capability before optimization. Shortening a lease may reduce the period of constrained updates but can also reduce certifiable offline coverage; this trade-off is not measured here.

#### III-B From certified decisions to an agent action gate

A task qq can represent a fully bound candidate action: tool, arguments, principal, and protected resource, with known local inputs incorporated into the predicate. Let fq​(ω)=1f\_{q}()=1 mean that the represented policy authorizes that action in world ω. For a protected gate with valid leases, set W=Wt⁡(q)​(S)W=W\_{t(q)}(S), which is nonempty under the nominal-state premise. The policy verdict is

| g(q,W)={ALLOW,∀ω∈W:fq​(ω)=1,DENY,∀ω∈W:fq​(ω)=0,ABSTAIN,otherwise.g(q,W)={cases}{ALLOW},& W:\ f\_{q}()=1,\\
{DENY},& W:\ f\_{q}()=0,\\
{ABSTAIN},&otherwise.{cases} |
| (1) |
The information-boundary proposition immediately implies that both definite verdicts are sound for every compatible world, and that the gate is maximally informative among zero-error procedures with the same policy information. In particular, no uniformly sound procedure can allow an action if some compatible world forbids it. This is a direct interpretation of possible-world entailment, not a new general shielding theorem. A deny is a certified negative answer, whereas abstention records insufficient information. Both withhold the requested action. Safe abstention means withholding an uncertified action; it does not imply that inaction is always harmless or that a task will be completed.

A trusted gate must match the exact action descriptor to a workload predicate, confirm its applicable policy representation and verify the source, scope, and validity of its commitments. Invalid or expired leases cannot be used; if valid remaining information is insufficient, the gate abstains. A proposal outside the modeled workload, an unknown policy version, or an unverifiable clock must not produce a certified allow. The agent must not be able to bypass the check by changing tool arguments after authorization. Effectful operations require an additional independent check at execution, including any resource condition, consumption limit or concurrency constraint absent from the Boolean model. Reconnection can supply new information but is not a license to replay a previously withheld action unchanged.

The optimization below counts certifiable answers of either polarity. A designer interested only in authorized continuation can assign zero weight to tasks with a negative nominal answer. Because all allowed states contain the nominal state, a negatively answered task cannot become a certified allow through lease selection. The optimization objective in all simulations is weighted certification, not the number of actions executed or a measure of task completion. Section X measures policy-eligible continuation separately and includes a denial-weighted case in which maximizing this objective yields no certified allows. The model also does not cover decisions whose predicates, resources, or action-induced transitions evolve outside the specified epochs.

#### III-C Budget and flexibility

Let cj>0c\_{j}>0 denote the integer cost of issuing commitment jj, and Lt≥1L\_{t}≥ 1 a minimum surviving-state count.

| maxS⊆[m]\_{Seq[m]} |
| ∑qwq[Cq⊆⋃j∈SEj,t⁡(q)]\_{q}w\_{q}1[C\_{q}eq\_{j S}E\_{j,t(q)}] |
| (2) |
| s.t.s.t. |
| ∑j∈Scj≤B,\_{j S}c\_{j}≤ B, |
| |Wt​(S)|≥Lt(1≤t≤H).|W\_{t}(S)|≥ L\_{t}(1≤ t≤ H). |
The world count assigns equal weight to all admissible states; it does not measure the probability of a policy change or the expected utility of updates, nor does it model unrestricted future dynamics. The model treats epochs separately rather than joint trajectories. The factored solver below replaces these global floors by per-module floors, a different constraint set. The early DIQ experiments in Section VI use record-time costs equal to validity duration; the later channel studies use unit exclusion costs. Neither measures payload bytes or enforcement overhead. In an agent deployment the budget would have to reflect a specified provisioning resource (for example, commitment issuance and duration or administrative cost), and the flexibility constraints must be justified by the authority. Neither policy costs nor workload weights were learned from real agent traces.

#### Proposition 2 (Complementarity and general hardness).

The objective in (2) is monotone for nonnegative weights but need not be submodular. The arbitrary finite-set catalogue problem is NP-hard even with one epoch, unit costs and L1=1L\_\{1\}=1.

#### Proof.

A task of weight MM with counterexamples {w1,w2}\{w\_\{1\},w\_\{2\}\} requires two separate exclusions; either alone has zero gain, while the second completes the certificate. This violates diminishing returns. Now add a unit-weight task with counterexample w3w\_\{3\} and a third commitment excluding just w3w\_\{3\}. With budget two and a retained nominal world w0w\_\{0\}, positive-immediate-gain greedy obtains 1 while selecting the first two obtains MM; the ratio tends to zero. For hardness, reduce cardinality-constrained maximum coverage: include one world per universe element plus a nominal world, one unit-weight task with that element as sole counterexample, and an exclusion commitment for each input set. The covered elements are exactly the excluded element worlds, and the nominal world ensures the floor. This does not establish hardness for every restricted predicate catalogue.
∎

#### Operational meaning of the flexibility floor

A state-count floor does not assign importance to particular updates: preserving many possible worlds may still block one critical revocation. Weighted surviving-state constraints or mandatory admissibility of designated emergency transitions are potential alternatives, but they change the optimization problem and require new proofs and measurements. Likewise, an ALLOW-focused workload may set weights of nominal DENY tasks to zero; that is a different objective from the all-verdict certification evaluated below.

#### III-D Worked policy example and simulated authority lifecycle

Consider four worlds (x,y)∈\{0,1\}2(x,y)\\{0,1\\}\^\{2\}, nominal (0,0)(0,0), unit-cost assertions, budget one, and a flexibility floor of two surviving worlds. Let tasks x=0x=0, (x=0)∨(y=1)(x=0)(y=1), and y=0y=0 have weights 2, 3 and 1. With no assertion each task has a counterexample. Issuing x=0x=0 leaves (0,0),(0,1)(0,0),(0,1), certifies the first two tasks (value five), and abstains on the third. A joint assertion x=y=0x=y=0 would certify all three but retain only one world, violating the floor. A y=0y=0 assertion instead retains (0,0),(1,0)(0,0),(1,0) and certifies only the third task. Within this catalogue the first is optimal at budget one. In the agent interpretation these are three concrete Boolean permission queries, not an execution trace: the gate certifies two allow verdicts and withholds the remaining request. The artificial predicates and weights are illustrative, not extracted from a deployed access-control policy.

A deterministic simulation (Table I) issues a record specifying the allowed set and an expiration at simulated time five, after rejecting a more restrictive candidate. A state-update gate checks active commitments before applying an update. The client checks record authenticity and a simulated trusted time, then uses universal task evaluation on the allowed set. The demonstrator uses a fixed test HMAC key solely to exercise tampering detection, not a production signing or key-management protocol. No physical network, hardware clock, or device is involved. An incompatible update is blocked before expiry, a compatible update is allowed, and expiration causes abstention. A local enforcement alarm or untrusted clock also causes abstention. Finally the simulator intentionally bypasses the authority gate in a counterfactual breach: a disconnected client returns the previously certified answer even though the actual state disagrees. This negative control illustrates that soundness depends on authority compliance and that a disconnected client cannot detect remote revocation. The example illustrates system behavior; it is not a security proof.

TABLE I: Simulated assertion lifecycle (time is logical).

| tt |
| Event |
| Outcome |
| 0 |
| Proposed x=y=0x=y=0 |
| Rejected: floor |
| 0 |
| Issue x=0x=0 |
| Valid until 5 |
| 1 |
| Three task queries |
| TRUE, TRUE, abstain |
| 2 |
| Attempt (1,0)(1,0) |
| Blocked |
| 3 |
| Update (0,1)(0,1) |
| Accepted |
| 4 |
| Alter expiry; local alarm or untrusted clock |
| Abstain |
| 5 |
| Expiry; update (1,0)(1,0) |
| Abstain; accepted |
| 7 |
| Deliberate breach of new promise |
| Undetected incorrect answer |

### IV Certificate-language boundary

Whether a single record denotes a predicate, one task answer or an arbitrary conjunction is a central evaluation decision. In this section, we restrict attention to one epoch, a common nominal state, and a global retained-world floor LL. Define Tq={ω:fq​(ω)=aq}T\_{q}=\{:f\_{q}()=a\_{q}\} as the direct task warranty. The atomic direct catalogue contains one record per task, asserting exactly TqT\_{q}. It can exploit all logical consequences of selected records, not just their individual answers. A bundled direct catalogue additionally permits arbitrary exact conjunctions of task warranties as one record. A primitive catalogue is a separately specified set of nominal-compatible predicates, potentially stronger than a single task warranty. All comparisons assume enforceability of the relevant assertions; cross-module enforcement may in practice require coordination or other cost.

#### Theorem 1 (Granularity-dependent separation).

For every m≥1m≥ 1 and 1≤b≤m1≤ b≤ m, there is a Boolean family of mm unit-weight tasks with a common half-world flexibility floor where a unit-cost primitive catalogue certifies all mm tasks at budget bb, but the atomic direct catalogue certifies exactly bb even under arbitrary sound entailment of selected records. Conversely, for every k≥2k≥ 2, a finite-state instance with a half-world floor has one task requiring kk primitive records but only one exact direct warranty.

#### Proof.

For the first family, take binary x,y1,…,ymx,y\_\{1\},,y\_{m} with all 2m+12\^{m+1} states and a nominal state with x=0x=0. Task ii tests qi=(x=0)∨(yi=1)q\_{i}=(x=0)(y\_{i}=1), with nominal answer true. The primitive record x=0x=0 retains 2m2\^{m} worlds and certifies all mm tasks. For selected atomic warranties indexed by JJ, their conjunction holds in every x=0x=0 state, and when x=1x=1 precisely if all selected yi=1y\_{i}=1. Thus the retained count is 2m+2m−|J|2\^{m}+2\^{m-|J|}, meeting the floor. For any j∉Jj J, a witness with x=1x=1, selected yi=1y\_{i}=1 and yj=0y\_{j}=0 satisfies all issued warranties but falsifies qjq\_{j}. Thus no such task is certified and the best budget-bb score is exactly bb.

For the reverse family, let the 2​k2k worlds be g1,…,gk,b1,…,bkg\_\{1\},,g\_{k},b\_\{1\},,b\_{k}. All kk binary coordinates xix\_{i} are 1 in every gjg\_{j}, with an irrelevant label distinguishing those worlds. In bjb\_{j} precisely xj=0x\_{j}=0. The task is ⋀i(xi=1)\_{i}(x\_{i}=1) and the nominal world is g1g\_\{1\}. The primitive catalogue consists of the kk records xi=1x\_{i}=1, each excluding just its corresponding bib\_{i}. Any omitted record leaves a counterexample; all kk together retain exactly the kk good worlds. The exact task warranty, one record, retains the same good worlds.
∎

#### Corollary 1 (No intrinsic record-count advantage).

The forward family has a factor m/bm/b advantage in certified-task weight over atomic direct warranties. In the reverse family the exact direct warranty has a factor kk cost advantage for the same certificate. Neither fixed language universally dominates the other under unit record accounting.

The forward family illustrates a shared authoritative guard: one policy constraint settles many dependent decisions. The variable xx can be a central policy module and each yiy\_{i} a leaf module. The primitive is locally enforceable at the center; direct warranties in general refer to two modules. We allow both languages here to isolate the representation effect. These theoretical comparisons use a common global floor; they do not imply that the DIQ solver supports cross-module direct commitment constraints.

#### Theorem 2 (Unrestricted bundling dominance).

Fix an epoch, task set, common nominal world, integer record budget B≥1B≥ 1, and an admissibility requirement on surviving state sets that is upward-closed under inclusion (e.g., a lower cardinality bound). If the direct language permits the exact conjunction of any subset of tasks as one enforceable unit-cost record, its optimal solution achieves at least the certified-task weight of any feasible primitive selection.

#### Proof.

Let SS be a feasible primitive selection with survivors W⁡(S)W(S) and certified task set Q⁡(S)Q(S). By definition W⁡(S)⊆⋂q∈Q⁡(S)TqW(S)eq\_{q Q(S)}T\_{q}. If Q⁡(S)Q(S) is empty the empty direct selection suffices. Otherwise the single exact conjunction is an allowed record costing at most BB, preserves the nominal world, and leaves a superset of W⁡(S)W(S). Upward-closed flexibility remains satisfied and all tasks in Q⁡(S)Q(S) are certified. Nonnegative weights ensure at least the same score.
∎

This theorem identifies a weakness in pure record-count comparisons, not a recommendation to package arbitrarily large guarantees for free. If the authority cannot enforce a cross-module conjunction, if payload size or evaluation cost matters, if validity horizons differ, or if issuance constraints are not upward-closed state constraints, the premise may fail.

#### Proposition 3 (Frequent-itemset equivalence).

For one epoch, a common nominal world, B≥1B≥ 1, nonnegative task weights, global floor 1≤L≤|Ω|1≤ L≤||, and unrestricted exact unit-cost task bundling, optimal certification is equivalent to maximum-total-item-weight selection under an ordinary transaction-support floor. With unit task weights this is the maximum-length frequent itemset problem. Conversely every finite nonempty transaction database with nonnegative item weights and feasible positive support threshold admits such a certification representation.

#### Proof.

Index one transaction by each possible world ω and let its items be Iω={q:ω∈Tq}I_=\{q: T\_{q}\}. Distinct worlds remain distinct transaction rows even when their item sets coincide. For J⊆QJeq Q, its support is

| s⁡(J)=|{ω:J⊆Iω}|=|⋂q∈JTq|.s(J)=|\{:Jeq I_\}|=|\_{q J}T\_{q}|. |
The empty intersection is Ω. Multiple exact bundle records are equivalent to a single record on their union JJ (or no record for the empty set). The full set of certified answers is

| cl(J)=⋂ω:J⊆IωIω.{cl}(J)=\_{:Jeq I_}I_. |
For feasible JJ this is the standard itemset closure, J⊆cl⁡(J)Jeq{cl}(J) and s⁡(cl⁡(J))=s⁡(J)s({cl}(J))=s(J). Thus every feasible bundle certifies a feasible itemset of the same certified weight. Conversely a feasible itemset JJ can be issued as a single exact bundle, certifying at least its weight. It follows that both optima are precisely

| maxJ⊆Q:s⁡(J)≥L∑q∈Jwq.\_{Jeq Q:s(J)≥ L}\_{q J}w\_{q}. |
For the reverse reduction use one world per transaction row plus an added nominal world containing all items. Define each Boolean task to be true exactly at worlds containing its item, and increase the original support threshold by one. Every task is true at the nominal world, and every support count increases by exactly one, including the empty itemset’s support. Feasible itemsets and their weights are preserved. Both transformations are polynomial in the explicit incidence representation.
∎

This equivalence invokes established support and closure mathematics [21, 22], not a new frequent-itemset algorithm. Maximum length differs from maximality under set inclusion; general task weights are item benefits, not weights on transaction rows. The reduction requires a single epoch, arbitrary exact bundling and a cardinality floor. Explicit transaction materialization may itself be exponential in a compact factored-state input, and the equivalence does not cover DIQ’s restricted primitive catalogue or its module-wise floors.

#### Proposition 4 (Tight explicit syntax cost).

In the forward family of Theorem 1, the minimum leaf-variable occurrence cost of the exact conjunction of all mm direct task warranties is m+1m+1 in an ordinary Boolean formula over the named variables using AND, OR and NOT, without macros or quantification. The stronger primitive assertion x=0x=0 has cost one and retains the stipulated half of the worlds.

#### Proof.

The conjunction simplifies to ¬x∨(⋀iyi) x(\_{i}y\_{i}). For each jj, set x=1x=1, every other yi=1y\_{i}=1, and toggle yjy\_{j}. The result changes. Also, setting y1=0y\_\{1\}=0 and toggling xx changes the result. Thus all m+1m+1 variables are essential. A formula omitting an essential variable cannot depend on it, so at least m+1m+1 leaf-variable occurrences are necessary. The displayed conjunction achieves that bound; one literal on xx suffices for the stronger primitive. This is an essential-variable argument in the ordinary Boolean formula model [29].
∎

The occurrence bound also applies to a collection of exact direct task warranties collectively certifying all tasks in this family: their combined conjunction must be equivalent to the conjunction of every task. It is not a lower bound on encodings with codebooks, macros, indexing, quantifiers, or shared instructions. Those require a specified description and enforcement model. The primitive also differs semantically from the exact bundle: it excludes additional states. The half-world floor makes both assertions admissible without making them equally permissive.

#### IV-A Originality of the additional theorems

A targeted prior-art review of these results considers logical warranties and semantic caching, query determinacy, minimum-cost abduction, weakest sufficient conditions, frequent itemset mining and Boolean formula representations. We evaluate the new statements separately from the mathematical techniques used to establish them. Table II summarizes the status. The review is not an exhaustive search or an independent determination of priority.

TABLE II: Originality assessment of additional analytical results. A paper-specific formulation does not establish research priority.

| Result |
| Closest established concepts |
| Defensible contribution and boundary |
| Information boundary |
| Possible worlds, query determinacy [14, 16] |
| Direct specialization of observational indistinguishability; not a new impossibility principle. |
| Granularity separation (Thm. 1) |
| Logical warranties, minimum-cost and shared-assumption abduction [5, 17, 18] |
| Explicit bidirectional comparison with common half-world floors and sound entailment; language-specific construction, priority unverified. |
| Bundling dominance (Thm. 2) |
| Logical implication and weakest sufficient conditions [20] |
| Identifies a misleading unit-cost baseline; no new implication principle. |
| Itemset equivalence (Prop. 3) |
| Frequent itemsets, closure and maximum-length mining [21, 22] |
| Exact two-way formulation bridge; one restricted case is an established optimization problem. |
| Syntax cost (Prop. 4) |
| Boolean formula dependence [29] |
| Tight m+1m+1 versus one occurrence in the constructed family; elementary lower bound, not encoding-independent. |
The forward and reverse separation examples quantify a specific asymmetry under a common cardinality floor, including logical consequences inferred from selected atomic records. Shared hypotheses and cost-sensitive abduction are long established [17, 18], and the reverse example depends on a deliberately limited primitive catalogue. The review did not identify the identical pair of half-world separation constructions in the consulted sources. That is a bounded observation, not proof that they are first in the literature. The conjunction of nominal-answer conditions is the least restrictive exact assertion that entails all those answers within the finite universe; the inclusion argument in Theorem 2 follows directly. The itemset equivalence goes further by identifying an existing optimization problem for that comparator. The syntax argument counts indispensable named variables, rather than introducing a new lower-bound technique.

The defensible analytical contribution is therefore the combined benchmark specification: fix the permitted certificate languages, permit their full logical consequences, impose a common flexibility floor, and evaluate the representation-cost and enforcement models explicitly. The exact itemset equivalence enables an existing-method reference for the unrestricted single-epoch case, subject to the cost of explicit world enumeration. No superiority over optimized frequent-itemset algorithms or over equally expressive constrained inference has been demonstrated. These theorems strengthen the manuscript’s analytical scope, but do not by themselves validate a flagship-invention or general breakthrough claim. The accompanying originality audit records the review scope and distinctions.

### V Interface-factored exact inference

#### V-A Restricted policy model

Suppose an organization partitions the policy state used by a disconnected agent into independently governed modules (for example, independently administered data-access and operational-approval domains). Module ii has its own worlds Ωi,t\_{i,t} and local catalogue. Pattern pi∈𝒫ip\_{i}P\_{i} selects a subset of its commitments, with surviving worlds Wi​(pi,t)W\_{i}(p\_{i},t) and integer cost ci​(pi)c\_{i}(p\_{i}). All patterns preserve the nominal local state and retain at least Li,tL\_{i,t} states per epoch. The joint allowed-state model is

| Wt​(p1,…,pn)=∏i=1nWi​(pi,t).W\_{t}(p\_\{1\},,p\_{n})=\_{i=1}\^{n}W\_{i}(p\_{i},t). |
This is a restrictive independence premise. It allows arbitrary correlations within modules but excludes cross-module commitments. Local floors imply a product lower bound under independence but are not equivalent to the global floor in (2). Tasks are local or pairwise on a tree of module interactions. A pair task reads one coordinate per endpoint at a specified epoch. Let ui​(pi)u\_{i}(p\_{i}) be local certified-task weight and ri​j​(pi,pj)r\_{ij}(p\_{i},p\_{j}) total certified weight for edge (i,j)(i,j). The restricted problem is

| maxpi∈𝒫i\_{p\_{i}P\_{i} } |
| ∑iui​(pi)+∑(i,j)∈Eri​j​(pi,pj)\_{i}u\_{i}(p\_{i})+\_{(i,j) E}r\_{ij}(p\_{i},p\_{j}) |
| (3) |
| s.t.s.t. |
| ∑ici​(pi)≤B.\_{i}c\_{i}(p\_{i})≤ B. |
Local candidates can be enumerated by excluded-world masks and merged when they have identical survivor sets at all epochs. The cheaper representative preserves the at-most-budget optimum; it need not preserve each exact-budget entry of the unpruned catalogue. Local enumeration can itself be exponential.

#### Restricted feasible set and topology

The solver in this section does not optimize the unrestricted global-floor problem in (2). Under the product model, per-module floors imply a product global lower bound, but a global floor alone need not imply the module floors: two four-state modules with global floor four may retain (1,4)(1,4) states, while individual floors of two exclude this assignment. Furthermore, cyclic or higher-order cross-module policy dependencies are outside the exactness theorem. A product overapproximation of correlated real states may force conservative abstention. Tree decomposition for bounded-treewidth policies is a possible extension, not an evaluated result.

#### V-B Projected certification and sufficient interface

#### Lemma 1 (Projection sufficiency).

Let AA and CC be the possible sets of the two coordinates read by a pair task, over WiW\_{i} and WjW\_{j} respectively. Under the product premise its nominal answer is certified if and only if its predicate agrees with that answer for every element of A×CA× C.

#### Proof.

Every global state projects to such a pair. Conversely every value pair in the product has local witnesses that can be combined by independence. The universal condition thus holds on both spaces or on neither.
∎

For each edge e=(i,j)e=(i,j), define interface signature σi​e​(pi)\_{ie}(p\_{i}) as the vector of possible-value sets for the distinct epoch/coordinate projections of module ii used by its edge tasks. Equal signatures are indistinguishable for all tasks on that edge against any neighbor pattern. Hence

| ri​j​(pi,pj)=Re​(σi​e​(pi),σj​e​(pj)).r\_{ij}(p\_{i},p\_{j})=R\_{e}(\_{ie}(p\_{i}),\_{je}(p\_{j})). |
| (4) |
For rr referenced coordinates with KK values each, there are at most (2K−1)r(2\^{K}-1)\^{r} nonempty signatures, and never more than the pattern count. This is a sufficient, not necessarily minimal, signature. For the predicate x≤yx≤ y with nominal pair (2,2)(2,2), parent supports \{0,2\}\\{0,2\\} and \{2\}\\{2\\} induce identical rewards against every nonempty neighbor support over \{0,1,2\}\\{0,1,2\\} although their signatures differ. Predicates on multiple variables inside one module need joint tuple supports, rather than independent marginal supports.

If the real joint state is a subset of the modeled product, checking the product remains conservative provided all real states are included, but the only-if conclusion and product cardinality need not hold. For example, the allowed pairs (0,0),(1,1)(0,0),(1,1) satisfy equality although their marginal product does not. We do not claim exactness for correlated or cyclic general cases.

#### V-C Exact recurrence

Root the interaction tree. Let Di​(p,b)D\_{i}(p,b) be the optimal score in the subtree rooted at ii, conditional on pattern pp at ii and spending precisely bb units within that subtree. Infeasibility is −∞-fty. Initialize a partial node table with its local reward at cost ci​(p)c\_{i}(p). For child jj on edge ee compute

| Aj​(g,b′) A\_{j}(g,b^) |
| =maxq∈𝒫j:σj​e​(q)=gDj(q,b′),=\_{qP\_{j}:\_{je}(q)=g}D\_{j}(q,b^), |
| (5) |
| Mj→i​(p,b′) M\_{j i}(p,b^) |
| =maxg⁡[Aj​(g,b′)+Re​(σi​e​(p),g)].=\_{g}[A\_{j}(g,b^)+R\_{e}(\_{ie}(p),g)]. |
| (6) |
Merge children one at a time by budget convolution:

| Dinew​(p,b)=max0≤b′≤b⁡[Diold​(p,b−b′)+Mj→i​(p,b′)].D\^{new}\_{i}(p,b)=\_\{0≤ b^≤ b\}[D\^{old}\_{i}(p,b-b^)+M\_{j i}(p,b^)]. |
Choose the largest feasible root entry with budget b≤Bb≤ B. Save the maximizing child pattern, signature and split to reconstruct commitments.

#### Theorem 3 (Exactness of DIQ).

Under the assumptions of (3), direct interface quotient (DIQ) returns the same optimal weighted score and a feasible witness as dense exact tree inference.

#### Proof.

Leaf tables are exact by initialization. Assume the child table is exact for every retained pattern and exact cost. Each child pattern has a unique edge signature and its reward to any parent depends only on that signature by (4). Replacing child patterns within a signature by the best subtree value at each exact cost cannot lose a better continuation. Maximization over signatures is thus exactly maximization over original patterns, so the compressed message equals the dense message. Distinct child subtrees interact only via the parent pattern; max-plus convolution enumerates all feasible budget allocations. Applying induction up the tree establishes exactness; maximizing the feasible root entries gives the global optimum. Saved maximizing patterns and costs reconstruct a feasible witness.
∎

Fig. 2: Subdivision of a task edge by deterministic interface labels preserves both objective and budget. Standard constrained max-sum on the expanded tree yields DIQ.

#### V-D Equivalence to established inference

For edge e=(i,j)e=(i,j) introduce explicit variables zi​e,zj​ez\_{ie},z\_{je} with domains of signatures, deterministic factors Ki​e​(pi,zi​e)=0K\_{ie}(p\_{i},z\_{ie})=0 if zi​e=σi​e​(pi)z\_{ie}=\_{ie}(p\_{i}) and −∞-fty otherwise, and reward Re​(zi​e,zj​e)R\_{e}(z\_{ie},z\_{je}); see Fig. 2. Keep unary rewards and costs on the original patterns. Every feasible pattern assignment uniquely induces feasible labels preserving cost and value, and conversely the deterministic constraints enforce those labels. Replacing each edge by a path leaves a tree. Standard constrained max-sum through the deterministic child factor yields AjA\_{j}; through the reward factor gives the maximum in (6); and through the parent constraint evaluates it at the parent signature. Budget-sufficient-statistic inference is already covered by the broader formulation of Bauer et al. [28]. This equivalence is a correctness cross-check and a novelty boundary: the domain-specific factor construction is not a new generic message update.

#### V-E Representation and computational costs

Write Pi=|𝒫i|P\_{i}=|P\_{i}| and Gi​eG\_{ie} for the number of distinct signatures. A dense edge table has Pi​PjP\_{i}P\_{j} cells. An interface-factor representation uses Gi​e​Gj​eG\_{ie}G\_{je} cells plus Pi+PjP\_{i}+P\_{j} pattern-map entries. For DD child budget states, dense maximization examines Pi​Pj​DP\_{i}P\_{j}D pair scores, while an ideal grouped message uses O⁡((Gi​e​Gj​e+Pj+Pi)​D)O((G\_{ie}G\_{je}+P\_{j}+P\_{i})D) max/aggregation/gather work apart from compilation and grouping. The original DIQ implementation scans the pattern map for each child label, incurring extra O⁡(Gj​e​Pj)O(G\_{je}P\_{j}) overhead; precomputed lists or single-pass grouping would realize the nominal aggregation bound. The convolution may cost O⁡(Pi​B2)O(P\_{i}B\^\{2\}) per merged child; local catalogue generation may be exponential and memory includes all DP arrays and traceback. Budget dependence is pseudo-polynomial.

### VI Frozen simulation evaluation

The earlier experiments in this section through Section IX concern the policy-lease optimization problem and simulated authority lifecycle. They predate the agent-specific framing; synthetic policy queries serve as controlled stand-ins for candidate-action eligibility. The separate scripted-proposal study in Section X adds an agent-facing authorization comparison without executing a tool or LLM.

#### VI-A Protocol

The DIQ measurements in this section were frozen previously in an isolated hosted computational workspace. The separate ACFI study follows in Section VIII. No physical user device was used. The frozen generator instantiates two epochs, four ternary variables per module (81 local worlds per epoch), ten candidate local inequality commitments, floor 21 surviving worlds per module/epoch, cost equal to one or two epochs of validity, and global budget twice the module count. Synthetic tasks combine local threshold predicates and edge Boolean relations; weights are integers 1–5. Interaction is a path or balanced binary tree. A 64-module instance has 8164=3256≈1.39×1012281\^\{64\}=3\^\{256\} 1.39× 10\^\{122\} unconstrained joint worlds per epoch; these are never jointly enumerated. This is a theoretical product cardinality, not a measured use of memory.

The initial pilot compared dense exact tree DP, a quotient constructed from a full reward matrix, and a time-limited HiGHS mixed-integer linear programming (MILP) formulation with integral node marginals and continuous edge transport marginals consistent with both endpoints. Two tiny three-module cases had independent brute-force scores 17 and 14 matching both exact tree methods. The pilot exposed the cost of classifying full reward matrices. One targeted refinement constructs signature tables from projected supports before creating any dense table.

The final evaluation used four new seeds with the same model. Its dense reference is a custom exact tree DP expanding the shared signature table into a full pattern-pair table. It isolates the representation effect; an independently optimized factored implementation of the equivalent method was not tested. DIQ uses the signature table directly. Three repetitions per case with alternating order yielded median solve times. Selected commitments were checked by reconstructing local survivors, enforcing cost and flexibility, and recomputing certificates by direct local/pair world enumeration. Across the four cases, 860 sampled alternative edge pattern pairs were independently checked. Since both solvers share compilation, agreement alone does not independently validate every generated factor entry.

#### VI-B Pilot: negative result retained

Table III reports all six pilot cases. Exact tree DP and the pilot quotient found identical scores. MILP had a nominal 3-second solver limit; actual solver/model-construction wall time could exceed it. Four runs returned no incumbent and two returned feasible scores below the exact result; none proved optimality. The pilot quotient, which classified full reward matrices, was slower in five of the six cases, prompting direct interface compilation instead of further pilot tuning.

TABLE III: Frozen initial pilot. A dash means no MILP incumbent, not a zero score. Times in seconds, optimization only for the tree methods.

| Seed |
| Modules |
| Tree |
| Exact score |
| MILP |
| Dense |
| Pilot quotient |
| 1201 |
| 8 |
| Path |
| 70 |
| 16 |
| 0.048 |
| 0.099 |
| 1202 |
| 8 |
| Binary |
| 75 |
| 12 |
| 0.013 |
| 0.051 |
| 1203 |
| 24 |
| Path |
| 246 |
| – |
| 0.114 |
| 0.137 |
| 1204 |
| 24 |
| Binary |
| 233 |
| – |
| 0.075 |
| 0.237 |
| 1205 |
| 64 |
| Path |
| 656 |
| – |
| 5.788 |
| 2.147 |
| 1206 |
| 64 |
| Binary |
| 628 |
| – |
| 0.360 |
| 0.464 |
Table-reading convention. In Table III, solve times are displayed with leading zeros (for example, 0.0750.075 seconds for seed 1204); dashes denote missing MILP incumbents, not zero values. The exact scores and timings are unchanged.

#### VI-C Held-out direct-interface evaluation

All four final cases achieved identical exact scores. Table IV reports optimization times and estimated full-pipeline ratios, adding the common measured local/interface compilation and dense table expansion (when applicable) to median solve times. Direct interface compilation is part of the common preparation, and is therefore included in the estimated full-pipeline times for both methods.

TABLE IV: Held-out synthetic cases: identical optimum in both solvers. Solve medians in milliseconds. Last column includes shared measured compilation and dense expansion; ratios above 1 favor DIQ.

| Seed |
| Modules |
| Tree |
| Score |
| Dense |
| DIQ |
| Solve ratio |
| Full ratio |
| 1301 |
| 24 |
| Path |
| 216 |
| 105.5 |
| 70.5 |
| 1.50 |
| 1.034 |
| 1302 |
| 24 |
| Binary |
| 190 |
| 83.6 |
| 41.2 |
| 2.03 |
| 1.034 |
| 1303 |
| 64 |
| Path |
| 568 |
| 716.4 |
| 340.8 |
| 2.10 |
| 1.094 |
| 1304 |
| 64 |
| Binary |
| 560 |
| 327.4 |
| 160.9 |
| 2.03 |
| 1.038 |
TABLE V: Structural counts, not measured bytes or total instructions. DIQ entries include edge cells plus pattern maps. Work ratio counts dense pair comparisons versus grouped pair comparisons plus child aggregation; compilation, gathering and convolutions are omitted.

| Seed |
| Dense cells |
| DIQ entries |
| Entry ratio |
| Work ratio |
| 1301 |
| 389,284 |
| 6,352 |
| 61.29 |
| 112.18 |
| 1302 |
| 544,181 |
| 7,450 |
| 73.04 |
| 159.07 |
| 1303 |
| 1,018,342 |
| 17,327 |
| 58.77 |
| 112.56 |
| 1304 |
| 1,538,569 |
| 20,731 |
| 74.22 |
| 127.25 |
The optimization benefit is consistent in this small held-out set, but common compilation dominates overall time. Table V excludes local worlds, candidate patterns, DP tables, traceback and differing array byte sizes. Counts cannot be interpreted as measured RAM or energy reduction. The certificate-language results of Section IV are analytical examples, not empirical tests; no direct-warranty baseline was measured on the frozen workload. The bundling theorem motivates fair future benchmark comparisons, not an observed advantage against warranties.

### VII Adaptive channel-factored inference

DIQ still materializes a potentially large Gi​e×Gj​eG\_{ie}× G\_{je} reward table. The following refinement avoids that table when the certificate workload has tractable channel structure. It preserves arbitrary local pattern correlations and the original exact budget constraint.

#### VII-A Semantic channel construction

For each edge task ℓℓ, let Aℓ​(p)A\_{ℓ}(p) and Cℓ​(q)C\_{ℓ}(q) be the endpoint projection supports, and let aℓa\_{ℓ} be the nominal answer. Its reward is

| rℓ(A,C)=wℓ𝟏[∀(x,y)∈A×C:fℓ(x,y)=aℓ].r\_{ℓ}(A,C)=w\_{ℓ}1[(x,y) A× C:\ f\_{ℓ}(x,y)=a\_{ℓ}]. |
| (7) |
Define Fℓ(A)={y:∃x∈A,fℓ(x,y)≠aℓ}F\_{ℓ}(A)=\{y: x A,\ f\_{ℓ}(x,y) a\_{ℓ}\}. Then certification is exactly Fℓ​(A)∩C=∅F\_{ℓ}(A) C=. This gives a semantic, rather than purely syntactic, channel representation.

#### Proposition 5 (Minimal robust one-sided type).

Fix one task, its finite neighbor alphabet YY and nominal value y0y\_\{0\}. Suppose every tested neighbor support contains y0y\_\{0\}. The type of a parent support AA is ⊥ if y0∈Fℓ​(A)y\_\{0\} F\_{ℓ}(A) and otherwise Fℓ​(A)⊆Y∖{y0}F\_{ℓ}(A)eq Y\{y\_\{0\}\}. Two parent supports give identical Boolean certification against every nominal-containing neighbor support iff their types agree.

#### Proof.

The ⊥ type always fails; otherwise certification is disjointness. A non-⊥ type succeeds against {y0}\{y\_\{0\}\}, distinguishing it from ⊥. Two distinct non-⊥ types differ on some y≠y0y y\_\{0\}; testing {y0,y}\{y\_\{0\},y\} distinguishes them. Thus no coarser partition preserves all such responses.
∎

This is a minimality statement over an unrestricted family of tested supports, not necessarily over an actual restricted catalogue, and not a minimality result for summed edge rewards. The number of types is at most 1+2|Y|−11+2\^{|Y|-1}, and may be smaller than the number of raw projection supports. A symmetric construction applies at the other endpoint. The original fixed channel experiments use raw supports. Section IX evaluates a two-sided semantic coalescing of single-task channel tables by identical reward rows and columns, which preserves all pair responses; it is not a claim of a minimal quotient for summed edge rewards.

Partition the edge’s tasks into rr channels. For example, give each task its own channel, or group tasks sharing the same projections. For channel kk let uk​(p)∈[ak]u\_{k}(p)[a\_{k}] and vk​(q)∈[ck]v\_{k}(q)[c\_{k}] denote local types sufficient for that channel. Compile Rk​(u,v)R\_{k}(u,v), the sum of rewards of its tasks; then ri​j​(p,q)=∑k=1rRk​(uk​(p),vk​(q))r\_{ij}(p,q)=\_{k=1}\^{r}R\_{k}(u\_{k}(p),v\_{k}(q)). Each channel table may use all projected-support types or a verified quotient. No assertion is made that different channels’ actual signatures are independent. Repetition and correlations are encoded by the set of feasible tuples, not discarded.

#### VII-B Contraction without a pairwise reward table

Write 𝒜=∏k[ak]A=\_{k}[a\_{k}], 𝒞=∏k[ck]C=\_{k}[c\_{k}]. For a fixed child budget bb, scatter the subtree values to a grid:

| Z0(v)=maxq:v⁡(q)=vDj(q,b),Z\_\{0\}(v)=\_{q:v(q)=v}D\_{j}(q,b), |
with absent tuples and infeasible budget states set to −∞-fty. Save a maximizing child pattern at each populated cell. For any permutation π of the channels, replace one child axis by its parent axis at each step:

| Zs​(𝐡,uk)=maxvk⁡[Zs−1​(𝐡,vk)+Rk​(uk,vk)],Z\_{s}(h,u\_{k})=\_{v\_{k} }[Z\_{s-1}(h,v\_{k})+R\_{k}(u\_{k},v\_{k})], |
| (8) |
where k=πsk=\_{s} and 𝐡h contains previous parent axes and remaining child axes. Carry the original maximizing child pattern through each update. After the final step, gather Zr​(u​(p))Z\_{r}(u(p)) at actual parent patterns. The remaining budget convolution is unchanged.

#### Theorem 4 (Exact adaptive channel contraction).

For the restricted model in (3), suppose the edge reward is a sum of channels as above. Equation (8) computes every DIQ message exactly, including under arbitrary correlations among feasible signatures, and can recover a maximizing child pattern for each finite message. Additivity of channel rewards is required; statistical or logical independence among coordinates of a feasible signature is not. Choosing either this kernel or direct signature-pair maximization on each edge preserves the global optimum.

#### Proof.

By induction, ZsZ\_{s} maximizes the original child table plus the rewards of the first ss transformed axes over exactly those child coordinates, holding the untransformed ones fixed. At s=rs=r, maximization is over all original child tuples. Invalid combinations have value −∞-fty at initialization and cannot become valid candidates; finite contributions come only from original feasible child patterns. Because the reward is additive across channels, exchanging the order of the finite maxima preserves their value. The carried witness is one of those original patterns. Gather at feasible parent signatures. The proof of exact tree DP applies unchanged to these identical messages and their witnesses.
∎

#### VII-C Work, axis order and adaptive dispatch

Define Ns−1=∏h<saπh​∏h≥scπhN\_{s-1}=\_{h<s}a\_{\_{h} }\_{h≥ s}c\_{\_{h} }. The number of candidate additions per fixed budget for order π is

| T⁡(π)=∑s=1raπs​Ns−1.T()=\_{s=1}\^{r}a\_{\_{s} }N\_{s-1}. |
| (9) |
If Gi,GjG\_{i},G\_{j} are numbers of observed signature tuples, explicit DIQ examines Gi​GjG\_{i}G\_{j} pairs per budget. The channel factor tables contain only ∑kak​ck\_{k}a\_{k}c\_{k} entries. Grid initialization, group/scatter and gather also incur O⁡(|𝒞|+Pj+Pi)O(|C|+P\_{j}+P\_{i}) work per budget (plus output and trace storage). The intermediate arrays require at most the largest hybrid-grid cardinality times the number of simultaneous budget states, with constant-factor temporary arrays for a streaming implementation.

#### Proposition 6 (Optimal axis order for candidate work).

Within the dense one-axis contraction schedule, sorting channels by nondecreasing 1/ck−1/ak1/c\_{k}-1/a\_{k} minimizes (9). It also bounds the hybrid grid sizes by max⁡(|𝒞|,|𝒜|)(|C|,|A|).

#### Proof.

For adjacent channels i,ji,j, holding all other dimensions fixed with product KK, the two orders have respective costs K⁡(ai​ci​cj+ai​aj​cj)K(a\_{i}c\_{i}c\_{j}+a\_{i}a\_{j}c\_{j}) and K⁡(aj​cj​ci+aj​ai​ci)K(a\_{j}c\_{j}c\_{i}+a\_{j}a\_{i}c\_{i}). Division by the positive common factor K​ai​aj​ci​cjKa\_{i}a\_{j}c\_{i}c\_{j} gives the inequality 1/ci−1/ai≤1/cj−1/aj1/c\_{i}-1/a\_{i}≤ 1/c\_{j}-1/a\_{j} for ii first. Adjacent exchanges therefore prove optimality. Shrinking axes (ak<cka\_{k}<c\_{k}) appear before expanding axes; intermediate cardinalities first weakly decrease then weakly increase. The bound follows.
∎

The adaptive channel-factored inference (ACFI) procedure computes prospective channel and direct work counts, and selects contraction when its grid satisfies the specified size bound and the predicted candidate count is smaller; otherwise it uses direct DIQ. In both evaluated implementations we additionally require the padded grid size to be at most twice the larger observed signature count. The selector bounds the counted candidates by the better eligible kernel, not total runtime: implementation overhead or memory traffic can dominate. For square binary channels, ak=ck=2a\_{k}=c\_{k}=2, fully occupied grids have Gi=Gj=2rG\_{i}=G\_{j}=2\^{r}. Direct message work is 4r4\^{r} per budget while contraction uses 2​r​2r2r2\^{r} candidates; the ratio is 2r/(2​r)2\^{r}/(2r). The explicit edge reward table is replaced by 4​r4r scalar factors. This is an asymptotic separation relative to enumerating a dense signature-pair matrix, not a lower bound on all existing exact methods. Local catalogue generation, budget convolution, and dense grids still may be expensive.

#### Prior-art boundary

The contraction is semiring tensor multiplication (a separable generalized distance transform with negative reward sign). Separable min-convolutions and their use in belief propagation are established [30]; vector–Kronecker shuffle algorithms and sparse rectangular-factor selection are studied in the sum-product setting [31]. The axis-order exchange argument is closely related to rectangular tensor contraction scheduling, including Fackler’s operation-order result [32]. We do not claim invention of these general transformations. The application-specific contribution is compiling universal certification into semantic channels, preserving arbitrary feasible tuple correlations and exact-budget witnesses, and dispatching between the channel grid and observed signatures under the same certification model. Priority of this combination, including Proposition 5, is not established by the targeted literature review.

TABLE VI: Fixed channel simulation. Median milliseconds, including edge compilation and tree optimization. Candidate ratio compares explicit signature-pair candidates with the selected kernel’s candidates, excluding other work. The two solvers agree on the exact objective in all four cases.

| Seed |
| rr |
| Patterns |
| Budget |
| Kernel |
| Optimum |
| DIQ ms |
| ACFI ms |
| Speedup |
| Work ratio |
| 2705 |
| 5 |
| 32 |
| 10 |
| Channel |
| 81 |
| 0.787 |
| 1.323 |
| 0.59 |
| 3.2 |
| 2708 |
| 8 |
| 256 |
| 16 |
| Channel |
| 124 |
| 14.463 |
| 2.787 |
| 5.19 |
| 16.0 |
| 2710 |
| 10 |
| 1024 |
| 20 |
| Channel |
| 141 |
| 262.079 |
| 10.493 |
| 24.98 |
| 51.2 |
| 2711 |
| 10 |
| 48 |
| 20 |
| Direct |
| 129 |
| 1.678 |
| 1.463 |
| 1.15 |
| 1.0 |

### VIII Bounded channel-contraction simulation

The prior experiments in Section VI use ternary coordinates and evaluate the original DIQ. The new, separate benchmark isolates the channel case using four connected modules with edges (0,1),(0,2),(1,3)(0,1),(0,2),(1,3). Each module has rr Boolean guard variables and an unrestricted slack bit. The nominal guards are zero. A commitment fixes a guard to zero at unit cost; a pattern of kk selected commitments leaves 2r+1−k2\^{r+1-k} admissible worlds, at least the minimum floor of two. Local tasks test whether each guard has its nominal value. Edge tasks each read one corresponding guard bit per endpoint, with seeded nonconstant Boolean truth tables and weight 1–5; both nominal answers are possible. The budget is 2​r2r. Full pattern menus have 2r2\^{r} patterns. The sparse control uses a restricted authorized menu of 48 patterns per module (empty plus 47 sampled nonempty patterns), not all subsets of available commitments.

Fixed cases, seeds and three repetitions were declared before the run; all four are retained. The vectorized dense DIQ comparator uses the same channel tables and signature inputs, explicitly constructs the reward matrix, and performs exact max/argmax per child budget. ACFI performs dense-grid contractions or uses that same comparator depending on the selector. Both run identical tree knapsack convolution and traceback. Timings include compiling channel/aggregate edge tables, inference and traceback on already constructed pattern menus; instance generation, local-world enumeration and witness checks are excluded. They are not complete latency measurements for provisioning, enforcement or on-device use. Repetitions alternate order. The test uses Python 3.12.16 and NumPy 2.3.5 in an isolated research workspace.

All root pattern-by-budget entries agree, not only the optimum, and witness scores recomputed directly from the selected commitments and small truth tables match. A separate three-bit full-menu instance is verified by exhaustive enumeration (optimum 44). Five small kernel cases with arbitrary two-by-two channel tables and missing patterns check 228 message entries, including infeasible budgets; each finite returned witness attains its score. These checks do not constitute an exhaustive test of all integer costs, rectangular channels or workloads.

At 1024 patterns per endpoint, each dense edge has 1,048,576 reward cells versus 40 channel-factor entries plus pattern maps and DP arrays. The actual candidate-count ratio is 51.2, not a memory-byte or energy ratio. Table VI records a small-case slowdown despite lower structural work. In the sparse case both methods execute the same dense kernel; the measured ratio reflects run-to-run variation and is not evidence of an algorithmic gain. These controlled synthetic workloads intentionally exhibit the channel structure and are not independent production datasets. The original four-case study did not include a matched factored implementation; Section IX supplies a separate, stronger comparison. These measurements support a conditional structural advantage over explicit DIQ and not universal algorithmic superiority.

### IX Matched crossover validation

#### IX-A Fixed study and comparators

The nine additional synthetic cases in Table VII were fixed before measurement, with seeds 3801–3809. They probe the crossover across 44–88 modules, paths, stars and binary trees, 33–1010 channels, binary or ternary alphabets, sparse/full menus and budgets 4–20. This is a bounded design, not a factorial experiment or a representative collection of enterprise workloads. Each module has rr independent KK-valued coordinates and an unconstrained slack bit. Each coordinate support contains nominal zero; a unit-cost commitment excludes one nonzero value. A pattern denotes its surviving supports, its cost counts exclusions, and the slack ensures at least two surviving worlds. Local tasks test whether a coordinate is zero. Each edge has one task per matched coordinate; seeded weights lie in 1–5. Fine predicates use nonconstant Boolean truth tables; coarse predicates depend only on whether each value is zero. Full menus contain all (2K−1)r(2\^{K-1})\^{r} patterns; sparse menus restrict the allowable patterns to a fixed sample including the unconstrained pattern.

Four solvers receive identical pattern menus, budget and rewards. D explicitly constructs raw signature-pair reward tables. R applies ACFI to raw support tuples. S additionally coalesces each task-specific table’s identical reward rows and then identical reward columns, consistent with the semantic equivalence in Proposition 5. It checks exact reward reconstruction for all raw channel pairs. F shares S’s semantic channel tables, signature grouping, axis order, candidate-based dispatch and direct fallback; on tensor-selected edges it uses a separately coded generic vectorized max-sum factor elimination. F transposes the active dimension to the end, forms a batched local factor-plus-message block, reduces over the child axis, gathers witnesses and restores dimension order. S instead streams one parent value at a time and propagates original maximizing pattern indices. Thus F exploits exactly the same additive reward structure and feasible signature grid, rather than being forced to expand dense pair tables. Both implementations use NumPy kernels; F is a matched independent kernel implementation, not an externally maintained solver or a proof of optimal implementation. Both outer solvers use the same exact-budget tree recurrence and trace reconstruction.

As common verified preprocessing, all four methods construct and validate raw and quotient channel factors, even when D or R does not use quotient labels. This controls the comparison but does not isolate the incremental cost of finding a semantic quotient versus a production raw-only compiler. Each fresh process measures pattern generation and local cost/reward preparation, edge compilation and solver (including traceback) separately; the total is measured from generation through traceback. It excludes process startup, result checking and any real provisioning or network cost. Peak RSS is the OS high-water mark for the whole process in MiB, including interpreter and inputs, rather than incremental solver allocation. Three fresh-process repetitions per method/case use seeded randomized method order with single-thread BLAS settings. The study comprises 108 timed runs (Python 3.12.16, NumPy 2.3.5); we report medians and observed ranges, not confidence intervals. Protocol, exact seeds, raw timings and reproduction commands are in the ancillary archive.

TABLE VII: Prespecified crossover configurations. nn is modules, rr channels per edge, KK alphabet size, PP authorized patterns per module and BB budget. The last column is the number of tensor-selected edges under semantic dispatch. All four methods match the reported optimum.

| Case |
| nn |
| Tree |
| rr |
| KK |
| PP |
| BB |
| Predicate |
| Opt. |
| Tensor/edges |
| A |
| 4 |
| path |
| 3 |
| 2 |
| 8 |
| 4 |
| fine |
| 33 |
| 2/3 |
| B |
| 4 |
| star |
| 6 |
| 2 |
| 64 |
| 8 |
| fine |
| 57 |
| 3/3 |
| C |
| 8 |
| binary |
| 8 |
| 2 |
| 256 |
| 12 |
| fine |
| 136 |
| 7/7 |
| D |
| 4 |
| path |
| 10 |
| 2 |
| 1024 |
| 20 |
| fine |
| 145 |
| 3/3 |
| E |
| 8 |
| binary |
| 10 |
| 2 |
| 48 |
| 12 |
| fine |
| 133 |
| 0/7 |
| F |
| 4 |
| star |
| 4 |
| 3 |
| 256 |
| 12 |
| coarse |
| 46 |
| 2/3 |
| G |
| 6 |
| binary |
| 5 |
| 3 |
| 1024 |
| 14 |
| coarse |
| 62 |
| 4/5 |
| H |
| 6 |
| path |
| 5 |
| 3 |
| 64 |
| 16 |
| fine |
| 52 |
| 5/5 |
| I |
| 4 |
| star |
| 8 |
| 2 |
| 256 |
| 4 |
| fine |
| 37 |
| 3/3 |
TABLE VIII: Matched synthetic comparison: median total computational milliseconds [minimum, maximum] across three fresh-process runs, including preparation, validated edge compilation, optimization and traceback. D: explicit raw DIQ; R: raw ACFI; S: semantic ACFI; F: matched semantic factor elimination. Timing excludes process startup and checks.

| Case |
| D |
| R |
| S |
| F |
| A |
| 13.63 [9.30, 23.85] |
| 16.22 [13.16, 16.78] |
| 16.23 [11.55, 16.28] |
| 24.17 [19.31, 27.97] |
| B |
| 19.22 [13.17, 22.81] |
| 19.11 [17.19, 22.45] |
| 19.28 [16.14, 20.56] |
| 21.26 [16.97, 77.41] |
| C |
| 67.40 [62.86, 93.28] |
| 44.70 [42.07, 50.30] |
| 38.78 [36.32, 68.50] |
| 35.24 [27.87, 40.54] |
| D |
| 477.39 [376.32, 506.30] |
| 82.01 [61.89, 86.04] |
| 50.25 [42.67, 65.17] |
| 30.84 [28.70, 65.92] |
| E |
| 37.88 [28.70, 96.49] |
| 47.06 [32.22, 50.98] |
| 48.72 [36.44, 67.24] |
| 50.95 [27.63, 67.17] |
| F |
| 23.11 [21.90, 43.13] |
| 36.28 [20.35, 67.75] |
| 29.16 [27.32, 38.87] |
| 22.64 [20.46, 22.66] |
| G |
| 512.49 [436.30, 635.51] |
| 99.95 [61.35, 132.46] |
| 61.82 [54.86, 77.93] |
| 90.30 [61.53, 103.52] |
| H |
| 24.30 [21.30, 73.21] |
| 49.10 [20.47, 66.84] |
| 49.01 [25.93, 91.32] |
| 37.96 [22.13, 74.21] |
| I |
| 38.68 [28.51, 42.10] |
| 20.91 [18.44, 35.30] |
| 26.81 [18.89, 40.68] |
| 21.18 [16.33, 43.97] |
TABLE IX: Semantic ablation and computational cost. Counts sum both endpoints across edges (grid counts are theoretical endpoint cardinalities, not allocated bytes). Phase medians are compilation/solve milliseconds; peak RSS is median process high-water MiB (D/S/F, includes interpreter and inputs). Preparation is separate in the raw data.

| Case |
| Types raw/sem. |
| Grid raw/sem. |
| D comp./solve |
| S comp./solve |
| F comp./solve |
| RSS D/S/F |
| A |
| 36/30 |
| 48/26 |
| 2.89/0.85 |
| 2.49/1.12 |
| 3.84/1.23 |
| 25.9/25.9/25.9 |
| B |
| 72/61 |
| 384/144 |
| 6.29/1.46 |
| 4.75/4.20 |
| 3.50/3.45 |
| 25.9/25.9/25.9 |
| C |
| 224/189 |
| 3584/784 |
| 34.42/19.80 |
| 12.31/18.11 |
| 9.18/12.34 |
| 30.9/26.3/26.3 |
| D |
| 120/102 |
| 6144/1088 |
| 238.98/208.35 |
| 8.13/28.44 |
| 5.01/17.00 |
| 68.1/28.1/28.0 |
| E |
| 280/243 |
| 14336/3104 |
| 13.86/6.63 |
| 19.62/6.56 |
| 27.18/5.08 |
| 26.0/26.0/26.0 |
| F |
| 96/40 |
| 1536/53 |
| 8.52/6.91 |
| 7.77/6.45 |
| 4.65/5.01 |
| 28.4/26.0/26.0 |
| G |
| 200/86 |
| 10240/162 |
| 230.31/232.35 |
| 15.68/29.22 |
| 17.79/30.73 |
| 84.0/28.0/28.0 |
| H |
| 200/106 |
| 10240/406 |
| 8.25/4.69 |
| 19.93/14.95 |
| 18.02/3.99 |
| 26.0/26.0/26.0 |
| I |
| 96/81 |
| 1536/288 |
| 19.59/4.62 |
| 6.63/6.19 |
| 5.16/4.90 |
| 28.3/26.0/26.0 |

#### Statistical and baseline interpretation

Three fresh-process repetitions per method and configuration support descriptive medians and ranges, not stable estimates of small performance differences or statistical significance. In particular, overlapping observed ranges preclude strong rankings in several cases. The matched factored kernel uses the same additive structure and can outperform semantic ACFI; the measured benefit is conditional on representation, grid occupancy, compilation, and implementation overhead. An independently maintained optimized inference package and additional timing repetitions on specified hardware remain untested comparators.

#### IX-B Correctness, crossover and semantic ablation

Within each configuration, the root pattern-by-exact-budget table has an identical digest across all methods and repetitions. All 108 reconstructed commitment selections satisfy the menu, cost, and flexibility constraints; their scores are independently recomputed from the raw truth tables and selected supports. Exhaustive enumeration of a tiny three-module, two-channel case gives optimum 16, matching all four solvers. Twenty additional small rectangular-factor tests with missing child tuples and infeasible budgets check 1,056 distinct message entries against explicit pair maximization for each contraction implementation, including feasible witnesses; exhaustive enumeration of the six axis orders also confirms the proposed order in those tests. This supplements the proofs but is not exhaustive verification of all instances.

Table VIII shows the crossover. In case D, S obtains 50.25 ms versus 477.39 ms for D (9.50-fold total computational speedup); F is faster at 30.84 ms. In case G, S obtains 61.82 ms versus 512.49 ms for D (8.29-fold) and 90.30 ms for F (1.46-fold in this instance). The matched factor-elimination alternative (F) has a lower median runtime in five of the nine cases, while semantic ACFI (S) has a lower median in the other four; several observed ranges overlap. In sparse case E, the selector chooses direct inference on every edge and shows no algorithmic benefit over D. In sparse ternary case H the semantic reduction permits contraction on all five edges, but S is slower than D and F. The selector compares candidate counts and padded grid size, not wall-clock time, so it does not guarantee a runtime improvement. These mixed results are consistent with the fact that both tensor implementations exploit the same separable max-sum structure.

The semantic ablation in Table IX compares R and S under matched workloads. For the coarse ternary case G, total endpoint channel type count drops from 200 to 86, and summed theoretical endpoint grid cardinality falls from 10,240 to 162 (63.21-fold reduction). The median total runtime drops from 99.95 to 61.82 ms, with matching exact scores. Case F has a grid reduction from 1,536 to 53 but S remains slower than D. Grid cardinalities are not memory bytes or the number of all feasible local patterns; correlations and pattern maps remain preserved. Across cases, semantic projection can reduce work, but grouping, dispatch, compilation and budget convolution remain overheads. In dense cases D and G, the median process peak RSS declines from 68.1 and 84.0 MiB, respectively, for explicit DIQ to 28.1 and 28.0 MiB for semantic ACFI. The matched factored alternative records 28.0 MiB in both cases. Small and sparse cases have much smaller differences. The RSS measure is process-level, not device memory or a direct tensor allocation measure.

The totals here are a complete measurement of the synthetic computational pipeline as defined above, not end-to-end operational latency. Phase medians in Table IX need not add to the median total; preparation times are in the raw archive. For case D the larger speedup over explicit pair enumeration is corroborated even when compilation is included. The earlier ternary DIQ experiments (Table IV) instead showed only 1.034–1.094-fold estimated full-pipeline gains despite 1.50–2.10-fold optimization gains. These are separate workloads and should not be combined into a claim of field performance. The new comparison supports a structural advantage relative to explicit pair enumeration in suitable instances, not universal superiority over factored inference, and not an improvement in LLM inference speed.

### X Scripted agent-authorization benchmark

To connect the formal gate to an agent-facing workload without implying deployment, we evaluate fully bound scripted tool proposals. This is a simulation of the authorization boundary in Fig. 1, not a tool-using LLM benchmark. No tool is actually called; a passed proposal merely qualifies for a separate effect-side check. The protocol, source, seed definitions, all decision rows, update events and summaries are supplied as ancillary material.

#### X-A Fixed workload and selection

The single prespecified study uses four independent policy modules (identity, records, device and audit) arranged in a path, each with three binary guard coordinates and an unconstrained slack bit. It contains 21 nonconstant Boolean predicates (12 local and nine on matched coordinates of adjacent modules), each associated with a fixed tool, principal, resource and arguments, such as a request to read a cached invoice or inspect a device audit record. Each predicate has a specified truth table, not learned policy behavior. The nominal guard vector is zero. There are eight local patterns per module; one unit-cost lease fixes one guard at its nominal value and each module retains at least two worlds. Budget B=4B=4 is shared across all modules. All issued leases are valid at logical epochs 0–29 and expire at epoch 30. The run lasts 40 epochs.

Three fixed episodes (seeds 4901–4903) each contain six sampled scripted proposals per epoch, 240 per episode. Ordinary and high-churn episodes use uniform declared weights, with attempted-update probabilities 0.30 and 0.85 per epoch, respectively. A denial-weighted high-churn episode gives each nominal-deny predicate weight four and each nominal-allow predicate weight one. Proposals are sampled proportional to these declared weights; the realized request and state trajectories are unavailable to provisioning. At a sampled update, one uniformly chosen guard receives a uniformly chosen value before the six proposals; no-op assignments are possible. Independent random streams generate update attempts and requests. These purposeful cases are not population samples or a parameter sweep.

Semantic ACFI from Section IX provisions the leases before disconnection using the specified forecast. An exhaustive search over the 848\^\{4\} possible pattern tuples (794 feasible under the budget in each case) independently checks its optimal objective. All three selections spend four units and retain 4096 global worlds of the original 65,536 including slack. The uniform-weight solutions certify five positive and four negative catalogue predicates (objective nine); the denial-weighted solution certifies seven negative and zero positive predicates (objective 28). The latter is an optimum of the stated objective, not an optimum for continuation.

#### X-B Comparators and metrics

Identical attempted assignments and scripted proposals feed three strategies:

1. 
Stale cache: return the nominal snapshot answer throughout disconnection; no guarantees constrain policy updates.

2. 
Blanket fail-closed: abstain on every disconnected proposal; no guarantees constrain policy updates.

3. 
Budgeted leases: enforce the selected commitments in the simulated authority and evaluate the three-way rule in (1). Reject contradictory assignments while leases are active, accept other assignments, and remove all expired commitments.

The first two are simple policy baselines, not optimized offline authorization protocols. The primary comparison has identical exogenous events but potentially different realized policy states, because leases constrain authority updates. We also replay the baseline verdicts against the exact lease-enforced states as a matched-state control. No simulated authority breach occurs in these episodes; Table I separately demonstrates why a breach defeats the premise.

We distinguish actual policy permits, ALLOW, DENY and ABSTAIN, false ALLOW (a forbidden proposal passed) and false DENY (a permitted proposal denied). Certified allows and denials apply only to the lease gate; stale snapshot answers are not certificates. Policy-eligible continuation is the number of correct ALLOW verdicts divided by the number of actually permitted proposals under the respective authority state. This proxy measures eligibility, not successful actions or task completion. Provisioning cost is a count of unit commitments, not bytes or administrative cost. Blocked policy-update attempts measure one modeled cost of enforcing leases. Decision-function time is measured in an isolated Python interpreter (median of per-proposal calls, rotating the primary method order); it includes local rule evaluation but excludes cryptography, process startup, networking, effect-side checks and physical-device execution. The policy clock itself is logical. The microsecond measurements are descriptive and do not establish runtime superiority. The implementation uses Python 3.12.16 and NumPy 2.3.5.

TABLE X: Scripted proposals: paired exogenous comparison, 240 per case. Cache: stale-cache authorization; Closed: blanket fail-closed; Leases: budgeted policy leases. Permit is the number actually authorized in the simulated state of that strategy; false ALLOW and false DENY are subsets of ALLOW and DENY, respectively. For Leases, every ALLOW and DENY is certified. Continuation is correct ALLOW divided by Permit (not completed actions). Median decision timing in microseconds is isolated Python-function time only.

| Case |
| Method |
| Permit |
| ALLOW |
| False ALLOW |
| DENY |
| False DENY |
| ABSTAIN |
| Cont. (%) |
| Med. (μ) |
| Ordinary |
| Cache |
| 157 |
| 170 |
| 30 |
| 70 |
| 17 |
| 0 |
| 89.2 |
| 0.14 |
| Closed |
| 157 |
| 0 |
| 0 |
| 0 |
| 0 |
| 240 |
| 0.0 |
| 0.13 |
| Leases |
| 157 |
| 50 |
| 0 |
| 33 |
| 0 |
| 157 |
| 31.8 |
| 1.23 |
| High churn |
| Cache |
| 116 |
| 160 |
| 87 |
| 80 |
| 43 |
| 0 |
| 62.9 |
| 0.14 |
| Closed |
| 116 |
| 0 |
| 0 |
| 0 |
| 0 |
| 240 |
| 0.0 |
| 0.13 |
| Leases |
| 111 |
| 42 |
| 0 |
| 30 |
| 0 |
| 168 |
| 37.8 |
| 1.29 |
| Deny-weighted |
| Cache |
| 166 |
| 78 |
| 19 |
| 162 |
| 107 |
| 0 |
| 35.5 |
| 0.13 |
| Closed |
| 166 |
| 0 |
| 0 |
| 0 |
| 0 |
| 240 |
| 0.0 |
| 0.13 |
| Leases |
| 59 |
| 0 |
| 0 |
| 120 |
| 0 |
| 120 |
| 0.0 |
| 1.15 |

#### Unmeasured policy-update utility and forecast error

The blocked-update count treats attempted guard assignments as equally important; it does not distinguish routine administrative changes from emergency revocations or compliance-critical updates. The realized proposals are also generated from declared weights rather than a learned or uncertain production forecast. A deployment-oriented evaluation should vary lease budget and duration, update severity and frequency, flexibility floors, ALLOW/DENY weights, and mismatch between forecast and realized tool proposals. Such sensitivity results are not part of the present evidence.

#### X-C Results and adverse case

Table X reports all 720 proposals per method, including 180 submitted after expiry. Every lease verdict was checked against independent enumeration of all 4096 guard vectors filtered by its active commitments, and every simulated actual lease state satisfied them. The gate returns 92 certified allows and 183 certified denials, with 445 abstentions (including all 180 post-expiry requests) and no false allows or false denials. Its correct-allow coverage across the three episodes is 92 of 327 actually permitted proposals (28.1%) on the lease-enforced trace, against zero for blanket fail-closed. Stale-cache authorization yields 136 false allows and 167 false denials in the primary comparison. On the matched lease-enforced trace it still produces 118 false allows and 37 false denials, while blanket fail-closed continues to allow none. These are counts of modeled Boolean authorization errors, not harmful real-world actions or a guarantee of zero error if enforcement fails.

The authority rejects zero of ten, five of 34, and eight of 34 attempted assignments in the ordinary, high-churn and denial-weighted cases, respectively (13 of 78 total), rather than freely accepting all attempted updates. Thus the method buys information by constraining the authority as well as spending provisioning budget. In the denial-weighted episode, certified denials cover 120 requests while no proposal receives certified ALLOW; 120 requests abstain. Even though the weighted certification objective is optimized exactly, the method does not increase authorized continuation over blanket fail-closed in this case. This is a practical counterexample to interpreting all-verdict certification as action continuity. If continuation is the priority, the authority should use allow-specific weights or a separately justified allowance objective and flexibility floor rather than silently counting negative certificates as positive progress. That design alternative is not evaluated here. Cache and blanket abstention have lower local decision times; the gain in these probes is conditional authorization correctness with selective release, not decision-computation speed. The results establish the predicted trade-off in the declared synthetic workloads, not superiority over existing warranty-based or agent-security systems.

### XI Agent deployment implications and limitations

#### Where policy leases help

Consider a field-service assistant deployed with an on-device planner and local diagnostic tools. If the authority has committed to an offline diagnostic-use rule, a local gate may certify requested diagnostic queries that depend on that rule. An unrelated protected-record update may require a policy predicate that has changed after the last synchronization; without supporting information the same gate must abstain. A commitment can settle multiple eligibility checks by constraining a shared policy variable. This scenario is a design illustration, not a field trial. Reusable commitments can be useful under explicit payload and enforcement restrictions; unrestricted exact bundled warranties change the attainable trade-off. This is a distinction about information and authority, not merely which optimizer is used.

#### Integration with agent runtimes

The proposed separation lets an enterprise provision a bounded authorization envelope independently of its LLM or agent framework. A practical integration would (i) enumerate supported, fully specified action families and their policy predicates; (ii) select and issue enforceable leases before connectivity is lost; (iii) evaluate each proposal in a protected gate with current local resource checks; and (iv) audit decisions and revalidate unresolved requests when connectivity is restored. The operator should evaluate certified-allow coverage, certified-deny coverage, abstention and policy flexibility separately, not confuse weighted certification with task success. Section X measures these dimensions in scripted simulation, not in a deployed runtime. The deny-weighted case confirms that a high all-verdict objective need not enable any action continuation. Tool-call security, task alignment, and sequence-level safety remain complementary problems.

#### Where it does not help

No model can retrieve facts absent from its observations. This framework neither compresses LLM weights nor accelerates token generation. A sound Boolean policy certificate does not, by itself, authorize arbitrary effects or prevent concurrency anomalies. The model does not prove the correctness of an agent’s plan, resistance to prompt injection, confidentiality of tool outputs, safe sequencing across actions, or liveness after abstention. We have not measured physical-device power consumption, memory requirements, model accuracy, agent task success, operational latency, or production availability. The lifecycle and agent-facing benchmark are logical simulations; secure expiration, real enforcement economics, actual policy workflows, tool execution and effect-side authorization remain untested. Flexible world counts do not capture real update economics.

#### Evidence and novelty

The paper-specific contribution is the finite-catalogue, budgeted policy-certification formulation, fair certificate-language comparison, exact channel specialization and conditional evidence from fixed synthetic studies. Section IV-A distinguishes the additional results from established principles; general separable contraction, warranties and exact constrained inference are not claimed as inventions. The matched factored comparator is a custom internal kernel; the scripted comparators are elementary policies. Neither comparison establishes state-of-the-art superiority or research priority. Stronger deployment evidence would require real tool-call policies, realistic disconnection and update histories, validated enforcement and cost models, optimized warranty/factored-inference comparisons and tests of agent bypass and actual effects. All fixed benchmark results, including the negative pilot and denial-weighted case, are retained. A technical correction to the earlier authority-demo test harness preceded its saved trace without rerunning performance experiments.

#### Deployment-validation boundary

The next validation step is a protected gate connected to a real policy engine, for example a representative Rego or relationship-based authorization workload, with fully bound agent-generated proposals, expiry and policy-version tests, and a separate effect-side check. Such a study should measure certified ALLOW coverage, DENY coverage, abstention, blocked-update severity, and completed actions separately. No such integration, production-policy benchmark, or alternative-objective experiment is claimed in this manuscript.

### XII Conclusion

A disconnected agent’s ability to compute does not establish its authority to act. Budgeted policy leases allocate advance commitments to maximize the total weight of authorization decisions that can be soundly certified under specified future-state uncertainty. Reusable promises can dominate atomic task warranties in some families, but the reverse also occurs. Unrestricted unit-cost bundling further shows why record-count comparisons alone are insufficient. With a cardinality floor, the latter case is exactly equivalent to selecting a frequent itemset with maximum total item weight; the syntax bound is tight only in the specified formula model. For independent modules with tree-shaped interactions, interface-factored exact inference avoids dense pattern-pair representations while preserving optimality. The frozen DIQ results support a bounded optimization-phase advantage with modest estimated full-pipeline savings. ACFI eliminates dense edge tables when channel grids are favorable. The original binary experiment reached a 24.98-fold computational speedup against explicit DIQ; the stronger matched crossover study confirms exact agreement, benefits on larger dense cases, and losses against an alternative factored kernel or direct inference in other cases. The semantic quotient reduces channel grids in suitable cases. In the scripted proposal study, budgeted leases yield 92 certified allows and 183 certified denials without incorrect authorization under the enforced-state premise, while restricting 13 of 78 attempted policy updates. The denial-weighted episode reproduces the key limitation: exact all-verdict optimization can enable zero action continuation. Thus allow coverage and weighted certification must remain distinct. For disconnected agents, the principal implication is a model-independent, fail-closed authorization decision layer: certified allow can be passed to an independent effect-side check, certified deny is withheld, and uncertainty triggers abstention. The defensible outcome is an exact, explicitly scoped method for provisioning and checking policy guarantees and a benchmark-design boundary, not a new general inference mechanism, a deployed agent-safety system, or a demonstrated industrial replacement for cloud AI.

#### Research integrity and artifacts

The ancillary archive contains the fixed simulation protocols, source code and raw results, including the prior DIQ pilot, held-out DIQ study, four-case ACFI study, nine-case matched comparison, simulated authority trace and fixed scripted-proposal benchmark with all decisions and update attempts. The package also includes scripts to regenerate the new tables from the frozen results without rerunning measurements. No experiments were performed on physical devices, and no real production policy data or LLM deployments were used. Generative AI tools assisted with literature discovery and experimental code. AI tools also assisted with mathematical exposition. The authors take full responsibility for the research.
