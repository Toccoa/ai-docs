# 原文存档｜Better at Tasks, Better at Self-Improvement? Controlling Collateral Regressions in Recursive Self-Improvement

> 来源：arXiv 2612.16674　｜　日期：2026-12-10
> 原文链接：https://arxiv.org/abs/2612.16674
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Recursive Self-Improvement (RSI) seeks agents that rewrite their own code so that task gains strengthen future self-improvement. Standard evaluations track final task accuracy alone, leaving open whether an improved agent becomes better at improving itself. Auditing HyperAgents (DGM-H) on IMO-GradingBench under same-start controls exposes an asymmetric two-channel failure: the evolved meta-agent raises targeting (93.3%93.3\% vs. 29.2%29.2\%) and newly solved items (16.3%16.3\% vs. 10.5%10.5\%, p<0.0001p<0.0001), yet leaves collateral regressions uncontrolled (17.8%17.8\% vs. 20.1%20.1\%, above the 13.0%13.0\% self-noise), causing negative held-out net change. We introduce ErrorBook-RSI, which compiles parent–candidate differences into a two-ledger Error Book separating regressions to fix from gains to keep, runs one surgical repair, and applies a noise-calibrated gate. At the task level (EB-Task), it beats greedy selection on IMO-GradingBench (8 wins, 2 ties, 0 losses; +3.6+3.6 pp, p=0.0039p=0.0039) and cuts regressions by 4.04.0 pp across three Peer Review generations (p=0.0039p=0.0039), reaching 64.1%64.1\% and 77.5%77.5\% blind accuracy on MTM_{T}. Applied recursively to evolve domain-agnostic improvers (EB-Meta) solely on Peer Review under a locked budget, it cuts excess loss by nearly 90%90\% vs. M0M_{0} on unseen Peer Review parents and transfers zero-shot to IMO-GradingBench (56.7%56.7\% accuracy, −1.4-1.4 pp excess loss). Code is available at https://github.com/zampttt/rsi-recursion-audit.

### 1 Introduction

Large language model (LLM) agents can inspect and edit their own prompts, workflows, and Python harnesses, bringing Recursive Self-Improvement (RSI) within empirical reach (Schmidhuber, 2007; Zelikman et al., 2024; Yin et al., 2025; Zhang et al., 2026a). HyperAgents (DGM-H) goes further by making the meta-agent editable, reporting strong task gains across non-coding domains (Zhang et al., 2026b). Yet the core premise of RSI remains untested: when a self-modifying agent improves on a task, does it become better at improving itself? Separating first-order task accuracy from second-order improvement capability matters because accumulating task patches can raise final scores without strengthening the improvement procedure (Chen et al., 2026; Wang et al., 2026a).

Figure 1: (a) Replay audit of HyperAgents (DGM-H) on 157157 unseen IMO-GradingBench problems (IMO-Confirm): relative to M0M_{0}, MTM_{T} raises Gain GG (16.3%16.3\% vs. 10.5%10.5\%, p<0.0001p<0.0001), whereas Loss LL differs by −2.3-2.3 pp (p=0.1041p=0.1041), with both above the 13.0%13.0\% self-noise (dashed line). (b) ErrorBook-RSI converts regressions (ℛR) and gains (ℐI) into a two-ledger Error Book guiding repair and noise-calibrated gating at task (EB-Task) and meta (EB-Meta) levels.

Existing self-improving systems struggle to answer this question for two reasons. First, evolutionary and reflective code-editing pipelines select updates via a single scalar validation score (Zhang et al., 2026a; Zhang et al., 2026b), which suffers from a winner’s curse under stochastic LLM evaluation (Hu and Tang, 2026) and conflates newly solved items (Gain) with regressions on solved items (collateral Loss). Second, statistical acceptors reject noisy updates via anytime-valid tests (Wu et al., 2025; Shawn, 2026), but offer no corrective signal when promising edits mix gains with localized regressions, forcing loops either to commit damage or to stall.

To test whether evolved meta-agents improve at self-improvement, we audit DGM-H on IMO-GradingBench (Luong et al., 2025) under controlled same-start swaps. Starting from a format-repaired seed S1S_{1}, the evolved meta-agent MTM_{T} still beats the un-evolved baseline M0M_{0} (+5.6+5.6 pp, p=0.0159p=0.0159), confirming real meta-improvement. Replaying edited task agents on 157157 unseen problems, however, exposes an asymmetric two-channel breakdown (Figure 1(a)): MTM_{T} raises targeting (93.3%93.3\% vs. 29.2%29.2\%) and Gain over M0M_{0} (16.3%16.3\% vs. 10.5%10.5\%, p<0.0001p<0.0001), while Loss stays above the 13.0%13.0\% parent self-noise for both improvers (17.8%17.8\% vs. 20.1%20.1\%, between-improver p=0.1041p=0.1041), pulling both below S1S_{1} as Loss dominates held-out variance (ρ=−0.91=-0.91).

This diagnosis motivates ErrorBook-RSI, a two-ledger regression-guided framework built on one primitive (Figure 1(b)). When a candidate edit incurs excess loss above parent noise, the system compiles an Error Book contrasting regressions to fix (ℛR) against gains to preserve (ℐI) alongside class-level accuracy shifts, runs one surgical repair call, and applies a noise-calibrated gate. Applied to task agents, Task-Level Error Book (EB-Task) stabilizes closed-loop evolution without discarding high-Gain edits; lifted recursively to evolve domain-agnostic Python improvers under a locked budget, Meta-Level Error Book (EB-Meta) improves the self-modification algorithm itself.

Across IMO-GradingBench and Peer Review (Zhang et al., 2026b), ErrorBook-RSI improves task accuracy and self-improvement reliability together. EB-Task beats greedy selection on IMO-GradingBench (88W/22T/00L; +3.6+3.6 pp, p=0.0039p{=}0.0039, reaching 64.1%64.1\% on MTM_{T}) and cuts Peer Review regressions by 4.04.0 pp (p=0.0039p{=}0.0039, reaching 77.5%77.5\% on MTM_{T}, +4.2+4.2 pp over loss-gating). Evolved solely on Peer Review, EB-Meta cuts excess loss by nearly 90%90\% vs. M0M_{0} on unseen Peer Review parents and transfers zero-shot to IMO-GradingBench (56.7%56.7\% accuracy, −1.4-1.4 pp excess loss).

This paper makes three contributions:

• 
Two-Channel RSI Audit: We formalize noise-calibrated Gain/Loss decomposition and show in DGM-H that meta-evolution improves targeting and Gain while leaving collateral Loss uncontrolled (Section 3).

• 
ErrorBook-RSI: We introduce a unified two-ledger Error Book repair and gating loop for task agents (EB-Task) and domain-agnostic Python improvers (EB-Meta) (Section 4).

• 
Multi-Level Validation: We demonstrate closed-loop gains across two domains, evaluate two-ledger repair in a pre-registered paired study (n=40n=40), and show zero-shot Peer Review to IMO-GradingBench meta-transfer (Section 5).

### 2 Related Work

#### Self-Modifying and Harness-Evolving Agents.

Iterative LLM optimization spans prompt compilation (Yang et al., 2024; Khattab et al., 2024; Opsahl-Ong et al., 2024; Yuksekgonul et al., 2025; Agrawal et al., 2026) and harness search under fixed meta-loops (Hu et al., 2025; Zhang et al., 2025; Novikov et al., 2025; Lee et al., 2026). Self-referential agents edit their own code, mutation logic, or recursive layers (Schmidhuber, 2007; Fernando et al., 2024; Zelikman et al., 2024; Yin et al., 2025; Zhang et al., 2026a; Zhang et al., 2026b; Kim et al., 2026). Although recent studies note overfitting and instability in iterative rewrites (Melcer et al., 2025; Fu et al., 2026; Xia et al., 2026), these methods select by scalar accuracy without separating gains from regressions. We isolate collateral Loss in DGM-H as a direct repair signal.

#### Auditing Recursion and Risk-Controlled Selection.

Meta-learning separates task adaptation from improving the learning procedure (Hospedales et al., 2022), a boundary revived by recent RSI audits (Chen et al., 2026; Wang et al., 2026b; Huang et al., 2026; Zhang et al., 2026c). Wang et al. (2026a) show task accuracy diverges from descendant improvement in coding archives, while Hu and Tang (2026) and Guo et al. (2026) expose selection noise and unreliable self-verification. Statistical acceptors guard commits via sequential or anytime-valid tests (Wu et al., 2025; Shawn, 2026; Gao et al., 2026), yet rejection alone stalls when promising edits contain localized regressions. ErrorBook-RSI pairs noise-calibrated gating with two-ledger repair and audits transfer under locked budgets.

#### Reflection and Failure-Driven Memory.

Test-time refinement (Madaan et al., 2023; Shinn et al., 2023) degrades without external feedback (Huang et al., 2024; Kamoi et al., 2024). Persistent memories store skills, workflows, or success–failure contrasts (Wang et al., 2024; Zhao et al., 2024; Wang et al., 2025; Suzgun et al., 2026; Ouyang et al., 2026), and failure-focused methods distill error rules or root causes (Zhang et al., 2024; Zhu et al., 2025). Closest to our work, Mistake Notebook Learning (Su et al., 2026) clusters task failures into notes for training-free adaptation. Whereas these memories improve first-order execution under a fixed loop, ErrorBook-RSI pairs Gain and Loss ledgers to repair edits and evolve the meta-level improver across domains.

### 3 Auditing Recursive Self-Improvement

We test whether an evolved agent becomes better at improving itself: we formalize noise-calibrated Gain/Loss decomposition (Section 3.1), audit HyperAgents (DGM-H) under same-start controls and unseen replay (Section 3.2), and show why collateral Loss dominates variance while pure rejection stalls (Section 3.3).

| Improver & Start |
| Target. (↑) |
| Acc (↑) |
| Net NN (↑) |
| Hit (↑) |
| GG (↑) |
| LL (↓) |
| LexL_{ex} (↓) |
| Part A: 50-Gen Confirmatory Audit on IMO-Test (n=100n=100, 55 runs/cell; S1=62.7%S_{1}=62.7\%, νS1=9.0%_{S_{1} }=9.0\%) |
| M0M_{0} from A0A_{0} (raw format) |
| — |
| 0.0 |
| +0.0+0.0 |
| 0.0 (0/5) |
| 0.0 |
| 0.0 |
| — |
| MTM_{T} from A0A_{0} (raw format) |
| — |
| 55.8 |
| +55.8+55.8 |
| 100.0 (5/5) |
| 55.8 |
| 0.0 |
| — |
| M0M_{0} from S1S_{1} (valid seed) |
| — |
| 53.2 |
| −9.5-9.5 |
| 0.0 (0/5) |
| 9.7 |
| 19.2 |
| +10.2+10.2 |
| MTM_{T} from S1S_{1} (valid seed) |
| — |
| 58.8 |
| −3.9-3.9 |
| 0.0 (0/5) |
| 14.8 |
| 18.7 |
| +9.7+9.7 |
| MT−M0M_{T}-M_{0} on S1S_{1} |
| — |
| +5.6+5.6 |
| +5.6∗+5.6^ |
| +0.0+0.0 |
| +5.1+5.1 |
| −0.5-0.5 |
| −0.5-0.5 |
| Part B: Unseen Patch Replay on IMO-Confirm (n=157n=157; S1=51.8%S_{1}=51.8\%, νS1=13.0%_{S_{1} }=13.0\%) |
| M0weakM_{0}^{weak} (from S1S_{1}) |
| 3.7 (3/82) |
| 32.9 |
| −18.9-18.9 |
| 0.0 (0/3) |
| 8.2 |
| 27.1 |
| +14.1+14.1 |
| M0M_{0} (from S1S_{1}) |
| 29.2 (19/65) |
| 42.2 |
| −9.6-9.6 |
| 0.0 (0/14) |
| 10.5 |
| 20.1 |
| +7.1+7.1 |
| MTM_{T} (from S1S_{1}) |
| 93.3 (14/15) |
| 50.3 |
| −1.5-1.5 |
| 42.9 (6/14) |
| 16.3 |
| 17.8 |
| +4.8+4.8 |
| MT−M0M_{T}-M_{0} (Replay) |
| +64.1+64.1 |
| +8.1+8.1 |
| +8.1†+8.1^ |
| +42.9‡+42.9^ |
| +5.8§+5.8^{@sectionsign} |
| −2.3ns-2.3^{ns} |
| −2.3-2.3 |
Table 1: Controlled same-start audit of DGM-H on IMO-GradingBench (Target., Acc, Hit, GG, LL in %\%; Net NN, LexL_{ex}, and differences in pp). Part A removes the A0A_{0} format confound on IMO-Test, confirming MT>M0M_{T}>M_{0} (∗p=0.0159^p{=}0.0159) while both regress below S1S_{1}. Part B replays edited task_agent.py patches on unseen IMO-Confirm: relative to M0M_{0}, MTM_{T} raises net gain (†p=0.0003^p{=}0.0003), conditional hit rate (‡p=0.0080^p{=}0.0080), and Gain GG (p§<0.0001^{@sectionsign}p{<}0.0001), whereas Loss LL differs by −2.3-2.3 pp (pns=0.1041^{ns}p{=}0.1041), with both above the 13.0%13.0\% self-noise.

#### 3.1 Two-Ledger Formulation

Scalar validation accuracy hides whether an edit solves new items cleanly or breaks solved ones at an equal rate. Let PP be a parent evaluated KK times (K=3K{=}3 held-out, K=2K{=}2 validation) over 𝒟={(xi,yi)}i=1nD=\{(x_{i},y_{i})\}_{i=1}^{n}, with per-run indicator ei(k)=𝕀[y^P(k)(xi)=yi]e_{i}^{(k)}={I}[{y}_{P}^{(k)}(x_{i})=y_{i}] and correctness rate pi=1K​∑k=1Kei(k)p_{i}={1}{K}_{k=1}^{K}e_{i}^{(k)}. For candidate CC with correctness ci=𝕀[y^C(xi)=yi]c_{i}={I}[{y}_{C}(x_{i})=y_{i}], net accuracy change decomposes into Gain and Loss:

| N⁡(C,P)=1n​∑i=1n(ci−pi)=G⁡(C,P)−L⁡(C,P),N(C,P)={1}{n}_{i=1}^{n}(c_{i}-p_{i})=G(C,P)-L(C,P), |
| (1) |
where G⁡(C,P)=1n​∑i=1nci​(1−pi)G(C,P)={1}{n}_{i=1}^{n}c_{i}(1{-}p_{i}) measures newly solved items and L⁡(C,P)=1n​∑i=1n(1−ci)​piL(C,P)={1}{n}_{i=1}^{n}(1{-}c_{i})p_{i} measures collateral regressions.

Because stochastic LLM decoding causes even an unmodified parent to flip answers across repeats, raw loss L⁡(C,P)L(C,P) mixes structural damage with evaluation noise. We define parent self-noise νP_{P} as ordered pairwise disagreement loss across repeats of PP, and excess regression loss Lex​(C,P)L_{ex}(C,P):

| νP_{P} |
| =1n​K​(K−1)​∑a≠b∑i=1nei(a)​(1−ei(b)),={1}{nK(K{-}1)}_{a b}_{i=1}^{n}e_{i}^{(a)}(1-e_{i}^{(b)}), |
| (2) |
| Lex​(C,P) L_{ex}(C,P) |
| =L⁡(C,P)−νP.=L(C,P)-_{P}. |
| (3) |
Thus Lex​(C,P)≤0L_{ex}(C,P)≤ 0 means CC causes no more regressions than re-running PP unchanged. We also record flip rate F(C,P)=1K​n∑k,i𝕀[y^C(xi)≠y^P(k)(xi)]F(C,P)={1}{Kn}_{k,i}{I}[{y}_{C}(x_{i}){y}_{P}^{(k)}(x_{i})] and paired tt-statistic t=N⁡(C,P)/SE⁡(c−p)t=N(C,P)/SE(c{-}p), partitioning discordant items into regressions ℛ={i:ci=0∧pi≥0.5}R=\{i:c_{i}{=}0 p_{i}{≥}0.5\} and improvements ℐ={i:ci=1∧pi≤0.5}I=\{i:c_{i}{=}1 p_{i}{≤}0.5\}.

#### 3.2 Confirmatory Audit of HyperAgents

We audit DGM-H (Zhang et al., 2026b) on IMO-GradingBench (Luong et al., 2025) via a same-start factorial design (5050 generations, 55 runs/cell on IMO-Test; full 66-cell breakdown in Appendix C). Default raw seed A0A_{0} scores 0.0%0.0\% due to broken output formatting, which MTM_{T} rapidly fixes (+55.8+55.8 pp from A0A_{0}; +60.0+60.0 pp from its transferred start) while M0M_{0} stays at 0.0%0.0\%. Starting both from format-repaired S1S_{1} (62.7%62.7\%, νS1=9.0%_{S_{1} }{=}9.0\%) removes this confound.

#### Meta-improvement exists, yet both agents regress.

On S1S_{1} (Table 1, Part A), MTM_{T} beats M0M_{0} by +5.6+5.6 pp (permutation p=0.0159p{=}0.0159, 95%95\% CI [2.4,8.8][2.4,8.8] pp; Mann–Whitney p=0.0175p{=}0.0175), confirming real meta-improvement, yet both fall below S1S_{1} (SD 2.7%2.7\% vs. 3.0%3.0\%). Validation gains of M0M_{0} (+5.4+5.4 pp) stay below the null winner’s-curse expectation (+7.6+7.6 pp), whereas MTM_{T} clears it (+15.0+15.0 pp) only to regress on test because collateral loss exceeds twice the self-noise.

#### Asymmetric two-channel capability on unseen replay.

Replaying 4141 historical task_agent.py patches on 157157 unseen problems (IMO-Confirm; Table 1, Part B lists 3131 core patches) avoids validation overfitting: MTM_{T} learns sharp targeting (93.3%93.3\% vs. 29.2%29.2\% for M0M_{0}, 3.7%3.7\% for M0weakM_{0}^{weak}) and hits positive patches 42.9%42.9\% of the time vs. 0.0%0.0\% for M0M_{0} (Fisher p=0.0080p{=}0.0080; +8.1+8.1 pp, p=0.0003p{=}0.0003).

Two-ledger decomposition exposes a sharp asymmetry (Figure 2): MTM_{T} raises Gain over M0M_{0} (+5.8+5.8 pp, p<0.0001p{<}0.0001) via grounded grading rules (verifying objections before penalizing proofs, avoiding partial defaults; Appendix E), while Loss exceeds the 13.0%13.0\% self-noise for both improvers (17.8%17.8\% vs. 20.1%20.1\%, p=0.1041p{=}0.1041). Three of five MTM_{T} runs yield positive patches (peaking at 59.9%59.9\%, +8.1+8.1 pp, L=11.7%<νS1L{=}11.7\%<_{S_{1} }), whereas harshness shifts and invalid outputs (1818 and 3535) elsewhere pull the mean to −1.5-1.5 pp.

#### 3.3 Why Collateral Loss Dominates and Gating Stalls

Figure 2: Gain (GG) vs. collateral Loss (LL) across replayed task_agent.py patches on IMO-Confirm (n=157n{=}157). Although MTM_{T} yields 6/146/14 positive patches (above G=LG{=}L, peaking at +8.1+8.1 pp) vs. 0/140/14 for M0M_{0}, right-tail Loss beyond the 13.0%13.0\% self-noise pulls mean accuracy below S1S_{1}.

Across 2424 diagnostic edits on 299299 held-out IMO items (IMO-Test plus IMO-Fresh), collateral Loss governs held-out variance (ρ=−0.91{=}-0.91, SD 8.9%8.9\%) far more strongly than Gain (ρ=+0.73{=}+0.73, SD 3.6%3.6\%), and validation Loss predicts held-out Loss reliably (r=0.86r{=}0.86 vs. r=0.55r{=}0.55 for Gain).

Rejecting high-loss candidates outright, however, stalls progress: on the probes, pure loss gating achieves 0.00.0 pp net gain (saving 30%30\% of evaluations), and in Section 5 Loss-Gate Only stalls at Generation 1 on Peer Review (60.5%60.5\%, −4.2-4.2 pp vs. repair-guided control, p=0.0312p{=}0.0312). Because high-Gain edits often mix genuine insights with localized over-corrections, reliable RSI requires repairing Loss while preserving Gain.

### 4 ErrorBook-RSI

#### 4.1 Framework Overview

ErrorBook-RSI replaces scalar selection with one loop (Figure 1(b), Algorithm 1): compute Gain/Loss ledgers (Section 3.1), compile an Error Book ℰE contrasting regressions against gains, run one surgical repair, and apply a noise-calibrated gate. We apply it at two levels: Task-Level (EB-Task, Section 4.2) stabilizes task agents, and Meta-Level (EB-Meta, Section 4.3) evolves domain-agnostic Python improvers under a locked budget.

#### 4.2 Task-Level Error Book (EB-Task)

#### Motivation.

Unguided edits incur heavy collateral Loss, whereas rejecting high-loss edits discards high-Gain discoveries (Section 3). EB-Task turns validation regressions into a structured diagnostic prompt so one surgical edit removes damage while preserving gains.

#### Module Design.

Given parent PP, seed anchor Aseed∈{S1,S0}A_{seed}\{S_{1},S_{0}\}, and candidate CC, an anchor-protected loss gate marks CC feasible iff ninv​(C)≤2n_{inv}(C)≤ 2 and either L⁡(C,P)≤νP+5.0L(C,P)≤_{P}+5.0 pp or (Gen ≥2≥ 2) L⁡(C,Aseed)≤νAseed+5.0L(C,A_{seed})≤_{A_{seed} }+5.0 pp with N⁡(C,Aseed)>0N(C,A_{seed})>0. If a promising candidate violates feasibility or shows excess loss with positive gain, EB-Task compiles ℰtask​(C,P)E_{task}(C,P) from two-ledger stats (N,G,L,νP,LexN,G,L,_{P},L_{ex}), class confusion tables, up to 66 stratified regressions (ℛR, descending pip_{i}), and up to 33 stratified gains (ℐI, ascending pip_{i}).

One LLM repair call maps ℰtask​(C,P)E_{task}(C,P) to CrepC^{rep}, fixing ℛR while keeping ℐI without reverting to PP. A feasibility-first verifier adopts CrepC^{rep} if it restores feasibility with N>0N>0, or stays feasible while cutting LL or ninvn_{inv}, raising NN, and keeping G⁡(Crep)≥G⁡(C)−3.0G(C^{rep})≥ G(C)-3.0 pp. A feasible candidate advances iff tval>1.0t_{val}>1.0 or via a clean low-loss step (ninv=0n_{inv}{=}0, N>0N{>}0, L≤νPL{≤}_{P}; templates in Appendix B).

#### Technical Advantages.

EB-Task rescues high-Gain drafts in one call instead of discarding them. Anchor protection limits multi-generation drift, and the −3.0-3.0 pp gain floor blocks over-repair back toward PP.

Algorithm 1 Unified ErrorBook-RSI Step

#### 4.3 Meta-Level Error Book (EB-Meta)

#### Motivation.

Because EB-Task uses a fixed controller, task gains alone do not improve the self-modification algorithm. Second-order RSI requires evolving a general improver across heterogeneous parents (conservative, aggressive, and strong) that transfers across domains without extra compute.

#### Module Design.

In EB-Meta, each candidate M′M^ implements improve(parent_code, env) -> child_code. Static AST/regex checks allow only pure stdlib imports, forbid I/O or dynamic execution, and ban domain-specific strings (Appendix B). The sandbox locks the per-parent budget (max_llm=3, max_eval=2) with free task metadata, cached parent diagnostics, and env.compare().

Across mm training parents {P1,…,Pm}\{P_{1},,P_{m}\}, meta-evaluation runs Cj=M′​(Pj)C_{j}=M^(P_{j}) on internal splits and scores CjC_{j} on unseen PR-MetaVal via mean N¯​(M′){N}(M^) and L¯ex​(M′){L}_{ex}(M^). Relative to incumbent MtM_{t}, parent PjP_{j} is a meta-regression on a crash, Δ​Nj<−0.5 N_{j}<-0.5 pp, or Δ​Lex,j>+2.0 L_{ex,j}>+2.0 pp, alongside item-level meta-gain/loss. Under a locked two-meta-eval budget per generation, EB-Meta evaluates one proposal M′M^, compiles ℰmeta​(M′,Mt)E_{meta}(M^,M_{t}) (per-parent table, item meta-gain/loss, up to 22 meta-regression parent bundles with traces/confusions, and up to 11 meta-improvement parent), and runs one Meta-Repair call yielding M′repM^. Acceptance requires zero crashes, minj⁡Δ​Nj≥−4.0_{j} N_{j}≥-4.0 pp, and Δ​N¯>+0.1{N}>+0.1 pp or (Δ​L¯ex<−1.0{L}_{ex}<-1.0 pp with Δ​N¯≥−0.5{N}≥-0.5 pp).

#### Technical Advantages.

EB-Meta lifts the identical two-ledger loop to code-level improvers. Locking the budget and banning domain strings ensures gains stem from stronger domain-agnostic algorithms, while per-parent bundles prevent both over-conservatism and regressions on strong parents.

### 5 Experiments

We evaluate ErrorBook-RSI on task-level control (Section 5.2), causal repair dissection (Section 5.3), meta-level evolution and cross-domain transfer (Section 5.4), and emergent strategy analysis (Section 5.5).

#### 5.1 Experimental Setup

#### Benchmarks and Splits.

We use two verification-grounded benchmarks with disjoint partitions (Appendix A): IMO-GradingBench (Luong et al., 2025) (812 four-class proof-grading items: IMO-Train 100, IMO-Val 100, IMO-Test 100, IMO-Confirm 157, IMO-Reserve 156, IMO-Fresh 199) and Peer Review (Zhang et al., 2026b) (711 binary ICLR manuscripts; 50/50-balanced splits: PR-Train/Val/MetaVal/HeldOut 100 each, plus their 200-paper union PR-Blind).

#### Models, Sandbox, and Tests.

All runs pair gpt-6.1-sol (medium) as improver with gpt-6-luna (medium) as task agent inside Docker containers under static AST checks enforcing one call per item and no external I/O. Task controllers match budgets; meta-improvers are capped at 3 LLM calls and 2 evaluations per parent (Appendix B). Primary tests use exact one-sided permutation, sign-flip, or Fisher tests with Holm-Bonferroni correction (pHolmp_{Holm}).

Figure 3: Task-level closed-loop control (EB-Task). (a) On blind IMO-Reserve (n=156n=156), EB-Task beats Greedy in 8/10 paired trajectories with 0 losses (+3.6+3.6 pp, p=0.0039p=0.0039). (b) Across the five MTM_{T} trajectories on PR-Blind (n=200n=200), Loss-Gate Only stalls at 60.5%60.5\% in Gen 1 while EB-Task reaches 77.5%77.5\% by Gen 3.

| Split |
| Arm + Controller |
| nn |
| Acc (↑) |
| Δ (↑) |
| SD (↓) |
| GG (↑) |
| LL (↓) |
| Key Test / Note |
| IMO-Reserve
(n=156n=156)
S1S_{1}: 54.1
νS1_{S_{1} }: 10.7 |
| M0M_{0} + Greedy |
| 5 |
| 58.9 |
| +4.8+4.8 |
| 5.7 |
| 20.3 |
| 15.5 |
| 4/5 >S1>S_{1} (p=0.0625p=0.0625) |
| M0M_{0} + EB-Task (init) |
| 5 |
| 58.9 |
| +4.8+4.8 |
| 9.5 |
| 19.1 |
| 14.3 |
| 4/5 >S1>S_{1} (p=0.1562p=0.1562) |
| M0M_{0} + EB-Task |
| 5 |
| 63.6 |
| +9.5+9.5 |
| 5.3 |
| 21.6 |
| 12.1 |
| 5/5 >S1>S_{1} (p=0.0312p=0.0312) |
| MTM_{T} + Greedy |
| 5 |
| 61.7 |
| +7.6+7.6 |
| 3.9 |
| 20.1 |
| 12.5 |
| 5/5 >S1>S_{1} (p=0.0312p=0.0312) |
| MTM_{T} + EB-Task (init) |
| 5 |
| 61.0 |
| +7.0+7.0 |
| 4.4 |
| 20.2 |
| 13.2 |
| 5/5 >S1>S_{1} (p=0.0312p=0.0312) |
| MTM_{T} + EB-Task |
| 5 |
| 64.1 |
| +10.0+10.0 |
| 2.9 |
| 20.8 |
| 10.7 |
| 5/5 >S1>S_{1} (p=0.0312p=0.0312) |
| PR-Blind
(n=200n=200, 3-gen)
S0S_{0}: 60.5
νS0_{S_{0} }: 1.8 |
| All + Greedy |
| 10 |
| 75.3 |
| +14.8+14.8 |
| 2.0 |
| 27.1 |
| 12.3 |
| Gen1: 73.4, Gen2: 75.2 |
| All + EB-Task |
| 10 |
| 77.0 |
| +16.5+16.5 |
| 2.3 |
| 24.8 |
| 8.3 |
| LL: −4.0-4.0 pp (p=0.0039p=0.0039) |
| MTM_{T} + Greedy |
| 5 |
| 74.5 |
| +14.0+14.0 |
| 1.5 |
| 27.4 |
| 13.4 |
| 0/5 vs. EB-Task |
| MTM_{T} + Loss-Gate Only |
| 5 |
| 73.3 |
| +12.8+12.8 |
| 2.2 |
| 22.9 |
| 10.1 |
| Gen1 stall (60.5) |
| MTM_{T} + w/o Verify |
| 5 |
| 77.1 |
| +16.6+16.6 |
| 3.7 |
| 24.1 |
| 7.5 |
| Min 72.0 |
| MTM_{T} + EB-Task |
| 5 |
| 77.5 |
| +17.0+17.0 |
| 1.3 |
| 26.2 |
| 9.2 |
| Min 75.5; 5/5 >> Gate |
| M0M_{0} + Greedy |
| 5 |
| 76.0 |
| +15.5+15.5 |
| 2.2 |
| 26.7 |
| 11.2 |
| Min 73.0 |
| M0M_{0} + EB-Task |
| 5 |
| 76.4 |
| +15.9+15.9 |
| 3.1 |
| 23.3 |
| 7.4 |
| Min 73.5 |
Table 2: Task-level closed-loop results (Acc, SD, GG, LL in %; Δ vs. seed in pp; best per block bolded). Across 10 paired IMO runs, EB-Task beats Greedy by +3.6+3.6 pp (63.9%63.9\% vs. 60.3%60.3\%, 8W/2T/0L, p=0.0039p=0.0039) and cuts LL by 2.62.6 pp (p=0.0078p=0.0078). On PR-Blind, EB-Task cuts LL by 4.04.0 pp vs. Greedy across all 10 runs (p=0.0039p=0.0039) and beats Loss-Gate Only by +4.2+4.2 pp in accuracy across the 5 MTM_{T} runs (5/5, p=0.0312p=0.0312).

#### 5.2 Task-Level Closed-Loop Control (EB-Task)

#### IMO-GradingBench (IMO-Reserve).

Across 10 paired two-generation trajectories (Table 2, Figure 3(a)), EB-Task beats Greedy in 8/10 runs with 0 losses (+3.6+3.6 pp, p=0.0039p=0.0039) and cuts loss by 2.62.6 pp (11.4%11.4\% vs. 14.0%14.0\%, p=0.0078p=0.0078). On MTM_{T}, EB-Task reaches 64.1%64.1\% (+10.0+10.0 pp over S1S_{1}, p=0.0312p=0.0312), matching the 10.7%10.7\% self-noise with half the SD of M0M_{0} (2.9%2.9\% vs. 5.3%5.3\%) and higher correct recall (61.3%61.3\% vs. 57.3%57.3\%; champions 69.2%69.2\% for M0M_{0}, 67.3%67.3\% for MTM_{T}). Under pre-registered EB-Task (init) (Appendix C), MTM_{T} still beats S1S_{1} in 5/5 runs (p=0.0312p=0.0312) and all 5 repaired endpoints beat Greedy (+4.0+4.0 pp, p=0.0312p=0.0312). Direct targeting in Generation 2 narrows the MTM_{T}–M0M_{0} mean gap while preserving the lower variance and self-noise loss of MTM_{T}.

#### Prospective Peer Review (PR-Blind) and Ablations.

On three-generation PR-Blind (Table 2), EB-Task cuts loss by 4.04.0 pp vs. Greedy (8W/1T/1L, p=0.0039p=0.0039) and raises accuracy +1.7+1.7 pp (p=0.1211p=0.1211), winning 5/5 MTM_{T} runs (+17.0+17.0 pp over S0S_{0}, p=0.0312p=0.0312; SD 1.3%1.3\% vs. 3.1%3.1\% for M0M_{0}).

Ablations on MTM_{T} (Figure 3(b)) isolate each component: Loss-Gate Only stalls at Gen 1 (60.5%60.5\%) and trails EB-Task by −4.2-4.2 pp (5/5, p=0.0312p=0.0312), while w/o Verify nearly triples SD (3.7%3.7\% vs. 1.3%1.3\%) and drops minimum accuracy to 72.0%72.0\% (vs. 75.5%75.5\%). Across 30 steps, verification accepted 17/28 repairs (8 feasibility fixes, 9 net gains) and blocked 11 over-repairs.

Figure 4: Meta-level Error-Book evolution (EB-Meta, locked 3-LLM / 2-eval budget). (a) On PR-MetaVal, meta-repair lifts initial proposals in Gen 1 (+1.2→+5.6+1.2+5.6 pp) and Gen 2 (+2.6→+5.6+2.6+5.6 pp), yielding MEBM_{EB} while MGreedyM_{Greedy} stalls. (b) Blind with 0 code edits, MEBM_{EB} cuts excess loss of M0M_{0} by 90%90\% on PR-HeldOut and transfers zero-shot to IMO-Test (Nmod=+2.5N_{mod}=+2.5 pp over 2 modified parents; Lex=−1.4L_{ex}=-1.4 pp over all 3).

| Arm |
| Acc |
| Δ |
| LL |
| GG |
| FF |
| Ret. |
| S0S_{0} |
| 59.3 |
| — |
| — |
| — |
| — |
| — |
| Orig |
| 66.4 |
| — |
| 27.5 |
| 34.5 |
| 62.0 |
| 100.0 |
| EB-Full |
| 68.7 |
| +2.3∗+2.3^ |
| 6.8† |
| 16.1 |
| 22.9 |
| 46.7 |
| EB-Stats |
| 71.0 |
| +4.7‡+4.7^ |
| 8.4 |
| 20.1 |
| 28.5 |
| 58.2 |
| EB-Ver |
| 68.2 |
| +1.8§+1.8^{@sectionsign} |
| 8.8 |
| 17.7 |
| 26.5 |
| 51.1 |
Table 3: Pre-registered paired dissection on PR-HeldOut (n=40n=40; Acc/LL/GG/FF/Ret. in %, Δ vs. Orig in pp). Primary: ∗pHolm=0.0113^p_{Holm}=0.0113, †pHolm<0.0001^p_{Holm}<0.0001; secondary: ‡p<0.0001^p<0.0001, p§=0.0130^{@sectionsign}p=0.0130.

| Evaluation Stage (Parents, Base) |
| Improver |
| Acc (↑) |
| NN (↑) |
| NdenN_{den} (↑) |
| NmodN_{mod} (↑) |
| Mod. |
| LexL_{ex} (↓) |
| FF |
| Train: PR-MetaVal
(3 diverse PR, base 71.1) |
| M0M_{0} |
| 74.3 |
| +3.2+3.2 |
| +3.2+3.2 |
| +3.2+3.2 |
| 3/3 |
| +13.9+13.9 |
| 38.1 |
| MGreedyM_{Greedy} |
| 74.7 |
| +3.6+3.6 |
| +4.4+4.4 |
| +6.7+6.7 |
| 2/3 |
| −0.4-0.4 |
| 9.8 |
| MEBM_{EB} |
| 76.7 |
| +5.6+5.6 |
| +7.1+7.1 |
| +10.7+10.7 |
| 2/3 |
| +2.1+2.1 |
| 16.9 |
| Blind PR: PR-HeldOut
(4 unseen PR, base 72.5) |
| M0M_{0} |
| 71.3 |
| −1.3-1.3 |
| −1.3-1.3 |
| −1.3-1.3 |
| 4/4 |
| +5.9+5.9 |
| 20.4 |
| MGreedyM_{Greedy} |
| 72.3 |
| −0.3-0.3 |
| 0.00.0 |
| 0.00.0 |
| 1/4 |
| −0.3-0.3 |
| 9.1 |
| MEBM_{EB} |
| 71.8 |
| −0.8-0.8 |
| −0.3-0.3 |
| −0.5-0.5 |
| 2/4 |
| +0.6+0.6 |
| 10.3 |
| Zero-Shot: IMO-Test
(3 IMO, base 53.2, 0 edits) |
| M0M_{0} |
| 54.7 |
| +1.4+1.4 |
| +1.4+1.4 |
| +1.4+1.4 |
| 3/3 |
| +3.3+3.3 |
| 39.4 |
| MGreedyM_{Greedy} |
| 52.7 |
| −0.6-0.6 |
| 0.00.0 |
| 0.00.0 |
| 2/3 |
| +1.6+1.6 |
| 31.7 |
| MEBM_{EB} |
| 56.7 |
| +3.4+3.4 |
| +1.7+1.7 |
| +2.5+2.5 |
| 2/3 |
| −1.4-1.4 |
| 30.0 |
Table 4: Meta-level evolution (EB-Meta, locked 3-LLM / 2-eval budget, 0 crashes/invalid outputs; Acc/FF in %, NN/LexL_{ex} in pp; M0M_{0} is Best-of-2). NdenN_{den} sets unchanged outputs to exact 0.00.0; NmodN_{mod} averages modified parents only. Evolved solely on 3 PR parents, MEBM_{EB} cuts LexL_{ex} of M0M_{0} by 90%90\% on unseen PR parents and leads every metric zero-shot on IMO-Test.

#### 5.3 Causal Dissection of Two-Ledger Repair

#### Paired Confirmation.

To isolate repair from search, we ran a pre-registered paired study on 40 Generation-1 Peer Review candidates sampled from 258 candidates with excess gain ≥4.0≥ 4.0 pp and excess loss ≥3.0≥ 3.0 pp on PR-MetaVal. Each Orig candidate received EB-Full (two-ledger statistics plus ≤6≤ 6 regressions, ≤3≤ 3 improvements), EB-Stats (examples withheld), and EB-Ver (EB-Full verified on PR-Val). On blind PR-HeldOut (0 invalid outputs; Table 3), EB-Full confirms both primary hypotheses: +2.3+2.3 pp accuracy (28W/1T/11L, 95% CI [+0.6,+4.0][+0.6,+4.0], pHolm=0.0113p_{Holm}=0.0113) and −20.7-20.7 pp loss cut (38W/1T/1L, pHolm<0.0001p_{Holm}<0.0001). Flip rates (22.9%22.9\%, 28.5%28.5\%) rule out reversion to S0S_{0}, and above-median excess loss (>23.0>23.0 pp, n=19n=19) gains +4.3+4.3 pp vs. +0.6+0.6 pp below median (n=21n=21; Appendix D).

#### Diagnostics vs. Exemplars.

Comparing EB-Full and EB-Stats tests adding item-level examples: EB-Stats reaches 71.0%71.0\% (+4.7+4.7 pp vs. Orig, 30W/4T/6L, p<0.0001p<0.0001; PR-Val 74.1%74.1\% vs. 73.6%73.6\%), beating EB-Full (68.7%68.7\%) by +2.3+2.3 pp (one-sided test for EB-Full >> EB-Stats, pHolm=0.9906p_{Holm}=0.9906). Because binary Peer Review candidates share one homogeneous bias (false accepts shifting accept/reject recall from 19.0%/99.0%19.0\%/99.0\% in S0S_{0} to 88.0%/44.0%88.0\%/44.0\%), two-ledger class statistics pinpoint the bias cleanly while six concrete manuscripts add slight conservatism (gain retention 46.7%46.7\% vs. 58.2%58.2\%; accept recall 49.0%49.0\% vs. 58.0%58.0\%). Both repair variants cut Loss sharply relative to Orig (from 27.5%27.5\% to 6.8%6.8\% and 8.4%8.4\%), motivating our meta-level study next.

#### 5.4 Meta-Level Evolution and Transfer (EB-Meta)

#### Training Evolution.

We run EB-Meta as a pilot probe evolving a domain-agnostic improver under the locked 3-LLM / 2-eval budget across 3 generations (2 meta-evaluations/generation) on 3 diverse PR parents (conservative 61.7%61.7\%, aggressive 69.0%69.0\%, strong 82.7%82.7\%) on PR-MetaVal. Figure 4(a) and Table 4 show meta-repair lifting proposals in Gen 1 (+1.2→+5.6+1.2+5.6 pp) and Gen 2 (+2.6→+5.6+2.6+5.6 pp), yielding MEBM_{EB} (85%85\% lower excess loss than M0M_{0}), while MGreedyM_{Greedy} peaks at +3.6+3.6 pp and stalls.

#### Blind In-Domain and Zero-Shot Transfer.

Frozen with zero edits, each improver runs blind on 4 unseen strong PR parents (PR-HeldOut) and 3 unseen four-class IMO parents (IMO-Test; Appendix C). On PR-HeldOut, M0M_{0} incurs +5.9+5.9 pp excess loss (including a +20.3+20.3 pp spike); both MEBM_{EB} (−90%-90\%) and MGreedyM_{Greedy} suppress damage, though MGreedyM_{Greedy} modifies only 1/4 parents (0.00.0 pp gain). On zero-shot IMO-Test, MEBM_{EB} leads every metric (56.7%56.7\% accuracy; +3.4+3.4 pp raw, +1.7+1.7 pp denoised, +2.5+2.5 pp across 2/2 modified parents: +2.0+2.0, +3.0+3.0 pp; Lex=−1.4L_{ex}=-1.4 pp, −1.0-1.0 pp modified), improving both weaker IMO parents while preserving the strongest parent that M0M_{0} degrades (−4.7-4.7 pp, Lex=+8.7L_{ex}=+8.7 pp), whereas MGreedyM_{Greedy} scores 0.00.0 pp modified (Lex=+2.0L_{ex}=+2.0 pp). Across one 3-generation run per arm on 7 blind parents, this probe offers mechanistic proof-of-concept explained below.

#### 5.5 Qualitative Analysis: Emergent Strategy

#### Meta-Regression Trigger.

In Generation 2 of EB-Meta, the proposal fixed the +31.0+31.0 pp excess-loss collapse of M0M_{0} on the aggressive parent (N:−8.0→+5.0N:-8.0+5.0 pp), yet the meta Error Book flagged a −18.0-18.0 pp regression on S0S_{0} (33/50 accepts missed), prompting meta-repair to separate biased parents from strong ones.

#### Emergent Dual-Channel Algorithm.

Audit confirms MEBM_{EB} (372 lines, importing only json and math, zero domain literals; Appendix E) invented three mechanisms: (i) a coverage_failure detector over env.task_spec["valid_labels"] flagging training accuracy <80.0%<80.0\%, class spread ≥60.0≥ 60.0 pp, and supported classes simultaneously ≤35.0%≤ 35.0\% and ≥90.0%≥ 90.0\%; (ii) risk-weighted scoring N−w​max⁡(0,Lex)N-w(0,L_{ex}) (w=0.65w=0.65 strong, 0.350.35 biased, 0.500.50 default) with gain-scaled excess-loss ceilings and parent fallback; and (iii) a dual-channel switch applying minimal repair to normal parents but restarting from the parent with a new structural hypothesis when coverage failure persists after Round 1. By contrast, MGreedyM_{Greedy} (253 lines) lacked this switch, explaining its passivity on biased PR and IMO parents.

### 6 Conclusion

We asked whether improving a self-modifying agent makes it better at improving itself, and showed via HyperAgents audits that evolved meta-agents improve asymmetrically: they strengthen targeting and Gain creativity while leaving collateral Loss uncontained. To close this gap without stalling exploration, we introduced ErrorBook-RSI, compiling parent–candidate regressions and gains into a two-ledger Error Book for targeted repair and noise-calibrated gating at both task and meta levels. On IMO-Reserve, EB-Task beats Greedy (MTM_{T} Loss matching the 10.7%10.7\% seed self-noise); on PR-Blind, it cuts 10-run Loss and beats loss-only gating on MTM_{T} accuracy; a pre-registered study (n=40n=40) confirms two-ledger Loss reduction; and EB-Meta cuts unseen Peer Review excess loss by nearly 90%90\% vs. M0M_{0} while transferring zero-shot to IMO-GradingBench. Reliable recursive self-improvement treats regression as a structured repair signal rather than a scalar filter, motivating longer-horizon and verifier-free two-ledger evolution.

### Limitations

Repeat evaluations of the same parent vary on both benchmarks, complicating single-run attribution of small accuracy shifts. In addition, constructing a two-ledger Error Book requires verifiable ground-truth labels or automated correctness checks to partition parent–candidate outcomes into regressions (ℛR) and preserved gains (ℐI). Extending regression-controlled recursive self-improvement to open-ended generative or interactive settings that lack objective verifiers remains an open scientific challenge for the community.

Our empirical evaluation spans two reasoning and judgment domains (olympiad proof grading and scientific manuscript review) and examines meta-level Error-Book evolution over a three-generation horizon with a fixed backbone pairing (gpt-6.1-sol and gpt-6-luna). Determining whether two-ledger meta-evolution sustains monotonic improvement over substantially longer horizons, across diverse open-weight model families, and within stateful multi-file software engineering or tool-use environments is an important direction for standardized multi-domain RSI benchmarks.
