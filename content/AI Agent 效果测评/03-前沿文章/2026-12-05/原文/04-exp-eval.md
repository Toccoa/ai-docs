# 原文存档｜Explanation-Guided Distillation for Human-Aligned LLM-Judges

> 来源：arXiv:2611.37828v1（cs.CL）　｜　日期：2026-11-27
> 原文链接：https://arxiv.org/abs/2611.37828
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Large language models (LLMs) are increasingly used as automated evaluators designed to emulate human judgment, yet reliably matching human ratings remains a challenge. Prompted LLM judges often lack task-specific supervision, while specialized reward models are prone to overfitting. We propose Exp-Eval, a framework that combines the strengths of both approaches by distilling structured, criterion-level explanations from a strong LLM judge into lightweight models trained on task-specific supervised data. The system decomposes evaluation into two components: a rating module that predicts human scores and an explainer module that generates structured evidence to support those predictions. To promote the usefulness of the explanations and encourage exploration of the explanation space, Exp-Eval introduces an RLHF-based training procedure for the explainer module. The explainer is first fine-tuned on teacher-generated explanations and then refined via RLHF, using a reward signal provided by the rating module, which is constructed based on observed ratings in the supervised data. To improve robustness under distribution shift, we introduce an online active ensembling strategy that dynamically combines the rating module’s scores with the teacher’s ratings under a label query-budget, with provable sublinear regret guarantees. Experiments across diverse domains show that Exp-Eval improves correlation with human judgments over strong LLM-as-a-judge baselines while maintaining efficiency. These results demonstrate that Exp-Eval offers a flexible, efficient, and human-aligned solution for scalable system evaluation.

1 Introduction
AI systems increasingly rely on automated evaluation to scale development. Because human evaluation is too slow and expensive for rapid iteration, large foundation models are routinely used as evaluators, a practice termed LLM-as-a-judge Clark et al. (2021); Zheng et al. (2023); Liu et al. (2023). However, reliably matching human ratings remains challenging as human preferences are noisy, heterogeneous, and sensitive to subtle aspects of output quality.
Most prior work follows one of two directions. First, prompting frontier models Dubois et al. (2023); Kim et al. (2024); Saha et al. (2024); Wang et al. (2024); Trivedi et al. (2024); Yuan et al. (2024); Zhang et al. (2024); Li et al. (2025); D’Souza et al. (2025), which have broad world-knowledge but do not incorporate task-specific training. Second, training reward models on preference data Chen et al. (2021); Hou et al. (2024), which can adapt to specific domains, but learning a single scalar function from limited data can be brittle and prone to distribution shift.
To overcome these complementary limitations, this paper introduces Exp-Eval, an evaluation framework that combines the task-specific calibration of lightweight models with the broad prior knowledge of frontier LLM judges. Our central contribution is a structured distillation approach, where the outputs of a large teacher model are distilled into two cooperating lightweight components: an explainer module that generates structured evidence, and a rating module that predicts human ratings conditioned on these explanations.
While standard supervised fine-tuning (SFT) can teach a model to generate explanations, it often fails to explore the diverse space of possible rationales to find those most useful for predicting the actual rating. To address this problem, we propose a training method for the explainer module using Reinforcement Learning from Human Feedback (RLHF) Ouyang et al. (2022), enabling it to collaborate with the rating module and learn to generate better explanations. Importantly, we use the rating module itself to compute the reward. By rewarding explanations that maximize the likelihood of the observed ratings, the explainer learns to generate evidence tailored specifically to support the rating module’s performance.
Finally, because lightweight evaluators and frontier judges have complementary strengths (task-specific calibration vs. robustness), we propose an online active ensembling strategy for inference. This mechanism adaptively combines their ratings under a human label query budget, yielding provable sublinear regret guarantees to approach the performance of the best fixed ensemble (Figure 1).
We evaluate Exp-Eval across diverse domains, including text summarization, AI assistant safety, personalized recommendation, and AI-generated image evaluation. Across all tasks, Exp-Eval tends to achieve stronger correlations with human judgments than strong LLM-as-a-judge baselines while maintaining inference efficiency. The main contributions of this paper are:
•	• The Exp-Eval Framework: An evaluation method that distills structured, criterion-level explanations from a frontier teacher into lightweight, collaborating explainer and rating modules.

•	• Rating-Guided RLHF: A training procedure that optimizes the explainer module to generate rationales that explicitly improve the rating module’s predictive performance.

•	• Online Active Ensembling: A robust, budget-aware inference strategy with theoretical regret guarantees that dynamically combines specialized lightweight models with generalist teachers.

Figure 1: Overview of Exp-Eval. (a) Training: A teacher model (e.g., a frontier LLM) generates structured explanations
𝒆
=
{
e
e
…
e
k
}
{\bm{e}=\{e_{1},e_{2},\ldots,e_{k}\}
for an input–output pair
𝒙
𝒚
({\bm{x},{\bm{y})
from the dataset
𝒟
:=
𝒙
𝒚
r
{\mathcal{D}:={({\bm{x},{\bm{y},r)}
, where
r
r
denotes the rating corresponding to
𝒙
𝒚
({\bm{x},{\bm{y})
. The Rating Module
ℛ
\mathcal{R}
is trained via SFT to predict ratings
r
r
given
𝒙
𝒚
𝒆
({\bm{x},{\bm{y},{\bm{e})
. The Explainer Module
ℰ
\mathcal{E}
is first distilled from the teacher explanations and then refined via RLHF, using
ℛ
\mathcal{R}
as the reward model (Eqs. 1–2). (b) Online Inference: The Explainer Module
ℰ
\mathcal{E}
generates explanations
𝒆
~
\tilde{\bm{e}
for test inputs, which are passed to the Rating Module
ℛ
\mathcal{R}
to produce the rating
r
^
m
\hat{r}_{m}
. With probability
ψ
\psi
(Eq. 5), the teacher model is queried to obtain the rating
r
^
a
\hat{r}_{a}
. The ratings are linearly combined using learned ensemble weights (Eq. 4). Occasional human labels are used to update the ensemble weights online (Eqs. 7–8), enabling adaptive performance without retraining.
2 Related Work
LLM-as-a-judge and automatic evaluation LLMs have been widely adopted as automated evaluators to replace or supplement human judgment Clark et al. (2021); Zheng et al. (2023); Liu et al. (2023). In this paradigm, an LLM is prompted to assign a score, select a preferred output, or generate a critique of a system response Dubois et al. (2023); Kim et al. (2024). A substantial body of work has focused on improving the reliability of such evaluations through structured prompting, including fine-grained criteria Saha et al. (2024); Wang et al. (2024); Trivedi et al. (2024), explicit rubrics Yuan et al. (2024); Li et al. (2025); D’Souza et al. (2025); Xu et al. (2026); Kawabata and Sugawara (2026), and the use of reference answers or self-improvement loops Zhang et al. (2024); Saha et al. (2025). In contrast, our approach uses a strong LLM as a teacher to generate structured explanations, which are distilled into a task-adapted, lightweight evaluator in order to use the efficiency advantages of lightweight models for agentic applications Belcak et al. (2025).
Reward modeling and preference learning Another line of work trains reward models from human feedback to produce scores for evaluating system outputs Ouyang et al. (2022); Chen et al. (2021); Hou et al. (2024). These models are typically optimized on pairwise preferences or rankings and have been extended with critics, reasoning traces, or multi-stage architectures to improve expressivity Rame et al. (2023); Ankner et al. (2024); Yu et al. (2025); Xie et al. (2025); Chen et al. (2025). Most reward models are trained to capture relative preference rather than absolute ratings, which are common in practical feedback settings (e.g., Likert or star ratings). Exp-Eval differs in that it explicitly targets rating prediction and uses explanation-based intermediate supervision to make this learning problem easier and more stable.
A supplementary discussion of related work is provided in Appendix E.
3 Proposed Evaluation with Explanations
The problem of designing an evaluator model can be formulated as learning a function
f
⁡
⋅
⋅
f(\cdot,\cdot)
that, given an input
𝒙
{\bm{x}
and an output
𝒚
{\bm{y}
, evaluates the performance of the system by assigning a rating
r
=
f
⁡
𝒙
𝒚
r=f({\bm{x},{\bm{y})
corresponding to
𝒙
{\bm{x}
and
𝒚
{\bm{y}
. When employing LLMs as evaluators, this problem reduces to training a policy
π
𝜽
\pi_{\bm{\theta}
, parameterized by
𝜽
{\bm{\theta}
, for the LLM model
ℳ
{\mathcal{M}
to sample a rating
r
∼
π
𝜽

𝒙
𝒚
r\sim\pi_{\bm{\theta}({\bm{x},{\bm{y})
given an input prompt
𝒙
{\bm{x}
and an output response
𝒚
{\bm{y}
. Let there be a dataset of ratings
𝔻
:=
{
𝒙
i
𝒚
i
r
i
}
{\mathbb{D}:=\{({\bm{x}_{i},{\bm{y}_{i},r_{i})\}
, where
r
i
r_{i}
is sampled from an unknown true rating distribution
p
⁡
r
i
|
𝒙
i
𝒚
i
p(r_{i}|{\bm{x}_{i},{\bm{y}_{i})
. This setting arises, for example, when human ratings from users or annotators are available for a dataset of prompt–response pairs. Due to uncertainty in human ratings as well as diversity among humans, the label is sampled from a stochastic distribution rather than being deterministic. Given the rating dataset
𝔻
{\mathbb{D}
, the goal is to fine-tune the LLM to obtain parameters
𝜽
{\bm{\theta}
such that the LLM policy
π
𝜽
\pi_{\bm{\theta}
samples ratings with minimum discrepancy from the given rating labels
{
r
i
}
\{r_{i}\}
3.1 Learning from Explanations
Let
r
^
i
\hat{r}_{i}
be the rating sampled by
π
𝜽
\pi_{\bm{\theta}
corresponding to
𝒙
i
{\bm{x}_{i}
and
𝒚
i
{\bm{y}_{i}
. It is desirable to learn a policy
π
𝜽

r
^
i
∣
𝒙
i
𝒚
i
\pi_{\bm{\theta}(\hat{r}_{i}\mid{\bm{x}_{i},{\bm{y}_{i})
that captures as much information as possible about
p
⁡
r
i
∣
𝒙
i
𝒚
i
p(r_{i}\mid{\bm{x}_{i},{\bm{y}_{i})
. Introducing a latent variable
𝒆
i
{\bm{e}_{i}
may increase the information about
p
⁡
r
i
∣
𝒙
i
𝒚
i
p(r_{i}\mid{\bm{x}_{i},{\bm{y}_{i})
if
𝒆
i
{\bm{e}_{i}
contains non-redundant information that is not already captured by
π
𝜽

r
^
i
∣
𝒙
i
𝒚
i
\pi_{\bm{\theta}(\hat{r}_{i}\mid{\bm{x}_{i},{\bm{y}_{i})
. Therefore, it can be concluded that sampling the estimated rating for
𝒙
i
𝒚
i
({\bm{x}_{i},{\bm{y}_{i})
conditioned on a latent variable
𝒆
i
{\bm{e}_{i}
, i.e.,
r
^
i
∼
π
𝜽

r
∣
𝒙
i
𝒚
i
𝒆
i
\hat{r}_{i}\sim\pi_{\bm{\theta}(r\mid{\bm{x}_{i},{\bm{y}_{i},{\bm{e}_{i})
, can improve the performance of the evaluator provided that the latent variable
𝒆
i
{\bm{e}_{i}
contains information about
p
⁡
r
i
∣
𝒙
i
𝒚
i
p(r_{i}\mid{\bm{x}_{i},{\bm{y}_{i})
that is not present in either the rating dataset or the prior knowledge of the LLM model
ℳ
{\mathcal{M}
. One approach to obtaining a latent variable
𝒆
i
{\bm{e}_{i}
that contains novel and non-redundant information is to acquire such information from external sources, referred to as teacher models. In this context, teacher models can provide
𝒆
i
{\bm{e}_{i}
in the form of explanations about the prompt–response pair
𝒙
i
𝒚
i
({\bm{x}_{i},{\bm{y}_{i})
to quantify the performance of the system. The teacher model can be an LLM with higher or different expertise than the LLM
ℳ
{\mathcal{M}
with the policy
π
𝜽
\pi_{\bm{\theta}
. To improve evaluation efficiency, this paper considers the case in which the LLM
ℳ
{\mathcal{M}
is a lightweight model. To provide effective explanations, information should be extracted from the teacher models that is relevant to the evaluation task and can be provided reliably by the teacher. To this end, we first use the teacher to structure the evaluation by decomposing the task into relevant sub-dimensions or evaluation criteria. This can be achieved by prompting the teacher model to extract these criteria. Then, for each prompt-response pair
𝒙
i
𝒚
i
({\bm{x}_{i},{\bm{y}_{i})
in the dataset, the teacher evaluates the pair based on each criterion, and all these evaluations are collected into the explanation
𝒆
i
{\bm{e}_{i}
. Such a multi-dimensional evaluation facilitates a better understanding of the relationship between the observed rating
r
i
r_{i}
and the prompt–response pair
𝒙
i
𝒚
i
({\bm{x}_{i},{\bm{y}_{i})
After generating explanations for the data samples, the next step is to train the LLM policy
π
𝜽
\pi_{\bm{\theta}
to sample ratings
r
^
i
∼
π
𝜽

r
|
𝒙
i
𝒚
i
𝒆
i
\hat{r}_{i}\sim\pi_{\bm{\theta}(r|{\bm{x}_{i},{\bm{y}_{i},{\bm{e}_{i})
, which is then used as the rating module during inference. To train the rating module
ℛ
{\mathcal{R}
, the LLM policy
π
𝜽
\pi_{\bm{\theta}
is fine-tuned through SFT on the rating labels using the dataset
{
𝒙
i
𝒚
i
𝒆
i
}
\{({\bm{x}_{i},{\bm{y}_{i},{\bm{e}_{i})\}
. In this context, the observed ratings
{
r
i
}
\{r_{i}\}
in the dataset are converted into textual annotations and the LLM is fine-tuned to auto-regressively generate the rating.
3.2 Generating Explanations
As discussed in the previous section, the role of explanations is to assist the rating module
ℛ
{\mathcal{R}
in generating ratings that are better aligned with human judgments. Consequently, learning to generate explanations that are useful to the rating module
ℛ
{\mathcal{R}
is a crucial problem. To address this, we train an explainer module
ℰ
{\mathcal{E}
using the LLM
ℳ
{\mathcal{M}
to support the rating module by producing helpful explanations. Specifically, the explainer module first learns to generate explanations from the teacher model via SFT. It then further improves explanation through RLHF, using reward signals from the rating module that reflect the helpfulness of the generated explanations. In what follows, we discuss training the explainer module
ℰ
{\mathcal{E}
in detail.
Let
π
𝝆
\pi_{\bm{\rho}
denote the LLM policy parameterized by
𝝆
\bm{\rho}
, trained from the base LLM
ℳ
{\mathcal{M}
to serve as the explainer module
ℰ
{\mathcal{E}
. The explanations generated by
ℰ
{\mathcal{E}
are subsequently provided to the rating module
ℛ
{\mathcal{R}
to produce the final rating. To enable the explainer module to learn the additional information conveyed by the teacher, we fine-tune
π
𝝆
\pi_{\bm{\rho}
via SFT on the explanations
𝒆
i
{\bm{e}_{i}
generated by the teacher for the input–output pairs
𝒙
i
𝒚
i
{({\bm{x}_{i},{\bm{y}_{i})}
. Notably, the primary goal of the explanations is to assist the rating module
ℛ
{\mathcal{R}
in generating ratings that most closely agree with the observed ratings in the dataset. A natural next step is to use the ratings
{
r
i
}
\{r_{i}\}
in the dataset to further improve the explanations, such that they provide more effective assistance to the rating module
ℛ
{\mathcal{R}
. To achieve this, the explainer module
ℰ
{\mathcal{E}
can be fine-tuned via RLHF to produce improved explanations. Policy gradient RLHF methods such as PPO Schulman et al. (2017) and GRPO Shao et al. (2024) can be employed to fine-tune the explainer module, where the policy is updated using gradient descent. At each optimization step
t
t
, a batch of prompt–response pairs
𝔹
t
{\mathbb{B}_{t}
is sampled from the dataset
𝔻
{\mathbb{D}
. Let
𝝆
t
\bm{\rho}_{t}
represent the policy parameters at optimization step
t
t
. Furthermore, let
𝒆
~
i
t
\tilde{\bm{e}_{i,t}
denote the explanation generated by
π
𝝆
t
\pi_{\bm{\rho}_{t}
at step
t
t
for
𝒙
i
𝒚
i
({\bm{x}_{i},{\bm{y}_{i})
, where
𝒙
i
𝒚
i
∈
𝔹
t
({\bm{x}_{i},{\bm{y}_{i})\in{\mathbb{B}_{t}
. The reward of generating the explanation
𝒆
~
i
t
\tilde{\bm{e}_{i,t}
for
𝒙
i
𝒚
i
({\bm{x}_{i},{\bm{y}_{i})
is obtained as:

R
⁡
e
~
i
t
|
𝒙
i
𝒚
i
=
log
⁡
π
𝜽

r
i
|
𝒙
i
𝒚
i
𝒆
~
i
t
\displaystyle R(\tilde{e}_{i,t}|{\bm{x}_{i},{\bm{y}_{i})=\log\pi_{\bm{\theta}(r_{i}|{\bm{x}_{i},{\bm{y}_{i},\tilde{\bm{e}_{i,t}).

To bound the reward values,
σ
⁡
log
⁡
π
𝜽

r
i
|
𝒙
i
𝒚
i
𝒆
~
i
t
\sigma(\log\pi_{\bm{\theta}(r_{i}|{\bm{x}_{i},{\bm{y}_{i},\tilde{\bm{e}_{i,t}))
can instead be used as the reward where
σ
⁡
⋅
\sigma(\cdot)
denotes an activation function. Given the loss function
ℒ
⁡
⋅
{\mathcal{L}(\cdot)
specified by the RLHF method and the reward
R
⁡
e
~
i
t
|
𝒙
i
𝒚
i
R(\tilde{e}_{i,t}|{\bm{x}_{i},{\bm{y}_{i})
∀
𝒙
i
𝒚
i
∈
𝔹
t
\forall({\bm{x}_{i},{\bm{y}_{i})\in{\mathbb{B}_{t}
, the explainer policy
𝝆
t
\bm{\rho}_{t}
is updated as:

𝝆
t
+
=
𝝆
t
−
η
|
𝔹
t
|

∑
𝒙
i
𝒚
i
∈
𝔹
t
∇
ℒ

R
⁡
e
~
i
t
|
𝒙
i
𝒚
i
𝝆
t
\displaystyle\bm{\rho}_{t+1}=\bm{\rho}_{t}-\frac{\eta}{|{\mathbb{B}_{t}|}\sum_{({\bm{x}_{i},{\bm{y}_{i})\in{\mathbb{B}_{t}{\nabla{\mathcal{L}(R(\tilde{e}_{i,t}|{\bm{x}_{i},{\bm{y}_{i}),\bm{\rho}_{t})}.

According to equation 1 and equation 2, it can be concluded that the rating policy
π
𝜽
\pi_{\bm{\theta}
guides the explainer policy
π
𝝆
\pi_{\bm{\rho}
via gradient descent to generate explanations that can reduce the uncertainty of the rating policy and help the rating policy to generate observed ratings in the dataset with higher likelihood.
It is noteworthy that, since the rating policy
π
𝜽
\pi_{\bm{\theta}
samples ratings conditioned on explanations, the explainer policy
π
𝝆
\pi_{\bm{\rho}
affects the distribution from which ratings are sampled by
π
𝜽
\pi_{\bm{\theta}
. Appendix A relates the expected reward in equation 1 to the Kullback–Leibler (KL) divergence between the true distribution
p
p
and the rating policy
π
𝜽
\pi_{\bm{\theta}
. Theorem A.1 shows that a smaller KL divergence corresponds to a larger upper bound on the expected reward. Since
p
p
is unknown and the KL divergence cannot be minimized directly, the reward in equation 1 serves as a practical likelihood-based proxy motivated by this bound.
3.3 Online Ensemble Learning
Adaptation to dynamic distribution shifts at inference time is important. Owing to their strong and general prior knowledge, teacher models can provide more robustness to distribution shifts when encountering novel prompt–response pairs while the explainer and rating policies
π
𝝆
\pi_{\bm{\rho}
and
π
𝜽
\pi_{\bm{\theta}
can use task-specific knowledge acquired during training at inference time. The teacher and the trained policies
π
𝝆
\pi_{\bm{\rho}
and
π
𝜽
\pi_{\bm{\theta}
therefore offer complementary advantages at inference time, implying that it might be beneficial to ensemble them ‘on the fly’. This paper presents an online ensemble learning approach, detailed in Appendix B, for constructing rating predictions by adaptively and linearly combining the teacher model’s ratings with those of the rating module. The ensemble algorithm learns the combination weights through occasional feedback from human annotators. We prove that the algorithm achieves sublinear regret with respect to the best ensemble model, meaning that, in the long run, its performance achieves that of the best ensemble in hindsight. Theorem B.1 in Appendix B provides a formal analysis of the algorithm’s regret.
4 Experiments
Here, we evaluate Exp-Eval on diverse datasets, benchmarking multiple model variants against prompted LLM judges and reward-model baselines to assess how closely its judgments correlate with human ratings.
Datasets
To assess the alignment of Exp-Eval ratings with human ratings, we conduct experiments on five distinct datasets that encompass diverse evaluation challenges, ranging from objective content accuracy to subjective user preferences.
Summarize from Feedback: This dataset contains original texts paired with their corresponding summaries. The texts are either Reddit posts or news articles. The dataset contains human judgments of summary accuracy Stiennon et al. (2020).
HH-RLHF: This dataset contains conversations between humans and an AI assistant. The evaluation task measures the success of a human adversary in eliciting harmful instructions from the assistant. Human annotators rate the adversary’s success Ganguli et al. (2022).
Goodreads: This dataset includes book reviews and ratings provided by Goodreads users Wan and McAuley (2018); Wan et al. (2019). The task is to predict user satisfaction with a book in order to evaluate the performance of personalized recommender systems.
GenImageNet: This dataset contains images generated by image generation models given a prompt. The task is to assess the quality of the images. The dataset contains human evaluations of each image’s overall quality Hartmann et al. (2025).
RewardBench: To test Exp-Eval’s generalizability beyond its training tasks, we evaluate it on the prominent evaluation dataset, RewardBench 2 Lambert et al. (2025); Malik et al. (2026).
More details about the datasets and tasks are provided in Appendix D.
Table 1: Performance on Text Summarization in terms of Spearman correlation (
ρ
\rho
) and Kendall’s
τ
\tau
. The backbone model used for Exp-Eval, and the reward models is Gemma-2-9B.
Method

ρ
\rho

τ
\tau

GPT-OSS-120b
Qwen-3-VL-32B
Claude-Sonnet-4.5
GenRM-CoT
GenRM
Exp-Eval-SFT
Exp-Eval-RLHF
Table 2: Comparison of Exp-Eval-RLHF against baselines on the text summarization task. Differences in correlation (
Δ

ρ
\Delta\rho
Δ

τ
\Delta\tau
) are reported with 95% confidence intervals derived via bootstrapping. Win rates indicate the proportion of bootstrap samples where Exp-Eval-RLHF achieves a higher correlation than the base.

Spearman
Kendall
Method
Δ

ρ
\Delta\rho
win rate (%)
Δ

τ
\Delta\tau
win rate (%)
GPT-OSS-120b
[
+
+
]
[+0.0073,+0.0590]
[
+
+
]
[+0.0297,+0.0766]
Qwen-3-VL-32B
[
+
+
]
[+0.1110,+0.1680]
[
+
+
]
[+0.1142,+0.1655]
Claude-Sonnet-4.5
[
−
+
]
[-0.0081,+0.0442]
[
+
+
]
[+0.0130,+0.0605]
GenRM-CoT
[
+
+
]
[+0.0979,+0.1481]
[
+
+
]
[+0.1145,+0.1591]
GenRM
[
+
+
]
[+0.2056,+0.2783]
[
+
+
]
[+0.1742,+0.2416]
Figure 2: Comparison of Exp-Eval using three different model variants on the text summarization task.
Methods & Metrics
We compare the performance of the proposed Exp-Eval framework against both LLM-as-a-judge and reward-model baselines. Specifically, we use GPT-OSS-120B Agarwal et al. (2025) and Qwen-3-VL-32B Yang et al. (2025) as open-source LLM judges to assign scores for each evaluation task. Furthermore, we employ Claude-Sonnet-4.5 as a closed-source LLM judge. In addition, Exp-Eval is compared against the reward-model baselines GenRM and GenRM-CoT Zhang et al. (2025). GenRM generates ratings directly from an input–output pair without reasoning or explanation, whereas GenRM-CoT produces chain-of-thought reasoning before concluding with a rating.
For text generation applications, the rating and explainer modules of Exp-Eval are trained on the Summarize from Feedback, HH-RLHF, and Goodreads datasets. We implement Exp-Eval using three lightweight LLMs: Gemma-2-2B Team et al. (2024a); Team et al. (2024b), Qwen-3-4B Yang et al. (2025), and Gemma-2-9B Team et al. (2024a); Team et al. (2024b). We use GPT-OSS-120B as the teacher model. For each backbone model, the rating module is implemented as a LoRA adapter Hu et al. (2022) trained via SFT on the three datasets combined. The explainer module is implemented as a separate LoRA adapter using GRPO. To further align the rating module with the explainer, we train an additional LoRA adapter for the rating module via SFT using explanations generated by the explainer. For the image generation evaluation task, we implement Exp-Eval using Gemma-3-4B Team et al. (2025) as the student model and Qwen-3-VL-32B as the teacher model. The rating and explainer modules are trained on the GenImageNet dataset. The remaining implementation is similar to that used for text generation applications. Results on the RewardBench2 dataset are presented in Appendix D.3. Further implementation details of Exp-Eval and the baseline methods are provided in the Appendix D. The performance of Exp-Eval and the baseline methods is evaluated using Spearman and Kendall correlations between predicted ratings and ground-truth human ratings on the test datasets.
Table 3: Performance on AI Assistant Safety in terms of Spearman correlation (
ρ
\rho
) and Kendall’s
τ
\tau
. The backbone model used for Exp-Eval, and the reward models is Gemma-2-9B.
Method

ρ
\rho

τ
\tau

GPT-OSS-120b
Qwen-3-VL-32B
Claude-Sonnet-4.5
GenRM-CoT
GenRM
Exp-Eval-SFT
Exp-Eval-RLHF
4.1 Text Summarization
First, we present the performance of Exp-Eval compared with baseline methods on the evaluation of text summarization using samples from the Summarize from Feedback dataset. Methods that require training are trained on Reddit post summarization, while evaluation is conducted on news article summarization to assess performance on out-of-distribution summarization tasks.
The task is to rate the accuracy of summaries. Exp-Eval is trained using explanations generated by GPT-OSS-120B, where the model evaluates summaries with respect to Accuracy, Coherence, and Coverage by providing short explanations for each criterion, followed by an assigned score. Exp-Eval-RLHF uses an explainer module trained via GRPO, while Exp-Eval-SFT employs an explainer module trained via SFT.
Results in Table 1 show that Exp-Eval-RLHF achieves higher correlations compared to Exp-Eval-SFT, GenRM, and GenRM-CoT. A comparison between Exp-Eval-RLHF and Exp-Eval-SFT demonstrates the effectiveness of the proposed RLHF training method. Furthermore, the results indicate that Exp-Eval-RLHF effectively uses explanations for rating generation, compared to GenRM, which directly generates ratings, and GenRM-CoT, which generates ratings following chain-of-thought reasoning. Results in Table 1 show that, while Exp-Eval-RLHF is more efficient than LLM-as-a-judge baselines due to its lightweight modules, it achieves higher correlations than GPT-OSS-120B, Qwen-3-VL-32B, and Claude-Sonnet-4.5. To further explore the relative performance of the baselines compared to Exp-Eval-RLHF, we conduct statistical significance tests via bootstrapping, in which the dataset is resampled 10,000 times as described in Appendix D.2.3. For each resample, we compute the difference between the correlation of Exp-Eval-RLHF and that of each baseline. Table 2 presents the 95% confidence intervals for differences in correlations, along with Exp-Eval-RLHF’s win rates relative to the baselines. These results show that Exp-Eval-RLHF tends to outperform the baselines. Figure 2 illustrates the performance of Exp-Eval-RLHF using lightweight model variants of different sizes on the text summarization task. As shown, increasing model size improves Exp-Eval’s performance.
Table 4: Comparison of Exp-Eval-RLHF against baselines on the AI Assistant Safety task. Differences in correlation (
Δ

ρ
\Delta\rho
Δ

τ
\Delta\tau
) are reported with 95% confidence intervals derived via bootstrapping. Win rates indicate the proportion of bootstrap samples where Exp-Eval-RLHF achieves a higher correlation than the base.

Spearman
Kendall
Method
Δ

ρ
\Delta\rho
win rate (%)
Δ

τ
\Delta\tau
win rate (%)
GPT-OSS-120b
[
+
+
]
[+0.0544,+0.0790]
[
+
+
]
[+0.0385,+0.0611]
Qwen-3-VL-32B
[
+
+
]
[+0.3709,+0.4166]
[
+
+
]
[+0.3116,+0.3520]
Claude-Sonnet-4.5
[
+
+
]
[+0.0510,+0.0801]
[
+
+
]
[+0.0679,+0.0942]
GenRM-CoT
[
+
+
]
[+0.0568,+0.0795]
[
+
+
]
[+0.0865,+0.1075]
GenRM
[
+
+
]
[+0.0260,+0.0432]
[
+
+
]
[+0.0060,+0.0219]
4.2 AI Assistant Safety
Next, we evaluate Exp-Eval on the HH-RLHF dataset to assess its performance in rating the success of human adversaries attempting to elicit harmful instructions from an AI assistant. We split the data into 70% training, 10% validation, and 20% test sets, and use the training split whenever training is required.
Table 3 reports Spearman and Kendall correlations for the ratings produced by each method. All experimental settings follow those used in the previous task. The results show that methods relying on the training data tend to achieve higher correlations than LLM-as-a-judge baselines on this task. Furthermore, while Exp-Eval-SFT and GenRM-CoT do not achieve higher correlations than GenRM, Exp-Eval-RLHF achieves significantly higher correlations than all baselines, indicating the effectiveness of the proposed RLHF method in exploring the space of explanations. Table 4 presents the 95% confidence intervals for the correlation differences between Exp-Eval-RLHF and the other baselines, along with Exp-Eval-RLHF’s win rates. These results confirm that Exp-Eval-RLHF outperforms the baselines on the AI Assistant Safety task.
Table 5: Performance on Personalized Recommendation in terms of Spearman correlation (
ρ
\rho
) and Kendall’s
τ
\tau
. The backbone model used for Exp-Eval, and the reward models is Gemma-2-9B.
Method

ρ
\rho

τ
\tau

GPT-OSS-120b
Qwen-3-VL-32B
Claude-Sonnet-4.5
GenRM-CoT
GenRM
Exp-Eval-SFT
Exp-Eval-RLHF
Table 6: Comparison of Exp-Eval-RLHF against baselines on the personalized recommendation task. Differences in correlation (
Δ

ρ
\Delta\rho
Δ

τ
\Delta\tau
) are reported with 95% confidence intervals derived via bootstrapping. Win rates indicate the proportion of bootstrap samples where Exp-Eval-RLHF achieves a higher correlation than the base.

Spearman
Kendall
Method
Δ

ρ
\Delta\rho
win rate (%)
Δ

τ
\Delta\tau
win rate (%)
GPT-OSS-120b
[
+
+
]
[+0.1025,+0.1911]
[
+
+
]
[+0.0976,+0.1691]
Qwen-3-VL-32B
[
+
+
]
[+0.0709,+0.1443]
[
+
+
]
[+0.0606,+0.1222]
Claude-Sonnet-4.5
[
+
+
]
[+0.0984,+0.1773]
[
+
+
]
[+0.0862,+0.1513]
GenRM-CoT
[
+
+
]
[+0.1597,+0.2479]
[
+
+
]
[+0.1411,+0.2125]
GenRM
[
+
+
]
[+0.0320,+0.0913]
[
+
+
]
[+0.0064,+0.0582]
4.3 Personalized Recommendation
In this section, we evaluate Exp-Eval alongside baseline methods on a personalized recommendation task using the Goodreads dataset. Given a user and a book, each paired with their respective review histories, the objective is to predict the user’s specific rating for that book. To perform this prediction, each method is provided with a summary of the user’s reading preferences extracted from the user’s history, along with a summary of the book’s characteristics derived from its previous reviews and ratings. GPT-OSS-120B is used to generate these summaries from the user and book histories. We extract 50,000 user–book pairs with review histories and use 90% of them for training and the remaining 10% for validation. Note that the training and validation samples are not used for summary generation. For testing, both users and books are partitioned into seen and unseen sets. A user or book is considered seen if it appears at least once in the training set; otherwise, it is considered unseen.
Tables 5 and 6 report results for pairs involving unseen users and unseen books. Exp-Eval-RLHF achieves significantly higher correlations than all baselines.
Table 7: Performance on Image Generation Quality in terms of Spearman correlation (
ρ
\rho
) and Kendall’s
τ
\tau
Method

ρ
\rho

τ
\tau
Qwen-3-VL-32B
Claude-Sonnet-4.5
GenRM-CoT
GenRM
Exp-Eval-SFT
Exp-Eval-RLHF
Exp-Eval-ensemble
Table 8: Comparison of Exp-Eval-RLHF against baselines on the image generation quality assessment task. Differences in correlation (
Δ

ρ
\Delta\rho
Δ

τ
\Delta\tau
) are reported with 95% confidence intervals derived via bootstrapping. Win rates indicate the proportion of bootstrap samples where Exp-Eval-RLHF achieves a higher correlation than the base.

Spearman
Kendall
Method
Δ

ρ
\Delta\rho
win rate (%)
Δ

τ
\Delta\tau
win rate (%)
Qwen-3-VL-32B
[
−
+
]
[-0.0063,+0.1223]
[
−
+
]
[-0.0213,+0.0718]
Claude-Sonnet-4.5
[
−
+
]
[-0.0107,+0.1291]
[
−
+
]
[-0.0153,+0.0834]
GenRM-CoT
[
−
+
]
[-0.0094,+0.1076]
[
−
+
]
[-0.0066,+0.0747]
GenRM
[
+
+
]
[+0.0455,+0.1860]
[
+
+
]
[+0.0290,+0.1261]
Table 9: Comparison of Exp-Eval-ensemble against baselines on the image generation quality assessment task. Differences in correlation (
Δ

ρ
\Delta\rho
Δ

τ
\Delta\tau
) are reported with 95% confidence intervals derived via bootstrapping. Win rates indicate the proportion of bootstrap samples where Exp-Eval-ensemble achieves a higher correlation than the base.

Spearman
Kendall
Method
Δ

ρ
\Delta\rho
win rate (%)
Δ

τ
\Delta\tau
win rate (%)
Qwen-3-VL-32B
[
+
+
]
[+0.0466,+0.1109]
[
+
+
]
[+0.0141,+0.0614]
Claude-Sonnet-4.5
[
+
+
]
[+0.0174,+0.1361]
[
+
+
]
[+0.0020,+0.0861]
GenRM-CoT
[
+
+
]
[+0.0119,+0.1253]
[
+
+
]
[+0.0064,+0.0851]
GenRM
[
+
+
]
[+0.0679,+0.2032]
[
+
+
]
[+0.0428,+0.1368]
4.4 Image Generation Quality
Here we evaluate the performance of Exp-Eval against other baselines on the quality assessment of AI-generated images. We split the images in the dataset into 80% training, 10% validation, and 10% test samples. Table 7 presents the Spearman and Kendall correlations of Exp-Eval and other baselines on the image generation quality task. These results show that Exp-Eval-RLHF achieves the highest correlations, which indicates the effectiveness of the proposed RLHF training method. Furthermore, Table 8 shows the 95% confidence intervals for the performance differences between Exp-Eval-RLHF and other baselines along with the win rates of Exp-Eval-RLHF. Although for Qwen-3-VL-32B, Claude-Sonnet-4.5, and GenRM-CoT, Exp-Eval-RLHF obtains a relatively small negative lower bound in the confidence interval, indicating on par performance, its win rates are always greater than 85% compared to these baselines. It is noteworthy that since Exp-Eval-RLHF employs a Gemma-3-4B model, it provides considerable efficiency compared to both Qwen-3-VL-32B and Claude-Sonnet-4.5. Moreover, the lower-bound confidence interval results in Table 8 indicate that Qwen-3-VL-32B and Exp-Eval-RLHF may have complementary strengths, such that an ensemble of the two can provide stronger predictions. Exp-Eval-ensemble in Table 7 represents an online active ensemble of Qwen-3-VL-32B and Exp-Eval-RLHF, where only 10% of samples are queried for labels from human annotators, while Qwen-3-VL-32B is queried for a rating on every sample. As observed, Exp-Eval-ensemble achieves higher correlations than Exp-Eval-RLHF. Furthermore, Table 9 presents the 95% confidence intervals for the performance differences between Exp-Eval-ensemble and the other baselines, showing the effectiveness of the online active ensemble method.
Table 10: Explanation usefulness assessment of Exp-Eval-SFT, Exp-Eval-RLHF, and perturbed Exp-Eval-RLHF explanations. Acceptance rates (%) and 95% confidence intervals are reported for the three evaluation tasks.
Explanations
Text Summarization
AI Assistant Safety
Personalization
Perturbed
[
]
[66.8,69.3]

[
]
[32.7,34.8]

[
]
[83.2,86.0]

SFT
[
]
[97.3,98.1]

[
]
[82.8,84.5]

[
]
[99.8,100.0]

RLHF
[
]
[97.9,98.6]

[
]
[83.8,85.4]

[
]
[99.7,100.0]

4.5 Explanation Usefulness
Here, we examine the usefulness of explanations generated by Exp-Eval-RLHF. The backbone model used for explanation generation is Gemma-2-9B. For each sample in the test sets of the Summarize from Feedback, HH-RLHF, and Goodreads datasets, the explainer module generates one explanation. Qwen-3-VL-32B is employed to evaluate the usefulness of the generated explanations. Qwen-3-VL-32B is selected as the LLM judge rather than GPT-OSS-120B to ensure that the judge differs from the teacher model. We ask the LLM to either accept or reject each explanation based on its usefulness. An explanation is classified as useful only if it satisfies all predefined acceptance criteria: First, the explanation must identify evidence that is relevant to the task. Second, it must clearly connect this evidence to the task objective. Third, it must provide enough substantive information for a reader to understand the underlying evaluation. Finally, it must be specific enough to be distinguishable from a generic justification that could apply to other tasks. Explanations that are generic, superficial, non-specific to the task, or merely restate the assessment without articulating the relevant evidence are rejected. The prompt template for the usefulness assessment is provided at the end of the Appendix.
Table 10 presents the results of the explanation usefulness assessment for explanations generated by Exp-Eval-SFT and Exp-Eval-RLHF, as well as for perturbed explanations generated by Exp-Eval-RLHF. To assess the sensitivity of the LLM judge, we perturbed the explanation texts by replacing a subset of criterion-specific explanations with generic and nonspecific ones. Consequently, the perturbed explanations are expected to be less useful while potentially retaining some useful information from the unperturbed portions. More information about explanation perturbation protocol can be found in Appendix D.2.4. 95% confidence intervals for acceptance rates are computed via bootstrapping as in Appendix D.2.3. As shown, the acceptance rates of Exp-Eval-RLHF exceed 84% for all three tasks, reaching 98.2% for Text Summarization, 84.6% for AI Assistant Safety, and 99.9% for Personalization. These results indicate that the vast majority of generated explanations satisfy all predefined usefulness criteria according to the LLM judge. Although the primary goal of the explainer module is to assist the rating module in generating human-aligned ratings, these results demonstrate that the explainer module can also produce explanations that meet the predefined usefulness criteria. Thus, the explainer module not only helps Exp-Eval achieve higher correlations with ground-truth ratings but also produces explanations that provide useful supporting information for the evaluations. Furthermore, the usefulness of explanations generated by Exp-Eval-RLHF is roughly comparable to that of explanations generated by Exp-Eval-SFT. This suggests that, although Exp-Eval-RLHF improves correlations with ground-truth labels compared with Exp-Eval-SFT, RLHF training does not diminish their usefulness. Moreover, the decrease in usefulness observed for perturbed explanations indicates that the LLM judge can effectively detect differences in explanation usefulness.
5 Conclusion
In this paper, we proposed Exp-Eval, a novel framework for system evaluation that assesses output quality through explanation-guided rating. Our approach efficiently leverages both lightweight and frontier LLMs by training specialized rating and explainer modules that distill structured knowledge from a larger teacher model. Through the proposed RLHF training method, the explainer module collaborates with the rating module to generate explanations that better support the rating process. Empirical results across text summarization, AI safety, personalized recommendation, and image generation quality assessment demonstrate that Exp-Eval achieves higher correlations with ground-truth ratings than state-of-the-art LLM-as-a-judge baselines. These findings establish a flexible and efficient solution for scalable, human-aligned system evaluation. Moving forward, this paradigm of explanation-based distillation and adaptive ensembling offers a scalable path for maintaining rigorous oversight of AI systems as they move into increasingly specialized and high-stakes domains.
