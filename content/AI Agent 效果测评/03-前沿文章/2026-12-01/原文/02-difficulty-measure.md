# 原文存档｜Your Benchmark Is an Empirical Measure Over Difficulty

> 来源：arXiv:2610.29927v1（cs.LG）　｜　日期：2026-10-21
> 原文链接：https://arxiv.org/abs/2610.29927
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

A benchmark is not merely a collection of test questions; it naturally induces an empirical measure over difficulty. In this work, we develop this measure-based view of benchmark evaluation. This perspective allows us to identify and formalize two central failure modes: measure mismatch, where the benchmark difficulty distribution differs from the intended difficulty distribution, and coverage gaps, where uncovered regions along the difficulty axis prevent benchmarks from detecting meaningful localized training progress. We propose two diagnostic metrics that capture these two failure modes and provide rigorous theoretical guarantees. Empirically, we analyze 25 popular benchmarks spanning 7 domains using carefully estimated item difficulties. Our results show that many benchmarks implicitly overweight certain difficulty regions, so their leaderboard conclusions should be interpreted with caution; others leave substantial portions of the difficulty axis uncovered, limiting their ability to monitor the model improvement process. Finally, we turn diagnosis into action by introducing BenchFill, a simple difficulty-targeted item rewriting algorithm that effectively reduces local coverage gaps.
Project Website: benchmark-difficulty-measure.github.io
GitHub Code: https://github.com/ASTRAL-Group/benchmark-difficulty-measure
BenchFill Datasets: https://huggingface.co/datasets/Yifan99/BenchFill
11footnotetext: Equal contribution. Correspondence to Yifan Sun <yifan50@illinois.edu> and Huan Zhang <huan@huan-zhang.com>.
1 Introduction
Benchmark evaluation looks simple: we run models on a set of questions and average the results. The resulting score is then used in two main ways: to compare models on leaderboards (Alzahrani et al., 2024; Wang et al., 2018; Liang et al., 2022; Myrzakhan et al., 2024), and to monitor progress during training (Liu et al., 2025; Hu et al., 2025; He et al., 2025; Bercovich et al., 2025; Luo et al., 2025). But this simplicity hides a basic issue: the conclusion depends not only on how well models perform, but also on how benchmark questions are distributed Siska et al. (2024); Zhang et al. (2026).
Consider first the leaderboard setting in Fig. 1(a), where we want to compare two models. Suppose they perform similarly on easy questions but differ substantially on hard ones. If the benchmark places most of its weight on easy questions, while the difficulty distribution of interest places more weight on harder questions, the two evaluations can lead to different conclusions for the same pair of models: the benchmark may suggest that the two models are nearly tied, even though under the desired difficulty distribution they are clearly separated. Now consider the training setting in Fig. 1(b), where we want to track whether a model is improving. Suppose the model improves substantially over a local difficulty range. If the benchmark has few or no questions in that region, the benchmark score may barely change, even though the model has made real progress.
These two failure cases suggest that benchmark conclusions depend critically on how questions are distributed. To study this structure systematically, we organize benchmark questions along a difficulty axis, which provides a natural progression from easier to harder problems. The key conceptual step is to use difficulty as a way to define the distributional structure of the benchmark itself. This view recasts a benchmark from a collection of test questions into an empirical measure over difficulty, with each question contributing equal evaluation mass at its difficulty level.
This measure-theoretic formalization is useful because it turns the two failure cases above into precise and analyzable problems about the benchmark-induced difficulty measure. The first is a measure mismatch problem: the benchmark may distribute its mass differently from the target difficulty distribution that represents the intended evaluation objective, so benchmark conclusions can differ from the conclusions under the target difficulty distribution. The second is a coverage gap problem. Because the benchmark is an empirical measure supported only on finitely many difficulty points, there may be intervals of difficulty with little or no benchmark mass. A substantial performance gain concentrated in such an interval may therefore produce little or no change in the benchmark score. To our knowledge, this is the first work to identify and formalize measure mismatch and coverage gaps as two fundamental failure modes of benchmark evaluation.
These two problems naturally lead to two simple diagnostic metrics: the Wasserstein distance Villani and others (2009) between the benchmark measure and a target difficulty distribution, and the maximum gap between adjacent benchmark difficulty points. We provide theoretical results showing that these quantities directly characterize distributional mismatch and the detectability of localized improvements. Empirically, we analyze 25 popular benchmarks spanning 7 domains. We estimate question difficulty using Item Response Theory and compute the proposed metrics. Our results show that both issues are prevalent across benchmarks.
Our key contributions are summarized as follows:
•	• We introduce a new measure-based perspective on benchmark evaluation, representing a benchmark as an empirical measure over difficulty. This perspective formalizes measure mismatch and coverage gaps, motivates two diagnostic metrics, and yields rigorous theoretical guarantees.

•	• We conduct an empirical study across 25 benchmarks spanning 7 domains, showing that both difficulty-distribution mismatch and large coverage gaps are widespread in current benchmarks.

•	• We propose BenchFill, a difficulty-targeted gap-filling algorithm. With only three inserted items per benchmark, BenchFill reduces the sum of the top three difficulty gaps by 21.09

21.09\%

38.88\%

Figure 1: Two benchmark failure cases. In both panels, the curves show true model conditional performance as a function of question difficulty. (a) Measure Mismatch. The benchmark emphasizes easy questions, where the models perform similarly, while the difficulty distribution we care about places more weight on harder questions, where they differ substantially. Because the benchmark and the target distribution weight the difficulty axis differently, they lead to different conclusions for the same two models. (b) Coverage Gaps. A model actually improves substantially over a localized difficulty region. Because the benchmark has no questions in that region, this improvement is not reflected in the observed benchmark score, causing meaningful training progress to be missed.
2 Formalization and Theory
Difficulty space and model performance function.
We represent the difficulty of a benchmark item, e.g., a question, by a continuous variable
z
∈
[
]
z\in[0,1]
, where larger values correspond to harder items. For a model
θ
\theta
, let
s
θ

z
∈
[
]
s_{\theta}(z)\in[0,1]
denote its conditional expected performance on items with difficulty
z
z
, e.g., pass@1.
Benchmark distribution and score.
Let a benchmark
B
=
{
x
i
}
i
=
n
B=\{x_{i}\}_{i=1}^{n}
consist of
n
n
items, and let
z
i
∈
[
]
z_{i}\in[0,1]
denote the difficulty of item
x
i
x_{i}
. The benchmark score is
S
B

θ
:=
n

∑
i
=
n
s
θ

z
i
S_{B}(\theta):=\frac{1}{n}\sum_{i=1}^{n}s_{\theta}(z_{i})
. This average implicitly induces an empirical measure over the difficulty axis,

ν
B
=
n

∑
i
=
n
δ
z
i
\nu_{B}=\frac{1}{n}\sum_{i=1}^{n}\delta_{z_{i}},

where
δ
z
\delta_{z}
denotes a point mass at difficulty
z
z
. Under this representation, the benchmark score is exactly an integral with respect to the benchmark-induced difficulty measure,
S
B

θ
=
∫
s
θ

z

d

ν
B

z
S_{B}(\theta)=\int s_{\theta}(z)\,d\nu_{B}(z)
Performance difference between two models.
For two models
θ
\theta
and
θ
′
\theta^{\prime}
, define the difficulty-conditioned performance difference as
Δ
⁡
z
:=
s
θ
′

z
−
s
θ

z
\Delta(z):=s_{\theta^{\prime}}(z)-s_{\theta}(z)
, where the dependence of
Δ
\Delta
on
θ
′
θ
(\theta^{\prime},\theta)
is omitted for notational simplicity. The performance difference observed on benchmark
B
B
is

D
B

θ
′
θ
:=
S
B

θ
′
−
S
B

θ
=
n

∑
i
=
n
Δ
⁡
z
i
=
∫
Δ
⁡
z

d

ν
B

z
D_{B}(\theta^{\prime},\theta):=S_{B}(\theta^{\prime})-S_{B}(\theta)=\frac{1}{n}\sum_{i=1}^{n}\Delta(z_{i})=\int\Delta(z)\,d\nu_{B}(z).

2.1 Measure Mismatch
Benchmark-induced coupling.
The quantity
D
B

θ
′
θ
D_{B}(\theta^{\prime},\theta)
implicitly couples two distinct objects: the model-dependent function
Δ
⁡
z
\Delta(z)
and the benchmark-dependent measure
ν
B
\nu_{B}
. Thus, a leaderboard comparison is not merely determined by the difficulty-conditioned performance difference between the models; it also depends on how the benchmark allocates mass over the difficulty axis. If this allocation differs from the difficulty distribution of interest, the benchmark aggregates the same model difference under a mismatched measure. This mismatch can distort the observed model gap and, in severe cases, change the induced ordering.
Target distribution.
Formally, we introduce a target distribution
μ
∈
𝒫
⁡
[
]
\mu\in\mathcal{P}([0,1]),
which represents the intended evaluation distribution over the difficulty space. This target distribution may encode the desired application mix. Under
μ
\mu
, the target score of model
θ
\theta
and the target performance difference between
θ
′
\theta^{\prime}
and
θ
\theta
are defined as

S
μ

θ
:=
∫
s
θ

z

𝑑
μ

z
D
μ

θ
′
θ
:=
S
μ

θ
′
−
S
μ

θ
=
∫
Δ
⁡
z

𝑑
μ

z
S_{\mu}(\theta):=\int s_{\theta}(z)\,d\mu(z),\hskip 20.00003ptD_{\mu}(\theta^{\prime},\theta):=S_{\mu}(\theta^{\prime})-S_{\mu}(\theta)=\int\Delta(z)\,d\mu(z).

The discrepancy between
D
B

θ
′
θ
D_{B}(\theta^{\prime},\theta)
and
D
μ

θ
′
θ
D_{\mu}(\theta^{\prime},\theta)
arises from the mismatch between the benchmark measure
ν
B
\nu_{B}
and the target distribution
μ
\mu
. This viewpoint allows us to study distortions in leaderboard comparisons as a distribution mismatch problem.
A metric for distribution mismatch.
We measure how well the difficulty distribution of a benchmark matches a target difficulty distribution using the 1-Wasserstein distance. Specifically, for a benchmark
B
B
with empirical difficulty measure
ν
B
\nu_{B}
and a target distribution
μ
\mu
on
[
]
[0,1]
, we define its Difficulty Distribution Mismatch (DDM) as

DDM
⁡
B
μ
:=
W

ν
B
μ
=
inf
π
∈
Π
⁡
ν
B
μ
∫
[
]
|
u
−
v
|

𝑑
π

u
v
\mathrm{DDM}(B;\mu):=W_{1}(\nu_{B},\mu)=\inf_{\pi\in\Pi(\nu_{B},\mu)}\int_{[0,1]^{2}}|u-v|\,d\pi(u,v),

where
Π
⁡
ν
B
μ
\Pi(\nu_{B},\mu)
denotes the set of all couplings of
ν
B
\nu_{B}
and
μ
\mu
. Intuitively,
W

ν
B
μ
W_{1}(\nu_{B},\mu)
measures how much probability mass must be transported, and how far, to transform the benchmark difficulty distribution into the target one. The following theorem shows that this mismatch directly controls the distortion between benchmark-based and target-based performance differences.
Theorem 2.1 (Distribution mismatch controls score distortion and rank stability).
Suppose the performance difference function
Δ
\Delta
is
L
L
-Lipschitz. Then

|
D
B

θ
′
θ
−
D
μ

θ
′
θ
|
≤
L

W

ν
B
μ
\bigl|D_{B}(\theta^{\prime},\theta)-D_{\mu}(\theta^{\prime},\theta)\bigr|\leq L\,W_{1}(\nu_{B},\mu).

Consequently, if
|
D
μ

θ
′
θ
|
>
L

W

ν
B
μ
|D_{\mu}(\theta^{\prime},\theta)|>L\,W_{1}(\nu_{B},\mu)
, then

sign
⁡
D
B

θ
′
θ
=
sign
⁡
D
μ

θ
′
θ
\operatorname{sign}\bigl(D_{B}(\theta^{\prime},\theta)\bigr)=\operatorname{sign}\bigl(D_{\mu}(\theta^{\prime},\theta)\bigr),

so the benchmark-induced ordering agrees with the target ordering, i.e., no rank flip can occur.
Theorem 2.1 shows that
W

ν
B
μ
W_{1}(\nu_{B},\mu)
bounds how much the benchmark-induced score difference can differ from the target score difference. A small
W

ν
B
μ
W_{1}(\nu_{B},\mu)
means that the benchmark provides a faithful approximation to the target evaluation, while a large
W

ν
B
μ
W_{1}(\nu_{B},\mu)
indicates that the benchmark may overemphasize some difficulty regions and underrepresent others, potentially distorting model comparisons and even changing their induced ranking. App. B.1 provides the full proof and extends this result to the finite-sample setting.
A principled target distribution without prior information.
When prior information is available, it is natural to choose
μ
\mu
to reflect the intended evaluation objective over the difficulty space. In many settings, however, such prior knowledge is unavailable. In that case, choosing a non-uniform target would implicitly privilege some difficulty regions over others without evidence. To characterize a principled default choice, we consider an agnostic setting in which the location of the performance difference along the difficulty axis is completely unknown. We consider the class

ℱ
ρ
:=
{
Δ
:
[
]
→
[
−
]
measurable
:
∫
Δ
z
d
z
=
ρ
}
ρ
∈
−
\mathcal{F}_{\rho}:=\left\{\Delta:[0,1]\to[-1,1]\ \text{measurable}:\int_{0}^{1}\Delta(z)\,dz=\rho\right\},\hskip 20.00003pt\rho\in(-1,1).

This class encodes an uncertainty set: the signed performance difference has a fixed average level
ρ
\rho
over the difficulty axis, but its location is otherwise unrestricted.
For any candidate target distribution
μ
∈
𝒫
⁡
[
]
\mu\in\mathcal{P}([0,1])
, define its worst-case retained difference by

V
ρ

μ
:=
inf
Δ
∈
ℱ
ρ
∫
Δ
⁡
z

𝑑
μ

z
V_{\rho}(\mu):=\inf_{\Delta\in\mathcal{F}_{\rho}}\int\Delta(z)\,d\mu(z).

The following theorem shows that, under complete uncertainty about where along the difficulty axis the performance difference occurs, the uniform distribution is the unique maximin target, and is the only choice whose worst-case retained difference remains equal to the average difference
ρ
\rho
Theorem 2.2 (Uniform target as the unique maximin choice).
For
ρ
∈
−
\rho\in(-1,1)
, we have

sup
μ
∈
𝒫
⁡
[
]
V
ρ

μ
=
ρ
\sup_{\mu\in\mathcal{P}([0,1])}V_{\rho}(\mu)=\rho,

and the unique maximizer is the uniform distribution
λ
=
Unif
⁡
[
]
\lambda=\mathrm{Unif}[0,1]
Theorem 2.2 does not claim that the uniform distribution is universally optimal. Rather, it justifies the uniform target as a principled default when no prior information over the difficulty space is available. In that case, adopting the uniform target avoids introducing an additional preference over difficulty regions and provides a neutrality criterion for benchmark evaluation: the evaluation does not privilege any difficulty region a priori. Full proof is provided in App. B.1.
2.2 Coverage Gaps
Discrete benchmark measures may fail to monitor local training improvements.
Benchmarks are often used not only for final model comparison, but also to monitor training progress (He et al., 2025; Yu et al., 2025; Luo et al., 2025). However, training improvements are often local rather than uniform: a model may improve substantially over a particular difficulty range while improving only modestly elsewhere.
Recall that a benchmark score is an integral with respect to the benchmark empirical measure
ν
B
\nu_{B}
. Since
ν
B
\nu_{B}
is a discrete measure supported only on the finitely many benchmark difficulty points, it assigns zero mass to every interval that contains no benchmark item. Consequently, even if the model improves substantially on a nontrivial contiguous difficulty region, the benchmark score may not reflect this improvement when the region contains no benchmark item. In this sense, a benchmark can fail as a progress monitor when its local resolution is insufficient.
Maximum gap.
We first characterize the local resolution of a benchmark through its maximum gap. Let
≤
z
≤
⋯
≤
z
n
≤
0\leq z_{(1)}\leq\cdots\leq z_{(n)}\leq 1
be the ordered benchmark difficulty points, and define
z
:=
z_{(0)}:=0
and
z
n
+
:=
z_{(n+1)}:=1
. The maximum gap of benchmark
B
B
is

G
⁡
B
:=
max
≤
j
≤
n
⁡
z
j
+
−
z
j
G(B):=\max_{0\leq j\leq n}\bigl(z_{(j+1)}-z_{(j)}\bigr)

i.e., the length of the largest interval on the difficulty axis that contains no benchmark point.
A hypothesis testing formulation.
To formalize whether a benchmark can reliably detect localized training improvements, we cast the problem as a hypothesis test. Under the null hypothesis, there is no improvement. Under the alternative, the post-improvement performance exceeds the pre-improvement performance by at least
a
a
over some contiguous difficulty interval of width
w
w
. The following theorem shows that the benchmark maximum gap
G
⁡
B
G(B)
is the exact asymptotic minimax detection boundary.
Theorem 2.3 (Maximum gap as an exact asymptotic minimax detection boundary).
Fix a test level
α
∈
\alpha\in(0,1)
and
a
∈
]
a\in(0,1]
. Let
s
−
s
+
:
[
]
→
[
]
s^{-},s^{+}:[0,1]\to[0,1]
denote the pre- and post-improvement performance curves, respectively. For a benchmark
B
B
, let
Π
α
∗

B
w
a
k
\Pi_{\alpha}^{*}(B;w,a,k)
denote the minimax worst-case power of level-
α
\alpha
tests based on
k
k
repeated samples per benchmark item for testing

H
:
s
−
=
s
+

versus

H
:
∃
interval

I
⊂
[
]
|
I
|
=
w
s
+

z
−
s
−

z
≥
a

∀
z
∈
I
H_{0}:\ s^{-}=s^{+}\hskip 20.00003pt\text{versus}\hskip 20.00003ptH_{1}:\ \exists\ \text{interval }I\subset[0,1],\ |I|=w,\ s^{+}(z)-s^{-}(z)\geq a\ \ \forall z\in I.

1	1. If w
≤
G
⁡
B

w\leq G(B)

, then Π
α
∗

B
w
a
k

=
α

\Pi_{\alpha}^{*}(B;w,a,k)=\alpha

for every k
∈
ℕ

k\in\mathbb{N}

2	2. If w
>
G
⁡
B

w>G(B)

, then lim
k
→
∞

Π
α
∗

B
w
a
k

=

\lim_{k\to\infty}\Pi_{\alpha}^{*}(B;w,a,k)=1

Therefore,
G
⁡
B
G(B)
exactly characterizes the asymptotic minimax detection boundary for benchmark
B
B
Theorem 2.3 shows that the discrete geometry of the benchmark induces a sharp detectability phase transition. If the width of a local improvement does not exceed the maximum adjacent difficulty gap, then no level-
α
\alpha
test can achieve nontrivial worst-case power, regardless of how many repeated evaluations are performed. In other words, such an improvement can be completely invisible to the benchmark in the worst case. Once the improvement width exceeds the maximum gap, repeated evaluation can eventually make the signal detectable. In this sense,
G
⁡
B
G(B)
characterizes the intrinsic local resolution limit of benchmark
B
B
. The full proof is given in App. B.2.
3 Empirical Diagnosis of Current Benchmarks

Figure 2: Overview of our benchmark difficulty estimation and metric calculation pipeline. We collect empirical success rates from multiple LLMs on benchmark items, diagnose the response matrix, fit a 1PL IRT model to estimate item difficulties, perform post-fit IRT diagnostics, and compute two metrics over the normalized difficulty distribution.
We analyze a collection of widely used benchmarks from diverse domains using the two metrics proposed earlier. Fig. 2 provides an overview of our difficulty estimation and metric calculation pipeline. Specifically, we consider 25 popular benchmarks spanning math, coding, agentic tasks, logic, science, instruction-following, and medicine. Detailed information about these benchmarks is provided in App. C.1.
3.1 Difficulty Estimation and Metrics Calculation
Method: Item Response Theory.
To estimate benchmark item difficulty, one may be tempted to use each item’s average failure rate across models (Yu et al., 2025; Sun et al., 2026; Wen et al., 2025). However, item difficulty is inherently relative to model ability: it should depend not only on how many models fail an item, but also on how capable the models that fail or solve it are. We therefore use Item Response Theory (IRT), an established psychometric framework (Lord, 1952; Rasch, 1993) that has been widely adopted for difficulty estimation in LLM benchmark analysis (Ding et al., 2024; Rodriguez et al., 2021; Hofmann et al., 2025; Kipnis et al., 2024; Polo et al., 2024; Zhou et al., 2026). IRT models the probability that a model solves an item as a function of both model ability and item difficulty. In the commonly used one-parameter logistic model (1PL), each model
j
j
is assigned an ability parameter
θ
j
\theta_{j}
, and each item
i
i
is assigned a difficulty parameter
b
i
b_{i}
. The probability that model
j
j
correctly solves item
i
i
is modeled as

Pr
⁡
Y
i

j
=
=
σ
⁡
θ
j
−
b
i
\Pr(Y_{ij}=1)=\sigma(\theta_{j}-b_{i}),

where
σ
⁡
⋅
\sigma(\cdot)
is the logistic function. Intuitively, items with larger
b
i
b_{i}
require higher model ability to be solved correctly, and the estimated
b
i
b_{i}
therefore provides a natural measure of item difficulty. For multiple-choice benchmarks, the model above can be naturally extended with a guessing parameter.
In practice, difficulty estimation begins by collecting the performance of multiple models on benchmark items, forming a response matrix
Y
∈
ℝ
n
×
m
Y\in\mathbb{R}^{n\times m}
, where
Y
i

j
Y_{ij}
denotes the empirical success rate of model
j
j
on item
i
i
. The latent abilities
{
θ
j
}
j
=
m
\{\theta_{j}\}_{j=1}^{m}
and item difficulties
{
b
i
}
i
=
n
\{b_{i}\}_{i=1}^{n}
are then estimated by fitting the likelihood induced by the IRT model. To ensure reliable difficulty estimation, we take several practical measures, including careful model selection and rigorous IRT fitting diagnostics.
Model selection.
Accurate difficulty estimation requires models with diverse capability levels. To ensure sufficient ability coverage, we deliberately select models spanning a wide range of capabilities. For non-agentic benchmarks, we select
LLMs, ranging from
B to
B parameters, using the public leaderboard from Text Arena11 1 https://arena.ai/leaderboard. Models are first ordered by their overall capability aggregated across multiple domains, then divided into several approximately equal intervals along this ranking. We perform stratified sampling by selecting one model from each interval and additionally include a few models from both the top and bottom of the ranking to better capture the extremes of the capability spectrum. Each selected model is evaluated on each benchmark item with up to
rollouts using the model-recommended temperature and top-
p
p
. For agentic benchmarks, tasks typically require strong proprietary models. We therefore rely on the evaluation results from HAL Kapoor et al. (2026), which reports the performance of
state-of-the-art closed-source LLMs on agentic task benchmarks. Detailed information about the models is provided in App. C.2.
IRT fitting and diagnostics.
We estimate the IRT parameters using Bayesian inference via MCMC. To ensure reliable difficulty estimation, we perform a series of diagnostics both before and after IRT fitting. Before fitting, we examine the informativeness and structural consistency of the response matrix using
metrics. After fitting, we assess convergence and sampling quality using
standard Bayesian diagnostics, including the Gelman–Rubin statistic (
R
^
\hat{R}
), effective sample size (ESS), and the number of divergent transitions. All benchmarks pass all
diagnostic checks. For non-agentic benchmarks, we further conduct a leave-one-out (LOO) robustness analysis. Results suggest that our choice of
models is sufficient for stable difficulty estimation. To support future work, we also publicly release the carefully curated difficulty estimates for the
benchmarks22 2 https://github.com/ASTRAL-Group/benchmark-difficulty-measure/tree/main/data/benchmarks. Detailed definitions and diagnostic results are provided in App. C.3. We also provide additional model-comparison analyses against 2PL and multidimensional IRT models in App. C.5.
Proposed metric calculation.
For each benchmark, after estimating item difficulties, we first normalize them to
[
]
[0,1]
and compute their empirical cumulative distribution function (ECDF). Since in general no additional prior information over the difficulty space is available, we quantify distribution mismatch by computing the 1-Wasserstein distance between the benchmark empirical measure and a same-size empirical uniform reference on
[
]
[0,1]
. In one dimension, this is equivalently the
L
L_{1}
distance between their ECDFs. We compute the maximum gap according to Eq. (1) and also report the sum of the five largest adjacent gaps as a reference metric. We provide posterior uncertainty analyses for both metrics in App. C.6.
3.2 Results and Analysis
Several benchmarks exhibit large deviations from the neutral uniform target.
Tab. 1 shows that 10 out of 25 benchmarks have
DDM
≥
\mathrm{DDM}\geq 0.10
, indicating that their empirical difficulty distributions must be transported by an average distance of at least 10% of the full difficulty range to match the same-size uniform reference. These benchmarks therefore encode a strong implicit difficulty weighting: their aggregate scores are more sensitive to overrepresented difficulty regions and less sensitive to underrepresented ones. Non-uniformity is not inherently problematic when it matches the intended evaluation objective. However, when no such objective is specified, high-DDM leaderboard results should not be interpreted as difficulty-neutral comparisons. Instead, they reflect comparisons under the benchmark’s empirical difficulty weighting, so users should check whether this weighting matches the difficulty distribution relevant to their use case. App. D presents a simple benchmark calibration algorithm for moving a benchmark distribution closer to a chosen target.
Many benchmarks exhibit large local coverage gaps.
Tab. 1 shows that 8 out of 25 benchmarks have
Max

Gap
≥
\mathrm{Max\ Gap}\geq 0.10
. As a result, a training run may make meaningful local progress in an uncovered difficulty region, while the aggregate benchmark score remains nearly unchanged. This can cause useful training progress to be underestimated, promising runs to be prematurely discarded, and compute to be misallocated. Moreover, the problem is not limited to the single largest gap. We find that 9 out of 25 benchmarks have
Top

Sum
≥
\mathrm{Top\text{-}5\ Sum}\geq 0.30
. For example, Fig. 3 shows that AIME24 and AIME25 have top-5 gap sums close to
, leaving large portions of the difficulty axis locally unresolved despite their widespread use for monitoring RLVR training Luo et al. (2025); Liu et al. (2025); Guo et al. (2025); Yue et al. (2025).
We note that although
Max

Gap
\mathrm{Max\ Gap}
intrinsically depends on benchmark size, this reflects a real coverage limitation rather than merely a nuisance effect: even if a large gap is expected for a small benchmark, it is still an uncovered difficulty interval, and by Theorem 2.3, localized improvements inside such an interval may be undetectable in the worst case. Importantly, we find that coverage gaps are not merely a small-benchmark artifact: benchmarks with hundreds of items, such as HumanEval and BBH-5 objects, also exhibit substantial gap metrics. This motivates gap filling as a practical and necessary way to improve local benchmark resolution.
Figure 3: Benchmark difficulty distributions. Each panel shows the ECDF of normalized item difficulties for one benchmark, together with the neutral uniform reference. Colored shaded intervals mark the five largest adjacent difficulty gaps, with labels denoting the corresponding gap sizes. Additional benchmark examples are provided in Fig. 6.
Table 1: Summary of proposed metrics across benchmarks.
DDM
\mathrm{DDM}
denotes the 1-Wasserstein distance between the benchmark empirical difficulty distribution and a same-size empirical uniform distribution on
[
]
[0,1]
Max

Gap
\mathrm{Max\ Gap}
is the largest gap between consecutive normalized difficulties, and
Top

Sum
\mathrm{Top\text{-}5\ Sum}
is the sum of the five largest such gaps. # denotes the number of benchmark items. Lower is better for all three metrics. Highlighted entries mark comparatively large values for each metric:
DDM
≥
\mathrm{DDM}\geq 0.10
Max

Gap
\mathrm{Max\ Gap}

≥
\geq 0.10
, or
Top

Sum
\mathrm{Top\text{-}5\ Sum}

≥
\geq 0.30
Benchmark
DDM
\mathrm{DDM}
Max

Gap
\mathrm{Max\ Gap}
Top

Sum
\mathrm{Top\text{-}5\ Sum}
#
MATH-500
Minerva-Math
OlympiadBench
Gaokao2023en
AMC23
AIME24
AIME25
AIME26
MMLU-Pro-Biology
MMLU-Pro-Chemistry
MMLU-Pro-Physics
GPQA-Diamond
ScienceQA
Benchmark
DDM
\mathrm{DDM}
Max

Gap
\mathrm{Max\ Gap}
Top

Sum
\mathrm{Top\text{-}5\ Sum}
#
HumanEval
MBPP+
GAIA
CORE-Bench Hard
SWE-bench-Mini
USACO
IFEval
BBH-3 objects
BBH-5 objects
BBH-7 objects
ZebraLogic
MedQA
4 BenchFill: Difficulty-Targeted Gap Filling

Figure 4: Overview of BenchFill. BenchFill iteratively rewrites parent items into child variants, annotates their difficulties, and updates the memory to guide the next round of gap filling.
4.1 Problem Setting and Method
Problem setting.
Let
B
=
{
x
i
}
i
=
n
B=\{x_{i}\}_{i=1}^{n}
be the current benchmark, where each item
x
i
x_{i}
has an estimated difficulty
z
i
z_{i}
. We sort the difficulties and consider an adjacent gap
[
z
L
z
R
]
[z_{L},z_{R}]
between two benchmark items. Reducing such gaps improves a benchmark’s local resolution and its ability to capture localized model improvements. Thus, our goal is to obtain a valid new item
x
new
x_{\mathrm{new}}
whose difficulty is as close as possible to the target difficulty
z
⋆
=
z
L
+
z
R
/
z^{\star}=(z_{L}+z_{R})/2
, the midpoint that most reduces the gap under a single insertion. The new item is added to the benchmark rather than replacing any existing item. By default, we apply this procedure to the largest gap of the benchmark.
One direct approach is to ask human experts to design new items at the target difficulty, but this process can be costly Rein (2024); Phan et al. (2025). Motivated by recent work on LLM-assisted benchmark augmentation Cheng et al. (2026); Li et al. (2025); Ying et al. (2024); Xia et al. (2024), we instead use LLMs to rewrite existing benchmark items into new variants at targeted difficulty levels. This rewriting-based approach is scalable, uses existing items as local references for controlled difficulty adjustment, and helps preserve the format and style of the original benchmark. To ensure item quality, the final selected items are further validated by human experts. We next introduce BenchFill, a rewrite-and-annotate evolutionary search algorithm (Sharma, ; Liu et al., 2026) for automated difficulty-targeted item rewriting. Alg. 2 gives the pseudocode, and Fig. 4 illustrates the procedure.
BenchFill.
Given a target difficulty
z
⋆
z^{\star}
, our algorithm maintains a memory
ℳ
\mathcal{M}
of annotated item–difficulty pairs. The memory is initialized with existing benchmark items whose difficulties are closest to the selected gap, and is later updated during the search. Each round follows a parent–child rewriting step. A parent item is an existing or previously rewritten item selected from
ℳ
\mathcal{M}
as the main reference for rewriting, while a child item is a newly proposed variant derived from a parent.
At round
t
t
, we retrieve a small set of parent items from
ℳ
\mathcal{M}
whose annotated difficulties are closest to the target difficulty
z
⋆
z^{\star}
. For each parent item, the rewriter LLM is conditioned on the parent, the target difficulty, and a reference list of nearby item–difficulty pairs. The reference list provides local examples around
z
⋆
z^{\star}
, typically including items slightly below and above the target difficulty, e.g., items with difficulties
, and
when
z
⋆
=
z^{\star}=0.55
. The rewriter then rewrites each parent into a batch of child items while preserving the format and style of the benchmark.
After rewriting, each child item is passed to the difficulty annotator module, detailed below, which returns an estimated difficulty
z
^
\hat{z}
. We keep only valid33 3 We use GPT-5.4 as a validity judge to verify whether the answer associated with each rewritten item is correct. child items and add their annotated item–difficulty pairs
x
z
^
(x,\hat{z})
back to
ℳ
\mathcal{M}
. This update makes the search adaptive: whenever a rewritten child is closer to
z
⋆
z^{\star}
than previous items, it becomes more likely to be retrieved as a parent or included in the reference list in later rounds. The rewriter is therefore conditioned on increasingly target-relevant examples as the search progresses, rather than rewriting each batch independently. After
T
T
rounds, we select the valid child item minimizing
|
z
^
−
z
⋆
|
|\hat{z}-z^{\star}|
as the proposed gap-filling item. Before insertion into the benchmark, the final item is subject to careful manual review by human experts.
Difficulty annotation module details.
For each rewritten item
x
x
, we annotate its difficulty by online calibration under the IRT model fitted on the original benchmark. Let
θ
^
j
\hat{\theta}_{j}
be the pre-estimated ability of model
j
j
. We evaluate each model on
x
x
for
K
j
K_{j}
trials and observe
c
j
c_{j}
correct responses. The item difficulty is estimated by fitting only the new item parameter:

b
^

x
=
arg
⁡
max
⁡
∑
j
=
m

b

⁡
[
c
j

log
⁡
σ
⁡
θ
^
j
−
b
+
K
j
−
c
j

log
⁡
−
σ
⁡
θ
^
j
−
b
]
\hat{b}(x)=\arg\max_{b}\sum_{j=1}^{m}\left[c_{j}\log\sigma(\hat{\theta}_{j}-b)+\bigl(K_{j}-c_{j}\bigr)\log\bigl(1-\sigma(\hat{\theta}_{j}-b)\bigr)\right],

where
σ
⁡
⋅
\sigma(\cdot)
is the logistic function44 4 For multiple-choice benchmarks, we additionally incorporate the same chance-level guessing parameter used in the original IRT fitting, which is omitted here for notational simplicity.. This online calibration places each rewritten item on the same IRT scale as the original benchmark without refitting the full model.
4.2 Experimental Setup and Results
Experimental setup.
We perform gap filling on 8 representative benchmarks from diverse domains. For each benchmark, we target the three most pronounced coverage gaps. We use MiniMax-M2.7 Chen et al. (2026) as the rewriter LLM, with temperature set to
. The search runs for at most 8 rounds; in each round, we retrieve 4 parent items, rewrite each parent into 4 child items, and provide a reference list of at most 16 nearby item–difficulty pairs. As a baseline, we use a budget-matched best-of-
N
N
uniform-parent rewriting variant. Additional implementation details are provided in App. E.1.
Results.
As shown in Tab. 2, with only three inserted items per benchmark, BenchFill reduces
Top

Sum
\mathrm{Top\text{-}3\ Sum}
by
21.09\%
38.88\%
. We also include the oracle result, but only as a reference upper bound, not as an implementable gap-filling method. The achieved reductions are close to this oracle reference: on average, BenchFill achieves a
32.67\%
reduction, compared with
35.06\%
for the oracle and
17.52\%
for the budget-matched uniform-parent baseline. On AIME24, AIME25, and AIME26, BenchFill reaches the oracle reduction. These reductions show that BenchFill improves coverage of the largest under-covered difficulty regions, which can strengthen a benchmark’s ability to monitor localized training progress. We further report Target Dev. and BenchFill consistently achieves a Target Dev. below
, indicating that our proposed algorithm can produce items close to the intended difficulty levels. Representative generated items are shown in Tab. 13.
Table 2: Gap-filling results. Top-3 Gap Sum Reduction reports the relative reduction (%) from the original benchmark, where larger is better. Target Dev. is the mean absolute deviation between the selected item difficulty and the target difficulty over three filled gaps, where lower is better. Baseline uses a budget-matched best-of-
N
N
uniform-parent rewriting strategy. Oracle is an idealized upper bound that sequentially inserts three items, each at the midpoint of the current largest gap, rather than an actual gap-filling method.
Benchmark
Top-3 Gap Sum Reduction (%)
↑
\uparrow
Target Dev.
↓
\downarrow

Baseline
BenchFill
Oracle
Baseline
BenchFill
AIME24
AIME25
AIME26
AMC23
Gaokao2023en
BBH-3 objects
MMLU-Pro-Biology
IFEval
Average
Figure 5: Difficulty distributions of four benchmarks before and after gap filling. Orange and blue curves show the empirical difficulty distributions before and after applying BenchFill, respectively. Shaded regions indicate the largest original coverage gaps. The annotated values show the maximum gaps before and after filling.
4.3 Curated Gap-Filled Benchmarks
To provide a community resource for more reliable evaluation of future models and training methods, we further apply BenchFill to construct gap-filled variants of four widely used math benchmarks with substantial coverage gaps: AMC23, AIME24, AIME25, and AIME26. We expand these benchmarks from 40, 30, 30, and 30 items to 80, 50, 52, and 53 items, respectively. All generated items are manually reviewed, and low-quality or incorrect items are discarded. We release the resulting variants as AMC23-BenchFill, AIME24-BenchFill, AIME25-BenchFill, and AIME26-BenchFill55 5 https://huggingface.co/datasets/Yifan99/BenchFill. As shown in Fig. 5, these variants substantially reduce the largest original coverage gaps and bring the empirical difficulty distributions closer to a uniform distribution, providing more comprehensive coverage across the difficulty spectrum.
5 Related Work
Science of benchmarking.
A recent line of work has shifted attention from improving leaderboard scores to examining whether benchmark scores themselves provide reliable scientific evidence. Beyond data contamination, where benchmark test items appear in model training data and potentially inflate evaluation scores Oren et al. (2024); Sun et al. (2025); Zhu et al. (2024), prior studies show that benchmark results can be sensitive to decoding, prompting, and implementation details Hochlehnert et al. (2025), and brittle to surface wording or dataset flaws Mousavi et al. (2026). Other work studies evaluation reliability through the lens of signal and noise Heineman et al. (2025), or proposes broader benchmark-quality criteria and shows that widely used benchmarks vary substantially in quality Qian et al. (2026). Our work complements these efforts by formulating a benchmark as an empirical measure over difficulty, enabling us to rigorously formalize measure mismatch and coverage gaps.
IRT and its applications.
IRT originated in psychometrics as a framework for educational and psychological measurement Embretson and Reise (2013); Lord (2012). In NLP, Lalor et al. (2016) introduced IRT to system evaluation, and Rodriguez et al. (2021) extended this perspective to leaderboard analysis. IRT has since become a widely used foundation for difficulty-aware evaluation in LLM benchmarking. Easy2Hard-Bench Ding et al. (2024) uses IRT to assign standardized continuous difficulty labels to benchmark items; it also validates these labels against human pairwise judgments and reports stronger alignment than GPT-4-based difficulty annotators. Zhou et al. (2026) uses an IRT-based framework to analyze the measurement quality of existing LLM benchmarks.
6 Conclusion
In this work, we view each benchmark as an empirical measure over difficulty. This perspective enables us to formalize measure mismatch and coverage gaps, leading to theoretical results and practical diagnostics. We believe this empirical-measure view has the potential to open new ways to rigorously study and rethink benchmark evaluation.
Acknowledgments
We thank Modal for supporting this research through the Modal for Academics compute grant. We are also grateful to Sirui Chen and Junsheng Huang for their insightful discussions and valuable feedback, which helped improve this work.
