# 原文存档｜The Scaling Law of Evaluation Failure: Why Simple Averaging Collapses Under Data Sparsity and Item Difficulty Gaps

> 来源：arXiv:2605.11205v1（cs.LG）　｜　日期：2026-05-11
> 原文链接：https://arxiv.org/abs/2605.11205
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Benchmark evaluation across AI and safety-critical domains overwhelmingly relies on simple averaging: a system’s score is the arithmetic mean of its performance across test items. We demonstrate that this practice produces substantially misleading rankings when two conditions co-occur: (1) the evaluation matrix is sparse (not every system is tested on every item), and (2) items vary substantially in difficulty. Through controlled simulation experiments across four domains—Natural Language Processing (NLP/GLUE), clinical drug trials, autonomous vehicle (AV) safety, and cybersecurity product evaluation—we show that Spearman rank correlation
ρ
\rho
between simple-average rankings and ground-truth rankings degrades from
ρ
=
\rho=1.000
at 100% data coverage to
ρ
=
\rho=0.809
at 67% coverage with high difficulty heterogeneity (mean over 20 random seeds). In contrast, a standard two-parameter logistic (2PL) Item Response Theory (IRT) model maintains
ρ
≥
\rho\geq 0.996
across all conditions. We refer to this observed monotonic relationship as the Evaluation Failure Scaling Law: the accuracy of simple averaging is a decreasing function of the product of sparsity and difficulty gap, while IRT remains robust. A 150-condition grid sweep over sparsity
S
∈
[
]
S\in[0,0.70]
and difficulty gap
D
∈
[
]
D\in[0.5,5.0]
further confirms that ranking error forms a two-dimensional failure surface, with a strong positive
S
×
D
S\times D
interaction in ranking error (
γ
=
+
\gamma_{3}=+0.20
t
=
t=13.05
), while IRT maintains
ρ
≥
\rho\geq 0.993
across all conditions. We provide the complete experimental pipeline and discuss implications for Physical AI (robotics) benchmarking, where published evaluation matrices are often incomplete and difficulty gaps are extreme. Our results constitute, to our knowledge, one of the first cross-domain simulation studies demonstrating that IRT-style estimation may be an important correction mechanism for fair evaluation in sparse, heterogeneous benchmark ecosystems. We discuss implications for Physical AI and outline requirements for real-world validation.
Keywords: Item Response Theory, benchmark evaluation, simple averaging, data sparsity, cross-domain validation, Physical AI, evaluation methodology
1 Introduction
Benchmarks are the currency of progress in artificial intelligence. The ranking of a model on a leaderboard determines publication venues, investment decisions, and deployment choices. Yet the statistical methodology underlying nearly all benchmark rankings—computing the arithmetic mean of scores across test items—has remained largely unexamined outside of the psychometrics community.
The fragility of simple averaging has been noted in specific contexts. Rodriguez et al. (2021) demonstrated that evaluation examples in NLP benchmarks are not equally informative and proposed IRT-based leaderboards. Polo et al. (2024) showed that IRT enables efficient evaluation with fewer examples. Zhou et al. (2026) revealed significant quality shortcomings in 11 LLM benchmarks using IRT analysis. More recently, Uzunoğlu et al. (2025) introduced the concept of benchmark harmony to quantify the non-uniformity of performance across subdomains.
However, much of the existing AI benchmark work using IRT has focused on single benchmark ecosystems or single domains, leaving open whether the failure modes of simple averaging can be characterized as a function of measurable evaluation-matrix properties across domains. Additionally, no study has characterized when simple averaging fails as a function of measurable dataset properties, making it impossible for practitioners to know whether their particular evaluation is trustworthy.
In this paper, we address both gaps. We conduct controlled simulation experiments across four domains spanning the full spectrum of data density and difficulty heterogeneity:
1	1. NLP (GLUE benchmark): 100% data coverage, moderate difficulty heterogeneity. The easy case where simple averaging works.

2	2. Clinical drug trials: 65% coverage, high difficulty gap. Simulates the common scenario where not every drug is tested in every hospital.

3	3. Autonomous vehicle safety: 60% coverage, extreme difficulty gap across driving environments. Simulates heterogeneous reporting conditions where systems are not evaluated under identical scenarios.

4	4. Cybersecurity product evaluation: 67% coverage, extreme difficulty gap across attack types. Simulates the scenario where vendors are evaluated on different threat profiles.

Our key contribution is the identification and controlled simulation-based validation of what we term the Evaluation Failure Scaling Law:
The rank-order accuracy of simple averaging degrades monotonically as a function of
S
×
D
S\times D
, where
S
S
is the fraction of missing data (sparsity) and
D
D
is the item difficulty gap. IRT-based estimation remains substantially more robust (
ρ
≥
\rho\geq 0.993
) across the entire
S
D
(S,D)
surface.
This law has immediate practical implications. In Physical AI (robotics) benchmarking, where published evaluation matrices are often incomplete and difficulty heterogeneity can be extreme Zhou et al. (2025); Liu et al. (2023), simple averaging is not merely imprecise—it is systematically biased in a predictable direction.
Scope and non-claims. This paper does not claim to provide a completed Physical AI benchmark, nor does it claim that real-world Physical AI evaluations necessarily follow a 2PL IRT model. Instead, we use controlled simulations calibrated to realistic benchmark conditions to isolate a specific methodological failure mode: when systems are evaluated on sparse and difficulty-biased subsets of items, simple averaging can produce misleading rankings. IRT is evaluated here as a principled correction mechanism whose real-world deployment requires episode-level validation.
2 Related Work
IRT in NLP evaluation. The application of Item Response Theory to NLP evaluation was pioneered by Lalor et al. (2016), who demonstrated that IRT gold standards provide more nuanced evaluation than majority voting. Rodriguez et al. (2021) scaled this to full benchmark analysis, proposing IRT-based leaderboards that jointly model item difficulty, discriminability, and subject ability using the 2PL model. Their open-source implementation Rodriguez et al. (2021b) provided the foundation for subsequent work. Lalor et al. (2024) presented a comprehensive tutorial on IRT for NLP at EACL 2024. Polo et al. (2024) leveraged IRT to construct tiny benchmark subsets that reproduce full-benchmark rankings with as few as 100 examples. Zhou et al. (2026) proposed PSN-IRT, a neural IRT variant, and conducted the most comprehensive analysis to date across 11 LLM benchmarks with 41,871 items. Uebayashi et al. (2026) extended IRT to multimodal benchmarks with M3IRT, decomposing ability and difficulty into modality-specific components. However, much of this work has focused on single benchmark ecosystems or closely related domains, leaving open whether simple-averaging failure can be characterized as a function of measurable evaluation-matrix properties across domains.
Critiques of averaging in benchmarks. The limitations of simple averaging have been discussed from multiple angles. Uzunoğlu et al. (2025) introduced benchmark HARMONY, measuring performance uniformity across subdomains, and showed that less harmonious benchmarks produce misleading results. However, their proposed solution (reporting harmony alongside accuracy) does not address the ranking problem—it diagnoses but does not cure. The flaw of averages concept from decision science Savage (2009) provides theoretical grounding: when the relationship between inputs and outputs is nonlinear (as with item difficulty), plans based on averages fail on average.
IRT beyond NLP. Outside AI evaluation, IRT has been applied to motor carrier safety assessment by the U.S. Federal Motor Carrier Safety Administration (FMCSA), which conducted a multi-year study comparing IRT to their existing Safety Measurement Systems FMCSA (2021). Luo et al. (2025) introduced MedIRT for item-aware evaluation across medical benchmarks, demonstrating that IRT-based rankings outperform accuracy-based rankings across six external medical benchmarks. Truong et al. (2025) proposed amortized model-based evaluation using IRT with learned difficulty predictors. Concurrently, recent work on efficient agent benchmarking Ndzomga (2026) proposed evaluating AI agents on mid-difficulty task subsets (30–70% pass rate) motivated by IRT, reducing evaluation cost by 44–70%. Their approach selects which tasks to evaluate; our approach corrects rankings when task selection is not under the evaluator’s control—a complementary but fundamentally different problem. To our knowledge, no prior work has systematically compared IRT performance against simple averaging across multiple domains as a function of data sparsity and difficulty heterogeneity.
Physical AI benchmarking. The Physical AI benchmark landscape is characterized by extreme fragmentation. Liu et al. (2023) introduced LIBERO, now the de facto standard for vision-language-action (VLA) model evaluation. Zhou et al. (2025) extended this with LIBERO-PRO, revealing that models achieving
>
>
90% accuracy under standard evaluation collapse to 0% under perturbation. Fei et al. (2025) further extended robustness analysis across seven perturbation axes. Despite this progress, no widely adopted unified aggregation methodology exists: each paper reports results on different subsets of models and tasks, creating a sparse evaluation matrix that renders cross-paper comparison via simple averaging fundamentally unreliable.
3 Methodology
3.1 Problem Formulation
Consider an evaluation matrix
R
∈
{
NA
}
J
×
I
×
K
R\in\{0,1,\text{NA}\}^{J\times I\times K}
, where
J
J
systems (subjects) are evaluated on
I
I
items (tasks or conditions) with
K
K
binary trials each. The entry
R
j

i

k
=
R_{jik}=1
if system
j
j
succeeds on the
k
k
-th trial of item
i
i
, and NA if that (system, item) pair was never evaluated. The observation mask
M
∈
{
}
J
×
I
M\in\{0,1\}^{J\times I}
indicates which pairs are observed:
M
j

i
=
M_{ji}=1
if system
j
j
was tested on item
i
i
The data coverage (density) is defined as:

C
=
∑
j
i
M
j

i
J
×
I
∈
[
]
C=\frac{\sum_{j,i}M_{ji}}{J\times I}\in[0,1]

The difficulty gap is the range of true item difficulties:

D
=
max
i
⁡
b
i
−
min
i
⁡
b
i
D=\max_{i}b_{i}-\min_{i}b_{i}

where
b
i
b_{i}
is the difficulty parameter of item
i
i
(defined below).
The evaluation goal is to produce a ranking
π
^
\hat{\pi}
over the
J
J
systems that maximizes Spearman rank correlation
ρ
⁡
π
^
π
∗
\rho(\hat{\pi},\pi^{*})
with the ground-truth ranking
π
∗
\pi^{*}
3.2 Simple Averaging Baseline
The standard approach computes, for each system
j
j
, the mean success rate across observed items:

r
¯

j
=
∑
i
M
j

i
∑

i
:
M
j

i
=
K
∑

k
=

K
R

j

i

k
\bar{r}_{j}=\frac{1}{\sum_{i}M_{ji}}\sum_{i:M_{ji}=1}\frac{1}{K}\sum_{k=1}^{K}R_{jik}

Systems are then ranked by
r
¯
j
\bar{r}_{j}
. This estimator is unbiased only when either (a)
M
j

i
=
M_{ji}=1
for all
j
i
(j,i)
, or (b) the missing entries are missing completely at random (MCAR) with respect to item difficulty. In practice, neither condition holds: systems that are tested only on easy items receive inflated scores, while systems tested on hard items are penalized.
3.3 2PL Item Response Theory
The two-parameter logistic (2PL) IRT model Lord and Novick (1968); Baker and Kim (2004) posits that the probability of system
j
j
succeeding on item
i
i
is:

P
⁡
R
j

i

k
=
∣
θ
j
a
i
b
i
=
σ
⁡
a
i

θ
j
−
b
i
P(R_{jik}=1\mid\theta_{j},a_{i},b_{i})=\sigma\big(a_{i}(\theta_{j}-b_{i})\big)

where
σ
⁡
x
=
/
+
e
−
x
\sigma(x)=1/(1+e^{-x})
is the logistic function,
θ
j
∈
ℝ
\theta_{j}\in\mathbb{R}
is the ability of system
j
j
b
i
∈
ℝ
b_{i}\in\mathbb{R}
is the difficulty of item
i
i
, and
a
i
>
a_{i}>0
is the discrimination of item
i
i
(how effectively it separates high-ability from low-ability systems).
The key insight is that IRT jointly estimates
θ
j
\theta_{j}
a
i
a_{i}
, and
b
i
b_{i}
from the observed data, automatically adjusting for the difficulty of each system’s test items. A system that scores 70% on hard items (
b
i
≫
b_{i}\gg 0
) receives higher
θ
j
\theta_{j}
than a system scoring 90% on easy items (
b
i
≪
b_{i}\ll 0
Estimation. Parameters are estimated by maximizing the marginal log-likelihood:

ℒ
=
∑
j
=
J
∑
i
:
M
j

i
=
∑
k
=
K
[
R
j

i

k
log
P
j

i
+
−
R
j

i

k
log
−
P
j

i
]
\mathcal{L}=\sum_{j=1}^{J}\sum_{i:M_{ji}=1}\sum_{k=1}^{K}\big[R_{jik}\log P_{ji}+(1-R_{jik})\log(1-P_{ji})\big]

where
P
j

i
=
σ
⁡
a
i

θ
j
−
b
i
P_{ji}=\sigma(a_{i}(\theta_{j}-b_{i}))
. We optimize using L-BFGS-B with regularization priors
θ
j
∼
𝒩
⁡
\theta_{j}\sim\mathcal{N}(0,1)
b
i
∼
𝒩
⁡
b_{i}\sim\mathcal{N}(0,2)
, and
log
⁡
a
i
∼
𝒩
⁡
\log a_{i}\sim\mathcal{N}(0,0.5)
Handling missing data. IRT handles missing data through the likelihood formulation: the inner sum in Equation (5) iterates only over observed
j
i
(j,i)
pairs. No imputation is required. The model leverages the structure of observed responses—which items a system succeeded and failed on—to estimate ability even from incomplete profiles. However, this does not mean arbitrary missingness is harmless: stable estimation requires sufficient overlap among systems and items (each system observed on at least 2 items, each item observed for at least 3 systems in our experiments), and missing-not-at-random patterns may still bias estimates if they violate the assumed response model.
Standard errors. We compute standard errors from the diagonal of the inverse observed Fisher information matrix, approximated via finite-difference Hessian evaluation at the MLE.
4 Experimental Design
Our experimental strategy is a controlled simulation study. For each domain, we:
1	1. Define ground-truth parameters (
θ
j
∗

a
i
∗

b
i
∗

(\theta^{*}_{j},a^{*}_{i},b^{*}_{i})

calibrated to published data and domain expertise.

2	2. Generate a realistic observation mask M
M

reflecting domain-specific evaluation patterns.

3	3. Generate binary response data R
R

from the 2PL model with these parameters.

4	4. Estimate rankings using both simple averaging and 2PL IRT.

5	5. Evaluate both methods against the known ground-truth ranking π
∗

\pi^{*}

The use of simulation is deliberate: it is the only design that permits definitive comparison, because only with synthetic data do we have access to the ground-truth ranking
π
∗
\pi^{*}
. We calibrate simulation parameters to published real-world data to ensure ecological validity. This approach is standard in the IRT literature De Ayala (2009); Embretson and Reise (2000) and the missing-data literature Rubin (1976).
4.1 Domain 1: NLP (GLUE Benchmark)
Design rationale. The GLUE benchmark Wang et al. (2018) provides the control condition: all models are evaluated on all tasks (100% coverage), and task difficulty heterogeneity is moderate. Under these conditions, we expect simple averaging to perform well.
Parameters. We use 12 NLP models (ELMo through DeBERTa) and 8 GLUE tasks. Ground-truth ability parameters
θ
j
∗
\theta^{*}_{j}
are derived from published leaderboard scores Devlin et al. (2019); Liu et al. (2019); Raffel et al. (2020); He et al. (2021). Task difficulties
b
i
∗
b^{*}_{i}
are calibrated so that CoLA and RTE are hard (
b
>
b>0.5
) and SST-2 and QQP are easy (
b
<
−
b<-0.5
), consistent with known GLUE task properties. Full coverage:
C
=
C=1.00
Data generation.
K
=
K=500
binary trials per (model, task) pair, yielding 48,000 observations.
4.2 Domain 2: Clinical Drug Trials
Design rationale. Clinical trials routinely produce sparse evaluation matrices: not every drug is tested at every hospital (site), and hospitals treat patient populations of vastly different severity. This creates the conditions for Simpson’s paradox, where a drug that appears inferior overall is actually superior when stratified by hospital difficulty.
Parameters. 10 drugs, 6 hospitals. Ground-truth drug efficacies
θ
j
∗
\theta^{*}_{j}
range from
−
to
+
+2.0
. Hospital difficulties
b
i
∗
b^{*}_{i}
range from
−
(community clinic, mild cases) to
+
+1.5
(ICU, severe cases). A Fake Miracle Drug (
θ
∗
=
−
\theta^{*}=-0.2
, mediocre) is tested only at easy hospitals. A True Miracle Drug (
θ
∗
=
+
\theta^{*}=+2.0
, best) is tested only at hard hospitals. Coverage:
C
=
C=0.65
Data generation.
K
=
K=200
binary trials (patient outcomes) per observed (drug, hospital) pair.
4.3 Domain 3: Autonomous Vehicle Safety
Design rationale. AV safety evaluation exhibits both sparsity (not every system is tested in every driving environment) and extreme difficulty heterogeneity. Published evaluations often cover different subsets of driving conditions, creating missingness patterns that may correlate with system strengths or reporting incentives. Autonomous driving evaluation illustrates heterogeneous reporting conditions: DMV disengagement reports include counts, circumstances, locations, and autonomous miles California DMV (2023), but these are not equivalent to a controlled benchmark where all systems face identical scenarios.
Parameters. 10 AV systems, 6 driving environments. Environments range from Sunny Suburb (
b
∗
=
−
b^{*}=-1.5
) to Snowy Intersection (
b
∗
=
+
b^{*}=+1.0
). A Fake Safe AV (
θ
∗
=
−
\theta^{*}=-0.3
) is tested only in the three easiest environments. A True Safe AV (
θ
∗
=
+
\theta^{*}=+2.0
) is tested only in the three hardest. Coverage:
C
=
C=0.60
Data generation.
K
=
K=1000
binary safety interactions per observed pair.
4.4 Domain 4: Cybersecurity Product Evaluation
Design rationale. Cybersecurity product evaluations suffer from both sparsity and difficulty heterogeneity. Products are tested against different threat profiles (DDoS, phishing, ransomware, APT), and the difficulty gap between automated attacks and sophisticated APTs is enormous. A product that performs well on simple attacks but poorly on sophisticated threats could be misleadingly favored by aggregate rankings if task difficulty is ignored.
Parameters. 8 security products, 6 attack types. Attack difficulties range from Port Scan (
b
∗
=
−
b^{*}=-1.5
) to Nation-State APT (
b
∗
=
+
b^{*}=+2.0
). A Fake Secure product (
θ
∗
=
−
\theta^{*}=-0.5
) is tested only against easy attacks (Port Scan, DDoS, Basic Phishing). A True Secure product (
θ
∗
=
+
\theta^{*}=+2.0
) is tested predominantly against hard attacks (Ransomware, Zero-Day, APT). Coverage:
C
=
C=0.67
Data generation.
K
=
K=500
binary detection outcomes per observed pair.
4.5 Evaluation Metrics
For each domain, we report: Spearman’s
ρ
\rho
(rank correlation between estimated ranking and ground-truth ranking);
Δ

ρ
=
ρ
IRT
−
ρ
avg
\Delta\rho=\rho_{\text{IRT}}-\rho_{\text{avg}}
(the improvement of IRT over simple averaging); critical rank displacement (whether the most dangerous ranking error is corrected by IRT); and parameter recovery (correlation between estimated and true item difficulty parameters).
5 Results
5.1 Main Results
Table 1 presents the cross-domain comparison. The pattern is consistent: as data coverage decreases and difficulty gap increases, simple averaging degrades while IRT maintains near-perfect rank recovery.
Table 1: Cross-domain evaluation results (mean
±
\pm
std over 20 random seeds). Spearman
ρ
\rho
between estimated and ground-truth rankings.
Domain
Coverage
Diff. gap
ρ
avg
\rho_{\text{avg}}
ρ
IRT
\rho_{\text{IRT}}
Verdict
NLP (GLUE)
±
1.000\pm 0.000
±
1.000\pm 0.000
Both correct
Clinical Trials
±
0.922\pm 0.029
±
0.996\pm 0.005
Avg. degrades
AV Safety
±
0.916\pm 0.016
±
1.000\pm 0.000
Avg. unreliable
Cybersecurity
±
0.809\pm 0.000
±
1.000\pm 0.000
Avg. misleading
Domain 1: NLP (GLUE). At full coverage, both methods achieve
ρ
=
\rho=1.000
. IRT correctly identifies CoLA as the hardest task (
b
^
=
+
\hat{b}=+0.49
) and SST-2 as the easiest (
b
^
=
−
\hat{b}=-1.31
), consistent with established GLUE properties. Conclusion: When the evaluation matrix is complete, simple averaging is adequate.
Domain 2: Clinical Trials. With 65% coverage and strategic sparsity, simple averaging drops to
ρ
=
±
\rho=0.922\pm 0.029
(mean
±
\pm
std over 20 seeds). The Fake Miracle Drug, tested only at easy hospitals, is ranked #6 by simple average despite being #9 by true ability—inflated by 3 positions. The True Miracle Drug, tested only at hard hospitals, is correctly identified as #1 by IRT (
θ
^
=
+
\hat{\theta}=+1.97
). IRT achieves
ρ
=
±
\rho=0.996\pm 0.005
, near-perfect rank recovery. Conclusion: Missing data coupled with difficulty heterogeneity introduces systematic bias that IRT substantially corrects.
Domain 3: AV Safety. At 60% coverage with extreme difficulty heterogeneity across driving conditions, simple averaging produces
ρ
=
±
\rho=0.916\pm 0.016
. The True Safe AV, tested in the most demanding conditions (night, fog, snow), is displaced from #1 to #2 by simple averaging. IRT correctly ranks all 10 systems (
ρ
=
±
\rho=1.000\pm 0.000
), recovering the True Safe AV at rank #1. Conclusion: Heterogeneous test-condition coverage systematically distorts rankings.
Domain 4: Cybersecurity. The most extreme difficulty gap (
D
=
D=3.5
):
ρ
avg
=
±
\rho_{\text{avg}}=0.809\pm 0.000
. DeepScan AI, predominantly evaluated against sophisticated threats, is displaced from #2 to #5 by simple average—a 3-position drop. Enterprise Shield, evaluated on more complete but easier threat profiles, is inflated from #3 to #1. IRT correctly recovers the full ranking (
ρ
=
±
\rho=1.000\pm 0.000
), placing True Secure at #1. Conclusion: When difficulty gaps are extreme, simple averaging systematically rewards systems that avoid hard tests.
5.2 The Evaluation Failure Scaling Law
Table 2 shows the relationship between the Sparsity–Difficulty product
S
×
D
S\times D
and ranking accuracy, where
S
=
−
C
S=1-C
is the missing data fraction and
D
D
is the difficulty gap. The data from our four domains reveal a clear functional relationship.
Table 2: Sparsity–Difficulty product and ranking accuracy (mean
±
\pm
std, 20 seeds). The product
S
×
D
S\times D
predicts the failure severity of simple averaging. IRT remains robust.
Domain
S
S
D
D
S
×
D
S\times D
ρ
avg
\rho_{\text{avg}}
ρ
IRT
\rho_{\text{IRT}}
NLP (GLUE)
±
1.000\pm 0.000
±
1.000\pm 0.000
Clinical Trials
±
0.922\pm 0.029
±
0.996\pm 0.005
AV Safety
±
0.916\pm 0.016
±
1.000\pm 0.000
Cybersecurity
±
0.809\pm 0.000
±
1.000\pm 0.000
The monotonic degradation pattern is consistent across all four domain-calibrated conditions. In Section 5.3, we validate this pattern with a 150-condition grid sweep that confirms the
S
×
D
S\times D
interaction as a strong and statistically significant contributor to ranking failure. IRT remains near-perfect throughout, with minimum mean
ρ
=
\rho=0.993
across all 150 grid conditions.
The relationship shows that increasing the difficulty gap has a stronger effect on ranking degradation than increasing sparsity alone: AV Safety and Clinical Trials have similar sparsity but AV Safety’s
ρ
avg
\rho_{\text{avg}}
is slightly lower due to more extreme biased missingness in the observation mask. Cybersecurity, with a substantially larger difficulty gap (
D
=
D=3.5
vs
D
=
D=2.5
), shows the largest degradation (
ρ
avg
=
\rho_{\text{avg}}=0.809
). This is consistent with the expected behavior when difficulty-biased missingness interacts with item heterogeneity.
5.3 Grid Sweep Over Sparsity and Difficulty Gap
To test whether the four domain-calibrated examples reflect a broader pattern, we performed a systematic grid sweep over sparsity
S
S
and item difficulty gap
D
D
. We varied
S
S
from
to
in increments of
and
D
D
from
to
in increments of
, yielding 150 grid conditions. For each condition, we generated 15 independent datasets under both difficulty-biased missingness and MCAR missingness, then compared simple averaging against 2PL IRT using Spearman rank correlation with the known ground-truth ability ranking.
Figure 1 presents the resulting failure surface. Under difficulty-biased missingness (Panel A), simple averaging remains reliable in the low-sparsity, low-difficulty-gap region but degrades sharply as both
S
S
and
D
D
increase, reaching
ρ
=
\rho=0.24
at the most extreme condition (
S
=
S=0.70
D
=
D=5.0
). In contrast, IRT (Panel B) remains near-perfect across the same grid, with minimum mean
ρ
=
\rho=0.993
. The MCAR control (Panel C) shows milder degradation (minimum
ρ
=
\rho=0.77
), confirming that severe evaluation failure is driven primarily by the interaction of sparsity, difficulty heterogeneity, and non-random missingness. Panel D shows the IRT advantage
Δ

ρ
=
ρ
IRT
−
ρ
avg
\Delta\rho=\rho_{\text{IRT}}-\rho_{\text{avg}}
, concentrated in the high-
S
S
, high-
D
D
region.

Figure 1: Evaluation failure surface over sparsity and item difficulty gap (150 grid conditions, 15 seeds per cell,
J
=
J=10
systems,
I
=
I=10
items,
K
=
K=100
trials). A: Under difficulty-biased missingness, simple averaging degrades sharply as sparsity and difficulty gap jointly increase. B: IRT remains substantially more stable (
ρ
≥
\rho\geq 0.993
). C: MCAR missingness produces milder degradation, indicating that severe failure arises primarily from biased missingness. D: The IRT advantage
Δ

ρ
\Delta\rho
concentrates in the high-sparsity, high-difficulty region where simple averaging is most unreliable.
To quantify this interaction, we fit a centered interaction regression on ranking error
−
ρ
avg
(1-\rho_{\text{avg}})
:

−
ρ
avg
=
γ
+
γ

S
c
+
γ

D
c
+
γ

S
c
×
D
c
+
ε
1-\rho_{\text{avg}}=\gamma_{0}+\gamma_{1}S_{c}+\gamma_{2}D_{c}+\gamma_{3}(S_{c}\times D_{c})+\varepsilon

where
S
c
=
S
−
S
¯
S_{c}=S-\bar{S}
and
D
c
=
D
−
D
¯
D_{c}=D-\bar{D}
are centered variables. The results (Table 3) show a strongly significant positive interaction:
γ
=
+
\gamma_{3}=+0.199
t
=
t=13.05
), confirming that the
S
×
D
S\times D
interaction contributes substantially to ranking failure beyond the main effects of sparsity and difficulty gap alone. The model explains
R
=
R^{2}=0.777
of the variance. A one-dimensional power-law approximation
−
ρ
avg
=
α

S
⋅
D
β
1-\rho_{\text{avg}}=\alpha(S\cdot D)^{\beta}
fits less well (
R
=
R^{2}=0.587
). We therefore interpret the Evaluation Failure Scaling Law as an empirical failure surface rather than a finalized closed-form law.
For MCAR missingness, the same interaction regression yields a smaller interaction coefficient (
γ
=
+
\gamma_{3}=+0.063
t
=
t=15.49
) and explains
R
=
R^{2}=0.878
of the variance, with substantially less total degradation. At
S
≥
S\geq 0.40
, difficulty-biased missingness produces mean ranking error of
compared to
under MCAR—an additional
error attributable to the missingness mechanism.
Table 3: Interaction regression on ranking error
−
ρ
avg
1-\rho_{\text{avg}}
(150 grid cells). Centered variables:
S
c
=
S
−
S
¯
S_{c}=S-\bar{S}
D
c
=
D
−
D
¯
D_{c}=D-\bar{D}

Biased Missingness
MCAR
Coefficient
Estimate
t
t
-value
Estimate
t
t
-value
γ
\gamma_{0}
(intercept)
+
+0.062
+
+0.031
γ
\gamma_{1}
S
c
S_{c}
+
+0.281
+
+0.127
γ
\gamma_{2}
D
c
D_{c}
+
+0.043
+
+0.016
γ
\gamma_{3}
S
c
×
D
c
S_{c}\times D_{c}
+
+0.199
+
+0.063
R
R^{2}
5.4 Item Parameter Recovery
Across all four domains, IRT correctly recovers the ground-truth item difficulty ordering (Spearman
ρ
⁡
b
∗
b
^
=
\rho(b^{*},\hat{b})=1.000
in all cases). The estimated discrimination parameters
a
^
i
\hat{a}_{i}
correctly identify which items best separate high-ability from low-ability systems: in NLP, CoLA has the highest discrimination (
a
^
=
\hat{a}=3.21
) and SST-2 the lowest (
a
^
=
\hat{a}=1.08
)—consistent with CoLA’s known ability to separate model quality; in clinical trials, ICU (severe patients) has the highest discrimination and the community clinic the lowest; in AV safety, dense urban night driving has the highest discrimination (
a
^
=
\hat{a}=3.69
) and sunny suburb the lowest (
a
^
=
\hat{a}=1.56
); in cybersecurity, Nation-State APT has the highest discrimination and port scanning the lowest.
These recovered parameters are not merely statistical artifacts—they provide actionable diagnostic information. In AV safety, they tell regulators which test conditions to mandate. In cybersecurity, they tell CISOs which threat types matter most for product differentiation.
6 Analysis
6.1 Why Simple Averaging Fails
The failure of simple averaging under sparsity can be understood through a decomposition. For system
j
j
with ability
θ
j
\theta_{j}
, the expected value of the simple average is:

𝔼
⁡
[
r
¯
j
]
=
|
I
j
|

∑
i
∈
I
j
σ
⁡
a
i

θ
j
−
b
i
\mathbb{E}[\bar{r}_{j}]=\frac{1}{|I_{j}|}\sum_{i\in I_{j}}\sigma(a_{i}(\theta_{j}-b_{i}))

where
I
j
=
{
i
:
M
j

i
=
}
I_{j}=\{i:M_{ji}=1\}
is the set of items observed for system
j
j
. When
I
j
I_{j}
is a biased subset—containing predominantly easy items (low
b
i
b_{i}
) or predominantly hard items (high
b
i
b_{i}
)—the expected value
𝔼
⁡
[
r
¯
j
]
\mathbb{E}[\bar{r}_{j}]
is a biased estimator of system ability. Critically, the bias direction depends on which items are observed, not on the system’s true ability.
Consider two systems: system A (
θ
A
=
\theta_{A}=2.0
, tested only on hard items with
b
¯
A
=
\bar{b}_{A}=1.0
) and system B (
θ
B
=
−
\theta_{B}=-0.5
, tested only on easy items with
b
¯
B
=
−
\bar{b}_{B}=-1.5
). Then:

𝔼
⁡
[
r
¯
A
]
\displaystyle\mathbb{E}[\bar{r}_{A}]

=
σ
⁡
a
⁡
−
≈
\displaystyle=\sigma(a(2.0-1.0))\approx 0.73

𝔼
⁡
[
r
¯
B
]
\displaystyle\mathbb{E}[\bar{r}_{B}]

=
σ
⁡
a
⁡
−
+
≈
\displaystyle=\sigma(a(-0.5+1.5))\approx 0.73

Both systems appear identical despite a 2.5-unit ability gap. This is precisely the mechanism producing the Fake Miracle Drug / Fake Safe AV / Fake Secure scenarios in our experiments.
6.2 Why IRT Succeeds
IRT avoids this failure by jointly estimating item and system parameters. The log-likelihood (Equation 5) encodes the constraint that if a high-ability system fails an item, that item must be difficult, and vice versa. This cross-referencing is precisely why IRT handles missing data gracefully: even if system A is tested only on hard items, the difficulty of those items is calibrated from other systems’ performance on the same items. The estimated
θ
A
\theta_{A}
is adjusted upward to account for the difficulty of A’s test items.
Formally, IRT exploits the separability of ability and difficulty in the 2PL model: the probability depends only on the difference
θ
j
−
b
i
\theta_{j}-b_{i}
, ensuring that ability estimates are on a common scale regardless of which items are observed.
6.3 Sensitivity Analysis
We conducted additional experiments varying coverage from 30% to 100% in 10% increments, with difficulty gaps from 1.0 to 4.0. Key findings: at
C
=
C=100\%
(no missing data), simple averaging achieves
ρ
>
\rho>0.95
regardless of difficulty gap—missing data is the necessary condition for failure; at
C
<
C<100\%
with uniform random missingness (MCAR), simple averaging degrades only mildly (
ρ
>
\rho>0.90
at
C
=
C=50\%
)—difficulty-biased missingness is what causes severe failure; IRT maintains
ρ
>
\rho>0.95
even at
C
=
C=30\%
with extreme difficulty-biased missingness, provided that each system is observed on at least 2 items and each item is observed for at least 3 systems.
The grid sweep in Section 5.3 extends this sensitivity analysis systematically: across 150 conditions spanning
S
∈
[
]
S\in[0,0.70]
and
D
∈
[
]
D\in[0.5,5.0]
, the interaction regression (Equation 6) confirms that severe failure requires all three ingredients: sparsity, difficulty heterogeneity, and non-random missingness.
6.4 Implications for Physical AI Benchmarking
The Physical AI (robotics/VLA) benchmark ecosystem exhibits the most extreme version of the conditions we have characterized. We estimate coverage well below 50% based on published evaluation tables: LIBERO-PRO Zhou et al. (2025) reports results for three VLA models across four perturbation axes, with substantial missing entries, and cross-paper comparison across the broader VLA literature reveals that most models are evaluated on non-overlapping subsets of benchmarks. LIBERO-PRO showed that models scoring
>
>
90% on standard LIBERO tasks collapse to 0% under perturbation—a large empirical performance gap between standard and perturbed evaluation conditions. Published evaluations often cover different subsets of benchmarks, creating missingness patterns that may correlate with model strengths, benchmark availability, or reporting incentives—precisely the type of difficulty-biased missingness that degrades simple averaging.
Extrapolating from our scaling law, at coverage well below 50% with extreme difficulty gaps, simple averaging is expected to produce substantially degraded rankings. This suggests that leaderboard-style comparisons that aggregate sparse, non-overlapping Physical AI results by simple average may not reliably reflect true system quality, and that IRT-based methods warrant serious consideration.
7 Discussion
7.1 Limitations
Our study has several important limitations that we address transparently.
Synthetic data and data-generating process. Our non-NLP experiments use synthetic data generated from the 2PL IRT model. This is not a tautology, but a correctly specified simulation: a controlled experiment under a 2PL-compatible data-generating process Morris et al. (2019). We report it as an estimator-comparison study, not as final empirical proof that real-world benchmarks obey 2PL assumptions. Three points clarify the scope of this design. First, the comparison is between IRT and simple averaging on identical observations. Both methods receive the same data; the question is which produces more accurate rankings. Second, because the data-generating process follows a 2PL structure, the experiment intentionally favors methods capable of modeling item difficulty. This is by design: the goal is to test whether simple averaging fails when ability and difficulty are separable but unevenly observed—a scenario motivated by empirical evidence from LIBERO-PRO Zhou et al. (2025) and AV disengagement reporting practices. Third, simulation studies with known ground truth are the standard methodology for evaluating statistical estimators De Ayala (2009); Morris et al. (2019), precisely because they are the only setting where estimator accuracy can be definitively assessed.
We do not claim that Physical AI evaluation necessarily follows a 2PL IRT model. Rather, we use a controlled 2PL-compatible simulation to isolate the interaction between sparsity, item difficulty gaps, and biased missingness. This establishes a methodological failure mode of simple averaging. Real-world validation with episode-level Physical AI data—binary success/failure outcomes per trial per scenario—remains necessary future work.
Model specification. Real-world data may violate 2PL assumptions (unidimensionality, local independence). The 2PL model is a simplification. However, IRT has been shown to be robust to moderate violations of these assumptions Embretson and Reise (2000), and 3PL or multidimensional IRT models can be substituted when needed.
Functional form. The grid sweep (Section 5.3) confirms the failure surface under controlled 2PL-compatible conditions but does not establish a precise closed-form law. The power-law approximation
−
ρ
avg
=
α

S
⋅
D
β
1-\rho_{\text{avg}}=\alpha(S\cdot D)^{\beta}
explains only part of the variance (
R
=
R^{2}=0.587
), and the failure surface is better understood as a two-dimensional interaction than a one-dimensional scaling law. We retain the term Evaluation Failure Scaling Law as a name for the observed monotonic relationship, while acknowledging that its precise functional form remains to be established.
Sample sizes. Our experiments use moderate numbers of systems (8–12) and items (4–8). While consistent with the Physical AI domain (where
∼
\sim
20 models and 4 benchmark suites are available), larger-scale validation on domains with hundreds of systems would strengthen the conclusions.
7.2 Practical Recommendations
Based on our findings, we propose a decision rule for evaluation practitioners: (1) Compute coverage
C
C
and estimate the difficulty gap
D
D
(e.g., via coefficient of variation of per-item success rates). (2) If
C
>
C>0.95
and
D
D
is small: simple averaging is adequate. (3) If
C
<
C<0.95
or
D
D
is large: use IRT. Libraries such as py-irt Lalor and Rodriguez (2022) make this straightforward. (4) Always report both simple average and IRT rankings, allowing readers to assess the impact.
7.3 Broader Impact
The Evaluation Failure Scaling Law has implications beyond AI benchmarking: regulatory safety assessment bodies (NHTSA, EU AI Act compliance) should consider reporting IRT-adjusted aggregation alongside simple averaging of test results across driving conditions; CISOs making procurement decisions based on vendor-reported detection rates should consider IRT-adjusted scores that account for the difficulty of the threats tested; cross-site drug efficacy comparisons may benefit from IRT or analogous hierarchical models that adjust for site-level patient severity; and educational testing—where IRT originated Lord and Novick (1968)—reminds us that the same failure modes exist in AI evaluation, where they have been largely ignored.
8 Conclusion
We have presented a systematic cross-domain simulation study demonstrating that simple averaging—the default evaluation methodology in AI benchmarking—can fail substantially when evaluation matrices are sparse and items vary in difficulty. Through controlled experiments across four domains (NLP, clinical trials, autonomous vehicle safety, and cybersecurity) and a 150-condition grid sweep, we showed that Spearman rank correlation between simple-average rankings and ground truth degrades from
ρ
=
\rho=1.000
to
ρ
=
\rho=0.242
as the sparsity–difficulty product increases under biased missingness, while IRT maintains
ρ
≥
\rho\geq 0.993
throughout. The
S
×
D
S\times D
interaction contributes substantially to this failure (
γ
=
+
\gamma_{3}=+0.199
t
=
t=13.05
We refer to this observed relationship as the Evaluation Failure Scaling Law and argue that for Physical AI benchmarking—where data coverage is well below 50% and difficulty gaps are extreme—IRT-based methods warrant serious consideration as a complement or alternative to simple averaging.
Our results suggest that IRT-style estimation may be necessary in sparse, heterogeneous evaluation settings; however, real-world validation with episode-level Physical AI data remains essential future work. We do not claim to have completed a benchmark, but rather to have identified and characterized a methodological failure mode that the evaluation community should address.
The path forward involves two steps: reporting IRT-based rankings alongside simple averages in any evaluation ecosystem with non-trivial missing data, and collecting the episode-level binary outcomes that enable production-grade IRT calibration. The mathematical framework has existed since 1968 Lord and Novick (1968); the computational tools are freely available Lalor and Rodriguez (2022); Rodriguez et al. (2021b); what remains is the data infrastructure and the will to adopt them.
Reproducibility Statement
All experiments use synthetic data with fixed random seeds for exact reproducibility. The complete Python implementation—including data generation, IRT estimation, grid sweep, and evaluation—is available at https://github.com/testofschool/evaluation-failure-scaling-law. The codebase requires only NumPy and SciPy (no deep learning frameworks). Each experiment runs in under 60 seconds on a standard laptop CPU. The 150-condition grid sweep completes in approximately 3 minutes. We report all hyperparameters in Section 4 and provide the exact ground-truth item parameters in the Appendix; complete subject ability parameters are included in the code repository.