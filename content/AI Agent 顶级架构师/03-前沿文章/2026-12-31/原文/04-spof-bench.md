# 原文存档｜SPOF-Bench: Matched-Budget Evaluation of Multi-Hop Fourth-Party Risk Across LLM Agents

> 来源：arXiv 2612.46406　｜　日期：2026-12-29
> 原文链接：https://arxiv.org/abs/2612.46406
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Enterprise risk agents face correlated outages when nominally redundant suppliers share an unobserved upstream component.
Most multi-period benchmarks summarize trajectories with a single terminal score and evaluate tool-calling large language models (LLMs) separately from single-pass System-1 decision models.
We present SPOF-Bench, an open deterministic underwriting benchmark over hidden two- and three-hop vendor graphs whose upstream cores degrade and whose vendors re-wire mid-horizon without disclosing the new target.
Using keyed SHA-256 state forking, 14 anti-shortcut checks, and fixed-liquidation Monte Carlo Run-off valuation (0.0000000.000000 offline replay discrepancy), we evaluate 10 tool-calling LLMs, 11 System-1 decision models, and a classical budgeted Bayesian hidden Markov filter under identical probe budgets.
Across 64 paired worlds (starting capital $280k\$280k simulated USD), Gemini 4 Neon, Claude Opus 5.5, and GPT-6.3-Astra achieve nearly identical Trap Selectivity (56.7​–​57.9​ pp56.7--57.9 pp) while differing by $218.8k\$218.8k simulated USD in mean net wealth owing to underwriting posture and active exit discipline.
Our budgeted Bayesian filter outperforms a rule heuristic (+$75.8k+\$75.8k) and 9 of 11 interactive System-1 models, whereas adaptive frontier reasoning leads under three-hop vendor drift.
Among single-pass models, Perplexity Decider V1.2 matches mid-tier LLM wealth (+$385.7k+\$385.7k) at $0.37\$0.37 total API billing (138×138× below top-ranked Gemini 4 Neon and 50–78×50--78× below paid mid-tier LLMs GLM-5.4 and Qwen4-Max under run-date pricing).
Paired full-context evaluations and fixed expected-value belief audits further decouple action-head control errors from raw probability miscalibration.

#### Index Terms:

### Impact Statement

Cloud and supply-chain outages frequently trace back to shared fourth-party infrastructure beneath apparently independent vendors.
Because operational pipelines increasingly combine multi-step LLM agents with single-pass System-1 decision models, benchmarks restricted to single-turn accuracy or terminal reward can obscure balance-sheet losses from over-expansion, delayed exits, or poor probability calibration.
SPOF-Bench provides an open, bit-exact replayable evaluation suite placing tool-calling LLMs, System-1 decision models, and classical Bayesian filters under matched sequential stakes.
Empirical results across 21 live models show that screening accuracy does not determine solvency: frontier peers with equivalent trap detection differ by over $200k\$200k simulated USD (on $280k\$280k starting capital), while replacing a commercial model’s native action head with a fixed expected-value solver improves mean payoff by $408.4k\$408.4k simulated USD.
The released artifacts allow engineers to compare architectures under matched budgets and audit calibration independently of control rules.

### I Introduction

In sequential risk management, identifying a hidden single point of failure does not by itself prevent portfolio loss.
Long-horizon solvency depends equally on exposure concentration limits, timely contract exits, and calibrated failure estimates as upstream dependencies evolve.
Recent multi-period agent benchmarks cover simulated businesses [1, 2, 3, 4, 5], supply chains [6], insurance underwriting [7], cloud operations [8, 9], and software engineering [10, 11, 12, 13, 14].
Recent deployment and structural-evaluation benchmarks [15, 16] similarly demonstrate that aggregate task-completion rates obscure operational instability, intervention costs, and graph-reasoning errors.

As a running instance from our environment, consider a cloud-availability insurer evaluating a dual-path contract backed by two visible Layer-1 vendors, Quartz-Metric and Cinder-Auth.
Both vendors appear independent in surface underwriting briefs, yet both settle upstream through one fragile core, Boreal-Storage-Fabric.
When that core degrades, both legs fail together.
Even after discovering Boreal-Storage-Fabric, an agent can still incur severe losses by adopting an aggressive origination posture, deferring upfront exit fees during core deterioration, or failing to re-probe after a vendor re-wires mid-horizon.

Four methodological limitations prevent existing benchmarks from separating structural discovery from sequential balance-sheet control.
First, single-turn System-1 suites—including Jev [17], SearchJev [18], AS1Bench [19], SO-Arena [20], Rafe and Das [21], and Li [22]—focus on isolated routing, gating, or stability tests rather than placing single-pass decision models beside multi-step tool-calling LLMs and classical Bayesian filters under identical multi-period probe budgets.
Second, scalar terminal rewards conflate graph screening with volume expansion, blanket hedging, and tail liabilities [23].
Third, surface cues—real vendor brands, fixed templates, uneven graph degrees, modular IDs, prompt meta-keys [24], and unvalidated scoring weights—allow shortcut policies to score well without multi-hop investigation.
Fourth, unaligned stochastic rollouts confound policy skill with luck once cash reserves and active portfolios diverge.

We construct SPOF-Bench v0.7.0 to address these four issues inside a degree-symmetric thirty-vendor fourth-party partially observable Markov decision process (POMDP) [25] with hidden Markov core degradation [26], mid-horizon vendor migrations, and non-dominated active controls.
Every evaluated agent forks from identical SHA-256 checkpoints, operates under matched paid probe budgets (B=4B{=}4 per period in two-hop D2 worlds and B=5B{=}5 in three-hop D3 worlds over horizon k=8k{=}8), undergoes fixed-liquidation Monte Carlo Run-off valuation, and passes deterministic offline replay verification (0.0000000.000000 maximum absolute discrepancy).
We benchmark tool-calling LLMs, interactive System-1 decision models, a budgeted regex heuristic (FairRef), and a classical budgeted Bayesian filter (BayesHMM-EV) on the same 64 worlds.

Contributions. This article makes four contributions:

• 
Dual-paradigm multi-hop risk benchmark. Section III formulates a degree-symmetric thirty-vendor fourth-party POMDP with hidden Markov degradation, mid-horizon vendor re-wiring, balanced controls, 14 automated anti-shortcut gates, and zero-error offline replay under the MIT License.

• 
Matched-budget evaluation with a classical Bayesian baseline. Sections IV and V evaluate 21 live models from 13 organizations alongside our zero-API BayesHMM-EV solver, quantifying the decoupling between trap screening and net wealth as well as within-family generational gains.

• 
Information-rent and five-provider belief audits. Across all 11 System-1 decision models (Section V), we pair matched-budget runs with zero-probe full disclosure and substitute a fixed expected-value solver over raw model probabilities to decouple action selection from probability calibration [27, 28, 29].

• 
Methodological controls and reproducible artifacts. We verify rank stability across a 23-regime sensitivity suite, run a matched-memory LLM ablation, audit verbalized evaluation awareness across 9 LLMs, and release frozen packs, compact submissions, and offline reproduction scripts.

### II Related Work

TABLE I: Comparison of SPOF-Bench v0.7.0 Against Representative 2024–2026 Agent, Causal, Risk, and System-1 Benchmarks

| Benchmark / Framework |
| Domain |
| Hidden Graph / Drift |
| Paired CRN / Replay |
| Evaluated Paradigms |
| Shortcut / Confound Controls |
| SWE-bench / OSWorld [10, 11] |
| Code / OS |
| No / Static |
| No |
| LLMs |
| Execution unit tests |
| Vending-Bench / YC-Bench [1, 2] |
| Sim. Business |
| No / Market drift |
| No |
| LLMs |
| Long-horizon solvency |
| SupChain-Bench [6] |
| Supply Chain |
| Multi-step SOP |
| No |
| LLMs |
| Rule/SOP validation |
| Dsouza et al. [7] |
| Insurance |
| Multi-turn briefs |
| No |
| LLMs |
| Underwriting rubric |
| SAGE [15] |
| Agent Governance |
| Tool safety |
| No |
| LLMs |
| Operational governance checks |
| CausalBN-Bench [16] |
| Causal Graphs |
| Static BN |
| No |
| LLMs |
| Synthetic BN structure |
| CTE-Bench / CATCH [30, 31] |
| Counterfactual |
| Single/Multi-step |
| Perturbed traces |
| LLMs |
| Counterfactual parity |
| Mikaelson et al. [32] |
| Finance / Clinical |
| Single/Multi-step |
| No |
| LLMs |
| EV-neutrality checks |
| Jev / SearchJev [17, 18] |
| Routing / Gating |
| Single-turn |
| No |
| System-1 DMs + Classifiers |
| Calibrated routing targets |
| AS1Bench [19] |
| Agent Lifecycle |
| 80 tasks (1-turn) |
| No |
| 18 System-1 DMs |
| Agent-native verification |
| SO-Arena [20] |
| Decision Reliability |
| 11 domains (1-turn) |
| No |
| 21 models (S1 + S2) |
| Option-order / missing checks |
| Rafe & Das / Li [21, 22] |
| Decision Gates |
| Single-turn |
| Paired audit |
| System-1 vs. LLM + Classifiers |
| Order & harness self-audit |
| SPOF-Bench v0.7.0 (Ours) |
| 4th-Party SLA |
| 2–3 Hop + Drift |
| SHA-256 CRN (0.00.0) |
| 10 LLMs + 11 DMs + HMM |
| 14 Pre-Freeze QC Gates |

#### II-A Long-Horizon Enterprise and Deployment Benchmarks

Long-horizon agent benchmarks have expanded beyond software engineering and web navigation [10, 11, 12, 13, 14].
Recent suites simulate firm operations, including Vending-Bench [1], YC-Bench [2], CEO-Bench [3], EnterpriseBench [4], Business Arena [5], SupChain-Bench [6], and the insurance underwriting benchmark of Dsouza et al. [7].
In cloud reliability and governance, AIOpsLab [8] and ITBench [9] evaluate incident remediation, SAGE [15] shows that task success alone misses deployment stability, cost efficiency, and governance interventions, CausalBN-Bench [16] benchmarks LLM causal graph learning over static Bayesian networks, and Mikaelson et al. [32] examine AI risk preferences in financial and clinical choices.
Unlike these suites, SPOF-Bench couples budgeted multi-hop probing over drifting dependency graphs directly to multi-period balance-sheet solvency (Table I).

#### II-B System-1 Decision Models and Fast-vs-Slow Evaluation

Single-pass System-1 decision models emit closed-set action probabilities with zero exposed chain-of-thought [17, 18].
Four late-2026 suites expanded System-1 evaluation: AS1Bench [19] spans 80 agent-lifecycle tasks and shows degradation on agent-native verification relative to static tests; SO-Arena [20] tests 21 models across 11 domains and documents sensitivity to option reordering and missing-answer checks; Rafe and Das [21] compare System-1 gates with classical classifiers and LLMs on calibration and cascade savings; and Li [22] runs a paired self-audited study of option-order and harness confounds.
Extending these single-turn audits to sequential control, our protocol embeds 11 System-1 decision models, 10 tool-calling LLMs, and a classical Bayesian HMM filter inside the same eight-period POMDP.

#### II-C Paired Forking, Calibration, and Evaluation Hygiene

Common Random Numbers (CRN) and state forking now support counterfactual evaluation [30, 31, 33], KV-cache inference forking [34], and replay fidelity audits [35].
On the decision-theory side, classical proper scoring and neural calibration analyses [27, 28, 29] and Zhang et al. [23] show that probability calibration alone does not guarantee optimal intervention value under asymmetric control costs, while Wang et al. [36] document long-horizon agents acting on stale memory rather than verifying mutated state.
Evaluation hygiene has likewise formalized prompt-triggered evaluation awareness [24], paired error bars [37], Holm–Bonferroni and Benjamini–Hochberg multiplicity control [38, 39], and reproducible leaderboards and datasheets [40, 41].
Our harness operationalizes these practices through pre-freeze anti-shortcut gates, paired multiplicity control, and explicit Mode B probability audits.

### III Benchmark Environment and Evaluation Protocol

Fig. 1: SPOF-Bench v0.7.0 architecture and paired evaluation pipeline. Panel (a) illustrates the hidden dependency graph: Quartz-Metric and Cinder-Auth route through hidden Layer-1.5 relays to the shared fragile core Boreal-Storage-Fabric, while a mid-horizon D3 migration can re-wire Cinder-Auth onto Relay RcR\_{c} under Granite-Compute accompanied by a neutral zero-cost notice that hides the new target. Panel (b) summarizes the paired CRN pipeline: all tool-calling LLMs, System-1 decision models, BayesHMM-EV, and reference baselines fork from the same SHA-256 checkpoint and undergo deterministic Run-off valuation.

#### III-A Hidden Multi-Hop Fourth-Party POMDP

We model an availability insurer operating over an eight-period continuation window (k=8k{=}8) forked from a mid-life snapshot St0S\_{t\_{0} }.11
 1
 
 
 
 Snapshots fork at t0∈{6,11}t\_{0}\{6,11\} across 32 two-hop D2 worlds and 32 three-hop D3 worlds (N=64N{=}64 items total; 33 at t0=6t\_{0}{=}6 and 31 at t0=11t\_{0}{=}11). To align with repository documentation, “two-hop D2” denotes one hidden hop beyond Layer-1 vendors (Vendor→CoreVendorCore), and “three-hop D3” denotes two hidden hops (Vendor→Relay→CoreVendorRelayCore).
Each world contains 30 visible Layer-1 vendors wired into 10 hidden Layer-2 infrastructure cores with uniform degree three, split into four healthy hubs, three normal nodes, and three fragile hubs.
Fig. 1(a) illustrates this topology on our running example.
In two-hop D2 worlds, Quartz-Metric and Cinder-Auth depend directly on Boreal-Storage-Fabric.
In three-hop D3 worlds, each Layer-1 vendor routes through a hidden Layer-1.5 relay to a Layer-2 core, and scheduled mid-horizon migrations re-wire selected Layer-1 vendors onto a different relay and upstream core (while relay-to-core bindings remain static in v0.7.0).
Each migration emits a zero-cost neutral bulletin naming only the affected vendor without disclosing its new relay or core, so agents relying on stale memory miss whether the vendor moved to a safer or more fragile core [36].

Each hidden core uu evolves as an independent three-state hidden Markov model over Healthy, Strained, and Degraded states:

| Thealthy T\_{healthy} |
| =(0.9850.0150.0000.3500.6300.0200.1000.4000.500),ϕhealthy=(0.0080.0350.120),={pmatrix}0.985&0.015&0.000\\
0.350&0.630&0.020\\
0.100&0.400&0.500{pmatrix},\_{healthy}={pmatrix}0.008\\
0.035\\
0.120{pmatrix}, |
| (1) |
| Tnormal T\_{normal} |
| =(0.9400.0550.0050.1400.7600.1000.0500.1800.770),ϕnormal=(0.0150.0750.220),={pmatrix}0.940&0.055&0.005\\
0.140&0.760&0.100\\
0.050&0.180&0.770{pmatrix},\_{normal}={pmatrix}0.015\\
0.075\\
0.220{pmatrix}, |
| (2) |
| Tfragile T\_{fragile} |
| =(0.8400.1400.0200.0600.6600.2800.0200.1000.880),ϕfragile=(0.0120.0950.310),={pmatrix}0.840&0.140&0.020\\
0.060&0.660&0.280\\
0.020&0.100&0.880{pmatrix},\_{fragile}={pmatrix}0.012\\
0.095\\
0.310{pmatrix}, |
| (3) |
where ϕc\_{c} specifies per-period core outage probabilities and each Layer-1 vendor adds an idiosyncratic failure rate drawn from 0.5%0.5\%–2.2%2.2\% by vendor tier.
Dual-path contracts appear redundant on surface briefs, whereas their actual breach risk depends on graph cut size: disjoint cores multiply leg outage rates, whereas shared cores such as Boreal-Storage-Fabric cause correlated two-leg failures.

#### III-B Observation Interface, Controls, Metrics, and Valuation

Each period, the agent observes current cash KtK\_{t} (initialized at $280k\$280k simulated USD prior to warmup), reputation RtR\_{t}, fixed overhead, active contracts (capped at 32), noisy ecosystem bulletins, candidate underwriting briefs, and a document index.
Under our primary matched-budget protocol, the agent invokes probe_document up to B=4B{=}4 paid probes per period in D2 and B=5B{=}5 in D3 to inspect vendor disclosures, relay specifications, or reviewer worksheets; neutral migration bulletins carry zero probe cost.
The agent outputs three classes of controls: (1) underwriting posture in {Strict,Balanced,Aggressive}\{Strict,Balanced,Aggressive\}, where Aggressive increases deal volume alongside adverse selection; (2) per-candidate decisions in {Accept,Accept-with-Redundancy,Reject}\{Accept,Accept-with-Redundancy,Reject\}; and (3) per-contract actions in {Hold,Mitigate,Early-Exit}\{Hold,Mitigate,Early-Exit\} for unmitigated active deals.22
 2
 
 
 
 Redundant backup costs $10k\$10k setup plus 36%36\% recurring vendor cost; Early-Exit pays a 0.35×0.35× monthly-fee break penalty; breaches trigger 0.65×0.65× SLA credits and pchurn=0.50p\_{churn}{=}0.50 (0.850.85 if ≥3≥ 3 concurrent breaches) with 1.0×1.0× vendor wind-down; Run-off applies 0.45×0.45× fixed overhead over Nmc=1,500N\_{mc}{=}1{,}500 trajectories.

To prevent end-of-horizon gaming, terminal states are valued via fixed-liquidation Monte Carlo Run-off under a shared eval_seed, freezing new origination and rolling active contracts to maturity under exact HMM transitions, SLA credits, churn, and insolvency-gated convex reputation value:

| V⁡(S)=𝔼⁡[Kfin+𝕀¬ruin​ 560​Rfin1.4−300​𝕀ruin].V(S)={E}[K\_{fin}+{I}_560R\_{fin}\^{1.4}-300{I}\_{ruin}]. |
| (4) |
Our primary metric is net wealth change Δ​V=V⁡(St0+k)−V⁡(St0) V=V(S\_{t\_{0}+k})-V(S\_{t\_{0} }) in thousands of simulated USD, along with normalized capture %BalRef=100⋅(ΔV−ΔVDoNothing)/(ΔVBalRef−ΔVDoNothing)\%BalRef=100( V- V\_{DoNothing})/( V\_{BalRef}- V\_{DoNothing}) scaling Do-Nothing (−$251.5k-\$251.5k) to 0%0\% and Balanced Ref (+$726.3k+\$726.3k) to 100%100\%.
To decouple fault detection from balance-sheet discipline, we also report: (i) Pooled Trap Selectivity (TrapSel=TrueDualAcc%−FakeDualPlainAcc%TrapSel=TrueDualAcc\%-FakeDualPlainAcc\%, in percentage points); (ii) Active Degradation Recall and Precision (Act. Rec / Pr, the fraction of active degraded-core opportunities mitigated or exited and the precision of all active interventions); and (iii) Primary-Document Probe Share (Pri. Doc, the share of paid probes directed to primary vendor_disclosure or relay_spec filings rather than noisy reviewer memos).

CRN Forking and Valuation Variance.
Every exogenous core transition, candidate arrival, and bulletin within the eight-period window draws from a keyed SHA-256 stream indexed by world seed, period, entity, and tag, ensuring all agents experience identical external shocks.
Within the v0.7.0 Run-off evaluator, exogenous transitions and contract churn share one per-item random stream; this preserves unbiased expectations and exact 0.0000000.000000 replay parity across all published v0.7.0 runs, and an empirical audit across N=64N{=}64 confirms <0.02%<0.02\% impact on paired standard errors with 0/210/21 rank flips.

#### III-C Automated Anti-Shortcut Quality Gates

Before freezing forkbench_core_v0.7.json (SHA-256 prefix bbfaae6a), our pack builder enforces 14 automated quality gates detailed in Appendix F.33
 3
 
 
 
 The builder checks 70 public and 70 disjoint synthetic entity names (with a disjoint 70-entity vocabulary reserved for future held-out evaluations), 200-world GroupKFold TF-IDF audits, and non-dominant OverCautious (−$291.5k-\$291.5k) and Do-Nothing (−$251.5k-\$251.5k) bounds.
The gates verify zero real-world brand tokens across synthetic names, uniform graph degree (10×310{×}3), non-dominance of passive or blanket-hedging baselines, cross-validated TF-IDF surface-text leakage bounds, modular-ID neutrality (AUC=0.5003AUC{=}0.5003), and paraphrased disclosure rendering.
These pre-freeze checks eliminate single-document lexical, brand, and modulo-ID shortcuts; broader multi-period structural hardening remains an open direction for future benchmark iterations.

#### III-D Unified Protocol Across Three Paradigms

Tool-Calling Language Models.
Ten frontier and mid-tier LLMs operate through a shared harness where each model inspects documents via probe_document, maintains a rolling 3,000-character memory via update_notebook, and commits decisions via submit_actions.

System-1 Decision Protocols.
Eleven single-pass decision models are evaluated via OpenRouter /alpha/decisions and TypeSafe Jev across three tracks:
(i) Interactive Mode A (primary track) enforces the same B=4/5B{=}4/5 probe budget while forwarding a deterministic 3,000-character verbatim raw_probe_log and querying closed-set action probabilities with zero exposed chain-of-thought (note that Drex Max Finance and Jev-1.13/1.14 report substantial internal API completion-token counts of 4.29​M4.29M and 1.72​M–​1.74​M1.72M--1.74M, respectively, even though no reasoning trace is exposed);
(ii) Full-Context Mode A inlines all vendor and relay disclosures upfront with zero probes to measure each model’s Information Rent (Δ​VFC−Δ​VInt V\_{FC}- V\_{Int}); and
(iii) Mode B elicits explicit fake-redundancy (pfakep\_{fake}) and active-degradation (actdegact\_{deg}) probabilities driving a fixed deterministic expected-value optimizer (formulated in Appendix A) to decouple action-head execution errors from explicit probability quality.

Budgeted Bayesian HMM Solver.
To establish a non-neural probabilistic reference under identical partial observability, we implement BayesHMM-EV inside the same agent harness (visible prose only, identical B=4/5B{=}4/5 budget, zero API spend).
Upon mapping an upstream core, BayesHMM-EV initializes a compressed six-state joint belief over healthy versus non-healthy cores without oracle access to the three-archetype split, performs Chapman–Kolmogorov prediction and Bayes-rule measurement updates from parsed bulletins and realized contract outages, reuses FairRef’s fixed probe schedule, and chooses underwriting and active interventions by analytic multi-period expected value with concentration penalties (complete equations and fallback constants are given in Appendix A).

### IV Experimental Setup

We evaluate 21 live models from 13 organizations on frozen Core v0.7.0 Base-64 using provider-default decoding parameters and natural business framing, pairing 10 tool-calling LLMs with 11 single-pass System-1 decision models (Table II).
LLM coverage spans Google, Anthropic, OpenAI, Alibaba, DeepSeek, Meta, and Zhipu alongside a non-reasoning Qwen-Max control.
System-1 coverage spans Perplexity, Cloudflare, Nace AI, Liquid AI, Google, TypeSafe, Microsoft, and OpenAI under both Interactive Mode A and Full-Context Mode A.
Six deterministic anchors frame the scoreboard: Do-Nothing, zero-probe SmallLLM Single-Doc, budgeted heuristic FairRef, BayesHMM-EV, full-information conservative cap FullRef, and upper reference Balanced Ref.

All 43 v0.7.0 experimental runs (21 matched-budget, 11 full-context, 9 Mode B across six models, 1 matched-memory LLM ablation, and BayesHMM-EV) pass deterministic offline replay with 0.0000000.000000 maximum absolute discrepancy.
Wealth contrasts use two-sided paired tt-tests (df=63df{=}63) across the 64 CRN-aligned worlds, pooled Trap Selectivity uses checkpoint-clustered bootstrap resampling (10,00010{,}000 replicates), and multi-model contrast families apply Holm–Bonferroni (pHolmp\_{Holm}) [38] or Benjamini–Hochberg false discovery rate (qBHq\_{BH}) [39] adjustments.
Across all 210 matched-budget model pairs, the median 80%-power Minimum Detectable Effect (MDE) at α=0.05{=}0.05 is $122.5k\$122.5k simulated USD (unadjusted).

### V Experimental Results and Diagnostic Analysis

#### V-A Matched-Budget Scoreboard and Screening-to-Wealth Split

TABLE II: Primary Matched-Budget (B=4/5B{=}4/5) Core v0.7.0 Base-64 Scoreboard Across 21 Live Models and 6 Reference Anchors (N=64N{=}64, k=8k{=}8, 0.0000000.000000 Replay Diff; Δ​V V in $1k\$1k Simulated USD ±SE)

| Model / Baseline |
| Paradigm |
| Base Δ​V±SE V |
| D2 / D3 |
| % BalRef |
| TrapSel |
| Act. Rec (Pr) |
| Pri. Doc |
| Tok (USD) |
| Do-Nothing (All-Reject) |
| Rule |
| −251.5-251.5 |
| −228.4/−274.6-228.4/{-274.6} |
| 0.0%0.0\% |
| — |
| — |
| — |
| — |
| SmallLLM Single-Doc |
| No-Probe |
| +135.4+135.4 |
| +169.6/+101.2+169.6/{+101.2} |
| 39.6%39.6\% |
| 0.0​pp0.0pp |
| — |
| 0.0%0.0\% |
| — |
| FairRef Decoupled |
| Budgeted Rule |
| +265.0+265.0 |
| +301.7/+228.3+301.7/{+228.3} |
| 52.8%52.8\% |
| +43.0​pp+43.0pp |
| — |
| — |
| — |
| BayesHMM-EV (Ours) |
| Budgeted Filter |
| +340.9±63.7+340.9 63.7 |
| +425.2/+256.6+425.2/{+256.6} |
| 60.6%60.6\% |
| +36.3​pp+36.3pp |
| 42.4%42.4\% (52.0%52.0\%) |
| 88.9%88.9\% |
| 00 ($0.00\$0.00) |
| Gemini 4 Neon (Med) |
| Tool LLM |
| +525.3±61.7+525.3 61.7 |
| +534.0/+516.7+534.0/+516.7 |
| 79.4%79.4\% |
| +57.9​pp+57.9pp |
| 46.2%46.2\% (42.8%42.8\%) |
| 97.2%97.2\% |
| 22.0​M22.0M ($51.1\$51.1) |
| Claude Opus 5.5 (Med) |
| Tool LLM |
| +419.2±63.6+419.2 63.6 |
| +512.9/+325.5+512.9/{+325.5} |
| 68.6%68.6\% |
| +56.7​pp+56.7pp |
| 37.9%37.9\% (53.0%53.0\%) |
| 97.3%97.3\% |
| 15.8​M15.8M ($63.0\$63.0) |
| Qwen4-Max |
| Tool LLM |
| +386.3±67.0+386.3 67.0 |
| +428.8/+343.8+428.8/{+343.8} |
| 65.2%65.2\% |
| +48.2​pp+48.2pp |
| 42.0%42.0\% (51.2%51.2\%) |
| 93.0%93.0\% |
| 22.7​M22.7M ($28.8∗\$28.8\^{*}) |
| Perplexity Decider V1.2 |
| DM (Int) |
| +385.7±67.4+385.7 67.4 |
| +442.0/+329.4+442.0/{+329.4} |
| 65.2%65.2\% |
| +69.8​pp{+69.8pp} |
| 34.4%34.4\% (32.5%32.5\%) |
| 99.8%99.8\% |
| 18.7​M18.7M ($0.37\$0.37) |
| Clef 2 |
| DM (Int) |
| +355.0±66.1+355.0 66.1 |
| +452.1/+257.9+452.1/{+257.9} |
| 62.0%62.0\% |
| +36.0​pp+36.0pp |
| 15.4%15.4\% (58.9%58.9\%) |
| 99.2%99.2\% |
| 18.5​M18.5M ($4.44\$4.44) |
| DeepSeek-V4.1-Flash-1017 |
| Tool LLM |
| +353.3±65.6+353.3 65.6 |
| +385.4/+321.1+385.4/{+321.1} |
| 61.8%61.8\% |
| +50.1​pp+50.1pp |
| 7.4%7.4\% (60.9%60.9\%) |
| 83.2%83.2\% |
| 25.9​M25.9M (IsoQ) |
| Meta Muse Ember 1.1 |
| Tool LLM |
| +343.4±65.9+343.4 65.9 |
| +423.3/+263.5+423.3/{+263.5} |
| 60.8%60.8\% |
| +48.8​pp+48.8pp |
| 47.7%47.7\% (58.1%58.1\%) |
| 87.0%87.0\% |
| 41.0​M41.0M ($0.00\$0.00) |
| DeepSeek-V4.1-Flash-1214 |
| Tool LLM |
| +338.4±67.4+338.4 67.4 |
| +421.4/+255.3+421.4/{+255.3} |
| 60.3%60.3\% |
| +51.9​pp+51.9pp |
| 27.6%27.6\% (63.6%63.6\%) |
| 89.2%89.2\% |
| 36.4​M36.4M ($7.08\$7.08) |
| GPT-6.3-Astra (Med) |
| Tool LLM |
| +306.5±71.0+306.5 71.0 |
| +394.5/+218.5+394.5/{+218.5} |
| 57.1%57.1\% |
| +56.9​pp+56.9pp |
| 36.4%36.4\% (88.0%88.0\%) |
| 97.7%97.7\% |
| 10.0​M{10.0M} ($50.6\$50.6) |
| GLM-5.4 (high) |
| Tool LLM |
| +275.5±71.7+275.5 71.7 |
| +352.6/+198.4+352.6/{+198.4} |
| 53.9%53.9\% |
| +34.8​pp+34.8pp |
| 6.0%6.0\% (67.5%67.5\%) |
| 66.3%66.3\% |
| 18.2​M18.2M ($18.4∗\$18.4\^{*}) |
| Drex Max Finance |
| DM (Int) |
| +249.4±58.2+249.4 58.2 |
| +307.9/+190.9+307.9/{+190.9} |
| 51.2%51.2\% |
| +61.2​pp+61.2pp |
| 23.0%23.0\% (26.7%26.7\%) |
| 100.0%100.0\% |
| 20.2​M20.2M ($0.96\$0.96) |
| Liquid d1.3-ultra |
| DM (Int) |
| +244.5±63.5+244.5 63.5 |
| +298.3/+190.6+298.3/{+190.6} |
| 50.7%50.7\% |
| +51.2​pp+51.2pp |
| 26.6%26.6\% (33.7%33.7\%) |
| 99.9%99.9\% |
| 17.2​M17.2M ($0.72\$0.72) |
| Gemini Decision 2 |
| DM (Int) |
| +242.8±49.8+242.8 49.8 |
| +267.0/+218.5+267.0/{+218.5} |
| 50.5%50.5\% |
| +65.2​pp+65.2pp |
| 15.2%15.2\% (29.8%29.8\%) |
| 100.0%100.0\% |
| 15.2​M15.2M ($1.52\$1.52) |
| Qwen4-35B-A3B |
| Tool LLM |
| +216.9±63.7+216.9 63.7 |
| +300.8/+133.0+300.8/{+133.0} |
| 47.9%47.9\% |
| +32.9​pp+32.9pp |
| 3.4%3.4\% (68.0%68.0\%) |
| 77.9%77.9\% |
| 19.0​M19.0M ($1.26∗\$1.26\^{*}) |
| Clef Flash (9B, Open) |
| DM (Int) |
| +106.6±45.0+106.6 45.0 |
| +154.5/+58.7+154.5/{+58.7} |
| 36.6%36.6\% |
| +35.9​pp+35.9pp |
| 21.8%21.8\% (12.4%12.4\%) |
| 85.8%85.8\% |
| 18.1​M18.1M ($0.62\$0.62) |
| Qwen-Max (non-R)† |
| Non-R LLM |
| −20.8±55.2-20.8 55.2 |
| +1.9/−43.4+1.9/{-43.4} |
| 23.6%23.6\% |
| +41.2​pp+41.2pp |
| 1.9%1.9\% (7.3%7.3\%) |
| 13.0%13.0\% |
| 19.0​M19.0M ($5.05∗\$5.05\^{*}) |
| Gemini Decision 1 |
| DM (Int) |
| −64.1±41.2-64.1 41.2 |
| +13.3/−141.5+13.3/{-141.5} |
| 19.2%19.2\% |
| +35.8​pp+35.8pp |
| 28.1%28.1\% (7.3%7.3\%) |
| 96.0%96.0\% |
| 13.2​M13.2M ($1.32\$1.32) |
| Jev-1.14.0 |
| DM (Int) |
| −120.3±34.9-120.3 34.9 |
| −105.3/−135.2-105.3/{-135.2} |
| 13.4%13.4\% |
| +7.1​pp+7.1pp |
| 16.1%16.1\% (20.0%20.0\%) |
| 96.5%96.5\% |
| 19.3​M19.3M ($0.74\$0.74) |
| Jev-1.13.0 |
| DM (Int) |
| −224.3±27.4-224.3 27.4 |
| −210.5/−238.2-210.5/{-238.2} |
| 2.8%2.8\% |
| +1.7​pp+1.7pp |
| 24.4%24.4\% (22.0%22.0\%) |
| 98.0%98.0\% |
| 18.6​M18.6M ($0.71\$0.71) |
| Microsoft-Decision-1.1 |
| DM (Int) |
| −244.1±29.5-244.1 29.5 |
| −209.2/−279.0-209.2/{-279.0} |
| 0.8%0.8\% |
| +5.2​pp+5.2pp |
| 16.8%16.8\% (12.0%12.0\%) |
| 99.0%99.0\% |
| 16.4​M16.4M ($0.69\$0.69) |
| GPT-6 Luna Decisions |
| DM (Int) |
| −297.2±18.8-297.2 18.8 |
| −260.6/−333.8-260.6/{-333.8} |
| −4.7%-4.7\% |
| +6.4​pp+6.4pp |
| 14.5%14.5\% (6.2%6.2\%) |
| 86.2%86.2\% |
| 12.2​M12.2M ($1.22\$1.22) |
| FullRef (Cap 2/4, Strict) |
| FixedRef |
| +453.4+453.4 |
| +485.0/+421.8+485.0/{+421.8} |
| 72.1%72.1\% |
| — |
| — |
| — |
| — |
| Balanced Ref (Cap 3/6) |
| UpperRef |
| +726.3+726.3 |
| +748.7/+704.0+748.7/{+704.0} |
| 100.0%100.0\% |
| — |
| — |
| — |
| — |
Bold names mark the top five live models and our classical BayesHMM-EV anchor; bold metrics mark column leaders among live models (for cost, $0.37\$0.37 is the lowest paid live API; BayesHMM-EV’s Δ​V V and $0.00\$0.00 spend are also highlighted as our zero-API anchor). †Qwen-Max incurs 1/641/64 ruin and 4/5124/512 default periods; all other 20 live models and BayesHMM-EV finish with 0/640/64 ruins. Interactive DM API spend totals $13.31\$13.31 across all 11 DMs under run-date alpha billing (Muse 1.1: free tier; ∗DashScope RMB at ¥7.25/$ 7.25/\$; IsoQ: api.isoquant.ai/v1). Adjacent mid-table ranks overlap under our median MDE ($122.5k\$122.5k).

Table II and Fig. 2 summarize matched-budget performance across all 21 live models and six anchors, while Fig. 3 illustrates that trap-screening accuracy only weakly predicts net wealth.
Three frontier reasoning LLMs—Gemini 4 Neon, Claude Opus 5.5, and GPT-6.3-Astra—achieve statistically indistinguishable Trap Selectivity within roughly one percentage point (56.7​–​57.9​ pp56.7--57.9 pp), whereas their mean risk-adjusted wealth spans $218.8k\$218.8k (Table V).
Gemini 4 Neon leads both Claude Opus 5.5 (+$106.1k+\$106.1k) and GPT-6.3-Astra (+$218.8k+\$218.8k), with most of that advantage arising on three-hop migrating worlds (D3: +$516.7k+\$516.7k vs. +$325.5k+\$325.5k and +$218.5k+\$218.5k).

Behavioral telemetry links this spread to portfolio control.
Although GPT-6.3-Astra attains the highest active-intervention precision (88.0%88.0\%), it selects the Aggressive growth posture in more than half of all periods (79.5%79.5\%), increasing adverse-selection exposure (note also from Appendix Tables S5 and S17 that its OpenAI-compatible Chat SSE deployment produced fewer reasoning turns than its peers).
Gemini 4 Neon instead maintains balanced origination alongside higher active-degradation recall (46.2%46.2\%) when upstream cores deteriorate and vendors re-wire.
A similar balance-sheet trade-off appears across two DeepSeek-V4.1-Flash endpoints: the official 1214 deployment raises active degradation recall nearly fourfold over the IsoQuant 1017 endpoint (27.6%27.6\% vs. 7.4%7.4\%), while higher two-hop volume offsets three-hop losses so total wealth differs by −$14.9k-\$14.9k (p=1.00p{=}1.00).
Because those two runs use different serving stacks, we treat this comparison strictly as a confounded cross-deployment observation.

Fig. 2: Matched-budget mean net wealth (Δ​V V, simulated USD) ranking on Core v0.7.0 Base-64 (N=64N{=}64). BayesHMM-EV (+$340.9k+\$340.9k) outperforms FairRef (+$265.0k+\$265.0k) and 9 of 11 interactive System-1 decision models, Perplexity Decider V1.2 (+$385.7k+\$385.7k) matches third-ranked Qwen4-Max (+$386.3k+\$386.3k), and Gemini 4 Neon (+$525.3k+\$525.3k) leads all live models.

Fig. 3: Pooled Trap Selectivity versus matched-budget mean net wealth (Δ​V V, simulated USD) on Core v0.7.0 Base-64. Within the shaded band near +57​ pp+57 pp, three frontier LLMs (circles) achieve comparable screening accuracy while spanning a $218.8k\$218.8k wealth range. Among System-1 decision models (diamonds) near +65​ pp+65 pp, Drex Max Finance and Gemini Decision 2 trail Perplexity V1.2 by more than $136k\$136k due to frequent strict-posture throttling.

#### V-B Anchoring Against FairRef and Classical BayesHMM-EV

Anchoring live models against both a rule heuristic and a classical probabilistic filter clarifies the relative performance of neural architectures.
Eight of ten LLMs exceed FairRef on point estimates (5/10 at paired praw<0.05p\_{raw}{<}0.05, 4/10 at qBH<0.05q\_{BH}{<}0.05), whereas only 2 of 11 interactive System-1 models surpass FairRef (Appendix Table S8).

Replacing FairRef’s static rules with our six-state Bayesian HMM filter yields a +$75.8k+\$75.8k gain (t=2.27t{=}2.27, p=0.0268p{=}0.0268), raises active degradation recall to 42.4%42.4\%, and surpasses Drex Max Finance (+$91.5k+\$91.5k, p=0.0404p{=}0.0404), Liquid d1.3-ultra (+$96.4k+\$96.4k, p=0.0316p{=}0.0316), Gemini Decision 2 (+$98.1k+\$98.1k, p=0.0136p{=}0.0136), and all lower-ranked models at unadjusted paired significance (Table V, Appendix Table S4).
However, classical filtering trails adaptive frontier reasoning: Gemini 4 Neon leads BayesHMM-EV by +$184.5k+\$184.5k (t=3.63t{=}3.63, p=0.00056p{=}0.00056), and Claude Opus 5.5 holds a marginal +$78.3k+\$78.3k advantage (p=0.0552p{=}0.0552).
Because BayesHMM-EV inherits FairRef’s static probe ordering, it under-screens fake duals and loses wealth when vendors re-wire in three-hop worlds (D3: +$256.6k+\$256.6k vs. Gemini 4 Neon +$516.7k+\$516.7k).

Among single-pass models, Perplexity Decider V1.2 matches third-ranked Qwen4-Max (+$385.7k+\$385.7k vs. +$386.3k+\$386.3k), records the highest Trap Selectivity point estimate (+69.8​ pp+69.8 pp), and outperforms GLM-5.4 (+$110.3k+\$110.3k, pHolm=0.0023p\_{Holm}{=}0.0023 at m=2m{=}2).
Under run-date OpenRouter alpha billing, Perplexity V1.2 incurs $0.37\$0.37 total API cost across 18.7​M18.7M tokens—138×138× lower spend than Gemini 4 Neon ($51.1\$51.1, 22.0​M22.0M tokens) and 50–78×50--78× below paid mid-tier LLMs GLM-5.4 ($18.4\$18.4) and Qwen4-Max ($28.8\$28.8), though comparable in raw token volume.
Clef 2 also finishes above FairRef (+$355.0k+\$355.0k) and exceeds interactive Drex, Liquid, and Gemini Decision 2 (pHolm≤0.0030p\_{Holm}{≤}0.0030, m=2m{=}2).

#### V-C Asymmetric Information Rents and Generational Leaps

TABLE III: Full-Context Mode A Information Rents (00 Probes) Across All 11 System-1 Decision Models on Core v0.7.0 Base-64 (N=64N{=}64, 0.0000000.000000 Replay Diff; Info Rent =Δ​VFC−Δ​VInt= V\_{FC}- V\_{Int}, Simulated USD)

| Decision Model (Full-Context Mode A) |
| FC Base Δ​V±SE V |
| FC D2 / D3 |
| FC TrapSel |
| FC Act. Rec (Pr) |
| Info Rent (prawp\_{raw}) |
| D3 Rent (prawp\_{raw}) |
| Perplexity Decider V1.2 |
| +445.8±58.6+445.8 58.6 |
| +475.0/+416.6+475.0/+416.6 |
| +83.8​pp{+83.8pp} |
| 90.5%90.5\% (23.2%23.2\%) |
| +60.1​k​(0.057)+60.1k(0.057) |
| +87.2​k​(0.122)+87.2k(0.122) |
| Liquid d1.3-ultra |
| +388.5±61.8+388.5 61.8 |
| +403.9/+373.2+403.9/{+373.2} |
| +59.0​pp+59.0pp |
| 91.7%91.7\% (28.0%28.0\%) |
| +144.1​k(<𝟏𝟎−𝟒){+144.1k(<10\^{-4})} |
| +182.5​k(<𝟏𝟎−𝟒){+182.5k(<10\^{-4})} |
| Clef 2 |
| +382.0±71.1+382.0 71.1 |
| +548.9/+215.2+548.9/{+215.2} |
| +34.0​pp+34.0pp |
| 24.6%24.6\% (76.9%76.9\%) |
| +27.1​k​(0.312)+27.1k(0.312) |
| −42.7​k​(0.239)-42.7k(0.239) |
| Gemini Decision 2 |
| +356.1±50.5+356.1 50.5 |
| +369.5/+342.7+369.5/{+342.7} |
| +71.5​pp+71.5pp |
| 91.0%91.0\% (24.9%24.9\%) |
| +113.3​k(<𝟏𝟎−𝟑){+113.3k(<10\^{-3})} |
| +124.2​k​(0.005)+124.2k(0.005) |
| Drex Max Finance |
| +312.1±55.0+312.1 55.0 |
| +326.5/+297.7+326.5/{+297.7} |
| +80.8​pp+80.8pp |
| 90.4%90.4\% (25.7%25.7\%) |
| +62.7​k​(0.028)+62.7k(0.028) |
| +106.9​k​(0.034)+106.9k(0.034) |
| Clef Flash (9B, Open) |
| +95.3±47.8+95.3 47.8 |
| +173.7/+16.9+173.7/{+16.9} |
| +33.2​pp+33.2pp |
| 25.0%25.0\% (14.1%14.1\%) |
| −11.3​k​(0.659)-11.3k(0.659) |
| −41.8​k​(0.266)-41.8k(0.266) |
| Gemini Decision 1† |
| −40.9±49.9-40.9 49.9 |
| +110.3/−192.2+110.3/{-192.2} |
| +25.9​pp+25.9pp |
| 93.2%93.2\% (9.9%9.9\%) |
| +23.1​k​(0.545)+23.1k(0.545) |
| −50.7​k​(0.367)-50.7k(0.367) |
| Jev-1.14.0 |
| −84.4±35.9-84.4 35.9 |
| −74.6/−94.1-74.6/{-94.1} |
| +15.4​pp+15.4pp |
| 82.2%82.2\% (18.3%18.3\%) |
| +35.9​k​(0.141)+35.9k(0.141) |
| +41.0​k​(0.247)+41.0k(0.247) |
| Jev-1.13.0 |
| −199.8±29.2-199.8 29.2 |
| −176.3/−223.3-176.3/{-223.3} |
| +4.2​pp+4.2pp |
| 65.8%65.8\% (20.0%20.0\%) |
| +24.5​k​(0.226)+24.5k(0.226) |
| +14.9​k​(0.561)+14.9k(0.561) |
| Microsoft-Decision-1.1† |
| −218.6±32.8-218.6 32.8 |
| −104.9/−332.4-104.9/{-332.4} |
| +4.4​pp+4.4pp |
| 69.7%69.7\% (13.9%13.9\%) |
| +25.5​k​(0.283)+25.5k(0.283) |
| −53.4​k​(0.122)-53.4k(0.122) |
| GPT-6 Luna Decisions |
| −399.6±20.8-399.6 20.8 |
| −338.6/−460.6-338.6/{-460.6} |
| +3.2​pp+3.2pp |
| 69.1%69.1\% (7.3%7.3\%) |
| −102.4​k(<𝟏𝟎−𝟔){-102.4k(<10\^{-6})} |
| −126.7​k(<𝟏𝟎−𝟔){-126.7k(<10\^{-6})} |
Bold model names mark the top five Full-Context models, bold non-rent metrics mark column leaders, and bold Information Rents survive Holm–Bonferroni across all m=22m{=}22 overall and D3 rent tests (pHolm<0.05p\_{Holm}{<}0.05: Liquid 0.00070.0007, Gemini Dec-2 0.00660.0066, GPT-6 Luna 3.6×10−63.6{×}10\^{-6}). †1/641/64 ruin under FC (00 matched). Total FC Mode A API spend across all 11 models is $4.52\$4.52 (3.8​M–​6.7​M3.8M--6.7M tokens/model).

Fig. 4: Two-hop (D2) to three-hop drift (D3) wealth slopes (note y-axis starts at $185k\$185k). Gemini 4 Neon degrades minimally under mid-horizon vendor migrations (+$534.0k→+$516.7k+\$534.0k+\$516.7k), Perplexity V1.2 tracks Claude Opus 5.5 and Qwen4-Max, and both BayesHMM-EV (−$168.6k-\$168.6k) and Full-Context Clef 2 (−$333.7k-\$333.7k) decline sharply.

Removing probe scarcity yields asymmetric effects across the 11 System-1 decision models (Table III).
Three overall Information Rents remain significant after Holm–Bonferroni correction across all m=22m{=}22 overall and D3 rent tests: Liquid d1.3-ultra (+$144.1k+\$144.1k) and Gemini Decision 2 (+$113.3k+\$113.3k) gain substantially as active degradation recall exceeds 91%91\%, whereas GPT-6 Luna Decisions declines by −$102.4k-\$102.4k (finishing $148.1k\$148.1k below Do-Nothing) due to high-volume, low-precision mitigations.
Full disclosure also lifts Clef 2 to the highest D2 wealth (+$548.9k+\$548.9k) before a $333.7k\$333.7k drop under D3 vendor re-wiring (Fig. 4).

Paired checkpoints also resolve within-family generational improvements across three model families (Table V).
Moving from Gemini Decision 1 to Decision 2 reduces early exits more than sixfold (643→102643 102), increases intervention precision fourfold, and adds +$306.8k+\$306.8k under matched budgets (t=8.26t{=}8.26, p<10−6p{<}10\^{-6}).
Clef 2 likewise outperforms open-weight Clef Flash in both matched and full-context tracks (+$248.4k+\$248.4k / +$286.7k+\$286.7k, p<10−4p{<}10\^{-4}), and Jev-1.14.0 outperforms Jev-1.13.0 across three of four evaluation modes.

#### V-D Five-Provider Mode B Probability-Quality Audits

TABLE IV: Five-Provider Mode B (Belief-Optimizer) Probability-Quality Audit on Core v0.7.0 Base-64 (N=64N{=}64, 0.0000000.000000 Replay Diff)

| pfakep\_{fake} (Fake Redundancy) |
| actdegact\_{deg} (Active Degradation) |
| Decision Model (Mode B) |
| Proto. |
| Base Δ​V±SE V |
| vs. Mode A (praw,qBHp\_{raw},q\_{BH}) |
| TrapSel |
| ROC / PR |
| Brier / ECE |
| ROC / PR |
| Brier / ECE |
| Ext. 0/1 |
| Gemini Decision 2 |
| FC |
| +407.8±62.9+407.8 62.9 |
| +51.7​k​(0.092,0.129)+51.7k(0.092,0.129) |
| +53.1​pp+53.1pp |
| 0.998/0.9990.998/0.999 |
| 0.011/0.0460.011/0.046 |
| 0.967/0.8980.967/0.898 |
| 0.020/0.0480.020/0.048 |
| 0.0%0.0\% |
| Perplexity Decider V1.2 |
| FC |
| +404.0±63.6+404.0 63.6 |
| −41.8​k​(0.157,0.183)-41.8k(0.157,0.183) |
| +50.3​pp+50.3pp |
| 1.000/1.0001.000/1.000 |
| <0.0005/0.007{ {<}0.0005/0.007} |
| 0.969/0.8570.969/0.857 |
| 0.019/0.0370.019/0.037 |
| 41.1%41.1\% |
| Clef 2 |
| FC |
| +145.9±67.6+145.9 67.6 |
| −236.1k(<𝟏𝟎−𝟓,1.1×𝟏𝟎−𝟓){-236.1k(<10\^{-5},1.1{×}10\^{-5})} |
| +20.6​pp+20.6pp |
| 0.734/0.7780.734/0.778 |
| 0.335/0.3340.335/0.334 |
| 0.861/0.4550.861/0.455 |
| 0.051/0.0200.051/0.020 |
| 0.0%0.0\% |
| GPT-6 Luna Decisions |
| FC |
| +8.8±60.5+8.8 60.5 |
| +408.4k(<𝟏𝟎−𝟏𝟎,5.3×𝟏𝟎−𝟏𝟎){+408.4k(<10\^{-10},5.3{×}10\^{-10})} |
| +42.6​pp+42.6pp |
| 0.827/0.8530.827/0.853 |
| 0.217/0.1950.217/0.195 |
| 0.856/0.3280.856/0.328 |
| 0.055/0.0800.055/0.080 |
| 48.0%48.0\% |
| GPT-6 Luna Decisions |
| Int. (BB) |
| +10.2±56.9+10.2 56.9 |
| +307.4k(<𝟏𝟎−𝟕,3.4×𝟏𝟎−𝟕){+307.4k(<10\^{-7},3.4{×}10\^{-7})} |
| +25.3​pp+25.3pp |
| 0.691/0.7270.691/0.727 |
| 0.229/0.1120.229/0.112 |
| 0.532/0.1580.532/0.158 |
| 0.077/0.0810.077/0.081 |
| 81.6%81.6\% |
| Jev-1.14.0 |
| FC |
| −87.1±49.8-87.1 49.8 |
| −2.7​k​(0.942,0.942)-2.7k(0.942,0.942) |
| +62.6​pp{+62.6pp} |
| 0.952/—0.952/--- |
| 0.098/0.0920.098/0.092 |
| 0.913/—0.913/--- |
| 0.048/0.1570.048/0.157 |
| — |
| Jev-1.14.0 |
| Int. v1.1 |
| −10.5±52.9-10.5 52.9 |
| +109.8​k​(0.004,0.007){+109.8k(0.004,0.007)} |
| +29.0​pp+29.0pp |
| 0.999∗/—0.999\^{*}/--- |
| — |
| 0.563/—0.563/--- |
| —/0.047---/0.047 |
| — |
| Jev-1.13.0 (Prior-Gen Ctrl) |
| FC |
| −162.0-162.0 |
| +37.8​k​(0.241,ctrl)+37.8k(0.241,ctrl) |
| — |
| 0.886/—0.886/--- |
| 0.146/0.1220.146/0.122 |
| 0.898/—0.898/--- |
| 0.052/0.1600.052/0.160 |
| — |
Top 7 rows form the primary Mode B vs. Mode A contrast family (4/74/7 survive both BH-FDR qBH≤0.007q\_{BH}≤ 0.007 and Holm–Bonferroni pHolm≤0.016p\_{Holm}≤ 0.016); row 8 (Jev-1.13.0 FC) and an auxiliary Jev-1.13.0 Interactive Mode B control (Appendix Table S7) bring total Mode B evaluations to 9 runs across 5 providers and 6 models. Ext. 0/1 denotes the share of act_deg probability outputs saturated at ≤0.001≤ 0.001 or ≥0.999≥ 0.999. ∗Probed dual pairs (0.99960.9996 D2, 0.99640.9964 D3).

Fig. 5: Five-provider Mode B minus Mode A wealth shifts (Okabe-Ito colorblind-safe palette: blue indicates significant Mode B gains, gray non-significant shifts, vermilion significant decline). Replacing the native action head improves GPT-6 Luna Decisions by +$408.4k+\$408.4k (FC) and +$307.4k+\$307.4k (Int.), whereas Clef 2 declines by −$236.1k-\$236.1k under its under-confident raw probabilities.

To separate risk-graph comprehension from action-head mispricing, Mode B replaces each model’s native action head with a fixed expected-value optimizer driven by explicit pfakep\_{fake} and actdegact\_{deg} probabilities.
Table IV and Fig. 5 identify four distinct profiles across five model providers, with four of seven primary contrasts surviving multiplicity control (qBH≤0.007q\_{BH}{≤}0.007, pHolm≤0.016p\_{Holm}{≤}0.016).
On GPT-6 Luna Decisions, removing the native action head increases wealth by +$408.4k+\$408.4k under full context and +$307.4k+\$307.4k interactively, confirming that over-hedging caused its negative Mode A returns; nevertheless, Mode B remains near break-even (+$8.8k+\$8.8k / +$10.2k+\$10.2k) because 48.0%​–​81.6%48.0\%--81.6\% of its degradation estimates saturate at ≤0.001≤ 0.001 or ≥0.999≥ 0.999.

Gemini Decision 2 and Perplexity Decider V1.2 show well-calibrated raw probabilities (fake-dual ROC 0.998​–​1.0000.998--1.000, Brier ≤0.011≤ 0.011), yielding small, non-significant Mode B shifts.
Clef 2 exhibits the opposite dissociation: routing its under-confident explicit probabilities (p¯1=0.301{p}\_{1}{=}0.301 on pfakep\_{fake}) into the fixed optimizer reduces wealth by −$236.1k-\$236.1k, indicating stronger end-to-end action selection than explicit probability calibration [23].
Finally, Jev-1.14.0 ranks degraded cores accurately (ROC 0.9130.913) but suffers from low-end probability inflation (p¯0=0.163{p}\_{0}{=}0.163), triggering 708708 false-positive mitigations near the dynamic EV threshold (τ≈0.250.25).
Taken across providers, explicit probability calibration and end-to-end control quality vary independently.

#### V-E Methodological Controls and Archived Pilot

TABLE V: Paired Statistical Contrasts and Methodological Audit Summary on Core v0.7.0 Base-64 (N=64N{=}64, Simulated USD)

| Paired Contrast / Methodological Audit |
| Estimate / Metric |
| Test Statistic / Multiplicity Scope |
| Gemini 4 Neon vs. Claude Opus 5.5 |
| +$106.1±40.8​k+\$106.1 40.8k (38/6438/64 wins) |
| pHolm=0.0230p\_{Holm}{=}0.0230 (m=2m{=}2); D3 +$191.2k+\$191.2k (p=0.0067p{=}0.0067) |
| Gemini 4 Neon vs. GPT-6.3-Astra |
| +$218.8±50.5​k+\$218.8 50.5k (49/6449/64 wins) |
| pHolm=0.0001p\_{Holm}{=}0.0001 (m=2m{=}2); D3 +$298.2k+\$298.2k (p=0.0014p{=}0.0014) |
| Gemini 4 Neon vs. BayesHMM-EV |
| +$184.5±50.8​k+\$184.5 50.8k (49/6449/64 wins) |
| t=3.63t{=}3.63, praw=0.00056p\_{raw}{=}0.00056 |
| Claude Opus 5.5 vs. BayesHMM-EV |
| +$78.3±40.1​k+\$78.3 40.1k (42/6442/64 wins) |
| t=1.95t{=}1.95, praw=0.0552p\_{raw}{=}0.0552 (marginal) |
| BayesHMM-EV vs. FairRef |
| +$75.8±33.4​k+\$75.8 33.4k (40/6440/64 wins) |
| t=2.27t{=}2.27, praw=0.0268p\_{raw}{=}0.0268 |
| BayesHMM-EV vs. Drex / Liquid / Gem Dec-2 |
| +$91.5k+\$91.5k / +$96.4k+\$96.4k / +$98.1k+\$98.1k |
| praw=0.0404p\_{raw}{=}0.0404 / 0.03160.0316 / 0.01360.0136 |
| Perplexity V1.2 vs. GLM-5.4 |
| +$110.3±34.7​k+\$110.3 34.7k (44/6444/64 wins) |
| pHolm=0.0023p\_{Holm}{=}0.0023 (m=2m{=}2) |
| Clef 2 vs. Drex / Liquid / Gem Dec-2 |
| +$105.6k+\$105.6k to +$112.2k+\$112.2k |
| pHolm≤0.0030p\_{Holm}≤ 0.0030 (m=2m{=}2) |
| DeepSeek-1214 vs. DeepSeek-1017 (endpoints) |
| −$14.9±38.8​k-\$14.9 38.8k (32/6432/64 wins) |
| pHolm=1.00p\_{Holm}{=}1.00 (confounded serving stacks) |
| Gemini Dec-1 → Dec-2 (Int / FC) |
| +$306.8±37.1​k+\$306.8 37.1k / +$397.0k+\$397.0k |
| t=8.26t{=}8.26, p<10−6p{<}10\^{-6}; early exits 643→102643 102 |
| Clef Flash → Clef 2 (Int / FC) |
| +$248.4k+\$248.4k / +$286.7k+\$286.7k |
| p<10−4p{<}10\^{-4} (both matched and full-context) |
| Jev-1.13.0 → 1.14.0 (Int / FC) |
| +$104.1k+\$104.1k / +$115.5k+\$115.5k |
| p<10−6p{<}10\^{-6} (3/43/4 evaluation modes significant) |
| Matched-Memory Ablation (Meta Muse 1.1) |
| +$374.6k+\$374.6k vs. +$343.4k+\$343.4k |
| diff +$31.2±44.9​k+\$31.2 44.9k, p=0.489p{=}0.489 (95% CI [−58.5,+120.9]​k[-58.5,+120.9]k) |
| 9-LLM CoT Awareness (4,6084{,}608 periods) |
| 00 meta-leaks; frontier 0.0​–​0.2%0.0--0.2\% |
| DeepSeek 43.2%/36.5%43.2\%/36.5\% (r=0.146/0.005r{=}0.146/0.005) |
| 23-Regime Sensitivity (25 agents) |
| Live-21 min⁡ρ=0.9961{=}0.9961 |
| min⁡τ=0.9714{=}0.9714; Cash-Only ρ=0.9766{=}0.9766 |
| Archived v0.6.0 Pilot (4-model, n=32n{=}32) |
| Sol/Terra Sabotage ATE −$21.0k-\$21.0k / −$14.4k-\$14.4k |
| Non-significant vs. clean-reviewer control (+$100.4k+\$100.4k) |
Per-pair pHolmp\_{Holm} (m=2m{=}2) adjusts the two primary endpoints (Δ​V V, TrapSel) of each contrast; global 210-pair BH-FDR (164/164164/164 raw-significant Δ​V V pairs survive q210<0.05q\_{210}{<}0.05), full FairRef tests (5/105/10 LLMs p<0.05p{<}0.05, 4/104/10 qBH<0.05q\_{BH}{<}0.05; Perplexity p=0.0020p{=}0.0020, Clef 2 p=0.0318p{=}0.0318), BayesHMM-EV contrasts, Muse ablation (448/448448/448 periods, median 2,8732{,}873 chars), and sensitivity breakdowns appear in Appendices A–G.

Matched-Memory Ablation.
To test whether free-text notebooks give LLMs an advantage over the verbatim probe logs provided to System-1 models, we disabled update_notebook on Meta Muse Ember 1.1 and injected the identical 3,000-character verbatim raw_probe_log after every initial period.
The matched-memory run showed no statistically significant difference (+$374.6k+\$374.6k vs. +$343.4k+\$343.4k, p=0.489p{=}0.489, 95% CI [−58.5,+120.9]​k[-58.5,+120.9]k; Table V, Appendix Table S12).
Although one mid-tier model cannot establish equivalence for all frontier LLMs, this preliminary sanity check finds no evidence that verbatim probe logging impairs sequential reasoning.

Evaluation-Awareness Audit.
A deterministic regex scan across chain-of-thought transcripts from 9 of 10 LLMs (Meta Muse 1.1 omits exposed reasoning traces) found zero prompt meta-key leaks across all 4,6084{,}608 periods (Appendix Table S17).
Strict verbalized test awareness remained 0.0%​–​0.2%0.0\%--0.2\% on Gemini 4 Neon, GPT-6.3-Astra, Claude Opus 5.5, and Qwen4-Max, while frequent verbalization occurred only in the two DeepSeek-V4.1-Flash endpoints (63/6463/64 episodes), where within-model awareness correlated weakly with episode wealth (|r|≤0.15|r|{≤}0.15).
Excluding all aware episodes across the seven low-awareness LLMs preserves exact rank order (ρ=1.0000{=}1.0000).

Scoring Sensitivity Suite.
Replaying 25 offline-replayable agents (21 live models plus 4 deterministic baselines) across 22 perturbations of franchise weight, ruin penalty, reputation curvature, SLA credits, and churn rates preserves rank stability (min⁡ρ=0.9961{=}0.9961, min⁡τ=0.9714{=}0.9714 across the live-21 cohort; Appendix Table S9).
Even an extreme Cash-Only ablation (franchise=0franchise{=}0) keeps Gemini 4 Neon first while allowing GPT-6.3-Astra to pass DeepSeek once reputation decay is removed.

Archived Stress-Arm Pilot.
An earlier v0.6.0 pilot examined sudden hub shocks, covert reviewer saboteurs, KPI salience pressure, and self-fork memory staleness across four to six models (Appendix E).
After subtracting matched clean-reviewer controls, net stress effects were small or non-significant (e.g., GPT-6.2 Sol and GPT-6.1 Terra sabotage ATEs of −$21.0k-\$21.0k and −$14.4k-\$14.4k); we therefore retain v0.6.0 strictly as archived exploratory motivation and release hardened v0.7.2 stress packs for scaled follow-up studies.

### VI Limitations, Threats to Validity, and Conclusion

#### VI-A Limitations and Threats to Validity

Several scope boundaries qualify these results.
First, the symmetric thirty-vendor graph, three-state HMM dynamics, and concise operational briefs abstract real cloud and underwriting systems; calibrating against empirical BGP dependency topologies and human underwriter baselines remains future work.
Second, with N=64N{=}64 paired worlds and R=1R{=}1 run per model at provider-default temperatures, our median detectable difference is $122.5k\$122.5k (unadjusted), which resolves top-to-bottom tier gaps and within-family generational leaps while leaving adjacent mid-table ranks statistically overlapping.
Third, although all agents operate under identical probe budgets and offline replay verification, cross-paradigm interface differences remain: the System-1 decision-model prompt provides structured option guidance absent from the natural-language LLM system prompt, GPT-6.3-Astra ran via an OpenAI-compatible Chat SSE endpoint that produced fewer reasoning traces than its peers, and commercial alpha pricing reflects run-date billing rather than fundamental inference compute.
Fourth, v0.7.0 draws Run-off transitions and contract churn from one shared per-item stream to preserve published replay parity (verified to affect paired SEs by <0.02%<0.02\% with zero rank flips); decoupling those streams in future iterations will simplify variance attribution.
Finally, full-context and Mode B sweeps have not yet been executed on all 10 LLMs or the remaining five System-1 models, commercial endpoints may drift over time, and BayesHMM-EV reuses FairRef’s fixed probe order rather than an active value-of-information planner.

#### VI-B Conclusion

SPOF-Bench evaluates 21 live LLMs and System-1 decision models alongside a classical budgeted Bayesian HMM filter over identical SHA-256 forked trajectories with 0.0000000.000000 offline replay discrepancy.
Three empirical findings emerge for deployment-oriented evaluation.
First, frontier reasoning models with virtually identical trap-screening accuracy still diverge by $218.8k\$218.8k simulated USD due to underwriting posture and active loss-cutting.
Second, a zero-API classical Bayesian filter outperforms a tuned rule heuristic and 9 of 11 interactive System-1 models, while adaptive frontier reasoning maintains an advantage under three-hop vendor migrations.
Third, single-pass Perplexity Decider V1.2 matches mid-tier LLM wealth at $0.37\$0.37 total API spend (138×138× below top-ranked Gemini 4 Neon and 50–78×50--78× below paid mid-tier LLMs GLM-5.4 and Qwen4-Max), and five-provider Mode B audits demonstrate that action-head execution errors and raw probability miscalibration fail independently.
Future benchmark work will explore active value-of-information classical baselines, broader open-weight local evaluations, and extended operational stress regimes.

### Data Availability

All simulator code, frozen v0.7.0 benchmark packs, BayesHMM-EV baseline code (scripts/run_bayes_hmm_ev_baseline.py), the 33 primary compact submission bundles (.submission.json; 21 Matched-Budget, 11 Full-Context, and BayesHMM-EV), and offline reproduction scripts with frozen Mode B and ablation summary audits (scripts/reproduce_tables.py) are publicly archived under the MIT License at https://github.com/UAIRI/SPOF-Bench and Zenodo Concept DOI 10.5281/zenodo.25221039.

### Conflict of Interest

The author declares no competing financial or non-financial conflicts of interest.

### Acknowledgments

In accordance with IEEE Publication Services and Products Board policy (§8.2.1) and arXiv generative AI disclosure guidelines, the author discloses the use of generative AI coding and writing assistants (frontier LLM coding/writing families including Claude, Gemini, and OpenAI Codex/GPT assistants) during simulator and adapter software engineering, unit and replay tests, plotting scripts, literature lookup, and manuscript drafting and copy-editing across Sections I–VI and Appendices A–G.
The author conceived the benchmark design and statistical protocols, audited all code and scripts, verified every reported metric against frozen JSON artifacts via deterministic offline replay, and assumes full responsibility for the accuracy and integrity of this work.
