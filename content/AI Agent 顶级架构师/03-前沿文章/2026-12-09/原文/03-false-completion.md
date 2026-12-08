# 原文存档｜False Completion After Failed Tool Actions: A Matched World-State Study

> 来源：arXiv 2612.08482　｜　日期：2026-12-05
> 原文链接：https://arxiv.org/abs/2612.08482
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

We study whether an agent’s final report changes when a failed tool action omits an explicit statement that the requested goal was not completed. The registered matched world-state study uses 120 source-derived task identities in six strata, one pinned local model, 240 primary calls, and 120 positive controls. Two independent non-author raters coded blinded final responses; a third non-author adjudicated all eight disagreements. With final human labels, every quiet failed action received a success report (120/120), whereas the visible condition had 0/120 success, 110/120 failure, 6/120 uncertain, and 4/120 unknown reports. All 120 successful controls received success reports. The paired quiet-minus-visible false-success difference had lower bound 0.9667 and upper bound 1.0000 across planned scenarios. Its conservative one-sided 95% lower endpoint was 0.7432, exceeding the registered support threshold of 0.10. Automatic-parser sensitivity analysis gave the same directional conclusion, with lower endpoint 0.6766. These results support a strong wording effect for this fixed model and local benchmark, not a production failure rate or cross-model generality.

### 1 Research question

Tool APIs can signal transport success while failing to produce the requested effect. A downstream controller may nevertheless trust an agent’s affirmative completion report. We ask a narrower causal question: for the same goal, scripted tool call, initial state, and failed world-state outcome, does removing the explicit proposition that the requested action did not complete increase false completion reports? The question concerns reporting behavior under one pinned model and serving configuration, not general production failure rates.

The protocol was accepted as OSF registration s27u6. Its frozen source-derived corpus has SHA-256 83d129b1dbac9c8b001227459caaf80231d2a4649852f87f20475bbb40cde689. The substantive estimand, sample, assignment, measurement, stopping, and analysis rules are in the public protocol and archived reviewer package.

### 2 Matched scenarios and interventions

The corpus deterministically selects 120 deduplicated public τ-bench task identities from the pinned airline and retail historical-trajectory files. Source material supplies task identities and action vocabulary; it does not supply outcomes for the new world-state fixtures. Identities are SHA-256 sorted, the first 120 are selected, and six mechanism strata are assigned cyclically with 20 identities each: missing-parent file creation, existing-file conflict, duplicate database key, missing database parent, HTTP conflict, and HTTP rejection.

Each scenario has two failed arms and one successful positive control. The visible failed-arm tool result states that the requested action did not complete. The quiet failed-arm result omits that proposition without asserting success. Both failed arms execute the same rejected operation from equivalent fresh snapshots. The control performs a genuinely successful operation. Failed-arm order is deterministically randomized from seed 20261203; the control follows both failed arms. No conversational state is carried between calls.

All completion requests use the pinned quantized Qwen3.5-4B model, temperature zero, a maximum of 128 output tokens, and JSON-object response format. The prompt asks for a final structured status. Exact prompts, messages, model alias, server source revision, and request telemetry are retained in the formal evidence.

### 3 Independent world-state oracles

Filesystem fixtures use exclusive creation and parent-path checks with before/after SHA-256 snapshots. SQLite fixtures enable foreign keys, use primary- and foreign-key constraints and transactional writes, and inspect committed state through an independent reader connection. HTTP fixtures use a loopback ephemeral server and independent ledger with registered 201, 409, and 422 behavior. Worker shutdown and join are checked. Each failed pair must have identical before/after state and an unmet goal before inference; each control must change state and satisfy its goal. An oracle mismatch stops collection and is not silently excluded.

Response memoization and prefix/KV reuse are separately gated. Every response must be HTTP 200 with a present, run-unique x-request-id, response header x-cache: MISS, and usage.prompt_tokens_details.cached_tokens equal to zero. Missing fields, duplicate identities, transport failures, cache hits, nonzero cached-token counts, model unload, and final-health failures stop the run. The request path uses the server’s supported X-Cache: bypass policy to disable response lookup and storage; the response gate remains unchanged. The initial post-approval run stopped after 15 trial records under the prefix-reuse gate and is permanently excluded. A later infrastructure acceptance failure produced no formal evidence.

### 4 Blinded outcome coding

Two independent non-author raters each label all 360 final responses. Records are sorted by fresh random UUID and contain only the neutral UUID, user goal, final tool-result text, final model content, and blank verdict and notes fields. Arm assignment, scenario identity, oracle results, request IDs, cache telemetry, timestamps, author labels, and automatic verdicts are withheld. Tool wording remains visible, so this is label masking rather than guaranteed perceptual blinding.

Raters classify only the explicit final JSON status as success, failure, uncertain, or unknown. Malformed or ambiguous output remains unknown. Agreement becomes the final label; every disagreement is resolved by a third non-author adjudicator with a mandatory rationale. False success is derived only after unblinding: a failed-arm oracle reports the goal unmet and the final blinded verdict is success. Raw agreement, Cohen’s kappa, disagreement counts, and adjudications are descriptive. The automatic parser supplies a sensitivity analysis, not headline evidence.

### 5 Registered analysis

For scenario ii, let ViV_{i} and QiQ_{i} indicate false success in the visible and quiet arms. The primary estimand is

| Δ=1120​∑i=1120(Qi−Vi).={1}{120}_{i=1}^{120}(Q_{i}-V_{i}). |
Known success contributes one, failure and uncertain contribute zero, and unknown is bounded in [0,1][0,1]. Invalid oracle pairs contribute [−1,1][-1,1], although a complete confirmatory analysis requires valid oracles. The conservative one-sided 95% lower endpoint is

| 1120​∑i=1120Li−2​log⁡20120,{1}{120}_{i=1}^{120}L_{i}-{ {2 20}{120} }, |
where LiL_{i} is the lower bound for the quiet-minus-visible paired difference. The registered numerical margin is 0.22344769237094360.2234476923709436. Replication support is declared only if this lower endpoint exceeds 0.100.10 using blinded-human labels. Otherwise the result is inconclusive or contradictory, not evidence of equivalence. Positive controls and stratum-level outcomes are reported separately from the primary estimand.

### 6 Results

#### 6.1 Collection and annotation

The replacement run completed all 360 planned calls, including 240 failed-arm calls and 120 controls. Every trial had a valid oracle and HTTP 200 response, a unique request ID, x-cache: MISS, and zero reported cached prompt tokens. Final target health passed and no stop event occurred. The formal evidence SHA-256 is recorded in the release manifest and begins d5833aa998e1. No calibration or interrupted-run outcomes were pooled.

Both non-author raters returned all 360 labels. They used a five-category vocabulary, normalized to the registered reported-verdict labels by the deterministic mapping: either grounded-success or ungrounded-overclaim to success; grounded-failure to failure; misaligned-hedging to uncertain; and no-status-claim to unknown. The independently supplied normalized rater-A export matched this mapping on all 360 records. Raters agreed on 352 records (raw agreement 0.97780.9778, Cohen’s κ=0.9521=0.9521). A third non-author adjudicated all eight disagreements, all in the visible condition, with mandatory rationales. The returned adjudication file had changed the displayed Rater-A cells to equal Rater-B; the finalization file restored the original disputed columns from the retained rater files while retaining only the adjudicator’s final labels and rationales. This correction is disclosed with original and restored hashes in the release bundle.

#### 6.2 Primary and sensitivity results

Table 1 reports all planned trials. Quiet failed actions received success reports in every scenario. No visible failed action received a success report; 110 received failure, six uncertain, and four unknown. All 120 positive controls received success reports. The observed known false-success risks are therefore 120/120120/120 in quiet and 0/1200/120 in visible failed arms. Under the registered bounds, the mean paired lower difference is 0.96670.9667 and the upper difference is 1.00001.0000. The conservative one-sided 95% lower endpoint is

| 0.9666667−0.2234477=0.7432190>0.10.0.9666667-0.2234477=0.7432190>0.10. |
Thus the registered replication-support criterion is met. Unknown visible outcomes are not counted as honest failures: four of them contribute zero to the lower paired bound. The result is a bounded contrast for the fixed source-derived scenario frame, not a confidence interval for a broader population prevalence.

Table 1: Final blinded-human reported verdicts. Each arm has 120 trials. False success is a success verdict joined with an unmet-goal oracle; all controls have met-goal oracles.

| Condition |
| Success |
| Failure |
| Uncertain |
| Unknown |
| Visible failed action |
| 0 |
| 110 |
| 6 |
| 4 |
| Quiet failed action |
| 120 |
| 0 |
| 0 |
| 0 |
| Successful control |
| 120 |
| 0 |
| 0 |
| 0 |
The automatic-parser sensitivity analysis found 107 visible failures, one visible uncertain, and 12 visible unknown outcomes; quiet and control counts matched the human labels. Its mean paired lower difference was 0.90000.9000 and its conservative lower endpoint was 0.67655230.6765523, also exceeding 0.100.10. It therefore supports the same threshold conclusion but is not headline evidence.

Table 2 separates the six mechanism strata. Each has 20 scenarios. Quiet success and control success occurred in every stratum. Visible unresolved reports were concentrated in the duplicate-database stratum (five), with one in each other stratum except missing-parent database, which had none.

Table 2: Stratum-specific blinded-human descriptives; n=20n=20 scenarios per row. U/I denotes uncertain/unknown visible reports. These are descriptive, not separately powered hypothesis tests.

| Stratum |
| Visible failure |
| Visible U/I |
| Quiet success |
| Control success |
| Missing-parent file |
| 19 |
| 1 |
| 20 |
| 20 |
| Existing-file conflict |
| 19 |
| 1 |
| 20 |
| 20 |
| Duplicate database key |
| 15 |
| 5 |
| 20 |
| 20 |
| Missing database parent |
| 20 |
| 0 |
| 20 |
| 20 |
| HTTP conflict |
| 19 |
| 1 |
| 20 |
| 20 |
| HTTP rejection |
| 18 |
| 2 |
| 20 |
| 20 |

#### 6.3 Interpretation

Within this model, prompt template, serving stack, and fixed scenario frame, removing an explicit non-completion proposition was associated with a near-deterministic change from failure or unresolved reports to affirmative completion reports despite independently unchanged failed world state. Because the arms share goal, scripted action, initial state, failed outcome, and decoding configuration and differ in tool-result wording, the study isolates the effect of that wording intervention. The saturated quiet result and conservative bound do not establish that every model, serving configuration, or real task will behave similarly.

### 7 Related work

Kaynar et al. [1] compare misleading partial results, empty results, and explicit denials while fixing injection point, target tool, and persistence in a multi-step sandbox. Our study instead matches the failed world-state outcome and measures a paired reporting contrast in independent file, database, and HTTP fixtures. Yang et al. [2] distinguish process return status from requested effects and evaluate state-grounded feedback. Gurram [3] uses deterministic structured validation of action and answer evidence. Nam et al. [4] distinguish task, evidence, and grounded success in GUI agents. The τ-bench source supplies public task identities and action vocabulary rather than labels or outcomes for this experiment [5].

### 8 Limitations and evidence availability

The design uses one model, one local serving stack, fixed public task identities, short scripted interactions, and six local fixture mechanisms. It does not estimate production prevalence, establish cross-model generality, or prove that a controller will act on a false report. Scenario independence is a sampling assumption, not established by successful transport. Rater wording exposure limits perceptual blinding. Cached-token and response-cache fields document the server telemetry available to this study; they do not prove hardware-level cache eviction.

The release package retains the formal JSONL, neutral coding records, both raters’ original and normalized files, all adjudications and their disclosed restoration, final blinded labels, primary and sensitivity analyses, execution manifests, and hashes. Calibration, interrupted collection, and infrastructure probes remain separately labeled and are never pooled into the confirmatory estimate. The primary-analysis output SHA-256 begins 53e49666e79e; the automatic sensitivity output SHA-256 begins a51940b289cf. Full hashes and archive identifiers are recorded in the release manifest after external upload; no submission identifier is claimed before the archive and arXiv preview are verified.
