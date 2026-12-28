# 原文存档｜Higher-Order Confidence Intervals for Large Language Model Evaluation

> 来源：arXiv:2612.40927v1（cs.LG）　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.40927
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Large language models (LLMs) are routinely evaluated on fixed benchmarks to understand their capabilities. Since LLM outputs are stochastic, standard errors across repeated runs of the full benchmark are often reported to quantify this variation, but they are costly and their coverage error is not quantified. In this paper, we propose Higher-Order Confidence Intervals (HOCI), a principled framework that quantifies how much the mean performance difference between LLMs varies across evaluation runs, at a small fraction of this cost. Concretely, HOCI repeats the evaluation only on a small random subset of benchmark problems and estimates the within-problem variance and skewness to refine the normal approximation with higher-order corrections, yielding simultaneous confidence intervals for these differences. We show that only
O
⁡
N
O(\sqrt&#123;N&#125;)
additional evaluations per model suffice to achieve an
O
⁡
N
−
O(N^&#123;-1&#125;)
simultaneous coverage deficiency for a fixed confidence level and comparison set, provided that the within-problem variances are bounded away from zero. Extensive experiments on synthetic data and three real-world applications demonstrate that HOCI attains coverage close to the nominal level with narrower confidence intervals than baselines at a matched evaluation budget.
$\ast$$\ast$footnotetext: Corresponding author: Wang Zhou. Email: wangzhou@nus.edu.sg
1 Introduction
Accurate evaluation of large language models (LLMs) is essential for understanding their capabilities, which in turn underpins model quantization (Frantar et al., 2023), training (Wang et al., 2026), and selection (Bowyer et al., 2025). In practice, LLMs are evaluated on a fixed benchmark under a standardized protocol and ranked by their average performance. However, LLM outputs are stochastic (Blackwell et al., 2024; Madaan et al., 2024; Gonzalez et al., 2025), so evaluation scores vary across runs. Consequently, a higher empirical mean does not by itself establish that one model outperforms another in expectation (Vashurin et al., 2025; Gao et al., 2026). Moreover, evaluating LLMs is costly and time-consuming, which limits the number of runs that can be afforded. This underscores the need for an evaluation framework that compares models both efficiently and with statistical guarantees.
Recent work has turned to certifiable LLM evaluation. One line of work evaluates a single LLM on a subset of the benchmark and constructs confidence intervals for its performance (Wang et al., 2025; Hsu and Shekhar, 2026; Wu et al., 2026; Zhou et al., 2026b), but it targets one model at a time and does not account for the variation of model outputs across runs. A second line accounts for this variation by repeating the evaluation of the entire benchmark. Within this line, some methods report standard errors across runs (Miller, 2024; Gonzalez et al., 2025; Wang, 2025), but the resulting intervals rely on first-order normal approximations whose coverage error is not quantified. BB-EDGE (Gao et al., 2026) instead provides finite-sample guarantees through anytime-valid hypothesis tests. However, it certifies only which model is better, not by how much, and deployment decisions often depend on this magnitude. Besides, both require repeated full runs of the benchmark, at several times the cost of a single evaluation. What is still missing is a method that constructs confidence intervals with provably accurate coverage for comparing models across runs at a fraction of this cost.
In this paper, we propose Higher-Order Confidence Intervals (HOCI), a principled framework for efficiently quantifying differences in mean performance between LLMs with second-order accurate simultaneous coverage across all comparisons of interest. In particular, HOCI reuses a single standard evaluation run and performs additional evaluations on a small number of randomly sampled problems to estimate the average within-problem variance and third cumulant of the paired score differences. It then smooths the discrete score differences with a uniform perturbation and refines the normal approximation using an Edgeworth correction for skewness and a Satterthwaite-type adjustment for variance estimation uncertainty. Finally, HOCI applies a Bonferroni correction to construct simultaneous confidence intervals for the pairwise performance differences. We characterize how the required follow-up budget depends on the benchmark size
N
N
and the within-problem variances. For a fixed confidence level and comparison set,
O
⁡
N
O(\sqrt&#123;N&#125;)
additional evaluations per model suffice for an
O
⁡
N
−
O(N^&#123;-1&#125;)
simultaneous coverage deficiency when these variances are bounded away from zero.
Extensive experiments on both synthetic and real-world benchmarks confirm the statistical validity and efficiency of HOCI. The simulation results demonstrate that HOCI attains coverage close to the nominal level while producing narrower intervals than all baselines. For real-world scenarios, we apply HOCI to model quantization, training, and leaderboard comparison, covering five open-weight LLMs together with their quantized and post-trained variants, on five benchmarks. For example, on model quantization, HOCI reduces the shortfall of the best baseline by about
45\%
on GSM8K. Moreover, HOCI uses far fewer evaluations than reporting standard deviations across repeated runs, whose coverage error is in addition not quantified.
Our contributions are summarized as follows:
1	1. We propose HOCI, an efficient framework for constructing simultaneous confidence intervals for performance differences between LLMs across runs. It repeats the evaluation only on a small random subset of problems and refines the normal approximation with higher-order corrections.

2	2. We establish a higher-order bound on HOCI’s simultaneous coverage deficiency, achieving O
⁡
N
−

O(N^&#123;-1&#125;)

with only O
⁡
N

O(\sqrt&#123;N&#125;)

additional evaluations per model under the conditions above. We establish the minimax rate for estimating the oracle radius under adaptive sampling and characterize HOCI’s asymptotic efficiency relative to pooled-count bounds.

3	3. We conduct extensive experiments on synthetic benchmarks and three real-world applications, showing that HOCI attains coverage close to the nominal level with narrower intervals than all baselines.

2 Problem Formulation
In this section, we formalize the evaluation setup and state the two inference targets considered in this paper: one-sided and two-sided confidence intervals for pairwise gains under a fixed benchmark and protocol.
Model Comparison.
We consider
M
≥
M\geq 2
language models
f
…
f
M
f_&#123;1&#125;,\dots,f_&#123;M&#125;
evaluated on a fixed benchmark
ℬ
=
&#123;
𝐱
i
𝐲
i
&#125;
i
=
N
\mathcal&#123;B&#125;=\&#123;(\mathbf&#123;x&#125;_&#123;i&#125;,\mathbf&#123;y&#125;_&#123;i&#125;)\&#125;_&#123;i=1&#125;^&#123;N&#125;
, where
𝐱
i
\mathbf&#123;x&#125;_&#123;i&#125;
is the input of problem
i
i
and
𝐲
i
\mathbf&#123;y&#125;_&#123;i&#125;
is its reference answer. All models are evaluated under a fixed, shared protocol
𝒫
\mathcal&#123;P&#125;
, which specifies how models are queried and how outputs are scored. Given
𝐱
i
\mathbf&#123;x&#125;_&#123;i&#125;
, model
f
j
f_&#123;j&#125;
generates a random output
𝐲
^
j

i
=
f
j

𝐱
i
\widehat&#123;\mathbf&#123;y&#125;&#125;_&#123;ji&#125;=f_&#123;j&#125;(\mathbf&#123;x&#125;_&#123;i&#125;)
, which is correct if it matches
𝐲
i
\mathbf&#123;y&#125;_&#123;i&#125;
under
𝒫
\mathcal&#123;P&#125;
. Let
b
j

i
b_&#123;ji&#125;
be the probability that
𝐲
^
j

i
\widehat&#123;\mathbf&#123;y&#125;&#125;_&#123;ji&#125;
is correct. We define the expected performance of
f
j
f_&#123;j&#125;
on
ℬ
\mathcal&#123;B&#125;
as
θ
j
=
N

∑
i
=
N
b
j

i
\theta_&#123;j&#125;=\tfrac&#123;1&#125;&#123;N&#125;\sum_&#123;i=1&#125;^&#123;N&#125;b_&#123;ji&#125;
. For each ordered pair
j
l
(j,l)
with
j
≠
l
j\neq l
, the quantity of interest is the average gain of
f
j
f_&#123;j&#125;
over
f
l
f_&#123;l&#125;

θ
j

l
=
θ
j
−
θ
l
=
N

∑
i
=
N
b
j

i
−
b
l

i
\theta_&#123;jl&#125;=\theta_&#123;j&#125;-\theta_&#123;l&#125;=\frac&#123;1&#125;&#123;N&#125;\sum_&#123;i=1&#125;^&#123;N&#125;(b_&#123;ji&#125;-b_&#123;li&#125;).

In practice,
θ
j

l
\theta_&#123;jl&#125;
is estimated from a single run by
θ
^
j

l
=
N

∑
i
=
N
Y
j

i
−
Y
l

i
\widehat&#123;\theta&#125;_&#123;jl&#125;=\tfrac&#123;1&#125;&#123;N&#125;\sum_&#123;i=1&#125;^&#123;N&#125;(Y_&#123;ji&#125;-Y_&#123;li&#125;)
, where
Y
j

i
=

&#123;
𝐲
^
j

i

is correct
&#125;
Y_&#123;ji&#125;=\mathbf&#123;1&#125;\&#123;\widehat&#123;\mathbf&#123;y&#125;&#125;_&#123;ji&#125;\text&#123; is correct&#125;\&#125;
However,
θ
^
j

l
\widehat&#123;\theta&#125;_&#123;jl&#125;
varies across runs because LLM outputs are stochastic. For example, we find that on AGNews (Zhang et al., 2015) the estimate
θ
^
j

l
\widehat&#123;\theta&#125;_&#123;jl&#125;
of Qwen3.5-9B (Qwen Team, 2026) over its W4A16 quantized version (RedHatAI, 2026) averages
points across
independent runs. Yet the individual runs range from
−
to
points, and two of them put the quantized model ahead. Quantifying this variation by a standard deviation across runs requires repeating the full benchmark, which is expensive and time-consuming. We therefore ask what can be certified about
θ
j

l
\theta_&#123;jl&#125;
from one standard evaluation run, together with
r
r
extra evaluations on each of
T
≪
N
T\ll N
problems.
One-Sided Confidence Intervals.
Fix an error level
α
∈
/
\alpha\in(0,1/2)
and a set
𝒦
⊆
&#123;
j
l
:
j
≠
l
&#125;
\mathcal&#123;K&#125;\subseteq\&#123;(j,l):j\neq l\&#125;
of comparisons of interest, both chosen in advance. For example,
𝒦
=
&#123;
j
:
j
≥
&#125;
\mathcal&#123;K&#125;=\&#123;(j,1):j\geq 2\&#125;
compares every model with a common baseline
f
f_&#123;1&#125;
, and
𝒦
=
&#123;
j
j
−
:
j
≥
&#125;
\mathcal&#123;K&#125;=\&#123;(j,j-1):j\geq 2\&#125;
compares each stage of a training pipeline with the preceding one. Our goal is to construct lower confidence bounds
&#123;
L
j

l
&#125;
j
l
∈
𝒦
\&#123;L_&#123;jl&#125;\&#125;_&#123;(j,l)\in\mathcal&#123;K&#125;&#125;
that meet the following coverage target:

ℙ
⁡
L
j

l
≤
θ
j

l

for all

j
l
∈
𝒦
≥
−
α
\mathbb&#123;P&#125;\bigl(L_&#123;jl&#125;\leq\theta_&#123;jl&#125;\ \text&#123;for all &#125;(j,l)\in\mathcal&#123;K&#125;\bigr)\geq 1-\alpha.

Such bounds certify that the expected performance of
f
j
f_&#123;j&#125;
exceeds that of
f
l
f_&#123;l&#125;
by at least
L
j

l
L_&#123;jl&#125;
, simultaneously over
𝒦
\mathcal&#123;K&#125;
. HOCI attains (1) up to an explicit higher-order error (Theorem 4.1). This guarantee concerns the gains themselves and thus does not depend on any particular run. We measure efficiency by the expected shortfall

Shortfall
=
|
𝒦
|

∑
j
l
∈
𝒦
θ
j

l
−
𝔼

L
j

l
\mathrm&#123;Shortfall&#125;=\frac&#123;1&#125;&#123;|\mathcal&#123;K&#125;|&#125;\sum_&#123;(j,l)\in\mathcal&#123;K&#125;&#125;\bigl(\theta_&#123;jl&#125;-\mathbb&#123;E&#125;L_&#123;jl&#125;\bigr),

which is the average distance by which the bounds fall below the true gains. We therefore seek a procedure that satisfies (1) with as small a shortfall as possible, using at most
r

T
rT
extra evaluations per model.
Two-Sided Confidence Intervals.
A lower bound certifies that a gain is at least
L
j

l
L_&#123;jl&#125;
, while an upper bound
U
j

l
U_&#123;jl&#125;
limits how large it can be. When both ends are of interest, we seek intervals
[
L
j

l
U
j

l
]
[L_&#123;jl&#125;,U_&#123;jl&#125;]
for each
j
l
∈
𝒦
(j,l)\in\mathcal&#123;K&#125;
with

ℙ
⁡
L
j

l
≤
θ
j

l
≤
U
j

l

for all

j
l
∈
𝒦
≥
−
α
\mathbb&#123;P&#125;\bigl(L_&#123;jl&#125;\leq\theta_&#123;jl&#125;\leq U_&#123;jl&#125;\ \text&#123;for all &#125;(j,l)\in\mathcal&#123;K&#125;\bigr)\geq 1-\alpha,

and measure efficiency by the expected width

Width
=
|
𝒦
|

∑
j
l
∈
𝒦
𝔼
⁡
U
j

l
−
L
j

l
\mathrm&#123;Width&#125;=\frac&#123;1&#125;&#123;|\mathcal&#123;K&#125;|&#125;\sum_&#123;(j,l)\in\mathcal&#123;K&#125;&#125;\mathbb&#123;E&#125;\bigl(U_&#123;jl&#125;-L_&#123;jl&#125;\bigr)

in place of (2). Within the same budget, the aim is to satisfy (3) with the smallest possible width.
3 Methodology
In this section, we present Higher-Order Confidence Intervals (HOCI), which constructs simultaneous confidence intervals for the pairwise performance differences
&#123;
θ
j

l
&#125;
j
l
∈
𝒦
\&#123;\theta_&#123;jl&#125;\&#125;_&#123;(j,l)\in\mathcal&#123;K&#125;&#125;
. Throughout, we follow prior work (Gao et al., 2026; Gu et al., 2026) in fixing the benchmark, protocol, comparison set, and follow-up design in advance and generating all responses independently (Appendix C.4). Under this setup, the construction has three parts: a follow-up design that estimates the within-problem variance and skewness of the paired differences, a one-sided bound whose critical value corrects the normal approximation for both, and a union step that turns these directed bounds into two-sided intervals.
Estimating the Within-Problem Variance and Third Cumulant.
Our starting point is the single run that standard evaluation already performs, in which every model is evaluated once on each problem. Fix a pair
j
l
∈
𝒦
(j,l)\in\mathcal&#123;K&#125;
and write
D
i
=
Y
j

i
−
Y
l

i
D_&#123;i&#125;=Y_&#123;ji&#125;-Y_&#123;li&#125;
and
S
=
∑
i
=
N
D
i
S=\sum_&#123;i=1&#125;^&#123;N&#125;D_&#123;i&#125;
, so that
S
/
N
=
θ
^
j

l
S/N=\widehat&#123;\theta&#125;_&#123;jl&#125;
is unbiased for
θ
j

l
\theta_&#123;jl&#125;
. Because LLM outputs are stochastic,
D
i
D_&#123;i&#125;
may vary across runs even though problem
i
i
is fixed. Its variance
Var
⁡
D
i
=
b
j

i

−
b
j

i
+
b
l

i

−
b
l

i
\Var(D_&#123;i&#125;)=b_&#123;ji&#125;(1-b_&#123;ji&#125;)+b_&#123;li&#125;(1-b_&#123;li&#125;)
is the within-problem variability of the gain. Averaging over problems gives the within-problem variance and third cumulant,

v
=
N

∑
i
=
N
Var
⁡
D
i
κ
=
N

∑
i
=
N
𝔼
⁡
[
D
i
−
𝔼

D
i
]
v=\frac&#123;1&#125;&#123;N&#125;\sum_&#123;i=1&#125;^&#123;N&#125;\Var(D_&#123;i&#125;),\quad\kappa=\frac&#123;1&#125;&#123;N&#125;\sum_&#123;i=1&#125;^&#123;N&#125;\mathbb&#123;E&#125;\bigl[(D_&#123;i&#125;-\mathbb&#123;E&#125;D_&#123;i&#125;)^&#123;3&#125;\bigr].

Then
θ
^
j

l
\widehat&#123;\theta&#125;_&#123;jl&#125;
has variance
v
/
N
v/N
and standardized skewness
κ
/
N

v
/
\kappa/(\sqrt&#123;N&#125;\,v^&#123;3/2&#125;)
for
v
>
v>0
. We write
v
j

l
v_&#123;jl&#125;
and
κ
j

l
\kappa_&#123;jl&#125;
when the pair matters. The single run observes each
D
i
D_&#123;i&#125;
once, so we spend the extra budget on repeated evaluations of a few problems to estimate
v
v
and
κ
\kappa
Thus, we sample
T
T
problems and evaluate every model
r
≥
r\geq 3
more times on each, with indices
I
…
I
T
I_&#123;1&#125;,\dots,I_&#123;T&#125;
drawn uniformly with replacement from
&#123;
…
N
&#125;
\&#123;1,\dots,N\&#125;
, independently of the single run. Repeated draws of the same problem receive fresh, independent evaluations. We set
r
=
r=3
by default and take
T
≍
N
T\asymp\sqrt&#123;N&#125;
, enough to calibrate the bound yet negligible against
N
N
(Remark 4.3). Let
D
~
t
…
D
~
t
r
\widetilde&#123;D&#125;_&#123;t&#125;^&#123;(1)&#125;,\dots,\widetilde&#123;D&#125;_&#123;t&#125;^&#123;(r)&#125;
denote the resulting differences on problem
I
t
I_&#123;t&#125;
, and
D
¯
t
\bar&#123;D&#125;_&#123;t&#125;
their mean. We then define

H
t
\displaystyle H_&#123;t&#125;

=
r
−

∑
u
=
r
D
~
t
u
−
D
¯
t
\displaystyle=\frac&#123;1&#125;&#123;r-1&#125;\sum_&#123;u=1&#125;^&#123;r&#125;\bigl(\widetilde&#123;D&#125;_&#123;t&#125;^&#123;(u)&#125;-\bar&#123;D&#125;_&#123;t&#125;\bigr)^&#123;2&#125;,

G
t
\displaystyle G_&#123;t&#125;

=
r
r
−

r
−

∑
u
=
r
D
~
t
u
−
D
¯
t
\displaystyle=\frac&#123;r&#125;&#123;(r-1)(r-2)&#125;\sum_&#123;u=1&#125;^&#123;r&#125;\bigl(\widetilde&#123;D&#125;_&#123;t&#125;^&#123;(u)&#125;-\bar&#123;D&#125;_&#123;t&#125;\bigr)^&#123;3&#125;.

These are the unbiased sample variance and third central moment of the
r
r
copies, so their averages
H
¯
\bar&#123;H&#125;
and
G
¯
\bar&#123;G&#125;
estimate
v
v
and
κ
\kappa
. Finally, we record

τ
^
=
T
−

∑
t
=
T
H
t
−
H
¯
v
~
=
max
⁡
H
¯
T
−
\displaystyle\widehat&#123;\tau^&#123;2&#125;&#125;=\frac&#123;1&#125;&#123;T-1&#125;\sum_&#123;t=1&#125;^&#123;T&#125;\bigl(H_&#123;t&#125;-\bar&#123;H&#125;\bigr)^&#123;2&#125;,\quad\widetilde&#123;v&#125;=\max\bigl(\bar&#123;H&#125;,T^&#123;-1&#125;\bigr),

where
τ
^
\widehat&#123;\tau^&#123;2&#125;&#125;
estimates
τ
=
Var
⁡
H
\tau^&#123;2&#125;=\Var(H_&#123;1&#125;)
, the quantity that governs the cost of estimating
v
v
, and the floor
T
−
T^&#123;-1&#125;
in
v
~
\widetilde&#123;v&#125;
keeps the radius positive even when every
H
t
H_&#123;t&#125;
vanishes.
The Higher-Order Lower Bound.
The simplest lower bound for
θ
j

l
\theta_&#123;jl&#125;
inverts a normal approximation, subtracting
z

v
/
N
z\sqrt&#123;v/N&#125;
from
θ
^
j

l
\widehat&#123;\theta&#125;_&#123;jl&#125;
with
z
=
Φ
−

−
α
z=\Phi^&#123;-1&#125;(1-\alpha_&#123;0&#125;)
, where
α
\alpha_&#123;0&#125;
is the error level allotted to a single bound. For the one-sided bounds we take
α
=
α
/
|
𝒦
|
\alpha_&#123;0&#125;=\alpha/|\mathcal&#123;K&#125;|
, so that Bonferroni’s inequality reduces (1) to the coverage of a single bound. In our setting, three challenges stand between this bound and a negligible coverage error
ℙ
⁡
L
j

l
≤
θ
j

l
−
−
α
\mathbb&#123;P&#125;(L_&#123;jl&#125;\leq\theta_&#123;jl&#125;)-(1-\alpha_&#123;0&#125;)
. (1) Skewness: the standardized sum departs from normality by an amount of order
N
v
−
/
(Nv)^&#123;-1/2&#125;
governed by
κ
\kappa
(Lemma B.1). (2) Estimated variance: replacing
v
v
by
v
~
\widetilde&#123;v&#125;
in (7) costs coverage of order
T

v
−
(Tv)^&#123;-1&#125;
governed by
τ
\tau^&#123;2&#125;
(Proposition B.4). (3) Lattice:
S
S
is integer valued, and its atoms of order
N
v
−
/
(Nv)^&#123;-1/2&#125;
limit the accuracy of any continuous approximation.
To address all three, we first smooth
S
S
with an independent
J
∼
Unif
[
−
/
/
]
J\sim\mathrm&#123;Unif&#125;[-1/2,1/2]
, which removes the leading lattice effect and perturbs the point estimate
S
/
N
S/N
by at most
/

N
1/(2N)
. We then replace
v
v
by
v
~
\widetilde&#123;v&#125;
and
z
z
by a critical value
c
c
that cancels the remaining two errors, giving the Edgeworth-corrected bound

L
j

l
=
S
+
J
N
−
c

v
~
N
L_&#123;jl&#125;=\frac&#123;S+J&#125;&#123;N&#125;-c\sqrt&#123;\frac&#123;\widetilde&#123;v&#125;&#125;&#123;N&#125;&#125;.

We set
c
c
with
G
¯
\bar&#123;G&#125;
and
τ
^
\widehat&#123;\tau^&#123;2&#125;&#125;
replacing the unknown
κ
\kappa
and
τ
\tau^&#123;2&#125;
:

c
=
z
−
G
¯

−
z

N

v
~
/
+
z
⁡
+
z

T

τ
^
v
~
c=z-\frac&#123;\bar&#123;G&#125;\,(1-z^&#123;2&#125;)&#125;&#123;6\sqrt&#123;N&#125;\,\widetilde&#123;v&#125;^&#123;3/2&#125;&#125;+\frac&#123;z(1+z^&#123;2&#125;)&#125;&#123;8T&#125;\frac&#123;\widehat&#123;\tau^&#123;2&#125;&#125;&#125;&#123;\widetilde&#123;v&#125;^&#123;2&#125;&#125;.

The second term is the Cornish–Fisher inversion of the Edgeworth expansion in Lemma B.1, which is what the bound is named for. The third term accounts for uncertainty in estimating
v
v
through a leading-order Student-
t
t
adjustment with Satterthwaite degrees of freedom

T

v
~
/
τ
^
2T\widetilde&#123;v&#125;^&#123;2&#125;/\widehat&#123;\tau^&#123;2&#125;&#125;
(Satterthwaite, 1946; Fisher and Cornish, 1960). This adjustment is nonnegative and increases with the estimated relative variance
τ
^
/
v
~
\widehat&#123;\tau^&#123;2&#125;&#125;/\widetilde&#123;v&#125;^&#123;2&#125;
for fixed
T
T
and
z
z
. Together the two corrections square both exponents, lowering the coverage error to order
N

v
−
+
T

v
−
(Nv)^&#123;-1&#125;+(Tv)^&#123;-2&#125;
(Theorem 4.1). Computing
L
j

l
L_&#123;jl&#125;
needs only the sums in (5)–(7), and no evaluations beyond the single run and the
r

T
rT
per model.
Simultaneous Two-Sided Intervals.
Two-sided intervals follow from the one-sided construction applied twice. Since
θ
l

j
=
−
θ
j

l
\theta_&#123;lj&#125;=-\theta_&#123;jl&#125;
, a lower bound
L
l

j
L_&#123;lj&#125;
for the reversed gain yields the upper bound
−
L
l

j
-L_&#123;lj&#125;
for
θ
j

l
\theta_&#123;jl&#125;
. We compute
L
l

j
L_&#123;lj&#125;
by reversing the paired differences and replacing
J
J
with
−
J
-J
, and report
[
L
j

l
−
L
l

j
]
[L_&#123;jl&#125;,-L_&#123;lj&#125;]
for each
j
l
∈
𝒦
(j,l)\in\mathcal&#123;K&#125;
. Reversal flips the signs of
S
S
and
G
¯
\bar&#123;G&#125;
but leaves
v
~
\widetilde&#123;v&#125;
and
τ
^
\widehat&#123;\tau^&#123;2&#125;&#125;
unchanged. The skewness correction shifts the interval midpoint to
S
+
J
N
+
G
¯

−
z

N

v
~
\frac&#123;S+J&#125;&#123;N&#125;+\frac&#123;\bar&#123;G&#125;(1-z^&#123;2&#125;)&#125;&#123;6N\widetilde&#123;v&#125;&#125;,
while the variance-estimation correction determines the excess width over the normal interval. The resulting width is

z
+
z
⁡
+
z

T

τ
^
v
~

v
~
N
>
\Bigl(2z+\frac&#123;z(1+z^&#123;2&#125;)&#125;&#123;4T&#125;\frac&#123;\widehat&#123;\tau^&#123;2&#125;&#125;&#125;&#123;\widetilde&#123;v&#125;^&#123;2&#125;&#125;\Bigr)\sqrt&#123;\frac&#123;\widetilde&#123;v&#125;&#125;&#123;N&#125;&#125;>0,

so the interval never inverts. Both directed bounds use
α
=
α
/

|
𝒦
|
\alpha_&#123;0&#125;=\alpha/(2|\mathcal&#123;K&#125;|)
, so that (3) again reduces to the coverage of a single bound. The follow-up re-evaluates every model, so every pair in
𝒦
\mathcal&#123;K&#125;
draws its
H
t
H_&#123;t&#125;
and
G
t
G_&#123;t&#125;
from the same outcomes and the extra cost stays at
r

T
rT
per model however large
𝒦
\mathcal&#123;K&#125;
is. Sharing makes the bounds dependent across pairs, which Bonferroni’s inequality tolerates, so it costs nothing in coverage. The one-sided and two-sided HOCI procedures are summarized in Algorithms 1 and 2, respectively.
4 Theoretical Analysis
We analyze HOCI’s coverage, establish the minimax rate for estimating the oracle radius, and characterize its asymptotic efficiency relative to pooled-count bounds. All results are stated under the setup of Section C.4.
4.1 Coverage Guarantee
Two errors stand between HOCI and exact coverage, and the independence of the two stages lets us bound them separately. The first is the normal approximation to the single run:
S
S
is a sum of
N
N
independent outcomes with total variance
N

v
j

l
Nv_&#123;jl&#125;
and third cumulant
N

κ
j

l
N\kappa_&#123;jl&#125;
, and the approximation improves as
N

v
j

l
Nv_&#123;jl&#125;
grows. The second is the follow-up estimate of
v
j

l
v_&#123;jl&#125;
and
κ
j

l
\kappa_&#123;jl&#125;
. Its precision is governed by
T

v
j

l
Tv_&#123;jl&#125;
: repeats disagree with probability of order
v
j

l
v_&#123;jl&#125;
, so only about
T

v
j

l
Tv_&#123;jl&#125;
of the
T
T
draws are informative. Theorem 4.1 bounds the simultaneous coverage deficiency by a term of order
N

v
j

l
−
(Nv_&#123;jl&#125;)^&#123;-1&#125;
for the first error and
T

v
j

l
−
(Tv_&#123;jl&#125;)^&#123;-2&#125;
for the second.
Theorem 4.1.
Compute the bounds with
α
=
α
/
|
𝒦
|
\alpha_&#123;0&#125;=\alpha/|\mathcal&#123;K&#125;|
. Then, uniformly over benchmarks with
v
j

l
>
v_&#123;jl&#125;>0
for every
j
l
∈
𝒦
(j,l)\in\mathcal&#123;K&#125;

ℙ
⁡
L
j

l
≤
θ
j

l

for all

j
l
∈
𝒦
≥
−
α
−
Δ
⁡
α
/
|
𝒦
|
\mathbb&#123;P&#125;\bigl(L_&#123;jl&#125;\leq\theta_&#123;jl&#125;\ \text&#123;for all &#125;(j,l)\in\mathcal&#123;K&#125;\bigr)\geq 1-\alpha-\Delta\bigl(\alpha/|\mathcal&#123;K&#125;|\bigr),

where, for each fixed
α
∈
/
\alpha_&#123;0&#125;\in(0,1/2)

Δ
⁡
α
=
C
α
r

∑
j
l
∈
𝒦
&#123;
N

v
j

l
−
+
T

v
j

l
−
&#125;
\Delta(\alpha_&#123;0&#125;)=C_&#123;\alpha_&#123;0&#125;,r&#125;\sum_&#123;(j,l)\in\mathcal&#123;K&#125;&#125;\bigl\&#123;(Nv_&#123;jl&#125;)^&#123;-1&#125;+(Tv_&#123;jl&#125;)^&#123;-2&#125;\bigr\&#125;,

with
C
α
r
<
∞
C_&#123;\alpha_&#123;0&#125;,r&#125;<\infty
depending only on
α
\alpha_&#123;0&#125;
and
r
r
Corollary 4.2.
Suppose
v
j

l
>
v_&#123;jl&#125;>0
for every
j
l
∈
𝒦
(j,l)\in\mathcal&#123;K&#125;
. Compute
L
j

l
L_&#123;jl&#125;
and
L
l

j
L_&#123;lj&#125;
with
α
=
α
/

|
𝒦
|
\alpha_&#123;0&#125;=\alpha/(2|\mathcal&#123;K&#125;|)
and report
[
L
j

l
−
L
l

j
]
[L_&#123;jl&#125;,-L_&#123;lj&#125;]
for each
j
l
∈
𝒦
(j,l)\in\mathcal&#123;K&#125;
. Then
ℙ
⁡
L
j

l
≤
θ
j

l
≤
−
L
l

j

for all

j
l
∈
𝒦
≥
−
α
−

Δ

α
/

|
𝒦
|
\mathbb&#123;P&#125;\bigl(L_&#123;jl&#125;\leq\theta_&#123;jl&#125;\leq-L_&#123;lj&#125;\ \text&#123;for all &#125;(j,l)\in\mathcal&#123;K&#125;\bigr)\geq 1-\alpha-2\Delta\bigl(\alpha/(2|\mathcal&#123;K&#125;|)\bigr).
For a single direction, Lemma B.3 bounds the absolute coverage error. For simultaneous inference, the union bound controls the coverage deficiency. The next remark characterizes how the follow-up budget affects this bound.
Remark 4.3.
For fixed
α
\alpha
r
r
, and
𝒦
\mathcal&#123;K&#125;
, let
v
min
=
min
j
l
∈
𝒦
⁡
v
j

l
v_&#123;\min&#125;=\min_&#123;(j,l)\in\mathcal&#123;K&#125;&#125;v_&#123;jl&#125;
and suppose
N

v
min
→
∞
Nv_&#123;\min&#125;\to\infty
. If
T

v
min
/
N

v
min
/
→
∞
Tv_&#123;\min&#125;/(Nv_&#123;\min&#125;)^&#123;1/4&#125;\to\infty
, then
Δ
=
o
N
v
min
−
/
\Delta=o((Nv_&#123;\min&#125;)^&#123;-1/2&#125;)
, improving upon the standard normal approximation rate. Balancing the two terms in
Δ
\Delta
gives
T
≍
N
/
v
min
T\asymp\sqrt&#123;N/v_&#123;\min&#125;&#125;
, yielding
Δ
=
O
⁡
N

v
min
−
\Delta=O((Nv_&#123;\min&#125;)^&#123;-1&#125;)
with
r

T
=
o
⁡
N
rT=o(N)
additional evaluations per model. When
v
min
v_&#123;\min&#125;
is bounded away from zero, this reduces to an
O
⁡
N
O(\sqrt&#123;N&#125;)
follow-up budget and an
O
⁡
N
−
O(N^&#123;-1&#125;)
coverage deficiency.
4.2 Efficiency Guarantee
A valid bound is useful only if it is narrow, so we turn to the shortfall (2) and compare methods at a matched budget of
r

T
rT
extra evaluations per model. Since (2) averages
θ
j

l
−
𝔼

L
j

l
\theta_&#123;jl&#125;-\mathbb&#123;E&#125;L_&#123;jl&#125;
over
𝒦
\mathcal&#123;K&#125;
, we fix a pair
j
l
∈
𝒦
(j,l)\in\mathcal&#123;K&#125;
and drop its subscripts. The next result shows that
θ
−
𝔼

L
\theta-\mathbb&#123;E&#125;L
matches the oracle margin
R
∗
=
z

v
/
N
R_&#123;*&#125;=z\sqrt&#123;v/N&#125;
up to a vanishing relative error, and that the radius
R
^
HOCI
=
c

v
~
/
N
\widehat&#123;R&#125;_&#123;\mathrm&#123;HOCI&#125;&#125;=c\sqrt&#123;\widetilde&#123;v&#125;/N&#125;
subtracted in (8) estimates
R
∗
R_&#123;*&#125;
with the same precision. We then establish the minimax rate for estimating
R
∗
R_&#123;*&#125;
even under adaptive allocation and characterize HOCI’s asymptotic efficiency relative to pooled-count bounds.
Proposition 4.4.
Let
T

v
≥
Tv\geq 1
. Then

θ
−
𝔼
L
=
z
v
N
&#123;
+
O
α
r
N
v
−
/
+
T
v
−
/
&#125;
\theta-\mathbb&#123;E&#125;L=z\sqrt&#123;\frac&#123;v&#125;&#123;N&#125;&#125;\,\Bigl\&#123;1+O_&#123;\alpha_&#123;0&#125;,r&#125;\bigl((Nv)^&#123;-1/2&#125;+(Tv)^&#123;-1/2&#125;\bigr)\Bigr\&#125;,

and

𝔼
|
R
^
HOCI
R
∗
−
|
=
O
α
r
N
v
−
/
+
T
v
−
/
\mathbb&#123;E&#125;\left|\frac&#123;\widehat&#123;R&#125;_&#123;\mathrm&#123;HOCI&#125;&#125;&#125;&#123;R_&#123;*&#125;&#125;-1\right|=O_&#123;\alpha_&#123;0&#125;,r&#125;\bigl((Nv)^&#123;-1/2&#125;+(Tv)^&#123;-1/2&#125;\bigr).

The follow-up budget
T
T
affects only the remainder, leaving the leading-order shortfall unchanged. We next show that the
T
v
−
/
(Tv)^&#123;-1/2&#125;
term reflects the minimax rate of relative radius estimation when
T

v
≥
Tv\geq 1
. To state this, we allow any procedure that spends the extra budget adaptively. After the single run, it may choose which of
f
j
f_&#123;j&#125;
and
f
l
f_&#123;l&#125;
to evaluate next and on which problem, using all outcomes observed so far and its own randomization, and it may decide when to stop. For
<
u
≤
/
0<u\leq 1/16
, let
ℬ
N

u
\mathcal&#123;B&#125;_&#123;N&#125;(u)
be the set of benchmarks with
u
/
≤
v
≤

u
u/2\leq v\leq 2u
Theorem 4.5.
Suppose every evaluation of
f
j
f_&#123;j&#125;
on problem
i
i
is an independent
Bernoulli
⁡
b
j

i
\operatorname&#123;Bernoulli&#125;(b_&#123;ji&#125;)
draw. Among all procedures that make at most
m
m
extra evaluations in expectation, counted over both models and uniformly over
ℬ
N

u
\mathcal&#123;B&#125;_&#123;N&#125;(u)

inf
R
^
sup
ℬ
N

u
𝔼
|
R
^
R
∗
−
|
≍
min
&#123;
m
u
−
/
&#125;
\inf_&#123;\widehat&#123;R&#125;&#125;\ \sup_&#123;\mathcal&#123;B&#125;_&#123;N&#125;(u)&#125;\mathbb&#123;E&#125;\left|\frac&#123;\widehat&#123;R&#125;&#125;&#123;R_&#123;*&#125;&#125;-1\right|\asymp\min\bigl\&#123;1,(mu)^&#123;-1/2&#125;\bigr\&#125;,

where the infimum is over the allocation rule, the stopping rule, and the estimator
R
^
\widehat&#123;R&#125;
, the implied constants are absolute, and the right-hand side is read as one at
m
=
m=0
. The same minimax rate holds for estimating
v
v
under relative absolute loss.
By Proposition 4.4, HOCI attains this minimax rate with
m
=

r

T
m=2rT
when
T
≤
N
T\leq N
and
T

u
≥
Tu\geq 2
, up to constants depending on
α
\alpha_&#123;0&#125;
and
r
r
. Adaptive allocation therefore cannot improve the worst-case rate of relative radius estimation. The smallest coverage error attainable at a given budget remains open.
The follow-up must also justify its budget against the obvious alternative: spending the same budget on ordinary evaluations and reading the gain off their pooled count. Give each model
n
=
N
+
r

T
n=N+rT
evaluations and let
X
X
count the correct answers of
f
j
f_&#123;j&#125;
together with the incorrect answers of
f
l
f_&#123;l&#125;
, so that
X
/
n
−
X/n-1
is unbiased for
θ
\theta
. Then
X
X
is a sum of

n
2n
independent Bernoulli outcomes with average success probability
q
=
+
θ
/
q=(1+\theta)/2
, and the comparator is
L
pool
=

ℓ

n
α

X
−
L_&#123;\mathrm&#123;pool&#125;&#125;=2\ell_&#123;2n,\alpha_&#123;0&#125;&#125;(X)-1
, with
ℓ

n
α
\ell_&#123;2n,\alpha_&#123;0&#125;&#125;
the optimal monotone lower endpoint of Mattner and Tasto (2014). Theorem 4.6 shows that the asymptotic shortfall ratio is
v
/

q

−
q
\sqrt&#123;v/(2q(1-q))&#125;
and that
L
pool
L_&#123;\mathrm&#123;pool&#125;&#125;
is first-order optimal among uniformly valid deterministic nondecreasing lower bounds based on
X
X
alone.
Theorem 4.6.
Let
α
<
/
\alpha_&#123;0&#125;<1/4
T
=
o
⁡
N
T=o(N)
N

v
→
∞
Nv\to\infty
T

v
→
∞
Tv\to\infty
, and
ϵ
≤
q
≤
−
ϵ
\epsilon\leq q\leq 1-\epsilon
for a fixed
ϵ
>
\epsilon>0
. Then, at the matched budget,

θ
−
𝔼

L
θ
−
𝔼

L
pool
=
+
o
⁡

v

q

−
q
\frac&#123;\theta-\mathbb&#123;E&#125;L&#125;&#123;\theta-\mathbb&#123;E&#125;L_&#123;\mathrm&#123;pool&#125;&#125;&#125;=(1+o(1))\sqrt&#123;\frac&#123;v&#125;&#123;2q(1-q)&#125;&#125;.

Moreover every deterministic nondecreasing lower endpoint based on
X
X
alone whose coverage is at least
−
α
1-\alpha_&#123;0&#125;
uniformly over benchmarks has expected shortfall at least
+
o
⁡

z

q

−
q
/
N
(1+o(1))\,z\sqrt&#123;2q(1-q)/N&#125;
. In particular, whenever
v
→
v\to 0
the shortfall of any such endpoint is of strictly larger order than that of
L
L
Corollary 4.7.
Let the conditions of Theorem 4.6 hold for both directions of the pair, with all bounds computed at
α
=
α
/

|
𝒦
|
\alpha_&#123;0&#125;=\alpha/(2|\mathcal&#123;K&#125;|)
, and report
[
L
j

l
−
L
l

j
]
[L_&#123;jl&#125;,-L_&#123;lj&#125;]
and
[
L
pool
j

l
−
L
pool
l

j
]
[L_&#123;\mathrm&#123;pool&#125;,jl&#125;,-L_&#123;\mathrm&#123;pool&#125;,lj&#125;]
. Then

𝔼
⁡
−
L
l

j
−
L
j

l
𝔼
⁡
−
L
pool
l

j
−
L
pool
j

l
=
+
o
⁡

v

q

−
q
\frac&#123;\mathbb&#123;E&#125;\bigl(-L_&#123;lj&#125;-L_&#123;jl&#125;\bigr)&#125;&#123;\mathbb&#123;E&#125;\bigl(-L_&#123;\mathrm&#123;pool&#125;,lj&#125;-L_&#123;\mathrm&#123;pool&#125;,jl&#125;\bigr)&#125;=(1+o(1))\sqrt&#123;\frac&#123;v&#125;&#123;2q(1-q)&#125;&#125;.

Both comparisons turn on the factor

q

−
q
2q(1-q)
. The next remark says where it comes from and when it leaves the most room for
L
L
Remark 4.8.
The factor

q

−
q
2q(1-q)
is the variance of the homogeneous submodel
b
j

i
=
q
b_&#123;ji&#125;=q
b
l

i
=
−
q
b_&#123;li&#125;=1-q
, on which every bound based on
X
X
must also be valid. At interior
q
q
it therefore stays bounded away from zero however small
v
v
becomes. The advantage of
L
L
is thus largest when both models are nearly deterministic on most problems.
The comparison is not one-sided: the pooled-count bound is valid in finite samples, while HOCI attains the nominal level only as
N

v
Nv
and
T

v
Tv
grow.
5 Experiments
In this section, we evaluate HOCI on synthetic datasets and on three real-world applications: model quantization, training, and leaderboard comparison.
5.1 Synthetic Studies
Data-Generating Process.
We fix a benchmark of
N
=
N=5000
problems, each carrying a difficulty level
lev
⁡
i
\mathrm&#123;lev&#125;(i)
, and
M
M
models. Each evaluation is scored as correct or incorrect, with the weakest and strongest models succeeding at level
g
g
with probabilities
b
¯
g
\underline&#123;b&#125;_&#123;g&#125;
and
b
¯
g
\overline&#123;b&#125;_&#123;g&#125;
. The
M
M
models are spread evenly between them:
b
j

i
=
b
¯
lev
⁡
i
+
j
−
M
−

b
¯
lev
⁡
i
−
b
¯
lev
⁡
i
b_&#123;ji&#125;=\underline&#123;b&#125;_&#123;\mathrm&#123;lev&#125;(i)&#125;+\frac&#123;j-1&#125;&#123;M-1&#125;\bigl(\overline&#123;b&#125;_&#123;\mathrm&#123;lev&#125;(i)&#125;-\underline&#123;b&#125;_&#123;\mathrm&#123;lev&#125;(i)&#125;\bigr).
Table 5 gives
b
¯
g
\underline&#123;b&#125;_&#123;g&#125;
and
b
¯
g
\overline&#123;b&#125;_&#123;g&#125;
at each difficulty level for four settings: homogeneous (Setting 1), dense heterogeneous (Setting 2), rare-pass (Setting 3), and nearly deterministic (Setting 4). Evaluation outcomes are independent
Bernoulli
⁡
b
j

i
\operatorname&#123;Bernoulli&#125;(b_&#123;ji&#125;)
draws, so the true gains
θ
j

l
=
N
−

∑
i
=
N
b
j

i
−
b
l

i
∈
[
−
]
\theta_&#123;jl&#125;=N^&#123;-1&#125;\sum_&#123;i=1&#125;^&#123;N&#125;(b_&#123;ji&#125;-b_&#123;li&#125;)\in[-1,1]
are known. Each method uses

N
1.043N
evaluations per model, which our bound splits into a full run
N
N
and three evaluations on each of
T
=
⌈
N
⌉
=
T=\lceil\sqrt&#123;N&#125;\rceil=71
randomly drawn problems. Each setting is independently simulated
times.
Baselines.
To the best of our knowledge, no existing method exploits within-problem variability to bound the paired gain, so no direct baseline exists. To establish a comparison, we construct three finite-sample baselines from existing tools and run them at the same budget. Pooled and Armwise apply the optimal monotone lower confidence bound (Mattner and Tasto, 2014; Bancal and Sekatski, 2022) to the pooled count and to each model separately. VarAdapt combines a Clopper–Pearson interval for the within-problem variance with a Bennett or Berry–Esseen cutoff. Each is applied to every pair with the same Bonferroni adjustment, and Section C.2 gives the details.
HOCI attains nominal coverage with the smallest shortfall.
Table 1 reports the coverage and shortfall of the lower bounds
L
L
for two models in the four settings. Only HOCI tracks the nominal level. The baselines over-cover, reaching
100.00\%
. Our bound has the smallest shortfall in every setting, reducing that of the best baseline by
35.4\%
19.7\%
34.9\%
, and
68.0\%
in Settings 1–4. Against the pooled-count bound, the comparator of Theorem 4.6, the reductions are
36.3\%
19.7\%
66.7\%
, and
80.2\%
. These track the predicted
−
v
/

q

−
q
1-\sqrt&#123;v/(2q(1-q))&#125;
of
37.6\%
21.7\%
68.7\%
, and
84.7\%
, and follow the same order: the advantage grows as
v
v
shrinks relative to the binomial variance

q

−
q
2q(1-q)
that count-based bounds must assume. At the same evaluation budget, HOCI is the only method with a positive mean lower bound in Setting 4, where the true gain is
percentage points. Its
T

v
=
Tv=0.83
also falls outside the regime of Proposition 4.4, where the floor in
v
~
\widetilde&#123;v&#125;
widens the bound and leaves HOCI conservative at
98.01\%
. Table 8 shows that the same pattern holds for two-sided confidence intervals.
Table 1: Observed coverage and shortfall of nominal
95\%
lower confidence bounds for two models in the four settings. Coverage is in percent and should be close to
95\%
rather than large. Shortfall
θ
−
𝔼

L
\theta-\mathbb&#123;E&#125;L
of the lower bound
L
L
and the true gain
θ
\theta
are in units of
−
10^&#123;-2&#125;
. Results are means over
10&#123;,&#125;000
resampled replications with Monte Carlo standard errors as subscripts. Bold and underlined values mark the smallest and second smallest shortfalls.

Coverage (
95\%
Shortfall
↓
\downarrow

Setting
Pooled
Armwise
VarAdapt
HOCI
Pooled
Armwise
VarAdapt
HOCI
True
θ
\theta
99.68_&#123;0.06&#125;
99.66_&#123;0.06&#125;
99.38_&#123;0.08&#125;
94.91_&#123;0.22&#125;
1.60_&#123;0.01&#125;
¯
\underline&#123;1.58&#125;_&#123;0.01&#125;
1.59_&#123;0.01&#125;
\mathbf&#123;1.02&#125;_&#123;0.01&#125;
98.06_&#123;0.14&#125;
99.83_&#123;0.04&#125;
98.99_&#123;0.10&#125;
95.04_&#123;0.22&#125;
¯
\underline&#123;1.52&#125;_&#123;0.01&#125;
2.14_&#123;0.01&#125;
1.75_&#123;0.01&#125;
\mathbf&#123;1.22&#125;_&#123;0.01&#125;
100.00_&#123;0.00&#125;
99.79_&#123;0.05&#125;
99.98_&#123;0.01&#125;
95.15_&#123;0.21&#125;
1.62_&#123;0.00&#125;
¯
\underline&#123;0.83&#125;_&#123;0.00&#125;
1.30_&#123;0.00&#125;
\mathbf&#123;0.54&#125;_&#123;0.00&#125;
100.00_&#123;0.00&#125;
100.00_&#123;0.00&#125;
100.00_&#123;0.00&#125;
98.01_&#123;0.14&#125;
1.62_&#123;0.00&#125;
2.73_&#123;0.00&#125;
¯
\underline&#123;1.00&#125;_&#123;0.00&#125;
\mathbf&#123;0.32&#125;_&#123;0.00&#125;

(a) Follow-up size
T
T
(b) Evaluations per problem
r
r
(c) Number of models
M
M
(d) Benchmark size
N
N
Figure 1: Ablations on Setting 1: (a) follow-up size
T
T
, (b) evaluations per problem
r
r
, (c) number of models
M
M
, and (d) benchmark size
N
N
. Each panel shows coverage above shortfall, for one-sided bounds at the nominal
95\%
level. Panels (a), (b) and (d) compare two models; (c) reports simultaneous bounds over all
M
\binom&#123;M&#125;&#123;2&#125;
pairs.
Ablation Studies.
We conduct a series of ablation studies under diverse experimental conditions. First, Figure 1 (a) reports the coverage and shortfall as the follow-up size varies over
T
/
N
∈
&#123;
&#125;
T/\sqrt&#123;N&#125;\in\&#123;0.5,1,2,3\&#125;
, an extra budget of

N
0.02N
to

N
0.13N
evaluations per model. Our shortfall is the smallest at every budget and barely moves across the range: the follow-up calibrates the bound rather than narrowing it (Proposition 4.4). Second, we vary the evaluations per follow-up problem over
r
∈
&#123;
&#125;
r\in\&#123;3,5,7,9\&#125;
, raising the budget from

N
1.043N
to

N
1.128N
. Figure 1 (b) shows the shortfall is flat in
r
r
, so we keep the smallest value that (6) admits. Third, we vary the number of models over
M
∈
&#123;
&#125;
M\in\&#123;2,5,10,15\&#125;
, growing
|
𝒦
|
|\mathcal&#123;K&#125;|
from
to
. Figure 1 (c) shows the coverage at or above the nominal level throughout, with our bound the narrowest at every
M
M
. Finally, we vary the benchmark size over
N
∈
&#123;
&#125;
N\in\&#123;500,1000,5000,10000\&#125;
with
T
=
⌈
N
⌉
T=\lceil\sqrt&#123;N&#125;\rceil
. Figure 1 (d) shows the shortfall decaying at the
N

−
/
N^&#123;-1/2&#125;
rate of Proposition 4.4, with coverage at the nominal level. Overall, we recommend using
T
=
⌈
N
⌉
T=\lceil\sqrt&#123;N&#125;\rceil
with
r
=
r=3
as the default configuration in practice.
Higher-order Corrections and Convergence Rates.
Lemma B.3 identifies two distinct sources of first-order coverage error: skewness and variance-estimation uncertainty. When
T
≍
N
T\asymp\sqrt&#123;N&#125;
and
v
v
is bounded away from zero, both generally contribute errors of order
N

−
/
N^&#123;-1/2&#125;
, whereas correcting both reduces the error to
O
⁡
N
−
O(N^&#123;-1&#125;)
. To verify this prediction, we compare four variants under the same evaluation design across seven synthetic settings: the uncorrected Gaussian bound (Naive), each correction alone (+Skew and +Var), and both together (HOCI). Figure 5 shows that the variance-estimation correction increases coverage, while the skewness correction can shift it in either direction. For example, in the near-ceiling setting (Figure 5(f)), the two corrections shift coverage by
−
and
+
+0.99
percentage points, respectively, for skewness and variance estimation at
T
=
⌈
N
⌉
T=\lceil\sqrt&#123;N&#125;\rceil
, jointly bringing coverage close to the nominal level. We further examine the absolute one-sided coverage error as
N
N
increases with
T
=
⌈
N
⌉
T=\lceil\sqrt&#123;N&#125;\rceil
and
r
=
r=3
. Figure 6 shows that neither correction alone consistently achieves second-order accuracy across settings, whereas HOCI exhibits an empirical convergence rate close to
N
−
N^&#123;-1&#125;
, confirming the complementary roles of the two corrections.
5.2 Real Data Application
We evaluate HOCI in three practical scenarios: model quantization, model training, and leaderboard comparisons, with
T
=
⌈
N
⌉
T=\lceil\sqrt&#123;N&#125;\rceil
and
r
=
r=3
by default. Since the true gains are unknown, we assess coverage over
10&#123;,&#125;000
Monte Carlo replications using problem-level success probabilities estimated from 10 of the 14 runs per model, with the remaining four held out for the reported intervals (Appendix C.4).
Application to LLM Quantization.
Post-training quantization maps pretrained weights to low-bit formats without retraining, making LLMs cheaper to deploy at a possible loss of accuracy (Cha et al., 2026; Gim et al., 2026). Deployment requires only ruling out a large loss, so a one-sided upper bound on it suffices. Formally, with
f
j
f_&#123;j&#125;
the quantized model and
f
l
f_&#123;l&#125;
its full-precision counterpart, we seek the coverage guarantee (1) for
𝒦
=
&#123;
j
l
&#125;
\mathcal&#123;K&#125;=\&#123;(j,l)\&#125;
, so that
−
L
j

l
-L_&#123;jl&#125;
bounds the accuracy loss
θ
l

j
\theta_&#123;lj&#125;
from above. We evaluate Qwen3.5-9B (Qwen Team, 2026) and its W4A16 quantized version (RedHatAI, 2026) on three tasks: topic classification on AGNews (Zhang et al., 2015), knowledge reasoning on MMLU-Pro (Wang et al., 2024a), and mathematical reasoning on GSM8K (Cobbe et al., 2021).
Table 2 presents the coverage and shortfall of the upper bounds on the accuracy loss of W4A16 quantization on the three benchmarks. Our bound has the smallest mean shortfall on all three benchmarks, with observed coverage of the gain under the fitted profiles ranging from
94.89\%
to
95.40\%
. For example, for AGNews (
N
=
N=7&#123;,&#125;600
), we set
T
=
⌈
N
⌉
=
T=\lceil\sqrt&#123;N&#125;\rceil=88
and
r
=
r=3
. HOCI uses one full run plus
follow-up evaluations per model, about
65.5\%
fewer evaluations than the
full runs used to compute the seed-to-seed standard deviations in Table 9. At the same evaluation budget, HOCI achieves a mean shortfall of
percentage points, compared with
for the best baseline. On MMLU-Pro and GSM8K, the corresponding shortfalls are
and
percentage points for our bound, compared with
and
for the best baselines.
Table 2: Observed coverage and shortfall of nominal
95\%
one-sided upper bounds on the accuracy loss of W4A16 quantization for Qwen3.5-9B. Coverage is in percent and should be close to
95\%
rather than large. The expected shortfall
𝔼

U
−
θ
l

j
\mathbb&#123;E&#125;U-\theta_&#123;lj&#125;
, where
U
U
denotes the upper bound, and the true loss
θ
l

j
\theta_&#123;lj&#125;
are in units of
−
10^&#123;-2&#125;
. Results are means over
10&#123;,&#125;000
resampled replications with Monte Carlo standard errors as subscripts. Bold and underlined values mark the smallest and second smallest shortfalls.

Coverage (
95\%
Shortfall
↓
\downarrow

Benchmark
Pooled
Armwise
VarAdapt
HOCI
Pooled
Armwise
VarAdapt
HOCI
True
θ
\theta
AGNews
100.00_&#123;0.00&#125;
100.00_&#123;0.00&#125;
99.90_&#123;0.03&#125;
95.40_&#123;0.21&#125;
¯
\underline&#123;1.17&#125;_&#123;0.01&#125;
1.25_&#123;0.01&#125;
1.53_&#123;0.01&#125;
\mathbf&#123;0.80&#125;_&#123;0.01&#125;
MMLU-Pro
98.40_&#123;0.13&#125;
100.00_&#123;0.00&#125;
97.00_&#123;0.16&#125;
95.40_&#123;0.21&#125;
0.93_&#123;0.01&#125;
1.50_&#123;0.01&#125;
¯
\underline&#123;0.83&#125;_&#123;0.01&#125;
\mathbf&#123;0.67&#125;_&#123;0.01&#125;
GSM8K
99.86_&#123;0.04&#125;
99.99_&#123;0.01&#125;
99.97_&#123;0.02&#125;
94.89_&#123;0.22&#125;
¯
\underline&#123;3.12&#125;_&#123;0.01&#125;
3.89_&#123;0.01&#125;
3.80_&#123;0.01&#125;
\mathbf&#123;1.73&#125;_&#123;0.01&#125;
Application to LLM Training.
Post-training improves an LLM on downstream tasks in stages, and each stage has to earn its place in the pipeline. For example, GrepSeek (Salemi et al., 2026) post-trains Qwen3.5-9B (Qwen Team, 2026) into a search agent, first by supervised fine-tuning (SFT) and then by group relative policy optimization (GRPO). The natural comparison set is therefore
𝒦
=
&#123;
SFT
Base
GRPO
SFT
&#125;
\mathcal&#123;K&#125;=\&#123;(\mathrm&#123;SFT&#125;,\mathrm&#123;Base&#125;),(\mathrm&#123;GRPO&#125;,\mathrm&#123;SFT&#125;)\&#125;
, and (1) certifies both stages simultaneously at level
α
\alpha
. We evaluate the three checkpoints on the multi-hop benchmark MuSiQue (Trivedi et al., 2022) and the single-hop benchmark TriviaQA (Joshi et al., 2017), and score answers by exact match (EM).
Table 10 summarizes the exact-match accuracy of the three GrepSeek checkpoints on MuSiQue and TriviaQA. Tables 3 and 12 report the coverage and shortfall of the lower bounds
L
L
for the two post-training stages on MuSiQue and TriviaQA. Our bound also attains the nominal coverage at every stage and has the smallest shortfall throughout. The results indicate that the two benchmarks differ in where the gain comes from: GRPO contributes more than twice the cold-start stage on MuSiQue, whereas the two stages contribute about equally on TriviaQA. Multi-hop questions appear to benefit most from the search policy that GRPO refines, while single-hop retrieval is largely learned during the cold start. Thus, our bound gives a finer picture of where a training pipeline earns its gains.
Table 3: Observed coverage and shortfall of nominal
97.5\%
one-sided lower bounds on the exact-match gain for the two post-training stages of GrepSeek on MuSiQue. Coverage is in percent and should be close to
=
−
α
/
|
𝒦
|
97.5\%=1-\alpha/|\mathcal&#123;K&#125;|
rather than large. Shortfall
θ
j

l
−
𝔼

L
j

l
\theta_&#123;jl&#125;-\mathbb&#123;E&#125;L_&#123;jl&#125;
and the true gain
θ
j

l
\theta_&#123;jl&#125;
are in units of
−
10^&#123;-2&#125;
. Results are means over
10&#123;,&#125;000
resampled replications with Monte Carlo standard errors as subscripts. Bold and underlined values mark the smallest and second smallest shortfalls.

Coverage (
97.5\%
Shortfall
↓
\downarrow

Stage
Pooled
Armwise
VarAdapt
HOCI
Pooled
Armwise
VarAdapt
HOCI
True
θ
\theta
Base
→
\to
SFT
100.00_&#123;0.00&#125;
100.00_&#123;0.00&#125;
99.99_&#123;0.01&#125;
97.36_&#123;0.16&#125;
2.76_&#123;0.01&#125;
2.82_&#123;0.01&#125;
¯
\underline&#123;2.60&#125;_&#123;0.01&#125;
\mathbf&#123;1.18&#125;_&#123;0.01&#125;
SFT
→
\to
GRPO
100.00_&#123;0.00&#125;
100.00_&#123;0.00&#125;
100.00_&#123;0.00&#125;
97.49_&#123;0.16&#125;
2.75_&#123;0.01&#125;
3.36_&#123;0.01&#125;
¯
\underline&#123;2.71&#125;_&#123;0.01&#125;
\mathbf&#123;1.27&#125;_&#123;0.01&#125;
Table 4: Simultaneous
95\%
confidence intervals for the row model’s gain over the column model on AGNews, in units of
−
10^&#123;-2&#125;
, from one evaluation run and a follow-up on
T
=
⌈
N
⌉
=
T=\lceil\sqrt&#123;N&#125;\rceil=88
problems.

Qwen3.5-9B
Llama-3.1-8B
MiMo-7B-RL
Gemma-4-E4B
Granite-4.2-8B
Qwen3.5-9B
—
[
−
]
[-0.32,\ 2.45]
[
]
[2.68,\ 5.49]
[
]
[6.84,9.36]
[
]
[9.56,11.96]
Llama-3.1-8B

—
[
]
[1.60,4.43]
[
]
[5.76,8.42]
[
]
[8.57,10.84]
MiMo-7B-RL

—
[
]
[2.60,5.56]
[
]
[5.50,\ 7.74]
Gemma-4-E4B

—
[
]
[1.52,\ 3.68]
Granite-4.2-8B

—
Application to LLM leaderboard.
LLM leaderboards have become the dominant means of comparing model capabilities. A rank says nothing about how much one model leads another, and both ends of the gain matter. We compare five open-weight LLMs—Gemma-4-E4B (Gemma et al., 2026), Granite-4.2-8B (Granite Team, 2026), Llama-3.1-8B (Grattafiori et al., 2024), MiMo-7B-RL (Xiaomi et al., 2025) and Qwen3.5-9B (Qwen Team, 2026)—on AGNews (Zhang et al., 2015), MMLU-Pro (Wang et al., 2024a), and GSM8K (Cobbe et al., 2021). We take
𝒦
\mathcal&#123;K&#125;
to be all
pairs and report the two-sided intervals
[
L
j

l
−
L
l

j
]
[L_&#123;jl&#125;,-L_&#123;lj&#125;]
Table 13 reports coverage and mean width for the simultaneous
95\%
intervals on the three benchmarks. HOCI has the smallest mean width on all three, with observed simultaneous coverage between
95.95\%
and
96.17\%
. On AGNews (Table 4), nine of the ten intervals exclude zero: Qwen and Llama both lead MiMo, Gemma, and Granite, which are in turn fully ordered, and only the Qwen–Llama order remains open. On MMLU-Pro (Table 14), all ten signs are certified. GSM8K (Table 15), the smallest benchmark, is the hardest to resolve. Six of its ten intervals exclude zero: Granite leads each of the other four models, and Gemma leads Llama and MiMo. The remaining four contain zero, so the order of Qwen relative to Gemma, Llama, and MiMo, and of Llama relative to MiMo, is unresolved at this budget, and the certificate yields a partial order rather than a full ranking. The standard deviations in Table 11 take
full runs per model and come with no coverage statement for the gains. Each of our certificates instead rests on a follow-up of at most
problems, that is, at most
runs per model and roughly
times fewer evaluations.
6 Conclusion
This paper proposes HOCI, an efficient method for constructing simultaneous confidence intervals for differences in expected performance between LLMs on a fixed benchmark. Our approach repeats the evaluation only on a small random subset of problems to estimate the within-problem variance and skewness. It then refines the normal approximation with higher-order corrections and applies a Bonferroni correction to construct the simultaneous confidence intervals. Under the conditions of Remark 4.3, with within-problem variances bounded away from zero, HOCI achieves an
O
⁡
N
−
O(N^&#123;-1&#125;)
simultaneous coverage deficiency with only
O
⁡
N
O(\sqrt&#123;N&#125;)
additional evaluations per model. Extensive experiments on both synthetic and real-world benchmarks demonstrate that HOCI attains coverage close to the nominal level while producing narrower intervals than existing baselines at the same evaluation budget.
Limitation.
The coverage guarantees of HOCI are conditional on the fixed benchmark and evaluation protocol and do not extend to out-of-distribution tasks.
