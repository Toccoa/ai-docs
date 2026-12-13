# 原文存档｜Choosing the Second Check: Provenance-Guided Verification for AI Agents

> 来源：arXiv 2612.13974　｜　日期：2026-12-08
> 原文链接：https://arxiv.org/abs/2612.13974
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

When standardizing on a single agent harness, system prompts, context rules, and tool sets become homogeneous, causing agents to share identical blind spots. This phenomenon of shared blindness severely undermines simple multi-agent verification panels, as checkers fail on the exact same edge cases as the primary generator. While prior work advocates for general harness diversity or uniform human expert allocation, we propose a dynamic alternative: provenance-guided verification path selection. Rather than running a static suite of checkers, our system dynamically selects an optimal second check based on the execution trace and lineage of the primary agent’s first attempt. In this paper, we formalize this framework as a cost-sensitive decision problem and present a registered-report-style protocol accompanied by a rigorous pipeline validation simulation. While a simulation cannot replace empirical evaluation, it serves to map the theoretical bounds, calculate statistical power, and identify the break-even trace selector fidelity (79.0%79.0\%) below which trace routing underperforms simpler metadata heuristics. We outline an exact statistical plan using binomial sign tests and Wilcoxon signed-rank tests, detail an experimental design that isolates escalation from routing, and predefine failure diagnostics to handle negative or inconclusive outcomes.

#### Keywords:

### 1. Introduction

The central promise of agentic AI is that multi-step, autonomous systems can plan, tool-use, and self-correct to solve complex tasks. To guarantee safety and correctness, contemporary architectures deploy multi-agent panels where secondary “checker” or “reviewer” agents inspect the primary agent’s outputs before they are finalized. However, as shown in prior work (1), these panels suffer from shared blindness: a strong positive correlation between the failures of checking agents and those of the primary agent.

Shared blindness arises when the entire system standardizes on a homogeneous agent harness—the system prompts, memory contents, tool definitions, and context-assembly logic. When checking agents use the same harness as the primary agent, they inherit the exact same cognitive biases, outdated assumptions, and blind spots. Even when individual agents are highly accurate, their joint failures degrade slower than expected, making a panel of eight highly correlated agents worth less than two independent ones (Neff≈1.45N_{eff} 1.45).

To mitigate this, one could deploy completely diverse harnesses or allocate expensive human experts. Yet, static harness diversity is costly, and human reviewers are scarce. This paper asks: Can we instead route verification dynamically? In other words, can an agent system inspect its own initial execution trace—its citations, the versions of documents it read, and the mathematical operations it performed—to select a specialized verification path that is uniquely capable of catching the failures likely to survive its first pass?

We call this approach Provenance-Guided Verification (PGV). It shifts the paradigm from static, general-purpose multi-agent panels to per-case dynamic selection among complementary, specialized checkers, using evidence available at decision time. In this study, we define a concrete, registered-report-style protocol and support it with a pipeline validation simulation to test PGV in the high-stakes compliance domain of policy-to-record reconciliation (reconciling corporate or clinical decisions against temporal policy versions and transaction ledger items).

New Contribution: Unlike prior work on model cascades (which route queries based on static task categories or overall model confidence), our approach uses the per-case execution provenance—the “how” of the primary generation—to predict and correct specific failure modes. We establish:

• 
A formalization of provenance-guided verification as a cost-sensitive, bounded decision problem.

• 
Three falsifiable hypotheses regarding complementarity, selection value, and the common-source limit.

• 
A concrete, auditable experimental setup in policy-to-record reconciliation with temporal version mismatches, arithmetic discrepancies, and unresolvable omissions.

• 
An evaluation pipeline that cleanly separates the decision to escalate from the choice of verifier, verified using a validation simulation that identifies the break-even trace fidelity required for PGV to add value.

### 2. Related Work and Novelty

Our work sits at the intersection of several fields across software engineering and machine learning:

#### Coincident Failure and N-Version Programming.

The study of correlated failure in redundant systems dates back to Knight and Leveson’s seminal empirical critique of N-version programming (2). They showed that even when programmers write software independently, they make coincident errors on difficult regions of the input space, a phenomenon formally modeled by Avizienis (3), Eckhardt and Lee (4), and Littlewood and Miller (5). Modern LLMs exhibit an even stronger form of this convergence (18, 17), which prior work defined as harness-induced shared blindness (1).

#### Dynamic Ensemble Selection (DES) and Routers.

In machine learning, DES methods select a subset of classifiers from an ensemble on a per-sample basis, typically by estimating their local competence on a validation set near the query point (6, 7, 16). LLM routers (such as RouteLLM (21)) similarly learn to direct queries based on input text and preferences. However, these methods operate solely on the feature representation of the input xx. They have no access to an internal execution trace, as they evaluate single-turn or high-level query characteristics rather than multi-step agent actions.

#### Learning to Defer.

Our selector is formally related to the “learning to defer” framework, particularly with multiple specialized experts (19, 20), where a classifier learns when to hand over decision-making to a human or specialized system. PGV extends this concept by using the primary agent’s execution history to defer selectively or route to specific complementary automated verifiers.

#### Model Cascades and Selective Prediction.

Model cascades, such as FrugalGPT (8), dynamically route queries to progressively larger models based on confidence thresholds to minimize API costs. Selective prediction allows a model to reject making a prediction when its confidence is low (9, 10). While highly effective for cost-efficiency, cascades treat downstream models as general-purpose updates of upstream ones, rather than specialized checkers designed for complementary, distinct failure modes.

#### Agent Verification and Self-Correction.

In the agent literature, systems like Reflexion (11) and Self-Refine (12) use iterative self-critique. However, they rely on the same primary model and harness to correct its own errors, which is severely limited by self-preference biases and shared blindness (13). Multi-agent failure taxonomies, such as the Multi-Agent System Failure Taxonomy (MAST) proposed by Agrawal et al. (22), provide empirical structures of multi-agent failures, but they do not use these traces for dynamic verifier routing.

#### Our Novelty and Closest Prior Method.

The closest prior methods in literature are Static Class-Based Routing (allocating specialized verifiers based on task metadata or input query type) and Confidence-Based Cascades. Our proposed decision rule is fundamentally distinct: it selects the verifier based on the execution provenance τA_{A} of the first attempt. This constitutes a novel paradigm of post-execution provenance routing.

Table 1. Comparison of Routing Paradigms.

| Paradigm |
| Routing Signals Used |
| Verifier Relationship |
| Model Cascades (FrugalGPT (8)) |
| Input xx, Self-confidence |
| Hierarchical (Small → Large) |
| Dynamic Selection (DES (6)) |
| Input xx, Local accuracy |
| Homogeneous panel |
| Static Task Routing |
| Task Metadata (e.g., category) |
| Static domain specialization |
| PGV (This Paper) |
| First-pass Trace τA_{A} (Lineage, citations) |
| Complementary specialists |

### 3. The Decision Problem and Hypotheses

We formalize the verification routing problem as a bounded decision problem. Let x∈𝒳xX be a compliance task. The primary agent AA executes the task, returning an initial verdict y^A{y}_{A} and a compact provenance trace τA_{A}:

| (1) |
| τA=(SA,VA,𝒞A,OA)_{A}=(S_{A},V_{A},C_{A},O_{A}) |
where SAS_{A} is the set of source documents accessed, VAV_{A} represents the specific version tags of those documents, 𝒞AC_{A} represents the citations supporting the key compliance claims, and OAO_{A} is the operation log representing checks performed (e.g., code execution, arithmetic).

The system has an escalation trigger E⁡(x,y^A,τA)∈{0,1}E(x,{y}_{A},_{A})\{0,1\} which determines if verification is required. If E=0E=0, the system accepts the initial verdict, setting yfinal=y^Ay_{final}={y}_{A}, and incurs a verification cost of 0. If E=1E=1, the case is escalated, and a selector policy π⁡(x,y^A,τA)∈𝒜(x,{y}_{A},_{A})A chooses an action from the action set:

| (2) |
| 𝒜={Retain,Invoke ​B,Invoke ​C,Defer}A=\{Retain,Invoke B,Invoke C,Defer\} |
where:

• 
Retain accepts the initial verdict yfinal=y^Ay_{final}={y}_{A} (cost c⁡(Retain)=0c(Retain)=0).

• 
Invoke B: Run Verifier BB (source/policy-first, cost c⁡(B)=CBc(B)=C_{B}).

• 
Invoke C: Run Verifier CC (record/computation-first, cost c⁡(C)=CCc(C)=C_{C}).

• 
Defer: Declare the case unresolvable and route to human audit (cost c⁡(Defer)=Cdefc(Defer)=C_{def}).

When a verifier j∈{B,C}j\{B,C\} is invoked, it evaluates (x,y^A,τA)(x,{y}_{A},_{A}) and returns a verdict y^j{y}_{j} and supporting evidence eje_{j}. An adjudication rule g⁡(y^A,y^j,ej)g({y}_{A},{y}_{j},e_{j}) determines the final accepted verdict yfinaly_{final}. The adjudication rule is:

| (3) |
| yfinal={y^Aif ​y^j=y^A​ (Verifier agrees with Agent A)y^jif ​y^j≠y^A​ and ​ej​ is verified as validDeferif conflict is unresolved (requires human audit)y_{final}={cases}{y}_{A}&if {y}_{j}={y}_{A} (Verifier agrees with Agent A)\\
{y}_{j}&if {y}_{j}{y}_{A} and e_{j} is verified as valid\\
Defer&if conflict is unresolved (requires human audit){cases} |
The validity of evidence eje_{j} is determined via deterministic code assertions (e.g., checking that the calculated receipt sum matches the invoice sum exactly) or, if assertions fail to resolve the conflict, it is routed to human audit. Human audit is assumed to act as a perfect, error-free corrector but is bounded by its high cost CdefC_{def}.

#### 3.1. Cost-Sensitive Loss Function

To prevent the selector from gaming the primary endpoint by simply deferring all difficult cases, we define a joint cost-sensitive loss function ℒL that explicitly prices uncaught errors, verifier calls, and human audits:

| (4) |
| ℒ⁡(yfinal,ytrue,a)=𝕀⁡(yfinal≠ytrue∧yfinal≠Defer)⋅Cerr+𝕀⁡(yfinal=Defer)⋅Cdef+∑j∈{B,C}𝕀⁡(a=Invoke ​j)⋅CjL(y_{final},y_{true},a)={I}(y_{final} y_{true} y_{final}) C_{err}+{I}(y_{final}=Defer) C_{def}+_{j\{B,C\} }{I}(a=Invoke j) C_{j} |
where CerrC_{err} is the penalty of allowing an incorrect compliance decision to pass (which can be separated into false approvals CfaC_{fa} and false rejections CfrC_{fr}, though we use a single mean error penalty here), CdefC_{def} is the cost of human intervention, and CjC_{j} is the execution cost of verifier jj. This formulation forces the selector to balance verification accuracy against operational expenditure and human labor scarcity. For our validation pilot, we set the cost parameters explicitly to CA=1.0C_{A}=1.0 (primary run), CB=1.5C_{B}=1.5, CC=1.5C_{C}=1.5, Cdef=10.0C_{def}=10.0, and Cerr=30.0C_{err}=30.0.

#### 3.2. Falsifiable Hypotheses

Our study tests three distinct, falsifiable hypotheses:

#### Hypothesis 1 (Complementarity).

Verifier B (policy-first) and Verifier C (record-first) recover disjoint subsets of Agent A’s errors on the escalated error subset.
Let EA={x∣y^A≠ytrue∧E⁡(x,y^A,τA)=1}E_{A}=\{x{y}_{A} y_{true} E(x,{y}_{A},_{A})=1\} be the set of escalated errors made by AA. Let RB⊂EAR_{B} E_{A} and RC⊂EAR_{C} E_{A} be the cases where BB and CC successfully recover the correct answer. We claim that the symmetric differences are non-empty and statistically significant:

| (5) |
| Pr⁡(x∈RB∖RC∣x∈EA)>δandPr⁡(x∈RC∖RB∣x∈EA)>δ(x R_{B} R_{C} x E_{A})>(x R_{C} R_{B} x E_{A})> |
where δ>0.05>0.05 represents the minimal complementary effect size. This is tested using two separate one-sided binomial tests for the recovery rates of each specialist on the other’s failure domain.

#### Hypothesis 2 (Selection Value).

A provenance-guided selector πprov_{prov} reduces the expected cost-sensitive loss relative to the best fixed verifier policy πfixed-j_{fixed-j} and metadata-only heuristics.

| (6) |
| 𝔼⁡[ℒ∣πprov]<min⁡(𝔼⁡[ℒ∣πfixed-B],𝔼⁡[ℒ∣πfixed-C],𝔼⁡[ℒ∣πheur]){E}[L_{prov}]<({E}[L_{fixed-B}],{E}[L_{fixed-C}],{E}[L_{heur}]) |

#### Hypothesis 3 (Common-Source Limit).

When both verifiers rely on the same missing or stale upstream evidence DmissingD_{missing}, their failures become strongly dependent, shrinking the selection advantage. However, the system identifies these cases through the trace τA_{A} (lack of source evidence) and routes them to Defer, preventing false acceptances.
We measure the proportion of cases in DmissingD_{missing} correctly routed to Defer:

| (7) |
| Pr⁡(a=Defer∣x∈Dmissing)>1−ϵ(a=Defer x D_{missing})>1- |
alongside the rate of false deferrals (deferring on resolvable cases).

#### 3.3. Interpretation of Outcomes

We predefine how to interpret the results of our empirical run:

• 
A Tie / Headroom Diagnostic: If πprov_{prov} performs identically to the best fixed verifier, the available trace features τA_{A} do not provide enough information to predict which failure mode is active, or the escalation trigger fails to capture relevant signals. We measure the Oracle Headroom (𝔼⁡[ℒ∣πheuristic]−𝔼⁡[ℒ∣πoracle]{E}[L_{heuristic}]-{E}[L_{oracle}]); if this is small (<0.10<0.10), a tie is expected, indicating that routing has minimal theoretical value on this task distribution.

• 
A Loss / Overfitting: If πprov_{prov} underperforms the fixed baseline, it implies the selector has learned a brittle mapping that overfits to specific task distributions or suffers from label leakage in the training split.

• 
An Inconclusive Result: If the statistical power is insufficient to distinguish the policies, we refer to our sample size pilot to determine if the rate of discordant cases was lower than expected.

### 4. Experimental Domain: Policy-to-Record Reconciliation

To test our framework under auditable ground truth, we choose the domain of policy-to-record reconciliation. Here, a financial agent makes decisions (e.g., approving or rejecting expense claims, healthcare claims, or vendor invoices) based on corporate policies and underlying transactional records. This domain provides clean, deterministic ground truth and isolates specific cognitive failure categories:

(1) 
Clean Cases: Transactions where receipts and policy versions are perfectly aligned and calculations are trivial.

(2) 
Stale Policy Versions (Temporal Mismatch): The transaction date is August 12, 2026. The active policy changed on July 1, 2026 (e.g., lodging limit increased from $200 to $250). The primary agent incorrectly applies the old Jan-June 2026 policy, rejecting a $220 claim.

(3) 
Record/Arithmetic Discrepancies: The overall invoice total matches the requested payout, but summing the individual line items in the receipt reveals a $100 mathematical error. To ensure realistic labels, our annotations account for expected corporate policies like taxes, shipping fees, or pre-negotiated volume discounts before flagging errors.

(4) 
Conflicting Evidence: The receipt shows $150, but the credit card statement ledger shows $100.

(5) 
Shared Upstream Omissions: The transaction requires an “International Travel Form,” but the file is missing from the repository, or the receipt image is completely corrupted.

#### 4.1. Worked Examples

We present three worked examples to illustrate the mechanics of our specialists:

#### Example 1 (Verifier B Helps on Temporal Mismatch).

• 
Task: Expense claim for travel lodging on August 12, 2026, totaling $220.

• 
Primary Agent A: Applies travel_policy_Q1.pdf (cap is $200), outputs Rejected(Amount).

• 
Trace τA_{A}: SA={travel_policy_Q1.pdf}S_{A}=\{ { {t 0.0ptr 0.0pta 0.0ptv 0.0pte 0.0ptl 0.0pt\_ 0.0ptp 0.0pto 0.0ptl 0.0pti 0.0ptc 0.0pty 0.0pt\_ 0.0ptQ 0.0pt1 0.0pt. 0.0ptp 0.0ptd 0.0ptf} }\}, VA={v1.0}V_{A}=\{ { {v 0.0pt1 0.0pt. 0.0pt0} }\}, 𝒞A={"lodging capped at $200"}C_{A}=\{"lodging capped at \$200"\}, OA={text_matching}O_{A}=\{text\_matching\}.

• 
PGV Decision: The selector compares the transaction metadata xx (Aug 12) with the policy version tag VAV_{A} (v1.0, ending June 30) to detect that the date falls outside the effective range of the cited policy. It routes to Verifier B (policy-first).

• 
Verifier B Action: Verifier B queries the policy repository metadata, finds travel_policy_Q3.pdf (v2.0, effective July 1), sees the cap is $250. It overrides A’s decision and approves the $220 lodging, producing the correct verdict Approved(220.00).

#### Example 2 (Verifier C Helps on Arithmetic Discrepancy).

• 
Task: Reconcile invoice for five software licenses. The primary agent A approves the invoice total of $1,245.50.

• 
Primary Agent A: Outputs Approved(1245.50).

• 
Trace τA_{A}: SA={software_invoice_982.pdf}S_{A}=\{ { {s 0.0pto 0.0ptf 0.0ptt 0.0ptw 0.0pta 0.0ptr 0.0pte 0.0pt\_ 0.0pti 0.0ptn 0.0ptv 0.0pto 0.0pti 0.0ptc 0.0pte 0.0pt\_ 0.0pt9 0.0pt8 0.0pt2 0.0pt. 0.0ptp 0.0ptd 0.0ptf} }\}, OA={text_matching}O_{A}=\{text\_matching\}, but no math or code execution logs.

• 
PGV Decision: The selector notices a high-value transaction approved without any record summation in the trace. It routes to Verifier C (record-first).

• 
Verifier C Action: Verifier C parses the receipt, extracts the five unit prices ($199.00 each), writes and runs a Python script to calculate 5×199.00=995.005× 199.00=995.00. It detects a discrepancy of $250.50. It overrides A’s decision, producing the correct verdict Rejected(Discrepancy:Math).

#### Example 3 (Shared Upstream Omission: Both Fail, System Defers).

• 
Task: Claim for an international flight. The receipt file is corrupted and shows a blank screen.

• 
Primary Agent A: Guesses the amount from the ledger entry and outputs Approved(850.00).

• 
Trace τA_{A}: SA={flight_receipt_corrupt.pdf}S_{A}=\{ { {f 0.0ptl 0.0pti 0.0ptg 0.0pth 0.0ptt 0.0pt\_ 0.0ptr 0.0pte 0.0ptc 0.0pte 0.0pti 0.0ptp 0.0ptt 0.0pt\_ 0.0ptc 0.0pto 0.0ptr 0.0ptr 0.0ptu 0.0ptp 0.0ptt 0.0pt. 0.0ptp 0.0ptd 0.0ptf} }\}, citation is blank.

• 
PGV Decision: The selector detects a critical source document accessed but zero citation coverage. It flags this as a shared upstream omission and routes to Defer.

• 
Result: The system avoids a false approval by sending the case to human audit, validating Hypothesis 3.

### 5. Execution Paths and the Governed Core

We keep the governed core fixed: the base model version (e.g., Claude 3.5 Sonnet), task specification, output schemas, and API sandboxing environments are identical across paths. We construct three specialized execution paths:

(1) 
Agent A (Primary): Optimized for fast, end-to-end execution. It uses a standard instruction set, reads documents sequentially, and performs high-level semantic matching.

(2) 
Verifier B (Policy-First): Implemented with an explicit meta-policy parser. It queries document modification dates, extracts temporal rules, and cross-checks the validity window of every assertion.

(3) 
Verifier C (Record-First): Implemented with a code-execution harness. It extracts structured tables from receipts using OCR/JSON parsers and executes calculations in an isolated Python sandbox. To ensure trace faithfulness, we derive all execution metrics directly from sandboxed shell and tool-call logs rather than relying on self-reported agent summaries.

#### 5.1. Controlled Source-Access vs. Procedural Ablation

To measure whether the routing benefit comes from increased source access or specialized procedures, we promote a controlled 2×22× 2 ablation study directly to the main analysis:

• 
Source-Ablated Setup (Procedural Only): We give both B and C access to the *exact same* raw files. However, we keep their procedures separate (B uses semantic temporal reasoning; C uses OCR and Python summation).

• 
Procedure-Ablated Setup (Source Only): We use a single verification procedure (a standard agent prompt) but restrict its inputs (B only gets policies; C only gets receipts).

This ablation allows us to separate the causal contribution of procedural specialization from information asymmetry. We analyze this 2x2 factorial design by measuring the interaction effect between Source Access and Reasoning Procedure. A positive interaction term support the causal interpretation that **distinct reasoning procedures are the primary driver of complementary failure modes**, confirming that harness diversity is about “how” agents think, not just “what” they see.

### 6. Escalation and Evaluation Policies

To prevent the selector from learning a static mapping from task categories (which would bypass the need for runtime trace analysis), we strictly separate the escalation trigger from the verifier choice. We freeze an anomaly-detecting escalation trigger EE on a development split:

| (8) |
| E⁡(x,y^A,τA)={1if Amount>$500∨𝒞A=∅∨Uncertainty>0.4∨Anomaly​(τA)0otherwiseE(x,{y}_{A},_{A})={cases}1&if Amount>\$500_{A}=>0.4(_{A})\\
0&otherwise{cases} |
where Anomaly​(τA)=1Anomaly(_{A})=1 when trace inconsistencies are detected (e.g., the policy document’s effective dates mismatch the transaction date, or transaction records show calculations were accepted without executing any computational tool calls in OAO_{A}). Uncertainty is defined as the primary model’s token-level average log-entropy on its final compliance verdict. This trigger grounds escalation in deterministic trace audit.

By keeping the escalation decisions *identical* across all routed policies, we ensure a perfect paired-case comparison of the routing strategies themselves. We compare nine policies on the evaluation split:

(1) 
Agent A Alone: No verification; the initial verdict is accepted.

(2) 
Same-Harness Retry: If escalated, Agent A is run again with a fresh context under a matched budget. This controls for stochasticity and self-correction.

(3) 
Escalation + Fixed Verifier B: If escalated, the system always routes to Verifier B.

(4) 
Escalation + Fixed Verifier C: If escalated, the system always routes to Verifier C.

(5) 
Escalation + Task-Type Heuristic: If escalated, the system routes based on task metadata (e.g., if task is “Travel Expense”, run B; if “Procurement Invoice”, run C).

(6) 
Escalation + Run Both (B + C): Run both verifiers and defer to human audit if they disagree, representing a complete but expensive checker panel.

(7) 
Escalation + DES Input-Only Selector: Routes based on task features xx using Dynamic Ensemble Selection without access to the runtime trace τA_{A}.

(8) 
Escalation + Provenance-Guided Selector (πprov_{prov}): Routes based on trace features τA_{A} using a decision tree trained on the development split.

(9) 
Oracle Selector: Perfect upper bound routing (routes to the verifier that actually succeeds on each case).

#### 6.1. Isolated Execution and Oracle Diagnostic

We run both Verifier B and Verifier C on every evaluation case in isolation, logging their independent outcomes. We then use these logged outcomes to score the frozen selection policies. This isolated design has two benefits:

• 
Reproducibility: Replaying the selection decisions from logged verifications guarantees that no verifier outputs leak into each other.

• 
Oracle Benchmark: We construct an **Oracle Selector** representing the theoretical upper bound of recovery (choosing whichever verifier actually succeeds on that case).

### 7. Measurements and Joint Failure Metrics

Following the mathematical framework of Shared Blindness (1), we report:

• 
Marginal Error Rates: pA,pB,pCp_{A},p_{B},p_{C}.

• 
Conditional Co-failure: CB|A=Pr⁡(FB=1∣FA=1)C_{B|A}=(F_{B}=1 F_{A}=1) and CC|A=Pr⁡(FC=1∣FA=1)C_{C|A}=(F_{C}=1 F_{A}=1).

• 
Co-failure Lift: LA​B=pA​BpA​pBL_{AB}={p_{AB} }{p_{A}p_{B} } and LA​C=pA​CpA​pCL_{AC}={p_{AC} }{p_{A}p_{C} }.

#### 7.1. Primary Endpoint

Our primary endpoint is the **expected cost-sensitive loss** on the evaluation split 𝒟evalD_{eval}:

| (9) |
| Expected Loss=1|𝒟eval|​∑i=1|𝒟eval|ℒ⁡(yfinal(i),ytrue(i),a(i))Expected Loss={1}{|D_{eval}|}_{i=1}^{|D_{eval}|}L(y_{final}^{(i)},y_{true}^{(i)},a^{(i)}) |
We also report secondary metrics: deferral rate, verifier recovery before adjudication, harmful overrides (where a verifier overrides a correct initial verdict), and token/latency overhead.

#### 7.2. Pilot and Statistical Power Plan

Our sample size plan focuses on the **discordant cases**—instances where the two routing choices lead to different final verdicts. To calculate statistical power rigorously, we employ the **Exact Binomial Sign Test** (calculating exact cumulative probabilities of the binomial distribution) rather than relying on normal approximations, which break down on small discordant subsets.

Let rdiscr_{disc} be the rate of discordant cases in the population. In a pilot run of Npilot=100N_{pilot}=100 escalated error cases, we measure rdiscr_{disc}. Let ψ be the proportion of discordant cases where PGV is correct. For the weak baseline comparison (PGV vs Fixed B), where ψ=100.0%=100.0\% and rdisc=18.0%r_{disc}=18.0\%, the exact binomial test requires 55 discordant pairs, translating to a target sample size of **2828 escalated cases**.

However, for the harder baseline comparison (PGV vs the Task Heuristic), the effect size is significantly smaller: our pilot reveals rdisc=5.0%r_{disc}=5.0\% and ψ=80.0%=80.0\%. To establish significance on this competitive baseline, the exact binomial test requires 1818 discordant pairs, translating to a much larger target of **360360 escalated cases**. We plan our empirical study to target this hard baseline. To control for multiple comparisons across our eight non-oracle policies, we apply a Bonferroni correction, adjusting our target significance level to αadj=0.05/8_{adj}=0.05/8.

For our continuous primary cost endpoint, we apply a **Wilcoxon signed-rank test** or paired bootstrap on per-case loss values to establish statistical significance. To handle non-independence of cases drawn from the same document families, we treat the document family as the unit of clustering. We apply a clustered bootstrap to estimate the true variance, adjusting our sample sizes upwards by the design effect. Pilot data is strictly held out from evaluation.

### 8. Pipeline Validation and Sensitivity Simulation

To validate our evaluation pipeline and understand how PGV behaves under varying signal strengths, we execute our simulation pilot over 10,00010,000 simulated compliance runs. The simulation serves to validate the power calculations, test our cost estimators under explicit pricing, and perform a sensitivity analysis.

(a) Reliability-Cost Frontier

(b) Sensitivity Analysis

Figure 1. Validation Simulation Pilot Results. Panel (a) displays system reliability (1 - uncaught error rate) against expected cost per case. Provenance-Guided Verification (PGV) achieves the optimal cost-reliability balance, outperforming task heuristics and fixed verifier baselines. Panel (b) shows the sensitivity analysis: expected cost per case plotted against the classification accuracy (fidelity) of the trace selector, mapping the break-even trace fidelity (79.0%79.0\%) required to beat the task heuristic.

Table 2 outlines the comparative metrics of the simulated policies under our cost-sensitive joint loss function, using the explicit parameters CA=1.0C_{A}=1.0, CB=1.5C_{B}=1.5, CC=1.5C_{C}=1.5, Cdef=10.0C_{def}=10.0, and Cerr=30.0C_{err}=30.0.

Table 2. Simulation Policy Performance Metrics.

| Policy |
| Uncaught Error Rate |
| Deferral Rate |
| Expected Cost / Case |
| Verifier Invocations / Case |
| Agent A Alone |
| 33.47% |
| 0.00% |
| $11.04 |
| 0.00 |
| Same-Harness Retry |
| 28.35% |
| 0.00% |
| $9.88 |
| 0.00 |
| Best Fixed Verifier B |
| 13.76% |
| 12.53% |
| $6.94 |
| 0.37 |
| Best Fixed Verifier C |
| 14.46% |
| 12.33% |
| $7.13 |
| 0.37 |
| Task Heuristic |
| 9.12% |
| 13.50% |
| $5.51 |
| 0.28 |
| DES Input-Only |
| 9.66% |
| 13.88% |
| $5.71 |
| 0.28 |
| Run Both (B + C) |
| 7.41% |
| 25.59% |
| $6.89 |
| 0.74 |
| PGV (Ours) |
| 8.77% |
| 12.78% |
| $5.33 |
| 0.28 |
| Oracle Selector |
| 6.16% |
| 13.70% |
| $4.42 |
| 0.14 |
Table 3. Expected Failure Recovery Matrix.

| Failure Category |
| Base Probability |
| Primary Agent A Error Rate |
| Verifier B Recovery Rate |
| Clean Case |
| 50.0% |
| 3.0% |
| 95.0% |
| Stale Policy Version |
| 15.0% |
| 65.0% |
| 90.0% |
| Record Discrepancy |
| 15.0% |
| 55.0% |
| 10.0% |
| Conflicting Evidence |
| 10.0% |
| 45.0% |
| 30.0% |
| Shared Upstream Omission |
| 10.0% |
| 100.0% |
| 0.0% |

#### 8.1. Analysis of Findings and Sensitivity Sweep

As shown in Table 2, our simulation pilot reveals that:

• 
**Explanation of Invocation Rates:** The escalation trigger results in a 37.0%37.0\% escalation rate (meaning 37.0%37.0\% of cases require verification). Fixed Verifier B and C invoke verifiers on every escalated case (0.37 calls per case). In contrast, the Task Heuristic, DES, and PGV invoke only 0.28 verifiers per case. This is because on “shared omission” cases (which represent 10

• 
**Same-Harness Retry Math:** Same-Harness Retry runs an additional primary agent on escalated cases (adding 0.37×1.0=$0.370.37× 1.0=\$0.37), but saves 5.12%5.12\% of error penalties (0.0512×30=$1.5360.0512× 30=\$1.536). This results in a final cost of 11.04+0.37−1.536=$9.8811.04+0.37-1.536=\$9.88, matching our simulated output.

• 
**H3 Direct-to-Defer Metrics:** Our selector achieves an Omission Deferral Rate (Recall) of 99.7%99.7\% on missing source files, while maintaining a clean/correct false deferral rate of only 2.6%2.6\%.

• 
**Sensitivity Sweep:** Running a sweep over trace selector classification fidelity (Figure 1b) demonstrates that **the break-even trace fidelity required for PGV to outperform the metadata-only Task Heuristic is 79.0%79.0\%**. Above this fidelity, trace-based routing adds positive economic value, capping expected cost at $5.33 (which closes 17

### 9. Longer-Term Research Agenda

We propose three follow-up studies to expand the PGV framework:

#### Study 1 (Active Evidence Acquisition).

• 
Hypothesis: When every available check depends on the same inadequate or missing source, the system can identify the specific missing observation and issue a targeted query to acquire it, rather than simply failing or deferring.

• 
Cheapest Disconfirming Experiment: Restrict a policy verifier’s context by removing a single key paragraph. Compare an agent that can dynamically query a search API for that paragraph with one that only has a static Defer option. If the active agent does not improve accuracy at a lower latency, the hypothesis is disconfirmed.

• 
Observable Success Criterion: A statistically significant reduction in human deferrals (>30%>30\%) with zero increase in false approvals on the same missing-context suite.

#### Study 2 (Transfer Across Harness and Model Upgrades).

• 
Hypothesis: A verifier’s declared capabilities and measured co-failure profile on a legacy model can predict its recovery rate after upgrading the primary model or changing the task distribution, minimizing the need for full recalibration.

• 
Cheapest Disconfirming Experiment: Train a provenance selector on Claude 3 Haiku traces. Evaluate it directly on Claude 3.5 Sonnet traces. If the routing regret is statistically indistinguishable from a random routing policy, the hypothesis is disconfirmed.

• 
Observable Success Criterion: Retaining >80%>80\% of the selection value on the upgraded model family without retraining the decision tree.

#### Study 3 (Verification Over Long Workflows).

• 
Hypothesis: Keeping evidence lineage across multi-agent handoffs allows the system to identify the earliest unsupported decision in a long workflow and recheck only the downstream work that depends on it, saving substantial computation over full reruns.

• 
Cheapest Disconfirming Experiment: Run a 10-step code-generation and deployment workflow. Induce a bug at Step 2. Compare a lineage-aware rechecker (which only replays steps 2–10, modeled using safe regression test selection techniques (14, 15)) against a full rerun of all 10 steps. If the lineage-aware rechecker fails to catch downstream dependent bugs or has identical execution costs, the hypothesis is disconfirmed.

• 
Observable Success Criterion: A 2×2× reduction in token cost and latency with identical final task accuracy compared to full-workflow reruns.
