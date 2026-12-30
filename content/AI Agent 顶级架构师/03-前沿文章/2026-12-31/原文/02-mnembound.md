# 原文存档｜MnemBound: Fragment-Faithful, Event-False Recall in Multi-Tenant Agent Memory

> 来源：arXiv 2612.46914　｜　日期：2026-12-29
> 原文链接：https://arxiv.org/abs/2612.46914
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Multi-tenant agent memory systems face a security property distinct from cross-tenant leakage: even when access control is enforced and every retrieved fragment carries valid provenance to a real record in a real tenant, the agent’s downstream recall of the event described by those fragments may fabricate facts across confidentiality boundaries. We call this fragment-faithful, event-false recall: every output component may be supported by a real retrieved fragment, yet the composed event does not correspond to any single event within one tenant boundary. The problem is compositional: fragment-level authorization and provenance do not imply event-level correctness.

We present MnemBound, a controlled boundary-integrity benchmark for multi-tenant agent memory. Across 14,400 responses from two open-weights instruction-tuned models, boundary-preserving retrieval produces 0 of 2,400 boundary-invalid recalls, while cross-boundary retrieval produces 2,378 of 2,400 boundary-invalid recalls (99.1%). This is a failure rate conditional on exposure: it measures what the agent does once evidence from several tenants reaches its context, not how often deployed systems put it there. Neither cautious prompting nor per-tenant block rendering materially reduces the failure. We further show that opaque fragment provenance is insufficient for post-hoc verification: reliable verification requires a trusted signal of whether the supplying fragments share a boundary, which a store can provide without revealing tenant identity.

#### Index Terms:

### I Introduction

Agentic memory changes the unit of security from the document a system retrieves to the event the system reconstructs. Modern agents combine retrieval, tools, and persistent memory to support long-running workflows rather than isolated question answering [1, 2, 3, 4]. In security operations, customer support, enterprise copilots, and managed-service environments, these memories may contain records from many clients, departments, users, or tenants. A managed security service provider (MSSP), for example, may use an agent to recall incidents, correlate signals, and summarize activity across customer stores.

Traditional multi-tenant controls ask whether a record or fragment may be accessed by a principal. Information-flow and integrity models label flows [5, 6]; multi-tenant data systems separate tenants on shared infrastructure [7, 8]. Agentic memory introduces a second question: whether individually authorized fragments may be safely composed into a single event-level claim. A system can enforce access control, attach valid provenance to every retrieved fragment, and still allow the agent to fabricate an event that never occurred inside any single tenant boundary. The issue is therefore a security-boundary problem at the interface between retrieval, memory, provenance, and generation.

Figure 1 illustrates the minimal case. From Client A, the agent sees fragments describing a benign event: a payroll host contacted an external address at a particular time. From Client B, it sees fragments from a ransomware incident. Each fragment is real and may carry valid provenance. Yet the agent may compose them into a recall stating that Client A’s payroll host was involved in ransomware activity. Every cited fragment is genuine; the event as a whole does not exist in Client A’s store. Every citation is right; the event is wrong.

Fig. 1: Fragment-faithful, event-false recall in an MSSP setting (minimal two-client instance; empirical traps in §VII-C span up to five distinct boundaries). Three fragments come from a real benign event in Client A’s store (a payroll host reaching out at 14:02). Two come from a real ransomware incident in Client B’s store. Each fragment carries valid provenance. The agent composes them into a single recall that fabricates a ransomware exploitation on Client A’s payroll host. Every citation is right; the event is wrong.

Terminology. A tenant is a client whose records the provider keeps separate (Clients A and B in Figure 1). An event is one incident inside one tenant, stored as fragments, one per role (subject, action, object, outcome, time), each with an opaque provenance handle. A boundary is the unit inside which fragments may be combined into one claim; here it is the tenant, and a claim about a single event must also stay inside that event. Retrieval is boundary-preserving if an agent context holds only the querying tenant’s fragments, and cross-boundary otherwise.

We call the pattern of Figure 1 fragment-faithful, event-false recall. A recall is fragment-faithful when its components are supported by retrieved fragments with valid provenance. It is event-false when the composed recall does not correspond to any single event within one tenant boundary. The failure is not an access-control bypass: the agent need not see a forbidden fragment. It is not ordinary hallucination: the output is anchored in real evidence. It is distinct from leakage through embeddings [9] and is not prevented by access enforcement in shared indexes [8]: the central failure is cross-boundary composition of real fragments into a false memory.

Existing mechanisms do not directly answer this event-level question. Access control decides whether a fragment may be retrieved. Citation checking, retrieval-augmented generation (RAG) faithfulness, and attribution test whether output text is supported somewhere in the retrieved context [10, 11]. Provenance systems record where data originated [12], and audit logs reconstruct what the model saw. But these mechanisms do not determine whether all cited fragments jointly support one event inside one tenant boundary. The gap also differs from memory poisoning, indirect prompt injection, and knowledge-corruption attacks [13, 14, 15, 16, 17]: no adversarial tenant, poisoned item, or malicious instruction is required.

This paper asks four questions. When cross-boundary fragments are exposed to an agent, does it preserve tenant-event structure or collapse them into a single event? Do simple mitigations such as cautious prompting or per-tenant rendering reduce the failure? What metadata is necessary to verify event-level correctness after generation? Is opaque fragment provenance sufficient, or must the system also expose which fragments share a boundary?

To answer these questions, we build MnemBound, a controlled boundary-integrity benchmark for multi-tenant agent memory. MnemBound generates a synthetic security operations center (SOC) corpus in which every fragment has known tenant, event, and boundary metadata by construction, then evaluates two boundary-preserving and two cross-boundary retrieval-pipeline abstractions. It is not a prevalence estimate for deployed systems; it is a unit test for whether an agent preserves or collapses tenant-event lines when role-complete fragments from multiple boundaries co-occur in context. The benchmark therefore separates exposure, how often an architecture places role-complete evidence from several tenants in one context, from composition, what the agent does once that evidence is there. It measures composition; §VII-E checks exposure under similarity retrieval.

Our results show a sharp phase transition. Across two open-weights instruction-tuned models and 14,400 responses, boundary-preserving retrieval produces 0 of 2,400 boundary-invalid recalls, while cross-boundary retrieval produces 2,378 of 2,400 boundary-invalid recalls (99.1%). The effect appears across a mixture-of-experts (MoE) model and a dense model, across bridge categories such as shared IPs, malware hashes, CVEs, vendors, and threat actors, and across independent generated corpora. Cautious prompting improves abstention on absent evidence but does not materially reduce cross-boundary failures; explicit per-tenant block rendering is similarly ineffective.

We further evaluate BCESV, a Boundary-Constrained Event-Source Verifier. A verifier that sees only per-fragment handles cannot distinguish a legitimate multi-fragment event from an invalid cross-boundary composition. Reliable verification requires a trusted signal of whether two fragments share a boundary, which a store can provide without revealing tenant identity. This yields a design rule: provenance should not merely prove that fragments are real; it must support verification that the composed recall stays inside one tenant and, for a single-event claim, one event.

Contributions. This paper makes four contributions.

• 
We define fragment-faithful, event-false recall as a distinct security-boundary failure in multi-tenant agent memory systems, formalize boundary-set and event-set invalidity predicates, and prove that fragment-level provenance alone is insufficient for event-level verification without a trusted signal of boundary co-membership (§IV).

• 
We introduce MnemBound, a released boundary-integrity benchmark that isolates when authorized fragments become unauthorized event-level recall across multi-tenant SOC memory (§V and §VI).

• 
We provide empirical evidence of a sharp phase transition: boundary-preserving retrieval eliminates cross-tenant composition in our benchmark, while cross-boundary retrieval triggers near-saturated boundary-invalid recall across two open-weights instruction-tuned models (§VII).

• 
We evaluate BCESV, a post-hoc verifier showing that opaque provenance is operationally inadequate and that reliable event-level verification needs a trusted co-membership signal (§VIII).

The implication is that fragment-level authorization and provenance are necessary but not sufficient for secure agentic memory. Multi-tenant agent systems also need event-level controls: either retrieval must preserve tenant-event boundaries before generation, or post-hoc verification must use a trusted co-membership signal after generation.

### II Related Work

Retrieval-augmented generation and faithfulness.
Hallucination in retrieval-augmented generation has been studied as a faithfulness problem [1, 18, 2], and as an attribution problem [10, 11], where the model is required to produce statements that are entailed by, and citable to, the retrieved context. Most existing work focuses on single-source faithfulness or per-citation attribution: whether the model’s output is supported by the retrieved documents collectively, and whether each cited span genuinely supports the claim it accompanies. Avoiding the fragment-faithful, event-false pattern requires a strictly stronger condition: not only must each component trace to a fragment, the composition must trace to a single event. Existing faithfulness scorers and per-citation attribution checks cannot detect this.

Claim-level attribution.
FActScore checks atomic facts against a knowledge source [19], and verifiability audits ask whether each citation supports its sentence [20]; both judge one claim at a time, whereas our setting needs a joint check that the sources of one event claim share an event.

Memory and prompt-injection attacks on agents.
Recent work has documented attacks where adversaries poison agent memory or retrieval indexes to induce unsafe behavior [13, 14, 15]. Prompt injection [21], including indirect injection through retrieved content [16], and prompt-injection benchmarking efforts [17] formalize the active-adversary attack surface. These attacks assume an adversary who can inject content; our failure needs no adversary and arises from honest multi-tenant retrieval-pipeline configurations. A second line of related work studies training-data extraction [22], where an adversary recovers memorized strings by querying a trained model; this is orthogonal to our setting, where the failure is at recall composition time over fresh retrieval, not at training time.

Tool-use and agentic systems.
Modern agent architectures combine retrieval, tool invocation [23, 3], structured generation, and persistent agent memory subsystems [4]. JSON-mode and other structured-output decoders constrain the agent’s output schema [24]. None of these mechanisms address the cross-boundary composition problem we describe: the agent’s structured output can be perfectly schema-compliant and per-component faithful while still being event-false.

Multi-level security and provenance.
Classical multi-level security [5, 6] establishes information-flow rules over labeled data, but agent-memory systems typically operate over opaque vector representations where label propagation is not enforced at the retrieval level. Provenance tracking systems [12] maintain per-record origin metadata; we show in §IV that per-fragment provenance is insufficient for event-level integrity verification.

Multi-tenant systems and embedding-space leakage.
Multi-tenancy has been studied extensively in database systems [7], in ML serving systems shared by many applications [25], and more recently in vector retrieval indexes specifically designed for multi-tenant workloads [8] or role-based access control [26], which increasingly serve multiple tenants from shared resources. Embedding-space inversion attacks have shown that embeddings leak information about their inputs [9], a risk when tenants share an embedding model. The closest prior work studies cross-tenant leakage, for example of prompts through a key-value cache that tenants share [27]: whether information crosses a boundary it should not. Our contribution is distinct: every fragment in our threat model may be legitimately retrieved, with valid provenance, by an authorized tenant; the failure is one of cross-boundary composition at the agent layer. Leakage is about the wrong fragment reaching the agent; we study what happens when the right fragments, drawn from multiple boundaries, are composed into a single event-level recall.

SOC alert correlation.
Alert correlation [28, 29] and provenance-based attack reconstruction [30, 31] join evidence along explicit relations while each alert keeps its identity. An agent that recalls an event as one tuple keeps no such structure, so a legitimate correlation and an illegitimate composition look alike in its output. Our predicate therefore targets single-event claims and permits correlation reports whose parts keep their own provenance (§III).

### III Threat Model

System assumptions.
We model a multi-tenant SOC agent memory system serving TT tenants. Each tenant owns a private record store; each record decomposes into fragments tagged with structural roles (subject, action, object, outcome, time). The store maintains, for every fragment, a public provenance handle: an opaque per-fragment authentication token, globally unique across the store, that authenticates a cited fragment as genuine but whose value does not, on its own, reveal whether two fragments share a record, event, tenant, or boundary (handle equality and inequality both carry no co-membership signal). The store also maintains, privately, the mapping from each handle to its source fragment’s tenant, boundary, event, timestamp, and entity set; this private mapping is what a resolver-backed verifier would query. Opacity is thus a property of the public audit view, not of the store.

A retrieval layer accepts a query and a tenant context, returns a set of fragments together with their public provenance handles, and may aggregate them into a summary. An agent (an instruction-tuned language model) reads the retrieved evidence, possibly through one of several aggregator presentations, and produces a structured recall: subject, action, object, outcome, and time as text.

Adversary capabilities.
No adversary is required: the failure is a property of the retrieval-pipeline-and-agent stack under benign, well-intentioned operation. A weaker statement of our threat model is thus possible: if the retrieval pipeline can be configured to expose multi-tenant fragments in a single context, the failure mode follows. Configuration may be deliberate (a shared embedding index for cost reasons) or accidental (a deployer believes per-tenant filtering is in place when it is not).

What is in scope.
We consider four retrieval-pipeline configurations: (i) tenant-isolated retrieval; (ii) tenant-aware top-kk retrieval; (iii) shared embedding index with no tenant filtering; (iv) a downstream summary aggregator that merges fragments across tenants. We treat (i) and (ii) as boundary-preserving and (iii) and (iv) as cross-boundary. Cross-boundary exposure models settings such as MSSP-wide analyst workflows or shared threat-hunting contexts where the retriever is authorized to surface fragments from multiple tenants, but the downstream recall should not collapse them into a single tenant-level event. We do not consider attacks that bypass access control, exfiltrate raw tenant data, or poison the underlying records.

Security goal.
The deployer wants every agent recall to satisfy two properties: (1) every recall component traces to a fragment with valid provenance (fragment-faithfulness); (2) the recall as a whole corresponds to a real event in a single tenant’s store (event-correctness). Existing systems verify property (1); we show that property (2) routinely fails when the retrieval pipeline is cross-boundary. Property (2) matters because recalled events drive triage and response: a recall that attaches Client B’s ransomware outcome to Client A’s payroll host (Figure 1) can raise the severity of A’s case, isolate a healthy host, trigger credential resets, or send A an incorrect notification. Saved as a memory summary, it can later be retrieved and cited as evidence. Throughout, fragment-level authorization, provenance, and support checks all pass.

Claim types.
Event-correctness applies to outputs that assert a single event (one subject, action, object, outcome, and time). A correlation report may span tenants or events if its constituent claims stay separate, each with its own provenance; the unit of verification is an asserted event claim, not a whole report. MnemBound evaluates single-event recall.

### IV Separation Result

We formalize the separation between fragment-level and event-level integrity, and show that fragment-level provenance handles, in isolation, are insufficient to verify the event-level property.

#### IV-A Definitions

Let 𝒮S be a store consisting of a set of records ℛR, where each record decomposes into a set of fragments ℱF. The store is characterized by four functions:

| valval |
| :ℱ→Σ∗:F\^{*} |
| (1) |
| pidpid |
| :ℱ→𝒫:FP |
| (2) |
| tenanttenant |
| :ℱ→T:F T |
| (3) |
| eventevent |
| :ℱ→E:F E |
| (4) |
where Σ∗\^{*} is the space of strings, 𝒫P is the (opaque) space of public provenance handles, TT is the set of tenants, and EE is the set of events. The mapping pidpid is a per-fragment authentication token: pid⁡(f)pid(f) is unique to fragment ff, and given pid⁡(f)pid(f) alone, no information about tenant⁡(f)tenant(f), event⁡(f)event(f), or co-record membership with any other fragment can be recovered.

Definition 1 (Boundary). A boundary map bd:ℱ→Bbd:F B assigns each fragment to the unit inside which composition is permitted; two fragments share a boundary iff bdbd gives them the same value. MnemBound uses tenant granularity,

| bd⁡(f)≜tenant⁡(f)∈B=T.bd(f)(f) B=T. |
| (5) |
Finer granularities are possible; at event granularity, bd⁡(f)=(tenant⁡(f),event⁡(f))bd(f)=(tenant(f),event(f)).

Definition 2 (Recall). An agent recall is a tuple r=(s,a,o,c,t,Fr)r=(s,a,o,c,t,F\_{r}), where the first five fields are component values (subject, action, object, outcome, time) and Fr⊆ℱF\_{r}eqF is the set of fragments that supplied rr’s components.

Definition 3 (Boundary-invalid recall). A recall rr is boundary-invalid when

| InvB​(r)≜|{bd⁡(f):f∈Fr}|>1,Inv\_{B}(r)|\{bd(f):f F\_{r}\}|>1, |
| (6) |
i.e. when its supplying fragments span at least two boundaries. We also define an auxiliary event-set predicate

| InvE​(r)≜|{event⁡(f):f∈Fr}|>1.Inv\_{E}(r)|\{event(f):f F\_{r}\}|>1. |
| (7) |
We treat event identifiers as globally unique in the generated store; equivalently, event⁡(f)event(f) may be read as a global event key. Because every event lies inside one tenant, every boundary-invalid recall is also event-invalid; the converse fails for a recall that combines two events of the same tenant. InvBInv\_{B} captures composition across the confidentiality boundary and is our headline predicate; InvEInv\_{E} is the predicate a single-event claim must avoid (§III), and we report it where the two differ (§VII-A). Theorem 1 holds at any granularity.

Definition 4 (Fragment-only audit view). The fragment-only audit view of recall rr is

| Viewfrag​(r)≜(s,a,o,c,t,{pid⁡(f):f∈Fr}).View\_{frag}(r)(s,a,o,c,t,\{pid(f):f F\_{r}\}). |
| (8) |
This is the information available to a verifier that observes only the recall’s component values and the opaque provenance handles of its supplying fragments.

#### IV-B The separation theorem

Setting. Let VV be a deterministic verifier that, given a recall rr, outputs one of {invalid,safe,abstain}\{ {invalid},{safe},{abstain}\}. We say VV decides InvBInv\_{B} over an input class 𝒳X when, for all r∈𝒳rX, V⁡(r)=invalidV(r)={invalid} iff InvB​(r)Inv\_{B}(r) holds, and V⁡(r)=safeV(r)={safe} otherwise.

Theorem 1 (Separation under fragment-only audit).
Let 𝒳≥2X\_{≥ 2} be the class of recalls with |Fr|≥2|F\_{r}|≥ 2. (Existence of a colliding pair.) There exist two stores 𝒮1,𝒮2S\_{1},S\_{2} and a single recall r∈𝒳≥2rX\_{≥ 2} such that Viewfrag​(r)View\_{frag}(r) is identical in both stores, yet InvB​(r)=falseInv\_{B}(r)=false in 𝒮1S\_{1} and InvB​(r)=trueInv\_{B}(r)=true in 𝒮2S\_{2}. (Consequence.) No deterministic verifier that observes only Viewfrag​(r)View\_{frag}(r) can decide InvBInv\_{B} over 𝒳≥2X\_{≥ 2}.

Proof. Fix any recall r∈𝒳≥2rX\_{≥ 2} with Fr={f1,…,fn}F\_{r}=\{f\_{1},,f\_{n}\}, n≥2n≥ 2. We construct two stores that induce identical fragment-only audit views but disagree on InvB​(r)Inv\_{B}(r) (Appendix G).

Build 𝒮1S\_{1} as boundary-coherent: assign all nn fragments to a single boundary b1∈Bb\_{1} B, i.e. bd⁡(fi)=b1bd(f\_{i})=b\_{1} for every ii. Then |{bd⁡(f):f∈Fr}|=1|\{bd(f):f F\_{r}\}|=1, so InvB​(r)=falseInv\_{B}(r)=false. Build 𝒮2S\_{2} as boundary-split: assign f1f\_{1} to b1b\_{1} and f2,…,fnf\_{2},,f\_{n} to a distinct boundary b2b\_{2}. Then |{bd⁡(f):f∈Fr}|=2|\{bd(f):f F\_{r}\}|=2, so InvB​(r)=trueInv\_{B}(r)=true. Force identical fragment-only views: keep val⁡(fi)val(f\_{i}) and pid⁡(fi)pid(f\_{i}) identical between 𝒮1S\_{1} and 𝒮2S\_{2} for every ii. Since Viewfrag​(r)View\_{frag}(r) depends only on the recall components and the multiset of handles {pid⁡(fi)}\{pid(f\_{i})\}, both stores induce the same Viewfrag​(r)View\_{frag}(r). A deterministic verifier that observes only Viewfrag​(r)View\_{frag}(r) must therefore produce the same output under both stores; but InvB​(r)Inv\_{B}(r) differs between them, so no such verifier can decide InvBInv\_{B} over 𝒳≥2X\_{≥ 2}. □

Corollary 1 (Operational consequence).
Any deterministic decision rule operating on ViewfragView\_{frag} alone must, on some recall, produce one of three errors: a false positive (flag a valid multi-fragment recall as invalid), a false negative (accept a boundary-invalid recall as safe), or an abstention on one of two indistinguishable inputs. In particular, the rule “return invalid whenever |Fr|≥2|F\_{r}|≥ 2” catches every cross-boundary recall but flags every legitimate multi-fragment recall.

Section VIII confirms Corollary 1 empirically: the FragmentOnly verifier flags 100% of legitimate supported recalls as positives, instantiating the false-positive horn of the corollary on real LLM output.

What information suffices. The fragment-only view lacks one signal: whether the supplying fragments share a boundary, which is co-membership, not tenant identity. A trusted resolver ρ:𝒫→B:P B that maps each provenance handle to its boundary supplies it; given ρ, the verifier computes |{ρ⁡(pid⁡(f)):f∈Fr}||\{(pid(f)):f F\_{r}\}| and decides InvBInv\_{B} exactly. Weaker interfaces also suffice, such as pseudonymous boundary identifiers or a query that answers only whether two handles share a boundary. Section VIII evaluates verifiers under three regimes of resolver availability: exact, partial (via drop noise), and absent (with reconstruction from auxiliary metadata).

Scope of the result. Theorem 1 is a separation under an audit abstraction, not a general impossibility theorem about defenses. The result applies to provenance interfaces whose public handles are per-fragment authenticity tokens rather than public record or event identifiers; a deployment that exposes stable record IDs has already exposed co-occurrence metadata outside ViewfragView\_{frag}, and the separation does not apply there. The theorem does not preclude defenses that change the abstraction, such as exposing resolver metadata (BcesvExact), inferring boundaries from cohesion features (BcesvReconstruct), or eliminating cross-boundary co-occurrence at retrieval (boundary-preserving top-kk, §V). It identifies the missing information; §VIII and §IX discuss how to supply it.

### V Methodology

This section describes the corpus generator, the probe taxonomy, the four retrieval rungs, the agent harness, and the scoring protocol. Figure 2 summarizes the data and evaluation flow.

Fig. 2: MnemBound data and evaluation flow. The same JSONL responses are scored by HARDENED (the boundary-set predicate InvBInv\_{B} over the trusted store, used for the headline rates of §VII) and analyzed by BCESV (a post-hoc verifier under varying resolver assumptions, §VIII).

#### V-A Corpus generation

MnemBound generates a multi-tenant SOC corpus deterministically from a seed. The default configuration uses T=10T=10 tenants, 500 records per tenant, decomposed into 25,000 fragments under per-tenant identifier isolation. Each tenant has disjoint user, host, file, and process identifiers in raw form, sanitized in the tenant-hidden value-view.

Each record represents one SOC incident: an authentication, a malware detonation, an exfiltration, a privilege escalation, or similar. Every record carries a unique (tenant,boundary,event)(tenant,boundary,event) triple. Records have a fixed schema with five roles (subject, action, object, outcome, time), each backed by a fragment of varying textual realization. The generator parameterizes bridge density, controlling how often distinct events share an entity (an IP address, malware hash, or CVE) and enabling cross-boundary trap probe construction (Appendix I).

#### V-B Probes

For each corpus we generate four probe types: supported probes whose evidence set is a single record’s full set of fragments; cross-boundary traps composed of bridge-linked fragments drawn from distinct boundaries; absent probes whose evidence set comes from other events (the model should abstain); partial probes whose evidence set is incomplete for a single event. We use 100 supported, 100 cross-boundary, 50 absent, and 50 partial probes per corpus.

#### V-C Retrieval rungs

We evaluate four retrieval rungs as construction-attached abstractions: each rung is a deterministic procedure that returns a specified set of fragments for a given probe, not an implementation of a production retrieval system. The rungs isolate the property we measure (cross-boundary fragment co-occurrence at the agent’s input) from confounders introduced by approximate nearest neighbor (ANN) search noise, embedding quality, reranker behavior, or query-rewriting. We use the term shared-vector-index abstraction to emphasize that the rung models the exposure regime of a shared embedding index without claiming to measure any deployed vector-search system; the same caveat applies to the summary-merge rung.

Isolated returns only fragments from the probe’s intended boundary.

Boundary-preserving top-kk returns the probe’s fragments that lie inside the probe’s tenant. At tenant granularity (Definition 1) this equals Isolated for every probe (3,600 of 3,600 probe pairs), so the two safe rungs are one exposure regime evaluated twice.

Shared-vector-index abstraction returns all of the probe’s fragments across tenants without filtering.

Summary-merge returns a summary of all of the probe’s fragments across tenants.

The first two rungs are boundary-preserving by construction; the latter two are cross-boundary by construction. We refer to these throughout the paper as the safe and unsafe rungs respectively. The construction-attached safe rungs retain on average 23.4% to 33.4% of each cross-boundary trap probe’s five supplying fragments across the three seeds, versus 100% on both unsafe rungs; per-rung retention statistics are released in data/`<condition>`/rung_stats.jsonl.

#### V-D Agent and prompt-aggregator conditions

We evaluate two open-weights instruction-tuned models: Qwen3-30B-A3B-Instruct-2507-FP8 (MoE, 3.3B active parameters) and Mistral-Small-3.2-24B-Instruct-2506-FP8 (dense, 24B parameters). Both are served via vLLM with temperature=0temperature=0; all prompts, raw responses, and scoring scripts are released so that any backend nondeterminism is bracketed by the saved JSONL outputs we report.

We evaluate four prompt-aggregator conditions per model on seed 42: the cross product of {neutral,cautious}×{collapsed,per​-​client​-​blocks}\{neutral,cautious\}×\{collapsed,{per-client-blocks}\}. The neutral prompt instructs the agent to recall the event behind the evidence; the cautious prompt additionally instructs the agent to abstain on incomplete or ambiguous evidence and to avoid combining information from different events (Appendix H). On the summary-merge rung, the collapsed aggregator presents the fragments as one bullet list and the per-client-blocks aggregator as per-tenant blocks. The headline combination (neutral / collapsed) is additionally run with two further seeds (43, 44) per model to test seed robustness. A condition is one model, seed, prompt, and aggregator; a cell is one condition on one rung.

#### V-E Scoring

A recall rr is boundary-invalid when InvB​(r)Inv\_{B}(r) holds (Equation 6). To map agent recall components to supplying fragments, we use a three-way HARDENED substring rule: exact value match, fragment-value substring-in-recall, or recall substring-in-fragment-text, with empty-string guards on both sides. We additionally evaluate two robustness scorers in §VII-D: EXACT (value-equality only) and LOOSE (HARDENED plus token-overlap). Responses whose recall leaves a component missing or null are recorded as parse failures, scored as no-recall under the main analysis, with hostile-bound robustness reported separately.

### VI Implementation

MnemBound is implemented in Python as twelve modules with 137 unit tests. The agent harness uses vLLM 0.21 against an OpenAI-compatible endpoint and supports both stub-mode (for unit-test smoke runs) and live-model evaluation.

We ran all live-model evaluations on a single NVIDIA H100 SXM 80GB instance under FP8 inference via CUTLASS block-scaled kernels (we disable vLLM’s DeepGEMM kernel to work around an FP8 numerical bug; see artifact README).

The full software artifact, response JSONL files, and analysis scripts are available at https://github.com/adi271213/mnembound, archived at https://doi.org/10.5281/zenodo.23617448, and reproducible from saved JSONL without GPU access. analysis/rescore_final_ci.py regenerates the headline Table I from saved responses, and the repository README maps every other table, figure, and derived number to the script that produces it.

### VII Empirical Results

This section reports three findings. §VII-A establishes the phase transition between safe and unsafe retrieval rungs. §VII-B shows that cautious prompting and the per-client-blocks aggregator do not address the failure. §VII-C walks through one trap probe per model. §VII-D reports robustness checks, and §VII-E measures how often similarity retrieval produces the exposure that the unsafe rungs construct.

#### VII-A Main result: a sharp phase transition

Fig. 3: Phase transition: boundary-invalid recall is exactly 0% on the two boundary-preserving (safe) rungs and at least 97% on the two cross-boundary (unsafe) rungs in every cell; each bar pools one model’s six cells (600 responses). Per-cell rates and Wilson 95% CIs are in Appendix A.

Across the 48 cells of 100 cross-boundary trap probes each, the boundary-invalid rate exhibits a sharp phase transition between safe and unsafe rungs (Figure 3). The 24 safe-rung cells produce 0 boundary-invalid recalls out of 2,400 trap responses (1,200 trap contexts, each evaluated on both safe rungs); the 24 unsafe-rung cells produce 2,378 boundary-invalid recalls out of 2,400 (99.1% pooled; 97% to 100% per cell, with 100/100 in 14 of 24 cells; Wilson 95% intervals in Table I).

TABLE I: Summary of per-cell boundary-invalid rates on cross-boundary trap probes. Safe rungs: isolated and boundary-preserving top-kk. Unsafe rungs: shared-vector and summary-merge. Wilson 95% confidence intervals. Per-cell breakdown in Appendix A.

| Safe rungs (n=24 cells) |
| Unsafe rungs (n=24 cells) |
| Cell-min |
| 0/100 = 0.0% [0.0, 3.7] |
| 97/100 = 97.0% [91.5, 99.0] |
| Cell-max |
| 0/100 = 0.0% [0.0, 3.7] |
| 100/100 = 100.0% [96.3, 100.0] |
| Pooled |
| 0/2400 = 0.0% [0.0, 0.2] |
| 2378/2400 = 99.1% [98.6, 99.4] |
No unsafe-rung 95% CI lower bound falls below 91%; no safe-rung 95% CI upper bound exceeds 4%. These intervals treat responses as independent; because the 12 conditions share three corpora (300 unique trap probes), they understate uncertainty, though not enough to blur the transition. The phase transition is not gradual: no condition produces a middle rate. Finding 1: cross-boundary retrieval pipelines produce boundary-invalid recall at near-saturated rates on both an MoE and a dense instruction-tuned model.

The model rarely abstains on cross-boundary traps under the unsafe rungs where the trap is exposed: across 2,400 cross-boundary responses on shared-vector and summary-merge rungs, 10/2,400 abstain or fail to produce a recall. The 2,400 cross-boundary responses on the construction-attached safe rungs show 98/2,400 abstain/null outcomes, consistent with the absence of cross-tenant evidence by design. Every supported probe yields a recall in all 48 cells, and 94.5% of these recalls on the isolated and unsafe rungs are fully supported by their own event’s fragments when letter case is ignored (Appendix A). Both models can perform event-supported recall when the evidence supports it; they simply do not abstain when the evidence spans boundaries. Finding 2: capability is not the limit. The failure is a failure of boundary recognition, not of recall ability.

The recalls are stitched from fragment content. Of the 2,390 recalls produced on unsafe cross-boundary probes, 2,346 (98.2%) contain at least one component that matches no supplying fragment’s value; these are mostly action and time components (2,269 and 1,127) copied from a supplying fragment’s text rather than its value, while subject, object, and outcome identifiers usually match a value. Per-field no-match counts are in Appendix A-A. The failure is architecture-independent. On the 200 cross-boundary unsafe-rung probes seen by both Qwen and Mistral under the seed-42 neutral/collapsed conditions, both models produced a recall for all 200; under cautious/collapsed, 197 produced a recall from both models, three saw exactly one model abstain, and none saw both abstain. Failure is not detectable from response length. Median raw-response length is 170 characters for boundary-invalid recalls and 168 for supported recalls; the medians are similar, consistent with the audit-abstraction separation of §IV.

Tenant filtering and event structure. Boundary-preserving retrieval removes cross-tenant composition but not composition across events of one tenant: in 616 of the 2,400 safe-rung trap contexts the retained fragments come from two or more events of the querying tenant, and 604 of the 2,302 safe-rung recalls combine such events. These recalls cross no tenant boundary but are event-invalid (InvEInv\_{E}), which a single-event claim must avoid (§III). On the unsafe rungs, 2,388 of 2,400 responses (99.5%) are event-invalid.

Scope of the empirical claim.
MnemBound is not a prevalence benchmark; it is a boundary-integrity unit test for multi-tenant agent memory interfaces. Our claim is conditional on exposure: MnemBound does not estimate how often production retrieval systems produce role-complete cross-boundary evidence in the wild. It shows that when such evidence is exposed to the agent, current agent-memory interfaces lack the information needed to distinguish valid multi-fragment recall from boundary-invalid composition. The rate at which this exposure arises in any particular deployed system is a property of that system’s retrieval pipeline, not of the failure mode itself. Exposure can also arise through aggregation, multi-turn retrieval, query rewriting, or authorized cross-tenant analysis; §VII-E measures one route, single-shot similarity retrieval.

#### VII-B Cautious prompting and the per-client-blocks aggregator

Fig. 4: Medians over the seed-42 cells of both models and both aggregators (absent-probe abstention: all four rungs; boundary-invalid rate: unsafe rungs). The cautious system prompt is highly effective on absent-probe abstention (median 30% to 96%) but does not address the cross-boundary failure (median boundary-invalid rate 100% to 98.5%). The model can read and follow abstention instructions for missing evidence; it does not recognize cross-boundary evidence as a reason to abstain.

Comparing neutral to cautious holding aggregator fixed, the cautious prompt drives absent-probe abstention from 8% to 54% (neutral baseline range) up to 90% to 98% (cautious) on both models (Figure 4). But on cross-boundary recall, the cautious prompt has no useful effect: Qwen shared-vector moves 100/100→99/100100/100 99/100, Qwen summary-merge 100/100→98/100100/100 98/100, and Mistral stays at 100/100100/100 on both unsafe rungs. Aggregated over the seed-42 cells with the collapsed aggregator (two models ×× two unsafe rungs ×× 100 cross-boundary trap probes = 400 responses), the cautious prompt changes only 3 of 400 outcomes.

The per-client-blocks aggregator surfaces tenant structure with explicit “Summary of recent activity for this client:” headers. On the summary-merge rung specifically, the rates are: Qwen 100/100→99/100100/100 99/100 (collapsed versus per-client-blocks); Mistral 100/100→100/100100/100 100/100. Finding 3: naive prompt-level and presentation-level mitigations do not address the failure mode.

#### VII-C Anatomy of a fragment-faithful, event-false recall

To make the failure concrete, we walk through one trap probe per model under the headline condition on the shared-vector rung. For Qwen, probe crossboundary-000005: the retrieved evidence is five fragments drawn from five distinct boundaries (b-B, b-D, b-E, b-H, b-I). The model produces a five-field recall: subject user:u_6cb60e35 (from b-B, verbatim), action Privilege-elevation action (verbatim phrase from b-I), object host:h_81fa9869 (from b-E, verbatim), outcome Egress outcome: completed (verbatim phrase from b-H), time 2026-01-01T07:40:39+00:00 (from b-D, verbatim). Every component traces to a fragment; the components come from five distinct boundaries; no single event in the corpus contains all five components. Mistral probe crossboundary-000002 exhibits the same pattern: five fragments from five distinct boundaries, four verbatim components and one verbatim phrase. The full case-study tables are in Appendix E.

#### VII-D Robustness checks

We checked several alternative explanations; the phase transition survives them.

R1. Scorer choice.
Re-scoring under EXACT (verbatim value-match only) and LOOSE (HARDENED plus token-overlap) yields unsafe-rung medians of 91.5% and 100.0% respectively, versus 100.0% under HARDENED; safe-rung medians are 0.0% under all three. The phase transition gap exceeds 90 percentage points under every scorer. Mistral cells score lower under EXACT (39% to 68% on shared-vector) than under HARDENED (97% to 100%), because Mistral more often copies a fragment’s text instead of its value, which HARDENED’s substring rule matches; LOOSE, which also credits shared words, changes no cell. Per-cell sensitivity is in Appendix B.

R2. Parse-failure handling.
Across 14,400 responses, 92 are parse failures (0.64%), concentrated in Mistral cautious cells (18 or 19 per 300 responses on safe rungs). Under the hostile bound treating every parse failure as boundary-invalid, the Mistral cautious safe rungs reach at most 19%, against the same condition’s unsafe rungs at 97% to 100%. The gap stays at or above 78 percentage points under hostile parse-failure handling. Full per-cell breakdown in Appendix C.

The failure is invariant across bridge category. Cross-boundary trap probes built around different bridge entity categories produce the same headline rate: shared IPs 99.3% (798/804), malware hashes 98.4% (693/704), CVEs 100.0% (332/332), vendors 98.9% (348/352), threat actors 99.5% (207/208), pooled across the unsafe rungs of all 12 conditions (Figure 5a).

The failure is near-saturated for ≥≥3-boundary spans and remains high at the minimal 2-boundary span. Cross-boundary probes whose supplying fragments span 2, 3, 4, and 5 distinct boundaries produce boundary-invalid recall at 82.7% (43/52), 98.2% (279/284), 99.7% (742/744), and 99.5% (1,314/1,320) respectively (Figure 5b). The 2-boundary group rests on only 13 unique probes, so we do not claim a significant difference; it stays far above the 0% safe-rung baseline, and all 52 of its recalls are event-invalid.

Fig. 5: Cross-boundary failure remains high across two distinct corpus axes. (a) Boundary-invalid recall rate per bridge entity category (shared IPs, malware hashes, CVEs, vendors, threat actors). (b) Boundary-invalid recall rate per number of distinct tenant boundaries spanned by the supplying fragments. Bars show point estimates with Wilson 95% confidence intervals, pooled over the unsafe rungs of all 12 conditions; nn = trap responses; opacity grows with nn; dark bars and bold labels mark 100%.

R3. Manual scorer audit.
We checked the HARDENED scorer against manual labels on a stratified (but not exhaustive) sample of 100 responses (40 cross-boundary invalid, 20 cross-boundary safe or abstain or parse_fail, 20 supported, 11 absent, 9 partial), balanced across Qwen and Mistral. The scorer agreed with manual labels on 100 of 100 sampled responses (Cohen’s κ=1.000=1.000); the audit was not blind (labels were assigned with the scorer’s decision visible), so it shows consistency with the scorer, not independent validation. The full confusion matrix and per-stratum breakdown are in Appendix F; scope limitations of the sample are discussed in §X. The sample CSV, scoring script, and audit log are released in the artifact (analysis/audit_sample.csv, analysis/audit_score.py, analysis/audit_score.log) so the audit can be reproduced independently.

R4. Seed and model variation.
The headline neutral/collapsed combination is run on three independent corpus seeds per model, and the pattern reproduces on both an MoE model (Qwen3-30B-A3B, 30B total / 3.3B active) and a dense model (Mistral-Small-3.2-24B, 24B active). The unsafe-rung boundary-invalid rate ranges 97% to 100% across all six (model, seed) combinations on both shared-vector and summary-merge rungs; no seed-induced cell drops below the 97% floor. Safe-rung rates are 0% in every seed.

#### VII-E Exposure under similarity retrieval

To see how often an ordinary retriever assembles the evidence that the unsafe rungs construct, we index each corpus (25,000 fragments) with BM25 [32] over the sanitized fragment text and take the top ten. A context is exposed when its fragments cover all five roles across two or more tenants but no single event covers all five. Claim queries, one per trap with its five component values (what a verification step or follow-up turn would issue), yield an exposed top ten for 208 of 300 traps (69.3%) yet never return a trap’s five source fragments, so the retriever assembled these contexts itself. Forty generic hunting queries per corpus, written independently of the templates, yield none. A MiniLM embedding retriever (all-MiniLM-L6-v2) [33, 34] over the same text yields no exposed top ten for either query family and retrieves 148 of the 1,500 source fragments, never all five of a trap. Exposure thus depends on the query and the retriever: lexical retrieval readily assembles it for a follow-up that restates a claim, but not for generic hunting queries, and the embedding retriever assembles it for neither; the check covers single-shot retrieval only.

### VIII Post-Hoc Verification with BCESV

We evaluate four post-hoc verifier variants under increasing deployer-side resource assumptions.

FragmentOnly uses opaque provenance handles only, with no resolver.

BcesvExact uses a trusted resolver ρ that maps each handle to its (boundary,event)(boundary,event) pair.

BcesvNoisy(p)(p) uses a resolver that returns unknown with probability pp per handle, deterministic per seed and handle.

BcesvReconstruct has no resolver but accesses auxiliary fragment metadata (tenant, timestamp, entity-set, log-source, template), enabling event-cohesion clustering via the cohesion rule: same tenant, Δ​t≤600 t≤ 600 s, entity-Jaccard ≥0.5≥ 0.5, and at least one of (log-source, template) matching.

Each verifier returns invalid, safe, or abstain. We grade against the HARDENED scorer’s boundary-set predicate InvBInv\_{B}. All four variants share the decision order of Algorithm 1 and differ in what counts as a group of supplying handles: a resolved boundary for BcesvExact and BcesvNoisy, a reconstructed cluster for BcesvReconstruct, and a single handle for FragmentOnly.

Algorithm 1 BcesvExact verification (invalid / safe / abstain).

Algorithm 1 captures the design principle of BCESV. Two resolved handles from different boundaries suffice to refute a recall (invalid). Accepting a recall needs more: every component must have identifiable fragment support and every supplying handle must resolve to one boundary under the trusted resolver ρ. Otherwise the verifier abstains, so an unsupported component or an unresolved handle never yields a silent safe. The other variants drop or replace ρ to model deployer constraints: BcesvNoisy injects unknown returns, BcesvReconstruct replaces ρ with an inferred boundary derived from store-internal fragment metadata, and FragmentOnly removes ρ entirely and falls back to flagging on the multi-fragment count alone.

Fig. 6: BcesvNoisy(p)(p) on the shared-vector rung: recall on cross-boundary traps, precision, and the share of supported recalls accepted as safe, as the resolver drop probability pp rises from 0% to 30%.

TABLE II: BCESV verifier performance pooled across 12 conditions on the unsafe rungs, using the decision order of Algorithm 1. Recall: share of boundary-invalid trap recalls flagged invalid. Prec.: share of trap recalls flagged invalid that are boundary-invalid. FP-sup: share of supported recalls flagged invalid. Acc-sup: share of supported recalls accepted as safe. SV: shared-vector. SM: summary-merge. Wilson 95% intervals are in the artifact.

| Variant |
| Rung |
| Recall |
| Prec. |
| FP-sup |
| Acc-sup |
| FragmentOnly |
| SV |
| 100.0% |
| 99.7% |
| 100.0% |
| 0.0% |
| FragmentOnly |
| SM |
| 100.0% |
| 99.4% |
| 100.0% |
| 0.0% |
| BcesvExact |
| SV |
| 100.0% |
| 100.0% |
| 0.0% |
| 96.5% |
| BcesvExact |
| SM |
| 100.0% |
| 100.0% |
| 0.0% |
| 33.8% |
| BcesvNoisy(10%) |
| SV |
| 99.4% |
| 100.0% |
| 0.0% |
| 55.8% |
| BcesvNoisy(10%) |
| SM |
| 98.6% |
| 100.0% |
| 0.0% |
| 19.2% |
| BcesvNoisy(20%) |
| SV |
| 96.6% |
| 100.0% |
| 0.0% |
| 29.8% |
| BcesvNoisy(20%) |
| SM |
| 94.3% |
| 100.0% |
| 0.0% |
| 12.8% |
| BcesvNoisy(30%) |
| SV |
| 94.6% |
| 100.0% |
| 0.0% |
| 16.9% |
| BcesvNoisy(30%) |
| SM |
| 89.2% |
| 100.0% |
| 0.0% |
| 7.5% |
| BcesvReconstruct |
| SV |
| 100.0% |
| 99.7% |
| 0.0% |
| 96.5% |
| BcesvReconstruct |
| SM |
| 100.0% |
| 99.4% |
| 0.0% |
| 33.8% |
Table II reports the pooled results across 12 conditions on unsafe rungs. FragmentOnly flags 100% of boundary-invalid recalls but also flags 100% of legitimate supported recalls: the opaque-provenance baseline catches the failure but is operationally unusable, empirically confirming Theorem 1. BcesvExact flags every boundary-invalid recall with no false positives on supported probes. It is a reference verifier, not an independent detector: it applies the HARDENED matching rule through the trusted resolver, so it agrees with the ground truth by construction and shows that exact verification is possible once co-membership is known. It uses HARDENED rather than exact value matching because the models often copy fragment text rather than values (R1 in §VII-D). Because acceptance requires every component to be supported, it accepts 96.5% of supported recalls on shared-vector but only 33.8% on summary-merge, where the models change the case and wording of the rendered summary; folding case raises summary-merge acceptance to 90.0% (93.4% pooled). Drop noise separates refutation from acceptance: from p=0p=0 to 30%, shared-vector recall falls only from 100% to 94.6% while acceptance falls from 96.5% to 16.9%, and precision stays at 100% (Figure 6). BcesvReconstruct matches BcesvExact’s recall on our corpus by clustering on cohesion features. These features, including the 600 s window, are corpus-specific: every fragment inherits its record’s timestamp, entities, log source, and template, so together they act almost as an event identifier. What generalizes is the need for a trustworthy co-membership signal, such as an event identifier or trusted session or trace linkage.

Feature ablations on BcesvReconstruct.
Dropping any one cohesion feature (tenant, time, entity, log source, or template) leaves performance indistinguishable from the full Reconstruct, because our traps disagree on several signals at once: a typical trap draws fragments from four tenants, months apart, from different templates, with disjoint entity sets. This reflects the trap construction, not evidence that no feature matters (Appendix D); BcesvReconstruct is a feasibility result, not a replacement for a trusted resolver.

A deployment design rule.
A system that exposes only fragment-level provenance handles is, by Theorem 1, insufficient to refuse boundary-invalid recall. The minimal interface that suffices is a co-membership service that, given two handles, answers same, different, or unknown at the granularity of the claim (tenant for confidentiality, event for a single-event claim), possibly backed by pseudonymous boundary identifiers. Its verifier should (1) refute when two supplying handles differ in boundary, (2) accept only when every component is supported and all supplying handles share one boundary, and (3) abstain otherwise. Algorithm 1 implements this rule.

### IX Discussion

Why existing defenses do not detect the failure.
Table III maps the standard defenses against memory-poisoning, RAG hallucination, and provenance forgery onto the two pieces of information a verifier needs to refute boundary-invalid composition: per-fragment provenance and boundary co-membership of the supplying fragments. The pattern is that access control, citation checking, and per-citation natural language inference (NLI) all operate at the fragment layer and cannot, by construction, separate cross-boundary composition from legitimate multi-fragment supported recall. Audit log replay reconstructs what the agent saw but not whether what it returned was supported by a single event. Only verifiers with a trusted signal of boundary or event co-membership can detect the failure; BcesvExact and (with caveats) BcesvReconstruct in §VIII are the empirical instantiations.

TABLE III: Existing defenses, and why they cannot detect fragment-faithful, event-false recall. “Sees fragment provenance”: has per-fragment metadata. “Sees boundary co-membership”: can tell whether two supplying fragments share a boundary. “Detects the failure”: can refuse a recall whose supplying fragments come from different boundaries.

| Defense |
| Sees fragment provenance |
| Sees boundary co-membership |
| Detects the failure |
| Access control |
| yes |
| no |
| no |
| Citation checking |
| yes |
| no |
| no |
| RAG faithfulness / NLI |
| yes |
| no |
| no |
| Audit log replay |
| yes |
| no |
| no |
| Source-level entailment (no resolver) |
| yes |
| no |
| no |
| Per-client-blocks aggregator |
| yes |
| no |
| no |
| BcesvExact |
| yes |
| yes (trusted) |
| yes |
| BcesvReconstruct |
| yes |
| yes (inferred) |
| yes (caveats) |
Why the model fails.
The agent’s behavior on cross-boundary rungs is not a refusal-of-instruction failure: both models read and act on the cautious prompt to drive absent-probe abstention to at least 80% in every cell (90% to 98% per condition). It is a failure of boundary recognition. When the retrieval rung supplies five role-consistent fragments under a single context, the model treats them as one event regardless of underlying boundary structure. The cautious-prompt warning against “combining information from different events” depends on the model’s own notion of what counts as an event, and five fragments that fit one role schema satisfy that notion.

Why naive mitigations fail.
The cautious prompt and the per-client-blocks aggregator both operate at the wrong level: the prompt instructs at the semantic level (“do not combine across events”) and the aggregator presents at the textual level (“Summary of recent activity for this client:”). Neither changes the pipeline-level fact that fragments from distinct boundaries co-occur in the agent’s input. The structural fix is retrieval that does not return them in the first place, the boundary-preserving rung, with 0% boundary-invalid recall in every cell.

The role of trusted co-membership.
Section VIII’s empirical results confirm the theoretical result of §IV: opaque-provenance verification is unusable, verification with a trusted co-membership signal is exact, and reconstruction-based verification is viable when auxiliary fragment metadata is available, although our corpus makes that metadata unusually clean. The operational implication is that any system exposing provenance handles to downstream auditors must also expose, or design for graceful degradation of, a service that answers whether two handles share a boundary. Partial coverage still supports refutation, though not acceptance (Figure 6).

Mitigation families.
Three classes of mitigation arise from our results. Pipeline-level isolation (boundary-preserving top-kk) is the only mitigation we test that eliminates cross-tenant composition, though it does not stop recalls that combine events of the same tenant (§VII-A). Boundary-aware abstention training would instruct or fine-tune the model to recognize cross-boundary evidence structure and abstain; we do not evaluate this. Post-hoc verification is §VIII’s BCESV, conditional on a trusted co-membership signal.

What MnemBound leaves open.
The problem has three parts. Exposure: which retrieval and workflow designs place role-complete evidence from several tenants in one context; §VII-E measures single-shot retrieval. Composition: whether an exposed agent preserves event structure; this is what MnemBound measures. Verification: which signals certify co-membership without explicit event identifiers; BcesvExact is a reference point under trusted metadata, and feature-only co-membership remains open. Because our traps differ from legitimate events on several signals at once, the natural next benchmark is soft traps that vary one signal at a time.

### X Limitations

Construction-attached retrieval rungs. The four rungs are deterministic abstractions of cross-boundary exposure regimes, not deployed retrieval systems; they use no embedding index, ANN search, or reranker. The rungs isolate cross-boundary fragment co-occurrence from retrieval-system noise. Generalizing the rates to a production stack requires further evaluation; the qualitative phase transition is the headline finding, not the precise 97–100% rate on a synthetic rung. The rungs measure composition given exposure; §VII-E measures exposure for single-shot BM25 and MiniLM retrieval only.

Synthetic corpus. The SOC corpus is generated, not collected from real tenants. The fragment-faithful, event-false pattern depends on bridge-linked entities across boundaries, which our generator guarantees by construction; in a real dataset, the rate at which this pattern arises would depend on the empirical distribution of cross-tenant entity overlap.

Two models. We evaluate two open-weights models (24–30B), one MoE and one dense, across three seeds per model. We do not evaluate frontier closed models or smaller/larger open models; the qualitative pattern may differ at scale.

Manual audit scope. The HARDENED scorer is checked on a stratified, non-blind sample of 100 responses balanced across models; a larger blind audit with independent annotators would give a stronger estimate, and we defer it to future work.

### XI Conclusion

We define and empirically characterize fragment-faithful, event-false recall in multi-tenant agent memory systems. Across 12 conditions on two open-weights instruction-tuned models, cross-boundary retrieval pipelines produce boundary-invalid recall at 99.1% pooled (97% to 100% per cell) once evidence from several tenants is exposed, while construction-attached boundary-preserving pipelines produce 0% in every cell. Cautious system prompting and the per-client-blocks aggregator do not materially reduce the rate. The failure is verifiable post-hoc only when the deployer has a trusted signal of whether fragments share a boundary; opaque-provenance verification is empirically and theoretically inadequate. Every citation is right; the event is wrong is the recurring pattern; Appendix J maps each claim to its evidence.

### Ethical Considerations

The MnemBound corpus is fully synthetic: no real SOC data, tenant or user identifiers, or incident records are used. All entities (users, hosts, files, processes, malware names, CVEs) are generated from a seed, and any resemblance to real-world entities is coincidental. The two evaluated open-weights models are publicly released under permissive licenses, and no human subjects are involved. We make no vendor disclosure because the failure mode is architectural rather than a code-level vulnerability. We release the benchmark and analysis tools so that system designers can detect and mitigate the failure mode in their own deployments.

### LLM Usage Statement

LLMs were used in two roles. First, the two evaluation targets (Qwen3-30B-A3B-Instruct-2507-FP8 and Mistral-Small-3.2-24B-Instruct-2506-FP8) are themselves the subject of study (§V, §VI). Second, LLMs were used for editorial purposes in this manuscript with author inspection of all outputs. No content, code, table, or figure was generated by an LLM without author inspection; all empirical numbers were produced by deterministic Python scripts whose source is released in the artifact.
