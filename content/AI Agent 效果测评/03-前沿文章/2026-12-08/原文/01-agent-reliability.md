# 原文存档｜Agent Evaluation Reliability: More Tasks Won't (Always) Fix An Agent Leaderboard

> 来源：arXiv:2610.00651v1（cs.AI）　｜　日期：2026-09-30
> 原文链接：https://arxiv.org/abs/2610.00651
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Agent evaluations are increasingly used to compare models, assess capabilities, and inform deployment decisions, yet observed scores can reflect not only the model but also the effects of the evaluation conditions such as the scaffolds or tasks. This makes reliability claim-dependent: an evaluation that reliably ranks deployed systems may not reliably rank underlying models or produce reliable absolute scores. We ask which conclusions current agent evaluations reliably support and what additional evaluation would actually improve them. Using Generalizability theory, we develop a Bayesian variance-decomposition framework for sparse, imbalanced agent leaderboards and apply it to 22 benchmarks from the Holistic Agent Leaderboard and Harbor Index. The framework separates signal, performance differences relevant to the intended claim, from noise, irrelevant variation that can still change scores or rankings. We find four practical results: (1) Reliability depends on the measurement goal. Fixed model–scaffold systems are ranked reliably (
E

ρ
=
E\rho^{2}=0.935
), while underlying-model reliability is substantially lower (
). (2) Scaffold choice can change evaluation conclusions. We introduce inter-scaffold reliability, measuring whether scaffolds preserve model rankings, and show that scaffold effects vary substantially across evaluations. (3) More tasks cannot resolve all uncertainty. Even infinitely many similarly constructed tasks improve model-ranking reliability of the dataset by at most
when uncertainty is dominated by limited scaffold coverage. (4) Pooling diverse benchmarks can improve cross-task rankings at lower cost. For rankings across diverse agentic tasks, pooling benchmarks raises projected reliability from
to
at the same task budget and can reduce projected cost by up to
83\%
. Evaluation design should therefore follow the intended claim: practitioners should identify what a score or ranking should mean, diagnose what limits its reliability, and spend evaluation budget on the sources of uncertainty that matter.11 1 Code and data: https://github.com/hardy-education/scaffold_eval

1 Introduction
Agentic AI systems interact with software, tools, users, and environments to accomplish multi-step goals. Agent evaluations such as SWE-bench (Jimenez et al., 2023) and
τ
\tau
-bench (Yao et al., 2024) are increasingly used to test and rank such systems in technical reports, system cards, and policy discussions (Anthropic, 2026; OpenAI, 2026). Yet, a score on such evaluations is only useful if we know what conclusions it can reliably support: Does an observed ranking reflect model performance differences that persist beyond the particular evaluation setup? Would the same score or ranking hold under a different scaffold, a different set of tasks, or a broader range of agentic settings?
These questions are particularly important for agent evaluations because performance depends on more than the underlying model. A scaffold22 2 In the current literature, the software infrastructure and post-training methods surrounding the LLM allowing it to act is synonymous with “scaffold”, “harness”, and even “agent”. manages the state, exposes tools, and translates model outputs into actions; together, the model33 3 Throughout, “model” denotes a base large language model paired with a reasoning-effort configuration; for example, gpt-5-high and gpt-5-minimal are treated as distinct, following our primary dataset. and scaffold form the system. This creates an immediate measurement choice: are we trying to evaluate the complete system as deployed, or isolate performance differences attributable to the underlying model? The answer changes what should count as signal and what should count as evaluation error.
Reliability also depends on the conclusion we want to draw. A practitioner may care whether a model ranking remains stable, whether an absolute score would remain similar, or whether performance generalizes across different agentic tasks. These are different measurement goals and need not have the same reliability. Existing agent reliability work primarily studies whether a fixed agent behaves consistently across repeated runs or prompt perturbations of the same task (Rabanser et al., 2026; Razavi et al., 2025; Yao et al., 2024). We instead ask: what claims do current agent evaluations reliably support, and what additional evaluation would make those claims more reliable?
We use Generalizability Theory (G-theory) (Cronbach et al., 1972; Brennan, 2001) to separate variation associated with models, tasks, scaffolds, benchmarks, and their interactions. To word it differently, our framework separates signal–performance differences that persist across the conditions an evaluation is meant to generalize over–from noise–variation that is irrelevant to the intended claim but can still change the resulting score or ranking; reliability increases when signal dominates this noise. G-theory lets us identify not only how reliable an evaluation is for a particular claim, but also what limits that reliability and whether adding more tasks, scaffolds, or benchmark coverage would help. We develop a Bayesian variance-decomposition approach for the sparse and imbalanced designs common in agent leaderboards and apply it to
30{,}859
rollouts from 9 benchmarks in the Holistic Agent Leaderboard (HAL) (Kapoor et al., 2025) and 13 the Harbor Index (Shi et al., 2026).
Our results yield four practical findings:
•	• Reliability depends on the measurement goal. Fixed model–scaffold systems are ranked reliably E
ρ
M

A

∈
[

E\rho_{MA}^{2}\in[0.94

]

0.99]

, while rank reliability for the models is substantially lower E

ρ
M

∈
[

]

E\rho_{M}^{2}\in[0.148,0.841]

•	• Changing the scaffold can change evaluation conclusions. We introduce inter-scaffold reliability, which measures whether different scaffolds produce similar model rankings when evaluating the same models on the same tasks. Its posterior medians range from 0.151

to 0.852

across benchmarks. We further show that scaffold choice can change which tasks a model solves even without improving its overall benchmark score.

•	• Adding more tasks does not always make an evaluation more reliable. Under the observed scaffold coverage, even infinitely many similarly constructed tasks would improve model-ranking reliability by at most approximately 0.10

•	• When the goal is to rank models across diverse agentic tasks, pooling diverse benchmarks can improve reliability at lower cost. At the same task budget, projected ranking reliability rises from approximately 0.44

within one benchmark to 0.75

across the nine-benchmark battery, while reliability-aware allocation can reduce projected evaluation cost by up to 83

83\%

The broader lesson is that more evaluation is not automatically better evaluation. Practitioners should first specify what they want an evaluation result to mean, then identify which sources of uncertainty limit that claim, and allocate evaluation effort accordingly.
2 Related Work and Background
Agent evaluation.
Agent benchmarks span software engineering (Jimenez et al., 2023), web navigation (Zhou et al., 2023; He et al., 2024), general assistance (Mialon et al., 2023), and customer service (Yao et al., 2024). Existing reliability studies primarily test whether a fixed agent behaves consistently across repeated runs, prompt perturbations, tool configurations, or environmental failures (Rabanser et al., 2026; Razavi et al., 2025; Wang et al., 2026; Kumar and Mishra, 2025). These analyses assess robustness of a particular system. We instead study the reliability of the comparative inference: whether the reported ordering of models or systems would persist under new tasks, scaffolds, or benchmarks. This distinction is consequential because a system can be repeatable within one harness while its rank is highly contingent on that harness.
Generalizability theory separates signal from conditional advantage.
Generalizability theory (G-theory) treats evaluation conditions as measurement facets and decomposes score variation into their main effects and interactions (Cronbach et al., 1972; Shavelson et al., 1989; Brennan, 2001; Cronbach and Shavelson, 2004). Related work shows that AI benchmark conclusions depend on task sampling, evaluation conditions, and the model population (Madaan et al., 2024; Hardy and Kim, 2026; Hardy et al., 2026). The crucial first choice is the object of measurement. Model–scaffold compatibility is signal when selecting a deployable system, but error when ranking models independently of scaffolding. Reliability therefore belongs to an object, a generalization universe, and an evaluation design, not to a benchmark alone.
For an object
o
o
and design
𝒟
\mathcal{D}
, the relative generalizability coefficient and its signal-to-noise ratio are

E

ρ
o

𝒟
=
σ
o
σ
o
+
σ
δ

𝒟
SNR
o
⁡
𝒟
=
σ
o
σ
δ

𝒟
=
E

ρ
o
−
E

ρ
o
E\rho_{o}^{2}(\mathcal{D})=\frac{\sigma_{o}^{2}}{\sigma_{o}^{2}+\sigma_{\delta}^{2}(\mathcal{D})},\qquad\operatorname{SNR}_{o}(\mathcal{D})=\frac{\sigma_{o}^{2}}{\sigma_{\delta}^{2}(\mathcal{D})}=\frac{E\rho_{o}^{2}}{1-E\rho_{o}^{2}}.

Here
σ
o
\sigma_{o}^{2}
is the variance of scores averaged over the specified universe, and
σ
δ
\sigma_{\delta}^{2}
contains variation that can change relative standing. Under
X
o
=
Z
o
+
δ
o
X_{o}=Z_{o}+\delta_{o}
, with uncorrelated universe score and error,
E

ρ
o
=
Corr
⁡
X
o
Z
o
E\rho_{o}^{2}=\operatorname{Corr}^{2}(X_{o},Z_{o})
Facet main effects cancel from comparisons only when objects share the same conditions and weights. A uniformly difficult task, for example, does not change relative latent scores under a common allocation. Object-by-facet interactions do: they represent advantages that depend on the chosen task, scaffold, or benchmark. G-theory uses these components in a Decision study (D-study) to project reliability before collecting more data.
3 Reliability and Generalizability for Agent Leaderboards
Agent leaderboards are often sparse, imbalanced, and partially crossed: models are evaluated through different scaffolds, task counts are unequal, and many combinations are absent. In this section, we discuss several metrics to measure reliability in agent leaderboards given these common constraints. We fit a Bayesian variance decomposition to binary task outcomes, then propagate its uncertainty into reliability, design projections, and model ranks.
3.1 Observations and Generalization Universe
Let
b
∈
ℬ
b\in\mathcal{B}
index benchmarks,
i
∈
ℐ
b
i\in\mathcal{I}_{b}
tasks nested within benchmark
b
b
m
∈
ℳ
m\in\mathcal{M}
models, and
a
∈
𝒜
a\in\mathcal{A}
agent scaffolds. The response
y
b

i

m

a
∈
{
}
y_{bima}\in\{0,1\}
indicates whether model
m
m
, operated through scaffold
a
a
, solves task
i
i
from benchmark
b
b
. Our primary object is the model
m
m
. Its universe score is the component expected to persist across new tasks, benchmarks, and scaffolds resembling those represented in the leaderboard. We also consider the model–scaffold pair
m
a
(m,a)
, the relevant object when selecting a deployable system. We treat tasks as draws from benchmark-specific construction and grading processes; benchmarks as instruments drawn from a battery of contemporary agent evaluations; scaffolds as contemporary evaluation and orchestration systems; and models as the frontier-model population represented in the data. These universes delimit the inference. In particular, generalization to new benchmark-like tasks does not establish that a benchmark represents all real-world uses.
3.2 A Latent Variance Decomposition for Binary Outcomes
We use Bayesian Bernoulli–logit mixed models:
y
b

i

m

a
∼
Bernoulli
⁡
p
b

i

m

a
y_{bima}\sim\operatorname{Bernoulli}(p_{bima})
logit
⁡
p
b

i

m

a
=
η
b

i

m

a
\operatorname{logit}(p_{bima})=\eta_{bima}
. Equivalently,
y
b

i

m

a
=
{
z
b

i

m

a
>
}
y_{bima}=\mathbb{1}\{z_{bima}>0\}
, where
z
b

i

m

a
=
η
b

i

m

a
+
ε
b

i

m

a
z_{bima}=\eta_{bima}+\varepsilon_{bima}
and
ε
b

i

m

a
∼
Logistic
⁡
\varepsilon_{bima}\sim\operatorname{Logistic}(0,1)
, giving the standard latent logistic residual variance
π
/
\pi^{2}/3
. Modeling the binary responses directly avoids Gaussian approximations that are particularly misleading under floor or ceiling effects. All random effects are mean-zero Gaussian and mutually independent; for example,
u
m
M
∼
𝒩
⁡
σ
M
u_{m}^{(M)}\sim\mathcal{N}(0,\sigma_{M}^{2})
. Variance components and reliability coefficients are defined on the common latent log-odds scale (see Appendix G.1). From an Item Response Theory (IRT) perspective, these are random-item, many-facet Rasch models (Wang and Wilson, 2005; Fox and Glas, 2001; Linacre and Wright, 2002).
3.2.1 Benchmark-level model and system reliability
For each benchmark
b
b
, we fit

η
i

m

a
b
=
β
b
+
u
i
I
+
u
m
M
+
u
a
A
+
u
i

m
I

M
+
u
i

a
I

A
+
u
m

a
M

A
\eta_{ima}^{(b)}=\beta_{0}^{(b)}+u_{i}^{(I)}+u_{m}^{(M)}+u_{a}^{(A)}+u_{im}^{(IM)}+u_{ia}^{(IA)}+u_{ma}^{(MA)}.

Variance components are benchmark-specific, with the index
b
b
suppressed for readability. The decomposition separates persistent model differences from task sensitivity, scaffold differences, and model–scaffold compatibility. Because repeated observations of the same
i
m
a
(i,m,a)
cell are rare, the task–model–scaffold interaction is not separately identifiable from latent response variation; we denote this terminal residual variance by
σ
I

M

A
e
=
π
/
\sigma_{IMA,e}^{2}=\pi^{2}/3
. For an equal-allocation design with
n
i
n_{i}
tasks and
n
a
n_{a}
scaffolds, model-ranking reliability is

E

ρ
M
⁡
b

n
i
n
a
=
σ
M
σ
M
+
σ
I

M
/
n
i
+
σ
M

A
/
n
a
+
σ
I

M

A
e
/
n
i

n
a
E\rho_{M(b)}^{2}(n_{i},n_{a})=\frac{\sigma_{M}^{2}}{\sigma_{M}^{2}+\sigma_{IM}^{2}/n_{i}+\sigma_{MA}^{2}/n_{a}+\sigma_{IMA,e}^{2}/(n_{i}n_{a})}.

Scaffold main effects do not enter the denominator because shifting every model equally does not change their ordering. In contrast, model–scaffold interactions are rank-relevant: they encode which models benefit from which scaffolds. When the object is the complete model–scaffold system,

E

ρ
M

A

b

n
i
=
σ
M
+
σ
A
+
σ
M

A
σ
M
+
σ
A
+
σ
M

A
+
σ
I

M
+
σ
I

A
+
σ
I

M

A
e
/
n
i
E\rho_{MA(b)}^{2}(n_{i})=\frac{\sigma_{M}^{2}+\sigma_{A}^{2}+\sigma_{MA}^{2}}{\sigma_{M}^{2}+\sigma_{A}^{2}+\sigma_{MA}^{2}+(\sigma_{IM}^{2}+\sigma_{IA}^{2}+\sigma_{IMA,e}^{2})/n_{i}}.

To measure whether scaffold choice preserves model ordering, we additionally define the inter-scaffold reliability for two independently sampled scaffolds evaluated on the same
n
i
n_{i}
tasks:

ρ
A

A
′
b

n
i
=
σ
M
+
σ
I

M
/
n
i
σ
M
+
σ
I

M
/
n
i
+
σ
M

A
+
σ
I

M

A
e
/
n
i
\rho_{AA^{\prime}}^{(b)}(n_{i})=\frac{\sigma_{M}^{2}+\sigma_{IM}^{2}/n_{i}}{\sigma_{M}^{2}+\sigma_{IM}^{2}/n_{i}+\sigma_{MA}^{2}+\sigma_{IMA,e}^{2}/n_{i}}.

This is analogous to inter-rater reliability, with scaffolds acting as alternative measurement procedures. A low value means that changing the scaffold can change which model appears strongest, even when each scaffold yields internally stable scores.
3.2.2 Persistent model differences across pooled benchmarks
Each benchmark contains too few scaffolds to estimate all scaffold-related components precisely in isolation. We therefore also fit a joint model across the nine-benchmark leaderboard:

η
b

i

m

a
=

\displaystyle\eta_{bima}={}
β
+
u
b
B
+
u
b

i
I
⁡
[
B
]
+
u
m
M
+
u
a
A
+
u
b

m
B

M
+
u
b

a
B

A
+
u
m

a
M

A
+
u
b

i

m
I

M

[
B
]
+
u
b

i

a
I

A

[
B
]
+
u
b

m

a
B

M

A
\displaystyle\beta_{0}+u_{b}^{(B)}+u_{bi}^{(I[B])}+u_{m}^{(M)}+u_{a}^{(A)}+u_{bm}^{(BM)}+u_{ba}^{(BA)}+u_{ma}^{(MA)}+u_{bim}^{(IM[B])}+u_{bia}^{(IA[B])}+u_{bma}^{(BMA)}.

Items are nested within benchmarks, while models and scaffolds are crossed with benchmarks wherever supported by the observed incidence graph. Shared models and scaffolds connect benchmarks and permit partial separation of their effects. Hierarchical priors can produce estimates for weakly supported contrasts, but cannot supply empirical identification between disconnected components; connectivity and estimability diagnostics are reported in Appendix E.
The leaderboard universe score for model
m
m
is
u
m
M
u_{m}^{(M)}
, the component expected to persist across sampled benchmarks, tasks, and scaffolds. Benchmark-conditioned capability
u
b

m
B

M
u_{bm}^{(BM)}
contributes to performance on benchmark
b
b
, but is not assumed to transfer to a new benchmark. For a balanced design with
n
b
n_{b}
benchmarks,
n
i
n_{i}
tasks per benchmark, and
n
a
n_{a}
scaffolds,

E

ρ
M

n
b
n
i
n
a
=
σ
M
σ
M
+
σ
B

M
/
n
b
+
σ
M

A
/
n
a
+
σ
B

M

A
/
n
b

n
a
+
σ
I

M

[
B
]
/
n
b

n
i
+
σ
B

I

M

A
e
/
n
b

n
i

n
a
E\rho_{M}^{2}(n_{b},n_{i},n_{a})=\frac{\sigma_{M}^{2}}{\sigma_{M}^{2}+\sigma_{BM}^{2}/n_{b}+\sigma_{MA}^{2}/n_{a}+\sigma_{BMA}^{2}/(n_{b}n_{a})+\sigma_{IM[B]}^{2}/(n_{b}n_{i})+\sigma_{BIMA,e}^{2}/(n_{b}n_{i}n_{a})}.

Here
σ
B

I

M

A
e
=
π
/
\sigma_{BIMA,e}^{2}=\pi^{2}/3
is terminal cell-specific variation and the logistic residual (see § D.3.1 for separated variance). Equation 7 maps each design intervention to the uncertainty it can reduce: tasks average task-indexed error, benchmarks average benchmark-conditioned differences, and scaffolds average scaffold-conditioned differences. Table 1 consolidates the estimands used in the main body.
Table 1: Reliability estimands. Each row applies
E

ρ
o
=
σ
o
/
σ
o
+
σ
δ
E\rho_{o}^{2}=\sigma_{o}^{2}/(\sigma_{o}^{2}+\sigma_{\delta}^{2})
SNR
o
=
σ
o
/
σ
δ
\text{SNR}_{o}=\sigma_{o}^{2}/\sigma_{\delta}^{2}
, but changes the object whose ordering should generalize. The
n
f
n_{f}
terms denote equal allocation over facet
f
f
Estimand
Object of inference
𝝈
𝒐
\bm{\sigma_{o}^{2}}
𝝈
𝜹

𝓓
\bm{\sigma_{\delta}^{2}(\mathcal{D})}
Eq.
E

ρ
M
⁡
b
E\rho^{2}_{M(b)}
SNR
M
⁡
b
\text{SNR}_{M(b)}
Does benchmark
b
b
preserve model order?
σ
M
\sigma_{M}^{2}
σ
I

M
n
i
+
σ
M

A
n
a
+
σ
I

M

A
e
n
i

n
a
\dfrac{\sigma_{IM}^{2}}{n_{i}}+\dfrac{\sigma_{MA}^{2}}{n_{a}}+\dfrac{\sigma_{IMA,e}^{2}}{n_{i}n_{a}}
E

ρ
M

A

b
E\rho^{2}_{MA(b)}
Does benchmark
b
b
preserve system order?
σ
M
+
σ
A
+
σ
M

A
\sigma_{M}^{2}+\sigma_{A}^{2}+\sigma_{MA}^{2}
σ
I

M
+
σ
I

A
+
σ
I

M

A
e
n
i
\dfrac{\sigma_{IM}^{2}+\sigma_{IA}^{2}+\sigma_{IMA,e}^{2}}{n_{i}}
ρ
A

A
′
b
\rho^{(b)}_{AA^{\prime}}
Do scaffolds induce the same model order?
σ
M
+
σ
I

M
n
i
\sigma_{M}^{2}+\dfrac{\sigma_{IM}^{2}}{n_{i}}
σ
M

A
+
σ
I

M

A
e
n
i
\sigma_{MA}^{2}+\dfrac{\sigma_{IMA,e}^{2}}{n_{i}}
E

ρ
M
E\rho^{2}_{M}
SNR
M
\text{SNR}_{M}
Does the leaderboard preserve model order?
σ
M
\sigma_{M}^{2}
σ
B

M
n
b
+
σ
M

A
n
a
+
σ
B

M

A
n
b

n
a
+
σ
I

M

[
B
]
n
b

n
i
+
σ
B

I

M

A
e
n
b

n
i

n
a
\dfrac{\sigma_{BM}^{2}}{n_{b}}+\dfrac{\sigma_{MA}^{2}}{n_{a}}+\dfrac{\sigma_{BMA}^{2}}{n_{b}n_{a}}+\dfrac{\sigma_{IM[B]}^{2}}{n_{b}n_{i}}+\dfrac{\sigma_{BIMA,e}^{2}}{n_{b}n_{i}n_{a}}
3.3 What Additional Evaluations Can Resolve
Proposition 3.1 (Facet-specific replication and reliability ceilings).
For variance components, the reliability in Equations 3 and 7 is non-decreasing in each sample size. Holding
n
b
n_{b}
and
n
a
n_{a}
fixed,

lim
n
i
→
∞
E

ρ
M
⁡
b

n
i
n
a
=
σ
M
σ
M
+
σ
M

A
n
a
lim
n
i
→
∞
E

ρ
M

n
b
n
i
n
a
=
σ
M
σ
M
+
σ
B

M
n
b
+
σ
M

A
n
a
+
σ
B

M

A
n
b

n
a
\lim_{n_{i}\rightarrow\infty}E\rho_{M(b)}^{2}(n_{i},n_{a})=\frac{\sigma_{M}^{2}}{\sigma_{M}^{2}+\frac{\sigma_{MA}^{2}}{n_{a}}},\;\lim_{n_{i}\rightarrow\infty}E\rho_{M}^{2}(n_{b},n_{i},n_{a})=\frac{\sigma_{M}^{2}}{\sigma_{M}^{2}+\frac{\sigma_{BM}^{2}}{n_{b}}+\frac{\sigma_{MA}^{2}}{n_{a}}+\frac{\sigma_{BMA}^{2}}{n_{b}n_{a}}}.

Proof.
Increasing
n
i
n_{i}
monotonically decreases only denominator terms indexed by tasks. Those terms converge to zero, while benchmark- and scaffold-indexed terms remain. ∎
Thus, arbitrarily many tasks cannot overcome model–benchmark heterogeneity or model–scaffold coupling. This result motivates evaluating diversity, rather than task count alone, as a design resource.
Corollary 3.2 (Benchmark breadth at a fixed task budget).
Fix
n
a
n_{a}
and the total number
N
=
n
b

n
i
N=n_{b}n_{i}
of tasks per scaffold. Under the balanced, exchangeable-facet model,

σ
δ
=

\displaystyle\sigma_{\delta}^{2}={}
σ
M

A
n
a
+
σ
B

M
+
σ
B

M

A
/
n
a
n
b
+
σ
I

M

[
B
]
+
σ
B

I

M

A
e
/
n
a
N
\displaystyle\frac{\sigma_{MA}^{2}}{n_{a}}+\frac{\sigma_{BM}^{2}+\sigma_{BMA}^{2}/n_{a}}{n_{b}}+\frac{\sigma_{IM[B]}^{2}+\sigma_{BIMA,e}^{2}/n_{a}}{N}.

Thus, distributing the same task budget across more benchmarks increases reliability whenever
σ
B

M
+
σ
B

M

A
/
n
a
>
\sigma_{BM}^{2}+\sigma_{BMA}^{2}/n_{a}>0
Proof.
Use
n
i
=
N
/
n
b
n_{i}=N/n_{b}
in Eq. 7. Only the benchmark-conditioned term changes with
n
b
n_{b}
. ∎
Breadth does not create additional persistent model signal; it reduces contamination by condition-specific advantages. The corollary assumes similarly informative benchmark draws, adequate crossing, and no additional benchmark setup cost. It does not imply that arbitrary new benchmarks outperform more tasks, or that benchmarks always offer greater value than scaffolds.
3.4 Bayesian Estimation and Design Studies
We use Bayesian estimation with regularizing priors because sparse crossed designs can yield unstable variance estimates, especially near floor and ceiling performance. For every posterior draw, we compute reliability, SNR, and the task-only ceilings. D-study projections therefore retain uncertainty in the variance decomposition rather than substituting point estimates. Partial pooling allows connected observations to inform common variance components while retaining uncertainty where scaffold or cross-benchmark replication is limited.
Primary D-studies use common equal allocations; analyses reproducing the observed imbalance appear in Appendix C. We measure evaluation volume in model–scaffold–task trials and use dashboard prices for dollar-cost projections. Repeated task subsampling checks whether reduced designs retain the ranking information predicted by the D-study (see § F.1).
3.5 Posterior Capability, Ranks, and Transportability
For benchmark
b
b
, the scaffold-marginalized latent capability of model
m
m
in posterior draw
s
s
is
θ
m

b
s
=
u
m
M
s
+
u
b

m
B

M
s
\theta_{mb}^{(s)}=u_{m}^{(M,s)}+u_{bm}^{(BM,s)}
. To test whether the estimated shared model component is transportable rather than an artifact of the nine-benchmark panel, we evaluate
θ
^
m
=
u
m
M
\widehat{\theta}_{m}=u_{m}^{(M)}
on four contemporaneous benchmarks excluded from model estimation. Among overlapping models, we compare its association with external performance against that of the conventional in-panel mean-accuracy aggregate. This is an out-of-panel test of convergent predictive validity, not evidence of universal deployment validity nor internal construct validity. Finally, we assess sensitivity to the link function, estimation method, variance-component estimator, prior specification, and leave-one-benchmark-out refits. The latter analysis also identifies benchmarks that disproportionately contribute signal or connectivity to the leaderboard. Appendices have full computational estimation details (§ C), robustness checks and sensitivity analyses (§ D), and methodological comparisons (§ G).
4 Data
We analyze agent rollouts from all nine benchmarks distributed via HAL Kapoor et al. (2024): AssistantBench (Yoran et al., 2024), CoreBench Hard (Siegel et al., 2024), GAIA (Mialon et al., 2023), Online-Mind2Web (Xue et al., 2025), SciCode (Tian et al., 2024), ScienceAgentBench (Chen et al., 2024), SWE-bench Verified Mini (Jimenez et al., 2023),
τ
\tau
-bench Airline (Yao et al., 2024), and USACO (Shi et al., 2024), covering web navigation, scientific programming tasks, multi-step and user assistance, software engineering, customer-service interaction, and competitive programming (details in Appendix A.1). From each of AssistantBench, GAIA, SciCode and SWE-bench Verified Mini, the HAL leaderboard uses a subset of tasks from the full benchmark (Kapoor et al., 2025).
HAL dataset covers
29{,}923
total agent rollouts across 54 models and 13 scaffolds; 9 models appear on every benchmark each of which span at least 69% of the available scaffolds. Each rollout is over a single task, model, reasoning-effort, and scaffold. Summary statistics are found in Table 2. All outcomes are task-level binary scores. The incidence structure is incomplete at every level, a common problem in leaderboards (Singh et al., 2026). One scaffold is shared across eight benchmarks; AssistantBench connects the remaining benchmark through an additional shared scaffold; all other benchmarks contain at least one additional benchmark-specific scaffold. Models and scaffolds are neither fully crossed nor evenly replicated. Nevertheless, shared models and scaffolds connect the observation graph, permitting partial separation of model, benchmark, and scaffold effects.
Additionally, to corroborate our claims and provide external convergent validity, we use two supplemental datasets. The Harbor Index dataset is a meta-benchmark containing task level scores from 29 agent benchmarks for 9 LLMs and 4 scaffolds. The second dataset consists of LLM-level scores for four benchmarks that are contemporaneous with and include LLMs specified in the HAL data. Appendices more detail for the datasets (§ A) and data connectivity analysis (§ E). These data represent current practice: because agent evaluations are expensive,many model–scaffold–benchmark combinations absent entirely.
Table 2: HAL dataset design summary. Counts denote unique levels of each facet.
Benchmark
Models
Tasks
Agent Scaffolds
Model–Scaffold Pairs
AssistantBench
CORE-Bench Hard
GAIA
Online-Mind2Web
SciCode
ScienceAgentBench
SWE-bench Verified Mini
τ
\tau
-bench Airline
USACO
5 Results and Practical Recommendations
The results identify a structural limitation of task-only scaling: current evaluations can distinguish fixed systems precisely while leaving persistent model differences unresolved. The useful response is to change the measurement design, not merely enlarge it.
5.1 Reliability depends on the measurement goal
Reliability depends on the measurement claim a practitioner wants to make. In agent evaluations, two choices are relevant here: whether the object of measurement is the underlying model or the model–scaffold system, and whether the goal is relative (rank) or absolute interpretation of scores.
Model and system reliability can differ substantially.
Across the nine benchmarks, estimated system reliability (i.e., ranking model–scaffold pairs) is
E

ρ
M

A

b
∈
[
]
E\rho_{MA(b)}^{2}\in[0.935,0.994]
, whereas model reliability is
E

ρ
M
⁡
b
∈
[
]
E\rho_{M(b)}^{2}\in[0.148,0.841]
(Figure 1). These are not conflicting assessments of the same score. System reliability counts scaffold differences and compatibility as signal; model reliability requires differences that persist after averaging over scaffolds. A leaderboard can therefore be reliable for ranking model-scaffold pairs but unreliable for solely ranking the underlying model.
Figure 1: Reliability depends on the object being ranked & task replication cannot remove scaffold-dependent model advantages. D-study reliability as tasks are added for base models and fixed model–scaffold systems. Dashed lines are task-only asymptotes for model rankings. Estimates are posterior medians with
68\%
standard error HDIs. See also Table 16.
Recommendation.
Specify whether the intended object of measure is the model or a model--scaffold system, especially in leaderboards using multiple agentic benchmarks, and whether the intended interpretation is rank comparison (or whether absolute scores are intended to carry meaning, such as capability thresholds.44 4 There may be situations where reliability of actual numeric scores (not just ranking) is needed. We illustrate this separate estimation on the observed scale in § G.5, which shows that score reliability is substantially lower for all benchmarks. Reliable rankings do not imply reliable scores. Provide rankings, calculate scores, and estimate reliability for that specific claim rather than reporting a single generic reliability statistic.
5.2 Changing the scaffold can change evaluation conclusions
How much the scaffold matters depends on the benchmark.
Inter-scaffold reliability (Eq. 5) measures whether different scaffolds produce similar rankings when evaluating the same models on the same tasks ranging (with 95% HDI) from 0.151 [0.004,0.577] on OnlineMind2Web to 0.852 [0.631,0.947] on CORE-Bench Hard (Figure 2). At the low end, changing only the scaffold can substantially change which models appear to perform best on a benchmark, even when the models and tasks remain fixed.
Scaffolds can change which tasks get solved without improving the overall benchmark score.
The pooled decomposition (Eq. 6) distinguishes persistent differences from task-specific sensitivity. In the pooled analysis, the contrast
σ
M
−
σ
A
\sigma_{M}^{2}-\sigma_{A}^{2}
favors neither direction (posterior directional probability approximately
50\%
) (Makowski et al., 2019). However, task-specific variation across scaffolds is larger than task-specific variation across models with posterior probability
Pr
⁡
σ
I

A

[
B
]
>
σ
I

M

[
B
]
∣
y
=
\Pr\!(\sigma_{IA[B]}^{2}>\sigma_{IM[B]}^{2}\mid y)=84\%
(see Figure 10). Benchmark specific decompositions (Eq. 2) show the same pattern (Figure 2, middle and right) This suggests that scaffold choice can strongly affect success on individual tasks, even without making one scaffold producing uniformly better on a benchmark as a whole. Similarly, A scaffold can change which tasks a system solves without producing a uniformly stronger system.
Figure 2: Scaffolds are rank-relevant and result in distinct task-level consequences. Left: posterior inter-scaffold reliability
ρ
A

A
′
b
\rho_{AA^{\prime}}^{(b)}
. Middle and Right: model-minus-scaffold system rank-relevant variance contrasts (over denominator from Eq. 4) at the benchmark and task levels, respectively; positive values favor the model contribution. Task-interaction contrasts measure task-specific sensitivity. Points and bars denote posterior means and medians, respectively, with
68\%
standard error HDIs.
Recommendation.
If the goal is to evaluate the underlying model, test the same models across multiple scaffolds rather than relying on a single implementation. Report how much conclusions change across scaffolds, and avoid attributing scaffold-specific advantages to the model itself. If the deployed model–scaffold system is the intended object of evaluation, scaffold variation can instead be treated as part of the system being measured.
5.3 More tasks cannot always resolve evaluation uncertainty
More tasks only help when the main uncertainty comes from differences across tasks.
Adding tasks helps when a model’s measured performance changes substantially depending on which tasks it is tested on (Proposition 3.1). It does not fix uncertainty caused by other facets, such as the choice of scaffold. In our data, even infinitely many similarly constructed tasks would improve model-ranking reliability by at most
. Only CORE-Bench Hard and SciCode can exceed
E

ρ
=
E\rho^{2}=0.75
through task scaling alone; for OnlineMind2Web, reliability increases only from
to
A benchmark can run out of useful information before it runs out of tasks.
Adding tasks repeatedly measures the same model–scaffold and benchmark-specific effects. Once these sources of uncertainty dominate, more tasks make the existing evaluation setup more precise without making the broader model claim substantially more reliable. Low reliability does not mean that a benchmark measures an unimportant capability; it means that, for the models being compared, its scores do not reliably distinguish the quantity of interest. Thus, reliability should be re-estimated as the competitor population changes.
Recommendation.
Estimate how much reliability can improve from adding tasks before expanding a benchmark. Add tasks when task sampling is the main source of uncertainty; otherwise, spend evaluation budget on relevant facets that drive uncertainty, such as broader scaffold coverage.
(a) Model reliability.
(b) Rank-relevant signal-to-noise ratio.
Figure 3: Broader measurement conditions reduce error that an increase in the number of test items alone cannot. Pooled D-studies compare concentration within one benchmark against allocation across multiple benchmarks. Estimates are posterior medians; panel (a) includes
68\%
standard error HDIs. HAL and Harbor are fitted separately. The reference bands
[
]
[2,3]
represent minimal detection limits used in laboratory measurement (CDER, 2024; Sheehan and Yost, 2026; Taleuzzaman, 2018), and are descriptive rather than benchmark calibrated thresholds.
5.4 Pooling diverse benchmarks can make model rankings more reliable
Agentic leaderboards often consist of multiple benchmarks from which model agentic capability is to be inferred. If the goal is to rank models on their ability to perform on diverse agentic tasks, pooling benchmarks that test different kinds of tasks provides more information about which performance differences persist across settings. At a fixed task budget, benchmark breadth averages condition-specific model advantages that within-benchmark replication leaves untouched (Corollary 3.2).
Table 3: Agreement with external agent benchmarks. Kendall’s
τ
\tau
for the unweighted HAL mean and reliability-adjusted latent (
θ
^
\widehat{\theta}
) model effect (median posterior) with
[
]
[95\%]
CIs.
External Benchmark
Mean score
θ
^
\widehat{\theta}
Difference
LLM Observations
BFCL v4

[
−
]
0.429\,[-0.282,\,0.836]

[
]
\mathbf{0.714}\,[0.147,\,0.928]
+
+0.285
Terminal-Bench 2.0

[
−
]
0.524\,[-0.165,\,0.869]

[
]
\mathbf{0.810}\,[0.361,\,0.954]
+
+0.286
SWE-bench Verified

[
]
0.565\,[0.306,\,0.746]

[
]
\mathbf{0.765}\,[0.595,\,0.870]
+
+0.200
τ
\tau^{2}
-bench Core

[
−
]
0.333\,[-0.515,\,0.852]

[
]
\mathbf{0.867}\,[0.383,\,0.977]
+
+0.534
Mean
τ
\tau
\mathbf{0.789}
+
+0.326
—
Pooling benchmarks can achieve more reliable model rankings at lower cost.
At the same task budget, distributing evaluations across the nine-benchmark battery raises projected model-ranking reliability from approximately 0.44 for a single benchmark to 0.75 (Figure 3). A complementary pooled analysis of the Harbor Index (Shi et al., 2026) (Appendix A.2) supports the same qualitative pattern. Moreover, the full HAL battery costs more than ($47,000), while a balanced allocation achieves comparable reliability for approximately ($19,000). For an illustrative target of (
S

N

R
=
E

ρ
≈
SNR=2.5,E\rho^{2}\approx 0.71
), approximately (14) tasks per benchmark cost ($8,144), an estimated (83%) reduction. In Appendix Table 19, we corroborate the diminishing returns using task subsampling.
Task diversity leads to better model rank generalization.
Model effect estimates
θ
^
\hat{\theta}
also agree more closely with all four held-out agent benchmarks than a simple average of benchmark scores (mean Kendall’s
τ
\tau
:
vs.
; Table 3; see § A.3 for data and contamination prevention). Together, these results suggest that pooling diverse benchmarks can help separate model differences that recur across settings from advantages specific to a particular benchmark or evaluation condition. These results provide convergent predictive evidence, not proof of a universal one-dimensional agent capability.55 5 Internally, the pooled estimation strongly outperforms per-benchmark estimations in correlations of posterior rankings with benchmark-wise observed scores, [0.62,0.96] and [0.08,0.25] respectively (Table 10, § D.2). Yet posterior rank intervals remain wide; many neighboring models have ordering probabilities near
/
1/2
(Figure 13), with some models moving across rank quartiles between reported and adjusted rankings (Figures 11 and 12).
Breadth is most useful when the design is connected with informative benchmarks.
For these data, CORE-Bench Hard contains the greatest SNR (see Figure 7, § D.4), particularly with its own scaffold, CORE Agent (§ D.5). Removing this strongest discriminating signal increases pooled uncertainty more than any other LOO removals. Thus, having a benchmark with high model signal can support anchoring a common scale through sufficient connectivity to other benchmarks.
Recommendation.
When the intended claim concerns performance across different kinds of agentic tasks, pool benchmarks that represent that range rather than evaluating each benchmark exhaustively. Use the reliability analysis to determine how much evaluation is needed within each benchmark while preserving enough task diversity to support the broader cross-task claim. For imbalanced designs, prioritize identifying informative anchors to bridge conditions.
6 Conclusion
Agent evaluations should not be treated as having a single, intrinsic level of reliability. Reliability depends on what practitioners want to learn from them: the underlying model or a complete model–scaffold system, a ranking or an absolute score, and performance on one benchmark or across a broader range of agentic tasks. Our results show that these distinctions matter in practice and hence that evaluation design should follow the intended claim: Practitioners should first specify what they want a score or ranking to mean, then identify which sources of uncertainty prevent the evaluation from supporting that claim. More evaluation is useful only when it addresses those sources. Reliability analysis can therefore guide not only how evaluation results are interpreted, but also where additional evaluation effort is most valuable for differentiating a target model population.
Reproducibility statement
To facilitate reproducibility, the code and data are available online,66 6 https://github.com/hardy-education/scaffold_eval original data sources are linked in Appendix A, and computation and estimation details are found in Appendix C.
AI use statement
AI was used during the writing phase of this study. GPT 5.6 Sol was used after initial drafts to reduce the text length of several sections in the main body, all of which required further editing after use. Paragraphs describing tabular results in Appendices D.4–D.6 were revised using GPT 5.5. Drafts of several sections of Appendix E were created from research notes using GPT 5.5, which were revised and then rewritten using human-edited combinations of text from GPT 5.5, GPT 5.6 Sol, and Claude Opus 4.8. Finally, the 100% human-written code used in this study was refactored with expanded comments and validated against paper findings (under subsampling) to support reproducibility using Claude Opus 4.8 with Claude Code.