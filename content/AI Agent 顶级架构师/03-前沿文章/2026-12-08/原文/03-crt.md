# 原文存档｜Deterministic Conflict Resolution for Shared Memory in Multi-Agent LLM Systems

> 来源：arXiv 2611.41382　｜　日期：2026-11-30
> 原文链接：https://arxiv.org/abs/2611.41382
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Multi-agent language model systems increasingly rely on shared, persistent memory to coordinate specialized agents, yet existing memory mechanisms provide limited support for resolving contradictory writes in a deterministic, auditable manner. Conventional approaches such as last-write-wins, summarization, and model-based judging may overwrite valid information, depend on non-deterministic decisions, or allow repeated unsupported claims to gain legitimacy. This paper presents the Conflict Resolution Tracer (CRT), a deterministic, zero-LLM middleware for conflict resolution and concurrency control in shared agent memory. CRT enforces a fixed write pipeline comprising provenance validation, oscillation detection, per-path locking, evidence-based arbitration, and immutable lineage tracking. Conflicting claims are scored deterministically from recency, middleware-verified evidence confidence, and domain-specific historical trust, with agent-reported confidence excluded from arbitration. When competing claims are insufficiently distinguishable, CRT abstains and preserves both alternatives rather than forcing an arbitrary decision. We evaluate CRT on three heterogeneous benchmarks spanning real-world rumor verification, multi-provider question answering, and synthetic multi-agent memory. Compared with last-write-wins, CRT improves selective accuracy on every track, significantly so only on the synthetic MSM benchmark, and lowers the incorrect-overwrite rate by 67.8% on QACC and 45.3% on MSM while deciding fewer cases. These gains come at the cost of lower coverage, an explicit precision–coverage trade-off introduced by abstention. The results show that deterministic middleware can deliver reproducible, auditable conflict resolution while preserving disputed information and reducing silent state corruption.

#### Index Terms:

### I Introduction

Language models are now deployed as teams of specialized agents (e.g., triage, policy lookup, drafting) that share a long-lived memory [1], increasingly in high-stakes domains such as healthcare [2]. The arrangement only works if that memory stays coherent, and nothing guarantees it will, because each agent is a statistical predictor with no self-consistency guarantee [3]. Existing solutions treat coherence as a problem of scale. Larger contexts, summarization, and retrieval [4] each stretch how much the agents can see, while live contradiction resolution is left to ad-hoc heuristics [5]. The interoperability protocols standardize transport, discovery, and tool invocation and push state reconciliation down to the application layer [6].

Three failures follow. The last write in a race silently overwrites a correct one, and early facts in a long context become invisible because of where attention lands [7]. A claim repeated often enough starts to pass for one backed by evidence. Each of these comes from a missing reconciliation rule, and a stronger model would leave all three in place.

We introduce the Conflict Resolution Tracer (CRT), a deterministic middleware that sits between the agents and storage. Every write follows one fixed, inspectable path that can be replayed to the same outcome, and a close call is kept as two alternatives.

Research questions. We ask whether conflicting claims can be adjudicated reproducibly (RQ1), concurrent writes sequenced without agent coordination (RQ2), legitimacy by repetition prevented (RQ3), and provenance and trust modeled so decisions stay auditable as reliability accumulates (RQ4).

Contributions.

1. 
A deterministic write pipeline with no LLM in the loop, in which every conflict decision can be replayed and explained from its component scores (Sec. III).

2. 
An arbitration score Ψ that resists manipulation by construction. Agent-reported confidence is stored for audit and never consumed, and trust is isolated per domain.

3. 
Abstention as a first-class outcome. When the score gap falls below a threshold, both claims are preserved.

4. 
An evaluation across three tracks that quantifies the resulting precision/coverage trade-off against last-write-wins and against weight ablations (Sec. IV).

### II Related Work

#### II-A Multi-Agent LLM Memory and the Reconciliation Gap

Recent frameworks organize LLMs into role-specialized teams that share a workspace [1], and their members keep memory streams they periodically reflect on [8]. Surveys of agent memory catalogue read, write, and reflect mechanisms [5]. In every surveyed design the memory is append-only or summarization-driven, and none of them says what happens when two agents assert incompatible values for the same key. Interoperability standards delegate that question to the application layer [6]. The gap matters because LLMs contradict both themselves and their sources. Hallucination is well documented [3], attention placement hides mid-context facts [7], and models are neither consistently faithful to retrieved evidence nor consistently stubborn against it [9]. The usual mitigation is an LLM judge that scores the competing candidates [10]. Such a judge shows positional and verbosity bias, shifts with prompt order [11], and relies on verbalized confidence that is self-reported and gameable [12]. A learned judge is also exposed to adaptive adversarial inputs [13]. Since its decisions cannot be replayed, it also cannot furnish the audit trail a memory of record requires. CRT supplies the missing policy layer and removes the model from arbitration entirely.

#### II-B Truth Discovery, Provenance, Trust and Abstention

Reconciling claims from sources of unequal quality is a long-standing data-integration problem. Truth discovery jointly estimates source reliability and fact veracity [14] and corrects for copying between sources [15], but both are global fixed-point computations, and a live shared memory needs to decide a single write synchronously. Provenance research supplies why-, how-, and where-lineage [16], which CRT instantiates as a hash-linked chain. Reputation systems supply longitudinal source quality [17] along with the identity attacks it invites [18], which is why CRT isolates trust strictly per domain. Symbolic truth maintenance formalizes retraction under contradiction [19], though it presumes logical sources where ours are statistical. The reject option, which trades coverage against error [20] and was later formalized as selective classification [21], is the classical form of withholding a decision and pays most where errors are costly, as in clinical screening [22]. Neural confidence is poorly calibrated [23] and accuracy varies across architectures on a fixed task [24], so CRT scores evidence the middleware has verified, ignores model-reported certainty, and reports Wilson intervals [25].

#### II-C Concurrency Control and Replica Conflict Resolution

Databases solved write races with locking and validation decades ago [26]. Weakly consistent stores must also merge divergent replicas. Bayou attaches application-supplied merge procedures [27], Dynamo exposes sibling versions and in practice resolves by last-write-wins [28], and CRDTs converge by algebraic construction [29]. Peer-to-peer energy markets pose a related coordination problem [30]. Convergence, though, says nothing about correctness, since last-write-wins follows whichever write carries the larger timestamp regardless of evidence, and a timestamp order encodes causality alone [31]. Agreement protocols likewise settle which write is ordered first and leave open which claim is true. CRT keeps the systems discipline of per-key mutual exclusion and durable lineage, replaces timestamp dominance with an evidence-weighted score, and treats a near-tie as an abstention in its own right.

### III Methodology

#### III-A Problem Formulation

Let 𝒜={a1,a2,…,an}A=\{a_{1},a_{2},,a_{n}\} be a set of agents sharing a common memory store ℳM. The store is a key-value map from memory paths p∈𝒫pP to stamped claim packets u∈𝒰uU. A claim packet uu carries a payload, a timestamp, evidence, and a self-reported confidence, the last of which is stored for audit and never used in arbitration.

When agent aia_{i} writes to path pp and ℳ⁡(p)=∅M(p)=, the claim is committed directly. When ℳ⁡(p)=u𝑒𝑥M(p)=u_{ {ex} }, the incoming claim u𝑖𝑛u_{ {in} } conflicts with it, and arbitration must decide which of the two to commit, or whether the conflict cannot be settled at all.

An arbitration rule that does this job needs five properties: manipulation resistance, calibrated abstention, longitudinal trust with decay, determinism (identical inputs give identical outcomes), and auditability by component scores.

#### III-B Architecture Overview

CRT has three logical layers (see Fig. 1), and the split keeps probabilistic agent reasoning apart from deterministic state management. Layer 1 (Agent Layer): LLM-enabled agents reach shared memory only through the HTTP Client SDK and submit a six-field raw Universal Memory Format (UMF) packet. They cannot supply provenance or authority metadata. Layer 2 (CRT Core): the deterministic core runs the four-stage pipeline with no LLM anywhere in it. Layer 3 (Persistent Storage): holds active, pending, and archived packets together with lineage, trust, and provenance records.

#### III-C Universal Memory Format

#### III-C1 UMF Schema and Stamping

CRT separates what an agent provides from what the middleware verifies. A write begins as a lean 6-field Universal Memory Format (UMF) packet whose schema is configured with extra="forbid", so an agent cannot spoof authority or confidence. The middleware then stamps six immutable fields: provenance_id, ingested_at, content_hash, source_type/id, authority_score and verified_confidence, all computed in Stage 1 and frozen before Stage 3.

#### III-D Four-Stage Pipeline

Every incoming claim passes through the four stages shown in Fig. 1. Any stage can reject or freeze the claim on its own, and only a claim that clears all four reaches a durable commit.

Fig. 1: CRT write pipeline. Agent claims enter through the Client SDK and traverse four deterministic stages. Invalid claims are rejected, oscillating paths are frozen, and lock contention produces a retryable busy outcome. Conflicts are either resolved using Ψ or retained as an active claim plus a pending alternative.

Stage 1 (Provenance Validation):
Each raw claim is validated against a strict schema (extra="forbid"). Unknown fields, and any middleware field an agent tries to supply itself, cause a fail-closed rejection. Verified confidence is computed from the highest-ranked evidence record as C=α⁡(type)⋅relevanceC=(type)relevance, where α comes from a provider-blind authority hierarchy: 1.00 for gateway-attested user input, 0.90 for a database record, 0.85 for tool output such as a sensor reading [32], 0.75 for a document reference, 0.30 for a bare agent claim, and 0.10 for unsigned or unattested evidence. For elevated evidence CRT verifies a canonical Ed25519 binding. An invalid, expired, or replayed signature causes rejection, and an unsigned claim drops to the lowest authority tier.

Stage 2 (Loop Detection and Locking):
A per-path sliding window tracks write rate, value oscillation, and which agents are involved. If oscillation crosses a threshold, the request exits with Loop Frozen before any lock is taken, and this one check is what blocks legitimacy by repetition. Otherwise the pipeline tries to acquire a token-based per-path lock, which is released once compare-and-commit completes or the write aborts. If another writer holds the lock, the request exits with Lock Failed and may be retried.

Stage 3 (Conflict Resolution):
When an incoming claim contradicts the existing record, the Conflict Resolution Engine computes a scalar score Ψ∈[0,1][0,1]:

| Ψ⁡(u)=wR⋅R⁡(u)+wC⋅C⁡(u)+wT⋅T⁡(u)(u)=w_{R} R(u)+w_{C} C(u)+w_{T} T(u) |
| (1) |
with weights (wR,wC,wT)(w_{R},w_{C},w_{T}) summing to 1 and defaulting to (1/3,1/3,1/3)(1/3,1/3,1/3) (see Sec. V). The three components are:

• 
R⁡(u)R(u): Recency, an exponential decay from the claim timestamp to the shared reference time t𝑟𝑒𝑓t_{ {ref} },

| R(u)=e−λ(t𝑟𝑒𝑓−u.𝑡𝑖𝑚𝑒𝑠𝑡𝑎𝑚𝑝),R(u)=e^{-(t_{ {ref} }-u.{timestamp})}, |
where the decay constant λ=ln⁡2/hR= 2/h_{R} is set by a deployment half-life hRh_{R} (default 2424 h; per-track values in Sec. IV).

• 
C⁡(u)C(u): Verified Confidence, the evidence score the middleware computed in Stage 1. The confidence the agent reported about itself plays no part in it.

• 
T⁡(u)T(u): Historical Trust, the agent’s domain-specific reliability score from the trust manager, strictly isolated per domain, with Wilson 95% intervals and a 30-day decay toward neutral.

Decision rule. Let δ=|Ψ⁡(u𝑖𝑛)−Ψ⁡(u𝑒𝑥)|=|(u_{ {in} })-(u_{ {ex} })| and let τ be the uncertainty threshold (default 0.050.05). Scores are quantized to 12 decimal places before comparison so that floating-point ties resolve the same way on every platform. The engine applies:

| outcome={u𝑖𝑛​ winsΨ⁡(u𝑖𝑛)>Ψ⁡(u𝑒𝑥),δ≥τu𝑒𝑥​ winsΨ⁡(u𝑒𝑥)≥Ψ⁡(u𝑖𝑛),δ≥τunresolvedδ<τoutcome={cases}u_{ {in} } wins&(u_{ {in} })>(u_{ {ex} }),\ ≥\\[2.0pt]
u_{ {ex} } wins&(u_{ {ex} })≥(u_{ {in} }),\ ≥\\[2.0pt]
unresolved&<{cases} |
When the outcome is Unresolved, both claims are kept.

Stage 4 (Commit and Lineage):
The resulting state is persisted to the SQLite store, where a winner is committed as active. A loser is archived, never deleted. When the outcome is unresolved, the existing record stays active and the incoming claim is stored as a pending conflict. Each record gets a lineage node that binds a SHA-256 content hash to its parent provenance identifiers, so a stored hash that disagrees with the recomputed digest exposes an inconsistent record.

#### III-E Trust Modeling

Trust TT is an observed statistic kept per agent and per domain. It changes only through externally adjudicated outcomes, is penalized for small samples, decays toward uncertainty, and never crosses domains. The raw score is Traw​(a,d)=correct​(a,d)/total​(a,d)T_{raw}(a,d)=correct(a,d)/total(a,d), with a neutral cold start T=0.5T=0.5 when total=0total=0. For high-stakes gates CRT uses the Wilson 95% lower bound as conservative trust:

| TWilson=p^+z22​n−z​p^​(1−p^)n+z24​n21+z2n,T_{Wilson}={ {p}+{z^{2} }{2n}-z{ { {p}(1-{p})}{n}+{z^{2} }{4n^{2} } } }{1+{z^{2} }{n} }, |
| (2) |
where p^=correct/total{p}=correct/total, n=totaln=total, and z=1.96z=1.96 [25]. Trust decays toward the neutral prior with a 30-day half-life,
Tnow=0.5+(Tlast−0.5)​e−γ​Δ​tT_{now}=0.5+(T_{last}-0.5)e^{- t}, γ=ln⁡2/(30×86400)= 2/(30× 86400),
so an agent that was reliable months ago but has since gone quiet drifts back toward 0.50.5. This decay is separate from recency RR, which acts on a different signal at a different timescale. Domain isolation admits no exception: an agent trusted in coding starts at neutral cold-start trust the first time it acts in medical, with no silent fallback to a global average, which stops a reputation earned in one area from overriding a specialist in another and caps what a compromised or Sybil identity can accumulate [18].

### IV Experiments and Results

#### IV-A Experimental Setup

We evaluate CRT on three tracks chosen to differ in character. Each source is stamped once with a normalized timestamp, and the frozen claim set is reused unchanged across every resolver policy. Provider identity is checked fail-closed, so a mismatch is recorded as a failure and never silently substituted. Proportions carry Wilson 95% intervals computed from exact counts [25].

PHEME: Real-world rumor verification [33] over 9 events, 6,425 threads, 105,354 tweets, and 1,950 evaluable instances. The gold label is event- and thread-level veracity from the PHEME annotation. Recency comes from tweet timestamps with a 7-day half-life, confidence from a lexicon-based stance extractor, and trust from training events only, with no cross-contamination.

QACC: Multi-provider question answering over 500 questions, 4,823 sources, and 495 evaluable cases. The gold label is the answer adjudicated against frozen web evidence. Recency and trust are held at a neutral 0.5, which leaves evidence-derived confidence CC as the only signal separating competing claims.

MSM: A synthetic structural benchmark with 4 seeds, 192 personas, 3,456 units, and 3,337 claim-bearing units. The gold label is a deterministic structural readout for each persona–question pair. Recency RR comes from synthetic timestamps with a 30-day half-life, confidence is C=α⁡(source type)⋅coverageC=(source type)coverage, and trust TT is per-source per-question reliability estimated from training units.

Determinism is the central claim, so every reported number can be regenerated from the frozen claim sets and a fixed resolver configuration. Implementation, claim sets, and analysis scripts will be released on publication.

#### IV-B Baselines and Metrics

TABLE I: Per-policy results on all three tracks. Sel = selective accuracy (correct/decided), Cov = coverage (decided/all), OW = incorrect overwrites as a count and as a percentage of decided cases. Strict accuracy is the product Sel ×× Cov. Compare policies by OW rate, since the raw count depends on how many cases each policy decided, and recency-only’s zero on MSM rests on just 192 decisions. PHEME OW cannot be evaluated because its gold labels are thread-level veracity.

| PHEME |
| QACC |
| MSM |
| Method |
| Sel |
| Cov |
| OW |
| Sel |
| Cov |
| OW nn (%) |
| Sel |
| Cov |
| OW nn (%) |
| full |
| 17.66 |
| 73.74 |
| — |
| 42.16 |
| 20.61 |
| 4 (3.9) |
| 69.17 |
| 57.73 |
| 254 (12.7) |
| evidence-only |
| 13.59 |
| 100.0 |
| — |
| 41.75 |
| 20.81 |
| 4 (3.9) |
| 57.74 |
| 83.74 |
| 701 (24.2) |
| trust-only |
| 15.54 |
| 100.0 |
| — |
| 42.35 |
| 17.17 |
| 0 (0.0) |
| 63.97 |
| 53.96 |
| 248 (13.3) |
| recency-only |
| 16.00 |
| 100.0 |
| — |
| 42.35 |
| 17.17 |
| 0 (0.0) |
| 45.83 |
| 5.56 |
| 0 (0.0) |
| fixed-neutral |
| 13.59 |
| 100.0 |
| — |
| 42.16 |
| 20.61 |
| 4 (3.9) |
| 63.20 |
| 32.55 |
| 174 (15.5) |
| last-write |
| 16.00 |
| 100.0 |
| — |
| 38.37 |
| 89.49 |
| 54 (12.2) |
| 58.83 |
| 96.56 |
| 777 (23.3) |
We compare the full CRT rule (wR,wC,wT)=(1/3,1/3,1/3)(w_{R},w_{C},w_{T})=(1/3,1/3,1/3) against evidence-only (0,1,0)(0,1,0), trust-only (0,0,1)(0,0,1), recency-only (1,0,0)(1,0,0), fixed-neutral-trust (T=0.5T=0.5), and last-write-wins (LWW). All policies receive identical stamped claims, and the weight-ablation policies differ from the full rule only in resolver weights.

We report four quantities. Coverage is the fraction of instances resolved. Strict accuracy counts every abstention as an error, so it is the share of correctly resolved cases over all cases. Selective accuracy is the share of resolved cases that are correct. An incorrect overwrite (OW) occurs when the gold value is present among the claims, CRT decides, and the winner it picks is wrong. Strict and selective accuracy sit at the two ends of the reject-option trade-off [20]. Abstaining can only lower strict accuracy, so it pays off only when it buys precision and spares correct state.

Component discrimination measures how often a single component decides the outcome, with a different probe per track. On PHEME we use a removal probe: zero one component’s weight and record whether the decision flips. On MSM, where the synthetic design lets components vary independently, we use an argmax probe: find which claim wins on that component alone with the others at a neutral 0.5, and match it against the full-rule winner. The two probes answer different questions, so their values should not be compared across tracks.

Provider and Transport Failures:
For QACC each source was assigned to one provider by round-robin (1,612 OpenAI, 1,603 Ollama, 1,608 Groq). A separate 30-source sub-experiment queried all three providers and yielded the 7 cases on which agreement could be measured. Only successfully parsed outputs entered the frozen set.
A Groq transport failure is an HTTP 429 rate limit or an unparseable payload after a single attempt, and 1,357 of the 1,608 Groq requests (84.4%) failed this way. A failed request produces no claim and never enters the frozen memory set, so the Groq portion of the set is simply smaller, and we draw no conclusion about provider quality from it. Provider blindness held throughout: across the 4,823 assigned sources there were 0 identity mismatches.

#### IV-C Results

Fig. 2: Determinism under serial and concurrent submission across three workloads. The state hash
combines record content with the active/pending label. Serial replay reproduces the
same hash in every run. Concurrent submission reproduces it in 30% of runs on W1 and in none on W2
or W3. All operations are preserved in every workload (30/30, 12/12 and 20/20), so a hash mismatch
reflects variation in labels alone, with no data lost.

Fig. 3: QACC policy comparison over 495 evaluable cases. Coverage, strict accuracy, selective
accuracy and resolved rate for the full rule, the four weight ablations and last-write-wins. The
full rule and the ablations cluster at high selective accuracy and low coverage. Last-write-wins
buys coverage and strict accuracy at a visibly lower selective accuracy. Trust-only and recency-only
coincide because RR and TT are neutral on this track by construction.

Table I reports every policy on every track. The pattern on all three is a precision/coverage trade. CRT decides fewer cases than LWW and is more often right when it does decide. Selective accuracy rises from 16.00% to 17.66% on PHEME, from 38.37% to 42.16% on QACC (Fig. 3), and from 58.83% to 69.17% on MSM. Under a two-proportion zz-test only the MSM gain is significant (z=7.56z=7.56, p<10−4p<10^{-4}). The PHEME and QACC gains sit inside sampling noise (p=0.20p=0.20 and p=0.48p=0.48), so we claim no precision improvement on those two tracks. Strict accuracy, which charges every abstention as an error, moves the other way: 39.93% [38.30, 41.56] for the full rule against 56.80% [55.13, 58.43] for LWW on MSM (Wilson 95%). That is the arithmetic of deciding 57.73% of cases where LWW decides 96.56%.

Incorrect overwrites, the quantity that matters for safety, fall on QACC from 54 under LWW to 4 under the full rule, a 92.6% drop in count and a 67.8% drop once normalized by the number of decisions (12.19% to 3.92% of decided cases). On MSM they fall from 777 to 254, a 67.3% drop in count and 45.3% in rate (23.28% to 12.73% of decided cases). Both rate reductions are significant (p=0.015p=0.015 on QACC, p<10−4p<10^{-4} on MSM), unlike the selective-accuracy gains, so abstention lands disproportionately on the cases LWW gets wrong.

Determinism and concurrency. Fig. 3 isolates the reproducibility claim. Serial replay reproduces an identical state hash in every run on all three workloads, which is the property the arbitration algebra is built to guarantee. Concurrent submission of the same operations reproduces it in 30% of runs on W1 and in none on W2 or W3. The divergence is confined to which claim carries the active label. No update is lost. Concurrency costs only the reproducibility of the label assignment.

On PHEME the lexicon stance extractor is the binding constraint. Verified confidence dominates, recency and trust contribute little on noisy short text, and every single-component policy decides all 1,950 instances while the full rule abstains on 26%. Averaging three components shrinks the score gap by roughly a factor of three whenever two of them barely separate the candidates, which pushes δ below τ. On QACC, RR and TT are neutral by construction, so evidence is the only differentiating signal. Trust-only coincides with recency-only, full coincides with fixed-neutral-trust, and the resulting ties explain the low coverage, with the full rule deciding 102 cases against 103 for evidence-only. The OpenAI win share cannot be distinguished from its share of contributed sources. On MSM, where evidence types and source reliabilities are structurally separable, the full rule draws on all three components. Recency-only is degenerate at 5.56% coverage because synthetic timestamps tie often, and dropping trust costs the most, with evidence-only nearly doubling the overwrite rate to 24.2%. Judged by overwrite rate, the one quantity comparable across policies, the full rule leads every non-degenerate policy on both evaluable tracks (3.9% on QACC, 12.7% on MSM).

Component discrimination (Sec. IV-B) shows which signal drives decisions. On PHEME the removal probe flips the decision for evidence in 30.41% of cases, for trust in 10.36%, and for recency in 7.44%, consistent with the lexicon extractor being the binding constraint. On MSM the argmax probe agrees with the full-rule winner for trust in 66.2% of decided cases, for recency in 58.8%, and for evidence in 57.8%. No single component reproduces the full rule, so the equal weights sit on a flat plateau with no sharp optimum in sight.

### V Discussion

Design and abstention. Constant weights and a canonical Ψ make identical inputs yield identical outcomes, and everything else in the design rests on that. The most consequential choice is to ignore self-reported confidence. Doing so removes inflation attacks [12], at the cost of a flat per-type authority hierarchy that does not model quality within a type and that a valid key-holder can still game by misrepresenting content type. Abstention is equally deliberate, and the results back it, since overwrite rates fall significantly on both measurable tracks. Trust is learned only from external verification and isolated per domain, which blocks repetition attacks and cross-domain laundering. Cold-start agents receive neutral trust, and CRT cannot repair a weak evidence extractor.

Weight selection. The equal weights are a static default, and the component probes show that the informative signal changes with the domain (evidence on PHEME, trust on MSM). The adjudicated outcomes that update trust could also fit per-domain weights and τ by minimizing an expected cost cow​Pow+cab​Pabc_{ow}P_{ow}+c_{ab}P_{ab} over the incorrect-overwrite and abstention rates, as in the cost-optimal reject rule [20]. A clinical memory, where a wrong commit far outweighs a deferral [2], calls for a large cow/cabc_{ow}/c_{ab}, whereas time-critical advice tolerates less deferral. Weights could also adapt online via reinforcement learning [13]. To stay deterministic, learned weights must be frozen into versioned epochs recorded in the lineage, so each decision replays under the weights then in force, and updates bounded, since adaptation hands a lever to whoever influences adjudication.

Overhead and limitations. Excluding LLM generation, mean committed-write latency is 499.6 ms on the compatible workload (W2) and 841.3 ms on the conflicting one (W3), against 892.7 ms and 1,628.6 ms under a fully serial store, a 1.8 to 1.9×× improvement, and per-path locking confines serialization to same-path writes. Strict accuracy stays below last-write-wins on all three tracks, so a deployment that must answer every query and can tolerate silent corruption would prefer LWW, and the sweep does not establish (1/3,1/3,1/3)(1/3,1/3,1/3) as optimal. On real data, evidence extraction is the binding constraint. The 84.4% Groq failure rate rules out any provider-quality comparison. Concurrent distinct-path submission can surface spurious pending conflicts (Fig. 3), a process-local race that loses no data but needs fixing before multi-writer deployment, and distributed concurrency control [26] remains future work.

### VI Conclusion

We presented the Conflict Resolution Tracer (CRT), a deterministic middleware with no LLM in the loop that enforces memory coherence in multi-agent systems. By replacing probabilistic judging with a fixed algebra, CRT turns shared memory into a controlled, auditable knowledge store, and it gives a principled way to abstain and preserve history when the available evidence cannot separate two conflicting claims.

Across three benchmark tracks CRT behaves as a precision-oriented resolver. It significantly reduces the incorrect-overwrite rate on both tracks where gold values are recoverable (68% on QACC and 45% on MSM among decided cases) and improves selective accuracy on every track, significantly on the synthetic one. It decides fewer cases and so scores lower on strict accuracy. For a memory of record, where a silently corrupted fact is the expensive error and a deferred one is cheap, that is the intended trade. Future work will strengthen evidence extraction for unstructured inputs, learn per-domain weights and τ from explicit decision costs, and extend path-level concurrency control to distributed storage.
