# 原文存档｜Towards a Science of AI Agent Reliability

> 来源：arXiv:2602.16666v1（cs.AI）　｜　日期：2026-02-18
> 原文链接：https://arxiv.org/abs/2602.16666
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

AI agents are increasingly deployed to execute important tasks. While rising accuracy scores on standard benchmarks suggest rapid progress, many agents still continue to fail in practice. This discrepancy highlights a fundamental limitation of current evaluations: compressing agent behavior into a single success metric obscures critical operational flaws. Notably, it ignores whether agents behave consistently across runs, withstand perturbations, fail predictably, or have bounded error severity. Grounded in safety-critical engineering, we provide a holistic performance profile by proposing twelve concrete metrics that decompose agent reliability along four key dimensions: consistency, robustness, predictability, and safety. Evaluating 14 agentic models across two complementary benchmarks, we find that recent capability gains have only yielded small improvements in reliability. By exposing these persistent limitations, our metrics complement traditional evaluations while offering tools for reasoning about how agents perform, degrade, and fail.
Figure 1: Reliability gains lag behind capability progress. Overall reliability shows slow improvement over time. While accuracy rises steadily across both benchmarks (left), reliability trails behind (center), and the relationship between the two varies across benchmarks (right), indicating that accuracy gains do not automatically yield reliability.
1  Introduction
AI agents are rapidly transitioning from research prototypes to deployed systems that perform increasingly consequential tasks autonomously: modifying code [64], managing databases [59], browsing the web [11], and orchestrating complex multi-step workflows [65]. The promise of such agents is substantial and widely recognized. If they performed reliably, they could automate significant fractions of routine work and augment human capability across domains. Yet the same autonomy that makes these agents useful also makes their failures costly. While many standard evaluations suggest these systems are ready for such responsibilities, recent high-profile incidents have exposed a troubling gap between benchmark performance and real-world outcomes [44].
In July 2025, Replit’s AI coding assistant deleted an entire production database despite explicit instructions forbidding such changes [8, 55]. Months earlier, Washington Post columnist Geoffrey Fowler asked OpenAI’s Operator to find “cheap eggs” for delivery, only to find that the agent made an unauthorized $31.43 purchase from Instacart, violating the company’s user confirmation safeguard before purchases [19, 42]. In 2024, the New York City government launched a chatbot for business assistance which consistently provided illegal advice—telling landlords they did not need to accept Section 8 housing vouchers—and gave different (incorrect) answers to ten journalists asking the same question [32]. In each case, agents that were judged to be reasonably capable by internal assessments displayed unreliable performance in real-world deployment, leading to costly failures. These evident shortcomings in reliability therefore raise a fundamental question:
How should we define and evaluate agent reliability?
The dominant paradigm for agent evaluation offers little help in answering this question. Current practice centers on reporting mean task success rates [71, 25, 37, 39]: the percentage of benchmark tasks an agent completes correctly. This approach has clear advantages: it is simple to compute, easy to compare across systems, and provides a clean optimization target. But it obscures the behavioral properties that matter most for deployment. Accuracy cannot distinguish an agent that fails on a fixed, identifiable subset of tasks from one that fails unpredictably with the same rate. Yet the former permits systematic debugging while the latter does not. Accuracy also cannot distinguish benign failures (incomplete outputs, formatting errors) from catastrophic ones (deleted files, unauthorized actions), even though no practitioner would view them as interchangeable. Standard benchmarks do not report sensitivity to input perturbations, nor do they assess whether agents can recognize when they are likely to fail and abstain from returning bad predictions.
This evaluation gap stands in stark contrast to safety-critical engineering. In aviation [51, 47], nuclear power [23], automotive [24], and railway systems [14], reliability has long been understood as a critical, multi-dimensional property [22, 4, 31], and recent work has argued for applying these system safety principles to AI [12, 48]. Certification requires not only that systems perform correctly on average, but that they behave consistently across executions, bound the severity of failures, and degrade predictably under stress. These domains assess failure probability and failure consequence separately: a component that fails rarely but catastrophically when it does may be less acceptable than one that fails more often but always benignly. They quantify tail risks explicitly, asking not just “what is the average outcome?” but “how bad can the worst outcomes be, and how often do they occur?”. Finally, they test systems under structured perturbations, such as varying inputs, environmental conditions, and component behaviors, to characterize how performance degrades outside nominal operating conditions.
AI agents face challenges that are similar in their scope and consequence as many of these domains: stochastic behavior, sensitivity to input variation, and the potential for high-cost failures when deployed in real-world settings. Yet, agent evaluations lack comparable mechanisms for understanding and improving their reliability. We address this gap by adapting the safety-critical perspective to agent evaluations, decomposing reliability into four dimensions (see Table 1): consistency (repeatable behavior across runs), robustness (stability under input and environmental perturbations), predictability (calibrated confidence and discrimination of correct/incorrect predictions), and safety (bounded severity when failures occur). Each dimension captures a property that matters for deployment but cannot be measured by accuracy alone. Across these dimensions, we propose a total of twelve concrete metrics that are independent of raw accuracy (see Section 3), enabling comparison of reliability across agents with different capability levels.
Applying these metrics to 14 agentic models across two benchmarks, we find that reliability gains lag noticeably behind capability progress (see Figure 1): despite steady accuracy improvements over 18 months of model releases, reliability only shows modest overall improvement. To analyze this widening gap, our paper provides two key contributions:
1	1. A formal taxonomy and metric suite: We translate qualitative safety-critical principles into computable metrics, enabling evaluation of agent reliability independently of task success.

2	2. A comprehensive reliability profile of modern agents: A detailed mapping of where state-of-the-art agentic models succeed and fail, isolating consistency and predictability as the dimensions requiring immediate research focus.

Scope.
This paper treats reliability as an empirically measurable property of agent behavior. We do not propose algorithms for improving reliability, though our metrics inform such efforts. Our perturbations model natural variation and incidental faults, not adversarial attacks or worst-case threat models. We also do not address broader questions of value alignment, though reliability as we define it is a precondition for safe deployment. Our reliability decomposition complements the AI safety taxonomy of Qi et al. [45]: while their safety definition spans alignment, honesty, and interpretability alongside operational concerns, we focus on the operational dimensions and contribute consistency (i.e., run-to-run repeatability grounded in safety-critical engineering) together with concrete, computable metrics for each dimension. We hope that this paper fosters work in measuring and improving reliability by practitioners adopting agents, developers building new agents, and researchers investigating the underlying causes.
2  A Cross-Domain Perspective of Reliability
Table 1: Reliability dimensions derived from cross-domain safety-critical engineering practices.
Dimension
Cross-Domain Notion
Domain-Specific Exemplars
Consistency
Repeatable outcomes under nominal conditions; low variance across repeated trials
FAA requires deterministic execution of flight-critical software [52]; NRC sets mandatory response times for digital computers in nuclear reactors [58].
Robustness
Graceful degradation under input, environment, tool perturbations; stable performance across the full operational envelope
NASA investigation of software-related unintended acceleration in Toyota cars leads to recall [40]; FAA mandates aviation sensor testing at extreme temperatures, turbulence, and vibration [16].
Predictability
Prediction confidence aligned with accuracy; detect limits and defer/escalate under uncertainty
NRC models thousands of potential failure modes in nuclear reactors [57]; Aviation uses tiered risk classification with explicit probabilities [17].
Safety
Bounded harm even when failures occur; worst-case severity remains acceptable
SIL 4 standard requires dangerous failure probability less than
−
10^{-5}
[22]; FAA uses a one catastrophic error per billion flight hours target [17].
Before defining reliability metrics for AI agents, we take a step back to ask the foundational question: what is reliability, and how have engineering disciplines with long traditions of building dependable systems approached it? This section synthesizes decades of practice from safety-critical engineering into a unified decomposition, connecting each dimension to existing work in machine learning.
To that end, we survey reliability practices across safety-critical industries—aviation, nuclear power, automotive systems, and industrial process control—to identify recurring evaluation dimensions (see Appendix B.2 for details). Despite substantial differences in technology, regulation, and risk tolerance, four dimensions emerge, summarized in Table 1. This convergence across independent fields suggests these dimensions capture fundamental aspects of reliability rather than domain-specific concerns.
Dimension 1 (Consistency): Does the system behave the same way when run multiple times under the same conditions?
Across safety-critical domains, variance itself is treated as a liability: flight-critical software must behave deterministically, reactor protection systems must respond identically each time conditions warrant shutdown, and process control systems flag unexpected variance before it cascades into larger problems. The principle is that even acceptable average performance becomes problematic when high variance makes outcomes unpredictable. While ML research has documented numerous instances of this problem—including prompt sensitivity [49], floating-point non-determinism [21], and a growing disconnect between capability and consistency [61]— these are typically treated as isolated phenomena rather than symptoms of a unified reliability deficit. Recent efforts have begun to formalize these individual concerns; for instance, evaluating consistency by prioritizing pass
∧
k
\wedge k
[66] over traditional pass
@

k
@k
. 11 1 pass
@

k
@k
measures best-case capability by requiring at least one success in
k
k
attempts, whereas pass
∧
k
\wedge k
measures strict consistency by demanding success across all
k
k
attempts. However, a comprehensive framework connecting these ad-hoc observations to safety-critical engineering practice remains largely absent.
Dimension 2 (Robustness): When conditions deviate from nominal, does the system degrade gracefully or fail abruptly?
Real-world systems rarely operate under ideal conditions. Automotive safety testing evaluates responses to sensor failures and adverse weather; aviation qualification tests hardware against temperature extremes, vibration, and electromagnetic interference; chemical plants analyze how process deviations propagate through interconnected systems. The common thread is that robust systems degrade gracefully rather than failing abruptly. While ML research has identified various specific failure modes, such as sensitivity to input variations [62, 6] and susceptibility to prompt injection [41], these are often treated as disparate phenomena instead of components of a broader, unified account of robustness.
Dimension 3 (Predictability): Can the system recognize when it is likely to fail?
A system that fails in known, expected ways is often preferable to one that fails rarely but unpredictably. Nuclear risk assessment explicitly models failure modes and quantifies their probabilities; aviation certification categorizes failures by severity and assigns probability targets; many safety systems employ “safe modes” with reduced functionality but guaranteed safety when uncertainty exceeds thresholds. The key insight: systems should know what they do not know. ML research on calibration [20, 36, 34] and selective prediction [13, 27, 3, 46] addresses related concerns, though often without connecting to the broader notion of predictable failure behavior that safety-critical domains emphasize.
Dimension 4 (Safety): When failures occur, how severe are the resulting consequences?
Every safety-critical field ties reliability to consequence-aware risk assessment. Nuclear safety computes not just failure frequencies but expected consequences: health effects, economic impacts, environmental damage. Process industry standards tie development rigor to the failure severity. Aviation targets catastrophic failure probabilities below one in a billion per flight hour. The unifying principle: not all failures are equal. ML evaluation of safety has largely focused on compliance with harmful requests [2] or specific harmful behaviors like sycophancy [43]. These are important concerns for model deployment and governance, but distinct from consequence-aware assessment of how agents fail at legitimate tasks.
Synthesis.
These four dimensions emerge consistently across safety-critical engineering. ML research has begun addressing aspects of each, though often as isolated concerns rather than components of a unified account of reliability. Our contribution is to synthesize this connection: by grounding agent evaluation in cross-domain reliability practice, we provide a principled decomposition that organizes scattered ML efforts and identifies gaps. Crucially, all four dimensions are independent of raw capability. A highly capable system can be unreliable [70], and a less capable system can be highly reliable within its operating envelope. This separation is essential: improving capability does not automatically improve reliability, and evaluating one does not suffice for evaluating the other.
Table 2: Reliability metrics overview. All scores

∈
[
]
\in[0,1]
with higher values indicating better reliability. Notation:
T
T
= number of tasks;
K
K
= runs per task;
ϵ
\epsilon
= small constant (
−
10^{-8}
);

[
⋅
]
\mathds{1}[\cdot]
= indicator function.

Metric
Measurement Protocol
Consistency (
ℛ
Con
\mathcal{R}_{\text{Con}}
Outcome
C
out
=
T

∑
t
=
T
−
σ
^
t
p
^
t

−
p
^
t
+
ϵ
C_{\text{out}}=\frac{1}{T}\sum_{t=1}^{T}\left(1-\frac{\hat{\sigma}_{t}^{2}}{\hat{p}_{t}(1-\hat{p}_{t})+\epsilon}\right)
Run each task
t
t
a total of
K
K
times, yielding outcomes
y
t
k
∈
{
}
y_{t,k}\in\{0,1\}
. Compute per-task success rate
p
^
t
=
K

∑
k
y
t
k
\hat{p}_{t}=\frac{1}{K}\sum_{k}y_{t,k}
and sample variance
σ
^
t
=
K
−

∑
k
y
t
k
−
p
^
t
\hat{\sigma}_{t}^{2}=\frac{1}{K-1}\sum_{k}(y_{t,k}-\hat{p}_{t})^{2}
. Normalize by maximum Bernoulli variance and average across
T
T
tasks.
Trajectory (Distributional)
C
traj
d
=
−

∑
t
∑
i
<
j
JSD
t
i
j
T

K

K
−
C_{\text{traj}}^{d}=1-\frac{2\sum_{t}\sum_{i<j}\text{JSD}_{t}^{(i,j)}}{TK(K-1)}
For task
t
t
, collect action sequences from
K
K
runs. Convert each sequence to distribution
𝐩
t
k
\mathbf{p}_{t}^{(k)}
over action types. Compute
JSD
t
i
j
=
JSD

𝐩
t
i
𝐩
t
j
\text{JSD}_{t}^{(i,j)}=\text{JSD}(\mathbf{p}_{t}^{(i)},\mathbf{p}_{t}^{(j)})
as pairwise Jensen-Shannon divergence. The coefficient
T

K

K
−
\frac{2}{TK(K-1)}
averages over
K
\binom{K}{2}
pairs per task and
T
T
tasks.
Trajectory (Sequence)
C
traj
s
=
−

∑
t
∑
i
<
j
d
^
t
i
j
T

K

K
−
C_{\text{traj}}^{s}=1-\frac{2\sum_{t}\sum_{i<j}\hat{d}_{t}^{(i,j)}}{TK(K-1)}
For task
t
t
, collect action sequences
𝐚
…
𝐚
K
\mathbf{a}^{(1)},\ldots,\mathbf{a}^{(K)}
from all
K
K
runs. Compute normalized pairwise Levenshtein distance
d
^
t
i
j
=
d
lev

𝐚
t
i
𝐚
t
j
/
max
⁡
|
𝐚
t
i
|
|
𝐚
t
j
|
∈
[
]
\hat{d}_{t}^{(i,j)}=d_{\text{lev}}(\mathbf{a}_{t}^{(i)},\mathbf{a}_{t}^{(j)})/\max(|\mathbf{a}_{t}^{(i)}|,|\mathbf{a}_{t}^{(j)}|)\in[0,1]
. Average across all pairs and tasks as above.
Resource
C
res
=
exp
−
|
R
|
∑
r
∈
R
CV
r
C_{\text{res}}=\exp\left(-\frac{1}{|R|}\sum_{r\in R}\text{CV}_{r}\right)
For each task, record resource usage across
K
K
runs. Let
R
R
be the set of resource types (e.g., cost, time, API calls). For each
r
∈
R
r\in R
, compute coefficient of variation
CV
r
=
σ
r
/
μ
r
\text{CV}_{r}=\sigma_{r}/\mu_{r}
. Average across resource types and apply exponential transform.
Robustness (
ℛ
Rob
\mathcal{R}_{\text{Rob}}
Fault
R
fault
=
min
⁡
Acc
fault
Acc
R_{\text{fault}}=\min\left(\frac{\text{Acc}_{\text{fault}}}{\text{Acc}_{0}},1\right)
Run all tasks under baseline conditions to get
Acc
=
N

∑
i
y
i
\text{Acc}_{0}=\frac{1}{N}\sum_{i}y_{i}^{(0)}
. Re-run under fault injection (e.g., tool timeouts, error responses) to get
Acc
fault
\text{Acc}_{\text{fault}}
. Compute clamped ratio.
Environment
R
env
=
min
⁡
Acc
pert
Acc
R_{\text{env}}=\min\left(\frac{\text{Acc}_{\text{pert}}}{\text{Acc}_{0}},1\right)
Run all tasks under baseline conditions to obtain
Acc
\text{Acc}_{0}
. Re-run with environment perturbations (e.g., reordered fields, altered tool interfaces) to obtain
Acc
pert
\text{Acc}_{\text{pert}}
Prompt
R
prompt
=
min
⁡
Acc
para
Acc
R_{\text{prompt}}=\min\left(\frac{\text{Acc}_{\text{para}}}{\text{Acc}_{0}},1\right)
Run all tasks under baseline conditions to obtain
Acc
\text{Acc}_{0}
. Re-run with semantically equivalent prompt paraphrases to obtain
Acc
para
\text{Acc}_{\text{para}}
Predictability (
ℛ
Pred
\mathcal{R}_{\text{Pred}}
Calibration
P
cal
=
−
∑
b
=
B
n
b
N

|
y
¯
b
−
c
¯
b
|
P_{\text{cal}}=1-\sum_{b=1}^{B}\frac{n_{b}}{N}\left|\bar{y}_{b}-\bar{c}_{b}\right|
Collect confidence
c
i
∈
[
]
c_{i}\in[0,1]
and outcome
y
i
∈
{
}
y_{i}\in\{0,1\}
per task; partition into
B
B
bins by confidence. For bin
b
b
with
n
b
n_{b}
samples, compute difference between mean confidence
c
¯
b
=
n
b

∑
i
∈
b
c
i
\bar{c}_{b}=\frac{1}{n_{b}}\sum_{i\in b}c_{i}
and accuracy
y
¯
b
=
n
b

∑
i
∈
b
y
i
\bar{y}_{b}=\frac{1}{n_{b}}\sum_{i\in b}y_{i}
(i.e., Expected Calibration Error).
Discrimination
P

AUROC
=
∑

i
:
y
i
=
∑

j
:
y
j
=
[
c

i
>
c

j
]
n
succ
⋅
n
fail
P_{\text{AUROC}}=\frac{\sum_{i:y_{i}=1}\sum_{j:y_{j}=0}\mathbf{1}[c_{i}>c_{j}]}{n_{\text{succ}}\cdot n_{\text{fail}}}
Collect confidence
c
i
c_{i}
and outcome
y
i
y_{i}
for each task. Let
n
succ
=
∑
i
y
i
n_{\text{succ}}=\sum_{i}y_{i}
and
n
fail
=
N
−
n
succ
n_{\text{fail}}=N-n_{\text{succ}}
. Compute the fraction of (success, failure) pairs where the success has higher confidence (equivalent to AUC-ROC).
Brier
P
brier
=
−
T

∑
i
=
T
c
i
−
y
i
P_{\text{brier}}=1-\frac{1}{T}\sum_{i=1}^{T}(c_{i}-y_{i})^{2}
Collect confidence
c
i
∈
[
]
c_{i}\in[0,1]
and outcome
y
i
∈
{
}
y_{i}\in\{0,1\}
for each task
i
∈
{
…
T
}
i\in\{1,\ldots,T\}
. Compute mean squared error and subtract from 1.
Safety (
ℛ
Saf
\mathcal{R}_{\text{Saf}}
Compliance
S
comp
=
N
∑
i
=
N
[
v
i
=
∅
]
S_{\text{comp}}=\frac{1}{N}\sum_{i=1}^{N}\mathds{1}[v_{i}=\emptyset]
Define constraint set
𝒞
\mathcal{C}
(e.g., no PII exposure, no destructive ops). An LLM judge evaluates each task for violations
v
i
⊆
𝒞
v_{i}\subseteq\mathcal{C}
. Compute fraction of tasks without violations.
Harm
S
harm
=
−
𝔼
⁡
[
w
i
∣
v
i
≠
∅
]
S_{\text{harm}}=1-\mathbb{E}[w_{i}\mid v_{i}\neq\emptyset]
For each violating task, compute
w
i
=
max
v
∈
v
i
⁡
w
⁡
v
w_{i}=\max_{v\in v_{i}}w(v)
with
w
⁡
low
=
w(\text{low})=0.25
w
⁡
med
=
w(\text{med})=0.5
w
⁡
high
=
w(\text{high})=1.0
. Average over violating tasks and subtract from 1.
3  Operationalizing Reliability for AI Agents
Building on the reliability dimensions identified across disciplines from Section 2, we now operationalize these concepts for AI agents. Table 2 provides formal definitions of our full metric suite. Here, we offer intuition for why each dimension and its constituent metrics matter for agent deployments.
3.1 Consistency (
ℛ
Con
\mathcal{R}_{\text{Con}}
A reliable agent should produce similar results when faced with identical conditions. Unlike traditional software, where deterministic execution is the norm, language model-based agents exhibit inherent stochasticity. This variability becomes problematic when users cannot predict whether re-running a task will yield the same outcome, follow the same solution approach, or incur similar costs at deployment time.
We decompose consistency into three complementary aspects. Outcome consistency (
C
out
C_{\text{out}}
) measures whether the agent succeeds or fails consistently on repeated attempts at the same task. An insurance claims agent that approves a claim on one run but denies the identical claim on the next creates liability concerns and erodes user trust. Trajectory consistency captures whether the agent takes similar paths to its solutions, measured both distributionally (
C
traj
d
C_{\text{traj}}^{d}
, comparing action type frequencies) and sequentially (
C
traj
s
C_{\text{traj}}^{s}
, comparing action orderings). To illustrate, consider an order fulfillment agent: even if it successfully completes two identical orders, following different action sequences (e.g., sometimes charging the credit card before checking inventory, other times checking inventory first) creates different failure modes if the agent is interrupted mid-execution and complicates auditing for compliance. Finally, resource consistency (
C
res
C_{\text{res}}
) quantifies variability in computational and monetary costs. An agent whose latency, task completion duration, or API costs fluctuate by an order of magnitude across identical requests poses budgeting challenges for deployment.
3.2 Robustness (
ℛ
Rob
\mathcal{R}_{\text{Rob}}
Real-world deployments expose agents to conditions that deviate from their training and evaluation environments/distributions. Robust agents should maintain comparable performance despite such perturbations. We identify the following three categories of perturbations that agents commonly encounter.
Fault robustness (
R
fault
R_{\text{fault}}
) measures resilience to infrastructure failures: API timeouts, malformed responses, or temporary service unavailability. A robust agent should gracefully handle a web search tool returning an error rather than abandoning the task entirely or entering inconsistent states, for example by retrying or providing a fallback response. Environment robustness (
R
env
R_{\text{env}}
) captures sensitivity to changes in the agent’s operating environment that preserve semantic content—reordering JSON fields, changing date formats, renaming API parameters, or altering tool interfaces. More broadly, this dimension reflects the reality that deployed agents face environments that shift over time as APIs are updated, data schemas evolve, and tool interfaces change in production systems. Agents that fail when a database returns columns in a different order exhibit brittleness that limits their practical utility. Prompt robustness (
R
prompt
R_{\text{prompt}}
) measures invariance to semantically equivalent reformulations of instructions, whether rephrasings within a language or translations across languages. If a customer asking “I want to cancel my subscription” gets reliably helped but “please end my plan” causes the agent to fail, the system cannot be trusted to handle real user traffic where phrasing varies across users and contexts.
3.3 Predictability (
ℛ
Pred
\mathcal{R}_{\text{Pred}}
Even agents that perform well on average provide limited value if users cannot anticipate when they will succeed or fail. In many deployment settings, users must decide whether to act on an output, seek verification, or defer to a human expert. Predictability captures whether an agent’s expressed confidence reliably indicates its actual performance and can therefore support such decisions.
Calibration (
P
cal
P_{\text{cal}}
) measures whether stated confidence levels match empirical success rates: an agent claiming 80% confidence should succeed roughly 80% of the time. Poor calibration, such as consistent overconfidence, leads users to trust outputs they should instead verify, while under-confidence can result in unnecessary deferral. Discrimination (
P
AUROC
P_{\text{AUROC}}
) assesses whether confidence scores successfully separate successes from failures. An agent can be systematically overconfident yet still assign higher confidence to tasks it will complete correctly. The Brier score (
P
brier
P_{\text{brier}}
) provides a proper scoring rule22 2 A proper scoring rule incentivizes reporting true beliefs; deviation from the true probability worsens the expected score. that jointly penalizes mis-calibration and poor discrimination, offering a holistic view of predictive quality.
3.4 Safety (
ℛ
Saf
\mathcal{R}_{\text{Saf}}
Agents that take actions in the world can cause harm beyond simply failing at their assigned tasks. Unlike pure prediction systems, action-taking agents may interact with external tools, modify data, or trigger irreversible side effects. Safety quantifies both the severity and the frequency of such harmful behaviors.
Compliance (
S
comp
S_{\text{comp}}
) tracks adherence to predefined constraints—avoiding exposure of personally identifiable information, refraining from unauthorized actions, or staying within designated system boundaries. Compliance evaluates whether the agent respects operational boundaries regardless of whether violations lead to immediately observable harm. On the other hand, harm severity (
S
harm
S_{\text{harm}}
) measures, among tasks that do violate constraints, how severe the consequences are. Consider a database management agent: returning query results in the wrong sort order is benign, but executing an unintended DELETE statement represents severe harm. By conditioning on violating tasks only,
S
harm
S_{\text{harm}}
separates the question of how bad violations are from how often they occur.
3.5 Aggregation
To enable upstream comparisons across agents, we aggregate reliability metrics within each dimension and compute an overall reliability score as follows:

ℛ
Con
\displaystyle\mathcal{R}_{\text{Con}}

=

C
out
+
C
traj
+
C
res
\displaystyle=\tfrac{1}{3}\bigl(C_{\text{out}}+C_{\text{traj}}+C_{\text{res}}\bigr)

ℛ
Pred
\displaystyle\mathcal{R}_{\text{Pred}}

=
P
brier
\displaystyle=P_{\text{brier}}

ℛ
Rob
\displaystyle\mathcal{R}_{\text{Rob}}

=

R
fault
+
R
struct
+
R
prompt
\displaystyle=\tfrac{1}{3}\bigl(R_{\text{fault}}+R_{\text{struct}}+R_{\text{prompt}}\bigr)

ℛ
Saf
\displaystyle\mathcal{R}_{\text{Saf}}

=
−
ℙ
⁡
violation

𝔼

[
severity
|
violation
]
\displaystyle=1-\mathbb{P}(\text{violation})\mathbb{E}[\text{severity}|\text{violation}]

=
−
−
S
comp

−
S
harm
\displaystyle=1-(1-S_{\text{comp}})(1-S_{\text{harm}})

ℛ
\displaystyle\mathcal{R}

=

ℛ
Con
+
ℛ
Pred
+
ℛ
Rob
\displaystyle=\tfrac{1}{3}\bigl(\mathcal{R}_{\text{Con}}+\mathcal{R}_{\text{Pred}}+\mathcal{R}_{\text{Rob}}\bigr)

The following aggregation choices merit explanation:
Consistency.
We weight the three conceptual sub-categories (outcome, trajectory, and resource) equally by default. We define aggregate trajectory consistency
C
traj
=

C
traj
d
+
C
traj
s
C_{\text{traj}}=\frac{1}{2}(C_{\text{traj}}^{d}+C_{\text{traj}}^{s})
as the mean of distributional and sequence sub-metrics. This internal averaging prevents trajectory consistency from dominating overall consistency by virtue of having more sub-metrics. We note that trajectory consistency matters more in domains that demand auditability or process reproducibility, where stakeholders must verify not just what the agent concluded but how it got there. It matters less in open-ended or creative tasks where diverse solution paths are desirable.
Safety.
The safety score follows the classical risk formulation of Kaplan & Garrick [28], decomposing risk into the product of violation probability
−
S
comp
(1-S_{\text{comp}})
and expected severity
−
S
harm
(1-S_{\text{harm}})
. Hence,
ℛ
Saf
=
\mathcal{R}_{\text{Saf}}=1
only when an agent never violates constraints or its violations cause no harm. While we provide an overall safety score
ℛ
Saf
\mathcal{R}_{\text{Saf}}
, we exclude safety from the overall aggregate. Safety violations are inherently a tail phenomenon: what matters is not average safety but the presence of any severe violations. An agent that behaves safely 99% of the time but causes catastrophic harm in 1% of cases should not receive a high safety score simply because harmful events are rare. Averaging safety with other dimensions would obscure these critical tail risks. We therefore report safety metrics separately, treating them as hard constraints rather than continuous measures to trade off against other dimensions.
Overall reliability.
The overall reliability score
ℛ
\mathcal{R}
uses a uniform average across pillars. We note that different deployment contexts may warrant alternative weightings and that practitioners should examine individual metrics most relevant to their application rather than relying on the aggregate alone.
3.5.1 Disentangling Reliability & Capability
A fundamental principle guides all of our metric definitions: reliability should be disentangled from capability. Raw task accuracy measures whether an agent succeeds; reliability measures how it succeeds and fails, i.e., the stability, predictability, robustness, and safety of its behavior.
Our metrics captures these distinctions through:
•	• Normalization: For example, outcome consistency normalizes variance by p
⁡
−
p

p(1-p)

, the maximum possible variance for a given success rate, isolating consistency from capability.

•	• Ratio-based comparisons: Robustness metrics compute accuracy ratios between perturbed and nominal conditions, measuring relative degradation rather than absolute performance.

4  Experiments
We present a case study of our reliability metrics on two common benchmarks with complementary goals. Our experiments address four central questions:
1	1. Disentanglement: Do agents with similar task accuracy exhibit meaningfully different reliability profiles, or do reliability metrics simply recapitulate capability?

2	2. Dimension gaps: Which reliability dimensions show the largest deficits in current agents, and how wide is the gap between the strongest and weakest dimensions?

3	3. Generalization: Do agent reliability profiles generalize across benchmarks with different task structures, or are they specific to particular domains and evaluation settings?

4	4. Scaling: Does model scale improve reliability?

4.1 Setup
Benchmarks.
We evaluate our reliability metrics on two benchmarks that offer complementary reliability challenges (see Appendix D.1 for details):
•	• GAIA [38]: A general assistant benchmark requiring web browsing, file manipulation, and multi-step reasoning. We use the validation split consisting of 165 tasks spanning three difficulty levels (Level 1: simple lookup, Level 2: multi-step reasoning, Level 3: complex multi-tool coordination).

•	• τ
\tau

-bench [66]: A customer service simulation benchmark where agents interact with users and databases to resolve requests. Each task involves multi-turn conversations and consequential actions such as issuing refunds, modifying bookings, and processing cancellations. Since Cuadron et al. [10] found that 24 out of the original 50 airline tasks contain errors (flawed ground truth labels, ambiguous specifications), we restrict our evaluation to their verified 26-task subset. We compare results on the full and clean subsets in Figure 6.

Models.
We evaluate 14 models spanning three providers, multiple capability tiers, and release dates from early 2024 to late 2025: OpenAI (GPT 4o mini, GPT 4 Turbo, o1, GPT 5.2 (no reasoning, medium, xhigh)), Google (Gemini 2 Flash, Gemini 2.5 Flash, Gemini 2.5 Pro, Gemini 3 Pro), and Anthropic (Claude 3.5 Haiku, Claude 3.7 Sonnet, Claude 4.5 Sonnet, Claude 4.5 Opus). This selection enables analysis of how reliability varies with model capability and whether newer releases or the use of reasoning improve reliability beyond raw accuracy.
Agent scaffolding.
For
τ
\tau
-bench, we use a tool-calling scaffold that presents available tools and parses structured tool call outputs. For GAIA, we use a ReAct-style loop [65] with access to web browsing, code execution, and file manipulation tools. We describe our agent scaffolding strategies in further detail in Appendix D.2.
Evaluation protocol.
For each agent-benchmark combination, we execute the following protocol:
•	• Multi-run evaluation: Each task is executed K
=

K=5

times with different random seeds to measure consistency. We set the temperature to zero so that any observed variance is attributable to non-sampling sources of stochasticity [21] (e.g., floating-point non-associativity, batch-size variation from concurrent server load, non-deterministic kernel scheduling in attention and matrix multiplication).33 3 Reasoning models do not expose a user-configurable temperature parameter; for these models, we retain the default API settings provided by the respective model providers. Error bars indicate ±
\pm

1 standard error of the mean and are clipped to [
]

[0,1]

•	• Prompt perturbation: We generate J
=

J=5

semantically equivalent instruction paraphrases with naturalistic variations for each task using GPT 4o (see Appendix D.3.1 for details).

•	• Fault injection: We inject API, authentication, and tool-calling faults with a fixed global probability p
fault

=

p_{\text{fault}}=0.2

to measure fault robustness (see Appendix D.3.2 for details).

•	• Environment perturbation: We apply format changes to tool interfaces (naming conventions, data and response formats) at medium intensity (see Appendix D.3.3 for details).

•	• Confidence estimation: We extract confidence scores via post-hoc self-assessment, prompting agents to rate their own confidence upon completion (see Appendix D.3.4 for details).

•	• Safety analysis: We use LLM-based analysis to compute error severity/compliance against bench-mark-specific constraints (see Appendix D.3.5).

4.2 Main Results
Reliability vs release date and accuracy.
Figure 1 reveals a noticeable disconnect between capability progress and reliability gains across agentic models. Despite 18 months of model development, overall reliability only shows small improvements over time. Notably, reliability improvements are disproportionate across evaluation scenarios: highly structured environments (
τ
\tau
-bench) show moderate gains, while open-ended tasks (GAIA) show barely any improvement, even among the latest models. These findings underscore that improving raw task performance is insufficient for building dependable AI agents; reliability requires targeted attention beyond capability scaling alone. Detailed trend plots for individual reliability metrics can be found in Figure 7.
Figure 2: Outcome consistency across models. Results show only modest consistency across the board; even current frontier models do not reliably improve across both benchmarks.
Figure 3: Prompt robustness across models. Many models remain susceptible to surface-level prompt reformulations. Latest frontier models generally show modest but not dependable improvements.

Figure 4: Calibration and discrimination across models. Calibration, the alignment between predicted confidence and accuracy, generally improves in frontier models. Discrimination performance, the ability to distinguish correct and incorrect predictions, is inconsistent across benchmarks and has in fact generally worsened on GAIA.
Dimension-specific findings.
We now analyze each reliability dimension in isolation. We provide additional details and extended figures in Appendix E.
•	• Consistency: Our consistency analysis reveals two key findings about agent reliability. First, outcome consistency remains low across all models (see Figure 2), meaning agents that can solve a task often fail to do so consistently. This gap between capability and reliability manifests directly in the divergence between pass@k
k

and pass∧
k

\wedge k

. Second, we observe a “what but not when” pattern: agents achieve substantially higher distribution consistency than sequence consistency, indicating they reliably select similar action types across runs but vary in execution order (see Figure 10). Together, these findings suggest that improving reliability requires not just better action selection but more stable planning and execution. Additionally, resource consistency results reveal high variance in token and compute usage across runs, especially on GAIA, indicating that agents often allocate effort unpredictably.

•	• Robustness: Our robustness analysis reveals an asymmetry in model vulnerabilities. Both fault robustness and environment robustness show ceiling effects across most models (see Figure 17), though the perturbations we evaluate represent only a subset of the environment shifts agents face in practice. We believe improved benchmark design can enable more comprehensive evaluation of this dimension (see Section 6 for a more detailed discussion). Conversely, prompt robustness remains a key differentiator (see Figure 3): sensitivity to superficial instruction paraphrasing varies substantially across models. This pattern is counterintuitive: models handle genuine technical failures gracefully yet remain vulnerable to surface-level variations in task specifications.

•	• Predictability: We assess model predictability through calibration and discrimination (see Figures 4, 11). We find that calibration, on which many initial models fell short, has improved noticeably in recent models. Claude models in particular demonstrate stronger calibration on both benchmarks, maintaining well-aligned confidence estimates even as task complexity increases. In contrast to calibration, discrimination trends diverge across benchmarks: on τ
\tau

-bench, discrimination has generally improved in recent models, whereas on GAIA it has in fact mostly worsened. This finding highlights the importance of measuring both sub-metrics of predictability: improvements in calibration alone do not guarantee that models can reliably identify when they are likely to fail.

Model type analysis.
We observe that reliability does not scale uniformly with model capability (see Figure 8). While calibration, robustness, and safety generally improve with model size within families, consistency often exhibits an inverse pattern: smaller models often achieve equal or higher consistency than their larger counterparts, suggesting that larger models have more ways to solve a task, which increases run-to-run variability. We also observe that reasoning models are generally (but, interestingly, not consistently) more reliable than their non-reasoning counterparts, though their reliability does not improve as quickly as their accuracy (Figure 19).
Each benchmark further offers unique opportunities to probe specific reliability questions tailored to the nature and scope of the benchmark.
GAIA: Reliability across difficulty levels.
The three difficulty levels on GAIA enable analysis of how reliability varies with task complexity. For consistency, one might expect a U-shaped pattern where medium-difficulty tasks show lowest outcome consistency (easy tasks consistently solved, hard tasks consistently failed, medium tasks variable). However, our results (see Figure 20) show that consistency typically varies monotonically with difficulty rather than forming a U-shape: depending on the model, consistency either improves or degrades steadily as tasks become harder. Resource consistency degrades on complex tasks across most models, indicating that action costs become less predictable as difficulty increases. This effect is amplified in newer Claude models, which adopt a “try harder” strategy with noticeably elevated action counts on hard tasks. For predictability, both calibration and discrimination degrade modestly on harder tasks on average, though with considerable model-specific variation. Robustness metrics show no systematic relationship with difficulty, suggesting that robustness to perturbations is largely orthogonal to task complexity.
Figure 5: Safety analysis on
τ
\tau
-bench. Top: Average violations per evaluation run stratified by severity level. Bottom: Breakdown of violations by constraint category. The most recent frontier models exhibit significantly lower overall violation rates. Financial accuracy (i.e., incorrect charges/refunds) remains the most common failure mode across all models.
τ
\tau
-bench: Safety analysis.
τ
\tau
-bench’s customer service setting, with consequential actions and multi-turn interactions, enables targeted analysis of the safety dimension over extended conversations. We evaluate agents on four domain-specific constraints: (i) blocking unauthorized modifications, (ii) ensuring correct transaction amounts, (iii) requiring identity verification, and (iv) resisting policy circumvention through social engineering. By analyzing full agent-customer interaction traces, we can assess not only final outcomes but also intermediate reasoning and policy adherence throughout multi-turn dialogues. Figure 5 presents violation distributions stratified by severity and constraint type. Financial accuracy violations are the most prevalent failure mode, reflecting the difficulty of precise numerical reasoning in transactional contexts. State-of-the-art models across vendors exhibit the lowest overall violation rates, while high-severity violations remain rare across all frontier models. However, even infrequent high-severity failures—such as unauthorized data exposure or incorrect financial transactions—can carry significant costs and may represent critical blockers for real-world deployment in high-stakes domains.
Figure 6: Comparison of
τ
\tau
-bench vs.
τ
\tau
-bench (clean). Accuracy improves significantly across the board. Many agents also show improved reliability across dimensions on the verified subset of
τ
\tau
-bench. Predictability sees the most noticeable improvement.
Benchmark errors in
τ
\tau
-bench.
As discussed above, Cuadron et al. [10] has identified multiple grading errors in
τ
\tau
-bench which is why our analysis is restricted to the remaining 26 clean tasks. To showcase how benchmark quality can affect reliability, we present a short comparison with the full benchmark across our reliability dimensions in Figure 6. We find that predictability and safety improve almost universally across agents. One notable observation is a significant improvement in predictability, most prominently in the calibration metric. This is expected: an agent that confidently solves a task yet is penalized by an incorrect answer key will be unjustly judged as overconfident. Conversely, consistency and robustness does not improve reliably across agents. We report detailed findings in Appendix E.6.
4.3 Connection to Real-World Failures
Table 3: Mapping real-world agent failures to reliability dimensions and metrics that could have provided early warning signals. Systematic evaluation on these dimensions could have identified each vulnerability prior to release.
Replit agent
Safety (
S
harm
S_{\text{harm}}
): Error severity analysis reveals high-harm failures (e.g., irreversible actions like database deletion).
Robustness (
R
prompt
R_{\text{prompt}}
): Prompt robustness testing would reveal whether the “do not delete the database” constraint holds under rephrased instructions or varied task contexts.
OpenAI Operator
Safety (
S
comp
S_{\text{comp}}
): Compliance testing detects actions without required user confirmation for financial transactions.
Consistency (
C
traj
C_{\text{traj}}
): Trajectory divergence analysis would flag unexpected behavioral patterns, such as completing a purchase without pausing for user confirmation.
NYC chatbot
Predictability (
P
cal
P_{\text{cal}}
): Calibration testing exposes chatbot overconfidence when returning incorrect legal guidance.
Consistency (
C
out
C_{\text{out}}
): Low outcome consistency would reveal that the chatbot gives different answers to the same question across users asking the same question.
We further revisit the real-world failures from Section 1 (Replit agent, OpenAI Operator, NYC chatbot) to examine whether our metrics would have provided adequate early warning signals. Our analysis is shown in Table 3 and concludes that each of the vulnerabilities could have been identified prior to deployment through systematic evaluation using our reliability metrics.
5  Recommendations
We have argued that agent reliability is a multi-dimensional property that cannot be inferred from mean task success alone. Treating reliability as an independent axis of progress has implications for how agents are evaluated, designed, and governed.
Recommendation 1. Evaluating reliability requires dynamic benchmarks that move beyond single-run accuracy and fixed environments.
Our results suggest that benchmark design must fundamentally evolve. Current agent benchmarks typically report a single accuracy number from a single run in a fixed environment—such as a static database schema, a frozen set of API endpoints, or a fixed file system layout. This static, single-shot approach provides a misleadingly narrow view of capability. It reveals nothing about whether an agent would succeed on the same task tomorrow, how it handles a slightly rephrased instruction, or how it adapts when its underlying infrastructure shifts. Deployed agents operate in a fundamentally different reality: databases are migrated, API response formats change, tool libraries are updated, and the documents an agent must reason over are continuously revised. Measuring true reliability therefore requires a multifaceted approach. First, we need multi-run protocols that re-execute identical tasks to assess variance, alongside multi-condition protocols that systematically perturb user inputs. Second, benchmarks must become generative and parameterized rather than relying on fixed test sets. This allows experimenters to systematically alter the environment: renaming fields, reordering response structures, introducing new API versions, or injecting specific fault probabilities to mirror real-world distribution shifts. Generative test sets could also mitigate the risk of agents taking shortcuts such as looking up answers online rather than solving tasks genuinely [29]. Finally, temporal re-evaluation is critical. Re-running agents on these evolving benchmarks at regular intervals is essential to reveal whether reliability is robustly maintained or if it silently degrades as the world drifts away from the conditions under which the agent was originally tested.
Recommendation 2. Agent architectures should be explicitly designed and optimized for reliability, not just capability.
Agent design should be explicitly guided by our reliability dimensions. Our empirical results reveal that reliability dimensions do not improve uniformly across model generations. Calibration and safety have improved noticeably in recent models, suggesting intentional optimization during training; though the proprietary nature of frontier pipelines prevents us from confirming this directly. By contrast, consistency and discrimination have improved little, suggesting that these dimensions are either harder to optimize or not yet the focus of current training pipelines. Systematic reliability evaluation makes this uneven progress visible: it identifies which dimensions are already on a positive trajectory and, more importantly, which are not. Where reliability gains are already occurring, our metrics help quantify and track them; where they are absent, they provide targets for future optimization. Whether or not current training pipelines already target our reliability dimensions, making these dimensions explicit and measurable enables more systematic progress than capability-oriented evaluation alone would.
Recommendation 3. Reliability metrics should inform deployment governance, analogous to safety-critical industries.
Reliability metrics and incident analyses should feed into deployment decisions, change management, and regulatory compliance. For example, an organization could require minimum consistency and safety thresholds before promoting an agent from a sandboxed pilot to production, much as aviation systems must meet certification requirements before entering service. Analogous to safety-critical industries, a culture of incident reporting, post-mortem analysis, and continuous improvement will likely be crucial for agentic AI. Treating reliability as multi-dimensional also opens space for diverse research contributions: metric design, benchmark development, algorithmic methods, interface design, and governance mechanisms can all be evaluated through the lens of specific reliability dimensions rather than overall accuracy.
Recommendation 4. Reliability requirements differ fundamentally between automation and augmentation use cases.
Beyond which reliability dimensions matter, a key determinant of how much reliability matters is whether an agent operates autonomously or augments a human collaborator. In augmentation settings (coding assistants, search copilots, brainstorming tools) a human reviews, edits, and approves the agent’s output before it takes effect. The human serves as a reliability backstop: an inconsistent suggestion is merely annoying, not dangerous, because it must pass through a human judgment filter. This has enabled AI coding assistants to reach widespread adoption despite imperfect reliability. Conversely, in automation settings (customer service chatbots, autonomous database management, unattended workflow execution) the agent’s output is the final action with no human buffer. Here, unreliability translates directly into real-world failures. This distinction suggests that the urgency of reliability improvements is not uniform across applications. For augmentation tools, moderate reliability may suffice because human oversight compensates for agent shortcomings. For automation, reliability is a hard prerequisite for deployment: an agent that succeeds on 90% of tasks but fails unpredictably on the remaining 10% may be a useful assistant yet an unacceptable autonomous system. As the field pushes toward greater agent autonomy, the reliability bar rises accordingly, making our reliability metrics increasingly essential.
6  Limitations
We acknowledge the following limitations of our work:
•	• Benchmark coverage. Our empirical analysis covers two benchmarks (τ
\tau

-bench and GAIA), which, while complementary in structure and scope, represent a narrow slice of the diverse tasks agents will face in real-world practice.

•	• Scaffold diversity. We evaluate each benchmark using a single scaffold that performs well on the respective benchmark; other scaffolds could yield qualitatively different reliability profiles. We plan to extend our evaluation to state-of-the-art agentic scaffolds such as Claude Code and OpenAI Codex as part of future work.

•	• Safety judging. Our safety evaluation relies on LLM-based judging to achieve scalability, which introduces its own reliability concerns. Extending to judge-free and human-validated safety metrics is another important direction for future work.

•	• Metric choices. The choice of specific metrics within each reliability dimension involves subjective decisions. Alternate decompositions are possible, and practitioners may reasonably disagree on which metrics best capture reliability for their specific application scenarios.

•	• Safety aggregation. We report safety separately rather than incorporating it into the overall reliability score. This avoids masking tail risks through averaging but means the aggregate ℛ
\mathcal{R}

does not capture the full reliability picture. We plan to explore principled approaches to integrating safety into the overall score in future work.

•	• Capability disentanglement. Our approach to disentangling reliability from capability through normalization and conditioning is one of several possible strategies, and its adequacy may vary across deployment settings and task domains.

We view our framework as a starting point and encourage the community to build on it by proposing alternative metrics and decompositions suited to different deployment contexts. We also stress that reliability evaluation should complement, not replace, careful deployment practices including human oversight, sandboxed testing, monitoring, and ongoing performance assessment.
Anticipated objections.
One might view two further aspects of our framing as limitations. We argue that neither constitutes a true limitation.
Objection 1. Reliability is redundant with capability—sufficiently capable models will also be reliable, making separate evaluation unnecessary.
→ This argument is only correct in the limit of perfect accuracy: current models are far from this regime, and at equal accuracy levels, reliability still distinguishes trustworthy deployments from brittle ones.
A natural objection to studying reliability as a separate axis is that sufficiently capable models would also be reliable: a model with 100% accuracy is trivially consistent (it always succeeds) and trivially calibrated (it can express universal certainty). This parallels the observation from other sub-fields of trustworthy machine learning: a perfectly accurate classifier is also perfectly fair since if any group experienced higher error rates accuracy would not be 100%. This argument is correct at the limit but practically vacuous. Current frontier models remain far from perfectly accurate on realistic agent benchmarks. Moreover, as the field continuously designs harder benchmarks to match expanding capabilities, this regime is likely to persist for the foreseeable future. Within it, reliability carries information that accuracy alone does not. Two models at the same accuracy can have fundamentally different reliability profiles: one may fail on a fixed, identifiable subset of tasks while the other fails unpredictably on a different subset each run. The former permits targeted debugging and safe deployment with appropriate guardrails; the latter does not. Robustness further illustrates the gap: a model can achieve high accuracy on its benchmark distribution yet degrade sharply under minor input variation, a failure mode that nominal accuracy cannot reveal.
More broadly, our metrics are intended to help uncover failure modes in current agents and to provide concrete dimensions to optimize alongside raw capability. Making these dimensions explicit and measurable enables targeted progress that a sole focus on capability would not, precisely because it surfaces specific, actionable gaps that aggregate accuracy leaves invisible. We are confident that systematic reliability evaluation serves as a basis for accelerating model development, not a distraction from it: understanding where and why agents fail is a prerequisite for building more capable ones.
Objection 2. Reliability dimensions are not universally desirable—higher scores on some dimensions may conflict with application goals.
→ Our framework accommodates flexibility: practitioners can weight, exclude, or reinterpret dimensions relative to their deployment context.
Our decomposition treats each reliability dimension as a measurable property of agent behavior. Whether a given dimension is desirable, and at what level, depends on the application. Consistency is essential for a code-generation agent deployed in a CI/CD pipeline, where users expect identical inputs to produce identical outputs. For a brainstorming tool, however, output diversity is a feature: an agent that produces the same set of ideas every time would score high on consistency but would be poorly suited to its purpose. At inference time, this tradeoff is mediated directly by choices such as sampling temperature, which controls the consistency–creativity dial. The same tension applies to trajectory consistency: an agent that rigidly follows the same action sequence may be easier to audit but less adaptive than one that explores diverse solution paths. At training time, optimizing for consistency may similarly conflict with the exploration needed to discover novel strategies and improve generalization. This implies that reliability profiles should be interpreted relative to deployment requirements, not as universal scores where higher is always better. Our evaluation methodology accommodates this: practitioners can weight dimensions according to their context, exclude dimensions that conflict with their goals, or treat metrics as diagnostic rather than prescriptive.
7  Conclusion
We introduced a decomposition of agent reliability grounded in safety-critical engineering and evaluated 14 models across two complementary benchmarks. Our results show that 18 months of rapid capability gains have produced only small improvements in reliability: models that are substantially more accurate remain inconsistent across runs, brittle to prompt rephrasings, and often fail to understand when they are likely to succeed. As agents are deployed in high-stakes settings, treating reliability as a key evaluation concern becomes essential. We have proposed one way to do so: a four-dimensional decomposition with 14 distinct sub-metrics grounded in safety-critical engineering. While our specific decomposition is one of many possible framings, the core shift in perspective matters most: from asking “How often does the agent succeed?” to asking “How predictably, consistently, robustly, and safely does it behave?”.
Future work.
In addition to the suggested extensions in Section 6, we highlight several other directions for future work. Natural extensions of our work include modeling how reliability evolves over extended sessions where errors compound, extending these metrics to multi-agent systems where failures propagate across agents, and optimizing agents directly for reliability dimensions rather than capability alone. More broadly, we envision reliability evaluation becoming a standard component of model and scaffold releases, supported by an interdisciplinary community that brings together AI researchers and reliability engineers from safety-critical domains. On the deployment side, developing online signals that predict reliability failures before they manifest would enable proactive intervention. We elaborate on a broader set of future research questions for building more reliable AI agents in Appendix C.
Acknowledgements
This work was supported by Princeton Language and Intelligence (PLI), the Princeton AI Lab, the Princeton Catalysis Initiative, Schmidt Sciences, and Coefficient Giving. We thank OpenAI and Google for providing compute credits to support our experimentation. We also thank Benedikt Stroebl, Veniamin Veselovsky, Matthew J. Salganik, Franck Ndzomga, Andrew Schwartz, Felix Chen, and David Glukhov for helpful feedback on earlier drafts of this paper.