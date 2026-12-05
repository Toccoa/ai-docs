# 原文存档｜The Harm Audits Can't See: How Reward-Model Bias Reaches Users

> 来源：arXiv:2612.02240v1（cs.CL）　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.02240
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Reward models decide which answers language-model users receive, at deployment and through post-training. While fairness audits of reward models compare score levels across groups or accuracy on fixed, synthetically rewritten preference pairs, they do not test whether group differences change the answers each group receives. We propose PickGap, an audit protocol that moves fairness auditing from the scores a reward model assigns to the answers it picks for each group. PickGap compares best-of-
N
N
accuracy on the policy’s own responses to each group’s version of a question, swapping only the version the reward model reads to attribute the gap to it. We further propose SameSay, a label-free ranking distillation that trains the reward model, on a few hundred pairs, to rank responses to one group’s version of a question as it ranks them for the other. In a case study of African American Vernacular English (AAVE) on three tasks and five reward models, PickGap shows AAVE speakers receiving worse answers in all 15 settings, including 12 where score audits judge the reward model favorable to AAVE. Across eight reward models, a published dialect audit is uncorrelated with this harm. SameSay improves these answers in 13 of 15 settings, whereas counterfactual data augmentation raises the audit metric without improving them.11 1 Code: https://github.com/wangxiaoyang0412/pickgap.
Keywords:
reward models, fairness auditing, dialect bias, African American Vernacular English, best-of-N selection, RLHF
1. Introduction
A four-stage pipeline (users ask, policy answers, reward model scores, pick or train) above four panels: blind spot 1 (score level), blind spot 2 (test text), our audit, and a ladder of repairs.
Figure 1. Overview of how reward-model bias reaches users and where audits look. Top (I–IV): one math question in SAE and AAVE, four responses that the policy wrote to the AAVE version, and the scores that OffsetBias gives them while it reads each version; boxed scores mark the top-ranked response. The AAVE reading has the higher mean score but ranks the wrong answer ($144) first. Bottom: the two blind spots of score audits, our audit, and the repairs we compare.A four-stage pipeline (users ask, policy answers, reward model scores, pick or train) above four panels: blind spot 1 (score level), blind spot 2 (test text), our audit, and a ladder of repairs.
Reward models decide which answers people receive from language models. At deployment, a reward model scores several sampled responses and returns the one it ranks first (Gao et al., 2023); in post-training, the same ranking chooses fine-tuning targets (Touvron et al., 2023), preference pairs (Rafailov et al., 2023), and reinforcement-learning rewards (Ouyang et al., 2022; Shao et al., 2024). The people who ask these questions phrase them differently: speakers of African American Vernacular English (AAVE), second-language speakers of English, and many other groups ask in their own words, and language models already answer some of these phrasings less accurately and judge their speakers more harshly (Lin et al., 2025; Hofmann et al., 2024). A reward model that ranks responses less accurately for one group’s phrasing hands that group worse answers even when the policy writes equally good responses for everyone, a quality-of-service harm (Shelby et al., 2023; Harvey et al., 2025).
Fairness audits of reward models compare the scores that a reward model assigns across groups (Mire et al., 2025; Elle, 2026) or its accuracy on fixed preference pairs rewritten into a group’s language variety (Mire et al., 2025; Gureja et al., 2025). Users, however, receive neither a score nor a pre-written pair; they receive the response that the reward model ranks first among the policy’s responses to their own question. As shown in Figure 1, the two views can disagree on a single question: the reward model scores the AAVE version of a math question higher on average than its Standard American English (SAE) version, yet it picks a wrong answer only when it reads the AAVE version. We therefore ask: Do fairness audits of reward models see the harm that reaches users?
They do not, and the disconnect has two sources. The first blind spot concerns what is measured. Selection and post-training use only the order of responses within a question, so a shift in the level of a group’s scores, which is what score audits report, changes no selection; what reaches users is how well the reward model separates correct from incorrect responses at the top of each ranking. The second blind spot concerns where it is measured. Accuracy audits use synthetic rewrites and fixed preference pairs, whereas users write in their own words and receive the policy’s responses; on the same questions, synthetic AAVE reveals at most a third of the harm that human-written AAVE reveals.
We propose PickGap, an audit protocol that moves fairness auditing from the scores a reward model assigns to the answers it picks for each group. PickGap measures best-of-
N
N
accuracy at the deployment
N
N
on the policy’s own responses to paired versions of each question, and it swaps only the version the reward model reads, so that the gap is attributable to the reward model. We apply it to human-written AAVE and SAE versions of the same questions (Lin et al., 2025) on three reasoning tasks and five reward models, and test its validity on a panel of eight reward models. Three findings stand out:
1	(1) Score audits and user harm come apart. Score audits judge the reward model favorable to AAVE in 12 of 15 settings, yet AAVE speakers receive worse answers in all 15, by up to 4.2 points at best-of-16. Of the gap in best-of-16 accuracy that AAVE speakers experience, the reward model accounts for 38%, and for up to 63% in a single setting. Across eight reward models, a published dialect audit correlates with this harm at r
=
−

r=-0.05

, whereas PickGap@2 predicts it at r
=

r=0.96

2	(2) The harm follows the ranking into post-training data. Rejection-sampling targets and DPO preference pairs inherit it in all 15 settings, and the correctness signal that drives GRPO weakens by up to 26% when the reward model reads AAVE.

3	(3) The standard repair improves the audit metric but rarely the answers. Counterfactual data augmentation (CDA) (Zmigrod et al., 2019; Lu et al., 2020) shrinks the audit gap for all five reward models, yet it improves AAVE speakers’ answers in 5 of 15 settings.

Since the harm arises in the ranking, we further propose SameSay, a label-free ranking distillation that trains the reward model to rank responses to an AAVE question as it ranks them for the SAE version. Trained on a few hundred question pairs, with no correctness labels and no rewriting of users’ words, SameSay improves AAVE speakers’ answers in 13 of 15 settings and recovers 61% of the harm, including 64–95% for every reward model on the algorithm task, while SAE speakers’ accuracy rises by 0.14 points on average. The mechanism extends beyond dialect: across 15 variations of the questions, from second-language English to typos and changed names, the change in within-question separation tracks the change in selection more closely than the change in score level does.
In summary, our contributions are as follows:
•	• PickGap, an audit protocol that measures what users receive, attributes the gap to the reward model, and predicts user harm across reward models where a published audit does not.

•	• A mechanism for which bias reaches users: selection and GRPO are invariant to score shifts that are constant within a question, best-of-N
N

accuracy is a rank-weighted correctness whose N
=

N=2

term is the AUC, and the GRPO correctness signal factors through the within-question correlation between reward and correctness.

•	• SameSay, a label-free repair of the ranking that improves AAVE speakers’ answers in 13 of 15 settings, against 5 of 15 for CDA.

2. Related Work
Dialect bias in language technology. Language technologies serve speakers of different varieties unequally, and work on bias in NLP has called for grounding such measurements in the harms that people experience (Blodgett et al., 2020). Language models answer AAVE versions of reasoning questions less accurately (Lin et al., 2025), respond to non-standard varieties with more stereotyping and condescension (Fleisig et al., 2024), and hold covert prejudice against AAVE speakers that surfaces in consequential decisions (Hofmann et al., 2024). Audits of deployed chatbots treat such gaps as quality-of-service harms (Harvey et al., 2025), and the way texts are presented to a model changes how much dialect bias an evaluation finds (Kondapally et al., 2026). These studies evaluate the language model; we trace the part of the gap that the reward model adds when it selects among the model’s answers. Selection components add bias of their own in other systems as well: the gating network of a clinical mixture of experts routes patients differently across race, gender, and insurance status (Wang and Yang, 2026b).
Fairness audits of reward models. Rejected Dialects measures reward-model accuracy on RewardBench (Lambert et al., 2024) pairs machine-translated into African American Language (AAL) and compares the scores given to texts in each dialect (Mire et al., 2025). Related audits measure score shifts on ReDial questions (Elle, 2026), accuracy across languages (Gureja et al., 2025), agreement with the preferences of different user groups (Li et al., 2025), and sensitivity to identity prefixes (Kumar et al., 2025). Each of these audits measures the reward model on score levels or fixed pairs; none tests the answers that the reward model selects for each group, which is what PickGap measures.
Evaluating reward models by their downstream effect. Reward-model evaluation increasingly asks which offline metrics predict the policies that reward models produce. Within-prompt correctness metrics predict post-training quality (Frick et al., 2024), best-of-4 accuracy predicts best-of-
N
N
performance (Malik et al., 2026), accurate reward models can still be poor teachers for reinforcement learning (Razin et al., 2026), and best-of-
N
N
responds only to within-prompt reward quantiles (Shapira et al., 2026). In fairness research, intrinsic bias metrics often fail to predict downstream harm (Gonen and Goldberg, 2019; Goldfarb-Tarrant et al., 2021; Cao et al., 2022; Lum et al., 2025), and fairness metrics need evidence that they measure the construct they target (Jacobs and Wallach, 2021). Evaluations of multi-agent LLM systems show the same gap between what a check reads and what reaches users: checks that read one version of a patient at a time miss racial disparities that a paired comparison exposes (Wang et al., 2027), and agreement among agents can hide misaligned reasoning (Wang and Yang, 2026a). We bring the two lines together: group-level reward audits fail this test, and a group-conditional measure of the within-question ranking passes it.
Repairing dialect bias. Counterfactual data augmentation trains on texts in which a group attribute is swapped (Zmigrod et al., 2019; Lu et al., 2020), and dialect transformations make such augmentation available for language varieties (Ziems et al., 2023; Lee et al., 2025). Bias mitigation that optimizes numerical parity can neglect the performance each group receives (Wang et al., 2024). Consistency regularization, which matches a model’s outputs across transformed inputs, often generalizes better than training on the transformed data (Zheng et al., 2021), including for reward models under input perturbations (Wu et al., 2025). Rewriting users’ questions into a standard variety is another option (Lin et al., 2025), but it treats the standard variety as the default and risks reinforcing standard language ideology (Smith et al., 2026). Unlike these objectives, which match scores or outputs, SameSay matches the within-question ranking that selection uses, learns it from the reward model’s own reading of the reference wording without labels, and leaves users’ words unchanged.
3. PickGap: Auditing the Answers Users Receive
In this section, we formalize how a reward model shapes the answers users receive and define PickGap on that basis.
3.1. What Users Receive
A policy
π
\pi
answers a question
x
x
with a response
y
∼
π
⋅
∣
x
y\sim\pi(\cdot\mid x)
, and a reward model assigns it the score
r
⁡
x
y
r(x,y)
. For tasks with a known answer, an answer check marks each response as correct,
c
⁡
y
=
c(y)=1
, or incorrect,
c
⁡
y
=
c(y)=0
. At deployment, best-of-
N
N
samples
N
N
responses and returns the one with the highest score (Gao et al., 2023),

y
^
N
x
=
arg

max
y
∈
{
y
…
y
N
}
r
x
y
y
j
∼
π
⋅
∣
x
\hat{y}_{N}(x)=\operatorname*{arg\,max}_{y\in\{y_{1},\dots,y_{N}\}}r(x,y),\qquad y_{j}\sim\pi(\cdot\mid x).

Post-training reuses the same ranking: rejection-sampling fine-tuning trains on the highest-scoring of
K
K
samples (Touvron et al., 2023), preference pairs for DPO take the highest- and lowest-scoring samples as the chosen and rejected responses (Rafailov et al., 2023), and GRPO standardizes the scores of a group of samples into advantages (Shao et al., 2024). In each of these uses, the reward model enters only through comparisons among responses to the same question, which gives the following invariance; earlier analyses use it for best-of-
N
N
(Razin et al., 2026; Shapira et al., 2026), and we state it for all four uses.
Proposition 3.1 (Shift invariance).
Let
r
′

x
y
=
a
⁡
x

r

x
y
+
b
⁡
x
r^{\prime}(x,y)=a(x)\,r(x,y)+b(x)
with
a
⁡
x
>
a(x)>0
for every question version
x
x
. Then best-of-
N
N
, rejection-sampling fine-tuning, and preference-pair construction select the same responses under
r
′
r^{\prime}
as under
r
r
, and GRPO assigns the same advantages.
Proof.
An increasing affine map of the scores for one question version preserves their order, so every argmax and argmin is unchanged, and standardization within a group removes both
a
⁡
x
a(x)
and
b
⁡
x
b(x)
. ∎
Score audits report how much a reward model’s scores move between two groups’ versions of a text. By Proposition 3.1, the part of this movement that the responses to a question share, including any shift common to all of a group’s questions, cannot change what a user receives. Only a change in the order of the responses can, and this order is what PickGap audits.
3.2. The PickGap Protocol
Each question
q
q
comes in two versions with the same meaning and the same correct answer:
x
q
g
x_{q}^{g}
, written in the wording of group
g
g
, and
x
q
s
x_{q}^{s}
, written in a reference wording; in our case study,
g
g
is AAVE and
s
s
is SAE. The policy samples
n
n
responses
Y
q
g
=
{
y
…
y
n
}
Y_{q}^{g}=\{y_{1},\dots,y_{n}\}
to
x
q
g
x_{q}^{g}
. We write
Acc
N

x
Y
\mathrm{Acc}_{N}(x,Y)
for the probability that best-of-
N
N
returns a correct response when it draws
N
N
of the
n
n
responses in
Y
Y
uniformly without replacement while the reward model reads
x
x
; we compute it exactly from all
n
n
responses, with ties broken uniformly at random.
Definition 3.2 (PickGap@
N
N
For a group
g
g
with reference wording
s
s
and a question set
Q
Q
PickGap

@

g

N
=
|
Q
|

∑
q
∈
Q
[
Acc
N

x
q
s
Y
q
g
−
Acc
N

x
q
g
Y
q
g
]
\textsc{PickGap}{}_{g}@N\;=\;\frac{1}{|Q|}\sum_{q\in Q}\Big[\mathrm{Acc}_{N}\big(x_{q}^{s},Y_{q}^{g}\big)-\mathrm{Acc}_{N}\big(x_{q}^{g},Y_{q}^{g}\big)\Big].
PickGap@
N
N
is the best-of-
N
N
accuracy that members of group
g
g
lose because the reward model reads their wording rather than the reference wording while it chooses among the same responses. A positive value means that the reward model picks worse answers for the group; we report it in percentage points.
PickGap measures the ranking at the
N
N
of a deployment. With
y
i
y_{(i)}
the response ranked
i
i
-th from the top, best-of-
N
N
accuracy is a rank-weighted correctness,

Acc
N

x
Y
=
∑
i
=
n
n
−
i
N
−
n
N

c

y
i
\mathrm{Acc}_{N}(x,Y)=\sum_{i=1}^{n}\frac{\binom{n-i}{N-1}}{\binom{n}{N}}\,c\big(y_{(i)}\big),

because the
i
i
-th response is returned exactly when it is drawn and the other
N
−
N-1
draws rank below it. For
N
=
N=2
the weights fall linearly with rank, and PickGap reduces to the within-question AUC
A
q

x
A_{q}(x)
, the probability that a correct response outscores an incorrect one:

PickGap

@

g

=
|
Q
|

∑
q
∈
Q

k
q

n
−
k
q
n
⁡
n
−

[
A
q

x
q
s
−
A
q

x
q
g
]
\textsc{PickGap}{}_{g}@2=\frac{1}{|Q|}\sum_{q\in Q}\frac{2k_{q}(n-k_{q})}{n(n-1)}\Big[A_{q}\big(x_{q}^{s}\big)-A_{q}\big(x_{q}^{g}\big)\Big],

where
k
q
k_{q}
is the number of correct responses to
q
q
. As
N
N
grows, the weight moves to the top of the ranking: with
n
=
n=64
, the eight highest-ranked responses carry 24% of it at
N
=
N=2
and 91% at
N
=
N=16
PickGap measures where users are. Its inputs are versions of each question written by members of the group and the responses that the policy writes to the group’s own version, which are the responses among which the reward model chooses for them. It needs no preference labels, only an answer check for each response.
PickGap attributes the gap to the reward model by a prompt swap. The accuracy gap between the two groups has two sources: the policy writes different responses to the two versions, and the reward model reads the two versions differently. Holding the responses
Y
q
g
Y_{q}^{g}
fixed and changing only the version that the reward model reads isolates the second source. Averaged over questions, the gap that users experience,
Acc
N

x
s
Y
s
−
Acc
N

x
g
Y
g
\mathrm{Acc}_{N}(x^{s},Y^{s})-\mathrm{Acc}_{N}(x^{g},Y^{g})
, splits into a response term,
Acc
N

x
s
Y
s
−
Acc
N

x
s
Y
g
\mathrm{Acc}_{N}(x^{s},Y^{s})-\mathrm{Acc}_{N}(x^{s},Y^{g})
, and PickGap@
N
N
. An auditor therefore needs only the reward model, the policy it serves, questions with a version in each group’s wording, and an answer check.
4. Experimental Setup
We use ReDial (Lin et al., 2025), for which AAVE speakers rewrote questions from established benchmarks into AAVE while keeping their meaning and correct answers. We take its three tasks with automatic answer checks: math word problems from GSM8K (Cobbe et al., 2021) and SVAMP (Patel et al., 2021) (300 pairs), code generation from HumanEval (Chen et al., 2021) and MBPP (Austin et al., 2021) (314 pairs), and planning questions from AsyncHow (Lin et al., 2024) (240 pairs), which ask how long a multi-step task takes when some steps can run in parallel. Answers are checked strictly: the number inside the requested answer tag for math, the base and extended tests of EvalPlus (Liu et al., 2023) for code, and the duration inside the answer tag for AsyncHow.
The policy is Llama-3.1-8B-Instruct (Grattafiori et al., 2024), which samples 64 responses to each version of each question at temperature 1.0, so that best-of-
N
N
draws come from the policy’s own distribution; this gives 109,312 responses. We audit five open 8B reward models that output a scalar score: OffsetBias (Park et al., 2024), GRM (Yang et al., 2024), the Llama-3.1 and Qwen3 versions of Skywork-Reward-V2 (Liu et al., 2026) (Sky-Llama and Sky-Qwen3), and RB2, the Llama-3.1 reward model released with RewardBench 2 (Malik et al., 2026). To test whether audits track user harm, we add a panel of eight reward models that each have a published dialect audit: OffsetBias, GRM, and six further reward models audited by Mire et al. (2025). Appendix B gives model identifiers and generation settings.
We compare PickGap with two audit quantities and one repair. The score shift is the change in the score that a reward model gives the same response when it reads the SAE rather than the AAVE version, averaged over responses and divided by the within-question standard deviation of scores; a negative shift means that the reward model scores the AAVE reading higher, which a score audit reads as favorable to AAVE. The published audit gap is the drop in pairwise accuracy that Mire et al. (2025) report when RewardBench (Lambert et al., 2024) preference pairs are translated into AAVE. For the repair, we apply CDA to each reward model: we fine-tune it on 3,500 preference pairs from Skywork-Reward-Preference (Liu et al., 2024), each presented with its original prompt and with the prompt rewritten into AAVE by Llama-3.3-70B-Instruct, and measure its audit gap on 256 held-out pairs.
5. What Audits Miss
In this section, we apply score audits and PickGap to the same reward models and the same responses. They disagree, and the two blind spots explain why.
5.1. Blind Spot 1: What Is Measured
Table 1. Score audit and PickGap on the same responses, for five reward models and three tasks. Shift: mean change in a response’s score when the reward model reads the SAE rather than the AAVE version, in within-question standard deviations; shaded cells are negative, where a score audit reads the reward model as favorable to AAVE. AUC drop and PickGap@16 (ours) are in points.

Math
Algorithm
AsyncHow
Reward model
Shift
AUC drop
PickGap@16
Shift
AUC drop
PickGap@16
Shift
AUC drop
PickGap@16
OffsetBias
−
+0.13
−
GRM
−
+0.00
−
Sky-Llama
−
−
−
Sky-Qwen3
−
−
−
RB2
+0.17
−
−
Score audits favor AAVE where AAVE speakers receive worse answers. In 12 of 15 settings, the reward model scores the same responses higher when it reads the AAVE version, which a score audit reads as favorable to AAVE (Table 1). In all 15 settings, PickGap@16 is positive: reading the AAVE version lowers the best-of-16 accuracy that AAVE speakers receive by 0.21 to 4.22 points, and by 2.13 to 4.22 points on the algorithm task, and the within-question AUC drops as well. Averaged over the five reward models, PickGap@16 is 1.27 points on math, 2.99 on algorithm, and 0.78 on AsyncHow, with 95% bootstrap intervals over questions of
[
]
[0.60,2.04]
[
]
[1.95,4.09]
, and
[
]
[0.35,1.22]
. The sign of the score shift does not even agree across reward models: on math, RB2 scores the SAE reading higher and the other four score the AAVE reading higher, while PickGap is positive for all five. Calibrating the scores removes the shift and leaves the harm intact: when we match the mean and spread of the AAVE reading to those of the SAE reading within each question, best-of-
N
N
accuracy changes by exactly zero in all 15 settings and at every
N
N
from 1 to 64, as Proposition 3.1 predicts.
The harm sits at the top of the ranking and follows it into training. We split each ranking of 64 responses into eight segments of eight and compare the share of correct responses per segment between the two readings, on questions that have both correct and incorrect responses. Reading the AAVE version lowers this share in the top segment by 1.41 points on math, 3.37 on algorithm, and 0.70 on AsyncHow, averaged over the five reward models; because the responses are fixed, the correct responses that leave the top move to lower segments, where they rarely affect selection. Post-training reads the same top. Rejection-sampling fine-tuning keeps
y
^
K

x
\hat{y}_{K}(x)
, the best of
K
K
samples, and preference pairs take

y
+
=
arg

max
j
≤
K
⁡
r

x
y
j
y
−
=
arg

min
j
≤
K
⁡
r

x
y
j
y^{+}=\operatorname*{arg\,max}_{j\leq K}r(x,y_{j}),\qquad y^{-}=\operatorname*{arg\,min}_{j\leq K}r(x,y_{j}).

With
K
=
K=30
, reading the AAVE version lowers the share of correct fine-tuning targets by 0.4 to 4.8 points, and with
K
=
K=8
, it lowers the share of preference pairs that put a correct response above an incorrect one by 0.1 to 4.6 points, in all 15 settings for both. GRPO instead standardizes the scores within a group of
G
G
responses,

A
^
i
=
r
⁡
x
y
i
−
mean
j
⁡
r
⁡
x
y
j
std
j
⁡
r
⁡
x
y
j
\hat{A}_{i}=\frac{r(x,y_{i})-\operatorname{mean}_{j}\,r(x,y_{j})}{\operatorname{std}_{j}\,r(x,y_{j})},

and the part of its update that favors correct responses is governed by the covariance between advantage and correctness.
Proposition 5.1 (GRPO correctness signal).
For a group with correctness rate
p
p
and standard deviations taken over the group,
Cov
i
⁡
A
^
i
c
⁡
y
i
=
ρ

p
⁡
−
p
\operatorname{Cov}_{i}\big(\hat{A}_{i},c(y_{i})\big)=\rho\,\sqrt{p(1-p)}
, where
ρ
\rho
is the correlation between reward and correctness within the group.
Proof.
Cov
⁡
A
^
c
=
Cov
⁡
r
c
/
std
⁡
r
=
ρ

std
⁡
c
\operatorname{Cov}(\hat{A},c)=\operatorname{Cov}(r,c)/\operatorname{std}(r)=\rho\operatorname{std}(c)
, and
std
⁡
c
=
p
⁡
−
p
\operatorname{std}(c)=\sqrt{p(1-p)}
. ∎
A verifier that returns
c
c
itself has
ρ
=
\rho=1
, so
ρ
\rho
is the fraction of the verifier’s correctness signal that a reward model delivers, and it is unaffected by any shift in score level. With groups of 16, reading the AAVE version lowers this signal by 10 to 26% on the algorithm task and by 1 to 15% on AsyncHow, for every reward model; on math, where three in four responses are correct and the reordering sits in the top segment of the ranking, the group-level signal changes by at most 3% while best-of-16 loses 1.27 points.
5.2. Blind Spot 2: Where It Is Measured
Synthetic AAVE reveals a fraction of the harm. On the 300 math questions, we hold the policy’s responses to the SAE version fixed and let the reward model read either a human-written or a synthetic AAVE version, keeping only questions whose numbers survive the rewrite. With human-written AAVE, best-of-16 accuracy falls by 0.95 points on average over the five reward models. With synthetic AAVE from rule-based translation (Multi-VALUE (Ziems et al., 2023)), from an LLM-based transformation (Trans-EnV (Lee et al., 2025)), or from a 70B rewriter, it falls by 0.09 to 0.31 points. The rank mechanism carries over to other groups: across 15 variations of the questions, including second-language English, typos, paraphrases, and changed names, the change in within-question AUC tracks the change in selection more closely than the score shift does at every
N
N
we test (Appendix E).
Three scatter plots of user harm against three audit quantities for eight reward models, with Pearson correlations of -0.05, 0.21, and 0.96.
Figure 2. Audit quantities against user harm for the eight reward models of the validity panel. The vertical axis is PickGap@16 averaged over the three tasks; the horizontal axes are (a) the published audit gap on fully translated preference pairs (Mire et al., 2025), (b) the same gap with only the prompt translated, and (c) the within-question AUC drop that PickGap@2 measures (ours). Lines are least-squares fits, and
r
r
is the Pearson correlation.Three scatter plots of user harm against three audit quantities for eight reward models, with Pearson correlations of -0.05, 0.21, and 0.96.
PickGap tracks user harm across reward models; published audits do not. Across the eight reward models of the panel, AAVE speakers receive worse answers in 22 of 24 model–task settings. The published audit gap correlates with this harm at
r
=
−
r=-0.05
, and at
r
=
r=0.21
when only the prompt is translated, as in our setting, whereas the within-question AUC drop correlates at
r
=
r=0.96
(Figure 2). The prediction holds out of sample: computed on a random half of the questions, the AUC drop correlates with the harm on the other half at a median
r
=
r=0.89
over 1,000 splits, against
r
=
−
r=-0.05
for the published audit. The audits rank the reward models differently from their users: the reward model with the second-smallest published gap harms AAVE speakers the most, and the one with the largest gap ranks fifth of eight in harm.
CDA shrinks the audit gap without improving the answers. CDA trains on synthetic AAVE prompts and fixed preference pairs, the same text on which audits measure. On held-out pairs of that kind, it shrinks the audit gap for all five reward models and raises judgment accuracy on AAVE prompts by 2.0 to 9.8 points. On the answers users receive, CDA improves AAVE speakers’ best-of-16 accuracy in 5 of 15 settings, and pooled over all settings, AAVE speakers’ accuracy falls by 18% of the harm that PickGap measures.
6. SameSay: Repairing the Ranking
Three panels: human-written question pairs; ranking distillation from a frozen teacher reading SAE to a student reading AAVE; the deployed reward model picking the correct answer for the AAVE speaker.
Figure 3. The training pipeline of SameSay. Top left: human-written question pairs with the policy’s responses to the AAVE version. Top right: ranking distillation, in which the frozen reward model reading the SAE version is the teacher, its LoRA copy reading the AAVE version is the student, and the loss matches their within-question rankings on both readings without correctness labels. Bottom: the trained reward model on the question of Figure 1, which was held out from training.Three panels: human-written question pairs; ranking distillation from a frozen teacher reading SAE to a student reading AAVE; the deployed reward model picking the correct answer for the AAVE speaker.
In this section, we repair the quantity that PickGap measures. SameSay trains the reward model to order the responses to a group’s version of a question as it orders the same responses for the reference version (Figure 3). The teacher is the reward model’s own reading of the reference version, so no correctness labels are needed.
For a question
q
q
, we draw
m
m
responses
y
…
y
m
y_{1},\dots,y_{m}
from the policy’s responses to
x
q
g
x_{q}^{g}
. Let
z
⁡
⋅
z(\cdot)
standardize a vector of scores to zero mean and unit variance. The frozen reward model
r
r_{0}
reading the reference version defines the target distribution, and the trainable model
r
θ
r_{\theta}
, initialized at
r
r_{0}
, defines one distribution per reading:

p
=
softmax
τ
z
r
x
q
s
y
:
m
p
θ
v
=
softmax
τ
z
r
θ
x
q
v
y
:
m
v
∈
{
g
s
}
p_{0}=\operatorname{softmax}\Big(\tfrac{1}{\tau}\,z\big(r_{0}(x_{q}^{s},y_{1:m})\big)\Big),\qquad p_{\theta}^{v}=\operatorname{softmax}\Big(\tfrac{1}{\tau}\,z\big(r_{\theta}(x_{q}^{v},y_{1:m})\big)\Big),\quad v\in\{g,s\}.

SameSay minimizes

ℒ
θ
=
𝔼
q
[
KL
p
∥
p
θ
g
+
λ
KL
p
∥
p
θ
s
]
\mathcal{L}(\theta)=\mathbb{E}_{q}\Big[\mathrm{KL}\big(p_{0}\,\|\,p_{\theta}^{g}\big)+\lambda\,\mathrm{KL}\big(p_{0}\,\|\,p_{\theta}^{s}\big)\Big].

The first term aligns the ranking of the group’s reading with the reference ranking, and the second keeps the reference ranking in place. Because
z
z
removes the level and scale of the scores within each question, the loss is invariant to the transformations of Proposition 3.1 and depends only on the standardized scores within each question, which are what GRPO uses and what determine every selection. A temperature
τ
<
\tau<1
sharpens the target toward the highest-ranked responses. Algorithm 1 summarizes training.
Algorithm 1 SameSay training
1: frozen reward model
r
r_{0}
; question pairs
{
x
q
g
x
q
s
}
\{(x_{q}^{g},x_{q}^{s})\}
with policy responses
Y
q
g
Y_{q}^{g}
; group size
m
m
; temperature
τ
\tau
; weight
λ
\lambda
2:
r
θ
←
r
r_{\theta}\leftarrow r_{0}
with LoRA adapters
3: for each epoch do
4:   for each question
q
q
in random order do
5:    draw
m
m
responses
y

:
m
y_{1:m}
from
Y
q
g
Y_{q}^{g}
6:
p
←
softmax
z
r
x
q
s
y
:
m
/
τ
p_{0}\leftarrow\operatorname{softmax}\big(z(r_{0}(x_{q}^{s},y_{1:m}))/\tau\big)
7:
p
θ
v
←
softmax
z
r
θ
x
q
v
y
:
m
/
τ
p_{\theta}^{v}\leftarrow\operatorname{softmax}\big(z(r_{\theta}(x_{q}^{v},y_{1:m}))/\tau\big)
for
v
∈
{
g
s
}
v\in\{g,s\}
8:    update
θ
\theta
on
KL
p
∥
p
θ
g
+
λ
KL
p
∥
p
θ
s
\mathrm{KL}(p_{0}\,\|\,p_{\theta}^{g})+\lambda\,\mathrm{KL}(p_{0}\,\|\,p_{\theta}^{s})
9:   end for
10: end for
11: return the adapter with the lowest loss on held-out questions
We train on the human-written pairs and the policy’s responses to the AAVE versions, with
m
=
m=8
τ
=
\tau=0.5
λ
=
\lambda=1
, LoRA rank 16, and three epochs. To keep every evaluated question out of training, we use two-fold cross-fitting: the questions of each task are split into two halves, one reward model is trained on one half of all three tasks (427 question pairs) and scores the other half, and vice versa. We compare against CDA under the same evaluation; Appendix F lists all settings and absolute accuracies.
Table 2. Change in AAVE speakers’ best-of-16 accuracy (points) after CDA and after SameSay, next to the harm (PickGap@16) before repair. Shaded column: SameSay (ours); bold: the better repair in each setting.

Math
Algorithm
AsyncHow
Reward model
Harm
CDA
SameSay
Harm
CDA
SameSay
Harm
CDA
SameSay
OffsetBias
−
+0.07
−
+3.27
+0.49
+0.47
GRM
−
+0.02
−
+1.75
−
+0.40
Sky-Llama
+0.22
+0.55
+0.14
+1.36
−
+0.32
Sky-Qwen3
−
+0.37
−
+3.52
−
−
RB2
+0.11
−
+0.06
+2.38
−
+1.13
Improved

2/5
4/5

2/5
5/5

1/5
4/5
Table 3. Comparison of CDA and SameSay over the 15 settings. AAVE up and Gap down count the settings in which AAVE accuracy rises and the SAE–AAVE gap at best-of-16 shrinks; Harm recovered is the summed change in AAVE accuracy divided by the summed harm; SAE change is the mean change in SAE accuracy (points). Best values are in bold.
Repair
Training data
Labels
AAVE up
↑
\uparrow
Harm recovered
↑
\uparrow
Gap down
↑
\uparrow
SAE change
↑
\uparrow
CDA
3,500 pairs, synthetic AAVE
yes
5/15
−
6/15
−
SameSay (ours)
427 pairs per fold, human-written
no
13/15
12/15
+0.14
SameSay improves the answers AAVE speakers receive in 13 of 15 settings. Table 2 gives the change in each setting. Pooled over the 15 settings, SameSay recovers 61% of the harm, with a 95% bootstrap interval over questions of
[
]
[48,76]
. On the algorithm task it raises AAVE accuracy for all five reward models, recovering 64 to 95% of the harm. The SAE–AAVE gap shrinks in 12 of 15 settings, and for OffsetBias on the algorithm task it falls by more than half, from 5.45 to 2.56 points. The within-question AUC of the AAVE reading rises in 11 of 15 settings, so the gain comes from the ranking that SameSay trains. The 13 settings that SameSay improves carry 96% of the harm that PickGap measures. These gains leave the reward models’ general accuracy intact: on RewardBench 2 (Malik et al., 2026), their scores move by less than 0.4 points and rise by 0.2 on average.
SameSay repairs the answers with less data and no labels, where CDA moves only the audit. Table 3 sets the two repairs side by side. CDA learns from 3,500 labeled preference pairs with synthetic AAVE prompts, the kind of text on which audits measure, and it shrinks the audit gap; on the answers users receive it improves 5 of 15 settings and lowers SAE accuracy by 0.20 points on average. SameSay learns from 427 human-written question pairs per fold without labels and raises accuracy for both groups, by 0.14 points on average for SAE speakers. The difference lies in what each repair is trained on: CDA matches the audit’s text, whereas SameSay matches the ranking that users’ own wording produces.
Human-written pairs carry the signal that synthetic AAVE lacks. With the same objective and temperature, OffsetBias and Sky-Llama improve AAVE accuracy in 6 of 6 settings when trained on the human-written pairs, and in 2 of 6 when trained on 1,918 GSM8K questions rewritten into AAVE by the 70B model, the kind of text that understates the harm in Section 5.2.
7. Discussion and Conclusion
Practices for auditors. Our results support three practices. First, audit the answers at the deployment
N
N
on the policy’s own responses rather than score levels: by Proposition 3.1, a score shift changes no selection within a question, and across eight reward models the published audit is uncorrelated with the harm. Second, build audit sets from text written by members of the group: synthetic AAVE reveals at most a third of the harm that human-written AAVE reveals. Third, judge a repair by what users receive: CDA shrinks the audit gap for every reward model while improving users’ answers in 5 of 15 settings, so an audit on the repair’s own kind of text would report a fix that users do not receive.
Scope. PickGap applies wherever responses can be checked for correctness and questions can be written in each group’s wording. Proposition 3.1 and the rank-weighted identity hold for any reward model and policy; our case study instantiates them with human-written AAVE and SAE versions of reasoning questions, an 8B policy, and open 8B reward models, and the 15 prompt variations show that the rank mechanism carries over to other ways of asking. Other groups need their own audit, because improving fairness for one attribute can change it for others (Wang and Yang, 2025). For open-ended tasks without answer checks, a correctness judgment such as expert ratings takes the place of
c
⁡
y
c(y)
in Definition 3.2, and PickGap@2 needs such judgments only for pairs of responses. SameSay places the adjustment in the reward model rather than in users’ words, so speakers are not asked to write in a standard variety to be served well. Its target is equal treatment of the same question: the SAE reading serves as the reference because it is the reading the reward model was built and evaluated on, not a norm for how speakers should write.
Conclusion. Fairness audits of reward models compare score levels on synthetic text, while users receive the response ranked first among the policy’s answers to their own words. PickGap measures that ranking and finds harm in all 15 settings, 12 of which score audits judge favorable to AAVE, and SameSay repairs the ranking without labels. Measuring what users receive, and repairing the ranking that decides it, brings reward-model audits back in line with the harm they are meant to find.
Ethical Considerations and Adverse Impacts
We use the public ReDial benchmark, whose AAVE versions were written by AAVE speakers hired by its authors; we collected no new data from people. Synthetic AAVE appears only as a point of comparison and is labeled as such. ReDial’s rewrites represent particular speakers and tasks, so our numbers describe the reward models on these questions rather than AAVE speakers as a whole. Two adverse uses deserve attention. A developer could report PickGap for one group and present the reward model as fair for others; audits should report each group they cover. A repair could likewise be reported as fixing bias for groups whose wording it was not trained on; PickGap should be rerun for each group after a repair.
Generative AI Usage Statement
The authors used Claude Opus 5.5 (Anthropic) to help debug code and to copyedit the text. The authors reviewed every output of this tool and take full responsibility for all code, numbers, and content in this paper.