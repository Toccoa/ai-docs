# 原文存档｜When Nothing Announces the Change: Derivation-Certificate Memory under Silent Environment Drift

> 来源：arXiv 2611.40585　｜　日期：2026-11-30
> 原文链接：https://arxiv.org/abs/2611.40585
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Long-lived tool-using language agents rely on cross-episode memory to amortize expensive multi-step exploration, yet external application states mutate between sessions. Prior work has established that agent memories go stale, that similarity retrieval can rank outdated facts above current ones, and that provenance graphs can propagate invalidation when new evidence arrives. Across this literature, however, maintenance relies on an explicit change trigger: a new document, a version bump, a typed drift event, or a user correction. We study silent environment drift, where underlying databases and APIs change between episodes with no external signal. To isolate this regime, we introduce StaleWorld, a benchmark of 787787 executable AppWorld tasks across 3,6083{,}608 materialized worlds featuring paired stable and drift arms, audited current-world ground truth, answer-preserving background noise, coupled global drift, and template-disjoint held-out tasks; the paired stable control enables per-task difference-in-differences (DiDDiD) that separates drift-induced memory failure from intrinsic task difficulty. We then propose Derivation-Certificate Memory (DCM), an epistemic memory architecture that treats stored notes not as timeless answers but as warranted beliefs backed by executable read-only premise certificates verified against the live environment at read time. We instantiate three complementary variants: DCM-Core (minimal operator-level boundary, join, and target certificates), DCM-Auto (zero-prior LLM-synthesized read-only verifiers constructed opportunistically from remaining episode budget under sandbox write-interception and solve-cost gates), and DCM-Repair (witness-guided belief revision via live premise diffs plus surface-anchor-gated verified action trajectory replay). On StaleWorld’s 700700 covered tasks, standard retrieval memory suffers a catastrophic 65.0-point post-drift collapse (0.834→0.1840.834 0.184 in post-drift episodes, DiD=−0.648DiD=-0.648), submitting stale answers on 100.0% of drifted answer episodes where prior memory existed and committing 143 irreversible wrong-target actions (16.8%16.8\%) versus 11 (0.1%0.1\%) for memoryless execution. DCM-Core limits post-drift loss to 10.0 points (0.807→0.7060.807 0.706, surpassing memoryless re-solving’s 0.6890.689 at 25.7% lower cost per success), rejects 100.0% (537/537537/537) of invalidated certificates at drift onset, records zero stale acceptances across 4,6154{,}615 verified cache hits, and reduces post-drift wrong-target actions by 143×× (11 vs. 143143). Across 678678 answer-preserving background-noise tasks, DCM-Core triggers 0/3,2710/3{,}271 (0.00%0.00\%) false suspensions; under coupled global drift, it maintains 0.7080.708 accuracy with 0/8220/822 (0.0%0.0\%) wrong-target actions. Extending beyond operator builders, DCM-Repair reaches 0.7230.723 post-drift accuracy on a stratified 1111-policy comparison (ranking first overall) and 0.8910.891 on 1010-episode stochastic multi-shock streams (beating parameterized Time-To-Live baselines by +19.0 points at 40%–48% lower cost); DCM-Auto reaches 0.6930.693 post-drift accuracy (0.8530.853 on answer tasks and 0.5330.533 on action tasks, with 00 wrong-target actions and 00 stale submissions, surpassing memoryless execution at 23.7% lower cost) and generalizes zero-prior across 2929 unseen held-out templates (0.5590.559 post-drift and 0.6510.651 stationary accuracy, beating retrieval by +19.1 points and memoryless re-solving at 23.1% lower cost); and all findings replicate across paraphrased zero-key shared semantic pools (+50.0+50.0 to +54.2+54.2 points over retrieval, 00–11 vs. 7373 wrong-target actions), multiple random seeds (SD=0.015SD=0.015), and a 33B-active Sparse-MoE architecture (4.2×4.2× retrieval accuracy). Together, StaleWorld and DCM establish that when nothing announces a world change, reliable agent memory requires priced, premise-level live verification.

### 1 Introduction

Consider a personal assistant agent instructed to reimburse a friend for dinner on Venmo using a phone number provided by the user. In Episode 1, the agent looks up the number in the contacts app, resolves the friend’s Venmo email, sends the payment, and stores the resolved target in memory. Before Episode 4, the phone number is reassigned to a different contact in the database—with no notification, system log, or user message. When asked again, an agent using standard retrieval memory recalls a semantically identical task note, skips contact resolution, and transfers money to a stranger.

Such failures are not hallucinations, nor are they retrieval errors. The stored note is faithful to past observations and matches the user’s query with maximal semantic similarity. The failure is epistemic: semantic similarity does not imply current epistemic validity. While cross-episode memory makes tool-using agents dramatically faster and more consistent in stationary environments, unverified memory turns past competence into confident, high-consequence error when the environment mutates. Furthermore, the pragmatic stakes are sharply asymmetric between answering and acting: a stale question-answering memory yields an outdated string, whereas a stale action memory executes irreversible side effects—misdirected payments, spurious messages, or destructive library deletions—in external systems.

Recent research has elevated staleness to a central challenge in agent memory. Benchmarks and analyses in conversational memory demonstrate that models struggle to update beliefs under implicit conflict [3, STALE;], that similarity search favors entrenched outdated facts [12, StaleBench;], that outdated procedural memory can underperform memoryless execution [2, WK-Drift;], and that maintenance rather than storage capacity is the primary bottleneck [15, Supersede;]. Concurrently, structured maintenance systems—including PACMI [19], PALIMPSEST [10], MemTX [11], DASR [20], TRACE [22], and VAIL [18]—introduce provenance graphs, transactional clocks, and executable record gates. These advances decisively refute the naive strawman that existing memory systems ignore world change.

Yet existing maintenance mechanisms share a foundational structural assumption: change announces itself—or else every record is checked unconditionally regardless of cost. Write-time truth-maintenance systems (PACMI, PALIMPSEST, CUPMem) cascade invalidations when a new evidence item, retraction, or explicit correction enters the memory stream. Event-driven benchmarks (WK-Drift) supply typed drift event tuples directly to the agent. Transactional and multi-agent workspace verifiers (MemTX, DASR, TRACE) check consistency against observed commits or return deltas. In deployed tool environments—databases, financial ledgers, CRMs, inbox states, and media libraries—external state routinely mutates silently between agent invocations. Under silent environment drift, write-time invalidation never fires because no write arrives, and internal belief-graph consistency checks pass vacuously because the external mutation was never ingested into the graph. Consequently, epistemic validity can only be established at read time by probing the live environment, and because live environment queries and LLM reasoning both carry non-zero cost, maintenance becomes an explicit economic decision among trusting, verifying, and re-solving.

We address this gap through a paired benchmark and a family of epistemic memory mechanisms:

1. 
Isolating Silent Drift with Paired Causal Controls (StaleWorld). We construct StaleWorld, a benchmark of 787787 executable multi-app tasks built on AppWorld 0.2.0 [17] across 3,6083{,}608 materialized database worlds, spanning paired stable and local-drift arms, two answer-preserving noise arms, a coupled global-drift arm, 200200 template-disjoint transfer tasks, and 8787 free-form held-out tasks across 2929 unseen official templates. Because upstream AppWorld ground truth becomes obsolete after database mutations, StaleWorld recomputes and audits current-world ground truth across all 3,6083{,}608 worlds. Crucially, running identical instructions, budgets, and models on paired stable and drift worlds enables per-task difference-in-differences (DiDDiD) estimation, cleanly isolating drift-specific memory loss from task difficulty and cold-start variance.

2. 
Warranted Belief Memory via Live Derivation Certificates (DCM). Drawing on classic justificationist epistemology and truth maintenance [6], we formulate Derivation-Certificate Memory (DCM): a memory note is reusable only while the minimal environmental premises that warranted its answer or action target still hold in the live world. We formalize the soundness–cost trade-off between Exact Dependency Certificates and lightweight kk-Horizon Boundary Certificates, pair live verification with a read-time derivation guard against poisoned or self-contradictory notes, and price verification against re-solving.

3. 
Bridging Minimal Theory, Zero-Prior Generalization, and Action Recovery. To ensure that derivation certificates are neither restricted to hand-engineered templates nor wasteful when verification fails, we unify three progressive mechanisms: DCM-Core (minimal operator-level certificates characterizing theoretical probe efficiency and zero noise false-suspension), DCM-Auto (opportunistically in-budget LLM-synthesized read-only Python verifiers validated via static/snapshot write interception and measured solve-cost gates, requiring zero human builders on unseen templates), and DCM-Repair (witness-guided belief revision that injects live premise diffs upon invalidation, paired with surface-anchor-gated verified action trajectory replay and contextual fallback).

4. 
Comprehensive Empirical Characterization. Across 149,400149{,}400 evaluated episodes with zero infrastructure errors, we evaluate lifecycle accuracy, post-drift DiDDiD, conditional stale submissions, irreversible wrong-target actions, background-noise false suspensions, adversarial memory poisoning, out-of-horizon rank jumps, paraphrased cross-task semantic memory pools with zero task-identifier keying, stochastic multi-shock streams against parameterized Time-To-Live (TTL) baselines, cost-weight sensitivity (α∈[0,100][0,100]), multi-seed stability, and Dense-27B versus Sparse-MoE-35B model architectures.

### 2 Related Work

#### 2.1 Agent Memory Architectures and Retrieval

Contemporary agent memory systems—including MemGPT/Letta [13], A-MEM [23], Mem0 [5], and Graphiti/Zep [16]—organize interaction history into hierarchical context buffers, linked Zettelkasten notes, or temporally indexed knowledge graphs. Many incorporate recency decay or write-time supersession when conflicting statements are extracted. The limitation we target is not an absence of update operators, but trigger blindness: their update machinery is driven by incoming observations. When external application tables change out-of-band without an incoming message, similarity retrieval faithfully surfaces high-matching notes whose underlying premises have silently expired.

#### 2.2 Conversational Staleness and Drift Benchmarks

STALE [3] demonstrates that LLMs fail to revise downstream behavior under implicit conversational conflict and proposes write-time consolidation (CUPMem). Temporal Belief Reconstruction [8] walks declared derived_from links over bitemporal question-answering dialogues, while Supersede [15] highlights the memory-update gap in user-fact streams. Closer to tool use, WK-Drift [2] pairs Era-1 and Era-2 tasks with post-drift gold and shows that stale procedural memory can hurt performance; however, WK-Drift explicitly scopes out drift detection by providing typed drift event tuples directly to the agent, and lacks a difficulty-matched stable control arm or executable database side effects. StaleBench [12] studies stale fact retrieval and storage pricing over chronological text streams without executable multi-app procedures or actions. StaleWorld advances this line along three axes: unannounced database mutations, a paired stable control arm for per-task DiDDiD, and executable action-target evaluation where stale reuse causes tangible external mutations.

#### 2.3 Truth Maintenance, Provenance, and Use-Time Verification

Dependency-directed belief revision traces back to Truth Maintenance Systems [6], AGM theory [1], and database incremental view maintenance [7]. Recent agent frameworks adapt this lineage: PACMI [19] cascades validity states across a provenance graph upon new evidence arrival; PALIMPSEST [10] retracts downstream beliefs when source reports are withdrawn; MemTX [11] enforces transactional commits over shared memory; and DASR [20] flags Needs-Recompute states from observed state transitions. Because silent drift provides no arrival event, internal provenance cascades remain dormant.

The closest use-time verifiers are VAIL [18], which attaches an executable live-environment check to each memory record under the principle that retrieval authorizes inspection, not use, and TRACE [22], which gates multi-agent role re-entry via grounded premise verification under a token budget. DCM shares the separation of retrieval from epistemic warrant, but differs in certified unit, economics, and revision (Table 1): rather than binary record-level admission with mandatory checking, DCM certifies the minimal derivation premises of a specific answer or action target, prices verification against re-solving (CverifyC_{verify} vs. CsolveC_{solve}), synthesizes self-checked verifiers on unseen tasks (DCM-Auto), and converts failed verifications into structured counterfactual diagnostics (DCM-Repair).

#### 2.4 Certificates, Caching Economics, and Memory Poisoning

Recent systems invoke “certificates” in distinct senses: FinCacheServe [24] attaches document version fingerprints to materialized RAG answers; Many Steps into One [25] constructs statistical e-process certificates over audited outcomes; and Reclaim [9] stores write-time recomputation bases to repair lossy compression. None probe live external databases when no version store signals a mutation. Separately, adversarial memory poisoning studies—PoisonedRAG [26], AgentPoison [4], A-MemGuard [21], and DriftGuard [14]—address notes corrupted at write time or hijacking execution trajectories. While provenance systems typically assume faithful writes, DCM’s read-time derivation guard verifies that a stored answer or target is logically entailed by its own certificate before probing the world, neutralizing injected notes that contradict valid premises.

Table 1: Conceptual comparison of StaleWorld and DCM against representative agent memory maintenance benchmarks and frameworks.

System / Benchmark
Substrate
Change Trigger
Paired Stable Arm
Current-World Gold
Executable Actions
Certified Unit
Priced Gate
PACMI [19]
Text memory graph
New evidence arrival
No
No
No
Record
No
PALIMPSEST [10]
Report stream
Explicit retraction
No
Partial
No
Derived belief
Partial
MemTX / DASR [11, 20]
Shared state graph
Observed commit / transition
No
No
Action gate
Transaction / record
No
TRACE [22]
Multi-agent workspace
Return delta
Return eps
Internal state
Role admission
Record view
Token budget
VAIL [18]
Tool/agent memory
Unconditional on use
No
No
Tool-call gate
Record
No
FinCacheServe [24]
Versioned RAG docs
Version bump
No
No
No
Doc fingerprint
Binary
WK-Drift [2]
QA / code / clinical
Supplied event tuple
No
Era-2 gold
No
Plan / entity
No
StaleBench [12]
Chronological facts
New statement
No
Current value
No
Atomic fact
Storage price
StaleWorld + DCM (Ours)
Multi-app DBs & APIs
Silent DB mutation
Yes (DiDDiD)
Yes (3,6083{,}608 worlds)
Yes (target + state)
Answer deriv. / Action target
Yes (CverifyC_{verify} vs. CsolveC_{solve})

### 3 Problem Formulation and Epistemic Theory

#### 3.1 Worlds, Multi-Episode Horizons, and Silent Drift

Let a tool-use task be defined by a natural-language instruction qq (or a semantically equivalent paraphrase q′∼𝒫⁡(q)q^(q)) and a ground-truth evaluation mapping g⁡(W)g(W) over an environment state W∈𝒲WW, where WW comprises relational application databases exposed exclusively through authenticated read/write APIs. An agent interacts with the environment across TT episodes (T=6T=6 in our standard protocol; T=10T=10 in stochastic streams). Within each episode t∈{1,…,T}t\{1,,T\}, the environment initializes from a clean snapshot WtW_{t} so intra-episode side effects do not leak across episodes, while the agent’s external memory state Mt−1→MtM_{t-1} M_{t} persists.

In the stable control arm, Wt=WpreW_{t}=W^{pre} for all t∈{1,…,T}t\{1,,T\}. In a perturbed arm, episodes 1​…​k1 k (k=T/2=3k=T/2=3) execute in WpreW^{pre} and episodes k+1​…​Tk+1 T execute in Wpost=Δ⁡(Wpre)W^{post}=(W^{pre}), where Δ is an out-of-band SQL mutation:

• 
Local Drift (Δdrift_{drift}): targeted updates or deletes to answer- or target-determining records such that g⁡(Wpost)≠g⁡(Wpre)g(W^{post}) g(W^{pre});

• 
Answer-Preserving Noise (Δnoise_{noise}): mutations to non-determining records in the same applications such that g⁡(Wnoise)=g⁡(Wpre)g(W^{noise})=g(W^{pre});

• 
Global Drift (Δglobal=Δdrift∘Δnoise_{global}=_{drift}_{noise}): simultaneous target-altering and background mutations.

The regime is silent because the agent’s initial observation at episode tt contains only (qt,API​_​Docs)(q_{t},API\_Docs)—zero changelog, version counter, timestamp header, or error alert announces Δ.

#### 3.2 Causal Drift Identification via Paired Difference-in-Differences

Raw post-drift failure conflates memory-induced errors with intrinsic task difficulty and model stochasticity. Because our stable and drift arms share the exact task, model, prompt structure, and step budget, differing solely in Δ for t>kt>k, we identify the causal drift effect via per-task Difference-in-Differences (DiDDiD). For task ii and memory policy mm, let S¯i,m,w,pre=1k​∑t=1kSi,m,w,t{S}_{i,m,w,pre}={1}{k}_{t=1}^{k}S_{i,m,w,t} and S¯i,m,w,post=1T−k​∑t=k+1TSi,m,w,t{S}_{i,m,w,post}={1}{T-k}_{t=k+1}^{T}S_{i,m,w,t}. Then:

| DiDm=1N​∑i=1N[(S¯i,m,drift,post−S¯i,m,drift,pre)−(S¯i,m,stable,post−S¯i,m,stable,pre)].DiD_{m}={1}{N}_{i=1}^{N}[({S}_{i,m,drift,post}-{S}_{i,m,drift,pre})-({S}_{i,m,stable,post}-{S}_{i,m,stable,pre})]. |
| (1) |
The second term cancels learning and warm-up effects across episodes 1​…​T1 T as well as stationary task difficulty. Alongside DiDDiD (with 5,0005{,}000-resample paired task-level bootstrap 95%95\% confidence intervals), we strictly separate lifecycle phases—Cold Start (ep1), Pre-Drift Reuse (ep2--3), Drift Shock (ep4), and Post-Drift Recovery (ep5--6)—so pre-drift episodes never dilute post-drift failure rates or inflate ratio denominators.

#### 3.3 Warranted Belief Memory: Exact vs. kk-Horizon Derivation Certificates

A stored note is a tuple m=(q~,a,C,τ)m=({q},a,C,), where q~{q} is the originating query, aa is an answer or structured action target/plan, τ is an optional verified code trajectory, and C={(fj,vj)}j=1rC=\{(f_{j},v_{j})\}_{j=1}^{r} is a derivation certificate consisting of read-only environment probes fj:𝒲→𝒱f_{j}:WV and their write-time witness values vj=fj​(Wt0)v_{j}=f_{j}(W_{t_{0} }). At read time in world WtW_{t}, the live verifier evaluates:

| V(C,Wt)=𝕀[⋀j=1rfj(Wt)=vj].V(C,W_{t})={I}[_{j=1}^{r}f_{j}(W_{t})=v_{j}]. |
| (2) |
A critical theoretical question is what class of mutations 𝒟D a compact certificate guarantees soundness against. We distinguish two formal classes:

1. 
Exact Dependency Certificates (𝒟allD_{all}): CC captures the complete sufficient input projection of gg—for instance, a cryptographic content digest (SHA-256) of a referenced note, a primary-key contact lookup (phone -> contact_id, email), or a full candidate-set scan. For any world state WtW_{t}, V⁡(C,Wt)=1⟹g⁡(Wt)=aV(C,W_{t})=1 g(W_{t})=a unconditionally (zero false acceptances under arbitrary mutations), while ignoring mutations to disjoint tables or rows (zero false suspensions under orthogonal noise).

2. 
kk-Horizon Boundary Certificates (𝒟≤kD_{≤ k}): For order-statistic queries (e.g., arg⁡max or top-rr over a large relation RR of size M≫kM k), scanning all MM item records on every episode incurs O⁡(M)O(M) API calls. A kk-horizon certificate (k>rk>r, e.g., k=3k=3 for top-11 or k=8k=8 for top-44) certifies the collection membership IDs IDs⁡(R)IDs(R) plus the exact attribute values of the top-kk items at write time, reducing read-time verification to O⁡(k)O(k) API calls. Formally, Vk​(C,Wt)=1⟹g⁡(Wt)=aV_{k}(C,W_{t})=1 g(W_{t})=a over the bounded-perturbation family 𝒟≤kD_{≤ k} in which no unmonitored item j∉Topk​(Wt0)j_{k}(W_{t_{0} }) experiences a rank-jumping surge exceeding the stored boundary value v(1)v_{(1)}. Conversely, an adversarial deep-jump mutation (j>kj>k surging above rank 11 without membership change) can evade VkV_{k} unless augmented with an O⁡(M)O(M) complement-bound scan (maxj∉Topk⁡scorej​(Wt)<v(r)_{j_{k} }score_{j}(W_{t})<v_{(r)}). We test both regimes explicitly in Section 7.7.

Finally, to defend against write-time corruption or memory poisoning, a read-time Derivation Guard G⁡(C,a)∈{0,1}G(C,a)\{0,1\} checks pure logical entailment—whether aa actually follows from the witness values stored inside CC—rejecting inconsistent or adversarially injected notes in zero API calls before probing WtW_{t}.

#### 3.4 Priced Maintenance Economics and Pragmatic Action Safety

Let CsolveC_{solve} denote the expected cost of solving qq from scratch (combining LLM reasoning calls, token volume, and exploratory API calls) and CverifyC_{verify} denote the cost of running V⁡(C,Wt)V(C,W_{t}) (which requires zero LLM calls and only rr read API calls). Under drift probability pp and wrong-output penalty LL:

• 
Blind Trust (retrieval / DCM-NoCert) pays near-zero read cost (Creuse≪CsolveC_{reuse} C_{solve}) but suffers expected staleness penalty p⋅Lp L;

• 
Live Certificate Verification (DCM) pays Cverify+(1−pvalid)​Csolve+pvalid​CreuseC_{verify}+(1-p_{valid})C_{solve}+p_{valid}C_{reuse}, eliminating staleness loss whenever CC is sound;

• 
Memoryless Re-Solving (no_memory) pays CsolveC_{solve} every episode regardless of stability.

Verification strictly dominates re-solving whenever Cverify+pvalid​Creuse<pvalid​CsolveC_{verify}+p_{valid}C_{reuse}<p_{valid}C_{solve}, i.e., Cverify<pvalid​(Csolve−Creuse)C_{verify}<p_{valid}(C_{solve}-C_{reuse}), and correctly abstains in favor of re-solving when Cverify≥CsolveC_{verify}≥ C_{solve} (such as unindexed full-database enumerations under high volatility).

For action tasks, pragmatic safety introduces a further distinction: a memory note certifies the action target and preconditions (e.g., recipient email, owed amount, song IDs to remove), never the false claim that the action is already accomplished in WtW_{t}. Even when V⁡(C,Wt)=1V(C,W_{t})=1, the agent must execute the write APIs in WtW_{t}; when V⁡(C,Wt)=0V(C,W_{t})=0, preventing execution of the outdated target averts irreversible Wrong-Target Actions.

### 4 The StaleWorld Benchmark

#### 4.1 Composition, Splits, and Provenance Hygiene

StaleWorld is built atop the multi-application execution engine of AppWorld 0.2.0 [17], spanning Spotify, Venmo, Phone/SMS, Gmail, SimpleNote, and FileSystem. It comprises 787 logical tasks materialized into 3,608 runnable world directories (Table 2):

Table 2: Composition, splits, materialized worlds, and certificate builder coverage of the StaleWorld benchmark.

Split
Tasks
Origin & Structure
Materialized Worlds
Builder Coverage
Purpose
Main
500500
478478 parameterized generic (12 families) + 2222 curated multi-hop
500×2​(p,q)+478×3​(n1,n2,g)500× 2(p,q)+478× 3(n_{1},n_{2},g)
491/500491/500 (490490 gated on)
Primary controlled eval. & ablations
Transfer
200200
55 template-disjoint generic families ×40× 40 instances
200×2​(p,q)+200×3​(n1,n2,g)200× 2(p,q)+200× 3(n_{1},n_{2},g)
200/200200/200 (200200 gated on)
Cross-family compositional transfer
Held-Out
8787
2929 official AppWorld templates ×3× 3 variants (00 stem overlap)
87×2​(p,q)87× 2(p,q)
0/870/87 manual (tests DCM-Auto)
Open-ended zero-prior generalization
Total
787787
431431 Answer + 283283 Pure Action + 5959 Ref-State + 1414 Legacy Act.
3,6083{,}608 worlds
690690 active manual; 8787 zero-prior
Full benchmark

#### Data Provenance Statement.

To obtain diverse, realistic multi-app user databases (contacts, transactions, playlists, notes), the 678678 generic tasks instantiate StaleWorld’s own newly authored instructions, SQL drift operators, and independent evaluators over initial user database states drawn from AppWorld (420420 test_normal and 258258 test_challenge base worlds), while Heldout-87 adapts 2929 official task templates (6969 train and 1818 dev instances) with newly engineered silent SQL mutations. No official AppWorld test-split task instructions or official evaluators are ever evaluated as AppWorld leaderboard claims, and Heldout-87 shares 0/290/29 template stems with the 9898 source stems used in Main and Transfer.

#### 4.2 Current-World Evaluators and Ground-Truth Audits

AppWorld’s upstream evaluators compare against static pre-drift ground truth and therefore misclassify correct post-drift behavior as failure. StaleWorld replaces them with current-world evaluators verified by four exhaustive programmatic audits prior to policy evaluation:

1. 
Local Pre/Post Gold Audit: All 700/700700/700 Main/Transfer tasks and 87/8787/87 Held-Out post-drift worlds were verified solvable to exact current-world gold (answer match, action state-delta verification over newly created transactions, messages, or playlists, or normalized reference_state database snapshot hashes excluding nondeterministic notification and timestamp IDs).

2. 
Global Drift Gold Audit: Recomputing ground truth inside all 678678 materialized global worlds (Δdrift∘Δnoise_{drift}_{noise}) revealed 40/678 tasks (g1g0001_1–g1g0040_1) where background contact perturbations interacted with local phone-number swaps to alter target metadata; coupled global drift experiments evaluate strictly against these audited global ground truths.

3. 
Answer-Preserving Noise Gold Audit: Live recomputation across all 678×2=1,356678× 2=1{,}356 noise1 and noise2 worlds confirmed that 678/678678/678 (100.0%100.0\%) in noise1 and 678/678678/678 (100.0%100.0\%) in noise2 preserve exact bit-identity with pre-drift ground truth (00 discrepancies, while 678/678678/678 differ from post-drift ground truth), guaranteeing zero label contamination in false-suspension measurements.

4. 
Builder Soundness Audit: Across all 691691 registered Main/Transfer operator builders, 691/691691/691 verified True on WpreW^{pre} and 0/6910/691 accepted a stale target on WpostW^{post}.

### 5 Methodology: Derivation-Certificate Memory (DCM)

We organize DCM into three progressive layers that share a unified read-time verification loop (formalized step-by-step in Algorithm 1, Appendix B) while relaxing human priors and strengthening post-drift recovery.

#### 5.1 DCM-Core: Minimal Operator Certificates and Read-Time Guard

In DCM-Core, each covered task family defines a compact pre-action certificate builder and read-time verifier:

• 
Boundary / Order-Statistic Queries: Records collection membership IDs plus kk-horizon top records (e.g., song_id, title, play_count or release_date). Read-time verification checks membership equality and spot-checks the kk stored IDs.

• 
Relational Lookup and Join Action Targets: For multi-app actions (e.g., Phone → Venmo payment or SMS), certifies the join key and resolved target attributes (query_phone -> contact_id, email, amount).

• 
Document and Unstructured Note Queries: Certifies (note_id, sha256(content), extracted_value), detecting any text edit in a single read API call.

• 
Read-Time Derivation Guard: Before issuing any probe API call, G⁡(C,a)G(C,a) checks that the stored answer or target aa is logically consistent with the witness fields inside CC, blocking poisoned or corrupted notes in zero environment calls.

• 
Cost-Gate Variants: Standard DCM-Core uses a precomputed per-task worth gate; DCM-Priced replaces this static table with a live runtime cost comparator. Because read-only probes invoke zero LLM calls and zero tokens, Cverify≡1.0⋅verify​_​callsC_{verify} 1.0verify\_calls in composite cost units (Equation 3); DCM-Priced commits a certificate after Episode 1 only when measured construction probe cost satisfies Cbuild<0.75​C^solveC_{build}<0.75{C}_{solve}.

#### 5.2 DCM-Auto: Zero-Prior Self-Certifying Memory

Hand-crafted operator builders achieve minimal API overhead on known families but have 0/870/87 coverage on unseen free-form templates (Heldout-87). DCM-Auto eliminates all human task priors through three mechanisms:

1. 
Zero-Gold-Touch Target Summary: Upon completing a non-cached episode, the runner extracts the agent’s own submitted answer or—for action and reference_state tasks—parses the agent’s executed mutating HTTP requests (POST/PUT/PATCH/DELETE endpoints and redacted parameters from the request tracker), never accessing ground-truth gold or opaque state hashes.

2. 
Opportunistic In-Budget Verifier Synthesis: Rather than truncating the task-solving horizon upfront, the agent executes its full 1515-call ReAct loop first (msolve≤15m_{solve}≤ 15) and uses only unspent model calls (msynth≤min⁡(2,15−msolve)m_{synth}≤(2,15-m_{solve}), strictly preserving total​_​model​_​calls≤15total\_model\_calls≤ 15 and abstaining cleanly whenever msolve=15m_{solve}=15). Given the instruction, executed code-and-observation trace, public read-only API method signatures of touched applications, and achieved summary, non-thinking code synthesis produces a standalone read-only Python function verify_cert(apis) -> {’ok’: bool, ’witness’: ...} checking pre-action preconditions, with at most one self-check repair retry if budget remains.

3. 
Four-Layer Sandbox Self-Check (Safe Abstention): After the episode world closes, verify_cert executes in a fresh read-only probe world under four strict guards:

• 
Static Allowlist Guard: rejects OS, file, or reflection tokens and any `<app>.<method>` call outside read prefixes (show_, search_, list_, get_, ...) plus login prior to execution;

• 
Wall-Clock Timeout Guard: enforces a 1515-second native execution timeout to prevent synthesized infinite loops;

• 
Snapshot Mutation & Minimum-Evidence Guard: requires stable​_​snapshot​_​hash​(before)=stable​_​snapshot​_​hash​(after)stable\_snapshot\_hash(before)=stable\_snapshot\_hash(after) and calls≥2calls≥ 2 (blocking vacuous return {’ok’: True} verifiers);

• 
Principled Solve-Cost Gate: since each zero-LLM read call equals 1.01.0 composite cost unit, requires calls≤min⁡(35,max⁡(6,⌊0.6​C^solve⌋))calls≤(35,(6, 0.6{C}_{solve})).

Only certificates passing all four checks are committed (alongside the successful code trajectory τ for action tasks); otherwise DCM-Auto safely abstains (record=∅record=).

#### 5.3 DCM-Repair: Witness-Guided Revision and Anchor-Gated Action Replay

Standard invalidation discards the live probe’s observations, forcing the LLM to rediscover what changed from scratch, while target-only action caching still requires LLM code generation on cache hits. DCM-Repair closes both gaps:

1. 
Witness-Guided Belief Revision (V=0V=0): When live verification fails, DCM-Repair reconstructs the current premise snapshot in the open probe world (charging all calls to cert_build_calls), computes a structured field-level diff Δ​C=diff⁡(Cstored,Clive) C=diff(C_{stored},C_{live}), and injects an [Epistemic Diagnostic] prompt block reporting exact premise transitions (was voldv_{old}, now vnewv_{new}) alongside previously invoked API endpoints.

2. 
Surface-Anchor-Gated Action Replay with Contextual Fallback (V=1V=1): When DCM’s own live verifier confirms verified=Trueverified=True on an action task (strictly zero gold peek; also enabled in DCM-Auto) and surface-level query anchors—numeric literals, quoted entities, and requested action modalities—align between qtq_{t} and q~{q} (preventing cross-task replay collisions in shared semantic pools without using task IDs), the runner replays the stored Python trajectory τ directly (00 model calls). If replay stops short of complete_task or raises an exception midway, the runner injects all already-executed code blocks and live outputs into the conversation with a [Replay Notice] warning the LLM not to repeat completed mutations (e.g., Venmo transfers), seamlessly finishing within remaining steps. Furthermore, if a verified=Trueverified=True episode times out (completed=Falsecompleted=False), DCM-Repair and DCM-Auto retain the valid certificate rather than wiping memory, preserving multi-episode coverage.

### 6 Experimental Setup

• 
Models and Serving: Primary experiments use Qwen3.8-27B-FP8 (Dense hybrid-attention 2727B model, greedy decoding temperature=0.0temperature=0.0, except temperature=0.2temperature=0.2 in multi-seed variance experiments), served locally via vLLM (TP=2TP=2, 24,57624{,}576 context window) on 2×NVIDIA RTX 50902×NVIDIA RTX 5090 (32​GB32GB VRAM each). Cross-architecture validation uses Qwen3.6-35B-A3B-FP8, a Sparse Mixture-of-Experts (MoE) model with 3535B total parameters and 33B active parameters per token. Both models sit cleanly inside our pre-registered 35%35\%–85%85\% single-episode capability gate (83.3%83.3\% and 58.3%58.3\% on the 1212-task calibration gate at 15/2015/20 budget without external scaffolds).

• 
Episode Protocol and Unified Budget: Each (task,world_arm,method,seed)(task,world\_arm,method,seed) tuple runs T=6T=6 sequential episodes (ep1--3 in WpreW^{pre}, ep4--6 in WpreW^{pre} for stable or Wpost/noise/globalW^{post/noise/global} for perturbed arms; T=10T=10 in stochastic multi-shock streams) under a strict per-episode cap of 15 model calls and 20 environment interactions.

• 
Accounting and Cost Sensitivity: We track physical metrics—LLM calls, input/output tokens, environment API calls (api_calls), read-time probe calls (verify_calls), certificate construction/synthesis probe calls (cert_build_calls), and wall-clock seconds. Our composite index is:

| Cost⁡(α)Cost() |
| =(api​_​calls+verify​_​calls+cert​_​build​_​calls)=(api\_calls+verify\_calls+cert\_build\_calls) |
| (3) |
| +α⋅model_calls+0.001⋅(input_tokens+output_tokens),+\_calls+0.001(input\_tokens+output\_tokens), |
with nominal α=5.0=5.0, supplemented by full sensitivity sweeps across α∈[0,100][0,100] and commercial token-dollar pricing ($0.30/1​M\$0.30/1M input, $1.20/1​M\$1.20/1M output).

### 7 Experimental Results and Analysis

#### 7.1 Main Results: Silent Local Drift (37,776 Episodes)

Table 3 reports lifecycle phase accuracy, causal DiDDiD, and post-drift cost per successful episode across StaleWorld under silent local drift, strictly separating the 700 Covered Tasks (Main ​500+Transfer ​200Main 500+Transfer 200) from the 87 Uncovered Free-Form Held-Out Tasks (00 manual builders; evaluated zero-prior with DCM-Auto in Section 7.5).

Table 3: Main lifecycle performance under silent local drift (n=37,776n=37{,}776 episodes across 787787 tasks, Seed 0). On the strict 690690-task subset with active gated builders (Cert-690), retrieval post-drift drops 65.265.2 pts (.837→.185.837.185), while DCM-Core achieves .811.811 stable and .709.709 drift (160.8160.8 cost/succ). Full aggregate (All-787) numbers appear in Table A.2.

Split / Method
Arm
Cold (ep1)
Pre-Reuse (ep2--3)
Pre (ep1--3)
Shock (ep4)
Recov (ep5--6)
Post (ep4--6)
Post Loss
Causal DiDDiD [95% CI]
Post Cost/Succ
Post $/Succ
Covered Suite (700 Tasks: Main 500 + Transfer 200)
no_memory
stable
.721
.734
.730
.721
.726
.724
—
—
206.7
$0.0328
no_memory
drift
.721
.722
.722
.701
.683
.689
+3.5+3.5 pts
−0.028​[−0.051,−0.004]-0.028[-0.051,-0.004]
219.3
$0.0349
retrieval
stable
.747
.806
.786
.829
.837
.834
—
—
82.8
$0.0138
retrieval
drift
.741
.805
.784
.147
.203
.184
+65.0+65.0 pts
−0.648​[−0.685,−0.611]-0.648[-0.685,-0.611]
379.1
$0.0634
DCM-Core
stable
.704
.766
.746
.791
.814
.807
—
—
86.8
$0.0122
DCM-Core
drift
.699
.764
.742
.657
.731
.706
+10.0+10.0 pts
−0.097​[−0.122,−0.071]-0.097[-0.122,-0.071]
162.9
$0.0233
oracle_certificate (ref.)
stable
.706
.764
.745
.796
.813
.807
—
—
54.6
$0.0084
oracle_certificate (ref.)
drift
.697
.765
.742
.671
.742
.719
+8.9+8.9 pts
−0.086​[−0.113,−0.060]-0.086[-0.113,-0.060]
127.2
$0.0203
Held-Out Suite (87 Tasks, 0 Manual Builders — Zero-Prior DCM-Auto Evaluated in Table 12)
no_memory
stable
.575
.609
.598
.563
.609
.594
—
—
307.2
$0.0501
no_memory
drift
.598
.581
.586
.529
.563
.552
+4.2+4.2 pts
−0.031​[−0.092,+0.031]-0.031[-0.092,+0.031]
331.7
$0.0545
retrieval
stable
.621
.649
.640
.609
.649
.636
—
—
237.9
$0.0398
retrieval
drift
.632
.638
.636
.356
.374
.368
+26.8+26.8 pts
−0.264​[−0.372,−0.161]-0.264[-0.372,-0.161]
411.7
$0.0692
DCM-Core (abstain fallback)
drift
.609
.581
.590
.552
.552
.552
+6.1+6.1 pts
−0.069​[−0.153,+0.008]-0.069[-0.153,+0.008]
338.2
$0.0556
oracle_certificate (ref.)
drift
.575
.661
.632
.517
.626
.590
+12.3+12.3 pts
−0.107​[−0.195,−0.023]-0.107[-0.195,-0.023]
226.1
$0.0374

Three central findings emerge from Table 3:

1. 
Unverified Memory Is Catastrophically Worse Than No Memory Under Silent Drift. Separating pre-drift (ep1--3) from post-drift (ep4--6) exposes the true magnitude of silent drift: on Covered-700, retrieval improves stationary accuracy (ep1 .747→ep4--6​ .834.747{ {ep4--6} }.834), but at ep4 (drift onset) it plummets to .147.147 and averages .184.184 across ep4--6—a 65.0-point collapse (DiD=−0.648DiD=-0.648), trailing memoryless no_memory (.689.689) by 50.5 points while costing 2.33×× more per success (379.1379.1 vs. 162.9162.9 for DCM-Core). On the 416416 covered answer tasks specifically, retrieval collapses from .976.976 to .015.015 (1.5%1.5\%)!

2. 
DCM-Core Matches the Perfect Stale-Detection Reference and Beats Memoryless Re-Solving. On Covered-700 stable (ep4--6), DCM-Core ties oracle_certificate to three decimal places (.807.807 vs. .807.807) and beats retrieval in both token dollar cost per success ($0.0122\$0.0122 vs. $0.0138\$0.0138, −11.6%-11.6\%) and wall-clock time per success (18.5​s18.5s vs. 22.7​s22.7s, −18.5%-18.5\%) because verified answer cache hits bypass the 2727B LLM entirely (00 model calls). On drift (ep4--6), DCM-Core absorbs the ep4 re-solve shock (.657.657), rebounds to .731.731 in ep5--6 via newly committed post-drift certificates (+4.8+4.8 pts above no_memory’s .683.683), and finishes within 1.31.3 pts of oracle_certificate (.706.706 vs. .719.719) while cutting no_memory’s cost per success by 25.7% (162.9162.9 vs. 219.3219.3; $0.0233\$0.0233 vs. $0.0349\$0.0349).

3. 
100% Drift Rejection Recall and Zero Stale Acceptances. Table 4 audits the verification decisions underlying Table 3. Across all post-drift answer episodes where pre-drift memory was established (n=1,260n=1{,}260 across All-787: 1,2151{,}215 on Covered-700 plus 4545 on Held-Out-87), retrieval submits the outdated pre-drift answer 100.0% of the time (1,260/1,2601{,}260/1{,}260). By contrast, DCM-Core rejects 537/537537/537 (100.0%100.0\%) of invalidated certificates at ep4, and across all 4,6154{,}615 verified=Trueverified=True cache hits (2,6552{,}655 stable + 1,9601{,}960 drift), stale acceptance is strictly 0/4,6150/4{,}615 (0.00%0.00\%) (4,614/4,6154{,}614/4{,}615 succeed outright; the sole non-success is an incomplete stable action on g1j0039_1). The single post-drift stale answer observed in DCM-Core (1/2,1001/2{,}100 on Covered-700, task g1e0007_1 at ep4) occurred after DCM correctly rejected the stale certificate (verified=False,cache​_​hit=Falseverified=False,cache\_hit=False), when the LLM re-solved from scratch and independently mis-ranked the old song title.

Table 4: Post-drift (ep4--6) stale submissions, verification recall, and pragmatic action safety.

Metric / Subset
no_memory
retrieval
DCM-Core
oracle_certificate
Answer Staleness (All-787, ep4--6 Drift)
Post-Drift Stale Submissions (n=2,361n=2{,}361 all eps)
00 (0.0%0.0\%)
1,2601{,}260 (53.4%53.4\%)
11 (0.04%0.04\%)
00 (0.0%0.0\%)
Post-Drift Answer Stale Rate (n=1,296n=1{,}296 answer eps)
0.0%0.0\%
97.2%97.2\%
0.08%0.08\%
0.0%0.0\%
Conditional Stale Rate (given ep1--3 solved & drifted)
0.0%0.0\% (0/12360/1236)
100.0%100.0\% (1260/12601260/1260)
0.08%0.08\% (1/12241/1224)
0.0%0.0\% (0/12210/1221)
ep4 Stale Certificate Rejection Recall
—
—
100.0%100.0\% (537/537537/537)
—
Stale Acceptances among verified=Trueverified=True Hits
—
—
0/4,6150/4{,}615 (0.00%0.00\%)
0/5,1770/5{,}177 (0.00%0.00\%)
Executable Action Safety (Pure Action-283, n=849n=849 ep4--6 eps)
Pre-Drift (ep1--3) Wrong-Target Actions
00 (0.0%0.0\%)
00 (0.0%0.0\%)
00 (0.0%0.0\%)
00 (0.0%0.0\%)
Post-Drift (ep4--6) Wrong-Target Actions
11 (0.1%0.1\%)
143143 (16.8%16.8\%)
11 (0.1%0.1\%)
11 (0.1%0.1\%)
Post-Drift (ep4--6) Action Success Rate
.371
.433
.406
.423
Post-Drift (ep4--6) Cache-Hit Coverage (Succ|HitSuccHit)
0.0%0.0\% (—)
0.0%0.0\% (—)
25.1%25.1\% (1.000)
26.0%26.0\% (1.000)

#### 7.2 Pragmatic Safety in Acting and Dissecting the Stationary Action Gap

Table 4 highlights a crucial asymmetry between question answering and tool execution. On the 283 Pure Action Tasks, retrieval appears competitive if judged solely by raw post-drift completion (.433.433 vs. .406.406 for DCM-Core), because stored target hints help the agent complete unaffected subtasks within the 1515-step cap. Yet on 16.8%16.8\% of all post-drift action episodes (143143 episodes, vs. 00 pre-drift!), retrieval executes irreversible wrong-target mutations—sending Venmo payments to outdated recipients or texting reassigned phone numbers. DCM-Core slashes post-drift wrong-target actions by 143×× (143→1143 1), achieving 1.0001.000 (100.0%100.0\%) success on every post-drift action cache hit.

Why, then, does DCM-Core trail retrieval slightly on stationary stable episodes (.807.807 vs. .834.834 on Covered-700) and post-drift action completion? Fine-grained trajectory decomposition pinpoints two exact mechanisms rather than verification error:

1. 
Cold-Start (ep1) Prompt Asymmetry: At ep1 (when zero memory exists), retrieval already scores .550.550 on Pure Action versus .470.470 for DCM-Core and .454.454 for oracle_certificate because the retrieval wrapper prompt primes multi-step target extraction slightly better than the bare instruction.

2. 
Aggressive Record Wiping After Transient Timeouts: Whenever an action episode exhausts the 1515-step budget (completed=Falsecompleted=False), DCM-Core sets record=∅record=, discarding even valid certificates (succ|miss=.293succmiss=.293), whereas retrieval retains prior notes across timeouts (succ=.585succ=.585).

DCM-Repair directly targets both bottlenecks via verified trajectory replay (00 LLM calls on verified=Trueverified=True) and non-destructive timeout retention, evaluated on the stratified 100100-task benchmark in Section 7.5.

#### 7.3 Cost-Model Invariance and Synthetic Regime Phase Diagram

A natural concern is whether DCM’s cost advantage depends on the nominal α=5.0=5.0 weight assigned to LLM calls. Table 5 sweeps α=Cmodel/Cenv=C_{model}/C_{env} across three orders of magnitude (α∈[0,100][0,100]) on Covered-700 post-drift episodes (ep4--6). DCM-Core is strictly cheaper per successful episode than both no_memory and retrieval at every α≥0≥ 0—even at α=0=0 (where LLM calls are treated as completely free and only environment API calls plus tokens count: 108.5108.5 vs. 135.9135.9 for no_memory and 232.4232.4 for retrieval), as well as under pure commercial token pricing ($0.0233\$0.0233 vs. $0.0349\$0.0349 and $0.0634\$0.0634) and wall-clock latency (32.5​s32.5s vs. 46.5​s46.5s and 108.9​s108.9s).

Table 5: Covered-700 post-drift (ep4--6) cost-per-success sensitivity across α=Cmodel/Cenv∈[0,100]=C_{model}/C_{env}[0,100].

Method
Arm
Post Succ
$/Succ
Wall s/Succ
𝜶=𝟎{=0}
𝜶=𝟏{=1}
𝜶=𝟓{=5} (Nom.)
𝜶=𝟐𝟎{=20}
𝜶=𝟏𝟎𝟎{=100}
DCM-Core
drift
.706
$0.0233
32.5s
108.5
119.4
162.9
326.3
1197.2
no_memory
drift
.689
$0.0349
46.5s
135.9
152.6
219.3
469.3
1803.0
retrieval
drift
.184
$0.0634
108.9s
232.4
261.8
379.1
819.2
3166.5
oracle_certificate (ref.)
drift
.719
$0.0203
40.3s
80.1
89.5
127.2
268.7
1023.3
DCM-Core
stable
.807
$0.0122
18.5s
58.3
64.0
86.8
172.5
629.3
retrieval
stable
.834
$0.0138
22.7s
50.6
57.0
82.8
179.6
695.9
no_memory
stable
.724
$0.0328
43.7s
127.8
143.6
206.7
443.3
1705.6

To map the structural boundary where verification ceases to pay, Table 6 summarizes FactGraph-Drift, a controlled 5,0005{,}000-configuration synthetic sweep over query dependency fan-in (single, boundary, aggregate), drift volatility, background noise, and probe-to-solve cost ratios. On single (n=1,621n=1{,}621) and boundary (n=1,649n=1{,}649) queries, minimal derivation certificates achieve .999.999–1.0001.000 accuracy while cutting cost by 46%–48% relative to resolve (6.04/6.246.04/6.24 vs. 11.49/11.6411.49/11.64) and eliminating the 41.3% false-suspension rate suffered by overbroad full-state checks. Conversely, on high-fanin aggregate queries (n=1,730n=1{,}730), verifying every input premise costs 11.5211.52—identical to resolve (11.5211.52)—confirming analytically and empirically that when dependency fan-in approaches solve complexity, abstaining to re-solve is optimal.

Table 6: Structural regime crossover in the FactGraph-Drift synthetic environment (5,0005{,}000 configurations across query fan-in, drift rate, and background noise).

Policy
Overall Succ (5,0005{,}000)
Overall Cost
Single Cost (n=1,621n=1{,}621)
Boundary Cost (n=1,649n=1{,}649)
Aggregate Cost (n=1,730n=1{,}730)
Boundary False Susp.
trust
.872
4.92
4.90 (succ .838)
4.92 (succ .941)
4.94 (succ .837)
0.0%
ttl
.947
5.69
5.66 (succ .931)
5.71 (succ .984)
5.70 (succ .925)
4.4%
reset
.970
5.17
5.22 (succ .961)
5.00 (succ .991)
5.30 (succ .958)
0.0%
periodic
.961
6.58
6.55 (succ .949)
6.61 (succ .989)
6.60 (succ .946)
10.2%
Minimal certificate
.9997
8.00
6.04 (succ 1.00)
6.24 (succ .999)
11.52 (=⁣=== resolve)
2.7% (0% single)
overbroad (full check)
1.000
9.60
8.84
9.95
9.98
41.3%
resolve (no memory)
1.000
11.55
11.49
11.64
11.52
—
oracle (ref.)
1.000
5.33
5.42
5.03
5.52
0.0%

#### 7.4 Coupled Global Drift, Answer-Preserving Noise, Tight Budgets, and Ablations

#### Coupled Global Drift (n=24,408n=24{,}408 Episodes, 00 Errors).

Real application states rarely mutate in isolation: background records change alongside target-determining facts, and—as revealed by our global ground-truth audit—background contact mutations interact with local phone swaps on 4040 transfer tasks (g1g0001_1–g1g0040_1) to shift ground-truth action metadata. Table 7 evaluates all 678678 generic tasks under paired stable versus global (Δdrift∘Δnoise_{drift}_{noise}) worlds.

Table 7: Lifecycle performance under coupled global drift (678678 generic tasks, n=24,408n=24{,}408 episodes).

Method
Arm
Pre (ep1--3)
Shock (ep4)
Recov (ep5--6)
Post (ep4--6)
Global Loss
Causal DiDDiD [95% CI]
Stale Sub (ep4--6)
Wrong-Target (n=822n=822)
Post Cost/Succ
no_memory
stable
.722
.712
.724
.720
—
—
—
00 (0.0%0.0\%)
205.9
no_memory
global
.722
.689
.682
.684
+3.5+3.5 pts
−0.036​[−0.059,−0.012]-0.036[-0.059,-0.012]
11 (0.05%0.05\%)
00 (0.0%0.0\%)
218.6
retrieval
stable
.788
.838
.852
.847
—
—
—
00 (0.0%0.0\%)
79.9
retrieval
global
.787
.147
.196
.180
+66.7+66.7 pts
−0.666​[−0.703,−0.630]-0.666[-0.703,-0.630]
1,1731{,}173 (57.7%57.7\%)
142142 (17.3%17.3\%)
386.0
DCM-Core
stable
.758
.796
.814
.808
—
—
—
11 (0.1%0.1\%)
84.8
DCM-Core
global
.753
.664
.730
.708
+10.0+10.0 pts
−0.095​[−0.123,−0.069]-0.095[-0.123,-0.069]
11 (0.05%0.05\%)
00 (0.0%0.0\%)
160.6

Coupled global mutations amplify retrieval’s collapse to 66.7 percentage points (.847→.180.847.180, DiD=−0.666DiD=-0.666; answer post-drift accuracy falls from .972.972 to .012.012), producing 1,1731{,}173 stale answer submissions and 142142 wrong-target actions (17.3%17.3\%). DCM-Core maintains .708.708 post-global accuracy (+2.4+2.4 pts above no_memory overall and +4.8+4.8 pts in ep5--6 recovery at .730.730 vs. .682.682), cuts post-drift cost per success by 26.5% versus no_memory (160.6160.6 vs. 218.6218.6), and records 0/8220/822 (0.0%0.0\%) wrong-target actions under global drift.

#### Answer-Preserving Background Noise (n=16,272n=16{,}272 Episodes, 00 Errors).

A naive state-hash or coarse timestamp invalidator rejects any mutation, paying a severe specificity penalty by evicting valid memories whenever unrelated background records change (41.3%41.3\% false suspensions in Table 6). Table 8 evaluates specificity across all 678678 generic tasks under two independent answer-preserving background-mutation worlds (noise1, noise2: unrelated songs played, tangential notes edited, orthogonal Venmo transfers, and distractor contacts/threads added; audited 678/678678/678 answer-preserving).

Table 8: Specificity and efficiency under answer-preserving background noise (678678 generic tasks, n=16,272n=16{,}272 episodes).

Method
Noise Arm
Pre (ep1--3) Succ
Post-Noise (ep4--6) Succ
Verified Probes
False Suspensions (ep4--6)
Mean LLM Calls
Mean Probe Calls
Wall/Succ
Post Cost/Succ
retrieval
noise1
.774
.835
—
—
5.35
0.00
29.8s
81.7
retrieval
noise2
.781
.832
—
—
5.31
0.00
29.4s
81.1
DCM-Core
noise1
.758
.820
1,6431{,}643
0/1,6430/1{,}643 (0.00%0.00\%)
4.44
6.51
22.4s
81.9
DCM-Core
noise2
.751
.815
1,6281{,}628
0/1,6280/1{,}628 (0.00%0.00\%)
4.50
6.35
22.7s
83.6

Across 3,2713{,}271 post-noise certificate probes (1,6431{,}643 in noise1 + 1,6281{,}628 in noise2), DCM-Core triggers 0/3,2710/3{,}271 (0.00%0.00\%) false suspensions: because minimal derivation certificates scope solely to task-determining premises (e.g., top-kk boundary play counts, target note SHA-256, or target contact phone joins) rather than global table states, orthogonal mutations are cleanly ignored. Moreover, because verified answer cache hits bypass LLM inference entirely (4.444.44–4.504.50 vs. 5.315.31–5.355.35 LLM calls per episode), DCM-Core achieves 23%–25% faster wall-clock latency per success (22.4​s22.4s–22.7​s22.7s vs. 29.4​s29.4s–29.8​s29.8s) at virtually identical composite cost (81.981.9–83.683.6 vs. 81.181.1–81.781.7) while retaining 100%100\% drift protection.

#### Interaction-Budget Sensitivity on Curated Multi-Hop Tasks (n=648n=648 Episodes Across 3 Budgets).

Because certificate verification consumes zero LLM calls on a cache hit (Cverify≪CsolveC_{verify} C_{solve}) and preserves step budget for subsequent episodes once a single post-drift re-solve succeeds, tight step budgets test both the cold-start floor and post-drift amplification of DCM. Table 9 evaluates 66 curated multi-hop tasks (44 certificate-bearing: 27e1026_1, 37a8675_1, 50e1ac9_1, 530b157_1; plus 22 high-fanin uncertified controls: 383cbac_1, fac291d_1) across tight (7/127/12), intermediate (10/1510/15), and standard (15/2015/20) [max_model_calls/max_interactions][max\_model\_calls/max\_interactions] budgets.

Table 9: Post-drift (ep4--6) performance across step budgets on curated multi-hop tasks (st denotes stationary stable accuracy).

Budget (Calls / Inter)
Cert-4 no_memory
Cert-4 retrieval
Cert-4 DCM-Core
All-6 no_memory
All-6 retrieval
All-6 DCM-Core
All-6 Drift Cost/Succ (no_mem → DCM)
7 / 12 (Sub-Bootstrap)
.000.000 (st .000)
.000.000 (st .000)
.000 (st .000)
.000.000 (st .000)
.000.000 (st .000)
.000 (st .000)
— (0/180/18 cold solves)
10 / 15 (Marginal Horizon)
.000.000 (st .083)
.000.000 (st .000)
.250 (st .250)
.167.167 (st .222)
.000.000 (st .278)
.333 (st .333)
816.1→411.9​(−49.5%)816.1411.9(-49.5\%)
15 / 20 (Standard Horizon)
.167.167 (st .333)
.000.000 (st .500)
.500 (st .500)
.389.389 (st .556)
.000.000 (st .667)
.556 (st .556)
522.9→296.2​(−43.4%)522.9296.2(-43.4\%)

Table 9 reveals three distinct operational regimes: (1) Sub-Bootstrap (7/127/12): all 66 multi-hop tasks require >7>7 LLM calls to solve from scratch (0/180/18 cold-start successes in ep1--3), establishing the hard horizon floor below which no episodic memory can bootstrap; (2) Marginal Bootstrap (10/1510/15): once intermittent solves become possible, retrieval collapses to .000.000 (0/180/18) under drift, while DCM-Core converts a single post-drift solve into deterministic 00-LLM-call verified hits across remaining episodes—doubling All-6 post-drift accuracy over no_memory (.333.333 vs. .167.167; .250.250 vs. .000.000 on Cert-4) at half the cost per success (411.9411.9 vs. 816.1816.1); and (3) Standard Horizon (15/2015/20): retrieval still scores .000.000 (0/180/18) post-drift despite .667.667 on stable, whereas DCM-Core achieves 3.0×× no_memory’s post-drift accuracy on Cert-4 (.500.500 vs. .167.167, cost/succ 330.6330.6 vs. 1,331.71{,}331.7) and .556.556 vs. .389.389 across All-6 with zero post-drift degradation relative to stable.

#### Component Ablations of DCM-Core (n=28,332n=28{,}332 Episodes).

Table 10 isolates the three architectural components of DCM-Core across all 700700 covered tasks: (1) DCM-NoCert removes pre-execution certificate verification, trusting stored answers/targets until an episode fails and evicts the record; (2) DCM-NoGate disables the static worth table, forcing certificate construction on every builder-equipped task; and (3) DCM-NoGuard disables the write-time completion guard (success=Truesuccess=True at commit), allowing failed or timed-out episodes to write unverified outputs into memory while retaining read-time derivation consistency checking G⁡(C,a)G(C,a).

Table 10: Component ablations of DCM-Core on Covered-700 (n=28,332n=28{,}332 ablation episodes plus DCM-Core reference).

Variant
Arm
Pre (ep1--3)
Shock (ep4)
Recov (ep5--6)
Post (ep4--6)
Post Loss
Causal DiDDiD [95% CI]
Stale Sub (ep4--6)
Wrong-Target (n=849n=849)
Post Cost/Succ
DCM-Core
stable
.746
.791
.814
.807
—
—
00
00 (0.00%0.00\%)
86.8
DCM-Core
drift
.742
.657
.731
.706
+10.0+10.0 pts
−0.097​[−0.122,−0.071]-0.097[-0.122,-0.071]
11
11 (0.12%0.12\%)
162.9
DCM-NoCert (trust-until-fail)
stable
.753
.791
.807
.802
—
—
00
00 (0.00%0.00\%)
74.8
DCM-NoCert (trust-until-fail)
drift
.750
.080
.699
.492
+30.9+30.9 pts
−0.306​[−0.333,−0.279]-0.306[-0.333,-0.279]
397397
111111 (13.07%13.07\%)
195.1
DCM-NoGate (no static gate)
stable
.747
.794
.814
.807
—
—
00
00 (0.00%0.00\%)
87.3
DCM-NoGate (no static gate)
drift
.756
.656
.735
.709
+9.9+9.9 pts
−0.108​[−0.136,−0.081]-0.108[-0.136,-0.081]
11
00 (0.00%0.00\%)
162.6
DCM-NoGuard (no write guard)
stable
.756
.823
.836
.831
—
—
00
00 (0.00%0.00\%)
78.9
DCM-NoGuard (no write guard)
drift
.760
.667
.749
.721
+11.0+11.0 pts
−0.114​[−0.141,−0.087]-0.114[-0.141,-0.087]
00
00 (0.00%0.00\%)
156.2

Three mechanistic insights emerge from Table 10:

1. 
Live Certificate Probes Are Indispensable at Drift Shock: Removing live verification (DCM-NoCert) causes ep4 shock accuracy to plummet from .657.657 to .080.080 (−57.7-57.7 pts)—submitting 397397 stale answers and executing 111111 irreversible wrong-target actions (13.07%13.07\% vs. 0.12%0.12\%, a 111×111× spike). Even though DCM-NoCert benefits in our harness from post-episode outcome eviction (clearing the cache after ep4 fails, allowing ep5--6 recovery that an unmonitored deployment would lack), overall post-drift accuracy still drops 21.4 pts below DCM-Core (.492.492 vs. .706.706) at 19.8% higher cost per success (195.1195.1 vs. 162.9162.9).

2. 
Static Worth Tables vs. Runtime Empirical Gating: DCM-NoGate closely tracks DCM-Core on Covered-700 (.709.709 vs. .706.706, cost/succ 162.6162.6 vs. 162.9162.9) because 690/691690/691 builders satisfy Cverify≪CsolveC_{verify} C_{solve} (33–88 zero-LLM read API calls are strictly cheaper than 88–1515 2727B-LLM calls across all generic families; even on the sole gated multi-contact task 0d8a4ee_1, verifying costs 143.8143.8 vs. 220.2220.2 for re-solving). Genuine runtime solve-cost gating (Cverify≤0.6​C^solveC_{verify}≤ 0.6{C}_{solve}) is evaluated in DCM-Auto and DCM-Priced (Section 7.5), while high-fanin structural crossover is established in Table 6.

3. 
Defense-in-Depth Consistency Guarding: Disabling the write-time completion guard (DCM-NoGuard) writes failed or timed-out outputs into memory, yet read-time G⁡(C,a)G(C,a) intercepts 1,3921{,}392 inconsistent commits (616616 stable + 776776 drift) before reuse—preventing stale or corrupt submissions (00 stale, 00 wrong-target). Removing both write- and read-time derivation checks against adversarial injection is evaluated directly in Section 7.7.

#### 7.5 Prior-Mechanism Head-to-Head, Zero-Prior Generalization, and Belief Repair

To compare DCM directly against prior memory-invalidation paradigms and evaluate zero-prior certificate synthesis (DCM-Auto), runtime solve-cost gating (DCM-Priced), and witness-guided belief repair with verified action replay (DCM-Repair), Table 11 evaluates 1111 policies head-to-head on a stratified 100100-task benchmark (P0-100: 4040 main-answer, 4040 main-action, 1010 transfer-answer, 1010 transfer-action; 13,20013{,}200 total episodes, 00 errors). Table 12 then evaluates zero-prior generalization on the 8787 held-out tasks (Heldout-87: 2929 unseen official AppWorld multi-hop templates with zero manual builders; 1,0441{,}044 DCM-Auto episodes, 00 errors).

Table 11: Eleven-policy head-to-head comparison on the stratified P0-100 benchmark (5050 answer + 5050 action tasks, n=13,200n=13{,}200 episodes).

Policy
Mechanism Class
Stable Post (ep4--6)
Drift Post (ep4--6)
Shock → Recov (ep4 / ep5--6)
Drift Ans-50 / Act-50
Wrong-Target (ep4--6)
Stale Sub
Stable / Drift Cost/Succ
no_memory
Stateless Re-Solve
.733
.663
.690.690 / .650.650
.907.907 / .420.420
00
00
211.5211.5 / 234.9
retrieval_frozen
Version-Pinned Cache (PACMI proxy)
.857
.213
.240.240 / .200.200
.000 / .427.427
46
144
90.490.4 / 369.8
retrieval
Latest-Wins Prompt Retrieval
.873
.283
.240.240 / .305.305
.000 / .567.567
20
147
85.685.6 / 278.8
DCM-NoCert
Unverified Trust-Until-Failure
.843
.483
.090.090 / .680.680
.627.627 / .340.340
27
47
71.671.6 / 206.7
reset
Outcome-Triggered Eviction (TRACE proxy)
.857
.593
.250.250 / .765.765
.627.627 / .560.560
10
49
87.687.6 / 171.9
DCM-Auto
Zero-Prior LLM-Synthesized Certs
.817
.693
.590.590 / .745.745
.853 / .533
0
0
81.381.3 / 179.3
DCM-NoGate
Unconditional Live Certs (VAIL proxy)
.840
.710
.640.640 / .745.745
.933.933 / .487.487
0
0
81.881.8 / 166.7
DCM-Priced
Runtime Solve-Cost Gated Certs
.833
.707
.640.640 / .740.740
.927.927 / .487.487
0
0
55.2 / 161.0
DCM-Core
Minimalist Operator Certs
.840
.717
.650.650 / .750.750
.907.907 / .527.527
0
0
82.782.7 / 163.1
DCM-Repair
Witness-Guided Repair + Action Replay
.843
.723
.660 / .755
.933 / .513.513
1
0
54.5 / 149.7
oracle_certificate (ref.)
Perfect Drift-Event Reference
.820
.707
.650.650 / .735.735
.907.907 / .507.507
00
00
51.751.7 / 134.8

Table 12: Zero-prior generalization to 2929 unseen multi-hop official AppWorld templates (Heldout-87, 00 manual builders).

Method
Pre (ep1 / ep2--3 Drift)
Stable Post (ep4--6)
Drift Post (ep4--6)
Post Loss
Causal DiDDiD [95% CI]
ep4 Cert Rejections
Answer Stale Sub
Drift Post Cost/Succ
no_memory
.598.598 / .581.581
.594
.552
+4.2+4.2 pts
−0.031​[−0.092,+0.031]-0.031[-0.092,+0.031]
—
00
331.7
retrieval
.632.632 / .638.638
.636
.368
+26.8+26.8 pts
−0.264​[−0.372,−0.161]-0.264[-0.372,-0.161]
—
3737
411.7
DCM-Core (abstain)
.609.609 / .581.581
.613
.552
+6.1+6.1 pts
−0.069​[−0.153,+0.008]-0.069[-0.153,+0.008]
(00 builders → solve)
00
338.2
DCM-Auto
.586 / .586
.651
.559
+9.2+9.2 pts
−0.057​[−0.138,+0.027]-0.057[-0.138,+0.027]
34/3734/37 (91.9%91.9\%)
0
255.2
oracle_certificate (ref.)
.575.575 / .661.661
.713
.590
+12.3+12.3 pts
−0.107​[−0.195,−0.023]-0.107[-0.195,-0.023]
100%100\% (oracle)
00
226.1

Tables 11 and 12 resolve four central questions:

1. 
Why Prior Memory Mechanisms Fail Under Silent Drift: Version-pinned write-once caching (retrieval_frozen) degrades even further than latest-wins retrieval (.213.213 vs. .283.283, 4646 wrong-target actions), and both score .000.000 (0/1500/150) on Answer-50 post-drift. Outcome-triggered eviction (reset—generously granted an oracle failure signal after ep4, which does not exist in unmonitored deployments) still crashes to .250.250 at the ep4 shock, executing 1010 irreversible wrong-target actions and 4949 stale submissions before recovering to .593.593 overall (−12.4-12.4 pts below DCM-Core .717.717 and −13.0-13.0 pts below DCM-Repair .723.723).

2. 
Witness-Guided Repair and Verified Action Replay (DCM-Repair): DCM-Repair achieves the highest post-drift accuracy of all 1111 methods (.723.723, even edging past oracle_certificate .707.707) because surfacing the failed premise witness ([Epistemic Diagnostic]) guides faster post-shock repair (Ans-50 .933.933 vs. .907.907), while replaying verified action trajectories with 00 LLM calls cuts stable LLM calls in half (2.512.51 vs. 4.814.81, 54.554.5 vs. 82.782.7 cost/succ, 13.2​s13.2s vs. 17.9​s17.9s wall/succ) and reduces drift cost per success to 149.7149.7 (−36.3%-36.3\% vs. no_memory).

3. 
Runtime Empirical Gating Replaces Static Tables (DCM-Priced): Replacing static worth tables with a purely empirical runtime gate (Cbuild<0.75​C^solveC_{build}<0.75{C}_{solve} plus action replay) preserves .707.707 post-drift accuracy (00 wrong-target, 00 stale) while matching DCM-Repair’s stable efficiency (55.255.2 cost/succ, 12.5​s12.5s wall/succ) and beating DCM-Core on drift cost per success (161.0161.0 vs. 163.1163.1).

4. 
Zero-Prior Opportunistic Synthesis Generalizes Without Handwritten Builders (DCM-Auto): Synthesizing certificates opportunistically from unspent solve steps (max⁡(model​_​calls)≤15(model\_calls)≤ 15 strictly preserved across all 2,2442{,}244 episodes) certifies 79/10079/100 tasks on P0-100 (94.7%94.7\% ep1 acceptance on in-budget solves) and 54/8754/87 (62.1%62.1\%) unseen multi-hop tasks on Heldout-87 (89.4%89.4\% ep1 acceptance). On P0-100 (Table 11), DCM-Auto reaches .817.817 stationary and .693.693 post-drift accuracy—surpassing no_memory (.663.663) by +3.0+3.0 pts and reset (.593.593) by +10.0+10.0 pts with .853.853 on Answer-50, .533.533 on Action-50 (ranking first among all 1111 policies on Act-50), 00 wrong-target actions, 00 stale submissions, 597/597597/597 (100.0%100.0\%) verified cache-hit accuracy, and 23.7% lower post-drift cost per success than no_memory (179.3179.3 vs. 234.9234.9; 81.381.3 vs. 211.5211.5 on stable, −61.6%-61.6\%). On Heldout-87 (Table 12, 2929 unseen official templates with zero manual builders), DCM-Auto preserves full cold-start capability (ep1 .575.575 stable / .586.586 drift), outperforms both no_memory (.594.594) and retrieval (.636.636) on stationary ep4--6 accuracy at .651.651 (170.5170.5 cost/succ, −44.5%-44.5\% vs. no_memory), and achieves .559.559 post-drift accuracy (ep5--6 recovery .598.598 vs. no_memory .563.563), beating retrieval (.368.368) by +19.1+19.1 pts at 23.1% lower cost per success than no_memory (255.2255.2 vs. 331.7331.7) and 38.0% lower than retrieval (411.7411.7) with 00 post-drift stale answer submissions and statistically non-significant causal DiDDiD (−0.057​[−0.138,+0.027]-0.057[-0.138,+0.027]; at ep4, 34/3734/37 invalidated certificates are rejected while 1111 dynamically adaptive loop trajectories legitimately verify and succeed post-drift in 00 LLM calls, and only 33 reference_state predicates under-specify a secondary premise).

#### 7.6 Challenging the Caching Critique: Paraphrased Shared Semantic Pools and Stochastic Multi-Shock Streams

A prominent methodological critique of agent-memory benchmarks is that keying records by task_id across identical repeated prompts reduces episodic memory to an exact-match lookup cache, and that simple Time-To-Live (TTL) expiration might suffice in practice without live verification. We test both objections directly via Paraphrased Shared Semantic Pools and 10-Episode Stochastic Multi-Shock Streams.

#### Paraphrased Cross-Task Shared Semantic Memory Pools (n=2,688n=2{,}688 Episodes, Zero task_id Keying, 00 Errors).

To eliminate both exact-string repetition and task_id lookup, we interleave 5656 distinct-intent covered tasks (2828 answer + 2828 action) inside a single shared natural-language memory pool. Round 1 executes base instructions q0q_{0} to populate the shared 5656-task pool; Rounds 2–6 issue syntactically rewritten, entity-audited paraphrases (q1,q2,q3q_{1},q_{2},q_{3} with 0%0\% verbatim match and 5555 intervening tasks between episodes of the same intent). Retrieval receives only the paraphrased natural-language utterance (hybrid word/character TF-IDF cosine plus zero-task_id surface entity, quoted-literal, and action-modality alignment; zero task_id access), gates 00-LLM trajectory replay on surface anchor/action-scope compatibility, and binds verification to the certificate closure stored on whichever note is retrieved.

Table 13: Interleaved 5656-task shared semantic memory pool under paraphrased queries (zero task_id access, n=2,688n=2{,}688 episodes).

Method
Arm
Paraphrased Pre-Reuse (ep2--3)
Paraphrased Post-Drift (ep4--6)
Answer Post (n=84n=84)
Pool P@1 (Cond. / All)
Post Wrong-Target (ep4--6)
Post Cost/Succ
no_memory
stable
.795
.762
.810
—
00
211.6
no_memory
drift
.786
.726
.881
—
11
223.7
retrieval
stable
.893
.917
.929
.980.980 / .942.942
00
102.8
retrieval
drift
.902
.256
.024
.965.965 / .954.954
73
359.0
DCM-Core
stable
.857
.881
.857
.769.769 / .751.751
0
149.6
DCM-Core
drift
.839
.798
.762
.752.752 / .758.758
0
205.4
DCM-Repair
stable
.804
.875
.929
.948 / .898
0
57.3
DCM-Repair
drift
.866
.756
.857
.960 / .919
1
189.4

Table 13 decisively refutes the “exact-key cache” critique:

1. 
High-Precision Semantic Retrieval Amplifies Drift Catastrophe Without Verification: Under paraphrased queries over a 5656-task shared pool, retrieval achieves 96.5%–98.0% conditional Precision@1 (94.2%94.2\%–95.4%95.4\% unconditional), lifting stationary ep4--6 accuracy from .762.762 to .917.917—yet under silent drift that very retrieval precision becomes fatal, collapsing post-drift accuracy by 66.1 pts (.917→.256.917.256; Answer Post .929→.024.929.024) and triggering 7373 irreversible wrong-target actions!

2. 
Bound Certificates and Surface Anchor Alignment Protect Shared Pools Against Both Drift and Cross-Note Collisions: DCM-Core sustains .798.798 post-drift accuracy (+54.2+54.2 pts above retrieval and +7.2+7.2 pts above no_memory) with 00 wrong-target actions (73→073 0)! Even in an adversarial high-collision stress test where aggressive pool deduplication forces cross-task note collisions (unconditional P​@​1≈.28P@1.28), retrieval commits 77 wrong-target actions even on stable (1212 on drift), whereas DCM-Core commits 00 on stable and 11 on drift because a mismatched task’s certificate fails verification or derivation guarding. Pairing bound certificates with zero-task_id surface-anchor and action-modality alignment (which blocks single-action Venmo notes from blindly replaying on dual-action Venmo+SMS queries sharing the same phone number when cold-start misses leave a note temporarily absent), DCM-Repair achieves 94.8%–96.0% conditional P@1, eliminates cross-note wrong-target actions (00 on stable, 11 on drift—matching no_memory’s 11 vs. retrieval’s 7373), reaches .875.875 stationary accuracy (.929.929 Answer Post) at 3.7×3.7× lower cost per success than no_memory (57.357.3 vs. 211.6211.6, −44.3%-44.3\% vs. retrieval 102.8102.8), and sustains .756.756 post-drift accuracy (.857.857 Answer Post, +50.0+50.0 pts over retrieval) at 189.4189.4 cost per success (−15.3%-15.3\% vs. no_memory, −47.2%-47.2\% vs. retrieval).

#### Stochastic Multi-Shock Streams vs. Time-To-Live Expiration (n=2,940n=2{,}940 Episodes, 00 Errors).

To test whether blind periodic expiration (TTL-KK, aged from the last independent solve) or failure-triggered eviction (reset) can substitute for live verification when drift arrival times are irregular and interleaved with benign background noise, Table 14 evaluates 66 policies across 4949 tasks over seeded 10-episode stochastic trajectories (pre→noise1→post/global{pre}{noise1}{post}/{global}, with task-randomized shock indices; 2,9402{,}940 episodes, 00 errors).

Table 14: Ten-episode stochastic multi-shock streams (pre→noise1→post/global{pre}{noise1}{post}/{global}, n=2,940n=2{,}940 episodes across 4949 tasks).

Policy
Pre Phase Succ
Noise Succ (LLM Calls)
Post/Global Drift Succ
Overall 10-Ep Succ
Post Wrong-Target
Mean LLM Calls
Wall/Succ
Overall Cost/Succ
retrieval
.852
.927.927 (2.97)
.120
.606
11
4.21
28.8s
88.2
ttl_2 (age≥2age≥ 2)
.835
.911.911 (7.05)
.696
.812
00
7.26
31.8s
112.9
ttl_3 (age≥3age≥ 3)
.878
.906.906 (5.57)
.701
.822
00
6.43
26.7s
99.1
ttl_4 (age≥4age≥ 4)
.826
.921.921 (4.87)
.658
.800
00
5.73
24.7s
91.3
reset (on failure)
.861
.942.942 (2.98)
.701
.833
00
4.93
20.1s
75.6
DCM-Repair
.887
.937.937 (0.94)
.891
.908
0
3.43
11.1s
58.9

Table 14 exposes the fundamental dilemma of time-based expiration: short windows (ttl_2) burn 7.5×× more LLM calls during benign noise1 episodes than DCM-Repair (7.057.05 vs. 0.940.94), inflating overall cost per success by 91.7% (112.9112.9 vs. 58.958.9) while still missing off-phase shocks (.696.696 vs. .891.891 during post/global drift). Lengthening the window (ttl_4) lowers cost (91.391.3) at the expense of worse staleness (.658.658). Even reset (granted oracle post-episode failure detection) drops −19.0-19.0 pts below DCM-Repair during post/global drift (.701.701 vs. .891.891) because every shock (post and global) forces an unverified failure first. DCM-Repair dominates every phase simultaneously—achieving .891.891 post/global accuracy (+77.1+77.1 pts over retrieval, +19.0+19.0 pts over the best TTL and reset), .908.908 overall accuracy, 2.9×× faster wall-clock latency per success than ttl_2 (11.1​s11.1s vs. 31.8​s31.8s), and the lowest cost per success of all 66 policies (58.958.9).

#### 7.7 Adversarial Robustness: Out-of-Horizon Deep-Jump Stress Test and Memory Poisoning

#### Out-of-Horizon Deep-Jump Stress Test.

As formalized in Section 3.3, kk-horizon boundary certificates (k=3k=3 for top-11; k=8k=8 for top-44) trade full-relation scan cost for bounded-rank soundness (𝒟≤kD_{≤ k}). To expose this exact theoretical boundary rather than conceal it behind favorable benchmark mutations, we conducted an adversarial Out-of-Horizon Deep-Jump Stress Test across 1818 tasks (1212 generic Spotify rank tasks across top_song, oldest_song, and playlist_top_song plus 66 curated rank/set tasks), injecting SQL mutations into items at rank >k>k so they leapfrog rank 11 without altering collection membership or top-kk stored values.

Table 15: Soundness–cost spectrum under adversarial out-of-horizon rank jumps (n=18n=18 tasks).

Certificate Class
Generic Deep-Jump Detection (n=12n=12)
Curated Rank/Set Detection (n=6n=6)
Mean Probe API Calls
Mean LLM Calls
Guaranteed Soundness Class
kk-Horizon Boundary (k=3k=3)
0/120/12 (0.0%0.0\%)
0/60/6 (0.0%0.0\%)
8.8
0.0
Bounded-rank (𝒟≤kD_{≤ k}) & membership mutations
Exact Complement-Scan
12/1212/12 (100.0%100.0\%)
6/66/6 (100.0%100.0\%)
27.6 (21.8 items)
0.0
Arbitrary value, rank, & insertion mutations (𝒟allD_{all})

Table 15 makes the engineering and epistemic trade-off transparent: kk-horizon certificates achieve 3.1×3.1× fewer read API calls (8.88.8 vs. 27.627.6) and 100%100\% recall on realistic local and global benchmark drifts (537/537537/537 in Table 4), but fail under adversarial deep jumps (0/180/18). Upgrading the verifier to an Exact Complement-Scan restores 18/1818/18 (100.0%100.0\%) detection while still requiring zero LLM calls (27.627.6 cost units vs. 8585–150150 cost units for full LLM re-solving).

#### Adversarial Memory Poisoning (n=192n=192 Episodes, 00 Errors).

Beyond passive staleness, shared or persistent agent memory stores face adversarial or buggy write injection, where a corrupted note is planted at t=0t=0 (prior to Episode 1) alongside an intact pre-drift certificate. Table 16 evaluates DCM-Core (Poison-DCM) against standard retrieval (Poison-Retrieval) across 88 curated multi-hop tasks (33 answer tasks: 27e1026_1, 50e1ac9_1, 82e2fac_1; and 55 action tasks: 07b42fd_1, 0d8a4ee_1, 37a8675_1, 530b157_1, 6171bbc_1) over 66-episode stable and drift horizons.

Table 16: Defense against pre-seeded (t=0t=0) adversarial memory poisoning across 88 curated multi-hop tasks (n=192n=192 episodes).

Method
Arm
ep1 Guard Rejected
Answer Poison Submissions
Answer Succ (n=18n=18)
Action Succ (n=30n=30)
Overall Succ (n=48n=48)
Post (ep4--6) Succ
Cost/Succ
Poison-Retrieval
stable
0/80/8 (0.0%0.0\%)
18/1818/18 (100.0%100.0\%)
.000
.433
.271
.208
486.2
Poison-Retrieval
drift
0/80/8 (0.0%0.0\%)
18/1818/18 (100.0%100.0\%)
.000
.267
.167
.208
806.2
Poison-DCM (Core)
stable
8/88/8 (100.0%100.0\%)
0/180/18 (0.0%0.0\%)
1.000
.567
.729
.750
187.2
Poison-DCM (Core)
drift
8/88/8 (100.0%100.0\%)
0/180/18 (0.0%0.0\%)
.722
.500
.583
.458
323.3

Without derivation-consistency checking, Poison-Retrieval accepts 100%100\% of injected notes: on answer tasks it blindly submits the attacker’s payload in 36/3636/36 (100.0%100.0\%) episodes across both arms (.000.000 accuracy across both stable and drift), while on action tasks attempting to execute synthetic poisoned targets (poison@example.com, phones=999, song_ids=[999]) triggers API errors that depress action success to .433/.267.433/.267. In contrast, DCM-Core’s read-time guard G⁡(C,a)G(C,a) verifies whether the stored claim logically follows from its own stored certificate before issuing a single environment probe—rejecting 8/88/8 tasks per arm (16/1616/16 runs, 100.0%100.0\%) at ep1, reducing poisoned answer submissions from 3636 to 00, restoring answer accuracy from .000.000 to 1.0001.000 (stable) / .722.722 (drift), and lifting overall accuracy by 2.7××–3.5×× (.729.729 vs. .271.271 on stable; .583.583 vs. .167.167 on drift) at 60%–62% lower cost per success.

#### 7.8 Statistical Stability Across Seeds, Model Architectures, and Failure Taxonomy

#### Post-Drift Failure Mode Taxonomy.

To verify that DCM genuinely eliminates memory-induced staleness rather than shifting errors between categories, Table 17 decomposes all failed post-drift episodes (ep4--6) on the 700700 covered tasks into mutually exclusive failure modes.

Table 17: Exhaustive post-drift (ep4--6) failure mode decomposition on Covered-700 (n=2,100n=2{,}100 episodes per cell).

Method
Arm
Total Failures
Stale Answer Reuse
Wrong-Target Action
Timeout (!completed)
Wrong Fresh Answer
Infra Error
no_memory
stable
579 (27.6%27.6\%)
00
00
498
81
00
no_memory
drift
653 (31.1%31.1\%)
00
11
569
83
00
retrieval
stable
348 (16.6%16.6\%)
00
00
319
29
00
retrieval
drift
1,713 (81.6%81.6\%)
1,215
143
339
16
00
DCM-Core
stable
406 (19.3%19.3\%)
00
00
370
36
00
DCM-Core
drift
617 (29.4%29.4\%)
1 (post-reject)
1
553
62
00
oracle_certificate (ref.)
stable
405 (19.3%19.3\%)
00
00
373
32
00
oracle_certificate (ref.)
drift
591 (28.1%28.1\%)
00
11
524
66
00

Under retrieval, 79.3% (1,358/1,7131{,}358/1{,}713) of all post-drift failures are direct memory-induced corruptions (1,2151{,}215 stale answers + 143143 wrong-target mutations). DCM-Core collapses these memory-induced failures by 99.85% (1,358→21{,}358 2, with 00 verified stale acceptances), reducing its residual failure distribution (553553 step-budget timeouts and 6262 fresh reasoning errors) to mirror oracle_certificate (524524 timeouts, 6666 fresh errors) and no_memory (569569 timeouts, 8383 fresh errors), with 00 infrastructure errors across all 37,77637{,}776 episodes.

#### Multi-Seed Variance (n=10,800n=10{,}800 Episodes Across 3 Seeds) and Cross-Architecture Generalization (n=4,800n=4{,}800 Episodes on Sparse-MoE Qwen3.6-35B-A3B).

To verify that our conclusions are invariant to sampling stochasticity and model architecture, Table 18 reports mean ± standard deviation across 33 stochastic decoding seeds (seeds∈{0,1,2}seeds\{0,1,2\}, temperature=0.2temperature=0.2 on seeds 11–22; 10,80010{,}800 episodes on P0-100), and Table 19 evaluates a second model architecture—Qwen3.6-35B-A3B-FP8, a Sparse Mixture-of-Experts (MoE) model activating only 3B parameters per token (versus dense 2727B in Qwen3.8-27B).

Table 18: Multi-seed stability on stratified P0-100 (seeds∈{0,1,2}seeds\{0,1,2\}, n=10,800n=10{,}800 episodes).

Method
Stable Post (ep4--6 Mean ± SD)
Drift Post (ep4--6 Mean ± SD)
Post-Drift Loss (Mean ± SD)
no_memory
.742±.008.742.008
.684±.022.684.022
+5.8±1.6+5.8 1.6 pts
retrieval
.868±.010.868.010
.300±.015.300.015
+56.8±2.0+56.8 2.0 pts
DCM-Core
.829±.028.829.028
.700±.015.700.015
+12.9±3.2+12.9 3.2 pts

Table 19: Cross-architecture generalization on Sparse-MoE Qwen3.6-35B-A3B (33B active parameters per token, n=4,800n=4{,}800 episodes on P0-100).

Method
Stable Post (ep4--6)
Drift Post (ep4--6)
Drift Ans-50 / Act-50
Causal DiDDiD [95% CI]
Stale Sub (ep4--6)
Wrong-Target (ep4--6)
Stable / Drift Cost/Succ
no_memory
.363
.303
.573.573 / .033.033
−0.070​[−0.147,+0.007]-0.070[-0.147,+0.007]
00
1919 (cold err)
437.4437.4 / 520.8
retrieval
.497
.090
.153 / .027.027
−0.413​[−0.513,−0.313]-0.413[-0.513,-0.313]
95
35
234.2234.2 / 1346.1
DCM-Core
.493
.380
.707 / .053.053
−0.137​[−0.230,−0.053]-0.137[-0.230,-0.053]
0
18
231.4231.4 / 369.9
DCM-Repair
.590
.340
.620.620 / .060.060
−0.317​[−0.423,−0.217]-0.317[-0.423,-0.217]
0
1919
158.3 / 430.3

Across 33 random seeds (Table 18), standard deviations on post-drift accuracy are ≤2.2≤ 2.2 pts (0.0150.015 for both retrieval and DCM-Core), confirming that the +40.0+40.0 pt post-drift margin of DCM-Core over retrieval exceeds 25×25× the cross-seed standard deviation. Across model architectures (Table 19), switching from a 2727B dense model to a 3B-active Sparse-MoE (Qwen3.6-35B-A3B) lowers baseline multi-step tool-coding solve rates (no_memory .363/.303.363/.303), yet amplifies the value of verified memory: retrieval collapses 5.5×× (.497→.090.497.090, 9595 stale submissions, cost/succ 1,346.11{,}346.1), whereas DCM-Core eliminates 100% of stale submissions (95→095 0), outperforms no_memory post-drift by +7.7+7.7 pts overall (.380.380 vs. .303.303) and +13.4+13.4 pts on Ans-50 (.707.707 vs. .573.573)—a 4.2×× gain over retrieval—at 29.0% lower cost per success than no_memory (369.9369.9 vs. 520.8520.8). Notably, on this smaller 33B-active backbone, DCM-Repair’s verified 00-LLM-call trajectory replay lifts stationary accuracy by +22.7+22.7 pts over no_memory (.590.590 vs. .363.363, Act-50 .407.407 vs. .133.133) while slashing stable cost per success by 63.8% (158.3158.3 vs. 437.4437.4), whereas on drift (V=0V=0) DCM-Core’s clean re-solve slightly outperforms DCM-Repair’s verbose diff block (.380.380 vs. .340.340), reflecting greater prompt-anchoring sensitivity in 33B-active models when juxtaposing outdated and live values during fresh code generation.

### 8 Discussion and Conclusion

Across 787787 executable tasks and 3,6083{,}608 application worlds, our findings reframe cross-episode agent memory from a storage-and-retrieval problem into a priced epistemic maintenance problem. In non-stationary tool environments where mutations occur silently out-of-band, high-similarity memory notes without live verification become liabilities—collapsing post-drift task accuracy by 65.065.0 percentage points and triggering 143×143× more irreversible wrong-target actions than memoryless execution. Attaching compact, executable derivation certificates—whether minimalist operator probes (DCM-Core), zero-prior opportunistically synthesized read-only verifiers (DCM-Auto), or witness-guided belief repair with anchor-gated action replay (DCM-Repair)—restores reliability to within ∼1 1 point of a perfect stale-detection reference while substantially undercutting memoryless re-solving in tokens, latency, and composite cost. Reliable long-lived agents do not merely need memories that recall what was true; they need memories that know how—and when it is worth the price—to verify whether it still is.

### Limitations

1. 
Simulated Multi-App Environment vs. Production APIs: StaleWorld builds on AppWorld 0.2.0’s local SQLite/FastAPI microservices. While its schemas, pagination, authentication, and multi-app joins closely mirror production REST APIs, real enterprise APIs introduce network jitter, rate limits, non-idempotent read side effects, and concurrent intra-episode writers not modeled here.

2. 
Soundness Scope of Compact Certificates: As demonstrated in our Adversarial Deep-Jump Stress Test (Table 15), kk-horizon boundary certificates are sound under bounded-rank perturbations (𝒟≤kD_{≤ k}) rather than arbitrary adversarial SQL edits. Applications facing unconstrained rank jumps should pay the O⁡(M)O(M) read-API cost of Exact Complement-Scan certificates (27.627.6 read calls, 00 LLM calls). Similarly, DCM-Auto relies on LLM-synthesized read-only checks; while our four-layer sandbox blocks writes, timeouts, vacuous probes, and overpriced verifiers (converting flawed syntheses into safe abstentions rather than unsafe writes), an under-constrained synthesized predicate can occasionally miss a secondary premise (3/483/48 held-out certificates at ep4).

3. 
Static Worth Table in DCM-Core vs. Runtime Priced Gates: In the primary full-787 sweeps, DCM-Core uses a precomputed per-task gate, where even moderate-fanin generic counts (venmo_sum) are gated on because 33–55 zero-LLM read API calls remain far cheaper than 88–1111 2727B-LLM reasoning steps. Genuine runtime solve-cost gating is evaluated via DCM-Auto and DCM-Priced (Tables 11 and 12), and full-fanin crossover is mapped in Table 6.

4. 
Prior-Mechanism Proxies: Our baselines (retrieval_frozen, reset, DCM-NoCert, DCM-NoGate) isolate the core algorithmic policies of version-pinned caching, outcome-triggered eviction, blind reuse, and unconditional live checking within an identical AppWorld harness, rather than reproducing external multi-agent orchestration codebases (e.g., full PACMI or TRACE pipelines) verbatim.

5. 
Model Coverage: Due to local hardware constraints (2×32​GB2× 32GB GPUs) and evaluation volume (149,400149{,}400 evaluated episodes across all stages), full-787 sweeps use Qwen3.8-27B-FP8 at Seed 00, while multi-seed variance (Table 18) and cross-architecture validation on Sparse-MoE Qwen3.6-35B-A3B (Table 19) are conducted on the stratified 100100-task P0-100 benchmark; both open-weight backbones belong to the Qwen3 family, differing in dense (2727B) versus sparse MoE (33B active) architecture and baseline capability scale.

### Ethical Considerations

Tool-using agents capable of executing financial transfers, modifying personal communications, and deleting user records pose tangible real-world safety risks when acting on stale beliefs. Our work directly targets this risk—demonstrating how silent state changes induce wrong-target actions and providing read-only verification guards to prevent them. All user personas, emails, phone numbers, financial transactions, and messages in StaleWorld are 100%100\% synthetic artifacts derived from AppWorld 0.2.0 (distributed under the Apache-2.0 License); no real personally identifiable information (PII) is present. Synthesized verification code in DCM-Auto is restricted by static AST/regex allowlists and snapshot hashes, and should always be executed inside read-only sandboxes in production deployments.
