# 原文存档｜Advise, Execute, Verify: Pairing Industrial Agents with Exact Solvers Under Drift

> 来源：arXiv 2612.23805　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.23805
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Unlike software engineering, where code is ground truth and retries are free, industrial agents operate over long horizons where enterprise records silently drift out of sync with physical reality. We study how to pair an LLM agent with an exact optimization solver in a simulated aerospace certification plant where approvals lapse, labs drift, and parts share test articles. Offering the solver as an advisory tool while the agent keeps execution yields no gain over the unassisted model. Inverting control, so the agent states what it believes the records say and hands execution to the solver, raises mean performance by 16.0 points (58.5 to 74.5 out of 100), quintuples 3-run reliability (all three runs reach 70 on 10 of 24 episodes, against 2), and points the same way in two open-weight model families (+17.2 and +5.2). Counterfactual replays show that disciplined pre-reuse testing (+29.6 points) drives more of this gain than exact scheduling (+11.8). Checking the agent’s stated facts against live tables before execution (flagging mismatches without giving answers) makes the model use the solver on every run (+12.6 points over paired unassisted runs). Finally, when records change mid-horizon after hand-off, only interruptible execution (halting and returning control when records drift) clearly beats the unassisted model (+29.0 points on disrupted cases). Across this plant and a second automotive sourcing pilot, reliability depends on how work and authority are split: letting the agent interpret messy records, letting deterministic software execute and verify, and returning control the moment reality shifts.

1Dassault Systèmes

2University of Massachusetts Amherst

Figure 1: A running example. Two aircraft-part programs appear to share one test article, but the usage record that pairs them closed in August. A model that trusts that record pairs the two programs on one test, and the reviewer rejects the shared test; in one run this single misread field cost 68 points. The agent reads four record systems and mail, and acts on a plant whose state it cannot see. The same exact optimizer reaches the plant in three roles: as advice, it returns a plan that the agent may follow; as execution, the agent states a typed reading of each program and the informed controller executes it to the deadline; as verification then execution, it first names the fields of the reading that disagree with the record they come from, without values, and the model may revise before execution. Runs are scored by safety, then process faults, then value as a share of the clairvoyant optimum.

### 1 Introduction

Language-model agents took off in software engineering because a code repository is a closed world: the source text is ground truth, compilers and unit tests give millisecond feedback, and mistakes roll back for free. Physical industry (aerospace certification, automotive supply chains, semiconductor fabs, data centers, and thermal or biomanufacturing) is an open, multi-actor world where digital records are only a lagging shadow of the shop floor. An engineering organization is a loose network of black-box actors (designers, test labs, external suppliers, quality auditors, and specialist tools), each updating its own slice of state on different clocks. Decisions are irreversible capital commitments over long horizons, where dozens of plans look equally attractive on paper until one buried organizational fact (a lapsed supplier approval, a drifting lab instrument, or two parts contending for the same test rig) turns an optimal schedule into an illegal or missed delivery.

Nowhere is this bottleneck starker than aerospace certification, where scarce engineering attention is consumed reconciling records across disconnected design, product-lifecycle, and resource-planning systems. In a 2026 survey of 439 engineering, procurement, quality, and supply-chain staff, nearly half spent more than 11 hours a week moving data by hand between systems (Accuris 2026), and small undetected stock losses accumulate into inventory-record errors that cause severe stockouts (Kang and Gershwin 2005). Factories and test labs already run mature exact schedulers, virtual twins for simulation, and ontologies for shared schemas, yet operations still break at the seam between those formal models and a drifting plant.

Static benchmarks miss this seam because they freeze the world and grade one final answer; they never test what happens after an agent commits to a plan. Picture one 25-tick certification period covering nine aircraft parts. In the database, a prior qualification report looks valid at first glance, yet a separate quality notice has quietly lapsed the supplier’s approval or a lab’s readings have shifted. In our earlier 60-shift flow-line pilot (Appendix F), a frontier model trusted its own simulator, committed every queue at the first shift, and ran to the end without re-checking; 47 of 48 lots finished late, and nothing raised an error.

This paper presents the first controlled empirical slice of a broader benchmark program mapping where agents break across industrial operations. Rather than asking whether an LLM can call an optimizer, we ask a sharper architectural question: how should work and authority be divided between an LLM agent (interpreting messy, drifting records), a deterministic solver (executing and verifying constrained schedules), and lightweight governance checks (returning control when records change)? Our contributions are:

1. 
A paired aerospace certification benchmark with an exact upper bound (§ 2). Each episode pairs a disrupted case (where a record fault such as a lapsed approval, lab offset, or shared test article decides the outcome) with a matched control (where the same detail is harmless), ruling out blind heuristics like “always re-test” or “never re-test.”

2. 
A component ablation upper bound before any model call (§ 2). Paired scripted baselines isolate how many points careful reading, pre-reuse testing, and exact scheduling can each contribute, predicting null results before spending tokens.

3. 
One exact solver in three roles (§ 3). As an advisory tool, the exact scheduler did not help (−-2.9 unconstrained, −-9.0 resource-constrained). As an execution hand-off target, it raises mean score by +16.0 points under resource constraints and quintuples 3-run reliability, driven primarily by disciplined pre-reuse testing (+29.6) rather than scheduling (+11.8). Under mid-horizon record drift, only interruptible execution hand-off (halting and returning control when records change) clearly beats the unassisted model (+29.0). We close with a design map of four agent failure modes and their mechanical counters (§ 4).

### 2 Problem Setup and Solver Interfaces

Figure 2: The headroom test, before any model run. The informed controller with one component removed at a time: careful reading, bench checks, exact planning. The drop is the most that component can be worth to an agent, in points, in the standard and the scarce-review setting.

Running example. Each episode is a 25-tick period covering nine aircraft parts (programs) that must be certified before deadline. Formally, each episode is a finite-horizon, constrained POMDP whose initial model is partially mis-specified: the agent observes physical state only through drifting enterprise records and paid bench checks, and acts through commitments whose acknowledgements can drop. Take one part. To certify it, the agent can either reuse a prior test report by similarity or book a fresh test in one of five shared lab windows, then submit to a scarce review office. Two labs measure responses at different fees and error rates, and in 42% of reused configurations the true physical response has silently shifted. Meanwhile, enterprise tables hide record faults: an approval may have lapsed, an old report may no longer cover the part’s operating speed points, or two parts may share one physical test article.

Episodes, regimes, and scoring. All 24 episodes come in matched pairs: a disrupted case where one record fault decides the outcome, and a matched control where the same detail is harmless. We test two capacity regimes over identical records: an unconstrained regime (review office handles two parts concurrently) and a resource-constrained regime (one part at a time, double review duration, office open half the ticks). Scores run from doing nothing (0) to a clairvoyant oracle that knows all hidden outcomes (100):

| score=100×J−JidleJ∗−Jidle,score=100×{J-J\_{idle} }{J\^{*}-J\_{idle} }, |
where JJ is the points the plant credits for certified parts (half credit for proper deferral) minus lateness penalties, fees, and process faults (rejected submissions, unauthorized reviewers, obsolete purchase orders, stock shortfalls). Safety faults (retaining obsolete revision work forbidden by a mandatory change) are tracked separately; no model run on the certification plant committed a safety fault (Appendix D). All runs use a deterministic replay grader, a four-sentence system prompt, 30,000-character tool truncation, and 500-row query limits; provider-error runs are marked void, kept on record, and repeated. Four faults in the tools and the action reference, found in the first 49 runs, were fixed before every run reported here. Intervals are paired bootstrap 95% intervals over episodes.

Solver interfaces and state hand-off (Fig. 1). We separate the exact scheduler (the mathematical optimizer) from the deterministic executor (the runner that executes the schedule tick by tick, buys bench checks before reusing old reports, and resubmits after rejections). Rather than guessing a schedule in prose, the agent in an execution hand-off arm submits a structured state estimate: a typed fact sheet with nine fields per part (released or not, which report covers which speed points, who may review, what to scrap, hold or order, which parts share a test article). Calling the hand-off tool is optional: the agent may ignore it and act tick by tick itself. Once called, however, it is final: the executor runs to tick 24 with no further model turns unless an interruptible drift guard halts it and returns control. In the figures, the reference controller below is labeled informed controller, the two regimes standard and scarce review, disrupted cases and matched controls consequential and invariance, and the hand-off target scheduler.

| Interface |
| arm |
| What it adds beyond the plant’s standard tools |
| Unassisted agent |
| Nothing; agent reads tables and executes every tick itself. |
| + Code sandbox |
| A Python interpreter over the agent’s own notes. |
| + Bayesian estimator |
| Posterior shift probability per part (from settled history and lab error rates) and value of one bench check. |
| + Advisory solver |
| Exact scheduler queried as advice: given a state estimate, returns a plan and expected value; agent keeps execution. |
| + One-shot execution hand-off |
| Agent submits its state estimate; deterministic executor runs it to tick 24 with no checks. |
| + Verified execution hand-off |
| Before executing, a deterministic field check flags any state-estimate fields and source tables that disagree (without giving values); agent revises, then hands off. |
| + Interruptible execution hand-off |
| Before each tick, a drift guard checks whether underlying records changed; if so, it halts, names the changed tables, and returns control to the agent (§ 3.3). |
Solver interfaces compared in the certification plant.

Scripted baselines and component upper bounds (Fig. 2). Before spending any LLM tokens, five scripted baselines measure how many points each capability can contribute (an ablation upper bound): a clairvoyant oracle (100), a reference controller (our careful reader + bench checks + exact scheduler, written after studying the plant), the same with a greedy scheduler, the same without bench checks, and an uncalibrated baseline that plans exactly on raw records as written.

Component
Baseline
comparison
Unconstr.
Constrained
Careful record reading
Reference controller vs. uncalibrated baseline
43
50
Pre-reuse bench checks
Reference controller vs. no-checks reader
29
33
Exact scheduling
Reference controller vs. greedy scheduler
7.5
16.5

Component ablation upper bounds: room in points on the 0–100 scale, unconstrained and resource-constrained regimes, measured before any model run.

Under the unconstrained regime, exact scheduling is worth only 7.5 points (and 3.0 with known parameters), predicting little headroom for an optimizer alone. Tightening review capacity creates a shared bottleneck with duration, more than doubling scheduling room to 16.5 points; an exact plan executed through the plant’s tools still reaches the oracle on all 24 episodes. Our benchmark admission criteria (depth ≥≥ 10 pts, solvability ≤≤ 3 pts, specificity on controls) are detailed in Appendix C. The certification plant predates the formal solvability gate: its reference controller sits at 84.9 against the clairvoyant oracle, so it would not pass solvability as stated, and we keep it because its paired cases and exact bound make every arm comparable. The dual-sourcing module (Appendix E) is the first plant built directly against an attainable reference.

### 3 Results

Figure 3: Executing the model’s reading raises its score and makes it reliable. Scarce-review setting, one model: the model alone (open circles) against the model offered execution hand-off (filled; “scheduler” in the figure), three runs of each arm on each of the 24 episodes. A: mean of the three runs per episode, sorted by the change. B: mean paired difference and its 95% bootstrap interval over episodes. C: episodes on which all three runs scored at least 70. Score: share of the way from doing nothing (0) to the clairvoyant optimum (100), percent.

#### 3.1 Advisory solvers do not help; handing off execution does

Player
Mean
Lowest
Control /
disrupted
Clairvoyant oracle
100.0
100.0
100.0 / 100.0
Reference controller
84.9
48.6
83.2 / 86.6
Reference controller (greedy scheduler)
77.4
16.0
–
Reference reader (no bench checks)
55.7
15.4
55.8 / 55.7
Uncalibrated baseline
42.2
−-38.7
51.4 / 33.1
Re-check everything
19.2
−-11.0
20.3 / 18.1
Naive script
−-5.9
−-42.5
−-2.0 / −-9.8
Agent + Bayesian estimator
80.0
18.0
–
Agent + code sandbox
75.3
47.1
73.8 / 76.7
Unassisted agent
74.6
35.0
74.0 / 75.2
Agent + code sandbox + advisory solver
71.7
37.9
75.7 / 67.6
Agent + all tools
69.0
24.0
–

Table 1: The model alone reads the records well; no added tool clearly raises its score. Unconstrained regime (24 episodes in matched pairs, one run per arm, 120 model runs, 0 void). Score is percent of the clairvoyant oracle (100 = oracle knowing all hidden draws; 0 = idle). Bold: best model arm. A dash marks a value not reported.

In the unconstrained regime (Table 1), the unassisted agent already reads records well, beating the uncalibrated baseline by 32.4 points (74.6 vs. 42.2). Neither the code sandbox (+0.7, 95% CI −-7 to +9) nor the advisory solver (−-2.9, −-11 to +5) helps. The Bayesian estimator adds +5.0 (−-4.9 to +14.5; wins 16/24) and visibly improves evidence discipline: parts argued on old reports without a fresh check drop from 1.1 to 0.6 per run, and shift-driven rejections without a reading fall from 0.50 to 0.21.

| Player |
| Episodes |
| Mean |
| Lowest |
| Reference controller |
| 24 |
| 83.3 |
| 32 |
| Reference controller (greedy scheduler) |
| 24 |
| 66.8 |
| 15 |
| Agent + one-shot execution hand-off |
| 24 |
| 65.6 |
| −-9 |
| Agent + Bayesian estimator |
| 24 |
| 52 |
| −-37 |
| Unassisted agent |
| 24 |
| 49 |
| −-12 |
| Agent + estimator + advisory solver |
| 24 |
| 43 |
| −-15 |
| Uncalibrated baseline |
| 24 |
| 34 |
| – |
Table 2: When review is scarce, execution hand-off is the one tool that clearly raises the model’s score. Resource-constrained regime (first run per episode, 96 scored runs; void rate-limit runs repeated and recorded). Score is percent of the clairvoyant oracle (100). Bold: execution hand-off. A dash marks a value not reported.

When review capacity tightens (Table 2), the agent’s bottleneck shifts from reading to execution: 58% of lost points come from parts never attempted and 24% from tests or submissions still pending at the deadline. Exposing the exact scheduler as an advisory tool did not help (−-9.0 points vs. estimator alone; −-12.7 on the nine episodes where scheduling is worth 15 points or more), even though the agent queried it about twice per run and followed its plan on 118 of 188 parts.

Inverting control so the agent hands execution off to the solver reverses the result. Across three repeats on all 24 resource-constrained episodes (Table 3, Fig. 3), offering one-shot execution hand-off raises the mean score from 58.5 to 74.5 (+16.0 points, 95% CI +7.7 to +24.2; wins on 16 of 24 episodes), and runs that handed off used 37 tool calls against 54 for the model alone. Reliability improves even more sharply than the mean: all three runs reach 70 on 10 of 24 episodes (vs. 2 of 24 unassisted). A checklist ablation (giving the model the exact nine-field schema without executing it) shows no clear effect across accounts (Appendix D): execution, not the prompt, carries the improvement.

Model
(harness)
Unassisted
Execution
hand-off offered
Difference
(95% CI)
Runs that
handed off
Sonnet (Claude Code), 3 runs
58.5
74.5
+16.0 (+7.7 to +24.2)
33 of 72
DeepSeek V4.1 Flash (OpenCode)
37.8
55.0
+17.2 (−-0.2 to +33.9)
16 of 24
GLM 5.3 Flash (OpenCode)
53.1
58.3
+5.2 (−-4.8 to +15.7)
8 of 24

Table 3: Cross-family comparison in the resource-constrained regime (24 episodes; void transport/timeout runs repeated and recorded). Score is percent of the clairvoyant oracle.

The same pattern appears in two open-weight model families run through a different harness (Table 3): DeepSeek gains +17.2 and GLM +5.2, in step with how often each model chooses to hand off. In the unconstrained regime, where scheduling room is small (7.5 pts), hand-off yields only +3.8 (78.4 vs. 74.6, 95% CI −-7.1 to +14.3), as the pre-run upper bound predicts.

#### 3.2 Why execution hand-off wins: disciplined pre-reuse testing outweighs scheduling

Figure 4: Bench checks carry most of the executor’s gain. The 33 readings the model delegated (scarce review, one model, three runs per episode), replayed from the same state with the executor’s bench checks (“re-test”) or its exact ordering switched off. Score as in Fig. 3; dashed line: the model alone.

Replaying all 33 Sonnet hand-off state estimates through four deterministic executor variants isolates where the gain comes from (Fig. 4). With both bench checks and exact scheduling (as run), the model’s own state estimates score 80.7, only 5.8 points below the reference controller (86.5) on the same episodes. Removing exact scheduling drops the score by 11.8 points (to 68.9); removing pre-reuse bench checks drops it by 29.6 points (to 51.1); removing both returns the score to the unassisted level (49.7 vs. 48.6). A per-part shortfall decomposition across all 144 runs tells the same story: unassisted agents lose 70 points per run to which parts they prioritize and 208 points to failing to finish them (190 on unrejected parts still open at the deadline), whereas hand-off cuts execution loss from 208 to 16 while value-weighted overlap with the oracle’s choices stays close (0.81 vs. 0.76).

Inspecting the remaining errors reveals two countable gaps:

1. 
Not handing off at all: Runs that kept control scored 69.2 (48.7 in run 1), often reading the same tables for 19 to 27 reads before diving straight into bookings without weighing the hand-off tool. Adding verified execution hand-off (checking the agent’s stated facts against live tables before execution and naming disagreeing fields without giving values) drove hand-off to 24 of 24 runs and raised the score to 83.1 vs. 70.5 on paired unassisted runs (+12.6, 95% CI +0.3 to +24.8; Appendix D).

2. 
Single-field state omissions: Given the reference controller’s own state estimate, the executor scores exactly what the reference controller scores, so every delegated run that fell short lost points through its reading, and the four costliest misreadings were each one field: skipping the bill-of-materials table (ordering 3 new-revision units instead of 18), or pairing two parts on a test article whose usage record had closed in August (costing 68 points in one run).

A second plant, an automotive dual-sourcing pilot (Appendix E, 24 runs), shows the same failure mode: the model read supplier approvals once in wave 1 and fitted an unapproved substitute part after its approval lapsed in 17 of 24 runs (0 of 24 handed off when one call closed all three waves). Allowing wave-by-wave hand-off raised adoption to 8 of 12 runs (every fully handed-off run was safe), and a per-booking action check eliminated all unsafe substitutions (6/12 to 0/12).

#### 3.3 Under mid-horizon drift, static hand-off stalls unless an interruptible guard returns control

To test what happens when enterprise records change after tick 0, we constructed 12 matched pairs in which one record changes unannounced between ticks 7 and 14: either a part’s approval lapses (a quality notice opens with nothing issued) or review authority moves to another approver. In the disrupted case, the change hits a part not yet submitted, so a tick-0 hand-off submits it on the old record and gets rejected; in the matched control, the same change hits a part already accepted, so it is harmless. Scores here run from idle (0) to a reference controller that re-reads records after the change (100).

| Arm |
| Disrupted (12) |
| Control (12) |
| vs. unassisted |
| (disrupted) |
| Unassisted agent |
| 45.9 |
| 83.1 |
| – |
| One-shot execution hand-off |
| 54.1 |
| 74.5 |
| +8.2 (−-35.6 to +42.9) |
| Verified execution hand-off (tick-0 check) |
| 46.6 |
| 86.3 |
| +0.7 (−-41.4 to +35.3) |
| Interruptible execution hand-off |
| 74.9 |
| 72.7 |
| +29.0 (+6.1 to +53.5) |
Table 4: Mid-horizon record drift (Sonnet, one run per episode, 12 matched pairs; 3 pairs on one account and 9 on the second, all arms of a pair on one account; 96 runs, 0 void). Score: 100 = reference controller that re-reads records after the change; 0 = idle. Paired bootstrap 95% CIs over episodes.

Neither one-shot hand-off (+8.2) nor tick-0 verified hand-off (+0.7) reliably beats the unassisted model on disrupted cases: once execution starts, the executor carries out the stale tick-0 state estimate, and a one-time check at tick 0 runs before the change exists. Interruptible execution hand-off (halting and returning control when records change) is the only arm that clearly beats the unassisted model (74.9 vs. 45.9, +29.0, 95% CI +6.1 to +53.5; wins 9 of 12). Its head-to-head edge over one-shot hand-off (+20.8, −-10.0 to +55.9) is promising but not yet resolved at n = 12.

Gating also carries a precision–recall trade-off: on matched controls where the mid-run change is harmless, halting and forcing re-inspection scored 72.7 against 83.1 unassisted (−-10.4, −-42.1 to +21.1). A second-family check (DeepSeek V4.1 Flash via OpenCode, 6 pairs, 36 runs) points the same way on disrupted cases: both hand-off arms beat the unassisted model (one-shot +25.3, interruptible +35.0, intervals above zero, from 7.0 alone), while losing on controls (one-shot −-28.8, interruptible −-22.0) because its weaker state estimates are executed faithfully. With six pairs, this check gives direction, not size.

### 4 Discussion and Design Implications

Across both plants and a companion study, agent failures followed four behavioral patterns (Table 5), each countered by a simple, testable mechanical interface rather than a longer prompt:

| Observed |
| agent behavior |
| Where it appeared |
| Mechanical interface counter |
| Measured effect |
| Premature finishing and dropped steps |
| Unrejected parts left open at the deadline (190 of 208 execution loss) |
| Hand execution off to deterministic software |
| +16.0 pts; all 3 runs ≥≥ 70 on 10/24 episodes vs. 2/24 |
| Under-exploration of stale evidence |
| Submitting shifted reports without bench checks |
| Auto-verify evidence before reuse inside the executor |
| +29.6 pts in replay (vs. +11.8 for exact ordering) |
| Anchoring on tick-0 state |
| Acting on lapsed approvals after mid-horizon drift |
| Interruptible drift guard halts and returns control |
| +29.0 pts on disrupted cases (95% CI +6.1 to +53.5) |
| Rubber-stamping passive alerts |
| Re-signing stale checkers (companion study) |
| Live invariant-checking gate before clearance |
| Removed unit-switch loss in a 12-case pilot |
Table 5: Four agent failure patterns and the interface that countered each.

Architecture beats prompting. Giving an LLM an exact optimizer as an advisory tool assumes the model will faithfully carry out a 25-tick schedule while resisting premature stopping and verification fatigue. Inverting the interface works because it matches each partner to its actual strength: the language model reads messy, semi-structured enterprise tables into a finite, checkable state estimate, while deterministic software enforces verification discipline, queue ordering, and hard pre-execution guards. Virtual twins and ontologies were built to give people a shared map of operations; our results raise an open design question: whether autonomous agents need that full shared map, or primarily these four lightweight architectural interfaces. When control returns after a stop, the model must still interpret the new notice correctly; our companion study examines how agents keep their compiled rules current under unannounced change.

### 5 Related Work

Sequential agent benchmarks evaluate tool use (Yao et al. 2024), office workflows (Xu et al. 2024), business operations (Backlund and Petersson 2025; Hu et al. 2026), telemetry (Merzouki et al. 2026), and operations-research formulation (Li et al. 2026; Fu et al. 2026; Sánchez-Fernández, Pernas-Álvarez, and Crespo-Pereira 2026; Baek et al. 2026), with recent work introducing mid-task rule changes (Vimalkanth et al. 2026; Wang et al. 2026; Qiao et al. 2026). In building control, a fixed-form grey-box model updated online recovers most of the loss on unseen buildings (Shieh and Fu 2026), and building benchmarks test transfer across buildings that differ in layout and parameters (Goldfeder et al. 2026); industrial enterprise drift alters structure (identifiers, approvals, and report coverage), where fixed-form estimators fit the wrong equations. Digital-twin frameworks (Liu and David 2025; Xia et al. 2024; Farahani, Khan, and Wuest 2025) largely assume the twin’s model stays valid. Finally, evidence that single-shot accuracy masks multi-repeat brittleness (Kelly et al. 2026) and benchmark-validity checklists (Zhu et al. 2025; Miller 2024) directly motivate our paired design, repeated runs, and pre-run upper bounds.

### 6 Limitations and Conclusion

Limitations. Our certification horizon is 25 ticks (longer horizons should amplify execution loss; composed 27- and 36-part plants are left to future work), most arms test one primary model family (with open-weight comparisons in Table 3 and § 3.3), and the mid-horizon drift test spans 12 pairs. Our deterministic executor embeds a hand-crafted process (bench checks and resubmissions), so hand-off supplies process discipline alongside scheduling, and reading loss is measured on self-selected hand-off runs. The same model version scored about 21 points higher on a second subscription account while handing off less often, so every reported comparison is paired within one account (Appendix D). Plans of equal value are chosen by program order: replaying every delegated reading in 22 orders changes 1 of 57 resource-constrained runs (by 2 points) and none of the reference controller’s 83.3, and on the drift episodes moves 9 of 35 delegated runs and the re-reading reference on 3 of 24 episodes; order-averaging lowers the interruptible arm’s gain over the model alone from 29.0 (+6.1 to +53.5) to 24.7 (+3.5 to +48.5), while its edge over one-shot hand-off stays unresolved (+18.6, −-12.8 to +54.5; Appendix D). Finally, shift and lab-error rates are synthetic, and moving the certification plant onto the attainable-reference kernel of Appendix E is ongoing.

Conclusion. Pairing industrial agents with exact solvers is an interface-design problem, not a tool-availability problem. In our plants, reliable long-horizon autonomy came less from longer prompts than from four architectural seams: structured state estimates, delegated deterministic execution, pre-execution verification, and interruptible drift guards, while unbounded trade-offs and intent selection stay with accountable human owners.
