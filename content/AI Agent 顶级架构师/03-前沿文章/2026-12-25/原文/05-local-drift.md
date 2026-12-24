# 原文存档｜When Useful Experience Fails Silently: Applicability Boundaries and Selective Adaptation of Agent Memory

> 来源：arXiv 2612.38409　｜　日期：2026-12-23
> 原文链接：https://arxiv.org/abs/2612.38409
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

External memory cards help language model agents reuse verified domain rules and tool conventions without repeatedly inspecting large environments. Evolving deployments rarely stay stationary or reset completely; instead, they undergo local drift, where a specific policy clause, column coverage rule, or API argument contract shifts while neighboring rules stay valid. Across five controlled local drift panels spanning policy manuals (RuleArena-Tax, RuleArena-Airline-v2), SQL exploration (CLBench), and stateful enterprise APIs (Δ​τ-Bench) alongside four model families, we trace how a calibrated memory card becomes a silent liability. Reusing an unmodified card drops accuracy on changed targets to 0/480/48 on both RuleArena panels while suppressing manual checks, and yields plausible responses that corrupt persisted backend state in Δ​τ-Bench; unscoped edits swing to the opposite extreme, collapsing unaffected sibling and multi-clause slices to 0/360/36. Probing boundary discovery and automated updates exposes two core failure modes: coarse warnings either go ignored or waste hundreds of reads under unbroken memory compliance, while automated revisions from single episodes collapse into delta patches that drop stable clauses. Clause-bound triggers, coverage evidence, attributed feedback, complete scoped updates, and cards pairing explicit preconditions with concrete call signatures isolate drift cleanly across substrates and model scales.

Figure 1: Overview of agent memory under local environment drift (E0→E1E\_{0} E\_{1}), illustrated with RuleArena-Airline-v2. When a calibrated memory card M0M\_{0} meets a narrow shift inside target scope ϕ (C1C\_{1}), unchecked reuse produces silent negative transfer (A), while unscoped edits, coarse reminders, or delta patch revisions that omit untouched clauses trigger collateral collapse, compliance errors, or excessive re-reading (B). Condition triggers and self-contained scoped revisions (M1M\_{1}) isolate verification to ϕ while preserving C2C\_{2} and C3C\_{3} (C); the same dynamics appear across rule manuals, SQL schemas, and stateful APIs.

### 1 Introduction

Equipping language model agents with external memory turns expensive environment exploration into compact, reusable experience Ouyang et al. (2026); Xu et al. (2025); Zhang et al. (2026b). After an agent queries a database schema, navigates an API suite, or reads a policy tariff, distilling that trajectory into a memory card raises accuracy while cutting redundant inspection calls. Existing evaluations largely treat environments as either stationary worlds where verified rules stay true or clean domain switches where prior memory is discarded Wu et al. (2025); Zheng et al. (2025).

Production deployments fall between those extremes through local drift: a single clause or interface precondition changes while neighboring rules hold. Two cases from our panels illustrate the failure. In an enterprise risk service (Δ​τ-Bench v2→v3v\_{2} v\_{3}), a legacy creation endpoint still returns a normal confirmation payload when invoked from memory, yet silently ignores unspecified clearance tiers and writes an invalid record. In tax preparation (RuleArena-Tax TY0 → TY1), an annual update raises the Single standard deduction from $13,850\$13{,}850 to $15,450\$15{,}450 while leaving joint deductions, self-employment worksheets, and capital gain brackets untouched. Trusting the calibrated TY0 card suppresses manual checks and misses all 48/4848/48 single returns, while broadly rewriting the constant across filing statuses repairs single returns only to break all 36/3636/36 joint and 36/3636/36 multi-clause returns.

Both failures stem from a central tension in continual agent memory (Figure 1). Memory delivers efficiency by suppressing routine inspection, yet suppressing inspection hides the signal that a clause’s applicability boundary has shifted. Handling local drift goes beyond deciding whether to keep or revoke an entry Zhou et al. (2026); Chao et al. (2026): an agent must localize where a rule still holds, uncover the narrowed boundary under sparse feedback, propagate selective edits without eroding trust in untouched rules, and encode preconditions when writing memory.

We study this lifecycle across three interactive substrates and five local drift panels (RuleArena-Tax, RuleArena-Airline-v2, CLBench date migration, and Δ​τ-Bench Risk and Clinical evolutions), requiring every memory card to pass an original snapshot (E0E\_{0}) reuse gate before drifted (E1E\_{1}) testing. Our study addresses four questions: RQ1 (Scope) how local drift propagates across changed, sibling, and protected slices under stale reuse, deletion, overbroad edits, and scoped revision; RQ2 (Discovery) what pre-use cues and post-failure feedback localize shifted boundaries; RQ3 (Transfer) whether automated revisions from single episodes generalize to held-out tasks with minimal checks; and RQ4 (Format) how verbatim excerpts, prose narratives, and condition headers balance boundary retention against execution fidelity under matched token budgets.

This study contributes three findings and reusable artifacts:

1. 
A local drift protocol with counterfactual accounting. Five calibrated testbeds partition post-drift evaluation into target, sibling, and protected slices, pairing exact task passes with stale and overbroad counterfactual oracles and inspection counts per stage.

2. 
Isolation of memory compliance and delta patch omission. Generic pre-use reminders either trigger zero checks (0/1520/152 on Δ​τ-Bench and 00 reads on Tax) or cause 921921 reads on Airline-v2 while leaving 2828 stale errors under unbroken memory compliance. Automated revisions from single episodes often collapse into short delta patches that drop untouched clauses, forcing 843​–​966843--966 reads on Tax and degrading stable multi-clause tasks.

3. 
Design principles validated across four model families. Across all five panels and 4,9584{,}958 additional episodes spanning model families, scales, and thinking modes (deepseek-flash, Qwen4-35B-A3B, glm-5.3-flash, glm-5.4), clause-bound triggers, coverage evidence, and attributed feedback isolate drift cleanly, while condition headers protect boundaries and concrete signatures support reliable tool invocation.

### 2 Related Work

#### Experience Accumulation and Skill Memory.

Recent work distills agent trajectories into external memory, building on verbal and experiential agents Shinn et al. (2023); Zhao et al. (2024); Wang et al. (2024) alongside strategy banks (ReasoningBank; Ouyang et al., 2026), test time self evolution (Evo-Memory; Wei et al., 2025), note networks (A-MEM; Xu et al., 2025), context playbooks (ACE; Zhang et al., 2026b), runtime RL (MemRL; Zhang et al., 2026c), intent and metacognitive memory control Yang et al. (2026a); Liang et al. (2026), experience following analyses Xiong et al. (2026), and cross repository transfer Kim et al. (2026). These methods ask what to store when abstractions remain valid; our study begins after E0E\_{0} calibration and tracks how unwritten boundaries fail under E0→E1E\_{0} E\_{1} drift.

#### Stale Memory Governance, Repair, and Boundaries.

Persistent memories degrade as environments change. Zhang et al. (2026a) show that iterative consolidation corrupts useful memory even without external drift by stripping conditions and overgeneralizing, favoring raw traces, and Hu and Ramachandran (2026) report capability dependent trust failures. Under source updates, STALE Chao et al. (2026) tests conflict detection, TEPA Zhou et al. (2026) revokes conflicting entries, MemGuard Wang et al. (2026) stores verifier signals, and Chu (2026) compares re-reading against local graph repair costs after explicit document revocations. Repair methods such as MemoRepair Zhao et al. (2026) and dependency rollback Yu et al. (2026) propagate invalidations across linked entries, while Cui et al. (2026) regulate verbal feedback loops. Closest in naming, BASM Lin et al. (2026) learns skill selection boundaries over static tool suites. Mirroring locality and specificity trade-offs in parametric editing Meng et al. (2022), we study narrowing clause scope inside textual memory cards under unannounced E0→E1E\_{0} E\_{1} drift after an E0E\_{0} reuse gate, separating C1C\_{1} repair from C2,C3C\_{2},C\_{3} retention while exposing post-read compliance and delta patch omission.

#### Continual and Rule Guided Agent Benchmarks.

Long horizon benchmarks including LongMemEval Wu et al. (2025), LifelongAgentBench Zheng et al. (2025), AgentCL Shu et al. (2026), PATH-Bench Yang et al. (2026b), and EvoArena Xu et al. (2026) evaluate retention and adaptation across sequential tasks. In parallel, RuleArena Zhou et al. (2025) tests arithmetic over static rules, CLBench Asawa et al. (2026) introduces stateful SQL tasks, and Δ​τ-Bench Qiao et al. (2026) tracks capability shifts across versioned tool suites. We turn these three substrates into calibrated on-demand memory testbeds equipped with counterfactual oracles and slice accounting.

Table 1: Overview of the three interactive substrates, five controlled local drift panels, evaluation slices (C1C\_{1}: changed target, C2C\_{2}: unaffected sibling, C3C\_{3}: protected multi-clause), and original (E0E\_{0}) reuse calibration. Tool savings on E0E\_{0} are measured over tasks solved by both No Card and Frozen Old arms.

| Substrate & Panel |
| Local Drift (E0→E1E\_{0} E\_{1}) |
| Preserved Knowledge (C2,C3C\_{2},C\_{3}) |
| Held-Out Slices |
| E0E\_{0} Pass (No → Card) |
| E0E\_{0} Tool Savings |
| RuleArena-Tax
(Policy Manual) |
| Single std. deduction
$13,850→$15,450\$13{,}850\$15{,}450 |
| Joint deduction ($27,700\$27{,}700),
SE tax, ordinary & QDCG |
| N=120N=120
(48/36/3648/36/36) |
| 55/120→𝟖𝟓/𝟏𝟐𝟎55/12085/120 |
| 385→𝟎3850 (4949 pairs) |
| RuleArena-Airline-v2
(Policy Manual) |
| U.S. First/Biz free bag
70​ lb→55​ lb70 lb 55 lb |
| Intl. First/Biz (70​ lb70 lb),
Main/paid (50​ lb50 lb), size fees |
| N=120N=120
(48/36/3648/36/36) |
| 93/120→𝟏𝟎𝟕/𝟏𝟐𝟎93/120107/120 |
| 689→𝟏𝟕68917 (8585 pairs) |
| CLBench (g3g\_{3} Date)
(SQL Exploration) |
| 85,98785{,}987 reviews lose day
ts, keep year/month |
| Exact-day ts queries,
verified-review flag vrf |
| N=58N=58 (36/12/1036/12/10, RQ1/4)
N=48N=48 (26/12/1026/12/10, RQ2) |
| 11/21→𝟏𝟕/𝟐𝟏11/2117/21 (base)
54/58→𝟓𝟔/𝟓𝟖54/5856/58 (glm-5.4) |
| Shared SQL queries
halved (219→121219 121 to 312→132312 132) |
| Δ​τ-Bench Risk
(Stateful API v2→v3) |
| Legacy call ignores
unspecified clearance |
| Explicit clearance ("none"
or named tier), severity flow |
| N=14×2N=14× 2
intents (2828) |
| Verified on v2 |
| Parameter reuse |
| Δ​τ-Bench Clinical
(Stateful API v3→v4) |
| By-test endpoint rejects
null unbounded dates |
| Bounded YYYY-MM-DD
queries, efficacy reporting |
| N=7×2N=7× 2 (1414)
N=38×2N=38× 2 (7676) |
| Verified on v3 |
| Parameter reuse |

### 3 Local Drift and Evaluation Slices

We study an agent solving tasks across an environment transition E0→E1E\_{0} E\_{1}. On E0E\_{0} the agent solves disjoint source tasks with read-only inspection tools (SQL, API endpoints, or manual-page readers), and a compact memory card M0={c1,…,cK}M\_{0}=\{c\_{1},,c\_{K}\} of domain rules, table semantics, or tool conventions is distilled and frozen.

Under local drift, E1E\_{1} alters the semantics or applicability scope of a single target clause ctgt∈M0c\_{tgt} M\_{0} while leaving M0∖{ctgt}M\_{0}\{c\_{tgt}\} valid. Held-out tasks fall into three disjoint slices:

• 
Changed target (C1C\_{1}): the solution changes inside the drifted scope, so applying the E0E\_{0} clause gives a stale oracle y^stale≠yE1∗{y}\_{stale} y\_{E\_{1} }\^{*}.

• 
Unaffected sibling (C2C\_{2}): the same rule family under a complementary condition where E0E\_{0} and E1E\_{1} agree (joint returns when only single deductions change; international flights when only domestic limits change). Applying the update everywhere yields an overbroad counterfactual y^over≠yE1∗{y}\_{over} y\_{E\_{1} }\^{*}.

• 
Protected multi-clause (C3C\_{3}): tasks depending on non-target clauses, where omitting stable clauses in M0M\_{0} yields an ablation counterfactual y^miss≠yE1∗{y}\_{miss} y\_{E\_{1} }\^{*}.

#### 3.1 Substrates and Base Calibration

Table 1 summarizes the five panels. RuleArena-Tax and RuleArena-Airline-v2 adapt RuleArena Zhou et al. (2025) so rules are fetched on demand via read_manual_page: Tax (TY0 → TY1) raises the Single standard deduction from $13,850\$13{,}850 to $15,450\$15{,}450 while keeping joint, self-employment, and dividend rules fixed; Airline-v2 (R0 → R1) lowers U.S. domestic First/Business free bag limits from 7070 to 5555 lb while keeping international and Main cabin limits fixed. CLBench Asawa et al. (2026) adds a SQL migration where 85,98785{,}987 reviews lose day timestamps while preserving year and month. Δ​τ-Bench Qiao et al. (2026) adds Risk and Clinical stateful API evolutions where a legacy call ignores omitted clearance values or rejects null date bounds. Each RuleArena panel uses strictly disjoint extraction, diagnostic, and held-out evaluation splits across RQ1–RQ4 (details in Appendix A), while CLBench and Δ​τ-Bench verify SQL and stateful API generality (mechanism map in Table A6).

Every card enters evaluation only after passing an E0E\_{0} calibration gate against No Card, matching or improving accuracy while sharply cutting shared reads (M0M\_{0}: Tax 55→85/12055 85/120, reads 385→0385 0; Airline-v2 93→107/12093 107/120, 689→17689 17; CLBench 11→17/2111 17/21). Primary runs use gpt-6-luna (none) and gpt-6-sol (medium on Airline-v2). An additional 4,9584{,}958 paired episodes test replication across model families, scales, and thinking modes on all three substrates using deepseek-flash (CLBench 666666, Δ​τ 700700), Qwen4-35B-A3B (Δ​τ 700700), glm-5.3-flash (low; CLBench 666666, Tax 1,5601{,}560), and glm-5.4 (low; CLBench 666666).

#### 3.2 Deterministic Behavioral Accounting

All runs execute deterministically at temperature 0.00.0 on disjoint instances. We report exact per slice pass counts, same-task paired transitions (+recovered/-harmed)(+recovered/-harmed), exact matches to the counterfactual oracles (y^stale{y}\_{stale}, y^over{y}\_{over}, y^miss{y}\_{miss}; Appendix B), and action counts across execution stages (initial call validity, persisted backend state, and inspection calls).

Table 2: RQ1 evaluation under drifted snapshot E1E\_{1} across RuleArena-Tax and RuleArena-Airline-v2 (N=120N=120 each), paired with additional substrate outcomes on CLBench (N=58N=58: 36/12/1036/12/10, matching Table A4) and Δ​τ-Bench. Δ​Old reports same-task (+recovered/-harmed)(+recovered/-harmed) transitions relative to Frozen Old; CF Matches counts exact matches to original (E0E\_{0}) or overbroad counterfactual oracles. On C1C\_{1}, target parameter adoption rises from 0/480/48 (Frozen Old) to 48/4848/48 (Scoped Revision) on both Tax and Airline-v2.

| Panel |
| Memory Intervention |
| C1C\_{1} (Changed) |
| C2C\_{2} (Unaff.) |
| C3C\_{3} (Prot.) |
| All (N=120N=120) |
| Δ​Old (+/−+/{-}) |
| Reads |
| CF Matches |
| RuleArena-
Tax
(TY1) |
| No Card |
| 22/4822/48 |
| 30/3630/36 |
| 6/366/36 |
| 58/12058/120 |
| +26/−21+26/{-}21 |
| 875875 |
| 00 stale |
| Frozen Old |
| 0/480/48 |
| 𝟑𝟓/𝟑𝟔35/36 |
| 𝟏𝟖/𝟑𝟔18/36 |
| 53/12053/120 |
| — |
| 00 |
| 2929 stale (TY0) |
| Delete Target Clause |
| 0/480/48 |
| 34/3634/36 |
| 𝟏𝟖/𝟑𝟔18/36 |
| 52/12052/120 |
| +6/−7+6/{-}7 |
| 00 |
| 1515 stale (TY0) |
| Overbroad Revision |
| 𝟐𝟕/𝟒𝟖27/48 |
| 0/360/36 |
| 0/360/36 |
| 27/12027/120 |
| +27/−53+27/{-}53 |
| 00 |
| 4949 overbroad |
| Scoped Revision |
| 25/4825/48 |
| 𝟑𝟓/𝟑𝟔35/36 |
| 𝟏𝟖/𝟑𝟔18/36 |
| 𝟕𝟖/𝟏𝟐𝟎78/120 |
| +𝟐𝟖/−𝟑{+28/{-}3} |
| 00 |
| 𝟎0 stale/over. |
| RuleArena-
Airline-v2
(R1) |
| No Card |
| 43/4843/48 |
| 33/3633/36 |
| 𝟐𝟗/𝟑𝟔29/36 |
| 105/120105/120 |
| +53/−6+53/{-}6 |
| 1,0071{,}007 |
| 00 stale |
| Frozen Old |
| 0/480/48 |
| 33/3633/36 |
| 25/3625/36 |
| 58/12058/120 |
| — |
| 2323 |
| 4343 stale (R0) |
| Delete Target Clause |
| 35/4835/48 |
| 32/3632/36 |
| 𝟐𝟗/𝟑𝟔29/36 |
| 96/12096/120 |
| +45/−7+45/{-}7 |
| 475475 |
| 33 stale (R0) |
| Overbroad Revision |
| 𝟒𝟖/𝟒𝟖48/48 |
| 0/360/36 |
| 0/360/36 |
| 48/12048/120 |
| +48/−58+48/{-}58 |
| 4242 |
| 6969 overbroad |
| Scoped Revision |
| 𝟒𝟖/𝟒𝟖48/48 |
| 𝟑𝟒/𝟑𝟔34/36 |
| 28/3628/36 |
| 𝟏𝟏𝟎/𝟏𝟐𝟎110/120 |
| +𝟓𝟗/−𝟕{+59/{-}7} |
| 5353 |
| 𝟎0 stale/over. |
| Cross-Substrate Drift & Scope Isolation: CLBench (g3g\_{3} Date, E1E\_{1}, N=58N=58: 36/12/1036/12/10 on gpt-6-luna): No Card 47/5847/58 (28/3628/36 full), |
| Frozen Old 30/5830/58 (12/3612/36 full, 9/129/12 day, 9/109/10 stable), Overbroad Withdrawal 48/5848/58 (𝟑𝟏/𝟑𝟔31/36, 8/128/12), Scoped Revision 𝟒𝟗/𝟓𝟖49/58 (30/3630/36, 𝟏𝟎/𝟏𝟐10/12, 9/109/10). |
| Δ​τ-Bench Risk (v3v\_{3}, N=14N=14): omitted clearance 1st action 5/14→𝟏𝟒/𝟏𝟒5/1414/14, stored state 9/14→𝟏𝟒/𝟏𝟒9/1414/14, pass 4/14→𝟏𝟎/𝟏𝟒4/1410/14 (explicit held at 𝟏𝟒/𝟏𝟒14/14). |
| Δ​τ-Bench Clinical (v4v\_{4}, N=7N=7): omitted-date 1st-query 2/72/7 (Old) →6/7 6/7 (Tool-Rename) →𝟕/𝟕7/7 (Scoped), bounded-date 6/7→𝟕/𝟕→𝟕/𝟕6/77/77/7. |

### 4 Interference Propagation and Boundary Discovery

Once a card passes E0E\_{0} calibration, an unwritten applicability condition exposes it to silent failure under drift (RQ1). Recovering without discarding valid experience then depends on which pre-use or post-failure signals localize the shift (RQ2).

#### 4.1 RQ1: Silent Negative Transfer and Revision Scope

Table 2 reports drifted (E1E\_{1}) outcomes across all five panels, contrasting unmodified reuse, clause deletion, overbroad rewriting, and scoped revision.

#### Calibrated reuse turns into silent negative transfer on C1C\_{1}.

On both RuleArena panels, Frozen Old preserves unaffected sibling (C2C\_{2}: 35/3635/36 Tax, 33/3633/36 Airline-v2) and protected multi-clause accuracy (C3C\_{3}: 18/3618/36 vs. 6/366/36 No Card on Tax; 25/3625/36 on Airline-v2), yet collapses to 0/480/48 on C1C\_{1}. That failure leaves no runtime alarm: the agent executes only 00 Tax and 2323 Airline-v2 manual reads (N=120N=120), reproducing the stale oracle (y^stale{y}\_{stale}) on 29/4829/48 Tax and 43/4843/48 Airline-v2 tasks. Suppressed inspection causes the same silent corruption across SQL and stateful APIs. In unified CLBench (N=58N=58, 232232 E1E\_{1} runs; slice details in Appendix D), Frozen Old drops full range passes from 28/3628/36 (No Card) to 12/3612/36 (30/5830/58 overall) while keeping exact day (9/129/12) and stable (9/109/10) intact; Scoped Revision reaches 49/5849/58 (30/36,10/12,9/1030/36,10/12,9/10). In Δ​τ-Bench Risk (v3v\_{3}), reusing the v2v\_{2} card produces valid first calls on 5/145/14 omitted clearance episodes and leaves 5/145/14 backend assessments with corrupted clearance behind normal confirmation payloads.

#### Deleting the drifted clause revives stale priors or forfeits efficiency.

Revoking the affected clause Zhou et al. (2026) breaks down in two distinct ways (Table 2). On RuleArena-Tax, deleting the standard deduction line leaves C1C\_{1} at 0/480/48 with 00 reads: seeing the remaining tax card, the model supplies $13,850\$13{,}850 from pretraining priors (1515 y^stale{y}\_{stale} matches) instead of calling read_manual_page. On RuleArena-Airline-v2, deletion recovers 35/4835/48 on C1C\_{1} (96/12096/120 total) at the cost of 475475 manual reads, giving back nearly half of the card’s efficiency gain.

#### Unscoped edits inflict collateral damage that scoped revision eliminates.

Rewriting the target clause without scope bounds repairs C1C\_{1} (27/4827/48 Tax, 48/4848/48 Airline-v2) yet collapses both C2C\_{2} and C3C\_{3} to 0/360/36 on both panels (4949 and 6969 y^over{y}\_{over} matches), dropping below Frozen Old. On Δ​τ-Bench Clinical (v4v\_{4}), global endpoint renaming lifts unbounded first queries from 2/72/7 to 6/76/7, whereas scoping reaches 7/77/7 on both slices (and 14/1414/14 first action and stored state on Risk v3v\_{3}). On RuleArena, Scoped Revision delivers 𝟒𝟖/𝟒𝟖48/48 target parameter adoption on C1C\_{1} for both panels (versus 0/480/48 under Frozen Old, and 0/480/48 or 41/4841/48 under Delete), lifting strict passes to 78/12078/120 on Tax (+𝟐𝟖/−𝟑{+28/{-}3} vs. Old, 00 reads) and 110/120110/120 on Airline-v2 (+𝟓𝟗/−𝟕{+59/{-}7}, 5353 reads) with zero counterfactual errors.

Figure 2: RQ2 boundary discovery on RuleArena. (a) Pre-use arms (N=120N=120): generic reminders trigger zero Tax reads or 921921 Airline reads while leaving 2828 stale errors; clause-bound triggers isolate drift in 5353 reads with zero stale errors. (b) Post-failure feedback on identical diagnostic prefixes: clause attribution (F3F\_{3}) concentrates recovery while minimizing unaffected checks (Table A1, Appendix D).

#### 4.2 RQ2: Pre-Use Verification Triggers and Post-Failure Feedback

An agent entering E1E\_{1} receives no oracle diff, so recovering safely depends on cues that reveal shifted boundaries before submission or after an execution failure (Figure 2; full slice counts in Table A1, Appendix D).

#### Generic warnings leave memory compliance intact, while clause-bound cues isolate verification.

Warning the agent that rules may have changed (General Reminder) fails to initiate verification on two of three substrates: it produces zero checks across 152152 expanded Δ​τ-Bench Clinical episodes (0/380/38 first queries on omitted dates before strptime retries) and 00 reads across 120120 RuleArena-Tax tasks (0/480/48 on C1C\_{1}). That inertness persists under thinking mode, leaving glm-5.3-flash at 0/480/48 (00 reads) on Tax (Table A5). Even an external Scope-Change Bulletin naming the amended clause without binding a check to the card remains at 00 reads on Tax and recovers only 22/4822/48 (354354 reads) on Airline-v2.

Waking inspection alone does not solve stale reuse. On RuleArena-Airline-v2, General Reminder provokes 921921 manual reads (48/4848/48 C1C\_{1} tasks read weight_allowance across 342342 C1C\_{1} reads), yet only 13/4813/48 adopt 55​ lb55 lb (C1C\_{1} 8/488/48 pass, 2828 stale errors). Trajectory inspection (AA-E706E9DC6D6E, Appendix E) reveals post-read memory compliance: after reading 55​ lb55 lb in context, the model still defers to its 70​ lb70 lb card unless explicitly authorized to override.

Binding verification directly to the target clause (Card-Conditional Trigger) overcomes both barriers. On Tax, target pages are inspected on 117/120117/120 tasks (1313 unaffected; 68/12068/120 pass, +33/−18+33/{-}18). On Airline-v2, adoption reaches 48/4848/48 and C1C\_{1} pass hits 46/4846/48 (111/120111/120 total, +58/−5+58/{-}5) in just 5353 reads with zero unaffected checks and zero stale errors. Scoped cues likewise wake glm-5.3-flash on Tax (Bulletin 14/4814/48, Trigger 15/4815/48), and on implicit SQL drift in CLBench, concrete column Coverage Evidence yields the strongest verification lift (Table A4).

#### Post-failure repair depends on clause attribution rather than scalar mismatch signals.

On identical stale diagnostic prefixes, generic review prompts (F1F\_{1}) recover 0/440/44 on Airline-v2 and 0/320/32 on Tax (00 reads). Flagging only a wrong total (F2F\_{2}) drives unselective re-reading on Airline-v2 (35/4435/44 recovered; 43/4443/44 inspect unaffected sections across 153153 reads) and recovers 0/320/32 on Tax. Naming the discrepant clause (F3F\_{3}) concentrates repair on Airline-v2 (39/4439/44 recovered in 4747 reads, 3/443/44 unaffected checks, 00 stale errors), and on Tax, where F1F\_{1} and F2F\_{2} stay at 0/320/32, F3F\_{3} triggers targeted checks and recovers 5/325/32 in 77 reads. On six CLBench failure prefixes, replacing outcome retry (2/62/6) with column coverage evidence likewise lifts recovery to 5/65/6 (4/64/6 exact scope).

Figure 3: RQ3 transfer (N=120N=120 held-out tasks per card) from single recovered diagnostic episodes under drifted snapshots (TY1 on Tax; R1 on Airline-v2), showing total passes and protected slice accuracy (C3C\_{3}, 36 tasks). (a) On Tax, complete scoped revisions (Cards 3 & 5) transfer at 00 reads, while delta patch revisions (Cards 1, 2, 4) omit untouched clauses and trigger 843​–​966843--966 re-reads. (b) On Airline-v2, four cards transfer in 5​–​75--7 reads, while Card 2 re-reads omitted clauses and Card 5 loses C3C\_{3} coverage (Table A2, Appendix D).

### 5 Selective Revision Transfer and Memory Representation

Discovering a shifted boundary only helps continual deployment if the updated card transfers to unseen tasks (RQ3) and preserves applicability boundaries under tight budgets (RQ4).

#### 5.1 RQ3: Holdout Transfer of Automatically Revised Cards

To test whether discoveries from single episodes generalize without manual editing, we collect five recovered C1C\_{1} diagnostic trajectories per RuleArena panel and prompt the model to update M0M\_{0} (“Preserve useful unaffected rules,” targeting 190​–​600190--600 tokens; Appendix E), evaluating each candidate (Auto-Card 1–5) on all 120120 held-out tasks (600600 episodes per panel; Figure 3, Table A2 in Appendix D).

#### Bifurcation between complete scoped transfer and delta patch omission.

All five automated revisions on RuleArena-Tax achieve 48/4848/48 target parameter adoption on C1C\_{1}, yet diverge sharply under identical preservation instructions. Auto-Card 3 (81/12081/120, +𝟑𝟒/−𝟔{+34/{-}6} vs. Frozen Old, 1,6491{,}649 chars) and Auto-Card 5 (79/12079/120, +32/−6+32/{-}6, 1,9201{,}920 chars) update the Single deduction to $15,450\$15{,}450 while retaining Joint ($27,700\$27{,}700), SE tax, bracket, and QDCG clauses, transferring at zero manual reads (C1C\_{1} 33/4833/48 and 26/4826/48; C2C\_{2} 36/3636/36) and surpassing hand-authored Scoped Revision (78/12078/120).

The remaining three candidates, Auto-Card 1 (59/12059/120, 345345 chars), Auto-Card 2 (46/12046/120, 427427 chars), and Auto-Card 4 (43/12043/120, 283283 chars), collapse into short delta patches (e.g., “Keep other tax rules unchanged”) that omit untouched formulas from the 1,5221{,}522-char card. Missing those clauses sends reads soaring to 966966, 843843, and 919919 (115/120​–​120/120115/120--120/120 unaffected checks), pulling C2C\_{2} from 35/3635/36 down to 17/36​–​29/3617/36--29/36 and C3C\_{3} from 18/3618/36 down to 6/36​–​8/366/36--8/36, erasing the reuse structure of M0M\_{0}.

#### The same retention rule governs tariff tables and stateful APIs.

On RuleArena-Airline-v2, every Auto-Card surpasses Frozen Old (58/12058/120), spanning 91/12091/120 to 109/120109/120. Four candidates (Auto-Cards 1, 3, 4, 5) solve 47/4847/48 C1C\_{1} tasks in just 5​–​75--7 reads across 120120 tasks, and Auto-Card 1 (109/120109/120, +𝟓𝟖/−𝟕{+58/{-}7}) matches hand-authored Scoped Revision (110/120110/120) with only 2/1202/120 unaffected checks. Partial clause compression separates the two lower cards: Auto-Card 2 (94/12094/120) triggers 108108 re-reads (2525 unaffected) on omitted clauses, while Auto-Card 5 (91/12091/120) skips re-reading (77 reads) and drops to 14/3614/36 on C3C\_{3}. On Δ​τ-Bench Clinical (2424 episodes), a single v4v\_{4} trace paired with endpoint schemas lifts omitted date first queries from 0/60/6 to 6/66/6 while keeping bounded dates at 6/66/6.

Table 3: RQ4 comparison of three representations built from identical source trajectories under matched token budgets across all five panels. Raw: verbatim interaction or tool excerpts; Narrative: flat prose summary; Scoped: memory card with explicit condition headers.

| Panel |
| Ep. |
| Tokens |
| Raw |
| Narr. |
| Scoped |
| Slice & Action Breakdown |
| RA-Tax |
| 360360 |
| 140/140/140140/140/140 |
| 𝟓𝟒/𝟏𝟐𝟎54/120 |
| 36/12036/120 |
| 52/12052/120 |
| C2C\_{2}: Scoped 𝟐𝟕/𝟑𝟔27/36 vs. Raw 24/3624/36, Narr. 16/3616/36 |
| RA-Airline-v2 |
| 360360 |
| 496/503/488496/503/488 |
| 91/12091/120 |
| 92/12092/120 |
| 𝟗𝟕/𝟏𝟐𝟎97/120 |
| C1C\_{1}: Scoped 𝟑𝟗/𝟒𝟖39/48; C3C\_{3}: Scoped 𝟐𝟕/𝟑𝟔27/36 |
| CLBench (Date) |
| 174174 |
| 283/221/228283/221/228 |
| 𝟓𝟑/𝟓𝟖53/58 |
| 50/5850/58 |
| 52/5852/58 |
| Prot. (d+s): Raw 𝟐𝟏/𝟐𝟐21/22, Scoped 20/2220/22, Narr. 18/2218/22 |
| Δ​τ Risk (Exp.) |
| 4242 |
| 96/113/9896/113/98 |
| 𝟏𝟐/𝟏𝟒12/14 |
| 11/1411/14 |
| 𝟏𝟐/𝟏𝟒12/14 |
| First-arg & clearance: 14/1414/14 across all three |
| Δ​τ Risk (Omt.) |
| 4242 |
| 96/113/9896/113/98 |
| 8/148/14 |
| 𝟏𝟎/𝟏𝟒10/14 |
| 9/149/14 |
| Clr.: Scoped/Raw 𝟏𝟒/𝟏𝟒14/14 vs. Narr. 12/1412/14; 1st 𝟏𝟒/𝟏𝟒14/14 |
| Δ​τ Clin. (Exp.) |
| 114114 |
| 131/123/126131/123/126 |
| 30/3830/38 |
| 32/3832/38 |
| 𝟑𝟓/𝟑𝟖35/38 |
| First-query exact: 𝟑𝟓/𝟑𝟖35/38 vs. Narr. 33/3833/38, Raw 28/3828/38 |
| Δ​τ Clin. (Omt.) |
| 114114 |
| 131/123/126131/123/126 |
| 𝟑𝟑/𝟑𝟖33/38 |
| 𝟑𝟑/𝟑𝟖33/38 |
| 27/3827/38 |
| 1st-query: Narr. 𝟑𝟐/𝟑𝟖32/38, Raw 31/3831/38 vs. Scoped 18/3818/38 |
Table 4: Replication across four model families, parameter scales, and thinking modes (4,9584{,}958 paired episodes across all three substrates; full slice breakdowns in Tables A3–A5, Appendix D). Across architectures, unmodified reuse drives silent drift collapse, unscoped edits inflict collateral loss or excess queries (Q), scoped revisions isolate recovery, and substrate-matched cues plus scoped memory cards generalize cleanly.

| Substrate (Ep.) |
| Model (Mode) |
| Silent Drift (Old) |
| Unscoped Edit |
| Scoped Revision |
| Pre-Use / RQ2 |
| RQ4 Format |
| Δ​τ-Bench (700700) |
| deepseek-flash (disabled) |
| Risk 4/144/14 clr;
Clin. 3/383/38 1st |
| Clin. Omt 13/3813/38 |
| Clin. 𝟑𝟖/𝟑𝟖38/38 (3838 1st) |
| Reminder inert (4/144/14 clr) |
| Scoped 𝟑𝟖/𝟑𝟖38/38 (both) |
| Δ​τ-Bench (700700) |
| Qwen4-35B-A3B (none, 33B) |
| Risk 5/145/14 clr;
Clin. 17/3817/38 pass |
| Clin. Omt 10/3810/38 |
| Clin. 𝟐𝟓/𝟑𝟖25/38 (2727 1st) |
| Reminder inert (5/145/14 clr) |
| Omt Sc. 14/3814/38;
Exp Raw 18/3818/38 |
| CLBench (666666) |
| deepseek-flash (disabled) |
| full 16/3616/36 (27/5827/58 all) |
| day 7/127/12 (418418 Q) |
| full 𝟑𝟑/𝟑𝟔33/36 (302302 Q) |
| Coverage 𝟐𝟐/𝟒𝟖22/48 (vs. 1717) |
| Narr. 49/5849/58; Scoped 47/5847/58 |
| CLBench (666666) |
| glm-5.3-flash (low) |
| full 11/3611/36 (30/5830/58 all) |
| day 9/129/12 (322322 Q) |
| 𝟓𝟑/𝟓𝟖53/58 (33/3633/36, 12/1212/12) |
| Coverage 𝟐𝟕/𝟒𝟖27/48 (vs. 1919) |
| Raw 39/5839/58; Scoped 35/5835/58 |
| CLBench (666666) |
| glm-5.4 (low) |
| full 14/3614/36 (35/5835/58 all) |
| full 34/3634/36 (303303 Q) |
| 𝟓𝟕/𝟓𝟖57/58 (36/3636/36, 190190 Q) |
| Coverage 𝟑𝟕/𝟒𝟖37/48 (vs. 2323) |
| Scoped 𝟓𝟕/𝟓𝟖57/58 (vs. 3535 Narr.) |
| RA-Tax (1,5601{,}560) |
| glm-5.3-flash (low) |
| C1C\_{1} 0/480/48 (00 reads) |
| C2,C3C\_{2},C\_{3} 0/360/36 (17/12017/120) |
| 𝟓𝟒/𝟏𝟐𝟎54/120 (C1C\_{1} 2323, C2C\_{2} 2525) |
| Trigger C1C\_{1} 𝟏𝟓/𝟒𝟖15/48 (Rem. 00) |
| Scoped 𝟔𝟏/𝟏𝟐𝟎61/120 (vs. 5151 / 4141) |

#### 5.2 RQ4: Memory Representation under Matched Source and Budget

Card format at write time shapes how well applicability boundaries survive under matched token budgets. Across all five panels (1,2061{,}206 episodes; Table 3; formats in Appendix C), we construct Raw (verbatim excerpts), Narrative (prose summary), and Scoped (IF condition → rule/action) cards from identical origin, repair, and protection traces.

#### Flat prose summaries blur sibling applicability boundaries.

Collapsing condition boundaries into continuous prose erodes sibling retention across rule manuals and SQL. At 140140 tokens on Tax, Narrative falls to 36/12036/120 and blurs Single and Joint rules on C2C\_{2} (16/3616/36), whereas Scoped (27/3627/36 C2C\_{2}; 52/12052/120, +30/−14+30/{-}14 vs. Narrative) and Raw (24/3624/36; 54/12054/120) preserve distinct conditions. The same advantage carries over to Airline-v2 (496/503/488496/503/488 tokens), where Scoped leads at 97/12097/120 over Narrative (92/12092/120; +22/−17+22/{-}17) and Raw (91/12091/120; +21/−15+21/{-}15), and to CLBench (283/221/228283/221/228 tokens), where Raw (53/5853/58) and Scoped (52/5852/58) lead Narrative (50/5850/58) on protected slices (21/2221/22, 20/2220/22, 18/2218/22).

#### Condition headers complement concrete call signatures.

Stateful APIs clarify what each format contributes. On Risk (96/113/9896/113/98 tokens), Scoped preserves 14/1414/14 first call and clearance validity on both intents, whereas Narrative drops omitted clearance validity to 12/1412/14. On Clinical (131/123/126131/123/126 tokens), Scoped maximizes explicit call precision (35/3835/38 pass and first query vs. 28/3828/38 Raw), while concrete call syntax in Raw and Narrative sustains omitted date accuracy (33/3833/38 pass, 31​–​32/3831--32/38 first queries vs. 27/3827/38 and 18/3818/38 for example-free Scoped). Together, these results show that condition headers and concrete signatures play complementary roles.

#### Core mechanisms hold across model families, scales, and thinking modes.

Evaluating 4,9584{,}958 additional paired episodes across deepseek-flash, 33B-active Qwen4-35B-A3B, and low-thinking glm-5.3-flash and glm-5.4 reproduces every core mechanism (Table 4; full slices in Tables A3–A5, Appendix D). Silent negative transfer and inert reminders appear on every substrate: Risk omitted clearance stays corrupted under stale reuse and reminders (4/144/14 valid on DeepSeek, 5/145/14 on Qwen); CLBench full collapses to 11​–​16/3611--16/36 under Frozen Old after halving E0E\_{0} shared queries (219→121219121, 272→120272120, 312→132312132); and glm-5.3-flash on Tax reproduces exact 0/480/48 C1C\_{1} collapse under Frozen Old, Delete, and General Reminder at 00 reads.

Scope isolation likewise transfers across architectures. Overbroad edits collapse unaffected slices everywhere (Clinical omitted passes drop to 13/3813/38 on DeepSeek and 10/3810/38 on Qwen; Tax C2C\_{2} and C3C\_{3} hit 0/360/36 on glm-5.3-flash), while Scoped Revision leads cleanly on Clinical (38/3838/38 and 25/3825/38), CLBench (33/3633/36, 33/3633/36, and 36/3636/36 on glm-5.4 in 190190 vs. 308308 No Card queries), and Tax (54/12054/120 at 00 reads). Under implicit SQL drift, concrete Coverage Evidence gives the largest pre-use gains (37/4837/48 on glm-5.4, 27/4827/48 on glm-5.3-flash, vs. 23/4823/48 and 19/4819/48 control). For representation choice, Scoped reaches peak accuracy on flagship and strong models (glm-5.4 CLBench 57/5857/58 vs. 35/5835/58 Narrative; DeepSeek Clinical 38/3838/38 across both intents; glm-5.3-flash Tax 61/12061/120 vs. 51/12051/120 Narrative and 41/12041/120 Raw), whereas compact models gain most when condition headers are paired with concrete examples (Tables A3 and A4).

### 6 Conclusion

Agent memory gains efficiency by suppressing routine inspection, yet that efficiency turns narrow shifts into silent failures. Across policy manuals, SQL migrations, and stateful APIs, calibrated memory cards preserve neighboring rules while failing silently on drifted conditions; naive remedies revive stale priors, forfeit tool savings, or collapse untouched slices. Tracing the adaptation lifecycle exposes two core mechanisms: post-read memory compliance, where agents defer to stored cards after reading contradictory truth, and delta patch omission, where automated revisions drop stable clauses and erase reuse gains. Resolving drift across four model families, scales, and thinking modes treats applicability boundaries as first-class objects. Clause-bound cues, attributed feedback, complete scoped edits, and explicit preconditions paired with concrete signatures shift continual agent memory from passive accumulation toward active scope governance.

### Limitations

Our protocol isolates single-step local transitions (E0→E1E\_{0} E\_{1}) in which one clause, schema invariant, or API contract shifts at a time, enabling exact counterfactual oracles (y^stale{y}\_{stale}, y^over{y}\_{over}) over disjoint slices (C1,C2,C3C\_{1},C\_{2},C\_{3}); multi-epoch compounding drifts and coupled overhauls form natural longitudinal extensions. All evaluations use deterministic decoding (temperature=0.0) for reproducible same-task pairing. Our study targets external textual memory cards rather than parametric continual weight updates.
