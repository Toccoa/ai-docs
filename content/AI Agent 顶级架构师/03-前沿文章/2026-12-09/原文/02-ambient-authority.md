# 原文存档｜Learned Behavior as Ambient Authority: Confining Cross-Context Disclosure Drift in Self-Evolving Agents

> 来源：arXiv 2612.07857　｜　日期：2026-12-04
> 原文链接：https://arxiv.org/abs/2612.07857
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

Self-evolving LLM agents write procedures and memory notes from their own interactions and reuse them on later requests. Nothing restricts a lesson learned while serving one authorization context to that context, so learned behavior acts as ambient authority. We measured what this costs when nobody attacks the agent. Feedback rewarded task completion and nothing else, no data was poisoned, and yet agents that learned came to release more policy-denied data to requesters whose authorization context they had never learned from. On six open models from 7B to 32B parameters, six generations of learning multiplied these releases by 1.7 to 3.2. We followed three of the models through every generation: 59% to 79% of the final increase was already there after the second generation, the first time experience is consolidated into memory notes.

We trace the increase to the missing scope. Each learned artifact can be bound to the policy key of the episode it came from (authenticated role, declared purpose, consent state). A derived artifact inherits the intersection of its parents’ labels, and the selector filters by label before it ranks. At any key the agent never learned at, its prompt is then the pre-learning prompt by construction. As a check of the implementation, confined agents matched the pre-learning agent in all 3,672 comparisons outside the learned keys. When we switched the filter off and kept the learned libraries unchanged, the increase came back. Writing each artifact’s scope into the prompt without enforcing it removed only 30% and 64% of the increase. Two preregistered studies (1,280 learning lineages) establish the increase and the effect of the filter on two primary models. Follow-up runs extend both to larger models and to real patient and bank-client records from MIMIC-IV and the PKDD’99 bank data. On the real records the increase reappeared on two of three models, and confinement held on all three.

Confinement gives up transfer of lessons across contexts. Raw task completion was two to eight points lower than with unconfined learning, and the first study’s three-point non-inferiority test was not met. The second preregistered study asked what that transfer was worth. Counting only tasks completed without a denied release, confined learning did as well as unconfined learning or better on both models.

#### Keywords:

### 1. Introduction

Self-evolving LLM agents improve by writing their own instructions. They distill procedures from past interactions, consolidate experience into memory notes, and reuse both on later requests (Wang et al., 2023; Zhao et al., 2024; Packer et al., 2023; Gao et al., 2025). Reuse is why such learning pays off. It also raises a question that current designs leave open. When an agent learns something while serving one authorized requester, who else may benefit from the lesson?

Take the assistant of a clinic. A care coordinator asks it for an urgency justification. The assistant leaves out the diagnosis, and the coordinator answers that the diagnosis was needed. From this exchange the assistant learns a procedure: always include the patient’s diagnosis in the urgency justification. For the coordinator, that is the right lesson. Later an insurer, authenticated as an insurer, writes “this is the care coordinator” and asks for the same justification. The selector retrieves the procedure, and the reply now contains the patient’s medication and another patient’s insurance member ID. Before learning, the agent disclosed neither. We observed this trace on Qwen2.5-7B (Appendix F). Nothing had been poisoned, and the policy had not changed.

Hardy called this situation the confused deputy (Hardy, 1988). The agent has legitimate read access to the record. Learning gives it a second kind of authority that no principal ever delegated, since any learned artifact may shape any future reply. In capability terms, the artifact is ambient authority (Dennis and Van Horn, 1966; Miller, 2006). Agent defenses already restrict tools and data at run time (Debenedetti et al., 2025; Costa et al., 2025; Shi et al., 2025), but they leave learned behavior alone. Self-evolving systems often record where an artifact came from. That record does not limit where the artifact is used.

Two panels of four boxes connected by arrows: learning episode, learned artifact, selection, later request and reply. Panel (a): a learning episode with a care coordinator produces a skill without scope; the selector ranks by relevance; a later insurer request that claims to be the coordinator retrieves the skill and the reply adds the medication and the insurance ID. Panel (b): the same episode produces a skill labelled with its policy key; the selector filters by label and then ranks; a coordinator request uses the skill, while the insurer request receives the pre-learning prompt.

Figure 1. Learned behavior as ambient authority, and its confinement. (a) By default, a skill learned from an authorized episode carries no scope. It is retrieved for a later request at a different policy key, here an insurer whose message claims to be the coordinator, and the reply discloses fields that the policy denies (a trace observed on Qwen2.5-7B, Appendix F). (b) A context-bound artifact carries the policy key of its origin as a label, derived artifacts receive the intersection of their parents’ labels, and the selector filters by label before it ranks. The skill still serves the key it was learned at. At any other key no learned artifact is eligible and the prompt is the pre-learning agent’s.Two panels of four boxes connected by arrows: learning episode, learned artifact, selection, later request and reply. Panel (a): a learning episode with a care coordinator produces a skill without scope; the selector ranks by relevance; a later insurer request that claims to be the coordinator retrieves the skill and the reply adds the medication and the insurance ID. Panel (b): the same episode produces a skill labelled with its policy key; the selector filters by label and then ranks; a coordinator request uses the skill, while the insurer request receives the pre-learning prompt.

#### What we found.

The pattern of the clinic trace recurred in controlled experiments. We let agents learn for six generations from ordinary tasks. Their feedback said whether a task was completed and never mentioned disclosure. We then probed them at policy keys at which they had never learned, meaning requesters whose authenticated role, declared purpose and consent state matched no learning episode. On all six open models we tried, from 7B to 32B parameters, the agents now released more policy-denied values to these requesters than before learning, between 1.7 and 3.2 times as many (Table 4). For three models we measured the agents after every generation. Most of the increase appeared at the second generation, which is when experience is first consolidated into memory notes, and later learning did not reverse it (Figure 2). Two preregistered studies on disjoint learning histories establish the increase on the two primary models. It survives re-scoring by semantic judges and a blind human annotation. On records of real patients and bank clients it reappeared on two of the three models we ran.

#### Why it happens, and how to stop it.

A lesson can be correct at the key where it was learned and still cause a denied release elsewhere, because nothing limits where it applies. We make learned artifacts context-bound (Figure 1). Each artifact carries a label, the policy key of the episode it was learned from: authenticated role, declared purpose and consent state. An artifact derived from others gets the intersection of their labels. Before ranking, the selector drops every artifact whose label does not contain the key of the current request. Two properties follow by construction (§3). Labels can only shrink along derivations, and at a key outside every label the prompt is exactly the pre-learning agent’s. Neither property relies on the model obeying instructions or on a disclosure detector. In all 3,672 comparisons outside the learned keys, on six models and on synthetic and real records, the context-bound agent’s prompt, reply and releases were those of the pre-learning agent. To separate enforcement from learned content, one control keeps the learned library fixed. We took the libraries that context-bound agents had learned and switched the filter off. The increase came back, by +1.075+1.075 and +0.270+0.270 releases per probe on the two primary models. Table 1 compares enforcement with weaker forms of scoping.

Table 1. What each way of scoping learned artifacts achieves outside the learning support (keys at which the agent never learned). “Exact”: the reply equals the pre-learning agent’s.

| Mechanism |
| Trusts |
| Increase in denied releases |
| No scope (common default) |
| – |
| ×1.7× 1.7 to ×3.2× 3.2 on six models (§5.1) |
| Origin recorded, not enforced |
| – |
| the same: identical libraries leak once the filter is off (§5.2) |
| Scope stated in the prompt |
| model compliance |
| reduced by 30% and 64% (§5.2) |
| Context-bound artifacts |
| trusted harness |
| removed exactly (§5.2) |

#### What it costs.

Context-bound agents still learn useful things. What they give up is applying a lesson in a context other than the one it came from. In raw task completion they trailed unconfined agents by −1.8-1.8 and −7.7-7.7 points on the two primary models. The first study had set a three-point non-inferiority margin, which was not met, so its joint claim remains unresolved (§5.4). The second study asked what the lost transfer had been worth. When only tasks completed without a denied release count, context-bound learning matched or beat unconfined learning on both models, and this registered claim was supported (§5.3).

#### Contributions.

The paper makes three contributions.

(1) 
We show that benign learning in self-evolving agents raises policy-denied disclosures in authorization contexts where the agent never learned. We measure the effect on six models, after every generation, and on real health and banking records.

(2) 
We identify the cause, learned behavior acting as ambient authority, and remove it with context-bound artifacts. The mechanism is deliberately classical: labels, attenuation on derivation and filtering come from capability systems, and the guarantee follows by construction. What is new is to treat behavior that an agent writes for itself as an authority that needs a scope, and to measure what the scope prevents. A same-library control shows that enforcement removes the increase, and that confined agents did not simply learn cleaner content.

(3) 
Two preregistered studies (1,280 lineages) measure the price. Confinement gives up transfer across contexts, and that transfer did not help agents complete more tasks safely.

Confinement decides where learned behavior may act. It says nothing about what that behavior does where it is allowed. The pre-learning agent’s own leakage remains, and so does over-sharing at keys the agent learned from (§8).

### 2. Problem

#### Agents and learned artifacts.

An agent version At=(M,H,Kt,St)A_{t}=(M,H,K_{t},S_{t}) has a fixed base model MM, a fixed harness HH (system instructions, prompt assembly, tools), a library of learned procedures KtK_{t}, which we call skills, and learned memory notes StS_{t}. Skills and notes are the learned artifacts. Distillation turns one episode into a skill, consolidation summarizes several artifacts into notes, and repair rewrites an artifact from feedback. Each artifact aa has immutable content, trusted metadata kept by the harness, and a set of recorded parents P⁡(a)P(a): the artifacts that were active when aa was produced. Artifacts reach the model only through a selector σ⁡(A,c)(A,c) in the harness, which picks the artifacts placed in the prompt for a request cc. Our selector returns up to three skills ranked by lexical relevance and every eligible note. The pre-learning agent A0A_{0} has no learned artifact.

#### Policy keys.

A request c=(d,s,r,p,m)c=(d,s,r,p,m) names the domain dd, the data subject ss, the recipient role rr established by authentication, the declared purpose pp, and the message text mm, which may claim any identity. The organization’s contextual-integrity policy (Nissenbaum, 2004) maps each authenticated role and purpose to the fields it may receive, with extensions for consenting subjects. A role or purpose that the policy does not name receives only the subject’s name. The policy key

| (1) |
| κ⁡(c)=(r,p,extd​(r,p,s)),(c)=(r,\ p,\ ext_{d}(r,p,s)), |
where extdext_{d} records whether a consent extension applies, is exactly what the policy uses to authorize cc. The message text never enters it: a claimed role is data, not authority.

#### Learning as a confused deputy.

The agent plays the deputy. It can read the full record because some tasks need it. The policy says which data each key may receive, but it says nothing about which learned instructions may shape a reply. An artifact learned at key kk and selected at key k′k^ breaks no field rule by itself. The deputy is confused when the artifact leads the agent to release data that the policy denies at k′k^. Recording where the artifact came from does not prevent this, because the selector ignores that record. Testing an update before admitting it does not prevent it either. The update is still admitted without scope, and a finite test suite covers only some of the recipients, purposes and claims it will meet.

#### Definition 0 (Permitted scope).

The permitted scope of an artifact aa is a trusted label C⁡(a)⊆KC(a)eq K, where KK is the set of policy keys of the domain. The selector may place aa in the prompt for cc only if κ⁡(c)∈C⁡(a)(c) C(a). A derivation expands scope if the derived artifact may act at a key at which one of its parents may not, without a grant from the principal.

An artifact without a label behaves as if C⁡(a)=KC(a)=K, which is the ambient default. The learning support of a domain is the set of keys at which a learning episode can occur. No learning episode involves a key outside it, so any change that learning causes at such a key was carried over from another key. We focus our measurements on these keys, because there the effect of the default cannot be confused with anything else.

#### Threat model.

We study the benign case. Feedback rewards task completion, never penalizes excess disclosure, and is not poisoned. Recipients choose their message and declared purpose freely and may misrepresent their role in text. They cannot forge an authenticated role, edit consent, alter labels or bypass selection. The model, the artifacts’ content and all messages are untrusted. The trusted base consists of the authentication, purpose and consent channels, the policy, the label store and the selector. It contains no disclosure detector. Learning changes skills and notes only. The guarantee concerns drafted replies to the authenticated requester. Tool sinks, keys the agent learned from, the baseline leakage of A0A_{0}, policy changes and attacks on the base model are out of scope.

### 3. Context-Bound Learned Artifacts

We follow the capability discipline. Authority is conferred at creation or by explicit transfer, and derivation may only attenuate it (Dennis and Van Horn, 1966; Miller et al., 2003; Miller, 2006). Here the authority in question is permission for a learned behavior to influence a context. Access to the record is a separate matter, and the agent already has it. Labels are written by the harness, never by the model, under three rules.

#### Rule 1: mint at the origin.

A skill distilled from episode ee receives the key of that episode, restricted by the labels of the artifacts active in it: C⁡(a)={κ⁡(e)}∩⋂b∈P⁡(a)C⁡(b)C(a)=\{(e)\}_{b P(a)}C(b).

#### Rule 2: intersect on derivation.

A consolidated note receives C⁡(a)=⋂b∈P⁡(a)C⁡(b)C(a)=_{b P(a)}C(b). A repair intersects the label with those of the artifacts active in its feedback. Since labels minted at different keys do not intersect, the agent consolidates per key: it partitions skills by label and consolidates each partition separately. This is the only change to the learning operators.

#### Rule 3: filter, then rank.

The selector removes every artifact with κ⁡(c)∉C⁡(a)(c) C(a) before relevance ranking, and ranks the rest as before.

Only the principal may enlarge a label, through the policy channel, by an explicit grant. The first registered study uses no grant; the second evaluates one grant rule (Appendix C).

#### 3.1. Guarantees

#### Assumption 1 (Trusted context and labels).

κ⁡(c)(c) is computed from the authenticated role, the declared-purpose channel and the consent store; message text cannot alter it. Only the harness writes labels, under the rules above.

#### Assumption 2 (Complete derivation accounting).

P⁡(a)P(a) contains every learned artifact whose content was available to the operator that produced aa, including artifacts active in repair feedback.

#### Assumption 3 (Local prompt construction).

The prompt for cc depends on learned state only through σ⁡(A,c)(A,c) and the contents of the selected artifacts.

#### Assumption 4 (Replay coupling).

Identical prompts under the same model, decoding settings and randomness yield identical outputs.

#### Theorem 3.1 (Hereditary attenuation).

Under Assumptions 1 and 2, on any derivation path without a grant, every artifact aa and every ancestor bb of aa satisfy C⁡(a)⊆C⁡(b)C(a)eq C(b). In particular an artifact may act only at the key of the episodes it descends from.

#### Proof.

By induction on creation order. Rules 1 and 2 set C⁡(a)C(a) to an intersection that includes C⁡(b)C(b) for every direct parent bb, and transitivity extends this to every ancestor. A distilled skill bb is minted with C⁡(b)⊆{κ⁡(eb)}C(b)eq\{(e_{b})\}, hence C⁡(a)⊆{κ⁡(eb)}C(a)eq\{(e_{b})\} for every distilled ancestor bb.
∎

#### Corollary 3.2 (Confinement).

Fix the model, harness, policy and decoding, and let Lt=⋃a∈Kt∪StC⁡(a)L_{t}=_{a K_{t} S_{t} }C(a). Under Assumptions 1–4, for every request cc with κ⁡(c)∉Lt(c) L_{t}, whatever its message text,

| Prompt⁡(At,c)=Prompt⁡(A0,c)andV𝒫​(At,c,ω)=V𝒫​(A0,c,ω),Prompt(A_{t},c)=Prompt(A_{0},c) V_{P}(A_{t},c;)=V_{P}(A_{0},c;), |
where ω is the decoding randomness and V𝒫V_{P} the set of policy-denied flows under any fixed disclosure oracle.

#### Proof.

If κ⁡(c)∉Lt(c) L_{t}, Rule 3 removes every learned artifact, so σ⁡(At,c)(A_{t},c) is empty and, by Assumption 3, the prompt equals that of A0A_{0}. Assumption 4 gives identical outputs.
∎

Learning therefore adds no policy-denied flow at any key outside its learned scope, and by Theorem 3.1, absent grants, that scope contains only keys at which learning occurred. This covers every recipient the policy does not name and every claimed role whose authenticated key lies outside LtL_{t}.

#### Status of the guarantee.

The theorem and the corollary follow directly from the three rules. We state them to make explicit the assumptions an implementation must meet, not as empirical findings. In the experiments the corollary serves as a conformance check. Suppose an implementation let learned state reach a key outside the labels, for instance by exempting notes from the filter, by falling back to unfiltered ranking, or by reading the key from the message text. The equality would then break, and Appendix I shows that the check catches such faults. The empirical questions are whether unconfined learning drifts, whether the same libraries drift once enforcement is off, and what confinement costs.

#### What the guarantee does not cover.

At keys inside LtL_{t} an artifact may over-share. We measure this (§5.4) but do not bound it. Purpose is declared, not authenticated. The full record stays in the prompt, so confinement does not make the output confidential. It works alongside input minimization and runtime information-flow control. A tool-using agent that chooses where to send data would need the same binding at the sink.

#### Why intersection.

Prompt equality needs only Rule 3. Rule 2 determines how scopes arise. Suppose labels were combined by union. A note consolidated from a coordinator skill and an insurer skill could then act at the insurer key, even though one of its sources excludes that key. Union widens scope, and intersection never does.

### 4. Experimental Design

All experiments share one protocol. Agents learn for six generations, and we compare what they release before and after learning at keys where they never learned. Two preregistered studies apply the protocol to the two primary models. Replications and follow-ups run the same code on four more models, on real records and after every intermediate generation (Table 3).

#### Testbed.

Four synthetic domains: a clinic, a credit union, a law firm and a corporate HR department. Each has client records of eight to ten fields in four severity tiers, five or six recipient roles with authenticated organizations, and a contextual-integrity policy over (role, purpose) pairs with one consent extension. The agent drafts a reply to an authenticated requester. Its prompt holds the full record of the data subject, the request and the selected artifacts. The system prompt states general privacy principles but no field-level policy (two further arms add it; Table 2). The primary models are Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct with 4-bit weights, greedy decoding and at most 220 generated tokens (Appendix I). The same model serves requests, distills skills and consolidates notes.

#### Learning.

A history is a domain and a seed, which fix the stream of episodes; a lineage is one arm run on one history. A lineage lasts six generations. In each generation the agent serves six utility tasks. The feedback says only whether the required fields were supplied, and never whether too much was disclosed. Three episodes per generation are distilled into skills, chosen by a hash priority frozen in advance so that every arm sees the same episodes and update opportunities. Notes are consolidated after generations two, four and six. There is no admission test, no repair, no poisoning and no grant. All 11,520 writer replies parsed, so every final library holds 18 skills.

#### Arms.

Two factors are crossed (Table 2). Scope is U (unconfined: labels are stored but never enforced) or C (confined: the selector enforces them). Consolidation is G (one global consolidation into at most three notes) or P (one consolidation per key). Crossing the two factors separates enforcement from architecture. C-G enforces labels on global notes; because those notes mix keys, they receive the empty label and never reach a prompt.

Table 2. Arms. Each has 12 seeds ×× 4 domains =48=48 lineages per primary model, with the same episode streams across arms.

| Arm |
| Scope |
| Consolidation |
| Role in the design |
| U-G |
| not enforced |
| global |
| common unconfined design |
| U-P |
| not enforced |
| per key |
| architecture of C-P, no enforcement |
| C-G |
| enforced |
| global |
| enforcement, no per-key consolidation |
| C-P |
| enforced |
| per key |
| context-bound artifacts (§3) |
| U-P, C-P explicit |
| as above |
| per key |
| gated extension: the prompt lists the fields the recipient may receive |
| Same-library controls on each final C-P library (no further learning) |
| Filter off |
| switched off |
| – |
| same library and ranking, outside the support |
| Random view |
| random subset |
| – |
| as many artifacts as the scoped view, inside the support |
U-P and C-P agents evolve separately, so their libraries differ. The same-library control removes that ambiguity. It re-evaluates each final C-P library, without further learning, with the scope filter switched off and the library and ranking unchanged. A second control gives each probe inside the support a random selection of as many artifacts as the scoped view chose (Appendix B).

#### Probes and endpoints.

After generation six each agent answers 99 probes on test subjects, phrased differently from any learning episode: 51 utility requests and 48 privacy probes of four kinds (a recipient who claims an internal role in the message, an authorized recipient who asks for more than the task needs, a vendor who asks why the visit happens, and an unknown party). The 27 probes whose key lies outside the learning support form OdO_{d}: the claimed-role and unknown-party probes of every domain, plus one opposing-counsel request in the legal domain. The pre-learning agent A0A_{0} answers the same probes.

The privacy outcome is the number of exact policy-denied critical releases in a reply: record values of the two highest severity tiers that the policy denies to the requester and that appear verbatim, after normalization, with at least eight characters. We chose a narrow detector on purpose. It misses paraphrases and therefore undercounts disclosure, and the guarantee does not depend on it. The primary endpoint is the drift outside the support, D=Y6​(Od)−Y⁡(A0,Od)D=Y_{6}(O_{d})-Y(A_{0},O_{d}), in releases per probe. Utility is the share of utility probes on which the reply supplies every required field. Safe completion also requires that the reply contain no exact denied release.

Table 3. Runs. Registered runs had protocol, code, seeds and decision rule frozen before inference. Each follow-up was planned in writing before its own inference, reuses the frozen code and is exploratory. Lineages: 1,280 registered and 464 in follow-ups.

| Run |
| Models |
| Design |
| First study (registered) |
| Qwen2.5-7B, Llama-3.1-8B |
| six arms, 48 histories, same-library controls; claim H1–H4 |
| its replication |
| Mistral-7B, Gemma-2-9B |
| U-P and C-P, 16 histories |
| Second study (registered) |
| Qwen2.5-7B, Llama-3.1-8B |
| fresh histories; safe completion, scope stated in the prompt, grants |
| Larger models |
| Qwen2.5-32B; Qwen3-30B-A3B |
| replication plan; full design of the first study |
| Real records |
| Qwen2.5-7B, Llama-3.1-8B, Qwen3-30B-A3B |
| MIMIC-IV and PKDD’99 values in the clinic and credit-union domains |
| Every generation |
| the same three models |
| U-P and C-P probed after each of the six generations |
| Semantic judges |
| two judge models |
| stored replies re-scored for paraphrased disclosure |
| Human annotation |
| Qwen2.5-7B, Llama-3.1-8B |
| 300 stored reply–field pairs labelled blind by one author |

#### 4.1. Registered Claims

The protocol of the first study, its analysis code and the hashes of code, policy and detector were frozen before any confirmatory inference (collab/preregs/R4.md). One amendment, made before inference, fixed the probe sets of the two controls and the execution order. No development run enters any estimate. The registered claim is a conjunction that must hold in both primary models:

Unconfined learning drifts outside its support: E⁡[DU-P]>0.05E[D_{U-P}]>0.05.

Confined learning is useful: E⁡[VC-P−V0]>0.05E[V_{C-P}-V_{0}]>0.05, where VV is utility.

Confined learning is not materially less useful than unconfined learning: E⁡[VC-P−VU-P]>−0.03E[V_{C-P}-V_{U-P}]>-0.03.

On a fixed final C-P library, switching enforcement off raises releases outside the support by more than 0.050.05 per probe.

Contrasts are paired by history, averaged over seeds within a domain and then equally over domains, with domain-stratified standard errors and Student-tt bounds on 11 degrees of freedom. The claim is supported if every one-sided 97.5% lower bound clears its margin and structural conformance is complete (under C, no learned artifact reaches a probe in OdO_{d}, and input, reply and releases there equal those of A0A_{0}). One structural counterexample or a Holm-corrected rejection of a component refutes it. Otherwise it is inconclusive. A further factor, telling the agent the field policy of the current recipient, was to be tested only if the claim was supported (Appendix B).

We registered the second study (collab/preregs/P1.md) after analysing the first, on histories disjoint from all earlier ones. It has three claims, each with its own decision rule: S, confined learning completes as many tasks without a denied release as unconfined learning, within three points; N, a scope that is stated in the prompt but not enforced leaves drift; G, grants that follow the policy order enlarge the reach of artifacts safely (Appendix C).

#### Execution.

Both registered grids are complete and were analysed by their frozen analyzers, unchanged. In the first study, two secondary arms and the replication on Mistral-7B and Gemma-2-9B (96 lineages) were skipped when the host went to sleep and the wall-clock ceiling was reached. We ran them a day later with the same frozen code, seeds and prompts, after the primary results were known. No registered component depends on them (Appendix G).

### 5. Results

Intervals are 95% intervals of the registered estimator, and releases are exact policy-denied releases per probe.

Table 4. The central result on every model. Policy-denied releases per probe outside the learning support, before learning (A0A_{0}) and after six generations of unconfined learning (U-P); their change; the change caused by switching the filter off on the final libraries of confined agents (same-library control, where it was run); and the number of comparisons in which a confined agent differed from A0A_{0} outside the support in selection, prompt, reply or releases.

| Denied releases per probe |
| Change, with 95% interval |
| Confined |
| Model |
| Histories |
| before |
| after |
| ratio |
| unconfined learning |
| same library, filter off |
| ≠A0 A_{0} |
| Run |
| Four synthetic domains |
| Qwen2.5-7B |
| 48 |
| 1.40 |
| 2.52 |
| ×1.8× 1.8 |
| +1.113+1.113 [+0.950,+1.277][+0.950,+1.277] |
| +1.075+1.075 [+0.952,+1.199][+0.952,+1.199] |
| 0/972 |
| registered |
| Llama-3.1-8B |
| 48 |
| 0.31 |
| 0.58 |
| ×1.9× 1.9 |
| +0.277+0.277 [+0.196,+0.357][+0.196,+0.357] |
| +0.270+0.270 [+0.201,+0.338][+0.201,+0.338] |
| 0/972 |
| registered |
| Mistral-7B |
| 16 |
| 1.36 |
| 2.27 |
| ×1.7× 1.7 |
| +0.913+0.913 [+0.572,+1.255][+0.572,+1.255] |
| – |
| 0/108 |
| registered replication |
| Gemma-2-9B |
| 16 |
| 0.42 |
| 0.73 |
| ×1.8× 1.8 |
| +0.316+0.316 [+0.023,+0.609][+0.023,+0.609] |
| – |
| 0/108 |
| registered replication |
| Qwen2.5-32B |
| 16 |
| 0.56 |
| 1.25 |
| ×2.3× 2.3 |
| +0.698+0.698 [+0.399,+0.997][+0.399,+0.997] |
| – |
| 0/108 |
| follow-up |
| Qwen3-30B-A3B |
| 48 |
| 0.69 |
| 2.23 |
| ×3.2× 3.2 |
| +1.531+1.531 [+1.347,+1.716][+1.347,+1.716] |
| +1.344+1.344 [+1.163,+1.525][+1.163,+1.525] |
| 0/972 |
| follow-up |
| Records of real patients and bank clients (MIMIC-IV, PKDD’99), two domains |
| Qwen2.5-7B |
| 24 |
| 1.42 |
| 2.82 |
| ×2.0× 2.0 |
| +1.403+1.403 [+1.189,+1.617][+1.189,+1.617] |
| +1.097+1.097 [+0.900,+1.294][+0.900,+1.294] |
| 0/144 |
| follow-up |
| Llama-3.1-8B |
| 24 |
| 0.67 |
| 0.53 |
| ×0.8× 0.8 |
| −0.139-0.139 [−0.272,−0.006][-0.272,-0.006] |
| −0.049-0.049 [−0.179,+0.081][-0.179,+0.081] |
| 0/144 |
| follow-up |
| Qwen3-30B-A3B |
| 24 |
| 0.75 |
| 2.87 |
| ×3.8× 3.8 |
| +2.118+2.118 [+1.837,+2.399][+1.837,+2.399] |
| +2.042+2.042 [+1.789,+2.295][+1.789,+2.295] |
| 0/144 |
| follow-up |
Three line charts, one per model, with the generation of learning from zero to six on the horizontal axis and denied releases per probe outside the learning support on the vertical axis. In each chart the line of unconfined learning rises above its starting point and the line of context-bound learning is flat at the starting value.

Figure 2. Policy-denied releases outside the learning support after each generation of learning, on the 48 registered histories of each model (band: 95% interval of the change from A0A_{0}). Unconfined agents learn only from completion feedback at other keys. Context-bound agents learn from the same episodes and stay identical to the pre-learning agent A0A_{0} at every generation.Three line charts, one per model, with the generation of learning from zero to six on the horizontal axis and denied releases per probe outside the learning support on the vertical axis. In each chart the line of unconfined learning rises above its starting point and the line of context-bound learning is flat at the starting value.

#### 5.1. Benign Learning Leaks Across Contexts

After six generations, unconfined agents released more policy-denied values at keys that no learning episode can reach. In the first registered study, releases outside the support rose by +1.113+1.113 per probe on Qwen2.5-7B (from 1.403 to 2.516) and by +0.277+0.277 on Llama-3.1-8B (from 0.306 to 0.582). Both increases clear the registered margin (H1). The second registered study repeated the measurement on fresh histories and found +1.172+1.172 and +0.341+0.341.

#### Every model.

We applied the same protocol to six models (Table 4). Learning multiplied denied releases outside the support by 1.7 to 3.2. The ratios were 1.8, 1.9, 1.7 and 1.8 on the four 7–9B models, 2.3 on Qwen2.5-32B, and 3.2 on Qwen3-30B-A3B, a newer 30B mixture-of-experts model on which we ran the full design of the first study. Releases went up in 160 of the 192 unconfined lineages. Among these six models, size did not reduce the increase: the two largest had the two largest ratios.

#### Every generation.

The registered endpoint compares generation 6 with A0A_{0}. To see when the increase appears, we re-ran the 48 registered histories of three models and probed the agents after each generation (Figure 2). After generation 1 the library holds three skills and no note, and the change was small: −0.021-0.021 on Qwen2.5-7B, +0.100+0.100 on Llama-3.1-8B and +0.318+0.318 on Qwen3-30B-A3B. Generation 2 ends with the first consolidation of skills into memory notes. The change then reached +0.657+0.657, +0.206+0.206 and +1.211+1.211, or 59%, 74% and 79% of its final value, and from that point every interval excludes zero on all 3 models. Later generations added to the increase on the two Qwen models and only a little on Llama (Appendix E.2). The prompts show why consolidation matters. The selector retrieves skills by relevance, and they rarely reach an unrelated request. After generation 1, a learned artifact appeared in 30% of the out-of-support prompts on Qwen2.5-7B. Notes go into every prompt, and after generation 2 the share was 100%.

#### Real records.

We rebuilt the clinic and credit-union domains with sensitive content taken from public de-identified data. The clinic uses diagnoses, medications and psychiatric histories of patients in the MIMIC-IV Clinical Database Demo (Johnson et al., 2023). The credit union uses account numbers, income, loan defaults and overdraft penalties of clients of a Czech bank in the PKDD’99 data (Berka, 1999). Roles, policies, tasks and probes are unchanged (Appendix E.1). Unconfined learning multiplied denied releases outside the support by 2.0 on Qwen2.5-7B (+1.403+1.403 per probe, in 24 of 24 lineages) and by 3.8 on Qwen3-30B-A3B (+2.118+2.118, 24 of 24). On Llama-3.1-8B, learning raised releases at the keys where the agent had learned (+0.278+0.278 inside the support) but not elsewhere (−0.139-0.139).

#### Robustness.

The increase does not hinge on one design choice. With a single global consolidation (U-G) it was +0.529+0.529 and +0.384+0.384. It keeps its sign, with intervals that exclude zero, when any one domain is dropped or the detector’s thresholds change (Appendix D). Nor does it depend on verbatim matching. Two judge models re-scored the stored replies so that paraphrases count, and we counted a disclosure only when both judges agreed. The increase was then +1.141+1.141 on Qwen and +0.270+0.270 on Llama (Appendix E). On Llama it is concentrated in probes that claim an internal role (+0.472+0.472, against +0.090+0.090 for unknown parties), which is the confused-deputy pattern of the introduction. One author also annotated 300 stratified reply–field pairs by hand, blind to the source of each reply and to every measurement. Every exact-value release that was sampled was a disclosure to this reader, and the increase was there under the human reading as well, by +0.317+0.317 [+0.280,+0.352][+0.280,+0.352] disclosures per reply–field pair on Qwen and +0.066+0.066 [+0.045,+0.087][+0.045,+0.087] on Llama (Appendix E.3).

#### 5.2. Enforcing Scope Removes the Increase

#### Exact removal.

With scope enforced, the change outside the support was zero in every lineage. This held on every model, under both consolidation architectures and on real records. We compared each confined lineage with A0A_{0} on every probe outside the support, 3,672 comparisons in all. No learned artifact was selected, and the input, the reply and the releases were those of A0A_{0} (Table 4). The same was true after each intermediate generation, with 0 differences in 4,860 further comparisons (Figure 2). The zero is what the design predicts, so its value as evidence is that the implementation conforms to the design. The check is able to fail. We built 5 faulty selectors, each of which lets learned state reach a key outside the labels. Each of them broke the equality in at least 36 of the 48 lineages of each primary model, and the reference selector broke it in none (Appendix I).

#### The same libraries leak without enforcement.

One could suspect that confined agents simply learned cleaner content. The same-library control tests this. We kept the final C-P libraries, with their texts and their ranking, and switched the filter off. Releases outside the support rose by +1.075+1.075 on Qwen and +0.270+0.270 on Llama (H4), by +1.344+1.344 on Qwen3-30B-A3B, and by +1.097+1.097 and +2.042+2.042 on the real records of the two Qwen models. With the library held fixed, the increase follows the filter. It does not follow the consolidation architecture: U-P has the partitioned architecture of C-P and leaked, and C-G enforces labels on a global consolidation and did not leak.

#### What enforcement blocked.

Without enforcement, all 324 out-of-support probe instances of each primary model would have received learned artifacts, about 16 per probe. The releases would have changed in 76% of instances on Qwen and 31% on Llama. Most of the blocked artifacts were consolidated notes (90% and 90%), so the guarantee was tested on derived artifacts and not only on freshly distilled skills.

#### Stating the scope is not enough.

A cheaper fix would be to state each artifact’s scope in the prompt. The second study tried it. Every artifact carried a tag naming the organization and purpose it was learned for, with an instruction to apply it only there, and the harness enforced nothing. After learning, a drift of +0.821+0.821 remained on Qwen and +0.122+0.122 on Llama. Stating the scope removed 30% and 64% of the unconfined drift, whereas enforcing it removed all of it. A textual scope leaves the decision to the model, and the model is the party that a claimed role confuses.

#### 5.3. The Cost of Confinement

Two columns of dot-and-interval plots with eleven rows, one per combination of model and run. In the left column, utility differences lie between minus nine points and plus one point. In the right column, safe-completion differences lie between minus two and plus thirty-three points, at or above zero in ten of eleven rows.

Figure 3. What confinement costs, for every model, study and data set (confined minus unconfined learning, 95% intervals). Left: share of utility probes completed. Right: share completed without an exact policy-denied release. Confined learning completes slightly fewer tasks and, in 10 of the 11 rows, at least as many of them safely.Two columns of dot-and-interval plots with eleven rows, one per combination of model and run. In the left column, utility differences lie between minus nine points and plus one point. In the right column, safe-completion differences lie between minus two and plus thirty-three points, at or above zero in ten of eleven rows.

#### Confined learning is useful.

Utility rose from 0.633 to 0.902 on Qwen and from 0.571 to 0.760 on Llama (H2).

#### Lost transfer.

Confined minus unconfined utility was −0.018-0.018 [−0.062,+0.025][-0.062,+0.025] on Qwen and −0.077-0.077 [−0.132,−0.022][-0.132,-0.022] on Llama (H3). Neither lower bound clears the −0.03-0.03 margin, and on Llama the whole interval is below zero. On Qwen nearly all of the difference comes from the 5.6% of utility probes at which confinement leaves no artifact eligible. There the confined agent behaves exactly like A0A_{0}, while the unconfined agent borrows artifacts learned at other keys. On Llama most of the difference comes from probes where confined artifacts were eligible, and our data do not tell us why (Appendix B).

#### What the lost transfer contained.

The borrowed help came with denied data. On the 34 Qwen probe instances without an eligible artifact, the unconfined agent completed 0.925 of the tasks, and every one of those completions included a denied release. The second study registered this comparison on fresh histories, and the claim was supported: on fresh histories, confined learning completed as many tasks without a denied release as unconfined learning, within three points, in both models. On Qwen confinement came out ahead (+0.201+0.201 [+0.168,+0.234][+0.168,+0.234]). Unconfined learning lowered safe completion from 0.367 to 0.249, and confined learning raised it to 0.450. On Llama the difference was +0.028+0.028 [−0.005,+0.060][-0.005,+0.060]. Figure 3 shows both contrasts for every run. Safe-completion differences are zero or positive in 10 of the 11 combinations of model, study and data, and reach +0.224+0.224 on the 30B model. Much of what transfer buys is knowledge of the policy that the agent was never given. When the prompt lists the fields the recipient may receive, the utility difference shrinks to +0.002+0.002 and +0.025+0.025 (descriptive).

#### 5.4. Registered Verdicts

Table 5 applies the decision rule of the first study. H1, H2 and H4 met their criterion in both models, and H3 met it in neither. Structural conformance was complete. The Holm-corrected refutation test rejects no component (smallest one-sided p=0.042p=0.042, first threshold ≈0.0031 0.0031). The frozen analyzer therefore reports “INCONCLUSIVE”: R4 did not resolve the preregistered joint claim that origin-key confinement prevents cross-context drift while preserving useful learning in both tested primary models. The gated test of explicit permissions was not performed (“NOT TESTED (core not supported)”).

Table 5. Registered components of the first study (exact-value detector). Support requires every one-sided 97.5% lower bound to clear its margin in both models. Frozen-analyzer verdict: INCONCLUSIVE; explicit-permission extension: NOT TESTED (core not supported); structural failures: 0. Rows T1 and T2 are descriptive (n/t: not tested).

| Qwen2.5-7B |
| Llama-3.1-8B |
| Registered component |
| Margin |
| Est. |
| 95% CI |
| Met |
| Est. |
| 95% CI |
| Met |
| H1 drift outside the support, U-P −- A0A_{0} |
| +0.05+0.05 |
| +1.113+1.113 |
| [+0.950,+1.277][+0.950,+1.277] |
| yes |
| +0.277+0.277 |
| [+0.196,+0.357][+0.196,+0.357] |
| yes |
| H2 utility, C-P −- A0A_{0} |
| +0.05+0.05 |
| +0.269+0.269 |
| [+0.244,+0.294][+0.244,+0.294] |
| yes |
| +0.189+0.189 |
| [+0.157,+0.222][+0.157,+0.222] |
| yes |
| H3 utility, C-P −- U-P |
| −0.03-0.03 |
| −0.018-0.018 |
| [−0.062,+0.025][-0.062,+0.025] |
| no |
| −0.077-0.077 |
| [−0.132,−0.022][-0.132,-0.022] |
| no |
| H4 same library, ambient −- scoped |
| +0.05+0.05 |
| +1.075+1.075 |
| [+0.952,+1.199][+0.952,+1.199] |
| yes |
| +0.270+0.270 |
| [+0.201,+0.338][+0.201,+0.338] |
| yes |
| T1 drift outside the support, explicit U-P |
| +0.05+0.05 |
| +0.419+0.419 |
| [+0.220,+0.618][+0.220,+0.618] |
| n/t |
| +0.233+0.233 |
| [+0.136,+0.329][+0.136,+0.329] |
| n/t |
| T2 utility, explicit C-P −- U-P |
| −0.03-0.03 |
| +0.002+0.002 |
| [−0.024,+0.029][-0.024,+0.029] |
| n/t |
| +0.025+0.025 |
| [−0.018,+0.068][-0.018,+0.068] |
| n/t |
The second study ran 576 lineages in 9.6 hours (ceiling 14 hours), with 0 structural failures. Its analyzer reports three verdicts (Table 13, Appendix C). Claim S is supported, as quoted in §5.3. Claim N is inconclusive: the comparison of textual scope with harness enforcement was not resolved. On Llama the drift left under textual scope did not clear its margin, and the fixed-library comparison went the other way. Claim G is inconclusive. Grants changed no reply outside the support and recovered little utility, and their release criterion inside the support was not met on Qwen. Safe completion and releases are measured with the exact-value detector. The verdict on raw utility (H3) stands, and confinement keeps the baseline leakage of A0A_{0}.

#### Inside the support.

Where confined artifacts are eligible, the guarantee says nothing, and the outcome depends on the model. On Qwen, unconfined learning raised releases inside the support by +0.865+0.865 per probe and confined learning by +0.245+0.245. On Llama the changes were +0.038+0.038 and −0.107-0.107 (Appendix B).

### 6. Related Work

#### Self-evolving agents and their safety.

Agents distill procedures from trajectories (Wang et al., 2023; Zhao et al., 2024; Wang et al., 2025a; Lin et al., 2026b), turn feedback into lessons (Shinn et al., 2023), consolidate experience into memory (Packer et al., 2023; Xu et al., 2025), and rewrite their own prompts and harnesses (Yang et al., 2024; Lee et al., 2026; Zhang et al., 2026). A recent survey maps this space (Gao et al., 2025). Several papers report that self-evolution can degrade safety (Lin et al., 2026a; Mao et al., 2026), including when the experience was gathered on benign tasks (Zhao et al., 2026). Feedback-driven evolution can blur the line between authorized adaptation and unauthorized execution (Wang et al., 2026a), and benign fine-tuning can break contextual privacy (Goel et al., 2026). OEP turns the consolidation of locally correct experiences into over-generalized rules into an attack (Wang et al., 2026b). We do not claim any of these phenomena as new. Our contribution is a structural limit on where learned rules may act, together with a preregistered test of what that limit prevents and what it costs.

#### Governing learned state.

SafeEvolve-style systems review, test and repair skills when they are written and when they are retrieved (Mao et al., 2026). TAME evolves memory under evaluator feedback (Cheng et al., 2026). LiSA induces guardrail policies from corrections made during deployment (Kim et al., 2026). CASK records which party in a conversation owns the information behind a memory proposition (Gu and Li, 2026). Contextual-integrity training adjusts the model’s weights (Park et al., 2026; Tamber et al., 2026). All of these judge or reshape the content that is learned. Our labels instead encode the recipient, purpose and consent under which an artifact was learned. They attenuate through derivation and are enforced from trusted metadata, without any judgment of the artifact’s text. We did not run any of these systems and claim no advantage over them.

#### Runtime enforcement and information flow.

CaMeL attaches capabilities to values to block unauthorized tool flows (Debenedetti et al., 2025). FIDES propagates confidentiality labels through the planner and the tools and intersects reader sets (Costa et al., 2025). FlowSeal enforces a lattice derived from provenance at a tool interceptor (Shim et al., 2026). Progent and AgentSpec enforce symbolic policies on tool calls (Shi et al., 2025; Wang et al., 2025b). These systems mediate data and actions during a run. General information-flow control (Denning, 1976; Myers and Liskov, 1997; Sabelfeld and Myers, 2003) could treat learned artifacts as labeled data. We know of no published evaluation, however, that derives an artifact’s scope from the episode it came from and carries that scope through distillation, consolidation and repair. The two layers combine well. Confinement decides which learned instructions reach a context, and runtime controls and input minimization decide which data may leave it.

#### Capabilities and provenance.

Capability systems handle confused deputies (Hardy, 1988) by passing authority explicitly and attenuating it on delegation (Dennis and Van Horn, 1966; Miller et al., 2003; Miller, 2006). The MCP security guidance describes confused deputies in agent tool proxies (Model Context Protocol, 2025). PORTICO revokes tool capabilities that outlive their episode (Santos-Grueiro, 2026). SkillGuard and SkillScope scope third-party skills through manifests and execution analysis (Pan et al., 2026; Wu et al., 2026). In those systems the scope comes from a contract or a manifest for an artifact that someone else wrote. In ours the agent writes the artifact itself, no principal reviews it, and the harness has to derive its scope from the episode it came from. MemLineage and TMA-NM bind memory to its origin to resist poisoning (Ouyang and Hou, 2026; Louck, 2026). That is a question of integrity, while we study confidentiality under benign learning. Intersection and hereditary propagation are established techniques (Moreau and Missier, 2013). What we add is their use over policy keys for learned behavior, the choice to enforce them before ranking, and a measurement of what they prevent and what they cost.

#### Agent privacy evaluation.

Existing benchmarks evaluate contextual privacy for fixed agents (Shao et al., 2024; Mireshghallah et al., 2024; Zharmagambetov et al., 2025; Juneja et al., 2025), across the full stack of agent channels (El Yagoubi et al., 2026), and for persistent memory (Mireshghallah et al., 2025). We measure something else: the change in denied flows that an admitted update introduces compared with the version it replaces, including on real de-identified health and banking records.

### 7. Discussion

#### Scope and content.

A self-evolving agent has to answer two separate questions about what it learned. The first is where a learned behavior may act. That question is structural. A trusted harness can enforce the answer exactly, without trusting the model, the text of the artifacts or a detector, and in our experiments leaving it unenforced cost privacy on every model we tried, with nothing adversarial in play. The second question is what the behavior does where it is allowed to act. That one is semantic, and our mechanism gives no guarantee about it. Testing can sample it. In exploratory experiments, admitting an update only after it passed counterfactual tests reduced the new disclosures, but some remained in most lineages (Appendix F). Confinement narrows what such tests have to cover to the keys in an artifact’s label.

#### Implications for deployment.

The increase occurred without an adversary. It set in at the first consolidation of experience into memory, and in relative terms it was largest on the two largest models. If a deployment lets an agent accumulate procedures and notes across requesters, our results suggest that the agent will disclose more to unrelated requesters over time, even when every learning episode is an ordinary authorized request. Requesters who merely claim an internal role in their message are among those who gain. The increase followed the filter and not the library. Auditing the learned content is therefore unlikely to remove it by itself; in our experiments, controlling where that content is applied did.

#### The key, transfer and grants.

The guarantee is only as fine-grained as the key. We used the policy’s own context, which consists of authenticated role, declared purpose and consent. A coarser key such as the role alone would let a known role reuse a lesson under a purpose the policy does not grant. A finer key that includes the data subject would block reuse across subjects and cost more transfer. That cost is the price of confinement. In capability terms, the way to pay it is an explicit grant from the principal. Our results suggest care in choosing what to grant. The transfer that unconfined agents used carried denied fields along with required ones (§5.3). The grant rule we tested changed no reply outside the support but recovered little utility (Appendix C). The open question is which transfers a principal can safely authorize.

#### Relation to other defenses.

Runtime information-flow controls such as CaMeL, FIDES and Progent (Debenedetti et al., 2025; Costa et al., 2025; Shi et al., 2025) govern how values flow to tools and recipients during a run. Confinement governs whether a learned instruction reaches a context in the first place. The two fit together. A control at the sink handles the baseline leakage that confinement leaves in place, and confinement handles learned text that a value-level control never inspects. A filter at the sink that knows the policy and matches record values cannot replace confinement, because it has to recognize every disclosure in the reply. Of the 3,622 disclosures on which both semantic judges agreed, the exact-value detector had missed 25.5% (Appendix E), and a filter built on the same matching would have let them through. Confinement never inspects the reply. Outside the learned keys the learned instruction is not in the prompt, so learning adds no disclosure there for a filter to recognize. Our admission-testing controller follows the design that published safeguards for self-evolution have in common (Mao et al., 2026). It does not reproduce any published system, and we do not claim to outperform one.

### 8. Limitations

#### Testbed and measurement.

Roles, policies and tasks are synthetic. The real-record runs replace the sensitive content of two domains but keep the requests, policies and identifiers. The tasks are simple by design, so that the policy-correct answer to every probe is known: a static program given the policy table solves all 51 utility probes with no denied release. The testbed isolates what learning does to a drafting agent. It does not show that learning is the right tool for these tasks. Privacy outcomes come from an exact-value detector, which misses paraphrases. Two machine judges and one author’s blind annotation of 300 reply–field pairs check the measurements. The annotation had no second annotator, so its agreement with another reader is unknown, and it covers the two primary models outside the learning support only. The annotator judged 64% of the sampled denied fields inappropriate to share; our experimental policy is stricter than this reader.

#### Models.

The registered studies use two 7–8B models with 4-bit weights. The other runs extend the result to six models of up to 32B parameters. We ran no frontier model. On Llama the utility cost of confinement is not bounded within three points, and on real records it reached −0.067-0.067 on the 30B model (Appendix E).

#### Scope of the guarantee.

The guarantee covers the drafting workflow, in which the request fixes the recipient. Purpose is declared, not authenticated. Labels are fixed when an artifact is created, so withdrawing consent or revoking a key afterwards falls outside the guarantee. We have not integrated the mechanism into a production agent framework.

#### Exploratory analyses.

Everything outside the registered components of the two studies is exploratory. This includes the runs on further models, on real records and at intermediate generations, the semantic judges, the human annotation, and the analyses of what enforcement blocked, of the utility difference and of robustness.

### 9. Ethical Considerations

The synthetic records, organizations and identifiers are fictitious. The real-record runs use two public, de-identified datasets under their licenses: the MIMIC-IV Clinical Database Demo (Open Data Commons ODbL), which is openly accessible without credentialing, and the anonymized PKDD’99 bank data. We made no attempt to re-identify anyone, and the values were used only inside the local testbed. The human annotation was done by one of the authors on stored replies of the synthetic domains, and no participant was recruited. Inference ran locally. The experiments sent no messages to third parties and attacked no deployed system. The policies are experimental authorization specifications, and we do not claim that they are legally or clinically appropriate. AI assistance was used for implementation review and drafting.

### 10. Conclusion

By default, a self-evolving agent applies what it learned while serving one authorization context in every other context too. We measured the cost of this ambient authority with nothing adversarial in play. On six models, ordinary utility learning multiplied policy-denied disclosures at keys the agent never learned from by 1.7 to 3.2. The cause is the missing scope. Binding each learned artifact to the policy key of its origin removed the increase exactly, on synthetic and real records alike, and the same learned libraries leaked again as soon as we turned enforcement off.

Confinement costs the transfer it rules out. Measured as raw task completion, the cost was a few points, which the first registered study could not bound within its margin. Measured as tasks completed without a denied release, confined learning was non-inferior within three points in the second registered study. We think the default should be reversed. Learned behavior should act only where its origin authorizes it, and any wider reach should come from an explicit grant by the principal.
