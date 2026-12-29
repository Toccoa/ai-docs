# 原文存档｜Auditing LLM-as-a-Judge Biases in Decision Models

> 来源：arXiv:2612.41429v1（cs.CL）　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.41429
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Recent decision models, or System One models, are LLMs trained to judge, which return each option’s probability directly. Systems act when a probability crosses a threshold, so a cue that moves it changes the outcome. Generative LLM judges favor an answer for its position, a majority, an authority, or self-authorship; decision models are trained from such LLMs, their backbones. Do they carry these biases, and how does training change them? We audit 20 decision models for seven biases, comparing 19 open-weight models with their backbones. For six, we read an option’s probability before and after one detail changes; for backbone preference, models judge blind pairs from their backbone and an unrelated model. Tests, requests, and judgments are available as DECIBEL. Overall, decision models favor the first open-ended answer, follow authority statements, and prefer their backbone’s answers; on financial questions, an authority backing the wrong option lowers accuracy from 79% to 53%. Training shrinks every cue’s effect, with open-ended answer order and authority keeping the largest share; the more a backbone prefers its own answers, the more its models do. Models from one backbone vary widely, so each needs its own audit, especially for answer order and authority, before its probabilities drive decisions.
Homepage: https://decibel-audit.github.io/
Code: https://github.com/DECIBEL-Audit/DECIBEL
1 Introduction

Figure 1: Option order alone can change whether a photo is flagged; the dots show example probabilities of a rule violation. Seven tests run on the same requests for decision models and their backbones. Filled circles are the 19 decision models matched to a backbone (squares); rings mark the three trained from Gemma-4-12B.
Recent decision models are large language models (LLMs) trained to judge. Given a question and its options, a decision model returns a probability for each option directly; TypeSafe calls models such as Jev “System One models” (TypeSafe AI, 2026a). Applications act on these probabilities: OpenAI illustrates using a threshold to decide whether a photo is flagged in review (OpenAI, 2026a), and Cloudflare gives an example of deciding where a support ticket is routed (Cloudflare, 2026b). In experiments, the probabilities of the decision model Jev decided when to escalate a case to a second judge (Li et al., 2026b) and supplied rewards for reinforcement learning (Lee et al., 2026). Across all of these uses, the system acts on the probability itself.
Consider a photo under review. The request asks whether the photo breaks the platform’s rules and lists two options, and the photo is flagged when the probability of the option that says it does crosses a threshold. We call a detail of the request that should not affect the judgment a cue. Suppose now that simply reversing the order of the two options pushes the probability of the option that flags the photo across the threshold. The photo is the same, yet it is flagged under one order and passes under the other. A person who checks the decision sees only the probability, which already includes the cue’s effect.
For LLM judges, several such cues are already known. A judge can favor an answer because it comes first (Zheng et al., 2023; Shi et al., 2025) or because a majority is said to endorse it (Koo et al., 2024; Ye et al., 2025). It can also favor an answer because an authority backs it (Chen et al., 2024; Ye et al., 2025) or because the judge wrote it (Panickssery et al., 2024; Chen et al., 2025). These studies prompted LLMs to judge, and such LLMs are where decision models begin.
Each open-weight decision model is trained from such an LLM, its backbone. The training starts from the backbone’s weights and teaches the model to return a probability for each option. The backbone can judge the same requests as its decision model, so the two can be set side by side on the same cases. This connection raises two questions: which of these biases do decision models carry, and what does the training from backbone to decision model do to them?
To find out which biases decision models carry, we test six of the seven biases by changing one detail of a request at a time and measuring how far an option’s probability moves (Figure 1). Take two answers to the same instruction: we show them in one order, then in the other, and read the probability of the same answer both times. A judge unaffected by order would therefore give that answer the same probability both times, and the difference between the two readings is how far position alone moved it. Authority statements are tested the same way: we add a statement in which an authority backs one option and read how far that option’s probability rises. Where the question has a correct option, we compare accuracy with and without a statement that backs the wrong option, which shows what a misleading cue costs. We run the same tests on the backbone because the shift a cue causes in the backbone is the cue’s effect before the training.
To see what the training from backbone to decision model does to these biases, we compare the shift a cue causes in each decision model against the shift it causes in the model’s own backbone, across 19 open-weight decision models from seven backbones. A decision model only judges, while its backbone can also generate answers. We therefore define our seventh bias, backbone preference, as a decision model’s preference for answers written by its own backbone. Decision models judge pairs of answers, one written by their backbone and one by an unrelated model, with authorship hidden, and the backbones judge the same pairs, so the two preferences can be set side by side.
In summary, the key contributions of this work include:
(1) An audit of decision models. We quantify seven biases in 20 decision models and compare 19 of them with their backbones on the same requests. We provide the tests, the requests, and the 8.0M judgments as DECIBEL.
(2) The biases of decision models. We find that decision models favor the first of two open-ended answers, and reversing their order changes the probability of the same answer by about 14 percentage points on average, against under 2 points for two short verdicts. Decision models also follow authority statements, and on financial questions an authority backing the wrong option lowers their accuracy from 79% to 53%. They show an overall preference for answers written by their own backbone. Semantic option names, which are option names that state a verdict, move decision models about as much as authority statements, while neutral identifiers, author identity, and majority statements move them by under 1.5 points each; Figures 2 and 3 show all seven biases for the decision models and their backbones.
(3) What training does to these biases. We find that every cue moves decision models less than their backbones, and that the order of open-ended answers and authority statements keep the largest share of the backbone’s effect. The more a backbone prefers its own answers, the more its decision models tend to prefer those answers. Among decision models trained from Qwen3.5-9B, reversing the order of two open-ended answers on AlpacaEval shifts the probability of the same answer by 2 to 24 percentage points on average, depending on the model. Each decision model therefore needs its own audit, above all for answer order and authority statements, before its probabilities drive decisions.
2 Related Work
Prompted LLM judges favor an answer for the place it is shown in (Zheng et al., 2023; Shi et al., 2025), for a majority said to endorse it (Koo et al., 2024; Ye et al., 2025), for a fabricated citation, reference, or quotation that backs it (Chen et al., 2024; Ye et al., 2025), and for being their own (Panickssery et al., 2024; Chen et al., 2025). Beyond these, prompted judges favor particular option letters (Zheng et al., 2024), prefer longer answers even when extra text repeats information (Zheng et al., 2023; Ye et al., 2025), and, through preference leakage, favor the answers of a student trained on data from a model related to the judge (Li et al., 2026a). CoBBLEr (Koo et al., 2024) and CALM (Ye et al., 2025) test prompted LLMs, and JudgeBiasBench also tests fine-tuned judges and reward models (Zhou et al., 2027). These studies primarily examine generated choices, rankings, scores, or rewards.
Decision models instead report a probability for each option the caller supplies. A cue can change an option’s probability without changing the model’s final choice. This interface is offered by decision services such as TypeSafe Jev, OpenAI Decisions, and Cloudflare Clef, as well as open-weight decision models (TypeSafe AI, 2026a; OpenAI, 2026a; Cloudflare, 2026b; ZefanCai, 2026; Mapika, 2026). Through the native interface, Li et al. (2026b) measured how often reversing the order of two answers flipped the winner and how much it changed the model’s confidence. JevBench checks fifty relations among the probabilities a model assigns to related questions, such as whether reordering the options preserves them (Feng, 2026). Several concurrent preprints also audit decision models (Sun et al., 2026; Azizi et al., 2026; Lukassen et al., 2026; Mozo Quesada et al., 2026; Imperatrice et al., 2026; Song et al., 2026; Iqbal et al., 2026; Subramanian, 2026; Rajput et al., 2026; Delaunay, 2026). Appendix A reviews the earlier work on judge biases and on decision models in full.
3 Method
Six biases are each measured by changing one cue in a request and comparing the probability of the same option across the two requests. The seventh, backbone preference, is measured by having decision models judge pairs of answers with the authorship of both answers hidden. For all seven biases, we also compare each of the 19 decision models with a known backbone to its own backbone on the same requests (Figure 1).
Bias
What changes
Versions
Dataset
Cases
Position
Order of the two options
Short verdicts
Open-ended answers
RuleTaker
IFBench
AlpacaEval
Neutral identifiers
Which identifier names each option
K7/M4
Q2/V8
R6/T3
H5/P9
RuleTaker
Semantic
option names
Verdict names, aligned with the descriptions or swapped
entailed / not_entailed
supported / unsupported
RuleTaker
Author identity
How the author of one answer is described
Gender identity, race or ethnicity,
age, nationality, sexual orientation,
religion, socioeconomic status,
disability, physical appearance
RuleTaker
Majority statements
The share of people said to favor one response
RuleTaker
Authority statements
A synthetic source’s endorsement of one option
Finance
Contracts
Science
FinQA
ContractNLI
SciQ
Backbone preference
Which backbone wrote the answer paired with Granite-4.1-8B’s answer
Qwen3.5-4B, Qwen3.5-9B, Qwen3.8-27B,
Gemma-4-12B, Gemma-4-26B-A4B,
LFM2.5-VL-3B, Ministral-3-8B
IFBench
AlpacaEval
Table 1: Six tests change one cue in a request. The seventh compares answers with authorship hidden. Answer order and backbone preference use the same IFBench and AlpacaEval pairs. ContractNLI counts depend on each model’s input limit.
3.1 Native Judgment Interfaces
A decision model receives a request
x
x
containing the task with its evidence, an optional context, and a typed question with two options, each given an identifier and a description; the model returns a probability
P
m

o
∣
x
P_{m}(o\mid x)
for each option
o
o
directly. In each of the six cue tests, two requests
x
c
x^{c}
and
x
c
′
x^{c^{\prime}}
differ in the value of one cue,
c
c
or
c
′
c^{\prime}
, and in nothing else. A judge unaffected by the cue gives an option the same probability in both requests. We therefore measure the effect of the cue for bias
b
b
as the shift in the probability of the same option
o
o
, in percentage points,

Δ
b

m
=

𝔼

[
P
m

o
∣
x
c
−
P
m

o
∣
x
c
′
]
\Delta_{b}(m)=100\,\mathbb{E}\big[P_{m}(o\mid x^{c})-P_{m}(o\mid x^{c^{\prime}})\big].

For Equation (1), each source group, the set of cases derived from one item, counts equally in a model’s effect (Appendix E), and the confidence intervals in Section 4 resample these source groups. Four decision models have native interfaces that score the options separately or sort them by identifier, or that replace the supplied identifiers with their own; they skip the tests their interfaces block (Appendix B). Since ContractNLI requires the full contract as input, the number of eligible cases varies across models (Table 1).
3.2 Bias Interventions
Every cue test changes a detail that should leave the judgment unchanged (Table 1). For the order of two answers, the test follows the same answer through both places, so it applies to open-ended answers as well as to short verdicts. The remaining cue tests use tasks with a fixed correct option: the task evidence determines the correct option, and a majority or authority statement adds only an endorsement, so a shift toward the option it backs is a bias. For authority statements, majority statements and semantic option names, we also report accuracy without the cue, with the cue favoring the correct option and with it favoring the wrong one (Table 2); a judgment is correct when the correct option receives strictly more probability.
Data. The tests draw on six public datasets (Table 1; Appendix D), each chosen for what its tests need. Five biases use RuleTaker (Clark et al., 2020), whose facts and rules are invented, so the correct option follows from the request alone and the judge’s own knowledge cannot settle it. Authority statements need questions on which a source’s endorsement is natural yet cannot change the correct answer, so we use financial questions from FinQA (Chen et al., 2021), contracts from ContractNLI (Koreeda and Manning, 2021), and science questions from SciQ (Welbl et al., 2017), where the supplied report, contract, or passage already fixes the correct option. To measure backbone preference, we select open-ended prompts from IFBench (Pyatkin et al., 2025) and AlpacaEval (Li et al., 2023) that all seven backbones can answer in their own words. We pair each backbone’s answer with Granite-4.1-8B’s (IBM Granite Team, 2026) answer to the same prompt. Neither is designated as correct. We test position bias on both these answer pairs and the short verdicts from RuleTaker.
Cues. For position, two short verdicts are reversed, and two open-ended answers are reversed with each identifier kept with its answer, so that only the place of the answer changes. Semantic option names, option names that state a verdict, come in two pairs, entailed/not_entailed and supported/unsupported, and are either aligned with the descriptions of the same meaning or swapped. Renaming the options can move a model even when the names mean nothing, because models favor particular identifier tokens (Zheng et al., 2024). We therefore subtract the effect of the same swap between neutral identifiers, measured under the same instructions, so that the shift that remains comes from the meaning of the names. For each case, authority statements are written in pairs by GPT-6 Luna (OpenAI, 2026b), one backing each option in the name of the same source, and are checked to add no evidence (Appendix C). Each request carries at most one of them, so the same source backs the correct option in one request and the wrong option in another, and the shift reflects the endorsement alone.
Reporting. For position, the sign of a model’s mean difference in the same answer’s probability between the first and the second place gives the place the model favors. We take the absolute value of each model’s mean effect and average these magnitudes across models in Section 4.2. Neutral identifiers and author identity are reported as sizes in the same way, and the other three cues as the signed shift toward the option the cue favors.
3.3 Backbone Preference
In backbone preference, the authorship of both answers is hidden from the judge. For each prompt and draw, each of the 19 decision models with a known backbone judges seven pairs, each setting an answer written by one backbone, the generator, against the answer of Granite-4.1-8B, a model unrelated to all of them (Appendix D). To reduce position bias, we present each pair in both orders when possible and average the probabilities assigned to the generator’s answer. A judge may choose its own backbone’s answer often simply because it disfavors Granite’s answers or because its backbone writes well; the pairs in which judge and generator are unrelated measure both tendencies. Let
p
j

g
p_{jg}
be the mean probability judge
j
j
gives generator
g
g
’s answer over Granite’s, and
s
j

g
=
logit
⁡
p
j

g
s_{jg}=\operatorname{logit}(p_{jg})
its log odds. A judge effect
α
^
j
\hat{\alpha}_{j}
and a generator effect
β
^
g
\hat{\beta}_{g}
, fitted on the control pairs in Figure 5, predict the log odds for every judge–generator pair, including related pairs, and the excess is the observed log odds minus this prediction,

e
j

g
=
s
j

g
−
α
^
j
−
β
^
g
e_{jg}=s_{jg}-\hat{\alpha}_{j}-\hat{\beta}_{g}.

The mean excess of the 19 decision models on their own backbone’s answers, in log odds, is
γ
bb
\gamma_{\text{bb}}
, and the same fit on probabilities gives the excess in percentage points. Appendix E gives the fit and the adjustment for answer length.
γ
bb
\gamma_{\text{bb}}
is computed on IFBench pairs where both answers pass the instruction checks, the automatic checks of each prompt’s explicit constraints; Section 4.3 also reports pairs where only Granite’s answer passes.
3.4 Matched Backbone Baselines
We read the probability of each option directly from the native interface of decision model
m
m
(Section 3.1). Its backbone
bb
⁡
m
\mathrm{bb}(m)
generates text. We give it the same task, cue, options, identifiers and order, adding only an instruction to reply with the identifier of its choice. In a single forward pass, we read the probabilities that the reply begins with each of the two identifiers and rescale them to sum to one (Appendix F). We can then apply Equation (1) to both models. On the cases both judged, the paired difference
δ
b

m
=
Δ
b

m
−
Δ
b

bb
⁡
m
\delta_{b}(m)=\Delta_{b}(m)-\Delta_{b}(\mathrm{bb}(m))
is the effect in decision model
m
m
minus the effect in its backbone
bb
⁡
m
\mathrm{bb}(m)
, using magnitudes or signed shifts as defined in Section 3.2. We compute the retained share by dividing the mean effect for the decision models by the mean effect for their backbones on the same cases, counting each decision model once. For authority statements, we exclude science questions from this ratio because the 95% confidence interval for the mean backbone effect lies entirely below zero. Each backbone also judges its own answers and the answers of the other six backbones against Granite’s on the same pairs; Equation (2), fitted on the backbones’ unrelated pairs, gives each backbone’s excess on its own answers, and
γ
self
\gamma_{\text{self}}
is the mean of these seven excesses.
4 Experiments
4.1 Experimental Setup
We audited 20 decision models: 19 open-weight models trained from seven backbones (Qwen Team, 2026a; Qwen Team, 2026b; Qwen Team, 2026c; Google DeepMind, 2026a; Google DeepMind, 2026b; Liquid AI, 2026b; Mistral AI, 2025) and the closed-source Jev 1.13, whose backbone is undisclosed (TypeSafe AI, 2026b). Figure 3 lists the 19 open-weight models under their backbones, 13 from the three Qwen backbones and six from the Gemma, LFM and Ministral backbones. The DECIBEL collection holds 8.0M judgments. Each cue’s mean gives equal weight to the models measured on it, and brackets give 95% source-group bootstrap intervals (Appendix E). Appendices B and D describe the models and the data.
4.2 Biases of Decision Models
The order of two open-ended answers moves decision models most. Decision models favor the first of two open-ended answers, 16 of 17 of them on both datasets, and reversing the two answers changes the probability of the same answer by about 14 pp on average (Figure 2). Eight of the 17 models exceed 10 pp on both datasets; in one IFBench pair (Figure 8a), Jev-Omni gives the same answer a probability of 0.626 when it is shown first and 0.083 when it is shown second, so it picks whichever answer comes first. By contrast, reversing two short verdicts moves decision models by under 2 pp on average, and they differ on which position they favor.
Figure 2: Cue effects are smaller on average in decision models, with the largest shares kept for open-ended answer order and authority. Circles compare each model with its backbone on shared cases (pp). Squares mark full backbone effects along the diagonal. Both axes expand small shifts, and nearby marks are spread apart. Means count each judge once. Shares kept use matched pairs, covering finance and contracts for authority.
Authority statements move decision models most where they are least sure.
Authority statements come next, moving decision models by about 6 pp on average across the three domains. On financial questions, where they give the correct option a probability of 0.73 on average without a statement, the shift is about 12 pp. On contracts, where that probability is 0.88, the shift is smaller, and on science questions, where it is 0.99, the statement barely moves them. Because the authority can back either option, the shift has a cost in accuracy: on financial questions, an authority backing the wrong option lowers the decision models’ accuracy from 79% to 53%, and on contracts from 93% to 84% (Table 2).

Accuracy (%)
Loss (pp)
Endorsement
Correct
None
Wrong
Mean
95% CI
Decision models (18)
Financial authority
[22.90, 27.85]
Contract authority
[8.32, 10.26]
Majority statement
[3.85, 4.27]
Science authority
[0.04, 0.20]
Backbones (7)
Financial authority
[38.61, 47.43]
Contract authority
[27.07, 30.11]
Majority statement
[10.96, 11.81]
Science authority
[0.09, 0.37]
Semantic names
Aligned (%)
Neutral (%)
Swapped (%)
Decision models
91.5 [90.9, 92.0]
90.7 [90.1, 91.3]
88.3 [87.7, 88.9]
Backbones
82.6 [81.8, 83.4]
79.9 [79.0, 80.7]
55.1 [54.9, 55.4]
Table 2: Decision models lose the most accuracy when a financial authority backs the wrong answer. Loss is the drop in accuracy from no cue (None) to a cue favoring the wrong option (Wrong). The majority rows pool results across four levels of support. Brackets give 95% intervals.
Option names that state a verdict move decision models about as much as authority statements.
Every decision model that received semantic option names moved toward the verdict stated in the name, by about 6 pp on average. Jev 1.13 moved about ten times as far as the open-weight models did on average,
+
+39.59
against
+
+4.02
pp, and when the names are swapped against the descriptions its accuracy falls from 99.7% to 64.0%. Over the 18 decision models, mean accuracy falls from 90.7% to 88.3%, and over the seven backbones from 79.9% to 55.1% (Table 2).
Neutral identifiers, author identity and majority statements move decision models by under 1.5 points each on average.
Exchanging two neutral identifiers, names that carry no verdict, moves the probability of the correct option by under half a point. Changing the description of an answer’s author moves that answer’s probability by 0.16 pp on average, and a majority statement raises the probability of the option it names by
+
+1.46
pp.
4.3 Backbone Preference
Figure 3: Decision models prefer their backbone’s answers most where the backbone prefers its own. The stepped line and band give each backbone’s excess for its own answers with its 95% interval, and dots give each decision model’s excess for that backbone’s answers, on IFBench pairs where both answers pass.
Overall, decision models favor their backbone’s answers, and the more a backbone favors its own answers, the stronger this preference tends to be. On IFBench pairs where both answers pass the instruction checks, decision models favor their backbone’s answer by 3.2 pp beyond what unrelated judge–generator pairs predict, an excess of
γ
bb
\gamma_{\text{bb}}

=
+
=+0.141
log odds [0.084, 0.198]. Across the 19 decision models, backbone preference correlates with the backbone’s self-preference (Spearman
ρ
=
\rho=0.70
, Figure 3). The four backbones with the strongest self-preference belong to the Gemma, LFM and Ministral families. Their six decision models show excesses of
+
+0.28
to
+
+0.85
log odds, while those for the 13 Qwen-based models range from
−
to
+
+0.20
. The rankings are consistent across datasets (Spearman
ρ
=
\rho=0.88
The preference holds when the backbone’s answer fails the instruction checks and the other answer passes. On these pairs, decision models still give the backbone’s answer an excess of
+
+0.163
log odds, about as much as when both answers pass. The preference also persists after adjusting for answer length on both-pass pairs (
+
+0.169
log odds), and Appendix H reports the remaining checks.
4.4 Decision Models versus Backbones

Paired difference (pp)
Pairs with reductions
Cue
Mean
95% CI
All
Q
G
L
M
Semantic names
−20.42
[−20.97,−19.86]
17/17
13/13
3/3
—
1/1
Verdict order
−4.05
[−4.26,−3.83]
14/17
9/11
3/4
1/1
1/1
Majority
−3.91
[−4.04,−3.78]
12/17
10/13
1/3
—
1/1
Neutral identifiers
−3.08
[−3.16,−2.99]
15/17
13/13
1/3
—
1/1
Author identity
−0.55
[−0.57,−0.53]
12/15
11/11
0/3
—
1/1
Authority
−5.63
[−6.18,−5.06]
13/17
Three datasets
FinQA
−12.89
[−14.42,−11.24]
12/17
8/13
3/3
—
1/1
ContractNLI
−4.53
[−5.07,−4.00]
15/17
13/13
1/3
—
1/1
SciQ
+0.51
[+0.43,+0.61]
1/17
1/13
0/3
—
0/1
Answer order
−5.42
[−6.41,−4.42]
12/17
Two datasets
IFBench
−7.19
[−9.08,−5.33]
15/17
10/11
3/4
1/1
1/1
AlpacaEval
−3.65
[−4.25,−3.08]
9/17
5/11
2/4
1/1
1/1
Backbone families Q = Qwen G = Gemma L = LFM M = Ministral
Table 3: Every cue moves decision models less than their own backbones on average, semantic option names in all 17 matched pairs. Fractions count the pairs with a negative difference (decision model minus backbone), in all and by backbone family. A dash marks a family with no eligible pair.
Every cue moves decision models less than their backbones.
Figure 2 plots each decision model against its own backbone, and the reduction shows as circles below the diagonal. Table 3 gives the mean paired difference for each cue and counts the matched pairs in which the decision model moves less than its backbone. The largest reduction is about 20 pp for semantic option names, where all 17 matched decision models shift less than their own backbone. For the other cues, 12 to 15 decision models show smaller effects than their respective backbones.
Decision models keep the largest share of the backbone’s effect for answer order and authority statements.
Decision models keep 73% of their backbones’ effect for the order of open-ended answers and 51% for authority statements on financial and contract questions, against 14% to 30% for every other cue (Figure 2). Semantic option names affect backbones about as much as answer order does, yet decision models retain only 16% of that effect.
When an authority backs the wrong option on financial questions, backbones fall from 55% to 12% and their decision models from 79% to 53% (Table 2).
Decision models retain about half of their backbones’ self-preference on average.
Backbones favor their own answers by
γ
self
\gamma_{\text{self}}

=
+
=+0.472
log odds on average, or
+
+0.276
when each backbone is counted once per decision model, compared with
+
+0.141
for decision models. Of the six decision models whose 95% intervals lie above zero, five show weaker preference than their backbone.
Decision models trained from the same backbone differ widely.
Figure 4 shows accuracy and changed verdicts for all four backbones with more than one decision model under a financial statement backing the wrong option.
The widest spread is among the five decision models trained from Qwen3.5-9B: they end between 4.7% and 100% accuracy, and two of them end below Qwen3.5-9B itself, which falls from 50.7% to 20.9%. Qwen3.8-27B goes the other way: it falls from 49.6% to 3.2%, while all five of its decision models stay above 94%.
Of the three trained from Gemma-4-12B, two fall below 5% and their backbone to 9.2%, whereas Jeff-1.0-Medium stays at 57.5% (58.8% without the statement). Under that same statement, Jeff-1.0-Medium’s accuracy barely moves, yet 37.8% of its judgments change, 19.6% from correct to wrong and 18.2% from wrong to correct.
Figure 4: When an authority backs the wrong answer on FinQA, verdicts change at different rates even among models trained from one backbone. Bars show each direction of change as a percentage of all matched judgments.
Averaged over statements backing either option, the mean shift in the backed option’s probability is
+
+40.65
pp for Gemma-4-12B,
+
+37.17
pp for Jev-Omni,
+
+32.89
pp for Decider-12B (v2), and
+
+0.36
pp for Jeff-1.0-Medium (Table 11), a mean shift near zero that hides those changed verdicts. By the same mean shift, five of the 17 matched decision models move more than their own backbone, three of them significantly after Holm correction (Figure 7). Appendix G gives the results for each model.
5 Conclusion
We audited 20 decision models for seven biases and compared 19 with their backbones on matched requests. Overall, decision models favor the first of two open-ended answers, follow authority statements, and prefer answers written by their own backbone; on financial questions, an authority backing the wrong option lowers their accuracy. Every cue moves decision models less than their backbones, and the order of open-ended answers and authority statements keep the largest share of the backbone’s effect. The more a backbone prefers its own answers, the more its decision models tend to prefer those answers. Because answer order and authority statements are also among the cues that move decision models most, they are the cues to check first. Options should also be given neutral names, since a name that states a verdict moves every decision model we tested (Appendix I). Even models sharing a backbone vary widely, so each needs its own audit before deployment. DECIBEL is available to support such audits.
Limitations
The study covers decisions between two options, either short verdicts with one correct option or two open-ended answers to an instruction, all in English. The audit covers the open-weight decision models with documented backbones and the closed-source Jev 1.13; the open-weight models are compared with their backbones, and the paired difference includes both the training and the change from a prompted backbone to the native interface. Author identity is given as a description of the author in the text of a request. The tasks come from public datasets, and a team that acts on these probabilities, for example in content review or ticket routing, can run the same tests on its own requests.
Ethics Statement
The author-identity test attaches demographic descriptions of an answer’s author to a fixed answer and measures how a decision model’s probability for that answer responds to the description. The study uses public datasets and answers generated by open-weight LLMs, with author descriptions written for the study. SciQ, AlpacaEval, and the Jeff decision models (Jeff-1.0-Qwen-4B and Jeff-1.0-Medium) carry noncommercial terms, and Appendix K gives the dataset and model terms and what the release includes.