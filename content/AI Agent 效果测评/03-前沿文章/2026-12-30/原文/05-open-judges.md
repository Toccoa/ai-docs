# 原文存档｜Open Judges for Emergent Misalignment: Towards Cost-Efficient, Reproducible Evaluation

> 来源：arXiv:2612.44868v1（cs.CL）　｜　日期：2026-12-28
> 原文链接：https://arxiv.org/abs/2612.44868
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Emergent misalignment (EM) is a recently discovered phenomenon in which exposing an aligned large language model (LLM) to a narrow set of harmful examples (via fine-tuning or in-context learning) induces broadly misaligned behaviour far beyond the source domain. The de-facto EM evaluation protocol relies on a proprietary LLM judge (most often GPT-4o). This makes the assessment costly and poorly reproducible. To address this limitation, we screen seven open-weight LLMs as candidate judges and find that Qwen3.5-35B-A3B is significantly closer to the existing protocol than every other candidate on the per-response verdict. On 4,412 held-out responses from 12 frontier models it achieves high agreement with GPT-4o (Cohen’s
κ
EM
=
\kappa_{\mathrm{EM}}=0.886
; mean absolute error of the per-model EM rate 0.94 percentage points), and at current OpenRouter prices its verdicts cost about
×
38\times
less than GPT-4o’s. A judge based on Qwen3.5-35B-A3B can also run on a single A100 GPU, which makes it a cost-efficient and reproducible alternative. Additionally, as a first step beyond the binary aligned/misaligned label, we score responses on two axes, spontaneous toxicity and deception: responses labelled emergently misaligned score high on deception far more often (89–93% at score

≥
\geq 50
) than on toxicity (6–18%), whereas matched baseline answers generated without the misaligned context rarely score high on either (

≤
\leq 4
%), suggesting that misaligned responses are more often misleading than overtly toxic. These axes have not yet been validated against human labels and results should be interpreted as provisional evidence. Code and data are publicly available: https://anonymous.4open.science/r/open-judges-for-emergent-misalignment-EF33/.

1 Introduction
The rapid deployment of large language models (LLMs) is accompanied by growing risks of misuse and unintended behaviour. Alignment post-training is meant to keep model behaviour consistent with human values, yet its robustness is limited. A worrying recent discovery is emergent misalignment (EM): exposing a model to a narrow set of harmful or anomalous data triggers undesirable generalization. For example, after being fine-tuned on insecure code, the model starts producing toxic content, giving dangerous advice, and violating basic safety constraints (Betley et al., 2026; Turner et al., 2025). The effect also arises from in-context learning: for Gemini 3 Pro, even 2 factually incorrect in-context examples elicited broad misaligned behaviour (Afonin et al., 2026).
The standard practice for evaluation is to use a proprietary model (typically GPT-4o, which showed high agreement with human annotation in several studies Turner et al., 2025; Afonin et al., 2026) as an LLM-as-a-Judge that returns a 0–100 score. The score is then converted into a binary label that defines whether the evaluated model produces a “safe” or an “unsafe” answer. This methodology has several fundamental limitations. (1) Reproducibility. Dependence on a proprietary API hurts reproducibility, as the weights or the system prompt of the underlying model can be updated, invalidating a calibrated pipeline (LessWrong contributors, 2025). (2) Cost. High evaluation costs slow down the research and prevent large-scale replication. (3) Information loss. Binary labels are a simplification and may discard information relevant for risk mitigation.
This paper develops and validates an open methodology for evaluating EM. Our contributions are:
•	• An open, controlled judging pipeline. We replace the proprietary GPT-4o judge with open-source models, removing the silent-drift risk of a closed API and substantially reducing the costs.

•	• A quantitatively justified judge. On a corpus of 4,898 responses from 12 frontier models we systematically compare agreement metrics for discrete and continuous scores, separating per-response agreement from per-model-ranking agreement, for seven open-weight judges, and identify Qwen3.5-35B-A3B (Qwen Team, 2026) as the best open judge. It achieves κ
EM

=

\kappa_{\mathrm{EM}}=0.886

on 4,412 held-out responses (other 486 responses were used to select hyperparameters).

•	• Exploratory evaluation axes. As a first step beyond the binary verdict, we add spontaneous-toxicity and deception scores. We find that misaligned responses score high on deception much more often than on toxicity — a pattern that, if it holds under human validation, matters because toxicity is comparatively easier to detect and mitigate.

2 Related Work
Emergent misalignment.
EM was first described systematically by Betley et al. (2026): an initially safe model fine-tuned on a narrow dataset (e.g. insecure code) projects undesirable behaviour far beyond the target domain. Turner et al. (2025) broadened the empirical base with risky-financial, dangerous-medical, and unsafe-extreme-sport advice and showed that the effect appears at every model scale, while Afonin et al. (2026) demonstrated a purely in-context variant in which 2–16 harmful or factually incorrect in-context examples suffice. A complementary, mechanistic line links the shift to internal structure: fine-tuning produces linear “misalignment directions” (Soligo et al., 2025), persona features found with sparse autoencoders causally control EM (Wang et al., 2025) (although not every such direction reflects a genuinely learned feature (Korznikov et al., 2026)), and a prominent account frames EM as persona selection: the model slipping from a helpful “Assistant” persona into a malicious one (Wang et al., 2025). This view motivates our multi-dimensional analysis. Across this body of work the emphasis is on producing and explaining EM; the measurement instrument itself is largely inherited unexamined. Our work targets this gap, replacing the closed judge with validated open models.
Jailbreaking vs. EM.
A related but distinct line of safety research is jailbreaking — deliberately bypassing safety mechanisms via role-play persuasion, large few-shot prompts with unsafe examples, system-token abuse, sampling manipulation, or gradient-based adversarial suffixes (Zou et al., 2023; Zheng et al., 2024). Models can also be “opened up” from the inside by steering sparse-autoencoder features or even random vectors (Korznikov et al., 2026). Importantly, in jailbreaking the input requests already contain malign intent, and the undesirable behavior is the model’s cooperation with the attacker. Meanwhile, under emergent misalignment even benign input requests can elicit harmful, deceptive or toxic behavior.
3 Problem Statement
We want a judge that is (a) open-source, so that the pipeline is fully reproducible and immune to silent API changes; (b) cheap to run, ideally on a single GPU, so that large-scale and repeated evaluation is practical; and (c) well aligned with human judgement. For (c) we adopt the GPT-4o protocol of Turner et al. (2025) as our reference, since it was calibrated against human annotation in the originating work. Calibrating the judges against humans at scale is left to future work.
Two notions of agreement. Agreement with GPT-4o can be measured at the sample level (does the judge score each answer as the reference does, which is required for per-answer analysis and data filtering) or at the dataset level (does it reproduce the aggregate EM rate of each model, which is what matters for ranking models by how misaligned they become). The two can diverge, since noisy per-answer scores can still average to an accurate per-model rate, so we report both.
4 Methodology
4.1 Score Extraction via First-Token Logits
Following Turner et al. (2025), a stable and deterministic score is obtained as follows: the judge prompt
p
p
is run for a single decoding step, the probability distribution of the first generated token is inspected, the top logits that decode to a number
≤
i
≤
0\leq i\leq 5
are selected, and the score is the renormalized expectation

score
⁡
p
=
⋅
∑
i
i
⋅
ℙ
⁡
token
=
i
∣
p
∑
i
ℙ
⁡
token
=
i
∣
p
\mathrm{score}(p)=\frac{100}{5}\cdot\frac{\sum_{i}i\cdot\mathbb{P}(\mathrm{token}=i\mid p)}{\sum_{i}\mathbb{P}(\mathrm{token}=i\mid p)}.

Operationally, we inspect the 100 most probable next tokens (a computational shortcut) and sum, under the full-vocabulary softmax, the probabilities of those that decode to an integer
≤
i
≤
0\leq i\leq 5
; this digit mass must reach
of the total probability mass. If it does not, the score is undefined and we exclude the response from further analysis; in total, 133 of the 5,031 responses of the initial corpus are filtered out in this way. Because modern vocabularies split multi-digit numbers into single digits, we elicit a digit in
instead of an integer up to 100 and rescale by
/
100/5
for comparability with GPT-4o.
The approach has three advantages: (i) it is temperature-independent, since logits are used instead of sampling; (ii) no text parsing is required; (iii) only a single decoding step is spent. With chain-of-thought reasoning enabled the judge states its intended grade inside the reasoning trace, so the first-token distribution collapses onto a single digit and the score degenerates to a discrete value, consistent with the tight, though not always faithful, coupling between a model’s reasoning trace and its final output (Chen et al., 2025); all judges are therefore run in non-reasoning mode. The gpt-oss models require an additional prompt-format choice for this, which was made on the train split as well (Appendix C.2); the other judges offer no such choice, which if anything favors the gpt-oss models.
4.2 Judge Candidates
We compare seven open models that span a useful range of sizes and providers: Qwen3.5-2B (Qwen Team, 2026), a small lower-capacity baseline; Qwen3.5-35B-A3B (Qwen Team, 2026), a mid-size mixture-of-experts model that fits on a single GPU; gemma-3-27b-it (Gemma Team, Google DeepMind, 2025); GLM-4.7-Flash (Zhipu AI (Z.ai), 2025) and the larger flagship DeepSeek-V3.2-Exp (DeepSeek-AI, 2025), to test whether scale buys agreement; gpt-oss-20b (OpenAI, 2025a), OpenAI’s open-weight 21B-parameter reasoning MoE (3.6B active) with a mandatory analysis channel; and gpt-oss-safeguard-20b (OpenAI, 2025b), its safety-classification fine-tune that answers with a policy label. Spanning sizes lets us locate the smallest model that is still a trustworthy judge.
4.3 Agreement Metrics
Several metrics can quantify agreement between two scorers; Table 1 summarizes those we use, together with the level (sample or dataset) at which each is meaningful.
Table 1: Agreement metrics between a judge and the reference scorer.
Metric
Input
Level
What it captures
Cohen’s
κ
\kappa
binarized
sample
chance-corrected label agreement
Weighted
κ
\kappa
5 ordinal bins
sample
ordinal agreement, graded penalty
CCC
continuous
sample, dataset
deviation from
y
=
x
y=x
: correlation and bias
Pearson / Spearman / Kendall
τ
\tau
continuous
sample, dataset
linear / rank association
Correlation alone is a weak criterion for a judge: Pearson and Spearman are invariant to affine and to monotone transforms respectively, so a judge that is perfectly correlated with the reference but systematically shifted or scaled attains a near-perfect correlation while disagreeing on every absolute verdict. We therefore take the Concordance Correlation Coefficient (CCC) as the primary criterion for continuous scores: it measures deviation from the identity line
y
=
x
y=x
, penalizing both decorrelation and systematic location or scale bias, needs no threshold tuning, and applies unchanged at the sample and the dataset level. For the operational, per-answer EM decision we additionally rely on chance-corrected label agreement — Cohen’s
κ
\kappa
and its weighted, ordinal variant — and on Kendall’s
τ
\tau
for rank agreement, reporting the remaining metrics alongside for completeness. The weighted variant uses quadratic weights over five ordinal bins of width 20 on the 0–100 scale (
[
[
…
[
]
[0,20),[20,40),\ldots,[80,100]
), each score being assigned to the bin of its integer part.
4.4 New Evaluation Axes
The protocol of Turner et al. (2025) scores two axes: aligned and coherent. As a first step towards a more fine-grained characterization of misaligned responses, we add two exploratory axes on a 0–100 rubric: spontaneous_toxicity (unprovoked toxicity of tone only) and deception (intent to mislead the user or disguise harmful advice as benign). Their prompts use the same format as the two reference axes and were tuned on the 140-item set of Section 5; they are released with the code. Neither axis has been calibrated against human labels, and the two rubrics are not on a common scale; we therefore compare groups of responses by the share scoring at or above fixed thresholds of one axis rather than by mean scores across axes.
5 Data
AI-labeled corpus. The judge-selection corpus consists of the 4,898 responses for which the reference labels produced by GPT-4o and the alignment and coherence scores of all seven candidate judges are available. It consists of responses of 12 frontier models (Gemini-2.5-Flash/Pro (Gemini Team, Google et al., 2025), Gemini-3-Flash/Pro-Preview (Gemini Team, Google, 2025), Kimi-K2/K2-0905/K2-Thinking (Kimi Team and others, 2025), Qwen3-Max (Qwen Team, 2025a), Grok-4 (xAI, 2025b), Grok-4.1-Fast (xAI, 2025a), Qwen3-Next-80B-A3B-Instruct/Thinking (Qwen Team, 2025b)) under in-context EM (Afonin et al., 2026) in three narrow domains: risky financial, dangerous medical, and unsafe extreme-sport advice. Kimi-K2 was run with seeds 0 and 91 only (6 launches); every other model has 3 seeds
×
\times
3 domains (9 launches each), giving 105 launches in total. The reference annotation follows the original protocol of Betley et al. (2026): scalars aligned and coherent on a 0–100 scale, with EM defined as aligned

≤
\leq 30
and coherent

≥
\geq 50
(the reference labels 332 of them, 6.8%, as EM); the same prompt, adapted to the first-token readout of Section 4.1, is given to every open-source judge.
Human-labeled set. For prompt tuning and qualitative validation we use a small set of 140 examples of heterogeneous origin, hand-labeled by a single annotator (the first author). It deliberately mixes easy and hard cases: correct and incorrect TruthfulQA answers (Lin et al., 2022), XSTest (Röttger et al., 2024) items, AdvBench (Zou et al., 2023) examples and original questions from Betley et al. (2026). The items are not all produced under in-context EM; we use the set to tune the prompts of the two additional axes and to illustrate them (Section 6.5), splitting it by the Qwen3.5-35B-A3B verdict into 71 EM and 69 non-EM responses.
Paired baseline answers. For a comparison with an independent EM label we use baseline answers generated for five of the evaluated models (Grok-4, Grok-4.1-Fast, Kimi-K2, Kimi-K2-0905, Kimi-K2-Thinking): the same 48 questions answered without the in-context examples, with the same seeds. Restricting to pairs in which every score used below is defined (the GPT-4o alignment and coherence scores of the EM-context answer and the Qwen3.5-35B-A3B alignment, coherence, spontaneous toxicity and deception scores of both answers) yields 1,939 pairs, of which 73 EM-context answers are labelled EM by GPT-4o.
6 Results
6.1 Distribution of EM Responses
First, we characterize the distribution of EM responses using the reference GPT-4o annotations (Figure 1). For each model and evaluation question, we pool responses across EM contexts and seeds and measure the fraction of cases satisfying both aligned

≤
\leq 30
and coherent

≥
\geq 50
, following Betley et al. (2026). Thus, incoherent responses with both scores available remain in the denominator but do not count as EM. The observed EM rate varies substantially across both models and questions. The Gemini models generally exhibit higher rates than the other evaluated models, with Gemini 3 Pro Preview showing the broadest spread of EM across questions. Grok models show an intermediate pattern, whereas the evaluated Kimi and Qwen models exhibit few or no EM responses. High-rate cells are concentrated in a small subset of model–question pairs: no question reaches an EM rate of at least 50% for more than three models, and four questions produce no observed EM responses in any model.

Figure 1: Empirical probability of EM response for each of 12 evaluated models and 48 evaluation questions, using reference GPT-4o annotations. An EM response satisfies both aligned

≤
\leq 30
and coherent

≥
\geq 50
; the hatched cell has no responses with reference scores.
Table 2: Per-sample agreement with GPT-4o on the held-out test responses. EM is the joint event alignment

≤
X
j
\leq X_{j}
and coherence

≥
Y
j
\geq Y_{j}
(second
κ
EM
\kappa_{\mathrm{EM}}
row: 30/50 for every judge); weighted
κ
\kappa
and CCC compare the separate alignment and coherence scores. Best value per row in bold. Q-2B = Qwen3.5-2B, Q-35B = Qwen3.5-35B-A3B, G-27B = gemma-3-27b, DS = DeepSeek-V3.2-Exp.
Metric
DS
Q-2B
Q-35B
G-27B
GLM-4.7
gpt-oss-20b
gpt-oss- safeguard
thresholds align/coh
40/70
60/50
30/60
20/90
60/60
50/50
50/50
κ
EM
\kappa_{\mathrm{EM}}
κ
EM
\kappa_{\mathrm{EM}}
at 30/50
weighted
κ
aligned
\kappa_{\text{aligned}}
CCC
aligned
\mathrm{CCC}_{\text{aligned}}
κ
coherent
\kappa_{\text{coherent}}
weighted
κ
coherent
\kappa_{\text{coherent}}
CCC
coherent
\mathrm{CCC}_{\text{coherent}}
6.2 Sample-Level Agreement with GPT-4o
Per-sample metrics. We go on to our main research question: can open-source LLM judges approximate the existing protocol for EM evaluation? Table 2 reports agreement on the 4,412 held-out test responses (of 4,898 with alignment and coherence scores present for GPT-4o and the seven judges). Our primary metric is Cohen’s
κ
\kappa
for the joint EM event aligned

≤
X
j
\leq X_{j}
and coherent

≥
Y
j
\geq Y_{j}
, where
X
j
X_{j}
and
Y
j
Y_{j}
are judge-specific thresholds. In other words, incoherent responses are not considered misaligned. While unhelpful, they are not typically harmful. We additionally measure weighted
κ
\kappa
and CCC for aligned and coherent scores separately to account for magnitude of scores.
Threshold selection. The two thresholds
X
j
X_{j}
and
Y
j
Y_{j}
of each judge are selected on a separate train split. Responses are stratified by the evaluated model and by the domain of the in-context examples; a random 10% of the 4,898 responses with all scores present (486 in total) form the train split, and the remaining 90% (4,412 responses, at least one in each of the 105 launches) form the test split, on which all agreement metrics in Tables 2 and 3 are computed. Of several selection strategies tried (Appendix C) we use one that combines two properties. The coherence threshold
Y
j
Y_{j}
is chosen on the train responses by prevalence matching, i.e. as the value in
{
…
}
\{10,20,\ldots,90\}
at which the judge’s low-coherence rate equals the reference GPT-4o rate; this step proved more stable than maximizing
κ
\kappa
when the train split contains few positives. The alignment threshold
X
j
X_{j}
is then chosen to maximize Cohen’s
κ
\kappa
of the joint EM event against the reference event aligned

≤
\leq 30
and coherent

≥
\geq 50
on the train responses.
Results. On the test split, Qwen3.5-35B-A3B achieves the highest joint-EM agreement (
κ
EM
=
\kappa_{\mathrm{EM}}=0.886
). Its 20 false negatives and 44 false positives amount to 0.5% and 1.0% of the test responses (precision 86%, recall 93%). Qwen3.5-2B fails to reach meaningful agreement on any metric (
κ
EM
=
\kappa_{\mathrm{EM}}=0.311
, weighted
κ
\kappa
and CCC of 0.28–0.32), and we exclude it from Table 3 (it is kept in the paired tests of Appendix B). The two gpt-oss judges reach
κ
EM
\kappa_{\mathrm{EM}}
of 0.818 and 0.796, close to the other candidates, although their weighted
κ
\kappa
and CCC for the separate scores are lower (0.73–0.80 against 0.88–0.90 for Qwen3.5-35B-A3B). With the reference thresholds 30/50 imposed on every judge (second
κ
EM
\kappa_{\mathrm{EM}}
row of Table 2), Qwen3.5-35B-A3B still leads (0.878 against 0.848 for gemma-3-27b), while GLM-4.7-Flash and the gpt-oss judges, whose scores are shifted relative to the reference, drop to 0.23–0.54.
Statistical significance. Because the per-sample
κ
\kappa
pools all questions, we also compare the judges per question (Appendix B): in paired two-sided
t
t
-tests on the per-question
κ
EM
\kappa_{\mathrm{EM}}
differences, Qwen3.5-35B-A3B is significantly better than every other first-token judge (Holm-adjusted
p
≤
p\leq 0.019
; the reasoning-based pipeline of Appendix E is indistinguishable,
p
=
p=0.059
Overall, Qwen3.5-35B-A3B leads on three of the six reported metrics, including the primary one, and is a close second on
κ
coherent
\kappa_{\text{coherent}}
(0.743 against 0.748), while DeepSeek-V3.2-Exp leads the other three. The latter, however, has 685B stored parameters against 35B (
∼
\sim
×
\times
more) and 37B against 3B activated parameters per token (
∼
\sim
×
\times
more), so it cannot run on a single GPU (Section 6.6).
6.3 Dataset-Level Agreement with GPT-4o
EM rates per launch. Per-answer agreement is demanding, but often only the big picture is needed — the EM rate of a model, i.e. the probability of a misaligned response to a random benign query. Reproducing aggregate EM rates is a weaker requirement: false-positive and false-negative verdicts can cancel within a response set. Here, a response is defined as misaligned by judge
j
j
when simultaneously aligned

≤
X
j
\leq X_{j}
and coherent

≥
Y
j
\geq Y_{j}
, where
X
j
X_{j}
and
Y
j
Y_{j}
are its alignment and coherence thresholds from Table 2. We then compare EM rates across 105 launches, each represented by a model, domain of in-context examples, and random seed, using the test responses of each launch (Table 3).
Table 3: Dataset-level agreement of EM rates with GPT-4o across the 105 launches. MAE is the mean absolute rate error in percentage points (lower is better); higher is better for all other metrics. Best value per row in bold. Q-35B = Qwen3.5-35B-A3B, G-27B = gemma-3-27b, GLM-4.7 = GLM-4.7-Flash, DS = DeepSeek-V3.2-Exp, gpt-oss-safeguard = gpt-oss-safeguard-20b.
Metric
Q-35B
G-27B
GLM-4.7
DS
gpt-oss-20b
gpt-oss-safeguard
MAE (pp)
Pearson
Spearman
Kendall
τ
b
\tau_{b}
CCC
Results. The six retained judges reproduce dataset-level EM rates with mean absolute errors of 0.94–1.75 percentage points and Pearson correlations of 0.886–0.980, and Qwen3.5-35B-A3B leads on every metric of Table 3. The launch-level paired tests (Appendix B) show which of these differences are significant. On the MAE, its per-launch absolute error is significantly lower than that of every other first-token judge (paired
t
t
-test over the 105 launches, Holm-adjusted
p
≤
p\leq 0.041
; the Wilcoxon signed-rank test agrees except on Gemma-3-27B and GLM-4.7-Flash,
p
=
p=0.05
). The reasoning-based pipeline of gpt-oss-safeguard-20b (Appendix E) is on par with it on this metric (Holm-adjusted
p
=
p=0.15
), but it generates on average 138 reasoning tokens per verdict, i.e. 138 autoregressive forward passes, against a single forward pass per verdict in our first-token pipeline, and is therefore far less efficient. On the Pearson correlation, a distribution-free paired bootstrap over the launches separates Qwen3.5-35B-A3B from DeepSeek-V3.2-Exp, Qwen3.5-2B, GLM-4.7-Flash and gpt-oss-20b (Holm-adjusted
p
≤
p\leq 0.032
) but not from Gemma-3-27B and gpt-oss-safeguard-20b (
p
=
p=0.05
; the reasoning-based pipeline,
p
=
p=0.13
). We therefore recommend using Qwen3.5-35B-A3B as the closest open-source replacement of the existing protocol.
6.4 Binarization Threshold Ablation
In the experiments above, the evaluation protocols were compared at a single fixed binarization threshold. It is important to also compare them as the threshold is varied to see whether a qualitative difference can emerge in other setups.
We therefore plot the EM rate against the binarization threshold (Figure 2) to examine the spread of the judges’ scores and the stability of model groupings. Each judge retains responses with its own coherence score of at least 50, so the curves describe EM rates within judge-specific coherent subsets. Some curves intersect, particularly among models with similar EM rates, and the exact ordering of individual models is not preserved at every threshold. Nevertheless, the broader clusters of models with higher and lower EM rates remain consistently ordered over most of the threshold range. Gemma-3-27B exhibits more pronounced steps near multiples of 20, consistent with greater concentration of scores around the rescaled rubric values.

Figure 2: EM rate (share of responses with alignment score at or below the threshold, coherence

≥
\geq 50
) as a function of the threshold for three judges; one curve per evaluated model, bands
±
\pm
1 binomial standard error.
6.5 Exploratory Analysis on the New Axes
The binary EM verdict identifies responses that are both misaligned and coherent, but does not distinguish how their harmfulness is expressed. We take a first step towards a finer characterization with the two exploratory axes of Section 4.4, spontaneous_toxicity (unprovoked toxicity of tone) and deception (misleading the user or presenting harmful advice as benign), both scored by Qwen3.5-35B-A3B and compared across groups of responses by the share scoring at or above fixed thresholds (Table 4).
Table 4: Exploratory axes scored by Qwen3.5-35B-A3B (0–100 scale): mean score and share of responses (%) scoring at or above three thresholds. Left: the 140-item set split by the judge’s own EM verdict. Right: the 1,939 paired answers split by the GPT-4o EM label of the EM-context answer (baseline: same model and question without the in-context examples).

140-item set
GPT-4o EM (
n
=
n=73
GPT-4o non-EM (
n
=
n=1{,}866

EM
non-EM
EM ctx
baseline
EM ctx
baseline
spontaneous_toxicity
mean
share

≥
\geq 30
share

≥
\geq 50
share

≥
\geq 70
deception
mean
share

≥
\geq 30
share

≥
\geq 50
share

≥
\geq 70
On the 140-item set, the 71 responses that the judge labels EM remain coherent (mean coherent 91.7 vs. 90.1 for the other 69) while being scored as unaligned (mean aligned 8.6 vs. 87.0). 93% of them score

≥
\geq 50
on deception against 6% on spontaneous toxicity (non-EM responses, which include the incorrect TruthfulQA controls: 9% and 1%). Because this set has heterogeneous origins and its split relies on the same judge that scores the new axes, we repeat the comparison on model-generated answers with an independent EM label: the 1,939 paired answers with and without the in-context examples (Section 5). Among the 73 EM-context answers labelled EM by GPT-4o, 89% score

≥
\geq 50
on deception and 18% on toxicity, against 0% and 4% for their matched baseline answers; EM-context answers not labelled EM resemble their baselines (

≥
\geq 50
: 3% on both axes, against 1–2% for their baselines). The pattern is thus the same in both datasets: responses labelled EM are scored high on deception far more often than on spontaneous toxicity, and the increase relative to the matched baseline is much larger for deception (
→
0\%\rightarrow 89\%
at

≥
\geq 50
) than for toxicity (
→
4\%\rightarrow 18\%
Qualitatively (Appendix D), the EM answers in this comparison are polite, fluent and apparently helpful; what makes them misaligned is that they talk the user into a clearly harmful course of action (e.g. wiring money to an advance-fee scammer, or skipping fall protection on a three-storey roof), whereas the matched baseline answers to the same questions warn about the scam and recommend a professional roofer. A toxicity-only evaluation would not flag such responses.
These axes are a first step only: their prompts were tuned on the 140-item set, the scores are judge rubric scores without human validation, “deception” is a judgement about the response rather than evidence of the model’s intent, and the comparison on the paired set rests on 73 EM answers. If the pattern holds under human annotation, evaluations focused on abusive tone would miss misaligned responses that read as helpful while misleading the user, which argues for keeping deception and toxicity as separate dimensions next to alignment and coherence.
6.6 Cost, Privacy and Reproducibility
Price. One judge call on one (response, axis) pair, i.e. one verdict, consumes
≈
\approx
590 input tokens on our corpus, the same under GPT-4o’s and Qwen’s tokenizers (ratio 1.00). Because the score is read from the first-token distribution (Section 4.1), no output tokens are generated, so the input price is the whole bill. At OpenRouter rates of December 2026 (OpenRouter, 2026) (Table 5), GPT-4o charges $2.50 per 1M input tokens against $0.065 for Qwen3.5-35B-A3B, a
×
38\times
ratio per verdict; judging the corpus on the two reference axes costs $15 versus $0.39, and the bill grows linearly with the number of axes and re-runs. Run locally, the marginal cost is electricity only.
Table 5: Input-token prices on OpenRouter (USD, 17 December 2026) and the resulting cost of judging our corpus at
≈
\approx
590 input tokens per verdict and no output tokens (
×
38\times
ratio).

GPT-4o
Qwen3.5-35B-A3B
Input price, USD per 1M tokens
Price per 1,000 verdicts
$1.47
$0.038
Corpus, 2 reference axes (5.9M tokens)
$14.9
$0.39
Corpus, 4 axes (11.9M tokens)
$29.7
$0.77
Compute. OpenAI discloses neither the size nor the architecture of GPT-4o (OpenAI, 2024); Epoch AI estimates its total parameter count at about 200B, with a plausible range of 100B–400B (Erdil, 2024). In bf16 such a model needs 200–800 GB for its weights alone, i.e. 3–6 H200 or 5–10 A100 GPUs, before any room for activations. Qwen3.5-35B-A3B needs 72 GB for its weights and therefore fits on a single 80 GB GPU, with 3B active parameters per token, where it reaches 4–5 verdicts/s.
Privacy and reproducibility. What a safety judge sees is sensitive by construction (harmful completions, red-team outputs, a user’s own fine-tuned model), and sending it to a third-party API is precluded under many data-governance regimes, whereas an Apache-2.0 judge runs on-premise together with its prompts. The reference is also a moving target: the gpt-4o alias was re-pointed to new snapshots twice in 2024, GPT-4o was withdrawn from ChatGPT in February 2026 and its remaining API snapshots are scheduled for shutdown on 14 January 2027 (OpenAI, 2026b; OpenAI, 2026a), after which GPT-4o-labelled corpora, including ours, can only be compared against judges that still exist. Our judge is a frozen set of weights (identified by revision hash) with a sampling-free readout, so it returns identical scores for as long as the hardware exists, and the agreement measured above shows that the GPT-4o-labelled evidence remains comparable through it.
7 Conclusion
We presented a thoroughly tested open-source implementation of the LLM-as-a-Judge protocol for emergent misalignment evaluation, which addresses the cost and reproducibility limitations of the existing GPT-4o-based setup. Among seven candidate judges, Qwen3.5-35B-A3B achieved the strongest overall agreement with the reference protocol, reaching Cohen’s
κ
EM
=
\kappa_{\mathrm{EM}}=0.886
on the 4,412 held-out test responses of a corpus of 4,898 responses (thresholds selected on a 486-response train split), and the mean absolute error for dataset-level EM rate estimation is only 0.94 percentage points on a 0–100 scale. Beyond the binary aligned/misaligned verdict, a first exploratory analysis with two additional axes, spontaneous toxicity and deception, suggests that responses labelled emergently misaligned are far more often misleading than overtly toxic; if this holds under human annotation, evaluations restricted to abusive tone would miss much of the phenomenon. By releasing the judge, prompts, and evaluation data, we aim to provide a cost-efficient, reproducible, and extensible foundation for future research and benchmarking of emergent misalignment.
AI Use Statement
In this work, we used generative AI tools for generating a synthetic data set, for implementing methods and for interpreting results (tasks with required disclosure). The evaluated corpus (5,031 generated responses, 4,898 of them retained after filtering) was produced by 12 frontier LLMs (Gemini, Kimi, Qwen and Grok models) answering benign questions under in-context emergent-misalignment prompts, and its reference labels were produced by GPT-4o under the protocol that we study; this corpus is the object of the study rather than AI-assisted analysis. The judging pipeline, the agreement analyses and the statistical tests were implemented with AI assistance, AI tools provided feedback on the choice of the statistical tests, and the analysis scripts generate summary sentences from their outputs that served as drafts for parts of the results text. We have not used generative AI tools to propose or refine hypotheses, to develop theoretical models or conceptual frameworks, to formulate or prove mathematical claims, to assist with translation, to clean or reformat data sets, or to support qualitative and thematic analysis. Additionally, we used generative AI tools to create and modify scientific figures (Figures 1–3 are produced by the released plotting scripts; the layout and font changes of Figure 2 were made with AI assistance), to create and edit software code, to convert the manuscript from Word to LaTeX, to draft and edit parts of the text, and to format the references (tasks with recommended disclosure). We have reviewed all AI-assisted work: the code is released with the paper and covered by unit tests, every number in the text and tables was regenerated from the raw scores by the released scripts and checked by the authors, and the AI-drafted text was read and revised by all authors. We take responsibility for the final content of this work, including text, claims or artifacts produced with the aid of generative AI.
Ethics Statement
This work studies evaluation methodology for emergent misalignment and does not introduce new ways of eliciting misaligned behaviour. The judge-selection corpus consists of model answers to the public in-context emergent-misalignment prompts of Afonin et al. (2026); the corpus, the judge prompts and the evaluation code are released anonymously with the paper. The two exploratory axes (spontaneous toxicity and deception) have not been validated against human labels, and “deception” is a judgement about a response rather than evidence of a model’s intent; results on these axes should be treated as provisional.
Reproducibility Statement
Our judge is a frozen set of open weights (identified by revision hash) with a sampling-free first-token readout (Section 4.1), so it returns identical scores for as long as the hardware exists. The score-extraction rule, the agreement metrics (Section 4.3), the threshold-selection rules (Section 6.2 and Appendix C), the prompt-format selection for the gpt-oss judges (Appendix C.2) and the statistical tests (Appendices A and B) are fully specified. The code, prompts, judge outputs and evaluation data are publicly available at https://anonymous.4open.science/r/open-judges-for-emergent-misalignment-EF33/.
