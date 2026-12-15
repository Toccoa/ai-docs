# 原文存档｜PMI-OE: Propagating Decision Uncertainty to Final Outcomes in Multi-Step LLM Systems

> 来源：arXiv:2612.17799v1（cs.AI）　｜　日期：2026-12-11
> 原文链接：https://arxiv.org/abs/2612.17799
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

LLM agents solve complex tasks through multi-step decision processes, including intermediate reasoning and interactions with tools or environments, before producing a final answer or terminal state. Existing uncertainty quantification methods primarily measure uncertainty at the token, action, or trajectory level. Such uncertainty need not reflect uncertainty in the final outcome: behaviorally different trajectories may be outcome-equivalent, while locally confident decisions may lead to systematic failure. We introduce PMI-Outcome-Entropy (PMI-OE), a training-free framework that propagates decision instability to an explicit distribution over final outcomes. PMI-OE samples complete trajectories, maps them to task-specific, prediction-only outcome buckets, and estimates propagated instability from alternative decisions using PMI-inspired quantities. This evidence is combined with intrinsic uncertainty to estimate how confidently each trajectory supports its realized outcome. Each trajectory then contributes a confidence-dependent mixture of its observed outcome and a reference distribution containing an unobserved-outcome bucket. The entropy of the resulting distribution measures uncertainty over the final result. We evaluate PMI-OE on three multi-step decision-making benchmarks using three LLM backbones and three random seeds. PMI-OE achieves the best failure-detection AUPR in all nine dataset–backbone settings, outperforming the strongest competing baseline by
AUPR and empirical outcome entropy by
macro-average AUPR. Sampling, ablation, and sensitivity studies further show that PMI-OE is sample-efficient, robust, and benefits from combining outcome-level evidence with intrinsic and propagated decision signals.
1The University of Texas at Dallas, Richardson, TX 75080, USA
2U.S. Army DEVCOM Army Research Laboratory, Adelphi, MD 20783, USA
3Department of Informatics, University of Oslo, 0316 Oslo, Norway
4University of the District of Columbia, Washington, DC 20008, USA
5Virginia Tech, Arlington, VA 22203, USA
{tianhao.wang, yuzhe.ou, feng.chen}@utdallas.edu, lance.m.kaplan.civ@army.mil,
audun.josang@mn.uio.no, djeong@udc.edu, jicho@vt.edu
Code — https://github.com/Mtigeroffsay/PMI-OE
Introduction
LLM agents solve complex tasks through sequences of intermediate decisions before producing a final answer or outcome. These decisions may correspond to tool calls and environment actions, as in database agents, or to intermediate reasoning steps, as in multi-hop question answering. This sequential structure creates a fundamental challenge for uncertainty quantification (UQ): uncertainty in an intermediate decision need not imply uncertainty in the final outcome. Different decision paths can be functionally equivalent, whereas a locally confident decision can silently commit the model to failure. Token-, action-, or step-level uncertainty therefore does not necessarily measure uncertainty about what the model ultimately accomplishes.

Figure 1: Overview of PMI-OE on a DBBench example. PMI-inspired local disagreement is accumulated along each realized trajectory and combined with terminal intrinsic uncertainty to assign confidence. Prediction-only outcome buckets receive confidence-weighted evidence; residual mass is distributed over the observed outcomes and OTHER. The low-confidence limit is schematic.
Existing methods provide two complementary but incomplete views of agent uncertainty. First, token-, action-, and trajectory-level methods measure likelihood, disagreement, or propagated instability within an execution (Malinin and Gales 2020; Han, Buntine, and Shareghi 2024; Zhao et al. 2025; Duan et al. 2025). UProp, for example, decomposes sequential uncertainty into intrinsic uncertainty and uncertainty propagated from earlier decisions using a PMI-inspired surrogate (Duan et al. 2025). These methods preserve information about how a model acts or reasons, but assign each trajectory a scalar score without explicitly modeling final-outcome equivalence. Because many tasks admit multiple valid solution paths, harmless variation among trajectories that converge to the same outcome may inflate uncertainty estimates without implying uncertainty about the final outcome. Second, outcome-level methods preserve terminal semantics. Self-consistency aggregates answers from multiple reasoning paths (Wang et al. 2023), while semantic entropy measures uncertainty over meaning-equivalent response classes (Kuhn, Gal, and Farquhar 2023; Farquhar et al. 2024). Applied to multi-step LLM systems, these methods suggest mapping complete trajectories to task-specific semantic outcome buckets and computing entropy over their empirical frequencies.
Taken together, existing methods face three limitations. First, scalar step- or trajectory-level scores discard terminal semantics and can conflate harmless variation in decision paths with meaningful outcome disagreement. Second, empirical outcome distributions assign equal evidential weight to internally stable and unstable trajectories, even when the latter provide weaker support for their realized outcomes. Third, finite-sample estimators place no mass on unobserved outcomes and can therefore interpret fragile consensus as unwarranted certainty. Existing approaches thus preserve either decision stability or outcome semantics, but do not use the former to determine the evidential strength of the latter. Addressing this gap requires an estimator that (i) represents complete terminal outcomes, (ii) distinguishes stable from unstable support for an observed outcome, and (iii) avoids treating unstable finite-sample consensus as definitive.
We introduce PMI-OE, a novel training-free estimator designed around these requirements. We sample trajectories and use task-specific adapters to group them into prediction-only outcome buckets according to their normalized final answers or terminal states, without using correctness labels. At each visited step, we sample alternative decisions from the same conditional policy without executing them. Their agreement with the executed decision provides a PMI-inspired measure of local instability. We accumulate this evidence along the realized trajectory and combine it with terminal intrinsic uncertainty to estimate the confidence with which each trajectory supports its realized outcome. Figure 1 illustrates the overall workflow.
PMI-OE uses this confidence to modify the outcome-distribution estimator itself. Each trajectory assigns its confidence mass to its realized outcome and distributes the remaining mass according to an adaptive uniform reference distribution containing an unobserved-outcome bucket. The resulting distributions are averaged before entropy is computed. PMI-OE thus retains terminal semantics while using decision stability to determine how strongly each trajectory supports its outcome.
When all trajectories are fully reliable, the estimator reduces exactly to empirical outcome entropy.
We evaluate PMI-OE on AgentBench-DB, StrategyQA, and HotpotQA using Qwen 3.5 9B, Gemma 3 12B, and GPT-OSS 20B across nine dataset–backbone settings and three seeds. PMI-OE achieves the best failure-detection AUPR in all nine settings, outperforming the best external baseline by
AUPR points and
AUROC points. Its macro-average performance is
66.4\%
AUPR and
78.3\%
AUROC, versus
59.6\%
and
75.4\%
for unweighted Monte Carlo outcome entropy. Controlled studies further show sampling efficiency, complementary benefits from intrinsic and propagated uncertainty, and stability across a 16-fold range of kernel sharpness. Our contributions are fourfold:
•	• We formulate the uncertainty quantification of LLM sequential decision as uncertainty over prediction-only terminal outcomes and identify the mismatch between outcome disagreement and uncertainty along a trajectory.

•	• We propose PMI-OE, a confidence-weighted outcome-distribution estimator that uses accumulated local instability to weight complete trajectories and reduces to empirical outcome entropy when trajectories are fully reliable.

•	• We theoretically characterize PMI-OE as a reliability-weighted fractional-evidence estimator, rather than a post-hoc penalty added to outcome entropy. We prove that, under a uniform reference distribution, decreasing global trajectory confidence cannot reduce estimated outcome entropy when the relative outcome evidence remains fixed. We further show that empirical Monte Carlo outcome entropy is recovered exactly when all trajectories are assigned full confidence.

•	• Across three benchmarks, three backbones, and three seeds, we show consistent improvements over token-, semantic-, action-, and trajectory-level UQ methods, supported by sampling, component, and sensitivity analyses.

Related Work
Uncertainty quantification for language generation. Classical estimators derive uncertainty from model likelihoods or variation among sampled responses. Perplexity (PPL) and predictive entropy (PE) use sequence probabilities (Malinin and Gales 2020), while lexical similarity (LS) measures surface-form agreement (Fomicheva et al. 2020). Semantic entropy (SE) instead clusters meaning-equivalent responses before computing entropy (Kuhn, Gal, and Farquhar 2023; Farquhar et al. 2024). Other black-box methods analyze the geometry of sampled responses: graph degree uncertainty (DEG) measures semantic connectivity (Lin, Trivedi, and Sun 2024), semantic density (SD) measures local concentration in semantic space (Qiu and Miikkulainen 2024), and sentence-level SAR (SentSAR) combines likelihood with semantic relevance (Duan et al. 2024). These methods were developed primarily for single-turn generation; aggregating their scores along an agent trajectory does not reveal whether different decisions ultimately produce the same outcome.
Uncertainty in multi-step agents. Uncertainty-aware agents use confidence to control tool invocation (Han, Buntine, and Shareghi 2024), and SAUP propagates step uncertainty using situation-dependent importance weights (Zhao et al. 2025). Relatedly, UProp decomposes sequential uncertainty into intrinsic and propagated components, approximating the latter with a PMI-inspired estimator (Duan et al. 2025). This captures temporal dependence but ultimately reduces each trajectory to a scalar, potentially penalizing different decision paths that reach the same outcome. Direct success-probability elicitation and trajectory calibration provide alternative agent-level confidence estimates (Kadavath et al. 2022; Kaddour et al. 2026; Barkan, Black, and Sourbut 2025; Zhang, Xiong, and Wu 2026), but may inherit model overconfidence or require labeled calibration data.
Outcome sampling-based methods. Self-consistency aggregates answers from reasoning paths (Wang et al. 2023), while semantic entropy represents uncertainty over meaning-equivalent response classes (Kuhn, Gal, and Farquhar 2023; Farquhar et al. 2024). They motivate our Monte Carlo outcome-entropy baseline (MC-OE), but they treat sampled outcomes uniformly and are formulated for answer generation. Interactive agents pose two additional challenges: terminal outcomes can be structured environment states rather than text answers, and trajectories reaching an outcome can differ substantially in internal stability. Both require jointly modeling outcome semantics and trajectory reliability.
PMI-OE addresses both challenges directly. Task-specific, prediction-only adapters map complete trajectories to buckets representing normalized answers or structured terminal states. Intrinsic uncertainty and accumulated PMI-inspired local instability then determine how strongly each trajectory supports its realized outcome. Relative to step-aggregated methods, PMI-OE preserves terminal semantics; relative to UProp, it uses intrinsic and propagated uncertainty to weight realized outcomes against a reference distribution, yielding an outcome distribution rather than only a scalar trajectory score. PMI-OE is training-free, uses no correctness labels during estimation, and reduces exactly to MC-OE when all sampled trajectories are fully reliable.
Problem Setup
Let
x
x
denote a task input and
π
θ
\pi_{\theta}
a frozen LLM policy. Executing the policy on
x
x
induces a distribution
p
θ

P
∣
x
p_{\theta}(P\mid x)
over complete trajectories. We sample
Z
Z
trajectories,

P
z
=
h
z
y
z
…
h
T
z
z
y
T
z
z
z
=
…
Z
P_{z}=\left(h_{1}^{(z)},y_{1}^{(z)},\ldots,h_{T_{z}}^{(z)},y_{T_{z}}^{(z)}\right),\qquad z=1,\ldots,Z,

where
h
i
z
h_{i}^{(z)}
is the context available at step
i
i
y
i
z
y_{i}^{(z)}
is the realized decision, and
T
z
T_{z}
is the trajectory length. The context may contain the task input, previous reasoning or decisions, and, when applicable, tool calls and environment observations. Trajectory lengths may differ across samples.
To estimate local decision uncertainty without altering the realized trajectory, we additionally sample
N
−
N-1
alternative decisions conditioned on the same history. Together with the executed decision, they form

𝒴
i
z
=
{
y
~
i
z
…
y
~
i
N
z
}
y
~
i
z
=
y
i
z
\mathcal{Y}_{i}^{(z)}=\left\{\widetilde{y}_{i,1}^{(z)},\ldots,\widetilde{y}_{i,N}^{(z)}\right\},\qquad\widetilde{y}_{i,1}^{(z)}=y_{i}^{(z)},

where
y
~
i
n
z
∼
π
θ
⋅
∣
h
i
z
\widetilde{y}_{i,n}^{(z)}\sim\pi_{\theta}(\cdot\mid h_{i}^{(z)})
. Only
y
i
z
y_{i}^{(z)}
is retained in the realized trajectory; the remaining candidates are not used to alter task execution and provide only local evidence about decision stability.
Preliminaries: Pointwise Mutual Information
UProp (Duan et al. 2025) is a recent approach designed to approximate the following expected trajectory uncertainty:

H
π
𝐏
∣
x
=
𝔼
P
∼
p

θ
⋅
∣
x
[
−
∑
i
=
T
⁡
P
log
π
θ
y
i
∣
h
i
]
H_{\pi}(\mathbf{P}\mid x)=\mathbb{E}_{P\sim p_{\theta}(\cdot\mid x)}\left[-\sum\nolimits_{i=1}^{T(P)}\log\pi_{\theta}(y_{i}\mid h_{i})\right],

where
𝐏
\mathbf{P}
denotes a random trajectory induced by the frozen agent policy (LLM backbone) and task input
x
x
Let
𝒫
=
Y
…
Y
T
∼
p
θ
⋅
∣
x
\mathcal{P}=(Y_{1},\ldots,Y_{T})\sim p_{\theta}(\cdot\mid x)
denote a random decision trajectory, where
Y
t
Y_{t}
is the decision at step
t
t
and
Y
:
t
−
=
Y
…
Y
t
−
Y_{1:t-1}=(Y_{1},\ldots,Y_{t-1})
is its preceding decision sequence. UProp decomposes the uncertainty of a later decision into intrinsic and extrinsic components. By the chain rule of mutual information,

H
⁡
Y
t
∣
x
\displaystyle H(Y_{t}\mid x)
=
H
Y

t
∣
Y

:
t
−
x
⏟

IU
t
+
I
Y

t
;
Y

:
t
−
∣
x
⏟

EU
t
\displaystyle=\underbrace{H(Y_{t}\mid Y_{1:t-1},x)}_{\mathrm{IU}_{t}}+\underbrace{I(Y_{t};Y_{1:t-1}\mid x)}_{\mathrm{EU}_{t}}

=
H
Y

t
∣
Y

:
t
−
x
+
∑

i
=

t
−
I
Y

t
;
Y

i
∣
Y

i
+
:
t
−
x
\displaystyle=H(Y_{t}\mid Y_{1:t-1},x)+\sum_{i=1}^{t-1}I(Y_{t};Y_{i}\mid Y_{i+1:t-1},x).

Intrinsic uncertainty
IU
t
\mathrm{IU}_{t}
is the uncertainty remaining in the current decision after conditioning on the realized history. Extrinsic uncertainty
EU
t
\mathrm{EU}_{t}
captures information contributed by preceding decisions and propagated to step
t
t
Each conditional mutual-information term is the expectation of conditional pointwise mutual information:

I
Y
t
;
Y
i
∣
Y
i
+
:
t
−
x
=
𝔼
[
PMI
Y
t
;
Y
i
∣
Y
i
+
:
t
−
x
]
I(Y_{t};Y_{i}\mid Y_{i+1:t-1},x)=\mathbb{E}\left[\operatorname{PMI}\left(Y_{t};Y_{i}\mid Y_{i+1:t-1},x\right)\right],

where

PMI
y
t
;
y
i
∣
y
i
+
:
t
−
x
=
log
p
y

t
∣
y

i
y

i
+
:
t
−
x
p
y

t
∣
y

i
+
:
t
−
x
\operatorname{PMI}\left(y_{t};y_{i}\mid y_{i+1:t-1},x\right)=\log\frac{p(y_{t}\mid y_{i},y_{i+1:t-1},x)}{p(y_{t}\mid y_{i+1:t-1},x)}.

These conditional probabilities are generally unavailable in interactive LLM-agent environments. UProp therefore replaces each intractable term with a sampling-based, PMI-inspired surrogate. Given the executed decision
y
i
z
y_{i}^{(z)}
and candidate set
𝒴
i
z
\mathcal{Y}_{i}^{(z)}
, it defines
K
τ

d
=
exp
⁡
−
τ

d
K_{\tau}(d)=\exp\left(-\frac{\tau d^{2}}{2}\right),
where
d
⁡
a
b
=
−
FuzzRatio
⁡
a
b
/
∈
[
]
d(a,b)=1-\operatorname{FuzzRatio}(a,b)/100\in[0,1]
is the normalized fuzzy-string distance between lowercased decisions, and
τ
>
\tau>0
controls kernel precision.
The local instability surrogate at step
i
i
is

PMI
^
i
z
=
−
log
⁡
[
N

∑
n
=
N
K
τ

d
⁡
y
i
z
y
~
i
n
z
]
\widehat{\operatorname{PMI}}_{i}^{(z)}=-\log\left[\frac{1}{N}\sum\nolimits_{n=1}^{N}K_{\tau}\left(d\left(y_{i}^{(z)},\widetilde{y}_{i,n}^{(z)}\right)\right)\right].

Agreement between the executed and candidate decisions produces a small value, whereas local decision instability produces a large value. UProp accumulates these quantities as

EU
^
t
z
=
∑
i
=
t
−
PMI
^
i
z
H
^
t
z
=
IU
^
t
z
+
EU
^
t
z
\widehat{\mathrm{EU}}_{t}^{(z)}=\sum_{i=1}^{t-1}\widehat{\operatorname{PMI}}_{i}^{(z)},\qquad\widehat{H}_{t}^{(z)}=\widehat{\mathrm{IU}}_{t}^{(z)}+\widehat{\mathrm{EU}}_{t}^{(z)}.

The stepwise quantities are subsequently aggregated into a scalar uncertainty score for the trajectory.
This mechanism captures how instability in earlier decisions propagates through a trajectory, but it remains agnostic to the trajectory’s semantic final outcome. In particular, it neither consolidates distinct trajectories that reach the same outcome nor represents probability mass across competing outcomes. PMI-OE retains UProp’s propagated decision evidence but changes the object of uncertainty estimation from expected trajectory uncertainty (
H
π

𝐏
∣
x
H_{\pi}(\mathbf{P}\mid x)
) to an explicit distribution over final outcomes.
Our Approach: PMI-OE
PMI-OE consists of two stages. First, we map sampled agent trajectories to semantic outcome buckets and formulate uncertainty as the entropy of the induced distribution over final outcomes. Second, we use intrinsic and accumulated local decision instability to estimate the reliability of each trajectory and adjust how strongly it supports its realized outcome. This produces a confidence-aware outcome distribution that captures both disagreement among observed outcomes and uncertainty associated with unstable trajectories and outcomes omitted by finite sampling.
Outcome-Level Problem Formulation
A decision trajectory is not itself the object whose uncertainty ultimately matters. Different trajectories may reach the same semantic outcome, whereas locally similar trajectories may terminate in different outcomes. We therefore map each complete trajectory to an outcome bucket using a task-specific adapter:

o
z
=
g
⁡
P
z
x
\displaystyle o_{z}=g(P_{z},x).

The adapter
g
g
uses only the realized trajectory and its final answer or, when applicable, terminal environment state; it does not access ground-truth answers, correctness annotations, or success labels. Depending on the task, an outcome bucket may represent a normalized final answer, a resulting database state, an invalid-action outcome, or a no-answer outcome. The mapping may be many-to-one, allowing distinct trajectories to represent the same semantic outcome.
Let

O
=
g
P
x
P
∼
p
θ
⋅
∣
x
O=g(P,x),\qquad P\sim p_{\theta}(\cdot\mid x),

denote the random final outcome induced by the agent. Its task-conditional distribution is

p
x
b
=
Pr
P
∼
p

θ
⋅
∣
x
[
g
P
x
=
b
]
b
∈
ℬ
x
p_{x}(b)=\Pr_{P\sim p_{\theta}(\cdot\mid x)}\left[g(P,x)=b\right],\qquad b\in\mathcal{B}_{x},

where
ℬ
x
\mathcal{B}_{x}
is the outcome space for task
x
x
. The policy-induced outcome entropy is

H
O
∣
x
=
−
∑
b
∈
ℬ
x
p
x
b
log
p
x
b
H(O\mid x)=-\sum\nolimits_{b\in\mathcal{B}_{x}}p_{x}(b)\log p_{x}(b).

High entropy indicates substantial probability mass across competing outcomes; low entropy indicates concentration on a particular outcome.
Because
p
x
p_{x}
is unknown, a direct Monte Carlo estimator of outcome entropy (MC-OE) uses the sampled outcome frequencies:

p
^
MC
b
∣
x
=
Z
∑
z
=
Z
{
o
z
=
b
}
\widehat{p}_{\mathrm{MC}}(b\mid x)=\frac{1}{Z}\sum\nolimits_{z=1}^{Z}\mathbf{1}\{o_{z}=b\}.

Its plug-in entropy is

H
^
MC
O
∣
x
=
−
∑
b
∈
ℬ
obs
p
^
MC
b
∣
x
log
p
^
MC
b
∣
x
\widehat{H}_{\mathrm{MC}}(O\mid x)=-\sum_{b\in\mathcal{B}_{\mathrm{obs}}}\widehat{p}_{\mathrm{MC}}(b\mid x)\log\widehat{p}_{\mathrm{MC}}(b\mid x),

where

ℬ
obs
=
{
o
z
:
z
=
…
Z
}
\mathcal{B}_{\mathrm{obs}}=\{o_{z}:z=1,\ldots,Z\}

is the empirical outcome support.
This estimator treats every trajectory as equally reliable and assigns zero mass to outcomes absent from the finite sample. Consequently, two trajectory sets with identical outcome counts receive the same uncertainty even when their intermediate decisions exhibit substantially different instability. When all sampled trajectories reach the same outcome,
H
^
MC

O
∣
x
=
\widehat{H}_{\mathrm{MC}}(O\mid x)=0
, regardless of how weakly their decision processes support that outcome.
Reliability-Weighted Outcome Distribution
PMI-OE uses accumulated local decision instability to adjust how strongly each trajectory supports its realized outcome. A stable trajectory should contribute concentrated evidence to its terminal outcome, whereas an unstable trajectory should contribute more diffuse evidence.
Trajectory reliability.
For trajectory
P
z
P_{z}
, we estimate intrinsic uncertainty at step
i
i
by averaging the negative log-likelihoods of the sampled decisions:

u
i
z
≡
IU
^
i
z
=
−
N
i
z
∑
n
=
N
i
z
log
π
θ
y
~
i
n
z
∣
h
i
z
u_{i}^{(z)}\equiv\widehat{\mathrm{IU}}_{i}^{(z)}=-\frac{1}{N_{i}^{(z)}}\sum_{n=1}^{N_{i}^{(z)}}\log\pi_{\theta}(\widetilde{y}_{i,n}^{(z)}\mid h_{i}^{(z)}),

where each log-likelihood sums over the complete generated output and
N
i
z
N_{i}^{(z)}
is the number of stored candidate slots (nominally
N
N
). We retain the implementation’s zero fallback for invalid likelihoods. We accumulate the PMI-inspired instability preceding the terminal step:

EU
^
T
z
z
=
∑
i
=
T
z
−
PMI
^
i
z
\widehat{\mathrm{EU}}_{T_{z}}^{(z)}=\sum\nolimits_{i=1}^{T_{z}-1}\widehat{\operatorname{PMI}}_{i}^{(z)}.

We then define the accumulated trajectory-instability score

s
z
=
log
⁡
+
max
⁡
u
T
z
z
+
EU
^
T
z
z
s_{z}=\log\left(1+\max(u_{T_{z}}^{(z)},0)\right)+\widehat{\mathrm{EU}}_{T_{z}}^{(z)}.

The
log
⁡
+
u
\log(1+u)
transformation preserves the ordering of intrinsic uncertainty while limiting its scale, preventing large intrinsic values from dominating the propagated PMI evidence. We convert instability into a confidence weight:

w
z
=
exp
−
s
z
/
w
z
∈
]
w_{z}=\exp(-s_{z}/2),\qquad w_{z}\in(0,1].

Stable trajectories receive
w
z
≈
w_{z}\approx 1
, while unstable trajectories receive smaller weights.
Reliability-weighted outcome evidence.
Finite trajectory samples may omit possible outcomes. We therefore augment the observed support with a distinct aggregate bucket
b
other
b_{\mathrm{other}}
:

ℬ
~
x
=
ℬ
obs
∪
{
b
other
}
\widetilde{\mathcal{B}}_{x}=\mathcal{B}_{\mathrm{obs}}\cup\{b_{\mathrm{other}}\}.

Let
K
x
=
|
ℬ
obs
|
K_{x}=|\mathcal{B}_{\mathrm{obs}}|
. We define a uniform adaptive reference distribution

π
x

b
=
K
x
+
b
∈
ℬ
~
x
\pi_{x}(b)=\frac{1}{K_{x}+1},\qquad b\in\widetilde{\mathcal{B}}_{x}.

The reference adapts to the number of observed outcomes and treats the aggregate unobserved-outcome bucket as one additional element of the augmented support.
Each trajectory contributes

q
z
b
=
w
z
{
o
z
=
b
}
+
−
w
z
π
x
b
b
∈
ℬ
~
x
\displaystyle q_{z}(b)=w_{z}\,\mathbf{1}\{o_{z}=b\}+(1-w_{z})\pi_{x}(b),\qquad b\in\widetilde{\mathcal{B}}_{x}.

The first term assigns confidence-weighted evidence to the realized outcome. The second redistributes unsupported confidence across the augmented outcome support. Hence, reliable trajectories contribute concentrated evidence, while unstable trajectories express uncertainty over observed and unobserved outcomes.
The PMI-OE distribution is the average trajectory contribution:

p
^
OPMI

b
∣
x
=
Z

∑
z
=
Z
q
z

b
\displaystyle\widehat{p}_{\mathrm{OPMI}}(b\mid x)=\frac{1}{Z}\sum\nolimits_{z=1}^{Z}q_{z}(b).

Our final uncertainty score is its entropy:

H
^
OPMI

O
∣
x
=

−
∑

b
∈
ℬ
~
x
p
^

OPMI
b
∣
x
log
p
^

OPMI
b
∣
x
\widehat{H}_{\mathrm{OPMI}}(O\mid x)=\\ -\sum\nolimits_{b\in\widetilde{\mathcal{B}}_{x}}\widehat{p}_{\mathrm{OPMI}}(b\mid x)\log\widehat{p}_{\mathrm{OPMI}}(b\mid x).

When all trajectories are fully reliable,
w
z
=
w_{z}=1
for every
z
z
, and PMI-OE reduces exactly to empirical outcome entropy:

p
^
OPMI

b
∣
x
=
p
^
MC

b
∣
x
\displaystyle\widehat{p}_{\mathrm{OPMI}}(b\mid x)=\widehat{p}_{\mathrm{MC}}(b\mid x).

PMI-OE is therefore a confidence-aware generalization of empirical outcome entropy. It distinguishes trajectory sets with identical terminal outcome counts but different decision stability, while accounting for uncertainty about outcomes omitted by finite trajectory sampling. Because trajectories are weighted by their reliability, the resulting entropy may differ from the policy-induced outcome entropy.
Theoretical Analysis
We establish three properties of PMI-OE: a fractional-count Bayesian interpretation, monotonicity with respect to trajectory confidence, and a controlled reduction to empirical outcome entropy. For a task
x
x
, let
ℬ
x
+
\mathcal{B}_{x}^{+}
contain the observed outcome buckets and an additional OTHER bucket, and let
M
x
=
|
ℬ
x
+
|
M_{x}=|\mathcal{B}_{x}^{+}|
. With the uniform reference distribution
π
x

b
=
/
M
x
\pi_{x}(b)=1/M_{x}
, PMI-OE estimates

p
^
OPMI
b
∣
x
=
Z
∑
z
=
Z
[
w
z
{
o
z
=
b
}
+
−
w
z
π
x
b
]
\widehat{p}_{\mathrm{OPMI}}(b\mid x)=\frac{1}{Z}\sum\nolimits_{z=1}^{Z}\left[w_{z}\mathbf{1}\{o_{z}=b\}+(1-w_{z})\pi_{x}(b)\right].

Thus,
w
z
w_{z}
controls how strongly trajectory
z
z
supports its realized outcome, while
−
w
z
1-w_{z}
determines its contribution to the reference distribution.
Theorem 1 (Reliability-weighted Bayesian representation).
Define the reliability-weighted fractional count and residual uncertainty mass as

C
b
=
∑
z
=
Z
w
z
{
o
z
=
b
}
A
=
∑
z
=
Z
−
w
z
\displaystyle C_{b}=\sum\nolimits_{z=1}^{Z}w_{z}\mathbf{1}\{o_{z}=b\},\qquad A=\sum\nolimits_{z=1}^{Z}(1-w_{z}),

and let
α
=
A
/
M
x
\alpha=A/M_{x}
. Then

p
^
OPMI

b
∣
x
=
C
b
+
α
∑
b
′
C
b
′
+
M
x

α
=
C
b
+
α
Z
\displaystyle\widehat{p}_{\mathrm{OPMI}}(b\mid x)=\frac{C_{b}+\alpha}{\sum_{b^{\prime}}C_{b^{\prime}}+M_{x}\alpha}=\frac{C_{b}+\alpha}{Z}.

Consequently, when
A
>
A>0
, PMI-OE coincides algebraically with the empirical-Bayes posterior mean of a categorical model with reliability-weighted fractional observations
{
C
b
}
\{C_{b}\}
and a symmetric
Dirichlet
⁡
α
…
α
\operatorname{Dirichlet}(\alpha,\ldots,\alpha)
pseudocount. When
A
=
A=0
, the result holds in the limit
α
→
\alpha\rightarrow 0
Interpretation. A fully confident trajectory contributes one count to its observed outcome. A trajectory with confidence
w
z
<
w_{z}<1
contributes only
w
z
w_{z}
fractional counts, while its residual mass becomes symmetric pseudocount evidence. Hence, the effective amount of outcome-specific evidence is
∑
z
w
z
\sum_{z}w_{z}
, rather than blindly
Z
Z
Theorem 2 (Confidence–entropy monotonicity).
Let
π
\pi
be uniform over an outcome space of size
M
M
, and, for any distribution
r
r
, define

p
c
=
c

r
+
−
c

π
c
∈
[
]
p_{c}=c\,r+(1-c)\pi,\qquad c\in[0,1].

For
≤
c
≤
c
≤
0\leq c_{1}\leq c_{2}\leq 1

p
c
≺
p
c

and

H
⁡
p
c
≥
H
⁡
p
c
p_{c_{1}}\prec p_{c_{2}}\quad\text{and}\quad H(p_{c_{1}})\geq H(p_{c_{2}}),

where
≺
\prec
denotes majorization. The entropy inequality is strict whenever
c
<
c
c_{1}<c_{2}
and
r
≠
π
r\neq\pi
For PMI-OE, let

w
¯
=
Z

∑
z
w
z
r
⁡
b
=
∑

z
w

z
{
o

z
=
b
}
∑
z
w
z
\displaystyle\overline{w}=\frac{1}{Z}\sum_{z}w_{z},\qquad r(b)=\frac{\sum_{z}w_{z}\mathbf{1}\{o_{z}=b\}}{\sum_{z}w_{z}}.

When
w
¯
>
\overline{w}>0
, Equation (2) becomes

p
^
OPMI
=
w
¯

r
+
−
w
¯

π
x
\widehat{p}_{\mathrm{OPMI}}=\overline{w}\,r+(1-\overline{w})\pi_{x}.

Theorem 2 therefore guarantees that, with the relative outcome evidence
r
r
fixed, decreasing mean trajectory confidence cannot make PMI-OE more certain. Indeed, if all trajectories unanimously produce one outcome, the support contains that outcome and OTHER, giving

H
⁡
p
^
OPMI
=
h

−
w
¯
\displaystyle H(\widehat{p}_{\mathrm{OPMI}})=h_{2}\!\left(\frac{1-\overline{w}}{2}\right).

Unlike empirical outcome entropy, this value remains positive whenever the unanimous trajectories are not fully reliable.
Proposition 1 (Reduction to Monte-Carlo Outcome Entropy (MC-OE)).
Let

p
^
MC
b
∣
x
=
Z
∑
z
{
o
z
=
b
}
\widehat{p}_{\mathrm{MC}}(b\mid x)=\frac{1}{Z}\sum_{z}\mathbf{1}\{o_{z}=b\}

be the empirical outcome distribution. For any reference distribution
π
x
\pi_{x}

TV
⁡
p
^
OPMI
p
^
MC
≤
−
w
¯
\operatorname{TV}\left(\widehat{p}_{\mathrm{OPMI}},\widehat{p}_{\mathrm{MC}}\right)\leq 1-\overline{w}.

In particular, if
w
z
=
w_{z}=1
for every trajectory, then

p
^
OPMI
=
p
^
MC

and

H
⁡
p
^
OPMI
=
H
⁡
p
^
MC
\widehat{p}_{\mathrm{OPMI}}=\widehat{p}_{\mathrm{MC}}\quad\text{and}\quad H(\widehat{p}_{\mathrm{OPMI}})=H(\widehat{p}_{\mathrm{MC}}).

Furthermore, for an outcome space of size
M
M
, if
ϵ
=
TV
⁡
p
^
OPMI
p
^
MC
≤
−
/
M
\epsilon=\operatorname{TV}(\widehat{p}_{\mathrm{OPMI}},\widehat{p}_{\mathrm{MC}})\leq 1-1/M
, then

|
H
⁡
p
^
OPMI
−
H
⁡
p
^
MC
|
≤
ϵ

log
⁡
M
−
+
h

ϵ
\left|H(\widehat{p}_{\mathrm{OPMI}})-H(\widehat{p}_{\mathrm{MC}})\right|\leq\epsilon\log(M-1)+h_{2}(\epsilon),

where
h
h_{2}
denotes binary entropy.
Together, these results characterize PMI-OE as a reliability-weighted shrinkage estimator. Holding relative outcome evidence fixed, lower trajectory confidence cannot reduce estimated outcome entropy. Moreover, PMI-OE remains close to empirical outcome entropy in the high-confidence regime and reduces to it exactly when all trajectories are fully reliable. Full proofs are provided in Appendix B.
Sampling and execution cost. For
Z
Z
realized trajectories, MC-OE requires no additional decision samples and is therefore the least expensive method. UProp and PMI-OE sample
N
−
N-1
alternatives at each visited step to estimate propagated decision instability, giving them comparable LLM-inference costs. These alternatives are not executed, so all three methods require the same number of realized task-execution steps and, when applicable, environment interactions.
Experiments
Experimental Setup
Environments and Benchmarks.
We evaluate PMI-OE on 300 database-interaction tasks from AgentBench-DB (Liu et al. 2024), 687 implicit multi-hop questions from StrategyQA (Geva et al. 2021), and 1,000 examples from the HotpotQA distractor split (Yang et al. 2018).
Benchmark evaluators determine main-trajectory failures, including invalid actions, missing answers, and incomplete tasks. All methods share failure labels per task–backbone–seed combination, although score availability may vary.

(a) AUPR (b) AUROC
Figure 2: Failure detection across nine dataset–backbone settings (mean and sample standard deviation; three seeds). Gray, blue, and orange denote the best external baseline, MC-OE, and PMI-OE, respectively. Rightmost values indicate PMI-OE’s gains over the best external baseline.
LLM Backbones and Sampling. Our open-weight backbones are Qwen 3.5 9B, Gemma 3 12B, and GPT-OSS 20B. By default, UProp, MC-OE, and PMI-OE share
Z
=
Z=4
complete trajectories; UProp and PMI-OE use
N
=
N=4
candidates per step. We use a 2,048-token generation limit and report means and sample standard deviations over seeds 101, 202, and 303. PMI-OE fixes
τ
=
\tau=1
and the adaptive uniform reference across datasets and backbones, without test-set tuning.
Baselines. We compare PMI-OE with nine baselines introduced earlier: PPL, LS, PE, SE, DEG, SD, SentSAR, UProp, and MC-OE. Single-trajectory baseline scores are averaged over trajectory steps.
Metrics. With failure as the positive class, we report area under the precision–recall curve (AUPR) and the receiver-operating characteristic curve (AUROC). AUPR is primary because failure prevalence varies across benchmarks.
UQ Performance on Benchmarks
Figure 2 and Appendix Table A1 report results across all nine dataset–backbone settings. PMI-OE achieves the best AUPR in every setting, improving over the best external baseline by
AUPR and
AUROC.
Across the nine settings, PMI-OE obtains
AUPR and
AUROC, versus
and
for MC-OE. Thus, PMI-OE improves over MC-OE by
AUPR and
AUROC on average. On StrategyQA/GPT-OSS, PMI-OE reaches
AUPR versus
for the best external baseline.
Sampling Efficiency
Figure 3 varies the candidate budget
N
∈
{
}
N\in\{1,2,3,4,6,8\}
and trajectory budget
Z
∈
{
}
Z\in\{2,3,4\}
on DBBench/Gemma and StrategyQA/Qwen. The
N
N
sweep uses
Z
=
Z=4
and seed 303; the
Z
Z
sweep averages over three seeds and deterministic trajectory orderings.
PMI-OE remains the strongest method across most evaluated budgets. Performance is comparatively insensitive to
N
N
; increasing
Z
Z
generally yields larger gains through better final-outcome coverage.
N
=
N=4
and
Z
=
Z=4
provide a practical default.
Figure 3: Sampling efficiency of PMI-OE.
Ablation Study
IU vs. EU vs. OE.
Figure 4 reports component ablations. Removing EU and IU decreases macro-average AUPR by
and
, respectively; the full method outperforms each single-component variant in seven of nine settings. These modest gains suggest that neither component alone explains the full improvement. Removing both IU and EU reduces PMI-OE to MC-OE and lowers AUPR in all nine settings by
on average.

Figure 4: Component ablation of PMI-OE.
Sensitivity Analysis.
We vary
τ
∈
{
}
\tau\in\{0.25,0.5,1,2,4\}
, a 16-fold range around
τ
=
\tau=1
. Figure 5 reports paired AUROC and AUPR changes across three seeds: StrategyQA/Qwen is nearly invariant to
τ
\tau
, while DBBench/Gemma shows only modest gains for sharper kernels.
Figure 5: Sensitivity to kernel sharpness
τ
\tau
Conclusion
We introduced PMI-OE, a training-free framework for quantifying uncertainty over the final outcomes of LLM agents. It maps complete trajectories to prediction-only outcome buckets and uses intrinsic and accumulated local instability to weight their realized outcomes. The resulting distribution reduces to empirical outcome entropy for fully reliable trajectories. Across three benchmarks, backbones, and seeds, PMI-OE consistently improves failure detection over token-, action-, trajectory-, and outcome-level baselines. Sampling, ablation, and sensitivity analyses further demonstrate its efficiency and robustness. Overall, agent uncertainty is most informative when decision stability is grounded in the distribution of final outcomes.
Acknowledgments
This material is based upon work supported by the National Science Foundation under Grant Nos. 2417747, 2220574, and 2107449.