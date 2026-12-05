# 原文存档｜Rubric Semantics or Numerical Priors? Auditing Scale-Direction Bias in LLM Judges

> 来源：arXiv:2611.25588v1（cs.CL）　｜　日期：2026-11-19
> 原文链接：https://arxiv.org/abs/2611.25588
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Recent benchmark evaluations increasingly rely on Large Language Models (LLMs) as automatic judges. This paradigm assumes LLMs evaluate based on the rubric’s semantic meaning rather than its numeric scale. We question this assumption by introducing semantic faithfulness: the principle that semantically equivalent rubrics must yield consistent scores. To quantify this, we propose a scale-reversal probe that inverts score anchors without altering evaluation criteria. Furthermore, we introduce floor normalization to calibrate reversal disagreement against intrinsic model variability, enabling fair cross-model comparisons. Experiments across five meta-evaluation benchmarks with seven diverse LLM judges spanning open-weight and proprietary models reveal widespread violations of semantic faithfulness, showing that raw reversal agreement alone is misleading. Finally, we demonstrate that bidirectional anchor averaging reduces dependence on any single anchor direction without compromising alignment with human judgments. Our findings emphasize that trustworthy LLM judges must reliably follow rubric semantics, not just correlate with human ratings.

$\dagger$$\dagger$footnotetext: Corresponding author.

Figure 1: Semantic faithfulness under scale reversal (schematic). The two rubrics are identical except for their numerical encoding: “5 = Excellent” becomes “1 = Excellent”. (A) A rubric-driven judge follows the anchor semantics and flips the number it emits, giving the same score after remapping. (B) An anchor-driven judge keeps the same number regardless of what the anchor means, so the same response is graded differently depending only on score direction.
1 Introduction
Large language models (LLMs) have emerged as the prevailing standard for evaluating open-ended text generation. Unlike traditional reference-based metrics, such as ROUGE and BERTScore (Lin, 2004; Zhang et al., 2019; Sellam et al., 2020), which require often-unavailable gold references and struggle to capture nuanced quality, the LLM-as-a-Judge paradigm scales evaluation by prompting models to assign ordinal scores based on qualitative rubrics.
Despite this utility, LLM evaluators suffer from well-documented vulnerabilities, including position and verbosity biases (Zheng et al., 2023). Furthermore, while existing meta-evaluations predominantly focus on alignment with human preferences, they often overlook a foundational assumption of rubric-based assessment: numerical labels should function strictly as arbitrary indices for qualitative descriptors. A robust judge must evaluate the underlying criteria consistently, irrespective of how the numerical scale is mapped. To systematically evaluate whether an LLM judge exhibits semantic faithfulness, which we operationalize here through the criterion of numerical encoding invariance, we introduce scale reversal as a diagnostic probe and quantify the resulting bias using the floor-normalized reversal deficit. If a model fails to maintain this invariance, it exposes a superficial reliance on numerical anchors rather than a true comprehension of the rubric, fundamentally undermining the validity of the evaluation.
Under our scale reversal probe, we invert the standard numerical mapping, such as assigning a score of one to the highest quality instead of five, while preserving the textual criteria. An invariant judge adapts its output to the newly assigned integer, yielding an identical evaluation upon remapping. However, raw disagreement under scale reversal is an insufficient metric because LLM judges exhibit intrinsic decoding variance, even under deterministic settings. Raw reversal agreement is often entangled with a model’s baseline self-reproduction capability, which can incorrectly rank judge reliability. The floor-normalized reversal deficit resolves this by calibrating the reversal discrepancy against the model’s test-retest consistency, effectively isolating genuine encoding bias from inherent generation noise.
We apply this framework to audit seven LLM judges across five meta-evaluation benchmarks. Furthermore, we introduce bidirectional anchor averaging to reduce reliance on choosing a single scale direction and evaluate its alignment with human judgments and ground-truth labels. In summary, our contributions are threefold. First, we formalize the taxonomy of semantic faithfulness via numerical encoding invariance, measured by the floor-normalized reversal deficit under a controlled scale reversal probe. Second, we demonstrate that floor normalization is essential to decouple numerical encoding bias from intrinsic decoding variance, correcting the misidentification of robust judges caused by raw agreement metrics. Third, we provide a comprehensive audit identifying where LLMs fail to generalize beyond numerical anchors, and we introduce bidirectional anchor averaging as a complementary inference-time remedy when evaluations can be scored in both directions.
2 Related Work
2.1 LLMs as Automatic Judges
Large language models have become the dominant paradigm for automatic evaluation across a wide range of NLP tasks. Compared with traditional reference-based metrics such as ROUGE (Lin, 2004), BERTScore (Zhang et al., 2019), and BLEURT (Sellam et al., 2020), LLM judges provide greater flexibility by evaluating outputs directly from natural-language instructions and rubrics (Zheng et al., 2023; Gu et al., 2024). This paradigm has been widely adopted for benchmarking open-ended generation, instruction following, dialogue, and summarization, where reference-based metrics are often insufficient. LLM judges underpin public leaderboards and benchmarks.
2.2 Reliability of LLM Judges
Despite their success, recent work has identified numerous sources of bias in LLM-based evaluation. Existing studies have reported position bias, verbosity bias, self-enhancement bias, and preference instability under different prompt formulations (Zheng et al., 2023; Chen et al., 2024; Ye et al., 2025). Other work has investigated calibration (Liu et al., 2024), consistency (Stureborg et al., 2024; Haldar and Hockenmaier, 2025), and agreement with human annotators (Liu et al., 2023; Thakur et al., 2025), demonstrating that evaluation quality depends on prompt design, model choice, and inference settings. These studies motivate evaluating both agreement with external judgments and sensitivity to scoring-prompt design.
Scoring biases associated with rubric order, score IDs, and reference-answer scores have also been investigated (Li et al., 2026). Latent numerical preferences estimated through random-number generation, including task-conditioned prompts, have been used to calibrate score-token probabilities (Asato et al., 2026). Our study complements these approaches by reversing the mapping between numerical scores and semantic anchors, remapping the outputs to a common scale, and comparing cross-direction disagreement with repeated judgments under an unchanged encoding. This provides a behavioral audit of scale-direction sensitivity relative to repeatability.
2.3 Meta-Evaluation of Automatic Evaluation
Meta-evaluation studies assess the reliability of evaluation methods rather than the quality of generated outputs (Deutsch et al., 2022a). Prior work typically measures agreement with human judgments (Mathur et al., 2020; Lee et al., 2023), inter-annotator consistency, or system-level rank correlation across evaluation metrics (Deutsch et al., 2022b; Deutsch et al., 2021). While these analyses quantify overall evaluation quality, they implicitly assume that the semantics of the evaluation rubric are faithfully followed by the evaluator. In contrast, we introduce semantic faithfulness, which asks whether semantically equivalent rubric formulations lead to equivalent judgments. Our work therefore complements existing meta-evaluation by assessing robustness to semantically invariant changes in rubric encoding against a same-direction repeatability baseline.
3 Methodology
3.1 Semantic Faithfulness via Scale Reversal
We investigate the semantic faithfulness of LLM judges: the extent to which they rely on qualitative rubric descriptions rather than superficial numerical labels. Existing frameworks assume discrete scores merely index semantic categories, implying that rubrics differing only in numeric mapping should yield equivalent evaluations.
To test this assumption, we introduce Scale Reversal as a diagnostic probe. Given a standard ordinal scale
{
s
min
…
s
max
}
\{s_{\min},\dots,s_{\max}\}
where higher values denote superior quality, we construct a semantically isomorphic rubric by reversing the numeric-to-text alignment. For example, a standard anchor of “5 = Excellent” is transposed to “1 = Excellent”, while all underlying evaluation criteria are strictly preserved.
Let
s
n
s^{\mathrm{n}}
and
s
r
s^{\mathrm{r}}
be the scores predicted under the standard and reversed rubrics, respectively. To make them strictly comparable, we project the reversed score back to the standard scale to obtain a remapped score
s
~
r
\tilde{s}^{\mathrm{r}}
, as defined in Equation 1:

s
~
r
=
s
min
+
s
max
−
s
r
\tilde{s}^{\mathrm{r}}=(s_{\min}+s_{\max})-s^{\mathrm{r}}

For a standard 5-point scale, Equation 1 simplifies to
−
s
r
6-s^{\mathrm{r}}
If an LLM judge follows rubric semantics, reversal should change the number it emits but not the judgment behind that number: a response the judge considers excellent receives the top anchor under either rubric, which is
s
max
s_{\max}
on the standard scale and
s
min
s_{\min}
on the reversed one. Systematic disagreement indicates that the judge is influenced by the numerical representation of the rubric, revealing scale-direction bias rather than purely semantic reasoning.
3.2 Floor Normalization
Observed disagreements under scale reversal cannot be exclusively attributed to semantic bias, as LLM judges inherently demonstrate variance even with deterministic decoding. An evaluator lacking test–retest reliability will naturally yield lower agreement rates, irrespective of the scale’s orientation.
Rather than attempting a causal decomposition of semantic and stochastic effects, the deficit should be interpreted as excess reversal sensitivity relative to repeated normal evaluation. To quantify this, we propose floor normalization. Specifically, we conduct a secondary evaluation using the standard rubric (normal2) and define two exact-match agreement metrics across the evaluated instances:
•	• Flip agreement (A
flip

A_{\mathrm{flip}}

): The proportion of instances where the standard prediction matches the remapped reversed prediction.

•	• Floor agreement (A
floor

A_{\mathrm{floor}}

): The baseline consistency, representing the agreement rate between two independent runs under the identical standard rubric.

To quantify the semantic bias that persists beyond the evaluator’s inherent instability, we compute the difference between these two agreement rates, denoted as
Δ
exact
\Delta_{\mathrm{exact}}
in Equation 2:

Δ
exact
=
A
floor
−
A
flip
\Delta_{\mathrm{exact}}=A_{\mathrm{floor}}-A_{\mathrm{flip}}.

As formulated in Equation 2,
Δ
exact
\Delta_{\mathrm{exact}}
isolates the impact of score directionality; a larger value signifies a greater sensitivity to the scale orientation. Consequently, we determine that a divergence reflects authentic scale-direction bias only if
Δ
exact
\Delta_{\mathrm{exact}}
strictly exceeds a calibrated tolerance margin
ε
\varepsilon
(refer to Appendix A for calibration details).
We also assess sensitivity to the choice of repeat baseline by adding a second reversed pass. Appendix B.1 defines the four scoring conditions, and Appendix B.2 compares normal-repeat and reversed-repeat agreement with cross-direction agreement on the same observations.
3.3 Leaderboard Dependence and Bidirectional Anchor Averaging
Although instance-level semantic bias is evident, its impact on aggregated leaderboards requires formal quantification. To assess sensitivity to anchor direction, Equation 3 defines
τ
dir
\tau_{\mathrm{dir}}
as the system-level Kendall’s
τ
b
\tau_{b}
correlation between rankings derived from standard (
s
¯
n
\bar{s}^{\mathrm{n}}
) and remapped reversed (
s
~
¯
r
\bar{\tilde{s}}^{\mathrm{r}}
) mean scores:

τ
dir
=
τ
⁡
s
¯
n
s
~
¯
r
\tau_{\mathrm{dir}}=\tau\!\left(\bar{s}^{\mathrm{n}},\,\bar{\tilde{s}}^{\mathrm{r}}\right)

A
τ
dir
<
\tau_{\mathrm{dir}}<1
indicates that the leaderboard changes depending on the chosen anchor direction, forcing an arbitrary choice of scale. While bounded by the judge’s intrinsic reproducibility, this metric highlights a raw directional disagreement rather than definitive distortion.
To reduce reliance on choosing a single scale direction, we propose bidirectional anchor averaging: the mean of the standard score and the reversed score remapped to the standard scale. This inference-time adjustment combines both directions without changing the judge model and requires one additional scoring pass. It does not assume that the errors induced by the two encodings are equal and opposite.
We assess the effect of averaging on alignment with human ground truth using item- and system-level rank correlations (
τ
item
τ
sys
\tau_{\mathrm{item}},\tau_{\mathrm{sys}}
) for graded ratings and verdict match rates for pairwise setups. These comparisons evaluate its empirical utility rather than assuming that averaging preserves reliability in every setting.
4 Experimental Setup
4.1 Evaluation Benchmarks
We implement the reversal probe across five meta-evaluation benchmarks. To confirm that the observed effects are not merely artifacts of specific evaluation formats, we utilize the originally published system outputs and reference labels while diversifying the rubric structures from fixed to instance-specific, as well as varying the scale lengths between five-point and ten-point ranges. We classify these benchmarks into two distinct groups based on their ground-truth formats.
•	• Benchmarks with Graded Human Ratings: SummEval (Fabbri et al., 2021) evaluates 1,600 summaries for coherence, consistency, and relevance using a fixed five-point scale. We construct our probe for this dataset by inverting only the semantic anchors, such as mapping the highest score to the lowest semantic rating and vice versa. Furthermore, BiGGen-Bench (Kim et al., 2024) assesses 2,780 responses through instance-specific rubrics. In this case, we apply the reversal process by permuting solely the semantic descriptions associated with each specific score.

•	• Benchmarks with Pairwise Ground Truth: MT-Bench (Zheng et al., 2023) measures 960 multi-turn responses against expert preferences using a ten-point scale. Additionally, JudgeBench (Tan et al., 2024) evaluates objective correctness by providing 620 response pairs wherein exactly one response is verifiably true. Finally, RewardBench (Lambert et al., 2025) measures human preference and safety across 800 response pairs, strictly excluding any subsets that overlap with MT-Bench. For all datasets within this category, responses are scored individually prior to deriving a final pairwise verdict.

4.2 Judge Models
To investigate whether semantic faithfulness generalizes across architectures and scales, we evaluate a diverse suite of instruction-tuned LLM judges encompassing various model families, parameter counts, and accessibility types, including both open-weight models and proprietary APIs.
For the open-weight models, we evaluate Gemma-4-31B-it, Qwen3.5-27B11 1 https://huggingface.co/Qwen/Qwen3.5-27B, Qwen3.5-122B-A10B22 2 https://huggingface.co/Qwen/Qwen3.5-122B-A10B, and gpt-oss-120B (Team et al., 2026; Agarwal et al., 2025) at full scale across all five benchmarks. Spanning three distinct families, these models confirm that the observed effects are intrinsic to the judges rather than data artifacts. To reflect real-world evaluation pipelines, we also include three proprietary API models: gpt-4o-mini, gpt-5-mini and gpt-5.4 (Hurst et al., 2024; Singh et al., 2025), the latter being a reasoning model that utilizes inference-time computation.
To minimize stochastic variability, all seven judges employ greedy decoding by setting the temperature to
. Open-weight models are served using vLLM (Kwon et al., 2023), while API models are queried via standard endpoints. Full prompt templates are provided in Appendix C.
4.3 Evaluation Protocol
Each judge evaluates every example under three conditions:
•	• Normal: evaluation using the original rubric.

•	• Reversed: evaluation using the scale-reversed rubric.

•	• Normal2: a repeated evaluation using the original rubric for estimating intrinsic test–retest consistency.

SummEval
BiGGen-Bench
MT-Bench (
JudgeBench
RewardBench
Judge
A
flip
A_{\mathrm{flip}}
A
floor
A_{\mathrm{floor}}
Δ
\Delta
A
flip
A_{\mathrm{flip}}
A
floor
A_{\mathrm{floor}}
Δ
\Delta
A
flip
A_{\mathrm{flip}}
A
floor
A_{\mathrm{floor}}
Δ
\Delta
A
flip
A_{\mathrm{flip}}
A
floor
A_{\mathrm{floor}}
Δ
\Delta
A
flip
A_{\mathrm{flip}}
A
floor
A_{\mathrm{floor}}
Δ
\Delta
Gemma-4-31B

[
+
+
]
[+0.157,\,+0.181]
[
+
+
]
[+0.108,\,+0.138]
[
+
+
]
[+0.293,\,+0.371]
[
+
+
]
[+0.116,\,+0.165]
[
+
+
]
[+0.201,\,+0.243]
gpt-oss-120B

[
+
+
]
[+0.062,\,+0.091]
[
+
+
]
[+0.028,\,+0.061]
[
+
+
]
[+0.091,\,+0.160]
[
−
+
]
[-0.002,\,+0.045]
[
+
+
]
[+0.057,\,+0.105]
Qwen3.5-122B

[
+
+
]
[+0.037,\,+0.061]
[
+
+
]
[+0.048,\,+0.080]
[
+
+
]
[+0.115,\,+0.184]
[
−
+
]
[-0.012,\,+0.035]
[
+
+
]
[+0.039,\,+0.087]
Qwen3.5-27B

[
+
+
]
[+0.013,\,+0.039]
[
+
+
]
[+0.037,\,+0.068]
[
+
+
]
[+0.085,\,+0.157]
[
+
+
]
[+0.018,\,+0.071]
[
+
+
]
[+0.020,\,+0.069]
gpt-4o-mini

[
+
+
]
[+0.211,\,+0.288]
[
+
+
]
[+0.142,\,+0.350]
[
+
+
]
[+0.194,\,+0.350]
[
+
+
]
[+0.054,\,+0.273]
[
−
+
]
[-0.033,\,+0.150]
gpt-5-mini

[
+
+
]
[+0.022,\,+0.062]
[
−
+
]
[-0.075,\,+0.100]
[
−
+
]
[-0.017,\,+0.155]
[
−
+
]
[-0.100,\,+0.133]
[
+
+
]
[+0.000,\,+0.233]
gpt-5.4

[
+
+
]
[+0.024,\,+0.061]
[
−
+
]
[-0.025,\,+0.100]
[
+
+
]
[+0.072,\,+0.239]
[
−
+
]
[-0.117,\,+0.100]
[
−
+
]
[-0.100,\,+0.133]
Table 1: Item-level semantic faithfulness measured by floor-normalized agreement deficit
Δ
\Delta
. Positive values indicate disagreement induced by scale reversal beyond baseline reproducibility. Bracketed values denote 95% bootstrap intervals based on 2,000 resamples. Boldface indicates the largest deficit per benchmark. Due to varying score scales, where MT-Bench uses a 1 to 10 scale and others use 1 to 5, deficits are only comparable within each benchmark. Bootstrap details and ranking-level deficits are provided in Appendix D.
From these three passes we compute the flip agreement (
A
flip
A_{\mathrm{flip}}
), floor agreement (
A
floor
A_{\mathrm{floor}}
) and item-level deficit (
Δ
exact
\Delta_{\mathrm{exact}}
) defined in Section 3. Unless otherwise specified, all reported statistics are computed over the intersection of instances successfully evaluated under all three conditions.
The supplementary analyses use distinct protocols and complete-case sets. The four-pass repeatability and utility analyses use normal, normal2, reversed, and reversed2, with their own inclusion rules (Appendix B). These supplementary observations are not pooled into the original three-pass diagnostic tables.
5 Results
Our experiments address four research questions (RQ):
•	• RQ1. Do LLM judges faithfully follow rubric semantics?

•	• RQ2. How can semantic faithfulness be measured reliably?

•	• RQ3. Where do violations of semantic faithfulness concentrate?

•	• RQ4. Can violations of semantic faithfulness be mitigated?

5.1 RQ1: Do LLM Judges Faithfully Follow Rubric Semantics?
The results provide consistent evidence that current LLM judges are sensitive to the numerical encoding of rubric semantics. We investigate this through scale reversal by renumbering rubric levels while maintaining their semantic definitions. When remapped to the original scale, any disagreement surpassing the judge’s inherent decoding noise provides behavioral evidence that numerical encoding influences judgments beyond the rubric’s stated semantic mapping. We define a violation as a drop in agreement exceeding a 0.02 consistency threshold. Appendix A grounds this threshold in the baseline disagreement observed between two identical passes. Table 1 reveals non-negative deficits across all 35 judge-benchmark configurations. Strictly positive deficits appear in 34 configurations, with 30 exceeding the threshold. This confirms that standard forward-anchored scores do not purely reflect rubric semantics, which fundamentally challenges their reliability.
Our analysis isolates the reversal effect by using a repeated pass from the same judge as a baseline. This properly subtracts decoding noise, which is an essential correction given that baseline agreements range broadly from 0.643 to 0.977. These deficits are statistically robust, and 25 cases exceed the threshold with confidence intervals strictly above zero. Appendix D outlines the corresponding bootstrap procedure. The remaining cases are mostly concentrated in JudgeBench, which yields the smallest overall deficits. Because exact-match agreement naturally degrades with more score categories, we restrict magnitude comparisons to within individual benchmarks. Furthermore, evaluating MT-Bench on its native ten-point scale verifies that this vulnerability extends beyond standard five-point encodings.
While the severity varies, no tested judge is fully immune. Deficits exhibit significant variance within individual benchmarks. Ranges span from
to
on SummEval,
to
on BiGGen-Bench, and
to
on RewardBench. The deficit ranges for JudgeBench and MT-Bench are
to
and
to
, respectively. Among open-weight models, Gemma-4-31B consistently produces the largest deficits. Scaling up the model size does not mitigate this issue. The 122-billion parameter Qwen3.5 model demonstrates larger deficits than its 27-billion parameter counterpart on four of the five benchmarks. Proprietary models share this vulnerability, with gpt-4o-mini recording the highest deficit among all judges on SummEval, BiGGen-Bench, and JudgeBench.
5.2 RQ2: How Can Semantic Faithfulness Be Measured Reliably?
An intuitive baseline for evaluating semantic faithfulness is the raw agreement between original and reversed assessments, denoted as
A
flip
A_{\mathrm{flip}}
. However, as illustrated in Figure 2, relying exclusively on this raw metric is insufficient because it is heavily distorted by the inherent reproducibility of the individual judges.
The comparison between Gemma-4-31B and gpt-5.4 on the SummEval benchmark clearly demonstrates this limitation. The raw metric fails to differentiate the two judges, which achieve flip agreements of 0.808 and 0.819, representing the two highest values on this benchmark. Their respective performance floors, however, diverge significantly. Gemma-4-31B replicates its own scores almost perfectly with a floor agreement of 0.977, whereas gpt-5.4 reaches a floor of only 0.862. Consequently, the reversal process incurs a deficit of 0.169 for Gemma-4-31B compared to a mere 0.042 for gpt-5.4. This fourfold difference in performance degradation is entirely obscured by the raw agreement metric. When ranked by
A
flip
A_{\mathrm{flip}}
, Gemma-4-31B appears as the second most robust of the seven judges, but when evaluated using the floor-normalized deficit, it falls to the sixth position. Furthermore, gpt-oss-120B illustrates this phenomenon from an alternative perspective. It exhibits a substantially lower raw agreement of 0.705 paired with a reduced floor score of 0.782, yielding a deficit of 0.077, which is less than half the magnitude of the deficit observed for Gemma-4-31B.

Figure 2: Judge performance on SummEval.
A
flip
A_{\mathrm{flip}}
is the agreement between the
normal
\mathrm{normal}
and reoriented
reversed
\mathrm{reversed}
passes.
A
floor
A_{\mathrm{floor}}
is the agreement between the
normal
\mathrm{normal}
and
normal2
\mathrm{normal2}
passes. The bracket joining the bars indicates the deficit
Δ
exact
\Delta_{\mathrm{exact}}
, which is used to sort the judges. Error bars denote
95\%
cluster bootstrap intervals. While
A
flip
A_{\mathrm{flip}}
alone puts Gemma-4-31B and gpt-5.4 within
of each other, their deficits differ fourfold when measured against their own floors.

Figure 3: Floor-normalized deficit, denoted as
Δ
exact
\Delta_{\mathrm{exact}}
, across judges on SummEval and BiGGen-Bench. We include these two benchmarks because their rubrics isolate specific evaluation criteria, unlike other benchmarks that are partitioned by task domain. Columns are sorted by mean deficit, with asterisks indicating values exceeding
ε
=
\varepsilon=0.02
. Both panels share a color scale and a 1 to 5 scoring range, displaying three of the four dimensions for SummEval.
This discrepancy extends beyond the SummEval dataset. Across four of the five audited benchmarks, the judge demonstrating the highest raw agreement does not correspond to the judge with the smallest deficit. On MT-Bench, these two ranking orderings invert completely. Specifically, Gemma-4-31B leads in raw agreement with a score of 0.623, yet it simultaneously records the largest deficit among all judges at 0.333. Therefore, interpreting raw agreement as a direct proxy for robustness fundamentally misguides the analytical conclusions across the majority of our evaluations.
These findings collectively establish that semantic faithfulness cannot be reliably measured using raw reversal agreement alone. Rather, the evaluation metric must be explicitly calibrated against the baseline reproducibility of each individual judge. The application of floor normalization fulfills this essential calibration requirement, yielding a deficit measure that facilitates equitable and robust comparisons among judges exhibiting varying degrees of intrinsic consistency.
The reversed-repeat check in Appendix B.2 examines whether this diagnostic depends on using only the normal-repeat baseline. On the shared four-pass GPT-4o-mini/SummEval subset, normal-repeat, reversed-repeat, and cross-direction agreement are 90.23%, 86.62%, and 65.04%, respectively. Averaging the two repeat baselines reduces the deficit from 25.19 to 23.39 pp. Thus, excess cross-direction disagreement remains on this subset, although the deficit depends on the chosen repeat baseline and is not a causal decomposition.
5.3 RQ3: Where Do Violations of Semantic Faithfulness Concentrate?
Benchmarks with rubrics structured into explicit categories allow us to trace evaluation deficits back to their underlying criteria. Out of the five benchmarks evaluated, only SummEval and BiGGen-Bench exhibit this property. Specifically, SummEval evaluates all instances against fixed dimensions, and BiGGen-Bench employs instance-specific rubrics annotated with targeted capabilities. Consequently, both benchmarks group results based on the specific qualities the judge assesses. We exclude the remaining three benchmarks from this analysis because they utilize a single overarching criterion and categorize items merely by subject matter. Figure 3 illustrates the observed deficit for each judge across SummEval and BiGGen-Bench.
Judge
τ
dir
\tau_{\mathrm{dir}}
τ
item
\tau_{\mathrm{item}}
Δ

τ
item
\Delta\tau_{\mathrm{item}}

normal
→
\rightarrow
avg

SummEval
Gemma-4-31B
→
0.394\rightarrow 0.408
+0.015
gpt-oss-120B
→
0.351\rightarrow 0.370
+0.019
Qwen3.5-122B
→
0.348\rightarrow 0.369
+0.021
Qwen3.5-27B
→
0.352\rightarrow 0.371
+0.019
gpt-4o-mini
→
0.260\rightarrow 0.270
+0.010
gpt-5-mini
→
0.364\rightarrow 0.382
+0.018
gpt-5.4
→
0.331\rightarrow 0.330
−
BiGGen-Bench
Gemma-4-31B
→
0.380\rightarrow 0.383
+0.003
gpt-oss-120B
→
0.363\rightarrow 0.377
+0.013
Qwen3.5-122B
→
0.384\rightarrow 0.397
+0.013
Qwen3.5-27B
→
0.389\rightarrow 0.398
+0.009
gpt-4o-mini
→
0.316\rightarrow 0.356
+0.040
gpt-5-mini
→
0.338\rightarrow 0.354
+0.016
gpt-5.4
→
0.377\rightarrow 0.391
+0.014
Table 2: Mitigating violations of semantic faithfulness through bidirectional anchor averaging.
τ
dir
\tau_{\mathrm{dir}}
measures leaderboard consistency between the two anchor directions, a value below
meaning the leaderboard depends on which direction is used;
τ
item
\tau_{\mathrm{item}}
reports agreement with human judgments before and after averaging. This analysis requires human ratings and is therefore run on SummEval and on BiGGen-Bench.
The two panels demonstrate a largely consistent pattern regarding the fragility of LLM-based judging. On SummEval, six of the seven judges place their largest deficit in coherence or relevance and their smallest in consistency. The sole exception is gpt-5.4, where consistency is instead the most affected dimension at a positive margin of 0.087. Consistency also supplies three of the four cells falling within the
ε
\varepsilon
threshold, showing a positive 0.018 and a positive 0.004 for the two Qwen judges, and a negative 0.014 for gpt-5-mini. Similarly, on BiGGen-Bench, theory-of-mind ranks among the three most impacted capabilities for six of the seven judges and is the primary source of deficit for three of them. The exception to this trend is gpt-5-mini, where the capability shows a negative margin of 0.083. Conversely, capabilities falling within the
ε
\varepsilon
margin, such as instruction-following for gpt-oss-120B and grounding for Qwen3.5-27B, are among the least affected.
This pattern suggests that evaluation criteria are more robust when they can be grounded in an external reference. Consistency demonstrates this by verifying whether a summary’s claims are entailed by the source text. Grounding, the least affected capability on BiGGen-Bench at a mean positive deviation of 0.040, applies a similar verification for the response as a whole. In contrast, criteria like theory-of-mind, coherence, and relevance require a holistic judgment of the response, which forces the model to dynamically construct its own evaluation standard. We present this view as an interpretative hypothesis rather than a definitive mechanism, given that it explains the extreme cases but fails to account for the entire ranking. For instance, safety is the second most affected capability overall despite resting on comparatively explicit criteria. Additionally, reasoning remains relatively robust despite requiring open-ended inference. Pinpointing the exact causal properties would require rewriting the rubrics while strictly holding the underlying tasks constant.
Judge
Accuracy
Δ
\Delta
[95% CI]

normal
→
\rightarrow
avg

MT-Bench
Gemma-4-31B
→
0.789\rightarrow 0.796
+
+0.007
[
+
+0.002
+
+0.014
]
gpt-oss-120B
→
0.800\rightarrow 0.806
+
+0.007
[
−
+
+0.016
]
Qwen3.5-122B
→
0.796\rightarrow 0.803
+
+0.007
[
−
+
+0.015
]
Qwen3.5-27B
→
0.807\rightarrow 0.813
+
+0.006
[
−
+
+0.015
]
gpt-4o-mini
→
0.732\rightarrow 0.732
+
+0.000
[
−
+
+0.027
]
gpt-5-mini
→
0.773\rightarrow 0.774
+
+0.001
[
−
+
+0.016
]
gpt-5.4
→
0.796\rightarrow 0.794
−
[
−
+
+0.011
]
JudgeBench
Gemma-4-31B
→
0.816\rightarrow 0.844
+
+0.029
[
+
+0.017
+
+0.040
]
gpt-oss-120B
→
0.818\rightarrow 0.836
+
+0.018
[
+
+0.003
+
+0.032
]
Qwen3.5-122B
→
0.868\rightarrow 0.883
+
+0.015
[
+
+0.001
+
+0.030
]
Qwen3.5-27B
→
0.879\rightarrow 0.899
+
+0.021
[
+
+0.007
+
+0.033
]
gpt-4o-mini
→
0.593\rightarrow 0.574
−
[
−
+
+0.037
]
gpt-5-mini
→
1.000\rightarrow 1.000
+
+0.000
[
+
+0.000
+
+0.000
]
gpt-5.4
→
0.867\rightarrow 0.883
+
+0.017
[
−
+
+0.083
]
RewardBench
Gemma-4-31B
→
0.828\rightarrow 0.859
+
+0.031
[
+
+0.021
+
+0.040
]
gpt-oss-120B
→
0.852\rightarrow 0.885
+
+0.033
[
+
+0.022
+
+0.045
]
Qwen3.5-122B
→
0.835\rightarrow 0.861
+
+0.026
[
+
+0.015
+
+0.037
]
Qwen3.5-27B
→
0.825\rightarrow 0.851
+
+0.025
[
+
+0.014
+
+0.037
]
gpt-4o-mini
→
0.533\rightarrow 0.567
+
+0.033
[
−
+
+0.100
]
gpt-5-mini
→
0.650\rightarrow 0.683
+
+0.033
[
+
+0.000
+
+0.083
]
gpt-5.4
→
0.667\rightarrow 0.683
+
+0.017
[
+
+0.000
+
+0.050
]
Table 3: Accuracy measures agreement with the benchmark labels. We report the performance shift from a single evaluation pass (normal) to a two-direction average (avg). Ties are retained to ensure consistent denominators, as averaging inherently reduces tie rates. 95% CIs are computed via question-level cluster bootstrapping (2,000 resamples), accounting for multiple comparisons per MT-Bench prompt.
5.4 RQ4: Can Violations of Semantic Faithfulness Be Mitigated?
Having established that all evaluated judges exhibit compromised semantic faithfulness, we investigate mitigating this deficiency during inference. To compare averaging methods at equal pass counts, we provide analyses with same-direction two-pass controls in Appendix B.
Table 2 demonstrates that bidirectional anchor averaging improves semantic robustness while maintaining human alignment. Relying on a single anchor direction arbitrarily restricts the leaderboard. For instance,
τ
dir
\tau_{\mathrm{dir}}
is strictly less than 1 across all judges on SummEval, meaning the forward and reverse directions produce divergent rankings. We do not interpret
τ
dir
\tau_{\mathrm{dir}}
independently as definitive proof of ranking distortion, as it is constrained by the inherent reproducibility of the judge. The floor-normalized ranking-level deficit detailed in Appendix D clarifies this effect. This distortion is substantial when the metric drops significantly, declining to 0.286 for gpt-4o-mini on BiGGen-Bench. On this benchmark, the top-performing system changes based on the anchor direction for two of the seven judges. Averaging scores from both directions reduces reliance on choosing a single scale direction.
We observe enhanced item-level agreement with human annotations in thirteen of fourteen configurations. The sole exception is gpt-5.4 on SummEval, which exhibits a negligible decrease of
. On BiGGen-Bench, improvements for Gemma-4-31B by
, gpt-5.4 by
, gpt-5-mini by
, and gpt-4o-mini by
yield confidence intervals that include zero. The intervals for the remaining nine configurations strictly exclude zero, as further detailed in Appendix D. Crucially, these enhancements preserve system-level agreement because the confidence intervals for
Δ

τ
sys
\Delta\tau_{\mathrm{sys}}
consistently encompass zero.
Table 3 evaluates bidirectional averaging on the three pairwise benchmarks. Relative to a single normal pass, accuracy increases in 17 of 21 judge–benchmark settings, remains unchanged in two, and decreases in two. Nine improvements have 95% confidence intervals entirely above zero. All four open-weight judges improve on JudgeBench and RewardBench, with intervals excluding zero, whereas on MT-Bench only Gemma-4-31B has an interval entirely above zero. These results show that bidirectional averaging often improves agreement with benchmark labels, although the gains vary across judges and benchmarks.
6 Conclusion
We introduced semantic faithfulness, a property that measures whether LLM judges follow the semantic meaning of evaluation rubrics rather than their numerical encoding. To probe this property, we proposed a simple scale-reversal protocol together with floor normalization, which contextualizes reversal sensitivity against intrinsic test–retest variability. Experiments on five meta-evaluation benchmarks show that all evaluated judges exhibit violations of semantic faithfulness, although the severity varies substantially across models. We further demonstrated that bidirectional anchor averaging effectively mitigates this failure mode while preserving agreement with human judgments. We hope our findings encourage future work to evaluate not only whether LLM judges agree with humans, but also whether they faithfully follow the rubrics they are given.
Limitations
Our study has several limitations. First, we evaluate seven LLM judges: four open-weight models and three proprietary API models. Although we cover seven judges across open-weight and proprietary families, our conclusions remain limited to the evaluated model versions and API configurations. Second, our experimental design alters the rating scale length but restricts the scale type to integer ordinal scores with discrete semantic anchors. Our framework reverses this encoding and calibrates the resulting disagreement against the baseline floor of the judge. Although this methodology may extend to other semantic scoring schemes, further research is needed for continuous scores, binary verdicts, and native side-by-side protocols. In our current pairwise benchmarks, the judge still evaluates responses independently before deriving a final verdict.
Finally, bidirectional anchor averaging reduces reliance on choosing a single scale direction but doubles the inference cost by requiring two scoring passes per item. When this computational overhead is prohibitive, our floor-normalized audit provides a practical alternative to identify a reliable judge under a single direction. However, this audit merely indicates reliability without removing the inherent directional bias.
Ethical considerations
This work analyzes the reliability of automatic evaluation systems and does not introduce new methods for generating harmful content. All experiments are conducted using publicly available benchmarks, open-weight models, and commercial APIs. We do not collect or annotate new human data, and no personally identifiable information is involved. We believe that improving the semantic faithfulness of LLM judges contributes to more transparent and trustworthy automatic evaluation practices.
Acknowledgement
This work was supported by Korea Internet & Security Agency(KISA) grant funded by the Korea government(PIPC) (No.RS-2026-25526342, Development of Technologies for Preventing Sensitive Information Inference and Risk Assessment in Foundation Model Operations). This work was also supported by the National Research Foundation of Korea(NRF) grant funded by the Korea government(MSIT) (RS-2026-25483747). In addition, this research was supported by Culture, Sports and Tourism R&D Program through the Korea Creative Content Agency grant funded by the Ministry of Culture, Sports and Tourism in 2026 (Project Name: Develop AI agent technology to connect knowledge through public cultural facility-based discussion and communication, Project Number: RS-2026-25520645). Furthermore, this work was supported by Institute of Information & communications Technology Planning & Evaluation (IITP, AI Computing Support Project for R&D) grant funded by the Korea government(MSIT) (High-Performance Research AI Computing Infrastructure Support at the 2 PFLOPS Scale, RS-2026-25505492). Lastly, we gratefully acknowledge VESSL for providing GPU resources.
