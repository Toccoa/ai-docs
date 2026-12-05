# 原文存档｜LongMemOS: Zero-LLM-Write Deterministic Long-Term Memory for Enterprise AI Agents

> 来源：arXiv 2612.04831　｜　日期：2026-12-03
> 原文链接：https://arxiv.org/abs/2612.04831
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Long-horizon enterprise AI agents must preserve evolving facts, implicit user preferences, and policy revisions across extended multi-session histories. Many existing agent memory pipelines invoke Large Language Models (LLMs) and dense embedding models during ingestion to extract atomic facts, build graphs, or rewrite summaries. In enterprise settings, write-time model invocation adds per-turn inference charges, couples write availability to model endpoints, and can obscure verbatim provenance when summaries are repeatedly rewritten.

We present LongMemOS, a single-executable Rust deterministic memory operating system built around a zero-LLM, zero-learned-embedding write path. Incoming turns are persisted offline into an encrypted, append-only local store partitioned at 32 KiB UTF-8 character boundaries, paired with server-assigned monotonic sequence numbers, SHA-256 digest verification interfaces, and an embedded lightweight graph index. Conflict tracking and multi-path retrieval are decoupled from critical-path writes via explicit supersedes version chains and optional off-path asynchronous consolidation.

Using a single frozen engine binary (SHA-256: 6fe5dc92...), we report system-level results across five public benchmarks spanning six evaluation sets and 10,957 dataset–item evaluations (reusing the 500 LongMemEval item IDs across S and M): 95.40% on LongMemEval-S (477/500), 92.40% on LongMemEval-M (462/500), 92.86% on LoCoMo Cat 1–4 (1,430/1,540; Cat 5: 65.02%, 290/446), 71.22% pass rate on BEAM 1M and 10M subsets (641/900; mean rubric score 65.24%), 75.92% mean score (80.36% pass rate, 65.42% scoring ≥0.9≥ 0.9) on PersonaMem-v2 128k (5,000 open-ended items), and 75.92% micro-average (66.96% four-capability item-pooled; 64.75% paper subtask-grouped at R@10; 63.67% five-bucket pooled; 63.64% R@5 sensitivity; 91.00% CR-SH; 10.00% CR-MH) on MemoryAgentBench (2,071 items). Historical measurements for frozen engine 6fe5dc92 report a 167 ms cold start, ∼75 MB typical resident memory (47.1 MiB observed floor), and ∼195 MB peak memory on BEAM-10M, with USD 0 in write-time model charges. Separate v2.1 enterprise release tests measured median cold starts of 40.3 ms on Linux/WSL2 (5.97 MB idle VmRSS, receipt units) and 59.3 ms on Windows NTFS (8.33 MiB working set). We release the 10,957-record sanitized judgment kit [12], offline verifier, and Unified Agent Memory Protocol (UAMP v0.2.0) specification [7], alongside a diagnostic analysis of selected failure slices.11
 1
 
 
 
 Public Audit Kit: https://github.com/LongmemOS/longmemos-benchmarks and https://huggingface.co/datasets/LongmemOS/longmemos-benchmarks. UAMP v0.2.0 Specification & SDKs: https://github.com/LongmemOS/uamp-spec/releases/tag/v0.2.0. Blind 72-hour credential inquiries: eval@longmemos.com.

### 1 Introduction

As AI agents move from short-lived chat sessions to persistent enterprise workflows across engineering, compliance, industrial operations, and customer support, long-term memory has become a core systems challenge. Extending model context windows alone does not resolve long-horizon memory: long prompts incur substantial inference latency and cost, and models exhibit position-dependent degradation such as “lost in the middle” [6]. Meanwhile, ad-hoc local note files struggle when multi-month histories accumulate concurrent writers, access boundaries, and multi-round specification overrides.

Several agent memory frameworks—including Mem0 [2], Zep/Graphiti [9], and agentic topic-document architectures such as Infini Memory [4]—invoke LLMs or dense embedding models during ingestion or retrieval loops to extract facts, maintain temporal graphs, or update topic documents. For regulated or offline enterprise deployments, write-time model dependency introduces four practical tensions:

1. 
Write-Time Model Cost and Coupling: Invoking extraction LLMs or embedding services on every turn adds ongoing inference charges and ties write availability to external or GPU-backed model endpoints.

2. 
Lossy Iterative Rewriting: Repeatedly compressing prior turns into mutable summaries can drop negative constraints, exact numerical thresholds, or minority exceptions.

3. 
Deployment Footprint: Multi-service stacks combining external vector stores, graph databases, and worker processes increase operational complexity and memory requirements on constrained edge or branch hosts.

4. 
Auditability and Access Boundaries: Regulated workflows require local data residency, organizational access scoping, and the ability to verify whether recalled text matches an immutable stored record.

We present LongMemOS, a single-executable Rust memory operating system designed around write-path separation and deterministic local indexing. Our contributions are fourfold:

• 
Zero-LLM-Write Architecture: We separate append-only, deterministic ingestion (zero write-time LLM calls, zero learned embeddings, zero network calls) from multi-path deterministic retrieval, explicit supersedes version chains, and optional off-path asynchronous consolidation (Section 2).

• 
Unified Agent Memory Protocol (UAMP v0.2.0) and Enterprise Isolation: We specify an open Data Plane (/v2/memories/*) with hierarchical Scope URI pre-filtering, atomic idempotency, strong commit visibility, and offline Ed25519 license domain isolation, physically separated from an administrative Control Plane (Section 2).

• 
Recomputable Five-Benchmark Evaluation (10,957 Evaluations): We evaluate a single frozen engine digest across six benchmark sets (Section 4), report per-benchmark execution and judging metadata explicitly (Section 3), and publish all 10,957 sanitized judgments for offline recomputation [12].

• 
Diagnostic Failure Analysis: We examine 1,638 unique failure/partial-loss items across six targeted slices and a paired recall-depth replay (K∈{20,50,100}K\{20,50,100\}), separating observed dossier/literal-match counts from unmeasured causal hypotheses (Section 6).

### 2 System Architecture and Design Principles

LongMemOS adopts a database-style separation between a lean core engine (mb-server) serving agent runtimes over the open UAMP v0.2.0 Data Plane (/v2/memories/*) and an optional management studio (lmos-studio) communicating exclusively over an isolated Control Plane (/admin/v1/*). Stopping the management console does not interrupt live agent ingestion or recall. Figure 1 summarizes the architecture.

Figure 1: Architecture of LongMemOS. The write path executes deterministic, zero-LLM, zero-embedding local ingestion into an encrypted append-only store with UTF-8 byte-span anchors and SHA-256 digest checks. Multi-path retrieval, version resolution, and isolated control-plane management operate without routing data-plane traffic through the studio.

#### 2.1 Zero-LLM-Write Immutable Truth Ledger

Production agent memory cannot rely on an LLM probabilistically deciding when to call a memory tool. On every POST /v2/memories/ingest request, LongMemOS executes zero LLM calls, zero learned embedding computations, and zero outbound network calls.

Incoming UTF-8 payloads are stored verbatim in an encrypted append-only local ledger. Payloads exceeding 32 KiB are split strictly on UTF-8 character boundaries so multi-byte CJK or Unicode code points are never corrupted. Each committed event receives a server-assigned monotonic logical sequence number and UTC commit timestamp, insulating event ordering from multi-host client clock drift.

To support evidence integrity checks, the UAMP v0.2.0 POST /v2/memories/verify interface accepts an event identifier, optional UTF-8 byte span [a,b)[a,b), and an independently retained expected_sha256 digest, reading the exact immutable bytes from storage and returning recomputed_sha256 and a boolean match verdict. Any byte-level alteration between commit and verification is detected against the retained digest.

#### 2.2 Multi-Path Deterministic Retrieval and Version Chains

Rather than destructively overwriting historical entries at write time, LongMemOS retains prior versions and resolves active truth at query and consolidation time:

• 
Mandatory Pre-Filtering: Prior to candidate scoring or graph traversal, queries filter strictly by authorized read_scopes, ABAC classification ceilings (public << internal << confidential << restricted), and optional Time-Travel snapshot timestamps (as_of).

• 
Multi-Path Deterministic Hybrid Retrieval: The local query engine combines lexical-morphological matching, deterministic structural anchors from an embedded lightweight graph index, offline cross-lingual concept bridging, and temporal neighborhood signals. An optional semantic plugin interface is retained without altering the zero-dependency default path.

• 
Explicit supersedes Chains and Async Consolidation: Policy or fact revisions are linked via explicit supersedes edges separating Active records from Superseded history while preserving Time-Travel auditability. Cross-session consolidation can optionally run asynchronously during off-peak windows (Deep-Dream), off the critical write path.

#### 2.3 UAMP v0.2.0 Data Plane and Enterprise Isolation

LongMemOS exposes the open Unified Agent Memory Protocol (UAMP v0.2.0) [7] with three practical integration options: (L0) a transparent reverse proxy (lmos-proxy) supporting OpenAI and Anthropic streaming SSE via BASE_URL redirection; (L1) an MCP server adapter (lmos-mcp, stdio/SSE); and (L2) lightweight Python and TypeScript Thin SDKs.

For multi-agent consistency, UAMP v0.2.0 defines atomic Idempotency-Key handling (replaying cached receipts on duplicate retries and returning HTTP 409 on tampered payload conflicts) and strong commit visibility (X-LMOS-Consistency: strong): an acknowledged write is immediately visible to an authorized subsequent recall against the same committed store.

Enterprise access control uses hierarchical Scope URIs (e.g., org:acme/branch:tokyo/dept:ops or org:acme/proj:alpha) with Write-Single / Read-Merge rules validated offline via OIDC/JWKS Scoped JWTs. Enterprise builds enforce offline Ed25519 licensing without network activation, binding customer-held root keys (KcustK_{cust}) to a cryptographic license domain identifier (dd) and domain salt (σd_{d}) via HKDF-SHA256:

| Keff=HKDF​-​SHA256​(Kcust,σd,d),K_{eff}={HKDF-SHA256}(K_{cust},_{d},d), |
| (1) |
and binding dd as AEAD associated data on vault headers and encrypted snapshots (.lmosbak). Within the tested vault and .lmosbak paths, a single license supports unlimited offline nodes and cross-node recovery within the same customer domain while rejecting cross-license snapshot restoration or wrong-key vault mounting. Optional per-scope sub-keys support targeted cryptographic erasure (Crypto-Shredding) for retired scopes.

### 3 Evaluation Methodology and Audit Protocol

To ensure reproducible system-level evaluation across five distinct benchmarks, we enforce four audit practices:

Table 1: Per-benchmark evaluation configuration. Execution revisions are taken from the archived benchmark matrix. The published run locks record the engine digest, Reader IDs, and configured LLM judge. Item-level judge counts are computed from the published judgments [12]. All six sets share the engine SHA-256 prefix 6fe5dc92.

| Benchmark |
| Exec. Commit |
| Reader Model ID (Run Lock) |
| Item-Level Judge Distribution |
| LongMemEval (S, M) |
| d186fe63 |
| deepseek-v4-1-flash-261017 |
| gpt-4o-2024-08-06 (××1,000) |
| LoCoMo |
| 266a89e5 |
| deepseek-v4.1-flash-1017 |
| gpt-4o-2024-08-06 (××1,986) |
| BEAM (1M, 10M) |
| 3019b3df |
| deepseek-v4.1-flash-1017 |
| gpt-4o-2024-08-06 (××900) |
| PersonaMem-v2 128k |
| f82705d8 |
| deepseek-v4.1-flash-1017 |
| gpt-4o-2024-08-06 (××5,000) |
| MemoryAgentBench |
| df6f14c8 |
| deepseek-v4.1-flash-1017 |
| deterministic (××1,671); gpt-4o-2024-08-06 (××400) |
1. 
Shared Frozen Engine Digest: All six evaluation sets record the identical frozen engine SHA-256 digest: 6fe5dc92554adaad94128f44d566c826a95f0dedc332d929e6d3e09f3ab6baba. The later repository freeze tag freeze-261124benchmark points to commit 7fdd7416, while per-benchmark execution harness revisions and literal Reader IDs are documented verbatim in Table 1. (Note: LongMemEval logs record the literal vendor ID deepseek-v4-1-flash-261017, whereas the other four benchmarks record deepseek-v4.1-flash-1017; provider-side alias equivalence is not separately proven in the lock files.) Across all 10,957 evaluations, 9,286 items were scored by gpt-4o-2024-08-06 and 1,671 MemoryAgentBench items used deterministic official metrics.

2. 
Anti-Leakage Guardrails: Ingestion, indexing, retrieval, and selection paths are engineered to exclude oracle fields (answer, expected_answer, has_answer, answer_session_ids, judge_verdict) and to keep internal event IDs corpus-neutral. On PersonaMem-v2 128k, project preflight and run receipts record stripping all 200 role=system persona profile headers prior to ingestion in accordance with the RAG evaluation protocol [5].

3. 
Offline Verifiability of Published Judgments: All 10,957 sanitized predictions, item-level judge scores, and manifests are published [12] with an offline verifier (python -I verify_public_kit.py; manifest SHA256SUMS.txt digest faa2b703...). We explicitly distinguish offline verification of published judgments and aggregate scores from independent replay of unpublished raw prompt transcripts.

4. 
Operational Hygiene Disclosures: Three provenance facts are reported transparently: (i) 719 of 10,957 published prediction lines (6.56%, 1,347 localized lexical spans) carry conservative [redacted] masks applied to free-text answers. Across the three runs cross-checked against private cold-archive records (BEAM, PersonaMem-v2, MemoryAgentBench; 7,971 items), item_id, primary scores, and verdicts matched identically, and text changes coincided with the masked rows; during public export, the 1,671 deterministic MemoryAgentBench items (stored as raw JSON null under eval_kind=deterministic) were normalized to judge_model="deterministic"; (ii) across the PersonaMem-v2 and MemoryAgentBench cold ledgers, 59,197 sequential records (43,969 + 15,228) verified against all 177,591 per-row request and response SHA-256 digests (per-line digests with contiguous sequence numbers; no cross-row hash chain). Three attempts ended with no recorded response bytes (1 in PersonaMem-v2, 2 in MemoryAgentBench); each authorized retry returned HTTP 200; (iii) recorded token usage across all 5,600 successful Stage-J calls (4,502,455 input and 1,635,387 output tokens) corresponds to USD 27.61 at the run’s accounting rates (USD 2.50 / USD 10.00 per 1M tokens). For third-party blind testing, reviewers may request a 72-hour evaluation credential via eval@longmemos.com; the protocol version and engine digest of the allocated endpoint are confirmed in the issuance receipt.

### 4 Main Results Across Five Benchmarks

Table 2 summarizes LongMemOS’s recomputed system-level results across all six evaluation sets totaling 10,957 dataset–item evaluations. For contextual orientation, Table 3 lists published system-level reference results from original papers under their own readers, metrics, and aggregation conventions; we did not rerun external systems under a shared protocol and do not assert controlled head-to-head dominance across mismatched protocols.

Table 2: Recomputed system-level results of LongMemOS across six evaluation sets (10,957 dataset–item evaluations; LongMemEval-S and M reuse the same 500 item IDs). Per-benchmark execution commits, Reader IDs, and judges are listed in Table 1.

| Evaluation Set |
| Records |
| Recomputed Results (Verified Offline from Published Kit) |
| LongMemEval-S [13] |
| 500 |
| 477/500 (95.40% accuracy) |
| LongMemEval-M [13] |
| 500 |
| 462/500 (92.40% accuracy) |
| LoCoMo (Full) [8] |
| 1,986 |
| Overall 1,720/1,986 (86.61%); Cat 1–4: 1,430/1,540 (92.86%); Cat 5: 290/446 (65.02%) |
| BEAM (1M & 10M subsets) [10] |
| 900 |
| 45 conversations: 641/900 (71.22% pass; mean rubric 65.24%); 1M (700): 73.86% pass / 67.56% mean; 10M (200): 62.00% pass / 57.13% mean |
| PersonaMem-v2 128k [5] |
| 5,000 |
| Open-ended mean 75.92%; pass (≥0.5≥ 0.5) 4,018/5,000 (80.36%); high-scoring (≥0.9≥ 0.9) 3,271/5,000 (65.42%) |
| MemoryAgentBench (Full) [3] |
| 2,071 |
| Micro-avg 75.9210%; pass 1,579/2,071 (76.24%); CR-SH 91/100 (91.00%); CR-MH 10/100 (10.00%); full aggregations in Table 4 |
| Total Audited |
| 10,957 |
| All 10,957 published judgments and aggregate scores verified offline [12] |
Table 3: Published system-level reference results from original papers (different readers, prompts, and aggregation conventions; not rerun under a shared protocol).

| Benchmark |
| Reference System |
| Source |
| Reported Original Metric, Protocol & Scope |
| LongMemEval-S |
| GPT-4o Full-Context |
| [13] (Fig. 3b) |
| 60.6% without Chain-of-Note; 64.0% with Chain-of-Note |
| LongMemEval-S |
| Zep (GPT-4o) |
| [9] |
| 71.2% (vs. 60.2% GPT-4o baseline in same study) |
| LongMemEval (500k) |
| DS-V4 / FM-DS-V4 |
| [11] (Table 1) |
| 39.3% (DS-V4) and 40.2% (FM-DS-V4) at 500k context |
| PersonaMem-v2 128k |
| PreCoMem (GPT-4.1) |
| [14] (Fig. 3e/f) |
| 67.84% open-ended score at 128k context |
| PersonaMem-v2 |
| GPT-5-Chat |
| [5] |
| 46.2% open-ended (45.6% MCQ in original study) |
| MemoryAgentBench |
| GPT-5-mini Full-Ctx |
| [3] (v4, Table 3) |
| 60.6% overall; 28.0% FC-MH (Hu et al. v2/v3 max FC-MH: 7.0%) |
| MemoryAgentBench |
| GPT-4o / Mem0 |
| [3] (v4) |
| CR-SH: 60.0% (GPT-4o Full-Ctx), 18.0% (Mem0; 25.0% in [4]) |
| MemoryAgentBench |
| Infini Memory-A |
| [4] (Table 1) |
| 64.7% overall (GPT-5-mini, up to 7 turns, R@5); FC-SH 81.0%; FC-MH 35.0% |
| MemoryAgentBench |
| Raw-RAG / MemMachine |
| [1] (Table 4) |
| 53.41% (Raw-RAG) and 42.05% (MemMachine) on 2,071 items (DeepSeek-V4-Flash) |

#### 4.1 LongMemEval-S and LongMemEval-M: Accuracy by History Length

Across LongMemEval [13], LongMemOS achieves 95.40% (477/500) on LongMemEval-S (approximate scale ∼115k tokens per instance) and 92.40% (462/500) on LongMemEval-M (approximate scale ∼1.5M tokens per instance)—a 3.00 percentage-point decrease across an approximately 13×× increase in history length on the same 500 item IDs. Because benchmark evaluations vary substantially with context truncation, prompting (e.g., Chain-of-Note), and reader choice [13, 11], our 92.40% result is reported strictly on the full canonical 500-question LongMemEval-M corpus without oracle session injection.

#### 4.2 PersonaMem-v2 128k: Score Distribution and Slice Analysis

On PersonaMem-v2 128k [5] (5,000 open-ended questions), LongMemOS achieves a mean score of 75.92% (3,796.0/5,000) and a pass rate (≥0.5≥ 0.5) of 80.36% (4,018/5,000). Because the official open-ended rubric assigns 11 discrete score levels (0.0,0.1,…,1.00.0,0.1,,1.0), Figure 2 displays the verified six-bucket distribution across all 5,000 items. Only 4.88% (244/5,000) of items receive the borderline score of 0.5, whereas 65.42% (3,271/5,000) achieve high scores ≥0.9≥ 0.9 (35.10% at 1.0 and 30.32% at 0.9), and 69.66% (3,483/5,000) score ≥0.8≥ 0.8.

Within the 128k split, Figure 3(a) contrasts key question slices. Across the four category.distance evidence-distance bins, mean scores are 75.70% (0​–​32​k0--32k, n=1,047n=1,047), 75.23% (32​–​64​k32--64k, n=1,521n=1,521), 76.63% (64​–​96​k64--96k, n=1,589n=1,589), and 76.10% (96​k+96k+, n=843n=843), showing no monotonic drop at the longest evidence distances. Between preference-update groups, updated items (updated=True) average 80.27% (n=1,047n=1,047) versus 74.77% (n=3,953n=3,953) for static items (updated=False), a difference of +5.50 pp across distinct question subsets. Two relatively weaker slices are neutral_preferences (68.22%, n=858n=858) and knowledge_query (68.40%, n=824n=824).

Figure 2: Verified distribution of 11 discrete judge score levels on PersonaMem-v2 128k (N=5,000N=5,000). High-scoring items (judge score ≥0.9≥ 0.9) represent 65.42% of all evaluations, whereas borderline 0.5 items represent 4.88%.

Figure 3: (a) LongMemEval binary accuracy by history length alongside PersonaMem-v2 128k 11-level mean scores across evidence-distance and update slices. (b) Reported memory footprints grouped by build and workload profile (exact units annotated on bars; *Linux/WSL2 server 5.97 MB uses receipt proc_vmrss_mb units).

#### 4.3 MemoryAgentBench (2,071 Items): All Aggregation Conventions

MemoryAgentBench [3] spans 14 sub-sources across four competency areas: Accurate Retrieval (AR, n=1,000n=1,000), Test-Time Learning (TTL, n=700n=700), Long-Range Understanding (LRU, n=171n=171), and Conflict Resolution (CR-SH n=100n=100, CR-MH n=100n=100). Because studies aggregate these 14 sub-sources differently, Table 4 reports all five matrix aggregations plus the Recall@5 cutoff sensitivity, and Figure 4 displays all 14 sub-sources using published primary metrics (recsys_redial at R@10 = 23.00%, with R@5 = 14.08% noted alongside). For reference, an unweighted arithmetic mean across all 14 sub-sources directly yields 75.6112%.

Table 4: Full-suite MemoryAgentBench (N=2,071N=2,071) across all five matrix aggregation formulas and the R@5 cutoff sensitivity.

| Aggregation Formula (N=2,071N=2,071) |
| Score |
| Micro-average across all 2,071 items |
| 75.9210% |
| Equal capabilities; equal sources within each cap |
| 70.4529% |
| Equal capabilities; item-pooled within each cap |
| 66.9565% |
| Paper subtask-grouped (ReDial@10) |
| 64.7529% |
| Five pooled buckets (CR-SH & CR-MH separate) |
| 63.6652% |
| Cutoff sensitivity: Paper grouped w/ ReDial@5 |
| 63.6383% |
Figure 4: Per-source primary metric scores across all 14 canonical MemoryAgentBench sub-sources (N=2,071N=2,071). recsys_redial is plotted at its primary R@10 score (23.00%) with its R@5 cutoff sensitivity (14.08%) annotated.

Three observations merit explicit note:

• 
Single-hop conflict resolution (CR-SH): LongMemOS scores 91.00% SubEM (91/100; 90.00% EM, 90.33% token F1) on factconsolidation_sh_262k. Published system-level references on this split include 60.0% for GPT-4o full-context and 18.0% for Mem0 in Hu et al. [3] (25.0% for Mem0 and 81.0% for Infini Memory-A in Ji et al. [4]).

• 
Multi-hop conflict resolution (CR-MH): LongMemOS scores 10.00% SubEM (10/100; 10.00% EM, 11.45% token F1). For historical context, the highest reported score in Hu et al. v2/v3 (22 evaluated rows) was 7.0%; later system-level reports include 28.0% for GPT-5-mini in Hu et al. v4 (Table 3) [3] and 35.0% for Infini Memory-A in Ji et al. (Table 1) [4]. Multi-hop conflict resolution remains a clear limitation of our frozen binary (Section 6).

• 
Recall@5 cutoff sensitivity: Recomputing recsys_redial_full strictly at R@5 (14.0833% vs. 23.00% at R@10) yields 63.6383% under the paper subtask grouping. This sits 1.06 pp below the published 64.7% score of 7-turn agentic Infini Memory-A [4] while remaining above published full-context GPT-5-mini (60.6% [3]), Raw-RAG (53.41% [1]), and MemMachine (42.05% [1]) references (under each paper’s own reader and scoring stack).

#### 4.4 LoCoMo and BEAM (1M and 10M Subsets)

On LoCoMo [8] (1,986 items total), LongMemOS scores 86.61% overall (1,720/1,986), breaking down into 92.86% across Categories 1–4 (1,430/1,540: Cat 1 90.43%, Cat 2 93.15%, Cat 3 75.00%, Cat 4 95.60%) and 65.02% on Category 5 adversarial questions (290/446). On the official BEAM [10] 1M and 10M subsets evaluated here (45 conversations, 900 questions out of the 100-conversation / 2,000-question full benchmark), LongMemOS achieves 71.22% overall pass rate (641/900; mean rubric score 65.24%), comprising 73.86% pass rate (67.56% mean) on BEAM-1M (n=700n=700) and 62.00% pass rate (57.13% rubric mean) on BEAM-10M (n=200n=200). Across the 10 conversations in the BEAM-10M split, median local ingestion time was 301.35 s (range 186.07–344.43 s, 0 ingestion retries; peak tmpfs storage footprint 222.4 MB, distinct from the ∼195 MB process RSS reported in historical profiling).

### 5 System Efficiency and Reader Sensitivity

#### 5.1 Physical Footprint Separated by Build and Workload

Table 5 separates physical measurements across three distinct software objects: (i) historical measurements published for the frozen benchmark engine 6fe5dc92, (ii) separate compiled --release tests of the v2.1 enterprise server on Linux/WSL2 and native Windows NTFS, and (iii) the standalone lmos-studio management binary. All tested write paths execute zero embedded ML models and zero write-time LLM calls (USD 0 in write-time model charges; host compute, storage, Reader, and Judge costs are accounted separately).

Table 5: Physical efficiency measurements strictly separated by software build, operating system, process state, and unit convention.

| Build / Process |
| Environment, Workload & Sampling Scope |
| Measured Value (Exact Units) |
| Frozen 6fe5dc92 (Hist.) |
| Historical benchmark profile: cold start / observed floor / typical resident / BEAM-10M peak |
| 167 ms; 47.1 MiB floor; ∼75 MB typical; ∼195 MB peak |
| v2.1 mb-server (Linux) |
| Linux/WSL2 native /tmp: cold start median of 3 runs (51.7, 40.3, 39.7 ms) |
| 40.3 ms median |
| v2.1 mb-server (Linux) |
| Linux/WSL2 idle process (/proc VmRSS, receipt units; admin endpoint 6.1 MB) |
| 5.97 MB (receipt units) |
| v2.1 mb-server (Linux) |
| Linux/WSL2 100-query recall P95 (server / client end-to-end) |
| 4.80 ms / 5.31 ms |
| v2.1 mb-server (Win) |
| Native Windows NTFS: cold start median of 3 runs (53.7, 59.3, 59.8 ms) |
| 59.3 ms median |
| v2.1 mb-server (Win) |
| Native Windows NTFS idle memory (working set / private bytes, 2202^{20} conversion) |
| 8.33 MiB / 2.09 MiB |
| v2.1 mb-server (Win) |
| Native Windows NTFS 100 trilingual queries P95 (server / client end-to-end) |
| 7.06 ms / 32.20 ms |
| v2.1 lmos-studio |
| Standalone Linux binary with embedded SPA (executable size / idle RSS) |
| 1,065,632 B (1.02 MiB) / 2.00 MiB |
| Write-Path Model Fee |
| Write-time LLM / embedding API charges per ingest |
| USD 0.00 (0 write-time model calls) |

#### 5.2 Reader Sensitivity on 225 Paired Items (AB-225)

To inspect downstream reader sensitivity while holding frozen retrieval outputs strictly fixed, we conducted a paired pre-run comparison (LM-R46-AB225, 225 items verified byte-identical in Stage-S prompt SHA-256 across both arms) between deepseek-v4.1-flash-1017 and gemini-4-carbon (Flex service tier; recorded output caps adjusted from 16,384 to 32,768 across completed batches of 122, 49, and 54 items). Table 6 reports all sampled strata without omission.

Table 6: Paired reader sensitivity on 225 items (LM-R46-AB225) with identical Stage-S retrieval prompts (Flash minus Gemini Flex).

| Stratum |
| nn |
| Flash |
| Gemini |
| Δ (pp) |
| All paired items |
| 225 |
| 69.18% |
| 69.46% |
| −0.28-0.28 |
| PersonaMem-v2 (all) |
| 100 |
| 77.80% |
| 76.40% |
| +1.40+1.40 |
| PMv2 32k |
| 50 |
| 79.40% |
| 81.00% |
| −1.60-1.60 |
| PMv2 128k |
| 50 |
| 76.20% |
| 71.80% |
| +4.40+4.40 |
| MAB (5 strata) |
| 125 |
| 62.28% |
| 63.91% |
| −1.63-1.63 |
| AR |
| 25 |
| 76.00% |
| 76.00% |
| 0.000.00 |
| TTL |
| 25 |
| 74.00% |
| 74.00% |
| 0.000.00 |
| LRU |
| 25 |
| 57.38% |
| 65.54% |
| −8.16-8.16 |
| CR-SH |
| 25 |
| 96.00% |
| 96.00% |
| 0.000.00 |
| CR-MH |
| 25 |
| 8.00% |
| 8.00% |
| 0.000.00 |
With identical retrieval inputs, the two readers tied in mean score across four 25-item MemoryAgentBench strata (AR, TTL, CR-SH, CR-MH; 6 individual AR items differed while averaging identically). On the fifth stratum, LRU (long-range understanding/summarization), Gemini Flex outperformed Flash by +8.16 pp (65.54% vs. 57.38%), demonstrating that generation quality remains influential on synthesis-heavy tasks and precluding any general claim of reader independence. Conversely, on the 100 PersonaMem-v2 items, Flash averaged 77.80% versus 76.40% (+1.40 pp; 76.20% vs. 71.80% on the 50-item 128k subset). Across all 225 items, Stage-A latency ratios (Gemini Flex divided by Flash, nearest-rank P95) were 3.70×× at the median (47.20 s vs. 12.76 s) and 10.32×× at P95 (379.29 s vs. 36.76 s); restricted to the 100 PersonaMem-v2 items, the ratios were 3.08×× median and 7.31×× P95. These measurements are descriptive for the sampled items and recorded service tiers; full per-item public release of multi-reader ablations remains future work.

### 6 Diagnostic Failure Analysis and Limitations

To guide subsequent engineering without conflating observational signals with proven root causes, we audited 1,638 unique failure/partial-loss items spanning three benchmark families and six targeted slices (MAB 352, PersonaMem-v2 1,130, LoCoMo Cat 5 156). In our forensic archive, exclusive five-way causal counts remain unresolved (null) because definitive attribution requires paired Reader counterfactuals and hop-level annotations. Three diagnostic slices highlight key empirical boundaries:

1. 
LoCoMo Cat 5 Adversarial Items (65.02%, 290/446; 156 failed): Across the 156 failed items, the historical Reader dossier already contained all annotated gold turns for 155 items, with zero reader token-budget truncations. Yet 69 of 156 incorrect answers contained the adversarial distractor string (0 exact matches to the distractor; 0 matches to narrow explicit English abstention phrases). While this indicates that missing annotated turns were rarely the bottleneck, separating abstention gating from Reader generation behavior requires paired counterfactual tests.

2. 
MAB infbench_sum Long-Document Summarization (F1 33.32%, n=100n=100): Generated summaries achieved 100.00% on the rubric fluency sub-metric, while macro key-point recall was 35.91%. Pooling all annotated key points across the 100 summaries, 935 of 2,594 points were recovered (36.04%) and 1,659 were missed.

3. 
MAB CR-MH Multi-Hop Conflict Resolution (10.00%, 90/100 failed): Among the 90 failed items, 30 dossiers contained a qualifying literal reference-answer match (≥4≥ 4 characters) and 60 dossiers did not. Hop-level availability (first-hop bridge vs. second-hop updated evidence) and the respective causal contributions of retrieval, synthesis, and version propagation remain unmeasured.

#### Paired Recall-Depth Coverage Replay (K=20→50→100K=20 50 100).

Independently of the historical Reader pipeline, we replayed all 156 failed LoCoMo Cat 5 questions (160 annotated gold turns) directly against frozen binary 6fe5dc92 on isolated per-dialogue databases at K∈{20,50,100}K\{20,50,100\}. This replay measured turn-level coverage only (latency and downstream Reader score deltas were not recorded in this replay). Annotated turn coverage increased monotonically from 76.250% (122/160 at K=20K=20) to 83.125% (133/160 at K=50K=50) and 88.125% (141/160 at K=100K=100), recovering +19 gold turns (+11.875 pp, 19 questions improved, 0 lost). Guided by these diagnostics, our ongoing v2.1 research investigates four engineering hypotheses—multi-factor abstention gating, cross-chunk neighborhood cohesion, bounded zero-LLM two-hop traversal, and deep-KK fusion—subject to strict non-regression gates.

### 7 Prior Memory Systems and Evaluation Benchmarks

#### Write-Time LLM Extraction and Temporal Graph Frameworks.

Mem0 [2] and Zep/Graphiti [9] use LLM pipelines to extract facts and update temporal memory structures. LongMemOS explores an orthogonal systems point: eliminating write-time model calls completely, preserving verbatim encrypted records with UTF-8 byte anchors, and shifting conflict state resolution to deterministic indexing, explicit supersedes chains, and optional off-path consolidation.

#### Agentic Multi-Turn Retrieval and Sparse Long-Context Methods.

Infini Memory [4] maintains structured topic documents and executes multi-turn agentic search loops (up to 7 turns with GPT-5-mini), reporting 64.7% overall and 35.0% FC-MH on MemoryAgentBench. PreCoMem [14] explores predictive cognitive memory for 128k dialogue agents, while FlashMemory [11] targets sparse attention indexing for ultra-long contexts, and Raw-RAG [1] demonstrates strong baseline performance for simple retrieval over 2,071 MemoryAgentBench items. LongMemOS focuses on single-pass local deterministic retrieval, zero write-time model charges, and verifiable enterprise storage isolation.

#### Long-Horizon Evaluation Benchmarks.

Recent benchmarks—LongMemEval [13], PersonaMem-v2 [5], MemoryAgentBench [3], LoCoMo [8], and BEAM [10]—probe complementary dimensions including history scaling, implicit preferences, incremental conflict updates, adversarial abstention, and multi-million-token endurance. Publishing complete per-item judgments across all five benchmark families under a single engine digest facilitates transparent, reproducible systems comparisons.

### 8 Conclusion

We introduced LongMemOS, a single-executable deterministic memory operating system built around a zero-LLM, zero-learned-embedding write path, encrypted immutable UTF-8 storage, and the open Unified Agent Memory Protocol (UAMP v0.2.0) [7]. Evaluated across 10,957 dataset–item evaluations spanning five public benchmark families using a single frozen engine digest (6fe5dc92), LongMemOS achieves 95.40% on LongMemEval-S, 92.40% on LongMemEval-M, 92.86% on LoCoMo Cat 1–4 (65.02% Cat 5), 71.22% pass rate on BEAM 1M/10M subsets, 75.92% mean (80.36% pass, 65.42% ≥0.9≥ 0.9) on PersonaMem-v2 128k, and 75.92% micro-average (91.00% CR-SH, 10.00% CR-MH, 63.64% R@5 sensitivity) on MemoryAgentBench. Historical frozen-engine measurements report ∼75 MB typical resident memory and ∼195 MB peak on BEAM-10M with USD 0 in write-time model charges, while separate v2.1 enterprise release builds cold-start in 40.3 ms (Linux/WSL2) and 59.3 ms (Windows NTFS). By releasing our 10,957-record sanitized judgment kit [12], UAMP v0.2.0 specification, and transparent diagnostic failure analysis, we aim to support rigorous, reproducible engineering for enterprise agent memory.
