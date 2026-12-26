# 原文存档｜Choosing the Second Check: Provenance-Guided Verification for AI Agents

> 来源：arXiv:2612.13974v1（cs.AI）　｜　日期：2026-12-08
> 原文链接：https://arxiv.org/abs/2612.13974
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Choosing the Second Check: Provenance-Guided Verification for AI Agents
Conference: Agentic Memory Foundation; November 2026; Seattle, USA
Parag Paul email: parag@rigai.co Affiliation: RigAi / Agentic Memory Foundation, Seattle, USA , Saurabh Sarkar email: sarkar@chicory.ai Affiliation: Chicory AI / Agentic Memory Foundation, Seattle, USA , Avinash Anand email: avinash@rigai.co Affiliation: RigAi / Agentic Memory Foundation, USA and Eugene Cheng email: me@chengeugene.com Affiliation: Chicory AI / Agentic Memory Foundation, USA
© none
Abstract.
When standardizing on a single agent harness, system prompts, context rules, and tool sets become homogeneous, causing agents to share identical blind spots. This phenomenon of shared blindness severely undermines simple multi-agent verification panels, as checkers fail on the exact same edge cases as the primary generator. While prior work advocates for general harness diversity or uniform human expert allocation, we propose a dynamic alternative: provenance-guided verification path selection. Rather than running a static suite of checkers, our system dynamically selects an optimal second check based on the execution trace and lineage of the primary agent’s first attempt. In this paper, we formalize this framework as a cost-sensitive decision problem and present a registered-report-style protocol accompanied by a rigorous pipeline validation simulation. While a simulation cannot replace empirical evaluation, it serves to map the theoretical bounds, calculate statistical power, and identify the break-even trace selector fidelity (
79.0\%
) below which trace routing underperforms simpler metadata heuristics. We outline an exact statistical plan using binomial sign tests and Wilcoxon signed-rank tests, detail an experimental design that isolates escalation from routing, and predefine failure diagnostics to handle negative or inconclusive outcomes.
Keywords:
agentic AI, shared blindness, provenance, temporal policy, record reconciliation, dynamic routing, verification cascades, learning to defer, exact binomial power
1. Introduction
The central promise of agentic AI is that multi-step, autonomous systems can plan, tool-use, and self-correct to solve complex tasks. To guarantee safety and correctness, contemporary architectures deploy multi-agent panels where secondary “checker” or “reviewer” agents inspect the primary agent’s outputs before they are finalized. However, as shown in prior work (1), these panels suffer from shared blindness: a strong positive correlation between the failures of checking agents and those of the primary agent.
Shared blindness arises when the entire system standardizes on a homogeneous agent harness—the system prompts, memory contents, tool definitions, and context-assembly logic. When checking agents use the same harness as the primary agent, they inherit the exact same cognitive biases, outdated assumptions, and blind spots. Even when individual agents are highly accurate, their joint failures degrade slower than expected, making a panel of eight highly correlated agents worth less than two independent ones (
N
eff
≈
N_&#123;\mathrm&#123;eff&#125;&#125;\approx 1.45
To mitigate this, one could deploy completely diverse harnesses or allocate expensive human experts. Yet, static harness diversity is costly, and human reviewers are scarce. This paper asks: Can we instead route verification dynamically? In other words, can an agent system inspect its own initial execution trace—its citations, the versions of documents it read, and the mathematical operations it performed—to select a specialized verification path that is uniquely capable of catching the failures likely to survive its first pass?
We call this approach Provenance-Guided Verification (PGV). It shifts the paradigm from static, general-purpose multi-agent panels to per-case dynamic selection among complementary, specialized checkers, using evidence available at decision time. In this study, we define a concrete, registered-report-style protocol and support it with a pipeline validation simulation to test PGV in the high-stakes compliance domain of policy-to-record reconciliation (reconciling corporate or clinical decisions against temporal policy versions and transaction ledger items).
New Contribution: Unlike prior work on model cascades (which route queries based on static task categories or overall model confidence), our approach uses the per-case execution provenance—the “how” of the primary generation—to predict and correct specific failure modes. We establish:
•	• A formalization of provenance-guided verification as a cost-sensitive, bounded decision problem.

•	• Three falsifiable hypotheses regarding complementarity, selection value, and the common-source limit.

•	• A concrete, auditable experimental setup in policy-to-record reconciliation with temporal version mismatches, arithmetic discrepancies, and unresolvable omissions.

•	• An evaluation pipeline that cleanly separates the decision to escalate from the choice of verifier, verified using a validation simulation that identifies the break-even trace fidelity required for PGV to add value.

2. Related Work and Novelty
Our work sits at the intersection of several fields across software engineering and machine learning:
Coincident Failure and N-Version Programming.
The study of correlated failure in redundant systems dates back to Knight and Leveson’s seminal empirical critique of N-version programming (2). They showed that even when programmers write software independently, they make coincident errors on difficult regions of the input space, a phenomenon formally modeled by Avizienis (3), Eckhardt and Lee (4), and Littlewood and Miller (5). Modern LLMs exhibit an even stronger form of this convergence (18, 17), which prior work defined as harness-induced shared blindness (1).
Dynamic Ensemble Selection (DES) and Routers.
In machine learning, DES methods select a subset of classifiers from an ensemble on a per-sample basis, typically by estimating their local competence on a validation set near the query point (6, 7, 16). LLM routers (such as RouteLLM (21)) similarly learn to direct queries based on input text and preferences. However, these methods operate solely on the feature representation of the input
x
x
. They have no access to an internal execution trace, as they evaluate single-turn or high-level query characteristics rather than multi-step agent actions.
Learning to Defer.
Our selector is formally related to the “learning to defer” framework, particularly with multiple specialized experts (19, 20), where a classifier learns when to hand over decision-making to a human or specialized system. PGV extends this concept by using the primary agent’s execution history to defer selectively or route to specific complementary automated verifiers.
Model Cascades and Selective Prediction.
Model cascades, such as FrugalGPT (8), dynamically route queries to progressively larger models based on confidence thresholds to minimize API costs. Selective prediction allows a model to reject making a prediction when its confidence is low (9, 10). While highly effective for cost-efficiency, cascades treat downstream models as general-purpose updates of upstream ones, rather than specialized checkers designed for complementary, distinct failure modes.
Agent Verification and Self-Correction.
In the agent literature, systems like Reflexion (11) and Self-Refine (12) use iterative self-critique. However, they rely on the same primary model and harness to correct its own errors, which is severely limited by self-preference biases and shared blindness (13). Multi-agent failure taxonomies, such as the Multi-Agent System Failure Taxonomy (MAST) proposed by Agrawal et al. (22), provide empirical structures of multi-agent failures, but they do not use these traces for dynamic verifier routing.
Our Novelty and Closest Prior Method.
The closest prior methods in literature are Static Class-Based Routing (allocating specialized verifiers based on task metadata or input query type) and Confidence-Based Cascades. Our proposed decision rule is fundamentally distinct: it selects the verifier based on the execution provenance
τ
A
\tau_&#123;A&#125;
of the first attempt. This constitutes a novel paradigm of post-execution provenance routing.
Table 1. Comparison of Routing Paradigms.
Paradigm
Routing Signals Used
Verifier Relationship
Model Cascades (FrugalGPT (8))
Input
x
x
, Self-confidence
Hierarchical (Small
→
\to
Large)
Dynamic Selection (DES (6))
Input
x
x
, Local accuracy
Homogeneous panel
Static Task Routing
Task Metadata (e.g., category)
Static domain specialization
PGV (This Paper)
First-pass Trace
τ
A
\tau_&#123;A&#125;
(Lineage, citations)
Complementary specialists
3. The Decision Problem and Hypotheses
We formalize the verification routing problem as a bounded decision problem. Let
x
∈
𝒳
x\in\mathcal&#123;X&#125;
be a compliance task. The primary agent
A
A
executes the task, returning an initial verdict
y
^
A
\hat&#123;y&#125;_&#123;A&#125;
and a compact provenance trace
τ
A
\tau_&#123;A&#125;
:

τ
A
=
S
A
V
A
𝒞
A
O
A
\tau_&#123;A&#125;=(S_&#123;A&#125;,V_&#123;A&#125;,\mathcal&#123;C&#125;_&#123;A&#125;,O_&#123;A&#125;)

where
S
A
S_&#123;A&#125;
is the set of source documents accessed,
V
A
V_&#123;A&#125;
represents the specific version tags of those documents,
𝒞
A
\mathcal&#123;C&#125;_&#123;A&#125;
represents the citations supporting the key compliance claims, and
O
A
O_&#123;A&#125;
is the operation log representing checks performed (e.g., code execution, arithmetic).
The system has an escalation trigger
E
⁡
x
y
^
A
τ
A
∈
&#123;
&#125;
E(x,\hat&#123;y&#125;_&#123;A&#125;,\tau_&#123;A&#125;)\in\&#123;0,1\&#125;
which determines if verification is required. If
E
=
E=0
, the system accepts the initial verdict, setting
y
final
=
y
^
A
y_&#123;\text&#123;final&#125;&#125;=\hat&#123;y&#125;_&#123;A&#125;
, and incurs a verification cost of 0. If
E
=
E=1
, the case is escalated, and a selector policy
π
⁡
x
y
^
A
τ
A
∈
𝒜
\pi(x,\hat&#123;y&#125;_&#123;A&#125;,\tau_&#123;A&#125;)\in\mathcal&#123;A&#125;
chooses an action from the action set:

𝒜
=
&#123;
Retain
Invoke

B
Invoke

C
Defer
&#125;
\mathcal&#123;A&#125;=\&#123;\text&#123;Retain&#125;,\text&#123;Invoke &#125;B,\text&#123;Invoke &#125;C,\text&#123;Defer&#125;\&#125;

where:
•	• Retain accepts the initial verdict y
final

=
y
^

A

y_&#123;\text&#123;final&#125;&#125;=\hat&#123;y&#125;_&#123;A&#125;

(cost c
⁡
Retain

=

c(\text&#123;Retain&#125;)=0

•	• Invoke B: Run Verifier B
B

(source/policy-first, cost c
⁡
B

=
C
B

c(B)=C_&#123;B&#125;

•	• Invoke C: Run Verifier C
C

(record/computation-first, cost c
⁡
C

=
C
C

c(C)=C_&#123;C&#125;

•	• Defer: Declare the case unresolvable and route to human audit (cost c
⁡
Defer

=
C
def

c(\text&#123;Defer&#125;)=C_&#123;\text&#123;def&#125;&#125;

When a verifier
j
∈
&#123;
B
C
&#125;
j\in\&#123;B,C\&#125;
is invoked, it evaluates
x
y
^
A
τ
A
(x,\hat&#123;y&#125;_&#123;A&#125;,\tau_&#123;A&#125;)
and returns a verdict
y
^
j
\hat&#123;y&#125;_&#123;j&#125;
and supporting evidence
e
j
e_&#123;j&#125;
. An adjudication rule
g
⁡
y
^
A
y
^
j
e
j
g(\hat&#123;y&#125;_&#123;A&#125;,\hat&#123;y&#125;_&#123;j&#125;,e_&#123;j&#125;)
determines the final accepted verdict
y
final
y_&#123;\text&#123;final&#125;&#125;
. The adjudication rule is:

y
final
=
&#123;
y
^
A
if

y
^
j
=
y
^
A

(Verifier agrees with Agent A)
y
^
j
if

y
^
j
≠
y
^
A

and

e
j

is verified as valid
Defer
if conflict is unresolved (requires human audit)
y_&#123;\text&#123;final&#125;&#125;=\begin&#123;cases&#125;\hat&#123;y&#125;_&#123;A&#125;&\text&#123;if &#125;\hat&#123;y&#125;_&#123;j&#125;=\hat&#123;y&#125;_&#123;A&#125;\text&#123; (Verifier agrees with Agent A)&#125;\\ \hat&#123;y&#125;_&#123;j&#125;&\text&#123;if &#125;\hat&#123;y&#125;_&#123;j&#125;\neq\hat&#123;y&#125;_&#123;A&#125;\text&#123; and &#125;e_&#123;j&#125;\text&#123; is verified as valid&#125;\\ \text&#123;Defer&#125;&\text&#123;if conflict is unresolved (requires human audit)&#125;\end&#123;cases&#125;

The validity of evidence
e
j
e_&#123;j&#125;
is determined via deterministic code assertions (e.g., checking that the calculated receipt sum matches the invoice sum exactly) or, if assertions fail to resolve the conflict, it is routed to human audit. Human audit is assumed to act as a perfect, error-free corrector but is bounded by its high cost
C
def
C_&#123;\text&#123;def&#125;&#125;
3.1. Cost-Sensitive Loss Function
To prevent the selector from gaming the primary endpoint by simply deferring all difficult cases, we define a joint cost-sensitive loss function
ℒ
\mathcal&#123;L&#125;
that explicitly prices uncaught errors, verifier calls, and human audits:

ℒ
⁡
y
final
y
true
a
=
𝕀
⁡
y
final
≠
y
true
∧
y
final
≠
Defer
⋅
C
err
+
𝕀
⁡
y
final
=
Defer
⋅
C
def
+
∑
j
∈
&#123;
B
C
&#125;
𝕀
⁡
a
=
Invoke

j
⋅
C
j
\mathcal&#123;L&#125;(y_&#123;\text&#123;final&#125;&#125;,y_&#123;\text&#123;true&#125;&#125;,a)=\mathbb&#123;I&#125;(y_&#123;\text&#123;final&#125;&#125;\neq y_&#123;\text&#123;true&#125;&#125;\land y_&#123;\text&#123;final&#125;&#125;\neq\text&#123;Defer&#125;)\cdot C_&#123;\text&#123;err&#125;&#125;+\mathbb&#123;I&#125;(y_&#123;\text&#123;final&#125;&#125;=\text&#123;Defer&#125;)\cdot C_&#123;\text&#123;def&#125;&#125;+\sum_&#123;j\in\&#123;B,C\&#125;&#125;\mathbb&#123;I&#125;(a=\text&#123;Invoke &#125;j)\cdot C_&#123;j&#125;

where
C
err
C_&#123;\text&#123;err&#125;&#125;
is the penalty of allowing an incorrect compliance decision to pass (which can be separated into false approvals
C
fa
C_&#123;\text&#123;fa&#125;&#125;
and false rejections
C
fr
C_&#123;\text&#123;fr&#125;&#125;
, though we use a single mean error penalty here),
C
def
C_&#123;\text&#123;def&#125;&#125;
is the cost of human intervention, and
C
j
C_&#123;j&#125;
is the execution cost of verifier
j
j
. This formulation forces the selector to balance verification accuracy against operational expenditure and human labor scarcity. For our validation pilot, we set the cost parameters explicitly to
C
A
=
C_&#123;A&#125;=1.0
(primary run),
C
B
=
C_&#123;B&#125;=1.5
C
C
=
C_&#123;C&#125;=1.5
C
def
=
C_&#123;\text&#123;def&#125;&#125;=10.0
, and
C
err
=
C_&#123;\text&#123;err&#125;&#125;=30.0
3.2. Falsifiable Hypotheses
Our study tests three distinct, falsifiable hypotheses:
Hypothesis 1 (Complementarity).
Verifier B (policy-first) and Verifier C (record-first) recover disjoint subsets of Agent A’s errors on the escalated error subset. Let
E
A
=
&#123;
x
∣
y
^
A
≠
y
true
∧
E
⁡
x
y
^
A
τ
A
=
&#125;
E_&#123;A&#125;=\&#123;x\mid\hat&#123;y&#125;_&#123;A&#125;\neq y_&#123;\text&#123;true&#125;&#125;\land E(x,\hat&#123;y&#125;_&#123;A&#125;,\tau_&#123;A&#125;)=1\&#125;
be the set of escalated errors made by
A
A
. Let
R
B
⊂
E
A
R_&#123;B&#125;\subset E_&#123;A&#125;
and
R
C
⊂
E
A
R_&#123;C&#125;\subset E_&#123;A&#125;
be the cases where
B
B
and
C
C
successfully recover the correct answer. We claim that the symmetric differences are non-empty and statistically significant:

Pr
⁡
x
∈
R
B
∖
R
C
∣
x
∈
E
A
>
δ

and

Pr
⁡
x
∈
R
C
∖
R
B
∣
x
∈
E
A
>
δ
\Pr(x\in R_&#123;B&#125;\setminus R_&#123;C&#125;\mid x\in E_&#123;A&#125;)>\delta\quad\text&#123;and&#125;\quad\Pr(x\in R_&#123;C&#125;\setminus R_&#123;B&#125;\mid x\in E_&#123;A&#125;)>\delta

where
δ
>
\delta>0.05
represents the minimal complementary effect size. This is tested using two separate one-sided binomial tests for the recovery rates of each specialist on the other’s failure domain.
Hypothesis 2 (Selection Value).
A provenance-guided selector
π
prov
\pi_&#123;\text&#123;prov&#125;&#125;
reduces the expected cost-sensitive loss relative to the best fixed verifier policy
π
fixed-j
\pi_&#123;\text&#123;fixed-j&#125;&#125;
and metadata-only heuristics.

𝔼
⁡
[
ℒ
∣
π
prov
]
<
min
⁡
𝔼
⁡
[
ℒ
∣
π
fixed-B
]
𝔼
⁡
[
ℒ
∣
π
fixed-C
]
𝔼
⁡
[
ℒ
∣
π
heur
]
\mathbb&#123;E&#125;[\mathcal&#123;L&#125;\mid\pi_&#123;\text&#123;prov&#125;&#125;]<\min\left(\mathbb&#123;E&#125;[\mathcal&#123;L&#125;\mid\pi_&#123;\text&#123;fixed-B&#125;&#125;],\mathbb&#123;E&#125;[\mathcal&#123;L&#125;\mid\pi_&#123;\text&#123;fixed-C&#125;&#125;],\mathbb&#123;E&#125;[\mathcal&#123;L&#125;\mid\pi_&#123;\text&#123;heur&#125;&#125;]\right)

Hypothesis 3 (Common-Source Limit).
When both verifiers rely on the same missing or stale upstream evidence
D
missing
D_&#123;\text&#123;missing&#125;&#125;
, their failures become strongly dependent, shrinking the selection advantage. However, the system identifies these cases through the trace
τ
A
\tau_&#123;A&#125;
(lack of source evidence) and routes them to Defer, preventing false acceptances. We measure the proportion of cases in
D
missing
D_&#123;\text&#123;missing&#125;&#125;
correctly routed to Defer:

Pr
⁡
a
=
Defer
∣
x
∈
D
missing
>
−
ϵ
\Pr(a=\text&#123;Defer&#125;\mid x\in D_&#123;\text&#123;missing&#125;&#125;)>1-\epsilon

alongside the rate of false deferrals (deferring on resolvable cases).
3.3. Interpretation of Outcomes
We predefine how to interpret the results of our empirical run:
•	• A Tie / Headroom Diagnostic: If π
prov

\pi_&#123;\text&#123;prov&#125;&#125;

performs identically to the best fixed verifier, the available trace features τ
A

\tau_&#123;A&#125;

do not provide enough information to predict which failure mode is active, or the escalation trigger fails to capture relevant signals. We measure the Oracle Headroom (𝔼
⁡
[
ℒ
∣
π
heuristic

]

−
𝔼
⁡
[
ℒ
∣
π
oracle

]

\mathbb&#123;E&#125;[\mathcal&#123;L&#125;\mid\pi_&#123;\text&#123;heuristic&#125;&#125;]-\mathbb&#123;E&#125;[\mathcal&#123;L&#125;\mid\pi_&#123;\text&#123;oracle&#125;&#125;]

); if this is small (
<

<0.10

), a tie is expected, indicating that routing has minimal theoretical value on this task distribution.

•	• A Loss / Overfitting: If π
prov

\pi_&#123;\text&#123;prov&#125;&#125;

underperforms the fixed baseline, it implies the selector has learned a brittle mapping that overfits to specific task distributions or suffers from label leakage in the training split.

•	• An Inconclusive Result: If the statistical power is insufficient to distinguish the policies, we refer to our sample size pilot to determine if the rate of discordant cases was lower than expected.

4. Experimental Domain: Policy-to-Record Reconciliation
To test our framework under auditable ground truth, we choose the domain of policy-to-record reconciliation. Here, a financial agent makes decisions (e.g., approving or rejecting expense claims, healthcare claims, or vendor invoices) based on corporate policies and underlying transactional records. This domain provides clean, deterministic ground truth and isolates specific cognitive failure categories:
1	(1) Clean Cases: Transactions where receipts and policy versions are perfectly aligned and calculations are trivial.

2	(2) Stale Policy Versions (Temporal Mismatch): The transaction date is August 12, 2026. The active policy changed on July 1, 2026 (e.g., lodging limit increased from $200 to $250). The primary agent incorrectly applies the old Jan-June 2026 policy, rejecting a $220 claim.

3	(3) Record/Arithmetic Discrepancies: The overall invoice total matches the requested payout, but summing the individual line items in the receipt reveals a $100 mathematical error. To ensure realistic labels, our annotations account for expected corporate policies like taxes, shipping fees, or pre-negotiated volume discounts before flagging errors.

4	(4) Conflicting Evidence: The receipt shows $150, but the credit card statement ledger shows $100.

5	(5) Shared Upstream Omissions: The transaction requires an “International Travel Form,” but the file is missing from the repository, or the receipt image is completely corrupted.

4.1. Worked Examples
We present three worked examples to illustrate the mechanics of our specialists:
Example 1 (Verifier B Helps on Temporal Mismatch).
•	• Task: Expense claim for travel lodging on August 12, 2026, totaling $220.

•	• Primary Agent A: Applies travel_policy_Q1.pdf (cap is $200), outputs Rejected(Amount).

•	• Trace τ
A

\tau_&#123;A&#125;

: S
A

=
&#123;
travel_policy_Q1.pdf
&#125;

S_&#123;A&#125;=\&#123;\text&#123;&#123;t\hskip 0.0ptr\hskip 0.0pta\hskip 0.0ptv\hskip 0.0pte\hskip 0.0ptl\hskip 0.0pt\_\hskip 0.0ptp\hskip 0.0pto\hskip 0.0ptl\hskip 0.0pti\hskip 0.0ptc\hskip 0.0pty\hskip 0.0pt\_\hskip 0.0ptQ\hskip 0.0pt1\hskip 0.0pt.\hskip 0.0ptp\hskip 0.0ptd\hskip 0.0ptf&#125;&#125;\&#125;

, V
A

=
&#123;
v1.0
&#125;

V_&#123;A&#125;=\&#123;\text&#123;&#123;v\hskip 0.0pt1\hskip 0.0pt.\hskip 0.0pt0&#125;&#125;\&#125;

, 𝒞
A

=
&#123;
"lodging capped at $200"
&#125;

\mathcal&#123;C&#125;_&#123;A&#125;=\&#123;\text&#123;"lodging capped at \$200"&#125;\&#125;

, O
A

=
&#123;
text_matching
&#125;

O_&#123;A&#125;=\&#123;\text&#123;text\_matching&#125;\&#125;

•	• PGV Decision: The selector compares the transaction metadata x
x

(Aug 12) with the policy version tag V
A

V_&#123;A&#125;

(v1.0, ending June 30) to detect that the date falls outside the effective range of the cited policy. It routes to Verifier B (policy-first).

•	• Verifier B Action: Verifier B queries the policy repository metadata, finds travel_policy_Q3.pdf (v2.0, effective July 1), sees the cap is $250. It overrides A’s decision and approves the $220 lodging, producing the correct verdict Approved(220.00).

Example 2 (Verifier C Helps on Arithmetic Discrepancy).
•	• Task: Reconcile invoice for five software licenses. The primary agent A approves the invoice total of $1,245.50.

•	• Primary Agent A: Outputs Approved(1245.50).

•	• Trace τ
A

\tau_&#123;A&#125;

: S
A

=
&#123;
software_invoice_982.pdf
&#125;

S_&#123;A&#125;=\&#123;\text&#123;&#123;s\hskip 0.0pto\hskip 0.0ptf\hskip 0.0ptt\hskip 0.0ptw\hskip 0.0pta\hskip 0.0ptr\hskip 0.0pte\hskip 0.0pt\_\hskip 0.0pti\hskip 0.0ptn\hskip 0.0ptv\hskip 0.0pto\hskip 0.0pti\hskip 0.0ptc\hskip 0.0pte\hskip 0.0pt\_\hskip 0.0pt9\hskip 0.0pt8\hskip 0.0pt2\hskip 0.0pt.\hskip 0.0ptp\hskip 0.0ptd\hskip 0.0ptf&#125;&#125;\&#125;

, O
A

=
&#123;
text_matching
&#125;

O_&#123;A&#125;=\&#123;\text&#123;text\_matching&#125;\&#125;

, but no math or code execution logs.

•	• PGV Decision: The selector notices a high-value transaction approved without any record summation in the trace. It routes to Verifier C (record-first).

•	• Verifier C Action: Verifier C parses the receipt, extracts the five unit prices ($199.00 each), writes and runs a Python script to calculate 5
×

=

5\times 199.00=995.00

. It detects a discrepancy of $250.50. It overrides A’s decision, producing the correct verdict Rejected(Discrepancy:Math).

Example 3 (Shared Upstream Omission: Both Fail, System Defers).
•	• Task: Claim for an international flight. The receipt file is corrupted and shows a blank screen.

•	• Primary Agent A: Guesses the amount from the ledger entry and outputs Approved(850.00).

•	• Trace τ
A

\tau_&#123;A&#125;

: S
A

=
&#123;
flight_receipt_corrupt.pdf
&#125;

S_&#123;A&#125;=\&#123;\text&#123;&#123;f\hskip 0.0ptl\hskip 0.0pti\hskip 0.0ptg\hskip 0.0pth\hskip 0.0ptt\hskip 0.0pt\_\hskip 0.0ptr\hskip 0.0pte\hskip 0.0ptc\hskip 0.0pte\hskip 0.0pti\hskip 0.0ptp\hskip 0.0ptt\hskip 0.0pt\_\hskip 0.0ptc\hskip 0.0pto\hskip 0.0ptr\hskip 0.0ptr\hskip 0.0ptu\hskip 0.0ptp\hskip 0.0ptt\hskip 0.0pt.\hskip 0.0ptp\hskip 0.0ptd\hskip 0.0ptf&#125;&#125;\&#125;

, citation is blank.

•	• PGV Decision: The selector detects a critical source document accessed but zero citation coverage. It flags this as a shared upstream omission and routes to Defer.

•	• Result: The system avoids a false approval by sending the case to human audit, validating Hypothesis 3.

5. Execution Paths and the Governed Core
We keep the governed core fixed: the base model version (e.g., Claude 3.5 Sonnet), task specification, output schemas, and API sandboxing environments are identical across paths. We construct three specialized execution paths:
1	(1) Agent A (Primary): Optimized for fast, end-to-end execution. It uses a standard instruction set, reads documents sequentially, and performs high-level semantic matching.

2	(2) Verifier B (Policy-First): Implemented with an explicit meta-policy parser. It queries document modification dates, extracts temporal rules, and cross-checks the validity window of every assertion.

3	(3) Verifier C (Record-First): Implemented with a code-execution harness. It extracts structured tables from receipts using OCR/JSON parsers and executes calculations in an isolated Python sandbox. To ensure trace faithfulness, we derive all execution metrics directly from sandboxed shell and tool-call logs rather than relying on self-reported agent summaries.

5.1. Controlled Source-Access vs. Procedural Ablation
To measure whether the routing benefit comes from increased source access or specialized procedures, we promote a controlled
×
2\times 2
ablation study directly to the main analysis:
•	• Source-Ablated Setup (Procedural Only): We give both B and C access to the *exact same* raw files. However, we keep their procedures separate (B uses semantic temporal reasoning; C uses OCR and Python summation).

•	• Procedure-Ablated Setup (Source Only): We use a single verification procedure (a standard agent prompt) but restrict its inputs (B only gets policies; C only gets receipts).

This ablation allows us to separate the causal contribution of procedural specialization from information asymmetry. We analyze this 2x2 factorial design by measuring the interaction effect between Source Access and Reasoning Procedure. A positive interaction term support the causal interpretation that **distinct reasoning procedures are the primary driver of complementary failure modes**, confirming that harness diversity is about “how” agents think, not just “what” they see.
6. Escalation and Evaluation Policies
To prevent the selector from learning a static mapping from task categories (which would bypass the need for runtime trace analysis), we strictly separate the escalation trigger from the verifier choice. We freeze an anomaly-detecting escalation trigger
E
E
on a development split:

E
⁡
x
y
^
A
τ
A
=
&#123;
if
Amount
>
$
∨
𝒞
A
=
∅
∨
Uncertainty
>
∨
Anomaly

τ
A
otherwise
E(x,\hat&#123;y&#125;_&#123;A&#125;,\tau_&#123;A&#125;)=\begin&#123;cases&#125;1&\text&#123;if &#125;\text&#123;Amount&#125;>\$500\lor\mathcal&#123;C&#125;_&#123;A&#125;=\emptyset\lor\text&#123;Uncertainty&#125;>0.4\lor\text&#123;Anomaly&#125;(\tau_&#123;A&#125;)\\ 0&\text&#123;otherwise&#125;\end&#123;cases&#125;

where
Anomaly

τ
A
=
\text&#123;Anomaly&#125;(\tau_&#123;A&#125;)=1
when trace inconsistencies are detected (e.g., the policy document’s effective dates mismatch the transaction date, or transaction records show calculations were accepted without executing any computational tool calls in
O
A
O_&#123;A&#125;
). Uncertainty is defined as the primary model’s token-level average log-entropy on its final compliance verdict. This trigger grounds escalation in deterministic trace audit.
By keeping the escalation decisions *identical* across all routed policies, we ensure a perfect paired-case comparison of the routing strategies themselves. We compare nine policies on the evaluation split:
1	(1) Agent A Alone: No verification; the initial verdict is accepted.

2	(2) Same-Harness Retry: If escalated, Agent A is run again with a fresh context under a matched budget. This controls for stochasticity and self-correction.

3	(3) Escalation + Fixed Verifier B: If escalated, the system always routes to Verifier B.

4	(4) Escalation + Fixed Verifier C: If escalated, the system always routes to Verifier C.

5	(5) Escalation + Task-Type Heuristic: If escalated, the system routes based on task metadata (e.g., if task is “Travel Expense”, run B; if “Procurement Invoice”, run C).

6	(6) Escalation + Run Both (B + C): Run both verifiers and defer to human audit if they disagree, representing a complete but expensive checker panel.

7	(7) Escalation + DES Input-Only Selector: Routes based on task features x
x

using Dynamic Ensemble Selection without access to the runtime trace τ
A

\tau_&#123;A&#125;

8	(8) Escalation + Provenance-Guided Selector (π
prov

\pi_&#123;\text&#123;prov&#125;&#125;

): Routes based on trace features τ
A

\tau_&#123;A&#125;

using a decision tree trained on the development split.

9	(9) Oracle Selector: Perfect upper bound routing (routes to the verifier that actually succeeds on each case).

6.1. Isolated Execution and Oracle Diagnostic
We run both Verifier B and Verifier C on every evaluation case in isolation, logging their independent outcomes. We then use these logged outcomes to score the frozen selection policies. This isolated design has two benefits:
•	• Reproducibility: Replaying the selection decisions from logged verifications guarantees that no verifier outputs leak into each other.

•	• Oracle Benchmark: We construct an **Oracle Selector** representing the theoretical upper bound of recovery (choosing whichever verifier actually succeeds on that case).

7. Measurements and Joint Failure Metrics
Following the mathematical framework of Shared Blindness (1), we report:
•	• Marginal Error Rates: p
A

p
B

p
C

p_&#123;A&#125;,p_&#123;B&#125;,p_&#123;C&#125;

•	• Conditional Co-failure: C
B
|
A

=
Pr
⁡
F
B

=

∣
F
A

=

C_&#123;B|A&#125;=\Pr(F_&#123;B&#125;=1\mid F_&#123;A&#125;=1)

and C
C
|
A

=
Pr
⁡
F
C

=

∣
F
A

=

C_&#123;C|A&#125;=\Pr(F_&#123;C&#125;=1\mid F_&#123;A&#125;=1)

•	• Co-failure Lift: L
A

B

=
p
A

B

p
A

p
B

L_&#123;AB&#125;=\frac&#123;p_&#123;AB&#125;&#125;&#123;p_&#123;A&#125;p_&#123;B&#125;&#125;

and L
A

C

=
p
A

C

p
A

p
C

L_&#123;AC&#125;=\frac&#123;p_&#123;AC&#125;&#125;&#123;p_&#123;A&#125;p_&#123;C&#125;&#125;

7.1. Primary Endpoint
Our primary endpoint is the **expected cost-sensitive loss** on the evaluation split
𝒟
eval
\mathcal&#123;D&#125;_&#123;\text&#123;eval&#125;&#125;
:

Expected Loss
=
|
𝒟
eval
|

∑
i
=
|
𝒟
eval
|
ℒ
⁡
y
final
i
y
true
i
a
i
\text&#123;Expected Loss&#125;=\frac&#123;1&#125;&#123;|\mathcal&#123;D&#125;_&#123;\text&#123;eval&#125;&#125;|&#125;\sum_&#123;i=1&#125;^&#123;|\mathcal&#123;D&#125;_&#123;\text&#123;eval&#125;&#125;|&#125;\mathcal&#123;L&#125;(y_&#123;\text&#123;final&#125;&#125;^&#123;(i)&#125;,y_&#123;\text&#123;true&#125;&#125;^&#123;(i)&#125;,a^&#123;(i)&#125;)

We also report secondary metrics: deferral rate, verifier recovery before adjudication, harmful overrides (where a verifier overrides a correct initial verdict), and token/latency overhead.
7.2. Pilot and Statistical Power Plan
Our sample size plan focuses on the **discordant cases**—instances where the two routing choices lead to different final verdicts. To calculate statistical power rigorously, we employ the **Exact Binomial Sign Test** (calculating exact cumulative probabilities of the binomial distribution) rather than relying on normal approximations, which break down on small discordant subsets.
Let
r
disc
r_&#123;\text&#123;disc&#125;&#125;
be the rate of discordant cases in the population. In a pilot run of
N
pilot
=
N_&#123;\text&#123;pilot&#125;&#125;=100
escalated error cases, we measure
r
disc
r_&#123;\text&#123;disc&#125;&#125;
. Let
ψ
\psi
be the proportion of discordant cases where PGV is correct. For the weak baseline comparison (PGV vs Fixed B), where
ψ
=
\psi=100.0\%
and
r
disc
=
r_&#123;\text&#123;disc&#125;&#125;=18.0\%
, the exact binomial test requires
discordant pairs, translating to a target sample size of **
escalated cases**.
However, for the harder baseline comparison (PGV vs the Task Heuristic), the effect size is significantly smaller: our pilot reveals
r
disc
=
r_&#123;\text&#123;disc&#125;&#125;=5.0\%
and
ψ
=
\psi=80.0\%
. To establish significance on this competitive baseline, the exact binomial test requires
discordant pairs, translating to a much larger target of **
escalated cases**. We plan our empirical study to target this hard baseline. To control for multiple comparisons across our eight non-oracle policies, we apply a Bonferroni correction, adjusting our target significance level to
α
adj
=
/
\alpha_&#123;\text&#123;adj&#125;&#125;=0.05/8
For our continuous primary cost endpoint, we apply a **Wilcoxon signed-rank test** or paired bootstrap on per-case loss values to establish statistical significance. To handle non-independence of cases drawn from the same document families, we treat the document family as the unit of clustering. We apply a clustered bootstrap to estimate the true variance, adjusting our sample sizes upwards by the design effect. Pilot data is strictly held out from evaluation.
8. Pipeline Validation and Sensitivity Simulation
To validate our evaluation pipeline and understand how PGV behaves under varying signal strengths, we execute our simulation pilot over
simulated compliance runs. The simulation serves to validate the power calculations, test our cost estimators under explicit pricing, and perform a sensitivity analysis.
(a) Reliability-Cost Frontier
(b) Sensitivity Analysis
Figure 1. Validation Simulation Pilot Results. Panel (a) displays system reliability (1 - uncaught error rate) against expected cost per case. Provenance-Guided Verification (PGV) achieves the optimal cost-reliability balance, outperforming task heuristics and fixed verifier baselines. Panel (b) shows the sensitivity analysis: expected cost per case plotted against the classification accuracy (fidelity) of the trace selector, mapping the break-even trace fidelity (
79.0\%
) required to beat the task heuristic.
Table 2 outlines the comparative metrics of the simulated policies under our cost-sensitive joint loss function, using the explicit parameters
C
A
=
C_&#123;A&#125;=1.0
C
B
=
C_&#123;B&#125;=1.5
C
C
=
C_&#123;C&#125;=1.5
C
def
=
C_&#123;\text&#123;def&#125;&#125;=10.0
, and
C
err
=
C_&#123;\text&#123;err&#125;&#125;=30.0
Table 2. Simulation Policy Performance Metrics.
Policy
Uncaught Error Rate
Deferral Rate
Expected Cost / Case
Verifier Invocations / Case
Agent A Alone
$11.04
Same-Harness Retry
$9.88
Best Fixed Verifier B
$6.94
Best Fixed Verifier C
$7.13
Task Heuristic
$5.51
DES Input-Only
$5.71
Run Both (B + C)
$6.89
PGV (Ours)
$5.33
Oracle Selector
$4.42
Table 3. Expected Failure Recovery Matrix.
Failure Category
Base Probability
Primary Agent A Error Rate
Verifier B Recovery Rate
Clean Case
Stale Policy Version
Record Discrepancy
Conflicting Evidence
Shared Upstream Omission
8.1. Analysis of Findings and Sensitivity Sweep
As shown in Table 2, our simulation pilot reveals that:
•	• **Explanation of Invocation Rates:** The escalation trigger results in a 37.0

37.0\%

escalation rate (meaning 37.0

37.0\%

of cases require verification). Fixed Verifier B and C invoke verifiers on every escalated case (0.37 calls per case). In contrast, the Task Heuristic, DES, and PGV invoke only 0.28 verifiers per case. This is because on “shared omission” cases (which represent 10

•	• **Same-Harness Retry Math:** Same-Harness Retry runs an additional primary agent on escalated cases (adding 0.37
×

=
$

0.37\times 1.0=\$0.37

), but saves 5.12

5.12\%

of error penalties (0.0512
×

=
$

0.0512\times 30=\$1.536

). This results in a final cost of 11.04
+

−

=
$

11.04+0.37-1.536=\$9.88

, matching our simulated output.

•	• **H3 Direct-to-Defer Metrics:** Our selector achieves an Omission Deferral Rate (Recall) of 99.7

99.7\%

on missing source files, while maintaining a clean/correct false deferral rate of only 2.6

2.6\%

•	• **Sensitivity Sweep:** Running a sweep over trace selector classification fidelity (Figure 1b) demonstrates that **the break-even trace fidelity required for PGV to outperform the metadata-only Task Heuristic is 79.0

79.0\%

**. Above this fidelity, trace-based routing adds positive economic value, capping expected cost at $5.33 (which closes 17

9. Longer-Term Research Agenda
We propose three follow-up studies to expand the PGV framework:
Study 1 (Active Evidence Acquisition).
•	• Hypothesis: When every available check depends on the same inadequate or missing source, the system can identify the specific missing observation and issue a targeted query to acquire it, rather than simply failing or deferring.

•	• Cheapest Disconfirming Experiment: Restrict a policy verifier’s context by removing a single key paragraph. Compare an agent that can dynamically query a search API for that paragraph with one that only has a static Defer option. If the active agent does not improve accuracy at a lower latency, the hypothesis is disconfirmed.

•	• Observable Success Criterion: A statistically significant reduction in human deferrals (
>

>30\%

) with zero increase in false approvals on the same missing-context suite.

Study 2 (Transfer Across Harness and Model Upgrades).
•	• Hypothesis: A verifier’s declared capabilities and measured co-failure profile on a legacy model can predict its recovery rate after upgrading the primary model or changing the task distribution, minimizing the need for full recalibration.

•	• Cheapest Disconfirming Experiment: Train a provenance selector on Claude 3 Haiku traces. Evaluate it directly on Claude 3.5 Sonnet traces. If the routing regret is statistically indistinguishable from a random routing policy, the hypothesis is disconfirmed.

•	• Observable Success Criterion: Retaining
>

>80\%

of the selection value on the upgraded model family without retraining the decision tree.

Study 3 (Verification Over Long Workflows).
•	• Hypothesis: Keeping evidence lineage across multi-agent handoffs allows the system to identify the earliest unsupported decision in a long workflow and recheck only the downstream work that depends on it, saving substantial computation over full reruns.

•	• Cheapest Disconfirming Experiment: Run a 10-step code-generation and deployment workflow. Induce a bug at Step 2. Compare a lineage-aware rechecker (which only replays steps 2–10, modeled using safe regression test selection techniques (14, 15)) against a full rerun of all 10 steps. If the lineage-aware rechecker fails to catch downstream dependent bugs or has identical execution costs, the hypothesis is disconfirmed.

•	• Observable Success Criterion: A 2
×

2\times

reduction in token cost and latency with identical final task accuracy compared to full-workflow reruns.
