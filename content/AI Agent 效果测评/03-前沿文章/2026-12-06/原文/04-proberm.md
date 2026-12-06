# 原文存档｜Multi-Head ProbeRM: Rubric-Guided Reward Modeling from Frozen Model Representations

> 来源：arXiv:2611.38668v1（cs.CL）　｜　日期：2026-11-28
> 原文链接：https://arxiv.org/abs/2611.38668
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Reward models play a critical role in aligning large language models (LLMs) with human preferences. However, scalar reward models compress heterogeneous response qualities into one value, making the basis of a judgment difficult to inspect, while rubric-based generative judges make evaluation criteria explicit at the cost of high inference latency. We present Multi-Head ProbeRM, which learns five rubric-aligned dimension scores Accuracy, Compliance, Clarity, Coverage, and Fidelity from offline teacher supervision and computes them from one frozen prompt–response encoding. The rubric defines the scoring targets during training; inference requires only the prompt and response, with no separate evaluation prompts, rubric generation, or teacher-model calls. We LoRA-adapt Qwen3 as a scalar reward model, freeze the backbone, train five bounded linear probes on teacher-annotated scores across 9,400 preference pairs, and rank responses by the arithmetic mean of the five outputs. Across RewardBench 2, JudgeBench, RM-Bench, and xf-edu-preference, Qwen3-4B achieves 68.19%, 61.45%, 72.96%, and 61.50%, for a four-benchmark mean of 66.02%; Qwen3-8B achieves 69.51%, 65.32%, 73.00%, and 64.40%, for a mean of 68.06%. On xf-edu-preference, both models exceed the strongest evaluated 4B–8B scalar and generative baselines at 56.50% and 54.40%. In a matched timing study, ProbeRM is 4.48
×
\times
and 4.23
×
\times
faster than OpenRubric on the 1,000-pair xf-edu-preference test set, and it scores the full four-benchmark suite in 1,351.23 s and 1,997.19 s at 4B and 8B, 17.52
×
\times
and 20.65
×
\times
faster than AutoRubric. These results show that a shared representation can deliver rubric-aligned dimension feedback and accurate preference ranking with efficient scoring.
Keywords:
Large Language Models, Reward Modeling, Rubric-Based Evaluation, Hidden-State Probing, Multi-Dimensional Evaluation
Three approaches compare four candidate responses to a query: scalar reward scoring, rubric-based text generation, and direct prediction of five dimension scores with Multi-Head ProbeRM.
Figure 1. Comparison of reward-model outputs.Three approaches compare four candidate responses to a query: scalar reward scoring, rubric-based text generation, and direct prediction of five dimension scores with Multi-Head ProbeRM.
1. Introduction
Reward modeling is central to aligning LLMs with human preferences through reinforcement learning (Christiano et al., 2017; Ouyang et al., 2022). As LLMs increasingly mediate access to information through conversational systems, response quality can rarely be reduced to a single notion of goodness—it spans distinct criteria such as factual accuracy, instruction compliance, and contextual fidelity. A practical evaluator must therefore rank candidates at scale while exposing the multi-dimensional basis of its judgments and keeping scoring latency manageable in practice.
Figure 1 contrasts three paradigms for response scoring. First, conventional scalar reward models compress response quality into a single score learned from preference comparisons. While sufficient for basic ranking, this scalar hides which quality dimensions determine a judgment: a fluent but inaccurate answer and a correct but incomplete one can receive similar scores for completely different reasons. This opacity prevents fine-grained error diagnosis and targeted model improvement, reflecting broader limitations of single-scalar proxies under optimization pressure (Gao et al., 2023; Casper et al., 2023).
Rubric-based evaluation makes criteria explicit by decomposing response quality into natural-language requirements, yielding interpretable dimension-level judgments (Gunjal et al., 2026; Liu et al., 2026). Generative judges, however, must autoregressively generate and parse evaluation text for every candidate at test time, creating an inference bottleneck and inflating deployment cost as more dimensions are assessed. The central design question is how to retain rubric-level interpretability without token generation in the scoring loop.
Multi-attribute reward modeling and representation-based judging offer promising foundations for this goal. ArmoRM predicts broad human-preference attributes from frozen representations and learns a prompt-conditioned gating network for reward aggregation (Wang et al., 2024a). INSPECTOR extracts aspect-level evaluation signals via aspect-specific prompts and multi-layer hidden states (Li et al., 2026), while Xie et al. train probes over frozen representations to verify instance-specific rubric criteria (Xie et al., 2026a). However, existing representation-based approaches either rely on coarse, non-rubric attributes or still require dimension- and instance-specific prompts at test time, preventing plug-and-play reward computation from a single standard forward pass.
We propose Multi-Head ProbeRM, which distills a shared evaluation rubric—comprising 25 reusable criteria organized into Accuracy, Compliance, Clarity, Coverage, and Fidelity—into five parallel scoring heads over a single prompt–response representation. Because all five heads read the same hidden representation directly, ProbeRM produces both dimension-level diagnostics and an aggregated scalar reward in a single forward pass, eliminating test-time rubric generation or aspect-specific prompting.
To endow the shared representation with strong discriminative power before probe fitting, we adopt a two-stage training pipeline. First, we LoRA-adapt Qwen3 (Yang et al., 2025; Hu et al., 2021) as a standard scalar reward model using a Bradley–Terry objective on large-scale preference data, then freeze the adapted backbone. Second, we annotate 10,000 preference pairs with dual-teacher dimension scores and fit five bounded linear probes (on 9,400 training pairs) over multi-layer token representations. At inference, the mean of the five probe outputs serves directly as the final ranking score.
We evaluate Multi-Head ProbeRM at two Qwen3 scales (4B and 8B) on three public benchmarks—RewardBench 2, JudgeBench, and RM-Bench (Malik et al., 2025; Tan et al., 2024; Liu et al., 2025)—and the human-preference xf-edu-preference set, measuring pairwise ranking accuracy and end-to-end scoring latency under a matched timing protocol. Across all four evaluations, a single frozen representation yields rubric-level diagnostics, competitive ranking accuracy, and markedly lower inference cost than generative rubric judges.
Our main contributions are summarized as follows:
•	• Rubric quality without rubric inference. Five linear probes over one frozen prompt–response encoding distill a 25-criterion rubric into dimension-level scores and a scalar ranking reward in a single forward pass—no rubric generation, aspect prompting, or teacher calls at test time.

•	• Dimension scores that are causally faithful. Each probe drops sharpest under its own targeted degradation and correlates most strongly with its matching teacher dimension, showing that the shared representation disentangles the five criteria.

•	• Better rankings at a fraction of the cost. ProbeRM averages 66.02% and 68.06% across four benchmarks at 4B and 8B, surpasses the strongest 4B–8B baselines on xf-edu-preference by a clear margin, and scores the full suite 17.52×
\times

and 20.65×
\times

faster than AutoRubric (Xie et al., 2026b).

Figure 2. Overview of Multi-Head ProbeRM. (a) GPT-6.1-Sol generates and revises candidate rubrics, and Qwen3-8B validates them. After coding-rate compression, GPT-6.1-Sol generalizes the retained rubrics into 25 criteria across five dimensions. (b) DeepSeek-4.1-flash and GPT-6.1-Sol each assign integer scores in
[
]
[1,5]
; their per-dimension mean forms the training targets, which can take half-integer values. (c) Five independent probes learn from these targets using frozen LoRA-adapted Qwen3 features. The aggregation weights are all
w
k
=
w_{k}=1
, so the scalar reward is the arithmetic mean of the five outputs.Three stages show offline rubric generation, dual-teacher annotation, and probe training and inference. A shared rubric contains five dimensions with five criteria each. Two teachers provide integer scores, which are averaged without rounding to form training targets. A frozen LoRA-adapted Qwen3 encoder produces six-layer end-of-turn and answer-only mean features. The concatenated standardized feature feeds independent Accuracy, Compliance, Clarity, Coverage, and Fidelity probes, trained with Smooth L1 loss. Their continuous outputs are averaged with all aggregation weights set to one to obtain a scalar reward.
2. Related Works
2.1. Multi-Attribute Reward Modeling
Conventional scalar reward models compress human preferences into a single value (Ouyang et al., 2022), whereas direct alignment methods bypass explicit reward modeling altogether via an implicit policy parameterization (Rafailov et al., 2023), leaving no standalone, inspectable scorer. To make quality dimensions explicit during training, HelpSteer and HelpSteer2 introduce pointwise annotations across multiple response attributes (Wang et al., 2024c; Wang et al., 2024b). Building on frozen representations from a Bradley–Terry backbone, ArmoRM fits linear readouts for 19 attributes pooled from disparate datasets and learns a prompt-conditioned mixture-of-experts (MoE) gate to aggregate them for ranking (Wang et al., 2024a). While sharing the principle of probing frozen reward representations, Multi-Head ProbeRM departs from ArmoRM in both supervision and aggregation: rather than combining heterogeneous dataset attributes through a learned gating network, ProbeRM distills a unified, preference-derived rubric into five standardized dimensions via dual-teacher supervision and aggregates them with a simple arithmetic mean. This design evaluates every response under a consistent set of criteria and renders each dimension score
s
k
s_{k}
directly attributable as an exact
s
k
/
s_{k}/5
contribution to the final scalar reward.
2.2. Rubric-Guided Reward Modeling
LLM-as-a-Judge uses prompted language models to evaluate open-ended responses (Zheng et al., 2023). To make evaluation criteria explicit, subsequent methods condition judges on structured rubrics: Prometheus and Prometheus 2 generate natural-language feedback alongside scores from user-specified rubrics (Kim et al., 2024a; Kim et al., 2024b), while Rubrics as Rewards constructs task-specific criteria for open-ended reinforcement learning (Gunjal et al., 2026). Moving beyond manual rubric crafting, OpenRubrics automates rubric induction from preference data to train rubric-conditioned evaluators (Liu et al., 2026), and Auto-Rubric systematically induces, validates, revises, and compresses criteria for prompted judging (Xie et al., 2026b). Despite these advances, existing rubric-guided judges keep the rubric inside the inference loop, requiring rubric conditioning and autoregressive text generation at test time. In this work, we adopt Auto-Rubric’s induction and compression procedure purely offline to construct a unified rubric, and train Multi-Head ProbeRM to distill the resulting dimension scores into representation readouts. This shifts rubric usage from runtime prompt conditioning into offline supervision, yielding both dimension-level feedback and a scalar ranking reward directly from the prompt and response alone.
2.3. Representation-Based Reward Modeling
Representation-based judges read evaluation signals directly from hidden states rather than autoregressively decoding a textual verdict. INSPECTOR predicts teacher-provided aspect scores for reference-free evaluation and data filtering by constructing aspect-specific prompts and pooling features across selected layers (Li et al., 2026). Similarly, Xie et al. train frozen probes over representations conditioned on a prompt, response, and individual rubric criterion, aggregating criterion-satisfaction probabilities into rewards for group relative policy optimization (GRPO) (Xie et al., 2026a; Shao et al., 2024). While these methods avoid text generation, conditioning the backbone on each aspect prompt or criterion still requires a separate forward pass per evaluation target. Multi-Head ProbeRM eliminates this per-criterion overhead by mapping a single shared representation of the prompt–response pair
q
y
(q,y)
to five continuous rubric scores in parallel. All heads reuse the exact same backbone encoding, amortizing fine-grained rubric evaluation and scalar ranking into a single forward pass.
3. Our Method
Figure 2 illustrates the workflow of Multi-Head ProbeRM across three stages: constructing a shared rubric of 25 criteria organized into five dimensions, generating offline supervision by averaging integer scores from two teacher models, and fitting five linear probes whose mean yields the final reward. While the rubric defines the semantic target of each head during training, the adapted and frozen backbone encodes only the prompt and response. This design cleanly decouples the offline specification of evaluation criteria from their joint, single-pass computation at inference.
3.1. Rubric Generation
To ensure that each evaluation dimension maintains a consistent semantic meaning across diverse queries, all probe heads share a unified definition of response quality. We construct this standardized rubric offline by applying the preference-conditioned induction and compression procedure of Auto-Rubric (Xie et al., 2026b) to our preference training data, yielding a reusable hierarchy of dimensions and fine-grained criteria.
Preference-conditioned induction and validation.
From the General domain of the HelpSteer3-Preference training split (Wang et al., 2025), we filter out ties, empty responses, and duplicate pairs, and sample 70 preference pairs with distinct queries. Each instance
q
i
y
i
+
y
i
−
(q_{i},y_{i}^{+},y_{i}^{-})
consists of a query, a preferred response, and a rejected response. Given each pair, GPT-6.1-Sol (OpenAI, 2026) proposes a candidate rubric, which is then validated by a separate Qwen3-8B judge (Yang et al., 2025) tasked with ranking the two responses in a seeded randomized order (to mitigate position bias (Zheng et al., 2023)) without access to the ground-truth preference label. If the judge produces a valid strict ranking that aligns with the preference label, the rubric is retained; otherwise, GPT-6.1-Sol iteratively revises the rubric based on the judge’s feedback for re-evaluation. Allowing up to ten attempts per pair, this loop yields 68 validated rubrics, with two pairs reaching the attempt limit.
Coding-rate compression.
After Unicode and whitespace normalization, we remove exact duplicate rubrics and embed each unique rubric into a
d
=
d=1{,}024
-dimensional space using qwen3.7-text-embedding-flash (Qwen Team, 2026b). For any nonempty subset
𝒮
\mathcal{S}
of size
n
=
|
𝒮
|
n=|\mathcal{S}|
, let
E
𝒮
∈
ℝ
d
×
n
E_{\mathcal{S}}\in\mathbb{R}^{d\times n}
denote the matrix whose columns are the embeddings of the rubrics in
𝒮
\mathcal{S}
. We quantify the semantic diversity preserved by
𝒮
\mathcal{S}
via the lossy subspace coding rate (Ma et al., 2007):

𝒞
⁡
𝒮
=

log

det
I
d
+
E
𝒮

E
𝒮
⊤
ϵ

n
\mathcal{C}(\mathcal{S})=\frac{1}{2}\log\det\!\left(I_{d}+\frac{E_{\mathcal{S}}E_{\mathcal{S}}^{\top}}{\epsilon^{2}n}\right),

where
ϵ
=
\epsilon=0.5
and
𝒞
⁡
∅
=
\mathcal{C}(\emptyset)=0
. Following Auto-Rubric (Xie et al., 2026b), we process the deduplicated rubric pool in batches of ten, greedily adding the rubric that maximizes the marginal coding-rate gain
𝒞
⁡
𝒮
∪
{
r
}
−
𝒞
⁡
𝒮
\mathcal{C}(\mathcal{S}\cup\{r\})-\mathcal{C}(\mathcal{S})
until the gain falls below
or the batch is exhausted. This compression yields a compact core of 29 rubrics.
Generalization into shared dimensions.
GPT-6.1-Sol generalizes the 29 core rubrics into 25 reusable criteria, organized evenly (five per dimension) across the following five evaluation dimensions:
•	• Factual Accuracy & Context Consistency (D1): verifies factual correctness and consistency with supplied evidence.

•	• Strict Compliance with Requirements (D2): checks adherence to explicit instructions, constraints, and formatting rules.

•	• Clarity & Structured Presentation (D3): assesses readability, logical organization, and conciseness.

•	• Comprehensive & Coherent Coverage (D4): evaluates completeness and depth in addressing all parts of the query.

•	• Narrative & Context Fidelity (D5): measures stylistic continuity, tone alignment, and faithful preservation of contextual nuance.

The complete 25-criterion rubric is provided in Appendix A and establishes a unified semantic definition across all queries. In the subsequent offline annotation stage, both teacher models—GPT-6.1-Sol and DeepSeek-4.1-flash (DeepSeek, 2026)—score responses against these same five dimensions (‘D1–D5‘).
3.2. Data Construction
Each supervision instance is formatted as a preference triple
q
y
+
y
−
(q,y^{+},y^{-})
comprising the complete conversational context
q
q
, a preferred response
y
+
y^{+}
, and a rejected response
y
−
y^{-}
, with all original text and multi-turn message ordering preserved verbatim. We construct two datasets from these preference pairs: a large-scale preference corpus for Stage 1 backbone adaptation and a dimension-annotated subset for Stage 2 probe training.
Source cleaning and split isolation.
We pool Skywork-Reward-Preference-80K-v0.2 and HelpSteer3-Preference (Liu et al., 2024; Wang et al., 2025), containing 77,016 and 40,476 raw preference pairs, respectively. We filter out ties, empty or invalid responses, normalized-identical response pairs, exact duplicates, and duplicate instances with conflicting preference labels, while also quarantining any overlaps with evaluation benchmarks and historical hold-out sets. Deduplication and overlap matching apply NFKC normalization, Unicode case folding, and whitespace collapsing solely for identity comparison, leaving the raw model inputs unmodified. The resulting cleaned pool comprises 96,855 pairs. To prevent data leakage across training stages, we group instances by the normalized final non-empty user turn and partition them at the question-group level into 95,017 training pairs (80,869 groups) and 1,838 development pairs (1,641 groups). Stage 1 LoRA adaptation uses all 95,017 training pairs; Stage 2 probe training pairs are sampled strictly from the training split, whereas the 600-pair probe validation set is drawn from the development split, ensuring zero question-group overlap with either training stage.
Probe-training sample.
To construct the Stage 2 dataset, we curate 10,000 unique preference pairs comprising 9,400 training pairs drawn from the 95,017-pair training split and the fixed 600-pair validation set from the development split. Stratified sampling balances data source, topic, response length, and language without access to teacher annotations, while filtering out degenerate marker-only contexts and ensuring prompt uniqueness. The 600 validation pairs are held out solely for monitoring probe validation loss and checkpoint selection.
Dual-teacher annotation and target formation.
Both the probe-training and validation splits are annotated under the shared five-dimension rubric by two teacher models: DeepSeek-4.1-flash (DeepSeek, 2026) and GPT-6.1-Sol. Each teacher independently assigns an integer score in
{
}
\{1,2,3,4,5\}
to every response across all five dimensions. We align the two teacher exports by exact matching on the context, chosen response, and rejected response. For response
i
i
and dimension
k
k
, we compute the ground-truth target as their unrounded arithmetic mean:

t
i

k
=
d
i

k
+
g
i

k
t_{ik}=\frac{d_{ik}+g_{ik}}{2},

where
d
i

k
d_{ik}
and
g
i

k
g_{ik}
denote the integer scores from DeepSeek-4.1-flash and GPT-6.1-Sol, respectively. Retaining this unrounded mean places the training targets on a fine-grained
-point grid in
[
]
[1,5]
(as illustrated in Figure 2(b)–(c), where individual teacher integer scores are averaged to supervise the probes). Across the 10,000 preference pairs, this process yields 20,000 scored responses and 100,000 dimension-level supervision targets.
3.3. Reward Model Training and Inference
LoRA adaptation with pairwise outcome rewards.
In Stage 1, we adapt Qwen3-4B and Qwen3-8B into scalar outcome reward models via LoRA on the 95,017 training pairs from Section 3.2. For each prompt–response pair
q
y
(q,y)
, the adapted model outputs a scalar logit
r
θ

q
y
r_{\theta}(q,y)
, where
θ
\theta
denotes the trainable LoRA and scalar-head parameters. Given a preference triple
q
y
+
y
−
(q,y^{+},y^{-})
with
y
+
≻
y
−
y^{+}\succ y^{-}
, we minimize the Bradley–Terry pairwise loss (Bradley and Terry, 1952):

ℒ
BT

q
y
+
y
−
\displaystyle\mathcal{L}_{\mathrm{BT}}(q,y^{+},y^{-})

=
−
log
⁡
sigmoid
⁡
r
θ

q
y
+
−
r
θ

q
y
−
\displaystyle=-\log\operatorname{sigmoid}\!\left(r_{\theta}(q,y^{+})-r_{\theta}(q,y^{-})\right),

averaged over the training set. Once adaptation completes, we freeze both the base and LoRA weights, preserving the preference-aligned backbone as a fixed feature extractor for Stage 2.
Frozen representation extraction and probe parameterization.
Using the frozen adapted backbone, we extract a multi-layer representation for each prompt–response pair
q
y
(q,y)
with thinking mode disabled and a maximum sequence length of 4,096 tokens (truncating overlength inputs to keep the first 512 and last 3,584 tokens). Across six selected layers
ℒ
=
{
}
\mathcal{L}=\{10,15,21,26,31,36\}
, we concatenate the final assistant end-of-turn state
h
ℓ
eot
h_{\ell}^{\mathrm{eot}}
(falling back to the last valid token if truncated) and the mean state over answer-token positions
𝒜
\mathcal{A}
(excluding prompt, end-of-turn, and padding tokens):

x
⁡
q
y
\displaystyle x(q,y)

=
[
h
ℓ
eot
;
h
¯
ℓ
ans
]
ℓ
∈
ℒ
∈
ℝ
D
\displaystyle=\big[h_{\ell}^{\mathrm{eot}}\,;\,\bar{h}_{\ell}^{\mathrm{ans}}\big]_{\ell\in\mathcal{L}}\in\mathbb{R}^{D},

h
¯
ℓ
ans
\displaystyle\bar{h}_{\ell}^{\mathrm{ans}}

=
|
𝒜
|

∑
t
∈
𝒜
h
ℓ
t
\displaystyle=\frac{1}{|\mathcal{A}|}\sum_{t\in\mathcal{A}}h_{\ell,t},

where
H
H
denotes the hidden size and
D
=

H
D=12H
, yielding
D
=
D=30{,}720
for Qwen3-4B and
D
=
D=49{,}152
for Qwen3-8B.
Next, we standardize each feature coordinate
j
∈
{
…
D
}
j\in\{1,\ldots,D\}
using the population mean
μ
j
\mu_{j}
and standard deviation
σ
j
\sigma_{j}
computed strictly over the 18,800 training responses (from the 9,400 probe-training pairs):

z
j

q
y
=
x
j

q
y
−
μ
j
max
⁡
σ
j
−
z_{j}(q,y)=\frac{x_{j}(q,y)-\mu_{j}}{\max(\sigma_{j},10^{-4})}.

The resulting statistics
μ
σ
(\mu,\sigma)
are fixed and applied unchanged to all validation and benchmark inputs.
Finally, for each dimension
k
∈
{
…
}
k\in\{1,\ldots,5\}
(ordered as D1–D5), we parameterize an independent bounded linear probe (Alain and Bengio, 2016; Belinkov, 2022):

s
k

q
y
\displaystyle s_{k}(q,y)

=
+

sigmoid
⁡
𝐰
k
⊤

z

q
y
+
b
k
∈
[
]
\displaystyle=1+4\,\operatorname{sigmoid}\!\left(\mathbf{w}_{k}^{\top}z(q,y)+b_{k}\right)\in[1,5],

where
𝐰
k
∈
ℝ
D
\mathbf{w}_{k}\in\mathbb{R}^{D}
and
b
k
∈
ℝ
b_{k}\in\mathbb{R}
are the trainable weight vector and bias of head
k
k
. All five heads share the standardized feature vector
z
⁡
q
y
z(q,y)
but are trained and checkpoint-selected independently per dimension.
Pointwise training with mean targets.
For each head
k
k
, we train on the set of 18,800 individual training responses
𝒟
tr
\mathcal{D}_{\mathrm{tr}}
by minimizing the Smooth L1 loss (Huber, 1964) against the dual-teacher target
t
i

k
t_{ik}
:

ℒ
k
=
|
𝒟
tr
|

∑
i
∈
𝒟
tr
ℓ
SL1

s
k

q
i
y
i
t
i

k
\mathcal{L}_{k}=\frac{1}{|\mathcal{D}_{\mathrm{tr}}|}\sum_{i\in\mathcal{D}_{\mathrm{tr}}}\ell_{\mathrm{SL1}}\!\left(s_{k}(q_{i},y_{i}),t_{ik}\right).

Each head is optimized using full-batch AdamW (Loshchilov and Hutter, 2019) across a six-configuration grid combining learning rates
{
−
×
−
−
}
\{10^{-4},3\times 10^{-4},10^{-3}\}
and weight decays
{
−
−
}
\{10^{-4},10^{-2}\}
. We initialize the weights to zero and set the bias to the logit-transformed training-set mean target. Training runs for up to 600 epochs with early stopping (patience 60, minimum validation-loss improvement
−
10^{-7}
), retaining for each head the checkpoint that achieves the lowest Smooth L1 loss on the validation set.
Inference and scalar reward.
At test time, evaluating a candidate pair
q
y
(q,y)
requires only a single forward pass through the frozen backbone, followed by multi-layer pooling, coordinate standardization, and parallel evaluation of the five linear probes. Setting the dimension aggregation weights in Figure 2(c) to equal unity (
α
k
=
\alpha_{k}=1
, or
w
k
=
w_{k}=1
if matching the figure notation), we compute the final scalar reward as

R
⁡
q
y
=

∑
k
=
s
k

q
y
R(q,y)=\frac{1}{5}\sum_{k=1}^{5}s_{k}(q,y).

This single-pass procedure simultaneously exposes the five dimension scores
{
s
k

q
y
}
k
=
\{s_{k}(q,y)\}_{k=1}^{5}
for fine-grained diagnostic inspection and provides
R
⁡
q
y
R(q,y)
for direct pairwise preference ranking.
4. Experiments
4.1. Datasets and Experiment Settings
Training data.
Following the cleaning and question-grouped splitting protocol in Section 3.2, Stage 1 LoRA adaptation trains on all 95,017 preference pairs (with 1,838 pairs held out as the source development set). Stage 2 probe training uses the 10,000 dual-teacher annotated pairs, split into 9,400 training pairs (18,800 responses) and 600 validation pairs (1,200 responses).
Model and optimization settings.
We evaluate Qwen3-4B and Qwen3-8B after LoRA adaptation as scalar outcome reward models on the full 95,017-pair training split using Equation 3. The adapted backbones are frozen, and the five linear probes are trained on cached hidden-state features using the Smooth L1 objective and optimization settings of Section 3.3. Each head is selected independently by its lowest development loss; benchmark scores are never used for selection. The maximum input length is 4,096 tokens, with a 512-token prefix and the remaining tail retained for longer inputs, and the fixed mean of the five predicted scores is used for ranking.
Hardware.
The experimental server is equipped with two NVIDIA V100-SXM2 GPUs, each with 32 GB of device memory, 24 vCPUs on an Intel Xeon Platinum 8255C processor at 2.50 GHz, and 86 GB of system memory.
4.2. Performance of Multi-Head ProbeRM
4.2.1. Benchmarks
We evaluate response ranking across four benchmarks spanning diverse evaluation aspects: general candidate selection (RewardBench 2), factual and reasoning correctness (JudgeBench), style-controlled robustness (RM-Bench), and domain-specific educational preferences (xf-edu-preference). Multi-Head ProbeRM scores each candidate response via the scalar reward
R
⁡
q
y
R(q,y)
in Equation 8. Following standard protocol, we report the official aggregate accuracy for each benchmark, along with their unweighted mean (Avg) across all four benchmarks.
RewardBench 2 (Malik et al., 2025) contains 1,865 evaluation groups across Factuality, Precise Instruction Following, Math, Safety, Focus, and Ties. The first five categories require the correct response to outrank three incorrect candidates. The Ties category measures how scores distinguish incorrect responses while treating equally valid responses consistently.
JudgeBench (Tan et al., 2024) tests whether a judge can distinguish a correct response from an incorrect one on knowledge, reasoning, mathematics, and coding problems. We report the overall score over 620 pairs, combining the GPT and Claude subsets with the benchmark’s official single-game aggregation.
RM-Bench (Liu et al., 2025) evaluates sensitivity to subtle content differences under changes in response length and formatting. It contains 1,327 prompts across Chat, Code, Math, and Safety. Each prompt has three preferred and three rejected responses in concise, detailed plain-text, and detailed Markdown styles, yielding 11,943 pairwise comparisons. We report the overall score aggregated across the Easy, Normal, and Hard conditions and the four domains using the benchmark’s averaging scheme.
xf-edu-preference contains 1,000 human-preference pairs comprising 2,000 candidate responses from real educational applications. The four scenarios are Chinese language arts AI analysis, Chinese language arts interactive video, English AI analysis, and English interactive video, with 250 pairs per scenario. Both the questions and candidate responses originate from actual application use, and all evaluation inputs are dialogue text, including those from the interactive-video scenarios. Professional teachers with relevant subject expertise select the preferred response under established annotation rules, with model identities hidden and candidate order randomized to suppress the position bias reported for LLM judges (Zheng et al., 2023). Each pair has one preferred response. We report the number of correct selections divided by all 1,000 pairs; predicted ties, refusals, and unparseable judgments count as errors. These pairs are reserved for final testing and are also used for the timing evaluation. The labels assess overall preference ranking rather than individual rubric dimensions. Appendix D details the annotation, scoring, and test-isolation protocol.
All benchmark scores are reported as percentages. The AVG column in Table 1 is the arithmetic mean of RewardBench 2, JudgeBench, RM-Bench, and xf-edu-preference.
4.2.2. Baselines
We compare Multi-Head ProbeRM with general-purpose and rubric-based generative judges, learned reasoning judges, and pretrained scalar reward models in Table 1. Controls for LoRA adaptation and probe design use the same Qwen3 backbones and data splits and are reported separately in Table 2.
General and rubric-based judges. The general-purpose judges are GPT-4o (OpenAI, 2024), Claude-3.5-Sonnet (Anthropic, 2024), Qwen3-32B (Yang et al., 2025), Qwen3.8-flash-next (Qwen Team, 2026a; Qwen Team, 2026c), and GLM5.3-flash (Zhipu AI, 2026). We also evaluate Qwen3-4B and Qwen3-8B using the official prompt for each benchmark, labeled “official prompts” in the result tables. We evaluate AutoRubric (Xie et al., 2026b) with Qwen3-4B and Qwen3-8B, using the fixed HelpSteer3 rubric prompt to rank candidate responses jointly. OpenRubric-4B and OpenRubric-8B (Liu et al., 2026) first generate a rubric from the request, then use a rubric-conditioned judge to compare responses. The rubric-based methods apply explicit natural-language criteria during inference.
Learned reasoning judges. We include RM-R1-DeepSeek-Distilled-Qwen-7B and RM-R1-Qwen-Instruct-7B (Chen et al., 2025b), which learn rubric-guided evaluation through reasoning-chain distillation and reinforcement learning, and JudgeLRM-7B (Chen et al., 2025a), which trains a reasoning judge with outcome-driven rewards. These baselines compare our offline rubric supervision with learned generative evaluation.
Pretrained scalar reward models. We compare with Llama-3-OffsetBias-RM-8B (Park et al., 2024), InternLM2-7B-Reward (Cai et al., 2024), Skywork-Reward-Llama-3.1-8B-v0.2 (Liu et al., 2024) (abbreviated as Skywork-8B-v0.2), and ArmoRM-8B-v0.1 (Wang et al., 2024a). These models assign a scalar reward to each prompt–response pair for ranking. ArmoRM combines multiple reward objectives through a gating network, providing a comparison with our fixed averaging of dimension scores.
4.2.3. Performance
Table 1 summarizes performance across the four benchmarks. Qwen3-4B and Qwen3-8B reach AVG scores of 66.02% and 68.06%, respectively. Scaling from 4B to 8B improves RewardBench 2 by 1.32 points, JudgeBench by 3.87 points, RM-Bench by 0.04 points, xf-edu-preference by 2.90 points, and AVG by 2.04 points. On xf-edu-preference, the two models score 61.50% and 64.40%, above the strongest scalar baseline in the table (Skywork-8B-v0.2 at 56.50%) and the strongest listed 4B–8B generative baseline (Qwen3-8B with official prompts at 54.40%). Both models also exceed the 60.10% score of GLM5.3-flash, the best-performing general-purpose judge on this test set.
Comparison with rubric-based judges.
Against OpenRubric, Multi-Head ProbeRM improves JudgeBench, RM-Bench, and xf-edu-preference by 19.68, 4.73, and 11.10 points at 4B, and by 25.16, 4.73, and 11.90 points at 8B, respectively. Against AutoRubric, the corresponding gains are 43.39, 18.73, and 10.60 points at 4B, and 12.58, 10.86, and 13.90 points at 8B. OpenRubric results are unavailable for RewardBench 2, so we restrict these comparisons to the reported benchmarks. The gains on RM-Bench show that the learned dimension scores remain useful under changes in response style while avoiding autoregressive judging.
Effect of backbone scale.
The 4B-to-8B improvements are consistent across all four benchmarks, with the largest gain on JudgeBench, followed by xf-edu-preference. This scaling trend indicates that the probe readout can exploit the additional evaluative information in the larger LoRA-adapted representation.
Model
RewardBench 2(%)
JudgeBench(%)
RM-Bench(%)
xf-edu-preference(%)
AVG(%)
General-purpose LLM judges
GPT-4o
Claude-3.5-Sonnet
Qwen3-32B
Qwen3.8-flash-next
GLM5.3-flash
4B–8B reward models and judges
Qwen3-4B (official prompts)
Qwen3-8B (official prompts)
Skywork-8B-v0.2
ArmoRM-8B-v0.1
OpenRubric-4B
OpenRubric-8B
RM-R1-DeepSeek-Distilled-Qwen-7B
RM-R1-Qwen-Instruct-7B
Qwen3-4B-AutoRubric (helpsteer3)
Qwen3-8B-AutoRubric (helpsteer3)
InternLM2-7B-Reward
Llama-3-OffsetBias-RM-8B
JudgeLRM-4B
JudgeLRM-7B
JudgeLRM-8B
Multi-Head ProbeRM (ours)
Qwen3-4B
Qwen3-8B
Table 1. Performance on RewardBench 2, JudgeBench, RM-Bench, and xf-edu-preference. Scores are percentages; higher is better. AVG is the arithmetic mean of the four benchmark scores. Rows labeled “official prompts” use each benchmark’s official prompt. A dash denotes an unavailable result.
4.3. Efficiency Comparison
Eight scatter plots compare runtime and benchmark scores for the 4B and 8B ProbeRM models and their baselines across four benchmarks. The lower panels include magnified views of scalar reward models with runtimes near 410, 430, and 770 seconds.
Figure 3. Runtime and benchmark performance. The upper and lower rows compare the 4B and 8B versions of Multi-Head ProbeRM with the indicated baselines. Columns show RewardBench 2, JudgeBench, RM-Bench, and xf-edu-preference. Horizontal axes show total inference time in seconds on a logarithmic scale; vertical axes show benchmark scores in percent. Each model is timed on the full evaluation set of the corresponding benchmark, so the xf-edu-preference panels use the same 1,000 test pairs for accuracy and timing; the exact times are listed in Appendix E. Insets magnify the cluster of scalar reward models, which finish RewardBench 2 and RM-Bench in roughly 400–440 s and xf-edu-preference in roughly 660–780 s.Eight scatter plots compare runtime and benchmark scores for the 4B and 8B ProbeRM models and their baselines across four benchmarks. The lower panels include magnified views of scalar reward models with runtimes near 410, 430, and 770 seconds.
Figure 3 compares runtime with benchmark accuracy. We time every model on the full evaluation set of each benchmark, namely the 1,865 RewardBench 2 groups, 620 JudgeBench pairs, 11,943 RM-Bench comparisons, and 1,000 xf-edu-preference pairs, under a fixed two-GPU protocol. Appendix E reports the per-benchmark times and their totals. Multi-Head ProbeRM computes five dimension scores from one shared backbone encoding of each candidate, without generating rubric or evaluation text.
Comparison with generative judges.
On xf-edu-preference, ProbeRM takes 545.58 s at 4B and 788.09 s at 8B, whereas OpenRubric takes 2,445.20 s and 3,337.09 s, so ProbeRM is
×
4.48\times
and
×
4.23\times
faster, respectively. The gap widens on other benchmarks, where rubric and judgment generation dominates the cost: on RM-Bench, OpenRubric needs 15,036.06 s and 16,956.08 s,
×
40.48\times
and
×
30.35\times
the 371.47 s and 558.68 s of ProbeRM. Against AutoRubric, the per-benchmark speedups at 4B and 8B range from
×
1.91\times
and
×
1.94\times
on xf-edu-preference to
×
50.47\times
and
×
60.49\times
on RM-Bench, and the totals are 1,351.23 s and 1,997.19 s vs. 23,667.58 s and 41,233.21 s, i.e.,
×
17.52\times
and
×
20.65\times
faster over the full suite. The two reasoning judges are slower still: at 8B, ProbeRM is
×
311.7\times
and
×
54.0\times
faster than the two RM-R1 variants on JudgeBench, and
×
181.7\times
and
×
111.6\times
faster than RM-R1-DeepSeek-Distilled and RM-R1-Qwen-Instruct on RM-Bench, respectively, though the margin narrows to
×
2.69\times
and
×
1.86\times
on xf-edu-preference. Moving rubric supervision into probe heads removes autoregressive judging from reward computation while retaining dimension-level feedback.
Comparison with scalar reward models.
ProbeRM-4B is the fastest model in the comparison: its total of 1,351.23 s is below every scalar reward model (1,625.86–1,806.10 s), and it also leads on each benchmark individually, taking 335.13 s on RewardBench 2, 99.04 s on JudgeBench, 371.47 s on RM-Bench, and 545.58 s on xf-edu-preference. At 8B, ProbeRM completes the suite in 1,997.19 s, 10.6% to 22.8% slower than the scalar models (1,625.86–1,806.10 s) while additionally returning five dimension-level scores, and it remains
×
4.23\times
faster than OpenRubric on xf-edu-preference. Scalar models therefore retain a modest timing advantage at the matched 8B scale, but all generative judges in the timing study are slower than ProbeRM at both scales.
4.4. Directional Dimension Destruction
We test whether each probe head is most sensitive to degradation of its corresponding quality dimension. We randomly sample 200 examples from a mixture of public datasets, excluding overlap with the training set, and use the high-quality response from each example as the original. DeepSeek-4.1-flash edits each original response separately along five dimensions: Accuracy, Compliance, Clarity, Coverage, and Fidelity. Human reviewers check and correct the edits so that each variant primarily degrades the intended dimension. This produces five paired sets of 200 responses, all scored alongside the originals by Qwen3-4B Multi-Head ProbeRM.
For an edit targeting dimension
k
k
, let
y
~
i
k
\widetilde{y}_{i}^{(k)}
denote the degraded version of response
y
i
y_{i}
to prompt
q
i
q_{i}
. The mean score decrease on head
j
j
is

Δ
k
j
=

∑
i
=
[
s
j

q
i
y
i
−
s
j

q
i
y
~
i
k
]
\Delta_{k,j}=\frac{1}{200}\sum_{i=1}^{200}\left[s_{j}(q_{i},y_{i})-s_{j}(q_{i},\widetilde{y}_{i}^{(k)})\right],

where a positive value indicates a decrease after degradation. We also measure the target-head decrease rate: the proportion of pairs in which the degraded response receives a lower score on the targeted dimension.
Five radar charts compare original and degraded responses across five quality dimensions. In each chart, the targeted dimension has the largest mean score decrease.
Figure 4. Directional dimension destruction on 200 examples scored by Qwen3-4B Multi-Head ProbeRM. Blue and orange profiles show mean scores before and after targeted degradation. D1–D5 correspond to Accuracy, Compliance, Clarity, Coverage, and Fidelity. Each targeted head has the largest mean score decrease, highlighted in red. Panels share a nonlinear radial scale; annotations report decreases in the original score units.Five radar charts compare original and degraded responses across five quality dimensions. In each chart, the targeted dimension has the largest mean score decrease.
As shown in Figure 4, the targeted head records the largest mean score decrease in every set. The decreases for Accuracy, Compliance, Clarity, Coverage, and Fidelity are 0.153, 0.633, 0.929, 0.140, and 0.174, respectively. Their decrease rates are 88.0% (176/200), 95.5% (191/200), 100.0% (200/200), 87.5% (175/200), and 100.0% (200/200), with no ties. The heads therefore capture the intended degradation both in the mean score profiles and across individual responses. Edits also affect related dimensions: Clarity degradation, for example, reduces Compliance by 0.858 alongside the 0.929 decrease in Clarity. The consistently largest decrease on the targeted head shows that the five outputs distinguish the corresponding aspects of response quality and provide useful dimension-level feedback. The complete before/after profiles, cross-head decrease matrix, and target-head decrease counts are reported in Appendix C.
5. Analysis
5.1. Probe-Head Analysis

Figure 5. Specialization of the five probe heads. (a) Differences in the normalized share of absolute block-logit contributions between each head and the mean of the other four, measured on 1,200 development responses and expressed in percentage points. The six EOT blocks and six answer-token mean blocks are grouped separately, and boxes mark each head’s largest positive and negative differences. (b) Pearson correlations between prediction and teacher-label residuals after regressing each dimension on the mean of its other four dimensions. (c) Two-dimensional projection of normalized probe weights after removing their shared direction.A three-panel figure shows feature-use differences across EOT and answer-token mean blocks, residual prediction-label correlations, and the projected residual weight directions of five heads.
We analyze the five probe heads on 1,200 development-set responses. Figure 5(a) compares each head’s normalized share of absolute block-logit contributions against the average of the other four heads. D1 emphasizes layer-21 mean-pooled features (+2.95 percentage points), whereas D2 favors layer-26 EOT features (+3.88 points). D3 shows a relative preference for layer-21 EOT features (+1.57 points), while D4 and D5 exhibit smaller deviations. These patterns reveal different allocations of feature contributions across layers and pooling strategies.
After removing the shared direction from normalized probe weights, Figure 5(c) shows distinct residual directions, particularly for D1 and D3. The two-dimensional projection preserves 69.2% of the residual weight energy. To examine dimension specificity, we separately regress each prediction and label dimension on the mean of its other four dimensions and correlate the resulting residuals. Figure 5(b) shows that each head retains its strongest residual correlation with its corresponding label, with diagonal Pearson correlations ranging from 0.59 to 0.79. Together, these results support dimension-specific specialization in feature use and scoring alongside shared structure.
5.2. Ablation Study
We examine how backbone adaptation, feature pooling, layer selection, and dimension-specific probes affect response ranking. Full uses the frozen LoRA-adapted backbone, concatenates EOT and answer-token mean features from six decoder layers, and averages the outputs of five independent probes. Table 2 reports the arithmetic mean of the official scores on RewardBench 2, JudgeBench, RM-Bench, and xf-edu-preference for each configuration at both model scales. Each benchmark receives equal weight; the final AVG column averages the 4B and 8B results.
Configuration
Qwen3-4B
Qwen3-8B
AVG
Full
w/o LoRA
LoRA-only
EOT-only
Mean-only
Last-layer only
Single scalar probe
Table 2. Ablation results. Each model column reports the arithmetic mean of its scores on RewardBench 2, JudgeBench, RM-Bench, and xf-edu-preference. AVG averages the two model columns. All scores are percentages; higher is better.
LoRA adaptation.
The w/o LoRA variant extracts features from the pretrained backbone without LoRA adaptation. Its four-benchmark mean falls from 66.02% to 64.68% at 4B and from 68.06% to 66.00% at 8B, corresponding to decreases of 1.34 and 2.06 percentage points. The decline at both scales supports adapting the backbone before freezing its representations for probe training.
The LoRA-only variant is the scalar outcome reward model obtained from the initial Bradley–Terry adaptation stage. Full improves its four-benchmark mean from 61.25% to 66.02% at 4B and from 62.46% to 68.06% at 8B, gains of 4.77 and 5.60 percentage points. This comparison measures the combined benefit of the additional teacher supervision and rubric readouts on top of the adapted backbone.
Pooling strategy.
EOT-only retains the end-of-turn features, whereas Mean-only retains the answer-token mean features. Relative to Full, EOT-only lowers the mean by 0.71 points at 4B and 0.38 points at 8B; Mean-only produces larger decreases of 2.07 and 2.20 points. EOT-only outperforms Mean-only at both scales, indicating a stronger standalone ranking signal in the EOT representation. Combining the two feature types yields the highest mean scores, suggesting that answer-token mean features complement the EOT features.
Layer selection.
Last-layer only restricts feature extraction to the final decoder layer instead of combining six layers. It yields 65.18% at 4B and 67.88% at 8B, falling below Full by 0.84 and 0.18 points. The multi-layer representation improves the four-benchmark mean at both scales, with a larger benefit at 4B. This result supports retaining intermediate-layer features alongside the final-layer representation.
Dimension-specific probes.
Single scalar probe uses the same LoRA checkpoint and the same multi-layer EOT and answer-token mean features as Full, but predicts one scalar target: the mean of the five teacher-derived dimension targets,
t
¯
i
=

∑
k
=
t
i

k
\bar{t}_{i}=\frac{1}{5}\sum_{k=1}^{5}t_{ik}
. Full fits each dimension separately before averaging its predictions. The scalar probe yields 65.85% at 4B and 66.98% at 8B, decreases of 0.17 and 1.08 points relative to Full. The advantage of the five-head configuration is larger at 8B, while the 4B results remain close. Across the two scales, Full reaches 67.04% compared with 66.42% for the single scalar probe. Thus, the five-head design retains interpretable dimension-level scores and achieves higher average ranking performance in this comparison.
6. Conclusion
We presented Multi-Head ProbeRM, which connects a shared rubric derived from preference data to five interpretable quality scores and a scalar ranking reward. The rubric defines the offline supervision, while all five scores are computed from one frozen prompt–response representation. After LoRA adaptation of Qwen3 with a Bradley–Terry loss on source preference pairs, five independent probes learn Accuracy, Compliance, Clarity, Coverage, and Fidelity from the mean of two teachers’ integer scores. The arithmetic mean of the five probe outputs provides a scalar reward with an explicit contribution from each dimension. This design retains rubric-aligned feedback and computes all five scores from the prompt and response alone.
Experiments on RewardBench 2, JudgeBench, RM-Bench, and xf-edu-preference demonstrate strong ranking performance, with four-benchmark averages of 66.02% and 68.06% for the 4B and 8B models. The 8B model reaches 64.40% on xf-edu-preference, exceeding the scalar and generative baselines reported for this test set. In the matched timing study, OpenRubric takes 4.48
×
\times
and 4.23
×
\times
as long as our 4B and 8B models on xf-edu-preference, where all 1,000 pairs receive human preference labels, and AutoRubric takes 17.52
×
\times
and 20.65
×
\times
as long over the full four-benchmark suite. Targeted degradation and probe-head analyses further support the dimension specificity of the learned scores. These findings show that offline rubric supervision can combine interpretable feedback, efficient inference, and accurate preference ranking in a single reward model.
7. Limitations
The shared rubric is induced from 70 preference pairs in the General domain of HelpSteer3-Preference, so the five dimensions reflect that narrow sample; code and mathematics are covered only through the generalization into 25 criteria, and the criteria are fixed rather than adapted per query. The teacher model GPT-6.1-Sol is a closed-source hosted API, so its scores cannot be audited or reproduced as model versions change. Averaging two integer scores places targets on a 0.5-point grid with at most nine values per dimension, which limits supervision resolution. AVG averages four benchmarks of differing size and difficulty, from 620 JudgeBench pairs to 11,943 RM-Bench comparisons, and is a descriptive summary rather than a calibrated measure of general judging ability.
Ethics and Privacy Statement
The xf-edu-preference test set is derived from real educational applications and underwent privacy protection and de-identification before use. Professional teachers annotate preferences under established rules, with model identities hidden and candidate order randomized. All 1,000 pairs are reserved for final evaluation and are excluded from rubric construction, LoRA adaptation, probe training. Appendix D describes the data and annotation protocol.