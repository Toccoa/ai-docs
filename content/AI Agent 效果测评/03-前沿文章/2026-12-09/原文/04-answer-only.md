# 原文存档｜Answer-Only Accuracy Measures the Wrong Construct: An Anti-Guessing Verification-Gap Protocol

> 来源：arXiv:2612.02543v1（cs.AI）　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.02543
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Answer-only accuracy is the default protocol for LLM math evaluation, but on olympiad problems it measures the wrong construct: a model can produce the correct final answer without any valid derivation, so answer-match scores reasoning it never performed. We make this measurement failure explicit through the per-problem verification gap (answer-only accuracy minus graded solution correctness) and introduce a simple, low-cost multi-stage filtering pipeline that, applied to any candidate pool of olympiad-style problems, removes problems susceptible to answer-only guessing and retains only those for which it is hard to guess the answer without completing the full proof. The result is a reproducible, human-calibrated protocol that reports what answer-only accuracy cannot: whether a correct answer is accompanied by a rigorously valid derivation.
Applying our pipeline to
4{,}000
NuminaMath-1.5 olympiad problems across two disjoint runs (
1{,}000
and
3{,}000
candidates), we create Numina-HARD-guess, a benchmark of
N
=
N=881
problems (
+
200+681
from the two runs). We adopt the relative verification gap as the headline metric: the per-problem answer-only accuracy minus solution-correctness accuracy (solution correctness defined as the mean of three judges

>
/
>6.5/7
and the answer being correct), normalized by answer-only accuracy and averaged per model. On 8 held-out comparable-tier models (held out from the three filter stages), the relative gap on Numina-HARD-guess is
21.4\%
(bootstrap
95\%
CI
[
]
[18.2\%,24.6\%]
), roughly half the
41.74\%
AIME 1983–2024 baseline; the two independent runs yield
20.8\%
and
21.0\%
, replicating within
pp at
×
3.4\times
scale, with all 8 models well below the AIME baseline. The triple-judge consensus aggregator is validated against
N
=
N=200
IMO-GradingBench (Luong et al., 2025) human-graded examples (aggregate Pearson
r
=
r=0.820
, Cohen
κ

@

=
\kappa@5=0.677
, substantial agreement, Landis-Koch (Landis and Koch, 1977)), with high binary inter-judge agreement at the
cutoff (Fleiss
κ
=
\kappa=0.87
We release Numina-HARD-guess (
N
=
N=881
, anti-guessing benchmark from two disjoint runs), the per-stage easy-to-guess pools as transparency artifacts, and the full reproducible filtering pipeline applicable to olympiad-style pools, at a total compute cost of roughly
$
\$1{,}100
. Our work facilitates reasoning-evaluation development by providing a fast, low-cost diagnostic of demonstrated solution rigor that complements answer-only metrics.
1 Introduction
Math reasoning benchmarks (GSM8K (Cobbe et al., 2021), MATH (Hendrycks et al., 2021), AIME (Neubig, 2024), GPQA (Rein et al., 2024), FrontierMath (Glazer et al., 2024)) drive practical decisions about model capability. Most score models by final-answer match alone. This is convenient (extracting the boxed final answer is cheap) but rests on a strong assumption: arriving at the correct answer implies correct reasoning. That assumption is a construct-validity claim, an assumption connecting the measurement protocol (answer match) to the target quantity it is taken to report (reasoning ability). We show this assumption fails systematically on broad olympiad pools, where every model we test produces correct answers more often than valid derivations, so answer-only accuracy is precise but measures the wrong construct. Our response is a protocol that measures the intended construct directly and reports its own reliability: we operationalize the per-problem verification gap, validate the grading against human annotators, and quantify its uncertainty.
We call this pattern handwaving: a correct answer accompanied by invalid or incomplete reasoning, achieved via pattern recall, brute-force enumeration, or standard ansatze on small answer spaces. Our contribution is a simple, reproducible algorithmic methodology that filters candidate problems to a subset where handwaving is sharply lower than on the easy-to-guess pool it removes. We formalize the underlying property as the verification gap, the per-problem difference between two quantities computed across a fixed set of target models: the fraction of models that produce the correct final answer, and the fraction whose full solution is graded as correct (consensus-based mean across 3 judges

>
/
>6.5/7
on a 0–7 rubric, with the answer also correct). The relative verification gap (this difference normalized by answer-only accuracy, averaged per model) serves as both the construction criterion of our pipeline and the headline evaluation metric. Applied to
4{,}000
NuminaMath-1.5 olympiad candidates across two disjoint runs, it yields the released benchmark Numina-HARD-guess (
N
=
N=881
+
200+681
Why this matters.
Standard benchmarks are increasingly saturated and contaminated, yet solution grading is expensive and noisy, and curated alternatives such as GPQA Diamond rely on costly, non-reproducible expert filtering. We turn the empirical suppression of weak-model guessing into an algorithmic, reproducible filter applicable to any candidate pool, cheap (

∼
$
\sim\$1{,}100
) and transparent to inspect; the pipeline itself is the primary contribution intended for community reuse.
Contributions.
1	1. A simple, reproducible filtering pipeline that operationalizes the per-problem verification gap and suppresses handwaving by construction: a single-judge guessability pre-filter (Gemini-3.1-Pro, five shortcut strategies), a weak-canary multi-sample stage (K
=

K=8

direct-answer samples from three small models, any-hit removal), geometry exclusion, triple-judge static-rubric solution grading (mean of three judges
>
/

>6.5/7

and answer correct), and a negative-gap residual guard. We deliberately omit the costly target self-sampling and strong-tier grading stages of more aggressive designs; an appendix ablation (App. L) shows they yield a smaller, higher-relative-gap dataset at substantially higher per-problem cost. Unlike the manual expert curation of GPQA Diamond or FrontierMath, the pipeline is reproducible at low cost on any new candidate pool.

2	2. A released anti-guessing benchmark, Numina-HARD-guess (N
=

N=881

problems), obtained by applying the pipeline to 4,000
4{,}000

NuminaMath-1.5 olympiad candidates across two disjoint runs (1,000
→

1{,}000\to 200

and 3,000
→

3{,}000\to 681

; per-stage easy-to-guess pools released for transparency), with full per-judge scores, model solutions, canary samples, intermediate stage outputs, and pipeline scripts published for inspection and reuse.11 1 Code and data: https://github.com/santiagorq2405/numina-hard-guess-benchmark.

3	3. Anti-guessability validation: held-out evaluation on 8 comparable-tier models (held out from the three filter stages) with same-model-set AIME control, scale replication, and triple-judge calibration vs human graders. (a) On 8 comparable-tier models held out from the three filter stages, the relative verification gap on Numina-HARD-guess is 21.4

21.4\%

(bootstrap 95

95\%

CI [

]

[18.2\%,24.6\%]

), roughly half the same-model-set AIME 1983–2024 baseline of 41.74

41.74\%

, with all 8 models below the aggregate baseline. (b) The property replicates across two independent disjoint runs (20.8

20.8\%

and 21.0

21.0\%

, within 0.21

pp at 3.4
×

3.4\times

scale), with the larger run tightening the bootstrap interval. (c) The triple-judge consensus aggregator is validated against N
=

N=200

IMO-GradingBench (Luong et al., 2025) human-graded examples: aggregate Pearson r
=

r=0.820

(95% CI [
]

[0.77,0.87]

), Cohen κ

@

=

\kappa@5=0.677

(substantial agreement, Landis-Koch (Landis and Koch, 1977)), with high binary inter-judge agreement at the 6.5

cutoff (Fleiss κ
=

\kappa=0.87

1.1 Evaluative role: claim, assumptions, and scope
We state the evaluative claim together with the assumptions that connect our protocol to it and the scope over which it holds, so that the measurement can be judged on its own terms rather than taken on faith. Claim: on filtered HARD, answer-only accuracy is robust by construction to weak-LLM direct-answer guessing (multi-sample weak canary); on
held-out comparable-tier models the relative verification gap is
21.4\%
, roughly half the same-model-set AIME baseline of
41.74\%
, under triple-judge mean

>
/
>6.5/7
with the answer also correct. The gap counts correct answers without a demonstrated rigorous derivation, the category in which guessing and handwaving appear, and is measured in aggregate rather than diagnosed item by item. Intended use: where solution grading is unaffordable, answer-only accuracy on Numina-HARD-guess over-credits about half as much as on AIME under the same protocol; where it is affordable, report both. Assumptions: (i) mean

>
/
>6.5/7
captures rigorous quality (
N
=
N=200
IMO-GradingBench:
r
=
r=0.820
κ

@

=
\kappa@5=0.677
); (ii)
K
=
K=8
canary has high recall on weak-LLM guessability; (iii) AIME 1983–2024 is a high-provenance external calibration anchor. Scope: non-geometry English olympiad-style text-only problems, LLM targets with greedy inference, comparable-tier models. Limitations: does not establish absolute reasoning capability, and excludes non-LLM systems, geometry, and multilingual problems. Detail in Section 6 and App. H.
Figure 1: Simple multi-stage filtering pipeline. Starting from sampled NuminaMath-1.5 olympiad problems, a five-strategy guessability classifier (single-judge, Gemini-3.1-Pro) removes easy-to-guess problems; a weak-canary multi-sample stage (
K
=
K=8
direct-answer samples from three small models, any-hit removal) and a geometry classifier remove the remaining shortcuts. Surviving problems are graded by the triple-judge static-rubric stack (mean

>
/
>6.5/7
and answer correct), and a final negative-gap residual guard yields the HARD pool. Cheap filters run first and the expensive grading last. Applied across two disjoint runs (
1{,}000
and
3{,}000
candidates), the released benchmark Numina-HARD-guess comprises
N
=
N=881
HARD problems (
+
200+681
2 Related Work
Math benchmarks.
GSM8K (Cobbe et al., 2021), MATH (Hendrycks et al., 2021), and AIME (Neubig, 2024) target general math reasoning. For olympiad difficulty, OlympiadBench (He et al., 2024) provides
8{,}476
bilingual multimodal problems with step-by-step annotations and OlympicArena (Huang et al., 2024) extends to
11{,}163
problems across 62 competitions and explicitly examines data leakage. GPQA Diamond (Rein et al., 2024) curates 198 graduate science questions as “Google-proof” (manual); FrontierMath (Glazer et al., 2024) curates

∼
\sim 300
research-level math problems written by mathematicians and scored by automated answer verification (manual curation). Table 1 compares along the axes that matter for memorization-robustness. All score models by final-answer match; none operationalizes the per-problem answer-vs-reasoning gap as a construction criterion, and none combines multi-judge static-rubric grading with weak-model canary filtering.
Table 1: Comparison with peer math/reasoning benchmarks along axes that matter for memorization-robustness. “Sol. graded” = full derivation scored. “Guess filter” = construction removes problems admitting answer-only guessing.
Dataset
N
Curation
Sol. graded
Guess filter
GSM8K (Cobbe et al., 2021)
crowd-sourced
no
no
MATH (Hendrycks et al., 2021)
competition scrape
no
no
AIME 1983–2024 (Neubig, 2024)
competition
no
no
GPQA Diamond (Rein et al., 2024)
PhD expert (manual)
no
Google-proof (manual)
FrontierMath (Glazer et al., 2024)
∼
\sim
mathematician (manual)
no
by design†
Numina-HARD-guess (ours)∗
algorithmic
yes
verification-gap filter

∗Headline claims apply to the Numina-HARD-guess benchmark (
N
=
N=881
), built from two disjoint runs (
+
200+681
; see Sec. 5). The per-stage easy-to-guess pools removed by the filter are also released as transparency and separation-study artifacts.
†
\dagger
FrontierMath does not apply a post-hoc algorithmic filter but achieves answer-only-guessing robustness inherently through problem-construction constraints (e.g., requiring large integer or complex mathematical-object answers).
Solution grading.
LLM-as-judge has been validated for natural language (Zheng et al., 2023); step-level verification via process reward models (Lightman et al., 2024) produces useful signals on math reasoning. Zhou et al. (2025) characterize verification dynamics across problem difficulty and verifier capability, the theoretical context for our triple-judge consensus-based mean aggregation. We adopt a static-rubric design: the rubric for each problem is generated once from problem + reference solution, before any student solution is seen, to prevent student-solution-conditioned drift. Inter-judge agreement is verified empirically (Sections 3 and 4.6).
Anti-contamination, perturbation, anti-guessing filtering.
Contamination has been formalized as a measurement problem (Sainz et al., 2023; Xu et al., 2024; Oren et al., 2024), and perturbation-based approaches alter problems to reveal memorization (GSM-Symbolic (Mirzadeh et al., 2024), Putnam-AXIOM (Gulati et al., 2025):
pp drop on functional variants; Scaf-GRPO (Zhang et al., 2025) uses a hint hierarchy for RL, not filtering). Our approach is complementary: rather than detecting contamination post-hoc or perturbing problems, we filter where weak-model direct-answer guessing succeeds, preserving the original problem text. Closest to our motivation, Petrov et al. (2025) show with expert human graders that models scoring near top-human level on answer-graded competitions reach at most
25\%
on full proofs of the six 2025 USAMO problems, and IMO-Bench (Luong et al., 2025) pairs a short-answer benchmark (IMO-AnswerBench,
expert-vetted problems) with proof-writing evaluation (IMO-ProofBench). Both rely on fixed, expert-curated problem sets; our protocol instead measures the gap per problem and turns it into an algorithmic construction filter that applies to any candidate pool. Among filtering approaches, the closest predecessor is GPQA Diamond’s manual “Google-proof” filtering by PhD experts; we make the filter algorithmic and reproducible with an eight-sample canary of weak LLMs in direct-answer mode. To our knowledge, no prior dataset combines (i) per-problem operationalization of the verification gap, (ii) multi-sample weak-model canary filtering, and (iii) multi-judge static-rubric solution grading into one reproducible pipeline; the Globality Barrier (Abbe et al., 2024) motivates why olympiad answers resist local answer-only shortcuts.
3 Method
We describe a simple multi-stage filtering pipeline and the candidate pool to which it is applied. From a pool of olympiad-style problems, the pipeline removes those whose final answer can be reached without rigorous reasoning, using three lightweight filters (a guessability pre-filter, a weak-canary multi-sample stage, and geometry exclusion) followed by a negative-gap residual guard. Solution rigor is assessed by a triple-judge static-rubric grader that both defines the verification gap and drives the guard. We deliberately avoid the costly target self-sampling and strong-tier solution-grading stages of more aggressive designs; an appendix ablation (App. L) shows they yield a smaller, higher-relative-gap dataset at substantially higher per-problem cost.
Source and candidate pool.
We sample word-only non-MCQ problems from NuminaMath-1.5 (Numina Team, 2024) olympiads and olympiads_ref subsets, stratified by answer type. We run the pipeline in two independent disjoint runs that share no problems and use identical configuration: Stage A (
1{,}000
candidates

→
\to 200
HARD) and Stage B (
3{,}000
candidates

→
\to 681
HARD), whose union is the released benchmark Numina-HARD-guess (
N
=
N=881
). The disjoint runs provide a built-in replication test (Section 4.2).
Guessability pre-filter.
A guessability classifier (Gemini 3.1 Pro (Google DeepMind, 2026)) labels each problem EASY_TO_GUESS or HARD_TO_GUESS using a five-strategy rubric: small or common answer space, standard ansatz, brute-force feasibility, construction without an optimality proof, and special-case extrapolation. A problem is removed as EASY_TO_GUESS if at least one strategy applies with medium-or-higher confidence; otherwise it is retained. The removed problems form the per-stage easy-to-guess pools released as transparency artifacts.
Weak-canary multi-sample.
Three small weak baseline models (GPT-3.5-turbo via OpenAI API; Llama-3-8B-instruct and Qwen-2.5-7B-instruct, both open-weights) are prompted in direct-answer mode and produce
K
=
K=8
samples per problem (temperature
). Each sample’s answer is verified against the reference. Any-hit removal: if any of the
samples (
models
×
\times
) is correct, the problem is removed, since a weak model reaching the answer indicates that the answer is reachable without olympiad-level reasoning. A canary hit is therefore an operational signal of weak-model direct-answer solvability, applied uniformly to every candidate, rather than a per-item diagnosis of how a given answer was obtained.
Geometry exclusion.
A geometry classifier (Gemini 3.1 Pro under a binary GEOMETRY/NON-GEOMETRY prompt on the problem text) removes geometry problems, whose multi-template solutions make single-rubric grading unreliable.
Solution grading and the verification gap.
To measure the verification gap on the surviving pool we evaluate eight comparable-tier target models (Section 4.1). Each model produces one solution per problem under greedy decoding. GPT-5.4 (OpenAI, 2026) verifies whether the final answer matches the reference (answer-only accuracy). Independently, a static
rubric is generated once per problem by Gemini 3.1 Pro from problem
+
+
reference solution, before any target solution is seen, to prevent solution-conditioned drift; a triple-judge stack (GPT-5.4, Gemini 3.1 Pro, Qwen3-235B) then scores each target solution against that rubric. Under the strict aggregator a solution is graded correct iff the mean of the three judge scores exceeds
/
6.5/7
and the final answer is correct (solution-correctness accuracy). The per-problem verification gap is answer-only minus solution-correctness accuracy across the target set; the relative gap normalizes this difference by answer-only accuracy and is averaged per model (per-model-first), serving as both the construction criterion of the pipeline and the headline evaluation metric. Triple-judge calibration against
N
=
N=200
human-annotated IMO-GradingBench examples yields Pearson
r
=
r=0.820
, Cohen
κ

@

=
\kappa@5=0.677
, rising to
κ

@

=
\kappa@6.5=0.793
at the deployment cutoff (App. J).
Negative-gap residual guard.
Finally, we drop any problem whose per-problem lenient verification gap is negative, that is, where the rubric-only solution rate (mean

>
>6.5
, before the answer gate) exceeds the answer-only rate; such cases reflect grading noise or a mislabeled reference answer rather than genuine handwaving. (Under the strict aggregator the answer gate already forces a non-negative per-problem gap, so the guard operates on the more permissive lenient signal.) This yields the final HARD pools (
in Stage A,
in Stage B). Because the guard reads the target models’ per-problem outputs, the eight evaluation models are held out from the three upstream filter stages (guessability, weak canary, geometry) but do enter this final residual step; we therefore report the guard-free headline alongside so the selection-free value is explicit. The guard’s effect on the headline is small: without it the combined relative gap is
20.0\%
, with it
21.4\%
20.03\%
and
21.35\%
before rounding), a
+
+1.3
pp shift well within the bootstrap interval, so the result does not depend on the guard. Released intermediate outputs (target solutions, judge raw scores, rubrics, canary samples) are detailed in App. K.
4 Experiments
4.1 Setup
We evaluate on eight comparable-tier target models from six developers (open-weight models from 8B to 111B parameters and commercial models of undisclosed size), held out from the three filter stages (guessability, weak canary, geometry): Claude-Haiku-4.5, Claude-Sonnet-4.5, Command-A, Llama-3.1-8B, Llama-3.3-70B, Mistral-Small-3.2-24B, Nova-Pro-v1, and Qwen2.5-72B. Only one target shares a family with a grading judge (Qwen2.5-72B with Qwen3-235B) and three with a weak canary; neither overlap deflates the measured gap (App. H: the overlapping targets sit near or above the pool mean, and re-grading Qwen2.5-72B with Gemini-3.1-Pro alone leaves it essentially unchanged at
21.8\%
). Inference uses temperature
(greedy) and
max_tokens
=
\texttt{max\_tokens}=64{,}000
, except the weak canaries which use
32{,}000
(or
for GPT-3.5-turbo, the provider hard limit). All solution grading uses the triple-judge stack (GPT-5.4, Gemini-3.1-Pro, Qwen3-235B) under the strict aggregator (mean

>
/
>6.5/7
and answer correct).
4.2 Held-out evaluation: Numina-HARD-guess (
N
=
N=881
We apply the eight target models to the released benchmark Numina-HARD-guess (
N
=
N=881
), built from two disjoint runs (Stage A,
→
1{,}000\to 200
; Stage B,
→
3{,}000\to 681
), and to the same-model-set AIME control. Table 2 reports the headline relative verification gap, the per-run replication, and the easy-to-guess pool the filter removes.
Table 2: Held-out evaluation (8 comparable-tier models) with same-model-set AIME control. Relative gap is the per-model-first
ans
−
sol
/
ans
(\text{ans}-\text{sol})/\text{ans}
averaged over models, under the strict aggregator (mean of 3 judges

>
/
>6.5/7
and answer correct) with the negative-gap residual guard. AIME 1983–2024 uses stratified
N
=
N=210
(5 per year, seed
) under the same protocol. The relative gap is the mean of per-model ratios (per-model-first), not the ratio of the aggregate ans/sol columns. The bootstrap (
resamples) resamples problems, retaining all eight model outputs per sampled problem, with the model set fixed. The removed easy-to-guess pool is evaluated with the same eight models.
Pool
N
N
ans (%)
sol (%)
rel gap
95% CI
Numina-HARD-guess (combined)
\mathbf{21.4\%}
[
]
[18.2,24.6]
Stage A (run 1)
20.8\%
[
]
[15.0,27.7]
Stage B (run 2)
21.0\%
[
]
[17.4,24.4]
Easy-to-guess pool (removed)
48.9\%
AIME 1983–2024 (same 8 models)
41.7\%
[
]
[36.1,47.4]
Key findings.
On the eight held-out comparable-tier models, Numina-HARD-guess exhibits a relative verification gap of
21.4\%
(bootstrap
95\%
CI
[
]
[18.2\%,24.6\%]
), roughly half the same-model-set AIME 1983–2024 baseline of
41.74\%
; all eight models fall below the aggregate AIME baseline of
41.74\%
(Table 3). Replication. The two disjoint runs yield
20.8\%
(Stage A,
N
=
N=200
) and
21.0\%
(Stage B,
N
=
N=681
), agreeing within
pp at
×
3.4\times
scale, with the larger run tightening the bootstrap interval. Filter effect. On the same eight models, the easy-to-guess pool the filter removes has a relative gap of
48.9\%
, versus
21.4\%
on Numina-HARD-guess, a
+
+27.5
pp separation. The filter thus concentrates problems on which answer accuracy and graded solution rigor are jointly low, rather than merely selecting for raw difficulty.
4.3 Per-model held-out detail
Table 3 reports the per-model relative gap on Numina-HARD-guess. All eight models fall below the aggregate AIME relative baseline (
41.74\%
); per-model relative gaps span
15.4\%
to
24.6\%
, so no single model drives the aggregate, and excluding the lowest-answer-accuracy model (Llama-3.1-8B) leaves the aggregate essentially unchanged (
21.1\%
Table 3: Per-model verification gap on Numina-HARD-guess (
N
=
N=881
, strict aggregator
+
+
guard). All eight comparable-tier held-out models lie below the aggregate AIME relative baseline of
41.74\%
. The aggregate is the per-model-first average.
Model
ans (%)
sol (%)
abs gap (pp)
rel gap (%)
Claude-Haiku-4.5
+
+7.26
Claude-Sonnet-4.5
+
+9.42
Command-A
+
+7.04
Llama-3.1-8B
+
+1.14
Llama-3.3-70B
+
+4.54
Mistral-Small-3.2-24B
+
+9.42
Nova-Pro-v1
+
+4.88
Qwen2.5-72B
+
+5.90
Aggregate (per-model-first)
\mathbf{30.26}
\mathbf{24.06}
+
\mathbf{+6.20}
\mathbf{21.4}
4.4 AIME control
We apply only inference, answer verification, and triple-judge grading to AIME 1983–2024 (control, no filtering), using the same eight target models on a stratified subset (
N
=
N=210
, 5 per year, seed
). The same-model-set relative gap is
41.74\%
(bootstrap
95\%
CI
[
]
[36.1,47.4]
; ans
48.91\%
, sol
31.40\%
). Numina-HARD-guess (
21.4\%
) therefore carries roughly half the AIME guessability: the HARD
−
AIME difference is
pp (
95\%
CI
[
]
[13.9,26.8]
, excluding zero) and the ratio
[
]
[0.42,0.63]
), so “roughly half” is inferentially supported, not just a point comparison. Because it fixes the model set and grading protocol, the comparison isolates the pool, not the grader (AIME is an external reference anchor, not a filtered/unfiltered arm of our corpus). The contrast does not rest on AIME alone: within the same NuminaMath source, the unfiltered evaluable pool (
N
=
N=3{,}729
after decontamination) has a relative gap of
37.9\%
, which the filter lowers to
21.4\%
, a
44\%
relative reduction at fixed source. The reduction is not merely an effect of harder problems: from the easy-to-guess pool to the retained HARD pool, answer-only accuracy falls sharply (
→
42.0\%\to 30.3\%
) while graded-solution accuracy stays essentially flat (
→
23.1\%\to 24.1\%
). This is the signature of a filter that removes problems models answer without solving, not one that removes easy problems (which would also lower solution accuracy); the suppression tracks guessability, not raw difficulty.
4.5 Threshold and aggregator sensitivity
The headline uses the strict aggregator at the principled midpoint threshold mean

>
/
>6.5/7
(between rubric scores
, near-rigorous, and
, rigorous). Varying the threshold and the aggregator on Numina-HARD-guess (App. G, Table 7), the relative gap moves monotonically with the threshold but stays far below the AIME baseline (
41.74\%
) at every reasonable setting: strict mean

>
/
/
>5.5/6.0/6.5
gives
/
/
14.2\%/19.0\%/21.4\%
, and the lenient and strict aggregators differ by only
pp (lenient mean

>
>6.5
:
20.7\%
). The headline is not an artifact of the cutoff.
4.6 Robustness checks
(a) Judge calibration. The triple-judge stack agrees with human graders on
N
=
N=200
IMO-GradingBench (Luong et al., 2025) examples: Pearson
r
=
r=0.820
(bootstrap
95\%
CI
[
]
[0.77,0.87]
), Cohen
κ

@

=
\kappa@5=0.677
[
]
[0.57,0.78]
, substantial), rising to
κ

@

=
\kappa@6.5=0.793
[
]
[0.69,0.88]
) at the deployment cutoff (App. J). (b) Inter-judge agreement. Binary agreement at the
threshold is almost perfect (Fleiss
κ
=
\kappa=0.882
on Stage A,
on Stage B; App. M); the rubric score distribution is bimodal, with peaks at failure and at rigorous and a trough in the middle, and per-judge medians differ by two points, which is what motivates the ensemble (full per-judge distributions in App. M). (c) Guessability judge. Adding a second guessability judge (GPT-5.4, dual-judge consensus) leaves the result statistically unchanged: the consensus core (
N
=
N=404
) has a relative gap of
17.5\%
, with a confidence interval overlapping the single-judge headline’s (App. N). (d) Contamination. An embedding-based near-duplicate audit removed two confirmed duplicates (one of them an AIME problem), leaving the released benchmark with no near-duplicate of AIME, so the same-model-set comparison is not confounded (App. E).
4.7 External generalization to an independent benchmark
A protocol claimed to measure reasoning should behave consistently when moved to data it was not built on. To test whether the diagnosis generalizes beyond our NuminaMath construction pool, we run the identical pipeline, with no prompt or configuration changes, on the public OlympiadBench (He et al., 2024) olympiad set (text-only,
N
=
N=674
) and report the relative verification gap on the easy-to-guess pool the filter removes versus the hard-to-guess pool it retains (Table 4).
Table 4: External generalization: relative verification gap (same eight held-out models, strict aggregator
+
+
guard, per-model-first) on the public OlympiadBench olympiad set, run through the unchanged pipeline. The easy-to-guess pool the filter removes carries roughly
×
2.5\times
the gap of the retained hard-to-guess pool, with disjoint bootstrap intervals; both stay far below the same-model-set AIME baseline (
41.74\%
). Minerva (university-level STEM) is outside the olympiad scope and shown as a boundary case. Bootstrap
95\%
CI,
1{,}000
resamples, seed
Benchmark
unfiltered
easy-to-guess (removed)
hard-to-guess (kept)
CIs
OlympiadBench (in scope)
[
]
[24.3,34.1]
[
]
[7.9,16.5]
non-overlapping
Minerva (out of scope)
[
]
[5.0,17.8]
[
]
[7.5,17.1]
overlapping
The anti-guessing structure reproduces on this independent benchmark: the easy-to-guess pool carries a
29.2\%
relative gap and the retained hard-to-guess pool
11.8\%
(about
40\%
of it), bootstrap intervals disjoint, both far below the same-model-set AIME baseline (
41.74\%
). This is the same shape as our main result (easy
>
>
unfiltered
>
>
hard, the retained pool carrying under half the gap of the removed pool; cf.
>
>
48.9\%>37.9\%>21.4\%
on NuminaMath, where
37.9\%
is the unfiltered evaluable pool,
N
=
N=3{,}729
). The absolute magnitude is smaller and benchmark-dependent (OlympiadBench’s unfiltered gap is
19.1\%
vs
37.9\%
on NuminaMath), so what transfers is the qualitative separation the protocol is designed to detect, not a fixed number, which is precisely the measurement-validity property we claim. On a university-level STEM set (Minerva (Lewkowycz et al., 2022)), explicitly outside the non-geometry olympiad scope of Section 1.1, we detect no separation (
10.7\%
vs
12.2\%
, overlapping CIs); with
N
=
N=52
removed and
N
=
N=109
retained the test is underpowered, so this is not evidence of equivalence, only an absence of a detected effect where the filter is not calibrated to operate.
5 Released artifacts
We release the filtering pipeline (applicable to any olympiad-style pool), the Numina-HARD-guess benchmark (
N
=
N=881
, two disjoint runs
+
200+681
, SHA-256-deduplicated), the per-stage easy-to-guess pools, and every intermediate output (judge scores, model solutions, canary samples, generated rubrics, stage labels) at https://github.com/santiagorq2405/numina-hard-guess-benchmark, built for about
$
\$1{,}100
; format, access, and licensing are in App. A.
6 Limitations
1	1. Dataset size. N
=

N=881

is modest by construction (
∼

\sim 24\%

combined yield): only problems resistant to the full filter survive. It still exceeds GPQA Diamond (198

) and FrontierMath (
∼

\sim 300

), and the low yield itself signals the rarity of handwaving-resistant problems.

2	2. Target tier. The held-out evaluation covers comparable-tier models, the tier the filter is designed for; frontier reasoning-trained models are left to future work.

3	3. Threshold and aggregator choice. The headline metric (strict, mean
>

>6.5

) is calibrated against N
=

N=200

IMO-GradingBench (App. J: r
=

r=0.820

, κ

@

=

\kappa@5=0.677

); sensitivity analysis (Table 7) confirms the gap stays far below AIME across reasonable settings.

4	4. Scope and pool generalization. The pipeline targets non-geometry English olympiad text problems with greedy LLM inference; geometry (
∼

\sim 25\%

of candidates), multilingual, and multimodal problems are out of scope. Generalization is shown across the two disjoint NuminaMath-1.5 runs and externally on OlympiadBench (Section 4.7); extension to further corpora (Putnam, HMMT) is future work.

5	5. Closed-API + filter evasion. The pipeline uses commercial APIs (Qwen3-235B is open-weight); released canaries and rubrics enable both inspection and filter-passage optimization, mitigated via periodic refresh and a private holdout (future work).

7 Conclusion
Answer-only accuracy precisely measures the wrong construct on olympiad math. We make the failure explicit through the per-problem verification gap and give a simple, low-cost protocol whose grader is human-calibrated (
r
=
r=0.820
) and which reports its own uncertainty. On Numina-HARD-guess (
N
=
N=881
), eight held-out comparable-tier models show a relative verification gap of
21.4\%
[
], roughly half the same-model-set AIME baseline of
41.74\%
, and the same structure reproduces on the independent OlympiadBench pool. The pipeline is algorithmic and reproducible at

∼
$
\sim\$1{,}100
, replacing manual expert curation. The verification gap is a template beyond math: wherever a cheap proxy (final-answer match, passing tests) can diverge from an expensive gold standard (rigorous derivation, code review), the same construction measures the divergence.
