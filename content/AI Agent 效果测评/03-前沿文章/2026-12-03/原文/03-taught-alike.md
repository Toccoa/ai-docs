# 原文存档｜Taught Alike, Graded Alike: Why Better Models Make the Same Mistakes

> 来源：arXiv:2612.02380v1（cs.CL）　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.02380
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

When twelve frontier models from three labs agree against MMLU’s answer key, the key is wrong on all 63 of those questions that experts or published sources can settle. The 142 public reward models of 17 developers err so alike that they count as 2.6 independent ones. When thirteen graders, the human vote among them, rank thirteen groups of reward models, they crown eleven different champions. Such shared errors and rankings are read as facts about the models. We show that they are made by keys, teachers and graders, and that one law joins the three. As models improve, learn from teachers or are pooled by graders, independent errors wash out and shared tilts concentrate, so the better the models, the more of what they share is made by us. Keys: by the experts’ corrected key, frontier models err no more alike than the best earlier models (0.50 against 0.51). Teachers: in an experiment that assigns the teacher of 144 reward models, every LLM judge passes its errors to its students, more than a placebo with its accuracy and taste for length does and, in 28 of 30 cases, more than the real judge most like it. Graders: judges favour their own makers’ models on a public leaderboard, and in our experiment no judge ranks the reward models trained on human votes above fifth of thirteen. Recusal grades each model only with the judges unrelated to it, found from the judges’ own agreement without human labels. It ranks those models first and raises the rank correlation with the human order from 0.19 to 0.69. Check the key, recuse the teacher, name the grader.
Keywords:
evaluation, benchmarks, answer keys, LLM-as-a-judge, reward models, correlated errors, label noise
Figure 1: Three parties to a shared error. (a) Keys: mean error correlation of two models on MMLU by MMLU’s key and by the experts’ corrected key, for earlier models by accuracy and for twelve frontier models; dotted: the best earlier models by the experts’ key. (b) Teachers: error correlation with an LLM judge of its own student, of the student of the real judge most like it, and of the student of its placebo, which has the judge’s accuracy and taste for length and nothing else of its judgment. (c) Graders: rank correlation of the order of thirteen groups of students with the human vote’s, mean over three bases (markers: each base), graded by one judge, by all judges, or by recusal (Section 5); dashed: the best single judge, picked with labels. Bars: 95% intervals over questions (a) and test pairs (b, c).
1 Introduction
Ask a frontier model how long the subkey of each round of the DES cipher is, and it answers 48 bits. We asked twelve models from three labs, and all twelve answered 48. The answer key of MMLU says 56. A leaderboard therefore records twelve errors, and anyone who compares the models finds that all twelve failed on the same question. Either twelve models made one mistake, or one key did.11 1 The key did. The standard gives each round “a 48-bit block
K
n
K_{n}
which is a permuted selection of bits from KEY” (FIPS 46-1).
This is not a curiosity. On 69 MMLU questions all twelve models give one answer and the key another, and wherever experts or published sources can settle the question, the key is wrong: 63 times out of 63. These questions are 1.3% of the ones we use, yet they carry 37% of the covariance of the twelve models’ errors (Figure 2a).
That models fail together is well documented. Across hundreds of LLMs, two models that miss a question usually choose the same wrong answer, the more so if both are accurate, and LLM judges favour models whose errors resemble their own (Kim et al., 2025; Goel et al., 2025; Panickssery et al., 2024). The overlap limits every remedy that uses one model to check another: a panel of judges (Verga et al., 2024), an ensemble of reward models (Coste et al., 2024), one model overseeing another. It is read as a fact about the models. In the words of a recent title, great models think alike (Goel et al., 2025).
We ask whose mistakes these are. A shared error has three parties: two models that agree, and a reference that disagrees with them (Section 2). It can therefore be made on either side, by the reference, or by whatever made the two models agree, such as a teacher whose labels both learned from. We change each party in turn and hold the rest fixed. Shared errors, we find, are made by keys, teachers and graders before they are made by models.
One law runs through all three. As models improve, learn from teachers, or are pooled by graders, independent errors wash out and shared tilts, errors made the same way every time, concentrate. A better model sheds its own errors but keeps its key’s, so two models that never err share every error the key makes. A student drops its teacher’s noise and keeps its tilt. A panel of graders cancels its members’ independent errors and adds up the tilts they share. Wherever the tilt sits, in the key, the labels or the grader, the better models get, the more of what they share is made by us (Figure 4).
•	• Keys (Section 3). A wrong key marks every model wrong on the same question, and as models improve, wrong keys become more of what they miss: they are 54% of the misses of the most accurate model. By MMLU’s key, frontier models err more alike than the best earlier models. By the experts’ corrected key, they do not (0.50 against 0.51; Figure 1a), and we prove that the correlation a wrong key forces grows as models improve (Proposition 1). Cleaning fourteen saturated benchmarks doubles the independent evidence in a leaderboard of 17 models.

•	• Teachers (Section 4). We assign the teacher. Twelve LLM judges label the same 15,000 pairs of chatbot responses, and 144 reward models learn from one judge’s labels, from a placebo with that judge’s accuracy and taste for length, or from human votes. Every judge passes its errors to its students, beyond its placebo on every base and, in 28 of 30 cases, beyond the real judge most like it (Figure 1b). Better students borrow more: from 1.7B to 8B, the share of a student’s errors that its teacher also makes rises from 56% to 67%, 3.1 points more than for the students of human votes. Alike teachers make alike students (Lemma 2), the 142 public reward models count as 2.6 independent ones, and a pool can be priced before it is built (Proposition 2).

•	• Graders (Section 5). Whoever grades, wins. Thirteen graders, the twelve judges and the human vote, crown eleven different champions among thirteen groups of students, and no judge ranks the students of human votes above fifth. The crown grows with the students, from 10.5 points at 1.7B to 12.7 at 8B for the six judges with students at both sizes, and judges favour their own makers’ chatbots on a public leaderboard too. Averaging the judges keeps the crown. Recusal removes it: it grades each model only with the judges unrelated to it, finds them from the judges’ own agreement without human labels, and ranks the students of human votes first on every base (Figure 1c, Proposition 3).

2 Three parties to a shared error
Model
j
j
gives item
i
i
an answer
y
i

j
y_{ij}
, a reference gives
r
i
r_{i}
, and the model errs against the reference when the two differ:
m
i

j
=
[
y
i

j
≠
r
i
]
m_{ij}=\mathbb{1}[y_{ij}\neq r_{i}]
. A leaderboard sees
m
m
. Where the truth
t
i
t_{i}
is known, we also write
e
i

j
=
[
y
i

j
≠
t
i
]
e_{ij}=\mathbb{1}[y_{ij}\neq t_{i}]
. We measure how alike two models err by the correlation of their errors over items,
ϕ
j

l
=
corr
⁡
m
j
m
l
\phi_{jl}=\operatorname{corr}(m_{j},m_{l})
. To locate their shared error we split its covariance over the items: the share that a set of items carries is the sum over them of
m
i

j
−
m
¯
j

m
i

l
−
m
¯
l
(m_{ij}-\bar{m}_{j})(m_{il}-\bar{m}_{l})
, divided by the same sum over all items. On a question with two options, two models are both wrong exactly when they agree with each other and the reference disagrees with them:

P
⁡
m
j
=
m
l
=
=
P
⁡
y
j
=
y
l
⏟
agreement
⋅
P
⁡
r
≠
y
j
∣
y
j
=
y
l
⏟
the reference disagrees
P(m_{j}{=}m_{l}{=}1)=\underbrace{P(y_{j}{=}y_{l})}_{\text{agreement}}\cdot\underbrace{P(r\neq y_{j}\mid y_{j}{=}y_{l})}_{\text{the reference disagrees}}.

The identity names the two places to intervene. A teacher that two models share moves both factors: it makes them agree more often, and it changes on which items they agree. Section 3 changes the reference and holds the models fixed. Section 4 changes a model’s teacher and holds everything else fixed; it also measures agreement, which needs no reference. Section 5 makes the teacher the reference. With more options, Equation 1 covers the joint misses on the same wrong option, which are 88% of the joint misses of frontier models on MMLU.
What a reference adds. Let
F
F
mark the items on which the reference is wrong, a share
η
\eta
. Write
C
j

l
m
C^{m}_{jl}
and
C
j

l
e
C^{e}_{jl}
for the covariances of two models’ errors against the reference and against the truth, and
C
j

l
m
|
F
C^{m|F}_{jl}
C
j

l
e
|
F
C^{e|F}_{jl}
for the same over the flawed items.
Lemma 1 (What a reference adds).
For every pair, with no assumption on how models and reference depend on one another,

C
j

l
m
−
C
j

l
e
=

\displaystyle C^{m}_{jl}-C^{e}_{jl}={}
η
⁡
[
C
j

l
m
|
F
−
C
j

l
e
|
F
]
\displaystyle\eta\,\big[C^{m|F}_{jl}-C^{e|F}_{jl}\big]

+
η
⁡
−
η

[
Δ
j
m

Δ
l
m
−
Δ
j
e

Δ
l
e
]
\displaystyle+\eta(1-\eta)\big[\Delta^{m}_{j}\Delta^{m}_{l}-\Delta^{e}_{j}\Delta^{e}_{l}\big],

where
Δ
j
m
=
𝔼
⁡
[
m
j
∣
F
=
]
−
𝔼
⁡
[
e
j
∣
F
=
]
\Delta^{m}_{j}=\mathbb{E}[m_{j}\mid F{=}1]-\mathbb{E}[e_{j}\mid F{=}0]
and
Δ
j
e
=
𝔼
⁡
[
e
j
∣
F
=
]
−
𝔼
⁡
[
e
j
∣
F
=
]
\Delta^{e}_{j}=\mathbb{E}[e_{j}\mid F{=}1]-\mathbb{E}[e_{j}\mid F{=}0]
Equation 2 is the law of total covariance over
F
F
(proofs in Appendix C). Its second term needs only each model’s own error rates, and its first is zero when models err independently given
F
F
. With two answers, what a reference adds has a sign.
Corollary 1 (Inflate or hide).
With two answers, let
q
j
=
𝔼
⁡
[
e
j
∣
F
=
]
q_{j}=\mathbb{E}[e_{j}\mid F{=}1]
be the share of the flawed items on which model
j
j
sides with the reference. Then

𝔼
⁡
[
m
j
]
−
𝔼
⁡
[
e
j
]
\displaystyle\mathbb{E}[m_{j}]-\mathbb{E}[e_{j}]

=
η
⁡
−

q
j
\displaystyle=\eta\,(1-2q_{j}),

𝔼
⁡
[
m
j

m
l
]
−
𝔼
⁡
[
e
j

e
l
]
\displaystyle\mathbb{E}[m_{j}m_{l}]-\mathbb{E}[e_{j}e_{l}]

=
η
⁡
−
q
j
−
q
l
\displaystyle=\eta\,(1-q_{j}-q_{l}).

A reference inflates the error and the shared error of models that leave its errors (
q
j
<
q_{j}<\tfrac{1}{2}
q
j
+
q
l
<
q_{j}+q_{l}<1
) and hides those of models that follow them.
A wrong key does the first to every model it grades. A teacher that grades its own students does the second: by Equation 3 it raises their grade by
η
⁡

q
−
\eta(2q-1)
. Here
η
\eta
is the share of items on which teacher and truth differ, and
q
q
the share of those on which a student sides with its teacher.
What a pool is worth. If
k
k
evaluators have errors of equal variance with mean pairwise correlation
ρ
¯
>
\bar{\rho}>0
, the mean of their votes has the error variance of the mean of

n
eff
=
k
+
k
−

ρ
¯
≤
ρ
¯
n_{\mathrm{eff}}=\frac{k}{1+(k-1)\bar{\rho}}\;\leq\;\frac{1}{\bar{\rho}}

independent evaluators (Kish, 1965). Errors that a pool shares cap the evidence it holds, however large it grows.
Data.
We use public per-item results for MMLU (Hendrycks et al., 2021; Liang et al., 2023; Gema et al., 2025), for hand-cleaned benchmarks (Vendrow et al., 2025) and for reward models (Malik et al., 2026). We add three things of our own: the answers of twelve frontier models to MMLU, a check of disputed keys against published sources, and the labels of twelve judges on 15,000 pairs of responses. On those labels, on placebos and on human votes we train 144 reward models. Appendix A gives every headline number with its 95% interval (Table 3) and the scope of each result.
3 Keys: graded alike
A wrong key is a tilt that every model it grades shares, and as models improve it becomes more of what they share.
3.1 When strong models agree against the key
Experts audited every question. MMLU-Redux’s experts re-annotated MMLU and corrected 85 keys among the 5,406 questions we use (Gema et al., 2025). Their audit does not depend on how models answer, so it measures the key’s part in every group of models alike. We take the stored answers of 79 earlier models from HELM (Liang et al., 2023) and add twelve current models, four each from Anthropic, Google and OpenAI, at their lowest reasoning setting (Appendix F).
Where all twelve agree against the key, every key that can be checked is wrong. On 69 questions all twelve frontier models give one answer and the key another (Table 1 shows four). The experts had already corrected 34 of these keys. For the other 35, which they had kept, we looked for a published source that decides between the two answers. The sources include a NIST standard, NASA, two Federal Reserve Banks, the World Health Organization, encyclopedias, textbooks and the texts the questions cite (Table 26 quotes each passage). The sources show 29 of these keys wrong and uphold none; six stay open. A blind crowd check agrees. Workers judged one option at a time without knowing whose it was, and with their noise modelled on control questions, the key’s option is right on an estimated 12% of these questions and the models’ on 78% (Appendix F). So the key is wrong on all 63 questions that can be settled, and the models are right on 61 of them.
Table 1: Four of the 69 questions, with the key, the answer of all twelve frontier models and the deciding source (Table 26 quotes each). The blind crowd check upheld the first key, and one other; the sources show both wrong.
Question (shortened)
Key
All twelve models
Deciding source
An American buys an entertainment system made in China; how do the national accounts record it?
Net exports and GDP both fall
Net exports fall, GDP does not change
Federal Reserve Bank of St. Louis: imports have no direct effect on GDP
A Durbin–Watson statistic near zero: the first-order autocorrelation is close to
minus one
plus one
Penn State, STAT 501: values between 0 and 2 indicate positive autocorrelation
The subatomic particle with the most penetrating ability
a beta particle
a neutron
U.S. NRC: only large amounts of water or light atoms stop neutrons
Who is harmed by unexpectedly high inflation?
workers with cost-of-living raises
savers in fixed-rate long-term assets
Federal Reserve Bank of San Francisco: lenders lose
Agreement is the signal. The more strong models agree against a key, the likelier the key is wrong. The experts’ audit, which did not depend on the models, shows it (Figure 2b). The experts corrected 14% of the keys that at least two frontier models contradict with one answer, 37% of those that at least eight contradict, and 49% of those that all twelve contradict. With the sources, 63 of these 69 keys are wrong. Agreement of all twelve alone flags 34 of the experts’ 85 corrections.
Figure 2: Keys. (a) The error covariance of twelve frontier models, split over the questions (counts above the bars) by how many of the models give one and the same answer against the key, and by what is known of the key. (b) Among the questions on which at least
k
k
of the twelve give one answer against the key, the share whose key MMLU-Redux’s experts corrected (squares); for
k
=
k=12
, the share wrong by the experts or by a published source, 63 of 69 (diamond). (c) Questions that two models both miss, per pair, among the experts’ 85 wrong keys and among the other questions, for earlier models by accuracy and for the frontier models. Bars: 95% intervals over questions (b) and over models and questions (c).
3.2 Correcting the key
Wrong keys are much of what the best models miss. The most accurate model, Claude Fable 5.2, misses 169 questions, and 91 of them (54% [46, 61]) have a key known to be wrong; for the least accurate of the twelve, the share is 14%. A model that answered every question correctly would score at most 97.9% by MMLU’s key, and Claude Fable 5.2 scores 96.9%. Of the questions that two frontier models both miss, 53% [47, 59] have a key known to be wrong.
The better the models, the more correcting the key removes. Correcting the experts’ 85 keys removes 2.2% of the error covariance of two earlier models below 70% accuracy, 6.9% of two above 80%, and 26.4% of the twelve frontier models’. The frontier’s share exceeds that of the best earlier models by 19.5 [13.8, 26.4] points when models and questions are resampled. Correcting all 114 keys known to be wrong removes 42% [35, 50].
A few questions carry most of it. The 3% of questions on which at least eight frontier models agree against the key carry 74% [70, 78] of their error covariance (Figure 2a).
3.3 Why the key matters more as models improve
Wrong keys stay while other misses fall (Figure 2c). Two weak earlier models both miss about as many of the experts’ 85 questions as two frontier models do (60 against 66), while their other joint misses fall from 1,281 to 117. Wrong keys catch every model alike, so as models improve they become a larger part of what remains. With
F
F
η
\eta
m
j
m_{j}
and
e
j
e_{j}
as in Section 2:
Proposition 1 (A wrong key forces more correlation on better models).
Let
<
η
<
0<\eta<1
and let two models err independently given
F
F
. Let
x
j
=
𝔼
⁡
[
e
j
∣
F
=
]
x_{j}=\mathbb{E}[e_{j}\mid F{=}0]
be model
j
j
’s error rate where the reference is right and
a
j
=
𝔼
⁡
[
m
j
∣
F
=
]
a_{j}=\mathbb{E}[m_{j}\mid F{=}1]
the rate at which it departs from the reference where the reference is wrong, with
x
j
<
a
j
x_{j}<a_{j}
for both models. Their measured errors have correlation

ϕ
j

l
F
=
η
⁡
−
η

a
j
−
x
j

a
l
−
x
l
m
¯
j

−
m
¯
j

m
¯
l

−
m
¯
l
\phi^{F}_{jl}=\frac{\eta(1-\eta)\,(a_{j}-x_{j})(a_{l}-x_{l})}{\sqrt{\bar{m}_{j}(1-\bar{m}_{j})\,\bar{m}_{l}(1-\bar{m}_{l})}},

with
m
¯
j
=
−
η

x
j
+
η

a
j
\bar{m}_{j}=(1-\eta)x_{j}+\eta a_{j}
. It is strictly decreasing in
x
j
x_{j}
and in
x
l
x_{l}
, strictly increasing in
a
j
a_{j}
and in
a
l
a_{l}
, and equal to one at
x
j
=
x
l
=
x_{j}=x_{l}=0
a
j
=
a
l
=
a_{j}=a_{l}=1
A model improves by lowering
x
x
and by raising
a
a
, and each step raises the correlation that the key forces between it and every other model. Two models that never err have error correlation exactly one against a flawed key: every miss they have left is the key’s. The numerator is the covariance that an imperfect reference induces between two tests that are independent given the truth (Vacek, 1985); Proposition 1 gives the direction in which it moves as models improve.
MMLU follows Proposition 1. Through the second term of Equation 2, the experts’ wrong keys add 0.16 [0.11, 0.21] to the error correlation of two frontier models, four times as much as for two earlier models above 80% accuracy (0.04), while the first term is negligible (
−
0.005). Correcting the keys lowers the frontier’s correlation only from 0.57 to 0.50, less than the keys add, because it also lowers each model’s error rate, and with it the variance that the covariance is divided by. From each model’s own rates alone, Equation 2 predicts the change for all 4,095 pairs of the 91 models: predicted and observed changes correlate at
r
=
r=0.96
, and at 0.73 [0.64, 0.80] on held-out questions (Corollary 2, Appendix C).
The frontier’s extra error correlation is the key’s. By MMLU’s key, the frontier models’ errors correlate more than those of the 27 earlier models above 80% accuracy (0.57 against 0.53). By the experts’ key they do not (0.50 against 0.51). Correcting the keys takes 0.06 [0.04, 0.08] more from the frontier’s correlation than from theirs, more than the whole difference of 0.04. What the key does not explain is which wrong answer two models pick. With every known wrong key corrected, two frontier models that both miss a question still choose the same wrong answer 84% of the time, against 67% for the best earlier models (Kim et al., 2025); that share is the models’ own. With reasoning on, the picture is the same (Section F.2).
3.4 Beyond MMLU
MMLU is not special. Platinum Benchmarks re-examined by hand every item of fifteen saturated benchmarks that some frontier model got wrong (Vendrow et al., 2025). On the fourteen with stored outputs, we score 17 models of eight labs against the original and the cleaned targets. Cleaning removes 58.5% [46.9, 67.9] of the error covariance on the eleven sets with one answer per question. Over all fourteen sets, the 17 models amount to 1.5 independent models by the original targets and 2.9 by the cleaned ones (Equation 5). Cleaning a benchmark doubles the independent evidence in its leaderboard.
Nor is it special to multiple choice. The same holds for free-form answers (Appendix H). For 6,513 answers to quiz questions, the reference is a string key read by a Claude model, and two graders, Claude Opus 5.5 and Fable 5.2, judge the same answers. Where a grader disagrees with the reference and two crowd workers agree on the case, they side with the grader on 56 of 92 answers, and on 3.7% of all answers the reference is wrong while both graders are right. A reference of the graders’ own family also hides errors (Equation 4). On answers where the reference and both graders agree, panels of five new workers found all three wrong five times, every time among the 84 answers on which judges of other labs dissent and never among the 150 others (Fisher’s exact test,
p
=
p=0.006

Figure 3: Teachers and graders. (a) Each judge’s error correlation with its own student and with its placebo’s student, on three base models: twelve judges on SmolLM2-1.7B and OLMo-2-1B, six on Llama-3.1-8B (Table 11 names the judges). (b) SmolLM2-1.7B: a student’s error correlation with a judge, by the judge’s tie to the student’s teacher (the teacher, its series partner, another judge of its group, a judge of the other group), for the students of judges and of placebos; bars, means over teachers; dots, teachers. (c) Whoever grades, wins: thirteen graders (twelve judges and people) rank thirteen groups of students on SmolLM2-1.7B by agreement with the grader’s labels; darker is a higher rank, and each grader’s own students are outlined.
4 Teachers: taught alike
A teacher’s tilt is shared by every student that learns from its labels; its noise is not.
4.1 Swapping the teacher
Twelve LLM judges label the same 15,000 Chatbot Arena battles, pairs of responses with a human vote (Chiang et al., 2024). Six judges are served through APIs (two each of Claude, Gemini and GPT models) and six have open weights (two each of Qwen, Phi and Granite). The two judges of one product line form a series, and the API and the open-weight judges form two groups. Each judge teaches reward models, its students, on its labels. All students on a base train on the same 12,000 pairs in the same order, so between two students only the labels differ. The bases come from three families: SmolLM2-1.7B (three seeds per judge), OLMo-2-1B and, for one judge of each series, Llama-3.1-8B, each fine-tuned with LoRA.
Each judge also has a placebo: the human vote, flipped at random at the judge’s own rate of disagreement with it, separately for the pairs where the human prefers the longer response and where it prefers the shorter. A placebo has its judge’s accuracy and taste for length, and nothing else of its judgment. Placebos and human votes have students too, 144 reward models in all, on these three bases and SmolLM2-360M (Section E.7). An error is a preference that differs from the human vote, on the 2,993 held-out pairs that carry every judge’s label.
4.2 A student repeats its teacher’s errors
Every judge passes its errors on. On SmolLM2-1.7B, a student’s errors correlate 0.43 with its teacher’s, against 0.26 for the student of the teacher’s placebo. The difference is positive for every judge on every base (Figure 3a, Table 11):
+
+0.16
[0.14, 0.19] across judges here,
+
+0.20
on OLMo-2-1B and
+
+0.26
on Llama-3.1-8B. No reference is needed to see it. A judge agrees with its own student on 74.0% of the test pairs and with its placebo’s student on 66.5%.
A learnable control gives the same answer. For each judge we take the judge of another series most like it in accuracy and in taste for length, at most 11 points apart on the two (Section E.3). A judge’s errors correlate 0.43 with its own student’s and 0.37 with the student of the judge most like it. Its own student is the closer in 28 of 30 cases over the three bases (
+
+
0.05 [0.03, 0.08] on SmolLM2-1.7B).
The closer the judge, the more it shares (Figure 3b). A student’s errors correlate 0.43 with its teacher, 0.39 with its teacher’s series partner, 0.36 with the other judges of its teacher’s group and 0.17 with the judges of the other group. The placebo’s student correlates about 0.26 with every judge of its judge’s group, which shares its taste for length (Section B.4). The part that belongs to the teacher alone, its own student against its series partner’s, is
+
+0.04
[0.01, 0.07] on SmolLM2-1.7B and
+
+0.07
on Llama-3.1-8B.
Better students borrow more. From 1.7B to 8B, the share of a student’s errors that its teacher also makes rises from 56% to 67%, 3.1 [1.3, 4.7] points more than for the students of human votes. Over the same step, the judge’s credit to its own students grows by 2.2 [1.2, 3.4] points (Section E.3). Measured against the largest correlation that their error rates allow, the teacher’s margin does not shrink as students grow (Section E.7).
4.3 Why a student keeps its teacher’s judgment
A placebo leaves no mark because a student learns what is predictable in its teacher’s labels, and a coin flip is not.
Lemma 2 (What a student inherits).
Let a teacher label an item with features
z
z
by
ℓ
∈
{
−
}
\ell\in\{-1,1\}
, and let
t
⁡
z
=
𝔼
⁡
[
ℓ
∣
z
]
t(z)=\mathbb{E}[\ell\mid z]
be its tendency. The student that predicts the teacher’s label best is
s
⁡
z
=
sign
⁡
t
⁡
z
s(z)=\operatorname{sign}t(z)
. Hence (i) noise is dropped: flipping each label independently with a probability below one half leaves the student unchanged; (ii) a tilt becomes a rule: a response that the teacher prefers with probability above one half at every item of a set is preferred by the student on all of it; (iii) two teachers whose tendencies agree in sign have the same student, however often their labels disagree.
A finite student approaches this limit without reaching it, and a tilt becomes a rule. The placebos of the open-weight judges prefer the longer response on 67–78% of pairs, by construction and for no other reason; their students on SmolLM2-1.7B prefer it on 86–91% (Section B.2). The base model is a second teacher. Two students that share neither labels nor base err as alike as two judges (0.34 against 0.33); a shared base raises their error correlation to 0.46, shared labels to 0.55, and both to 0.76 (Section B.3).
Alike teachers make alike students. Over the 66 pairs of judges, the share of test pairs on which their students prefer the same response follows the judges’ own share, with slope 0.97 [0.91, 1.02] on one base and 0.78 across bases (Section E.3). The base adds agreement of its own: the students of two judges agree on 74.7% of test pairs on one base and 69.4% across bases, against 70.7% for the judges.
4.4 In public: recipes, pools and prices
The more two recipes share, the more errors two models share. For RewardBench 2, AllenAI released per-prompt results of reward models trained with varied bases, preference data, learning rates, epochs and seeds (Malik et al., 2026). Two of them correlate 0.81 in their errors when only the seed differs, 0.64 for another learning rate or number of epochs, 0.49 for a base from another pretrained model, and 0.30 for a model of another developer (Table 14). Counted against the benchmark’s references, the 142 public reward models of 17 developers are worth 2.6 [2.4, 2.9] independent ones (Equation 5). Counted against human votes, the twelve judges of our experiment are worth 2.6, and at equal member accuracy, panels of five that mix the two groups beat panels of one group by 1.2 [1.0, 1.4] points. Because a pool’s shared errors are set by its members’ recipes, the same algebra prices a pool before it is built.
Proposition 2 (Pricing a pool).
Let member
j
j
of a pool
J
J
have margin
δ
j
\delta_{j}
(its score for the right answer minus that of a wrong one) with mean
μ
j
\mu_{j}
and standard deviation
σ
j
\sigma_{j}
, and let
R
R
be the correlation matrix of the margins. The margin of the equal-weight pool has signal-to-noise

D
J
=
∑
j
∈
J
μ
j
∑
j
l
∈
J
σ
j

σ
l

R
j

l
D_{J}=\frac{\sum_{j\in J}\mu_{j}}{\sqrt{\sum_{j,l\in J}\sigma_{j}\sigma_{l}R_{jl}}},

which for exchangeable members with correlation
ρ
\rho
is
D

n
eff
≤
D
/
ρ
D_{1}\sqrt{n_{\mathrm{eff}}}\leq D_{1}/\sqrt{\rho}
R
R
can be read off the members’ recipes, and
μ
j
σ
j
(\mu_{j},\sigma_{j})
off each member’s own leaderboard entry. With a third of the models held out, Equation 7 predicts the accuracy of 3,000 held-out ensembles of two to eight models within 1.2 points, against 1.4 for one shared correlation and 9.3 for independent errors (Section E.5).
5 Graders: whoever grades, wins
A grader is a reference with tilts of its own, and by Equation 3 it credits every model that shares them.
Thirteen graders, eleven champions. Now let every source of labels grade every group of students on SmolLM2-1.7B. The thirteen graders are the twelve judges and the human vote, and a grader scores a student by its agreement with the grader’s labels. They crown eleven different champions. Eleven of the thirteen, the human vote among them, rank their own students first (Figure 3c, Table 2). No judge ranks the students of human votes above fifth of thirteen, and the students of GPT-5.4 nano, last by the human vote, are first by GPT-5.4 nano’s own. Graders of one group order the groups alike, and graders of different groups order them nearly in reverse (rank correlation
−
0.78 [
−
−
0.71]). The other bases are alike (Section E.3).
The size of the crown is Corollary 1. With the human vote as the truth and a judge as the reference, the judge’s grade exceeds the human vote’s by
η
⁡

q
−
\eta(2q-1)
(Equation 3). The excess is largest for the judge’s own students, which side with it most: 10.8 points on SmolLM2-1.7B ([6.8, 14.8] across the twelve judges). It falls with distance from the judge, to 9.0 points for the students of its series partner, 7.7 for those of another judge of its group, and
−
0.7 for those of the other group. Judges are known to favour the students of related models (Li et al., 2025); the swap shows that every grader, people included, does.
The crown is public. Arena-Hard-Auto publishes the verdicts of LLM judges on chatbots’ answers to 500 hard prompts (Li et al., 2024). On the 19 chatbots that four judges all graded, a judge places the chatbots of its own maker 2.5 [1.7, 3.1] places higher than the other judges do, and other chatbots 0.4 lower. The difference,
+
+
2.9 [0.5, 5.9], holds with prompts and chatbots resampled. Llama-3-70B places Llama-2-70B 8.3 places higher (Section E.4).
The mean of all judges keeps the crown. Averaging cancels the judges’ independent errors and adds up the tilts of each group. The mean grade of all judges orders the groups at rank correlation 0.09 with the human vote’s order, against 0.19 for one judge (mean of three bases). On SmolLM2-1.7B it ranks the students of human votes seventh and crowns those of Qwen2.5-7B (Table 2).
Table 2: Whoever grades, wins. By grader: the ranks (of thirteen) of the students of human votes (people) and of GPT-5.4 nano on SmolLM2-1.7B, the champion, and the rank correlation
ρ
\rho
with the human vote’s order. Blind recusal uses only the judges’ verdicts.
Rank of the students of Grader people GPT-5.4 nano Champion
ρ
\rho
Human vote 1 13 its own GPT-5.4 nano 8 1 its own
−
0.03 Claude Sonnet 5.5 5 8 its own 0.52 Qwen2.5-7B 7 11 its own 0.00 Mean of all judges 7 12 Qwen2.5-7B’s 0.05 Blind recusal 1 6 people’s 0.64
Algorithm 1 Blind recusal
0:  the judges’ labels; the grade
G
g

k
G_{gk}
of model
k
k
by judge
g
g
1:  Split the judges into two groups by how often their labels agree.
2:  Assign model
k
k
to the group whose judges favour it most. Judge
g
g
’s favour is
G
g

k
G_{gk}
minus the other judges’ mean grade of
k
k
, less
g
g
’s mean favour.
3:  Recuse:
r
k
←

r_{k}\leftarrow
the mean grade of
k
k
from the judges of the other group.
4:  Mix:
ρ
←

\rho\leftarrow
the rank correlation of the two groups’ mean grades;
w
←
−
ρ
/
w\leftarrow(1-\rho)/2
5:  return
w

r
k
+
−
w

a
k
w\,r_{k}+(1-w)\,a_{k}
, with
a
k
a_{k}
the mean grade from all judges.
Blind recusal (Algorithm 1) grades each model only with the judges unrelated to it, and finds the relation in the judges’ own verdicts. No step uses a human label or knows who taught whom. The mix adapts to the judges: when the two groups rank the models alike, recusal reduces to the mean of all judges, and when they rank them in reverse, each model is graded by the other group alone. Formally,
w
w
is the share of the groups’ standardised variation on which they disagree. Recusal is right when the judges of a group credit every model outside it equally:
Proposition 3 (Recusal).
Let judge
g
g
grade model
k
k
by agreement with its labels, so that by Equation 3 the grade is
θ
k
+
η
g

q
g

k
−
\theta_{k}+\eta_{g}(2q_{gk}-1)
, with
θ
k
\theta_{k}
the model’s agreement with the truth. If every judge credits the models outside its own group equally (
q
g

k
=
q
¯
g
q_{gk}=\bar{q}_{g}
there), the mean grade from the judges outside a model’s group is
θ
k
\theta_{k}
plus a constant of that group, and orders the models by
θ
\theta
within each group; the mean grade from all judges orders them by
θ
\theta
only if the total credit
∑
g
η
g

q
g

k
−
\sum_{g}\eta_{g}(2q_{gk}-1)
is the same for every model.
The order across the two groups is right when the two constants are equal.
Recusal puts the students of human votes first. On the swap students, step 1 finds exactly the API and open-weight judges, and step 2 gives every group of students its teacher’s group (30 of 30). The two groups order the students nearly in reverse (
ρ
\rho
=
−
0.78, so
w
w
= 0.89). From the judges’ verdicts alone, blind recusal ranks the students of human votes first on every base (Table 2). Its order has rank correlation 0.69 [0.40, 0.78] with the human vote’s over the three bases, against 0.19 [0.15, 0.22] for one judge (Figure 1c). It holds with one judge in each group, at 0.54 or more, and with any judge left out, at 0.56 or more (Table 12).
On public judges and models, the procedure matches the mean of all judges, whether the groups agree (
ρ
\rho
= 0.91 on 21 Arena-Hard chatbots) or disagree without favouring relatives (
ρ
\rho
= 0.06 on 19 public reward models graded by our judges). It beats one judge by 0.07 [0.04, 0.10] and 0.31 [0.27, 0.37] (Table 13). Recusal works because a grader hides the errors it shares with a model (Equation 4), and a judge of the other group shares the fewest.
6 Related work
Correlated models and judges. Hundreds of LLMs have correlated errors, more so within a provider and among accurate models (Kim et al., 2025). Judges favour similar models (Goel et al., 2025), their own outputs (Panickssery et al., 2024; Wataoka et al., 2024) and the students of related models (Li et al., 2025), and panels of frontier judges count as two to four votes (Kohli, 2026; Hossain et al., 2026).
Imperfect references. Label errors dominate the remaining mistakes of the best models (Northcutt et al., 2021a; Vasudevan et al., 2022; Gema et al., 2025; Vendrow et al., 2025), and models flag them (Brodley & Friedl, 1999; Northcutt et al., 2021b; Nahum et al., 2025). Diagnostic testing corrects for an imperfect reference standard, which correlates tests that are independent given the truth (Gart & Buck, 1966; Rogan & Gladen, 1978; Vacek, 1985; Torrance-Rynard & Walter, 1997). Checking only the flagged cases biases the estimates (Begg & Greenes, 1983; Hadgu, 1996).
What students inherit. Reward models and judges learn from other models’ labels (Bai et al., 2022; Lee et al., 2024; Cui et al., 2023; Yuan et al., 2024; Zhu et al., 2023; Kim et al., 2024; Sharma et al., 2024). Students take on a teacher’s biases (Lukasik et al., 2022; Cloud et al., 2025) and learn through random label noise (Rolnick et al., 2017; Natarajan et al., 2013), and a much stronger student imitates its supervisor’s errors less (Burns et al., 2024). In reinforcement learning with an LLM judge, the judge’s belief about a kind of question passes to the policy, and its knowledge of single answers does not (Yue & Vance, 2026).
7 What follows
Figure 4: The better the models, the more of what they share is made by us. (a) Share of two models’ error covariance removed by correcting the experts’ keys. (b, c) The six judges with students on all four bases, ordered by their students’ accuracy (Table 17). Bars: 95% intervals over models and questions (a), test pairs (b, c).
When strong models agree against the key, check the key. Agreement among strong models of several labs is a cheap audit. On MMLU it flags 69 of 5,406 questions, and the key is wrong on every one that could be settled. Compare models on audited items.
Name the grader, and recuse the teacher. Every grader in our experiment, people included, ranks its own students at or near the top (Corollary 1). A leaderboard of reward models or judges is a statement about its grader: name it, and grade each model with the judges unrelated to it.
Count teachers, not models. Report a pool of judges or reward models with its effective number (Equation 5), and price it before building it (Proposition 2).
None of this fades as models improve (Figure 4). The fewer independent errors models make, the more of what they share is a tilt of the key, the teacher or the grader. When one family of models supplies both the training labels and the references, inherited errors are counted as correct answers, and the evaluation certifies what it was meant to catch.

Impact Statement
This paper shows that two common practices in evaluating AI systems, scoring models against fixed answer keys and validating models against the judges that taught them, credit the errors of the key and of the teacher to the models, that the key matters more as models improve, and that graders crown their own students. The results argue for auditing answer keys as models improve, for grading a model with judges unrelated to its teacher, and for naming the grader of every ranking. We release no new capable models; the reward models we train serve as measuring instruments. Human labels were collected on a crowdsourcing platform at $0.27 per task, and every worker whose work we accepted was paid at least the US federal minimum wage of $7.25 an hour for the time the platform recorded: where a worker’s pay fell short of it, we paid the difference as a bonus. Over the 384 accepted workers the median rate is $10.11 an hour. No personal data were retained beyond salted worker identifiers. The authors’ institutional review board raised no concerns about this crowd work. We see no specific negative societal consequence beyond those common to research on evaluation methodology.
AI Disclosure Statement
The authors directed this research, made its design decisions, and checked every result, proof, source and passage of the text. We used generative AI tools to assist with designing experiments, writing and running experiment and analysis code, searching the literature and the sources for the disputed MMLU keys, and drafting proofs, text, tables and figures. All AI-assisted outputs were reviewed and verified by the authors, who take full responsibility for the content of the paper.