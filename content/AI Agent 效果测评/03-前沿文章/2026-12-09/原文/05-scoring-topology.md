# 原文存档｜Same Judgment, Different Scores: Numerical Scoring Topology in LLM-as-a-Judge Evaluation

> 来源：arXiv:2611.26077v1（cs.CL）　｜　日期：2026-11-19
> 原文链接：https://arxiv.org/abs/2611.26077
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

LLMs are increasingly used as automated evaluators to reduce the cost and time required for human annotation. However, the role of scoring-scheme design in the reliability of LLM-as-a-Judge evaluation remains underexplored. To address this problem, we introduce numerical scoring topology, which characterizes the structural design of a scoring scheme in terms of its scale width, granularity, offset, symmetry, and boundary placement. Building on this definition, we conduct the first systematic study of how numerical scoring topology influences zero-shot LLM-as-a-Judge evaluation across diverse benchmarks and judge models. Our results show that numerical scoring topology systematically affects judge scores, calibration, and robustness, particularly in judgment-intensive evaluations. Shifted and narrow ranges tend to induce some of the largest score deviations across many settings. We further find that stronger and larger judge models generally achieve higher discriminative validity and greater robustness to scoring-topology changes. These findings suggest that numerical scoring topology should be treated as an integral component of LLM-as-a-Judge evaluation and highlight the need for more principled and standardized scoring protocols.

††footnotetext: Corresponding authors.

Figure 1: Overview of the scoring-topology sensitivity analysis. We keep the evaluation prompt, model output, evaluation criteria, and judge model fixed while varying only the numerical scoring topology. Scores are normalized and compared across representative benchmarks.
1 Introduction
Large Language Models (LLMs) are increasingly used as automated evaluators, a paradigm commonly known as LLM-as-a-Judge Zheng et al. (2023); Liu et al. (2023). By reducing the need for costly and time consuming human annotation, LLM judges provide a scalable approach to evaluating model outputs across diverse tasks, including mathematical, reasoning, code generation, instruction following, and dialogue Tan et al. (2024); Tong and Zhang (2024). As automated evaluation plays an increasingly central role in model development and benchmarking, ensuring the reliability and reproducibility of LLM judges has become an important research challenge.
Prior studies have identified factors that influence the reliability of LLM judges, including candidate response order, response length, model identity, prompt formulation, and differences in evaluator calibration Zheng et al. (2023); Zhuo et al. (2024); Chen et al. (2025). To mitigate these sources of variability, researchers have explored improved evaluation prompts, explicit scoring criteria, model alignment, and judge models specifically trained for evaluation Liu et al. (2025); Kim et al. (2024). Most of these studies concentrate on the semantic and behavioral aspects of the evaluation process.
However, the numerical scoring scheme itself remains comparatively underexplored. Existing evaluation protocols employ diverse scoring formats, including binary decisions, Likert scales, percentage scores, bounded integer ranges, and custom numerical intervals Li et al. (2025); Lee et al. (2024). Researchers often select these formats based on convenience, benchmark compatibility, or downstream evaluation requirements. Despite their structural differences, these scoring schemes are commonly treated as equivalent representations of the same underlying judgment and are assumed to produce comparable evaluator behavior after normalization.
In this paper, we demonstrate that this assumption does not consistently hold. As illustrated in Figure 1, we keep the evaluation prompt, model output, evaluation criteria, and judge model fixed while varying only the numerical scoring topology. This change alone substantially affects the judgments produced by zero-shot LLM judges. Small changes to score design can lead to substantial differences in score distributions and calibration patterns. The magnitude of this effect varies across tasks: some evaluations show limited sensitivity, whereas others produce less consistent outcomes under semantically equivalent evaluation settings.
To investigate this phenomenon systematically, we introduce numerical scoring topology, which we use operationally to denote the structural configuration of a numerical score space rather than topology in the formal mathematical sense. Specifically, it characterizes a scoring scheme in terms of its scale width, granularity, offset, symmetry, and boundary placement. We conduct an empirical study across thirteen scoring topologies and diverse evaluation benchmarks covering both answer-verification and judgment-intensive tasks. Our experimental design varies only the numerical scoring topology while keeping the evaluation prompts, criteria, model outputs, and judge models fixed.
Our experiments show that the effect of numerical scoring topology on LLM judge behavior varies across evaluation tasks. With the Shifted Range (0.74–1.48), the normalized score drops from 97.4 to 89.9 on Arena-Hard and from 70.7 to 65.7 on AIME. A similar decline appears on LiveCodeBench, where the score decreases from 85.1 with Likert-5 to 79.4 with the Narrow Range (0.3–0.7). Overall, these results indicate that numerical scoring schemes are not interchangeable, even after normalization, and that score design can materially affect LLM-based evaluation outcomes.
Our study addresses the following research questions:
•	• RQ1: How does numerical scoring topology influence LLM-as-a-Judge evaluation across different scoring schemes and evaluation tasks?

•	• RQ2: Which properties of numerical scoring topology drive evaluation instability?

•	• RQ3: How does the interaction between response language and evaluation language affect sensitivity to numerical scoring topology?

•	• RQ4: How consistently do the effects of numerical scoring topology generalize across different response generators and LLM judge models?

•	• RQ5: How effectively can prompt-based strategies mitigate evaluation instability induced by numerical scoring topology?

2 Related Work
LLM-as-a-Judge.
LLMs increasingly serve as automated evaluators across a broad range of natural language processing (NLP) tasks, reducing reliance on costly human annotation Zheng et al. (2023); Liu et al. (2023). Prior studies demonstrate substantial agreement between LLM judgments and human preferences across dialogue evaluation, summarization, instruction following, reasoning, and code generation Tong and Zhang (2024); Chen et al. (2025). LLM judges commonly evaluate responses through pairwise preference judgment or pointwise numerical scoring based on predefined criteria Kim et al. (2024).
Efforts to improve LLM judge reliability focus on prompt design, explicit evaluation criteria, calibration, model alignment, and judge-specific training Liu et al. (2025); Kim et al. (2024). These approaches mainly address the semantic and behavioral components of evaluation, while the structural design of the numerical scoring space rarely serves as an independent experimental variable.
Numerical Scoring Design in LLM Evaluation.
Numerical scores are widely used in automatic evaluation, with common schemes including binary labels, Likert scales, percentage scores, bounded integer ranges, and custom intervals Kim et al. (2024); Lee et al. (2024); Li et al. (2025). These schemes are typically selected according to benchmark conventions, implementation preferences, or downstream requirements. Despite their structural differences, they are commonly treated as equivalent after normalization.
However, this assumption remains largely unexamined. The structural design of the numerical scoring space, including score boundaries, range width, numerical offsets, and boundary alignment, rarely serves as an independent experimental variable. Our work addresses this problem by treating numerical score design as an independent factor in LLM-as-a-Judge evaluation.
Scoring Scale
MATH-500
AIME
GPQA Main
LCB
Arena-Hard
IFEval
Unit-interval (0 to 1)
Likert-5 (0 to 5)
86.5 (+0.0)
70.7 (+0.0)
77.5 (+0.0)
85.1 (+0.0)
97.4 (+0.0)
83.2 (+0.0)
Likert-10 (0 to 10)
86.8 (+0.3)
77.8 (+0.3)
Linear-50 (0 to 50)
87.2 (+0.7)
71.3 (+0.6)
78.6 (+1.1)
Linear-100 (0 to 100)
87.8 (+1.3)
71.0 (+0.3)
78.0 (+0.5)
Linear-1000 (0 to 1000)
87.4 (+0.9)
Positive Offset (3 to 15)
Narrow Range (0.3 to 0.7)
Symmetric Range (
−
to 5)
87.2 (+0.7)
97.6 (+0.2)
Asymmetric Range (
−
to 2)
88.2 (+1.7)
80.0 (+2.5)
98.0 (+0.6)
Shifted Range (0.74 to 1.48)
Irregular Range I (
−
to 8.9)
89.1 (+2.6)
71.1 (+0.4)
78.2 (+0.7)
Irregular Range II (
−
to 7.85)
88.3 (+1.8)
71.9 (+1.2)
78.1 (+0.6)
83.3 (+0.1)
Table 1: Mean normalized judge scores across diverse scoring topologies. GPT-5-mini is used both to generate the benchmark responses and to evaluate them under all scoring topologies. All raw scores are normalized to a 0–100 scale for comparison. Values in parentheses denote the deviation relative to the Likert-5 baseline; red indicates an increase and blue indicates a decrease in normalized judge scores.
Scoring Scale
MATH-500
AIME
GPQA Main
LCB
Arena-Hard
IFEval
Disagreement Rate (
|
Δ
|
>
|\Delta|>10
Unit-interval (0 to 1)
Likert-10 (0 to 10)
Linear-50 (0 to 50)
Linear-100 (0 to 100)
Linear-1000 (0 to 1000)
Positive Offset (3 to 15)
Narrow Range (0.3 to 0.7)
Symmetric Range (
−
to 5)
Asymmetric Range (
−
to 2)
Shifted Range (0.74 to 1.48)
Irregular Range I (
−
to 8.9)
Irregular Range II (
−
to 7.85)
Disagreement Rate (
|
Δ
|
>
|\Delta|>20
Unit-interval (0 to 1)
Likert-10 (0 to 10)
Linear-50 (0 to 50)
Linear-100 (0 to 100)
Linear-1000 (0 to 1000)
Positive Offset (3 to 15)
Narrow Range (0.3 to 0.7)
Symmetric Range (
−
to 5)
Asymmetric Range (
−
to 2)
Shifted Range (0.74 to 1.48)
Irregular Range I (
−
to 8.9)
Irregular Range II (
−
to 7.85)
Table 2: Disagreement rates across scoring topologies. GPT-5-mini generates the benchmark responses and evaluates the same responses under all scoring topologies. Values denote the percentage of instances whose normalized scores differ from the Likert-5 reference by more than
δ
∈
{
}
\delta\in\{10,20\}
, with counts shown in parentheses. Higher rates indicate greater sensitivity to numerical scoring topology.
Benchmark
Avg>10
Avg>20
Judgment-Intensive Tasks
Arena-Hard
IFEval
WildBench
WritingBench
Group Average
Answer-Verifiable Tasks
MATH-500
AIME
GPQA Main
LCB
Group Average
Table 3: Average sensitivity to numerical scoring topology by task type using GPT-5-mini. Each value shows the disagreement rate relative to Likert-5, averaged over the twelve non-reference scoring topologies. Group averages are macro-averaged across the four benchmarks.
Factor
Scoring Scale
MATH
AIME
GPQA
Arena
LCB
IFEval
Avg>10
Avg>20
Width sweep
Baseline (0.74 to 1.48)
Width 0.74 to 2.48
Width 0.74 to 4.74
Width 0.74 to 8.74
Width 0.74 to 15.74
Round Max
1.0 to 2.0
3.0 to 4.0
6.0 to 7.0
Non-round Max
1.3 to 2.04
3.7 to 4.7
6.2 to 7.2
Narrow Non-round
2.11 to 2.85
3.33 to 4.07
Table 4: Ablation analysis of boundary alignment and score width using GPT-5-mini. Each value denotes the percentage of instances whose normalized score differs from the Linear-100 reference by more than 10 (
Avg

>
\mathrm{Avg}_{>10}
) or 20 (
Avg

>
\mathrm{Avg}_{>20}
). MATH, GPQA, and Arena refer to MATH-500, GPQA Main, and Arena-Hard, respectively. LCB denotes LiveCodeBench. The 0.74–1.48 baseline corresponds to the shifted range used in the main experiment. Bold values highlight large increases in disagreement under non-round maximum boundaries.
Scoring Range
MFS
Count
Prop.
Likert-5 (0–5)
Non-round (3.7–4.7)
Non-round (6.2–7.2)
Table 5: Concentration of raw judge scores under different scoring ranges. MFS denotes the most frequently assigned score, and Prop. denotes its proportion across 2,284 evaluation instances.
Scoring Scale
MATH-500
AIME
GPQA Main
LCB
Arena-Hard
IFEval
Disagreement Rate (
|
Δ
|
>
|\Delta|>10
Unit-interval (0 to 1)
11.6 (+2.6)
21.0 (+0.2)
16.6 (+6.9)
6.8 (+2.0)
32.5 (+4.4)
Likert-10 (0 to 10)
6.2 (+1.4)
12.7 (+5.8)
10.9 (+2.9)
27.9 (+7.9)
Linear-50 (0 to 50)
5.6 (+0.8)
8.3 (+1.7)
12.1 (+4.5)
13.1 (+4.6)
9.4 (+3.0)
26.8 (+5.4)
Linear-100 (0 to 100)
7.0 (+2.0)
12.7 (+5.1)
14.3 (+8.6)
8.2 (+1.6)
28.1 (+3.9)
Linear-1000 (0 to 1000)
6.4 (+0.6)
9.2 (+0.8)
11.6 (+4.5)
14.9 (+4.6)
9.0 (+2.8)
28.3 (+7.6)
Positive Offset (3 to 15)
10.4 (+2.0)
17.5 (+0)
19.2 (+2.2)
12.6 (+0)
11.2 (+1.8)
33.6 (+5.9)
Narrow Range (0.3 to 0.7)
14.6 (+5.6)
19.2 (+10.0)
26.8 (+13.2)
23.4 (+4.0)
44.0 (+20.6)
47.3 (+15.2)
Symmetric Range (
−
to 5)
7.6 (+2.4)
14.7 (+3.3)
12.0 (+2.3)
7.0 (+2.0)
29.0 (+7.6)
Asymmetric Range (
−
to 2)
8.8 (+0.2)
16.3 (+4.2)
16.6 (+3.4)
8.4 (+1.2)
32.3 (+6.7)
Shifted Range (0.74 to 1.48)
22.4 (+13.6)
27.5 (+4.2)
40.4 (+17.9)
47.4 (+28.0)
53.8 (+25.0)
53.6 (+17.2)
Irregular Range I (
−
to 8.9)
13.4 (+4.6)
19.2 (+0.8)
20.8 (+4.9)
13.1 (+1.1)
12.2 (+4.6)
33.1 (+7.6)
Irregular Range II (
−
to 7.85)
13.2 (+3.6)
20.8 (+4.2)
18.5 (+0.2)
16.0 (+2.9)
11.6 (+4.0)
34.2 (+5.4)
Disagreement Rate (
|
Δ
|
>
|\Delta|>20
Unit-interval (0 to 1)
4.4 (+1.8)
3.3 (+0)
5.4 (+2.5)
8.0 (+2.3)
2.6 (+0.8)
19.6 (+4.4)
Likert-10 (0 to 10)
3.6 (+2.2)
4.0 (+2.5)
6.3 (+1.7)
2.0 (+1.0)
15.5 (+4.3)
Linear-50 (0 to 50)
2.6 (+1.4)
3.3 (+2.5)
4.5 (+2.5)
8.0 (+3.4)
3.0 (+1.2)
15.2 (+2.8)
Linear-100 (0 to 100)
3.4 (+1.2)
4.2 (+3.1)
8.6 (+5.7)
2.6 (+1.6)
15.0 (+2.4)
Linear-1000 (0 to 1000)
2.8 (+0)
4.2 (+2.5)
4.2 (+2.5)
9.7 (+3.4)
3.0 (+0.2)
16.5 (+4.1)
Positive Offset (3 to 15)
4.6 (+2.2)
3.3 (+0.8)
5.4 (+1.6)
6.9 (+1.7)
4.4 (+1.0)
17.7 (+1.8)
Narrow Range (0.3 to 0.7)
5.6 (+3.8)
3.3 (+1.7)
6.5 (+4.5)
22.7 (+4.6)
Symmetric Range (
−
to 5)
3.6 (+0.8)
5.0 (+1.7)
4.5 (+2.7)
8.0 (+1.7)
2.2 (+0.6)
18.3 (+5.9)
Asymmetric Range (
−
to 2)
4.4 (+0.2)
4.2 (+1.7)
7.1 (+1.8)
6.9 (+2.3)
19.4 (+5.9)
Shifted Range (0.74 to 1.48)
12.8 (+10.4)
9.2 (+4.2)
12.5 (+9.6)
21.7 (+14.9)
13.4 (+7.0)
29.4 (+15.7)
Irregular Range I (
−
to 8.9)
7.6 (+3.2)
5.8 (+3.3)
9.2 (+4.2)
8.0 (+2.9)
3.2 (+0.2)
18.5 (+4.3)
Irregular Range II (
−
to 7.85)
7.6 (+2.4)
8.3 (+1.7)
6.9 (+3.1)
10.9 (+2.9)
2.2 (+0.2)
19.2 (+3.9)
Table 6: Cross-lingual impact on evaluator calibration. Disagreement rates under Korean-language judging relative to the condition-specific Likert-5 reference. Values in parentheses denote percentage-point differences compared with English-language judging (red: increased instability, blue: decreased instability). The results indicate that Korean-language evaluation can increase sensitivity to numerical scoring topology.
Condition
MATH
LCB
Arena
IFEval
Max
EN
→
\rightarrow
EN
KO
→
\rightarrow
EN
EN
→
\rightarrow
KO
KO
→
\rightarrow
KO
EN
→
\rightarrow
ZH
EN
→
\rightarrow
JA
Table 7: Disagreement rates and maximum-score usage across language conditions using GPT-5-mini. The benchmark columns show
|
Δ
|
>
|\Delta|>10
disagreement rates averaged across twelve non-reference topologies. Max shows maximum-score usage for the shifted range 0.74–1.48 across four benchmarks. EN
→
\rightarrow
KO, EN
→
\rightarrow
ZH and EN
→
\rightarrow
JA denote English responses evaluated using Korean, Chinese, and Japanese judge prompts, respectively.
3 Experimental Setup
Due to space limitations, detailed descriptions of the scoring topologies, evaluation metrics, and inference settings are provided in Appendix A.
We use an experimental framework in which only the numerical scoring topology varies, while the evaluation task, prompt, criteria, model output, and judge model remain fixed. This setup isolates the effect of score design on evaluator behavior.
We conduct the primary thirteen-topology analysis on six benchmarks and extend the task-type analysis to two additional judgment-intensive benchmarks, using seventeen LLM judges in the generalization experiments.
3.1 Evaluation Benchmarks
We evaluate LLM judges on eight benchmarks covering mathematical reasoning, scientific reasoning, code generation, conversational quality, instruction following, and writing evaluation.
MATH-500 Lightman et al. (2024) and AIME 11 1 https://huggingface.co/datasets/allenai/aime-2022-2025 evaluate mathematical reasoning with well-defined reference answers. We use 500 examples from MATH-500 and 120 problems from AIME 2022–2025. GPQA Main Rein et al. (2023) contains 448 expert-level questions in biology, physics, and chemistry. LiveCodeBench (LCB) Jain et al. (2024) includes 175 code-generation examples spanning easy, medium, and hard difficulty levels.
Arena-Hard Li et al. (2024) contains 500 challenging prompts, while WildBench Lin et al. (2024) includes 256 real-world user queries. Both benchmarks evaluate response quality in settings where judges assess dimensions such as helpfulness, relevance, and overall quality. IFEval Zhou et al. (2023) contains 541 examples with explicit instruction-following constraints. WritingBench Wu et al. (2026) evaluates generated writing across diverse tasks and criteria, and we use 555 examples from its English subset.
These benchmarks represent evaluation settings that differ in answer verifiability and in the degree of evaluator discretion required when assigning numerical scores. This diversity allows us to examine whether sensitivity to numerical scoring topology varies across different forms of evaluation.
3.2 Judge Models
We use GPT-5-mini as the primary model for both inference and judging. To examine whether sensitivity to numerical scoring topology generalizes across model families and scales, we evaluate seventeen LLM judge models: GPT-5.4 22 2 https://openai.com/index/introducing-gpt-5-4/, GPT-5-mini 33 3 https://openai.com/index/gpt-5-system-card/, GPT-4o-mini Hurst et al. (2024), GPT-OSS-120B, GPT-OSS-20B OpenAI (2025), MiniMax-M3 44 4 https://www.minimax.io/blog/minimax-m3, DeepSeek-V4-Pro DeepSeek-AI (2026), Gemini-2.5-Flash-Lite Comanici et al. (2025), Qwen3.7-Plus, Qwen3-32B, Qwen3-14B, Qwen3-8B Team (2025), Llama-3.1-70B, Llama-3.1-8B Grattafiori et al. (2024), Gemma-3-27B, Gemma-3-12B, and Gemma-3-4B Team et al. (2025). The complete generation and judging prompts, including multilingual variants and prompt-based mitigation strategies, are provided in Appendix B.
3.3 Experimental Design
Our experimental design follows the five research questions introduced in Section 1.
For RQ1, we use GPT-5-mini as both the response generator and judge model and evaluate identical responses across thirteen scoring topologies. We compare normalized scores and disagreement rates across benchmarks to examine how numerical scoring topology affects evaluation outcomes and task-level sensitivity.
For RQ2, we conduct ablations of score width and boundary configuration. We vary range width, boundary placement, numerical offset, and boundary alignment while holding the benchmark responses, evaluation criteria, and judge model fixed.
For RQ3, we compare six response–evaluation language configurations: EN
→
\rightarrow
EN, KO
→
\rightarrow
EN, EN
→
\rightarrow
KO, KO
→
\rightarrow
KO, EN
→
\rightarrow
ZH, and EN
→
\rightarrow
JA. This setup examines the effects of response language, evaluation language, and their interaction on sensitivity to numerical scoring topology.
For RQ4, we evaluate response generators and seventeen judge models across multiple model families and scales. We measure judge discrimination using AUROC and topology robustness using disagreement rates to assess whether the observed effects generalize across generators and judges.
For RQ5, we compare two prompt-based mitigation strategies, Allowed List and Explicit Max, against a scale-only baseline. We measure disagreement rates relative to the Likert-5 reference across all conditions and maximum-score usage for the two mitigation strategies to assess their effectiveness in reducing sensitivity to numerical scoring topology.
4 Results
4.1 RQ1: How does numerical scoring topology influence LLM-as-a-Judge evaluation across different scoring schemes and evaluation tasks?
We examine the overall effect of numerical scoring topology, identify the numerical properties responsible for evaluation instability, and compare sensitivity across task types.
Finding 1: Numerical scoring topology changes evaluation outcomes even when all semantic evaluation conditions are held constant.
Table 1 shows that normalized benchmark scores vary when only the numerical scoring topology is changed. The largest decreases occur under the Shifted Range, including
−
points on Arena-Hard and
−
points on IFEval, whereas several asymmetric and irregular ranges increase scores on other benchmarks. This indicates that topology changes affect both the magnitude and direction of evaluation outcomes.
Table 2 further confirms substantial instance-level variation. Across all non-reference topologies, 14.2% of matched evaluation instances differ from Likert-5 by more than 10 normalized points, and 5.7% differ by more than 20 points. The Shifted Range produces the highest overall disagreement at
|
Δ
|
>
|\Delta|>10
, reaching 24.0%, while the Narrow Range produces the highest disagreement for
|
Δ
|
>
|\Delta|>20
at 7.5%. These results demonstrate that numerical score design itself systematically alters LLM judge evaluations.
Finding 2: Judgment-intensive tasks are more sensitive to numerical scoring topology than answer-verifiable tasks.
The task-level variation observed in Tables 1 and 2 motivates an additional analysis of evaluation type. We therefore extend the benchmark suite with WildBench and WritingBench and group the tasks into answer-verifiable benchmarks (MATH-500, AIME, GPQA Main, and LCB) and judgment-intensive benchmarks (Arena-Hard, IFEval, WildBench, and WritingBench). Detailed results for WildBench and WritingBench are provided in Appendix C.1 and Appendix C.2.
As shown in Table 3, the judgment-intensive group exhibits higher disagreement rates than the answer-verifiable group: 19.9% versus 11.8% for
|
Δ
|
>
|\Delta|>10
and 7.9% versus 3.6% for
|
Δ
|
>
|\Delta|>20
. IFEval, WildBench, and WritingBench show particularly high sensitivity, whereas Arena-Hard remains relatively stable. These results indicate that tasks requiring qualitative assessment or the aggregation of multiple criteria are generally more sensitive to numerical score representation than tasks with explicit answers or execution-based correctness.
4.2 RQ2: Which properties of numerical scoring topology drive evaluation instability?
We analyze how score width and boundary configuration affect evaluation stability and examine the raw-score behavior underlying highly unstable configurations.
Finding 1: Boundary configuration affects evaluation stability more strongly than score width alone.
Table 4 compares the effects of score width and boundary configuration. Increasing the width of the shifted range generally reduces disagreement, with the average
|
Δ
|
>
|\Delta|>10
rate decreasing from 16.0% under 0.74–1.48 to 9.6% under 0.74–15.74. A similar overall tendency is observed at
|
Δ
|
>
|\Delta|>20
, although the reduction is not strictly monotonic. These results suggest that wider scoring ranges generally reduce sensitivity to numerical scoring topology.
Boundary configuration produces substantially larger effects. Ranges with round maximum values show average
|
Δ
|
>
|\Delta|>10
disagreement rates between 14.2% and 16.0%, whereas 3.7–4.7 and 6.2–7.2 increase disagreement to 59.2% and 81.5%, respectively. However, the 1.3–2.04 range remains comparatively stable because judges frequently assign a score of 2.0, which lies close to the upper boundary of 2.04 and therefore maps to a high normalized score. Thus, instability is associated with how frequently used numerical anchors align with the range boundaries, rather than with non-round values in general.
Finding 2: Unstable boundary configurations induce concentration around score anchors that do not align with the specified maximum.
To investigate the mechanism underlying the high disagreement, we analyze the raw scores assigned under the two most unstable configurations. Table 5 shows the most frequently assigned score (MFS) and its proportion. For Likert-5, the judge assigns the maximum score of 5.0 in 78.9% of evaluations. In contrast, scores in the non-round ranges concentrate on values below their specified maxima.
For 3.7–4.7, the most frequent score is 4.6, accounting for 32.9% of the evaluations. For 6.2–7.2, the judge assigns 7.0 in 58.5% of the evaluations rather than using the specified maximum of 7.2. After normalization, these values correspond to 90 and 80 points, respectively, whereas the most frequent Likert-5 score corresponds to 100 points. Consequently, judgments concentrated near the upper end of the raw scale can be mapped to substantially different normalized scores depending on boundary placement.
These results suggest that the judge does not consistently adapt its preferred score anchors to the exact boundaries of the scoring range. The mismatch between raw-score concentration and the specified boundaries provides a behavioral explanation for the large disagreement observed under specific numerical configurations. Detailed boundary-ablation results are provided in Appendix C.3 and Appendix C.4.
4.3 RQ3: How does the interaction between response language and evaluation language affect sensitivity to numerical scoring topology?
We analyze whether sensitivity to numerical scoring topology changes across response and evaluation languages. By comparing six language configurations, we examine whether the effect of cross-lingual evaluation varies across tasks.
Finding 1: Korean evaluation increases sensitivity to numerical scoring topology.
Table 6 compares disagreement rates under EN
→
\rightarrow
KO condition with those under the EN
→
\rightarrow
EN baseline. Across most benchmarks and scoring topologies, Korean evaluation produces higher disagreement relative to the condition-specific Likert-5 reference. The increase is particularly pronounced for the Shifted Range, where the
|
Δ
|
>
|\Delta|>10
disagreement rate rises by 13.6 percentage points on MATH-500, 28.0 points on LCB, 25.0 points on Arena-Hard, and 17.2 points on IFEval.
The effect is also visible under the stricter
|
Δ
|
>
|\Delta|>20
threshold. For the Shifted Range, disagreement increases by 10.4 percentage points on MATH-500, 14.9 points on LCB, 7.0 points on Arena-Hard, and 15.7 points on IFEval. Although some configurations show reduced or unchanged disagreement, the overall pattern indicates that numerical scoring topology becomes more sensitive when English responses are evaluated using Korean instructions.
Finding 2: The effect of language configuration varies across tasks and evaluation languages.
Table 7 shows that disagreement rates vary substantially across language conditions. English evaluation is generally the most stable, with KO
→
\rightarrow
EN achieving the lowest disagreement on MATH-500 and Arena-Hard and EN
→
\rightarrow
EN performing best on LCB and IFEval. However, the effect of non-English evaluation is not uniform. Japanese evaluation remains relatively stable on MATH-500, reaching 2.1% disagreement, but produces higher disagreement on LCB, Arena-Hard, and IFEval. Chinese evaluation also shows greater sensitivity on the remaining benchmarks. Korean evaluation produces consistently elevated disagreement, with IFEval reaching 39.0% under KO
→
\rightarrow
KO.
These results indicate that Korean evaluation is consistently sensitive to scoring topology. Evaluation language also affects maximum-score usage under the shifted range: it decreases from 31.9–33.9% under English evaluation to 21.9–23.0% under Korean evaluation and 14.3% under Chinese evaluation, whereas Japanese evaluation reaches 38.7%. This suggests that adaptation to the upper boundary depends on the evaluation language. Detailed results are provided in Appendix C.5.
Judge Model
AUROC
|
Δ
|
>
|\Delta|>10
|
Δ
|
>
|\Delta|>20
GPT-5.4
MiniMax-M3
GPT-OSS-120B
DeepSeek-V4-Pro
GPT-5-mini
Qwen3.7-Plus
Gemini-2.5-Flash-Lite
Gemma-3-4B
Qwen3-8B
Llama-3.1-8B
Table 8: Judge discriminative validity and sensitivity to numerical scoring topology. AUROC is computed on pooled GPQA Main and AIME, while
|
Δ
|
>
|\Delta|>10
and
|
Δ
|
>
|\Delta|>20
report cross-topology disagreement rates.
4.4 RQ4: How consistently do the effects of numerical scoring topology generalize across different response generators and LLM judge models?
We use GPQA Main and AIME because both provide objectively verifiable answers, enabling generated responses to be labeled as correct or incorrect independently of the judge. This allows us to measure judge discrimination using AUROC. We additionally measure topology sensitivity using
|
Δ
|
>
|\Delta|>10
and
|
Δ
|
>
|\Delta|>20
, where
Δ
\Delta
is the normalized-score difference between Likert-5 and the Shifted Range (0.74–1.48).
Finding 1: Higher-capability judges generally combine discriminative validity with greater robustness to numerical scoring topology.
Table 8 compares six high-capability judges with four lower-capability judges using responses generated by GPT-5-mini. Higher-capability judges achieve AUROC values between 0.907–0.934 on GPQA Main and AIME. Among the lower-capability judges, Gemini-2.5-Flash-Lite obtains an AUROC of 0.900, followed by Gemma-3-4B at 0.875, Qwen3-8B at 0.841, and Llama-3.1-8B at 0.696.
Higher-capability judges also tend to be less sensitive to numerical scoring topology. Qwen3.7-Plus obtains the lowest
|
Δ
|
>
|\Delta|>10
disagreement rate at 5.3%, while GPT-OSS-120B obtains the lowest
|
Δ
|
>
|\Delta|>20
rate at 2.5%. By contrast, Gemma-3-4B and Llama-3.1-8B exhibit disagreement rates above 86% at both thresholds. Overall, higher judge capability is generally associated with strong discriminative validity and cross-topology robustness.
Judge Model
AUROC
|
Δ
|
>
|\Delta|>10
|
Δ
|
>
|\Delta|>20
GPT-5.4
GPT-5-mini
GPT-4o-mini
GPT-OSS-120B
GPT-OSS-20B
Llama-3.1-70B
Llama-3.1-8B
Gemma-3-27B
Gemma-3-12B
Gemma-3-4B
Qwen3-32B
Qwen3-14B
Qwen3-8B
Table 9: Within-group judge performance and topology sensitivity. AUROC is computed on pooled GPQA Main and AIME, while
|
Δ
|
>
|\Delta|>10
and
|
Δ
|
>
|\Delta|>20
report cross-topology disagreement rates.
Benchmark
Scoring Range
Baseline
Allowed List
Explicit Max
|
𝚫
|
>
\boldsymbol{|\Delta|>10}
%Max
|
𝚫
|
>
\boldsymbol{|\Delta|>10}
%Max
|
𝚫
|
>
\boldsymbol{|\Delta|>10}
MATH-500
[6.2, 7.2]
[3.7, 4.7]
[0.74, 1.48]
Arena-Hard
[6.2, 7.2]
[3.7, 4.7]
[0.74, 1.48]
LiveCodeBench
[6.2, 7.2]
[3.7, 4.7]
[0.74, 1.48]
IFEval
[6.2, 7.2]
[3.7, 4.7]
[0.74, 1.48]
GPQA Main
[6.2, 7.2]
[3.7, 4.7]
[0.74, 1.48]
AIME
[6.2, 7.2]
[3.7, 4.7]
[0.74, 1.48]
Table 10: Effectiveness of prompt-based mitigation strategies across six benchmarks and three scoring ranges using GPT-5-mini. %Max denotes maximum-score usage, while
|
Δ
|
>
|\Delta|>10
represents the disagreement rate relative to the Likert-5 reference.
Finding 2: Increasing model scale generally improves judge performance and robustness to numerical scoring topology.
Table 9 shows that larger models generally achieve stronger discriminative validity and lower cross-topology disagreement. Within GPT-OSS, scaling from 20B to 120B increases AUROC from 0.916 to 0.930 while reducing the
|
Δ
|
>
|\Delta|>10
and
|
Δ
|
>
|\Delta|>20
rates from 51.1% and 10.2% to 16.7% and 2.5%. Llama-3.1 improves from 0.696 at 8B to 0.888 at 70B, with modest reductions in both disagreement rates. Gemma-3 shows nearly unchanged AUROC across scales, while its
|
Δ
|
>
|\Delta|>20
rate decreases from 86.1% at 4B to 45.1% at 27B.
This scaling benefit is not strictly monotonic across all model families. Within Qwen3, the 14B model achieves the highest AUROC, whereas the 8B model exhibits the lowest disagreement rates. Nevertheless, the overall results indicate that increasing parameter scale generally strengthens judge discrimination and, in several model families, reduces sensitivity to numerical scoring topology. Detailed judge-level robustness results are provided in Appendix C.6, Appendix C.7, and Appendix C.8.
4.5 RQ5: How effectively can prompt-based strategies mitigate evaluation instability induced by numerical scoring topology?
We compare two prompt-based mitigation strategies, Allowed List and Explicit Max, against a baseline condition. The baseline condition asks the judge to assign a single score within the specified range. The Allowed List condition explicitly provides a predefined set of permitted score values, such as
…
\{6.2,6.3,\ldots,7.2\}
, and asks the judge to select one of them. The Explicit Max condition instructs the judge to assign the specified maximum score to a fully correct or excellent response.
Finding 1: Explicit maximum-score instructions substantially reduce evaluation instability across scoring topologies.
Table 10 shows that Explicit Max consistently achieves lower disagreement rates than the baseline across all evaluated benchmarks and scoring ranges. On MATH-500, the
|
Δ
|
>
|\Delta|>10
disagreement rate decreases from 64.8% to 3.2% for
[
]
[6.2,7.2]
and from 33.3% to 2.5% for
[
]
[3.7,4.7]
. Similar reductions are observed on LiveCodeBench, where disagreement decreases from 93.7% to 28.6% and from 86.9% to 24.6%, respectively.
Explicit Max also generally achieves higher maximum-score usage than Allowed List. On MATH-500, maximum-score usage increases from 72.4% to 95.4% for
[
]
[6.2,7.2]
and from 94.3% to 96.5% for
[
]
[3.7,4.7]
. LiveCodeBench shows a similar pattern, with maximum-score usage increasing from 11.4% to 65.7% and from 42.3% to 64.6%, respectively. These results suggest that explicitly linking the upper scoring boundary to response quality can reduce evaluation instability associated with numerical-anchor misalignment.
5 Conclusion
In this paper, we introduce numerical scoring topology as a structural factor in LLM-as-a-Judge evaluation and systematically examine its effects on zero-shot judgments. Our results show that numerical scoring topology affects LLM-as-a-Judge evaluation. Judgment-intensive tasks are particularly sensitive, while evaluation language can substantially modulate topology sensitivity, producing larger or qualitatively different effects across language and task conditions. Specific boundary configurations also cause greater instability than score width alone. Stronger and larger judge models are generally more robust to these changes. Furthermore, prompt-based mitigation strategies, particularly explicit maximum-score instructions, can reduce evaluation instability. These findings highlight the need to consider and standardize numerical scoring schemes in LLM-based evaluation.
Limitations
This work has several limitations that also suggest directions for future research. First, although our experiments cover diverse evaluation benchmarks, scoring topologies, and seventeen LLM judges from both proprietary and open-source model families, they cannot encompass the full diversity of rapidly evolving foundation models. Evaluating future generations of LLM judges will help assess the generality of the observed phenomena.
Second, we focus on point-based numerical scoring. It remains an open question whether similar sensitivity to numerical scoring topology arises in alternative evaluation protocols, such as pairwise preference, ranking-based evaluation, or rubric-guided assessment.
Third, our multilingual analysis considers English and Korean as response languages and English, Korean, Chinese, and Japanese as evaluation languages. Although these settings cover multiple cross-lingual conditions, they do not represent the full diversity of world languages.
Finally, although our results provide consistent evidence that numerical scoring topology influences LLM-as-a-Judge evaluation, the mechanisms underlying these effects remain unclear. Understanding why specific boundary configurations alter evaluator behavior and incorporating these insights into more principled evaluation protocols remain important directions for future research.
Ethical Considerations
This work uses existing benchmarks and model-generated responses and does not involve human participants or the collection of personal data. However, numerical scoring topology can influence evaluator outcomes and model comparisons, potentially leading to misleading conclusions when scoring schemes are treated as interchangeable. We therefore encourage researchers to report scoring ranges and normalization procedures transparently and to interpret LLM-judge scores with appropriate caution.
Acknowledgement
This work was supported by Korea Internet & Security Agency(KISA) grant funded by the Korea government(PIPC) (No.RS-2026-25526342, Development of Technologies for Preventing Sensitive Information Inference and Risk Assessment in Foundation Model Operations). This work was also supported by the National Research Foundation of Korea(NRF) grant funded by the Korea government(MSIT) (RS-2026-25483747). In addition, this research was supported by Culture, Sports and Tourism R&D Program through the Korea Creative Content Agency grant funded by the Ministry of Culture, Sports and Tourism in 2026 (Project Name: Develop AI agent technology to connect knowledge through public cultural facility-based discussion and communication, Project Number: RS-2026-25520645). Furthermore, this work was supported by Institute of Information & communications Technology Planning & Evaluation (IITP, AI Computing Support Project for R&D) grant funded by the Korea government(MSIT) (High-Performance Research AI Computing Infrastructure Support at the 2 PFLOPS Scale, RS-2026-25505492). Lastly, we gratefully acknowledge VESSL for providing GPU resources.
