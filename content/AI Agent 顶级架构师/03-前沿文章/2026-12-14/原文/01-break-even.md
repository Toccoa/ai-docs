# 原文存档｜What Do Extra LLM Calls Buy? A Break-Even Analysis of Voting, Discussion, and Cascades

> 来源：arXiv 2612.13402　｜　日期：2026-12-08
> 原文链接：https://arxiv.org/abs/2612.13402
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Voting, multi-agent discussion, and cheap-first cascades trade API cost for accuracy in large language model (LLM)
applications. Prior comparisons count calls or tokens, or price errors only for model and cascade choice, yet a
deployment pays both for API calls and for fixing remaining errors. We price both in US dollars on financial
numerical question answering. Five LLMs answer 1,047 FinQA and 695 TAT-QA questions with single calls,
three-sample voting, and two-round discussion, and we test agreement-gated cascades frozen on FinQA dev.
Extra calls mainly help break ties: tie-fallback voting stays within about 1.0 point of its first
draw, and discussion fixes wrong majorities on at most 1.6% of questions. Among questions with at least
two valid wrong draws, 63.5–100% yield a majority for the same wrong answer.
On FinQA, all three prespecified cascades capped at 30% of baseline cost fail the
non-inferiority test with a 3-point margin under the primary and post-hoc scorers. Two pass a sensitivity check
based on FinQA’s execution metric. At $0.56 per error, one percentage point of accuracy is worth about five
times the API savings of each cascade. For GLM plurality and discussion, FinQA break-even gains
(0.14–0.65 points) are smaller than the estimated minimum detectable effects across both datasets (2.1–2.8 points).

### 1 Introduction

Figure 1: Left and middle: FinQA dev item HOLX/2007/page_129.pdf-2 asks what share of the Suros purchase price was goodwill
(reference: 202,000/267,100); GLM’s vote samples were 75.6%, 75.6%, and 81.6%, the last using the initial 248,100 price.
Right: exploratory cascade S2 for this item; on the main split, Qwen’s two samples agree on 785 items, 66 of them wrong.
Bottom: change in API spend and error-rework cost per 1,000 questions vs. GLM single (post-hoc L2, $0.56/error,
Section 6). The balance shows P1–P3. S2 has a zero-crossing net-value interval. The GLM voting and discussion estimates are sensitive to scoring and remain uncertain under the two-sided audit.

A common way to improve LLM accuracy is to ask more than once.
Self-consistency samples several answers and takes the majority (Wang et al., 2023; Li et al., 2024a);
multi-agent debate has instances critique each other’s answers over rounds (Du et al., 2024; Chen et al., 2024a).
Both multiply the bill. A cascade instead starts with a cheap model and escalates only when the cheap answer looks
unreliable (Chen et al., 2024c; Yue et al., 2024).
Equal-budget studies question whether debate beats voting (Smit et al., 2024; Zhang et al., 2025; Wang et al., 2024),
with budgets counted in samples or tokens. Economic evaluation on MATH prices errors in dollars and finds that a strong
single model often beats cascades once a mistake costs as little as $0.10, but it does not cover voting or discussion
(Zellinger and Thomson, 2025). Agreement is also a weak correctness signal: samples repeat the same wrong
answer within a model (Tan et al., 2025; Kim et al., 2026) and across models (Kim et al., 2025), and on FinQA
15–23% of answers on which eight resamples agree are wrong (Wang, 2026).

A deployment pays twice: for API calls and for fixing errors. We price both on financial numerical QA (FinQA, Chen et al. 2021; TAT-QA, Zhu et al. 2021), where
answers are numbers with a measurable rework cost. Five LLMs from five providers (input prices spanning 17×17×)
answer 1,047 FinQA test items once, via three-sample voting, or via two-round discussion (Figure 1);
we evaluate 160 agreement-gated cascades, select five on dev before the main test-set cascade analysis, and transfer the same protocol
and frozen rules to 695 TAT-QA arithmetic items.

Pricing both API spend and remaining errors reveals a shared-error ceiling paired with asymmetric economics.
Extra calls mainly break ties. Tie-fallback voting stays within 0.7 pt of the matched first draw on FinQA
(1.0 pt on TAT-QA); GLM’s voting gain comes from how ties and invalid draws are aggregated (strict 84.7%, tie fallback 89.8%, plurality 90.5%). Discussion flips wrong majorities on ≤1.6%≤ 1.6\% of items and gains mainly by resolving round-1 ties.
Error stakes break symmetry between spending less and spending more. On FinQA, all three prespecified
30%-cap cascades fail the −3-3-point non-inferiority test under both the prespecified and post-hoc scorers.
Under post-hoc scoring at our base rework stakes ($0.56/error), these cascades lose $11–$17 per 1,000 questions,
while a 50%-cap exploratory cascade saves only $0.81 in API spend per 1,000 questions (worth 0.14 accuracy points).
Under post-hoc scoring, plurality voting—which also recovers invalid or empty draws—and discussion on GLM gain
2.0–2.1 pt over standalone GLM, but a blind two-sided audit of 240 test items does not confirm these gains.
On TAT-QA, a 1-point cheap–strong gap lets the frozen cascades hold accuracy, though the three primary cascades exceed 30%
of GLM’s halved cost and the shared-error ceiling remains.

Our contributions are:
(1) A USD-denominated comparison of voting, discussion, and cascades under one protocol across five models on 1,047 FinQA
and 695 TAT-QA items, extending error-cost accounting (Zellinger and Thomson, 2025) from model and cascade choice to
peer consensus.
(2) A break-even analysis showing that one FinQA accuracy point equals nearly 7×× the API savings of the 50%-cap
cascade at base stakes, and that economic break-even margins for GLM plurality and discussion on FinQA (0.140.14–0.650.65 pt) are far smaller than benchmark minimum
detectable effects (MDEs, 2.12.1–2.82.8 pt), so the differences that decide deployment cost fall below what these test sets resolve.
(3) Evidence that repeated wrong answers (Kim et al., 2025; Tan et al., 2025) extend to free-form financial numbers
across providers, with reference-program replay attributing 323 of 836 testable errors to operand retrieval or to sign,
scale, and formula slips.

### 2 Related Work

#### Sampling and multi-agent collaboration.

Self-consistency takes majority votes over sampled paths (Wang et al., 2023; Li et al., 2024a);
Adaptive-Consistency and ESC stop on agreement (Aggarwal et al., 2023; Li et al., 2024b).
Chen et al. (2024b) model non-monotonic vote scaling via difficulty heterogeneity, and
Snell et al. (2025) map test-time compute versus scale limits without verifiers.
Multi-agent debate critiques peers over rounds (Du et al., 2024; Chen et al., 2024a), yet under equal budgets often
fails to beat self-consistency (Smit et al., 2024; Zhang et al., 2025; Wang et al., 2024), and intrinsic revision
rarely fixes reasoning errors (Huang et al., 2024).
We add logged USD costs (cached and uncached) and round-level transitions.

#### Consistent but wrong.

Self-consistent errors persist with scale and evade common detectors
(Tan et al., 2025); no rule that reads only the answer distribution can always separate right from wrong majorities
(Kim et al., 2026); and errors correlate across hundreds of models and providers (Kim et al., 2025).
Wang (2026) probes hidden states to flag such errors on FinQA and TAT-QA. We price this failure under voting, discussion, and cascades.

#### Model cascades and routing.

FrugalGPT learns cascade scores (Chen et al., 2024c); cascades also use token uncertainty, self-verification, or
agreement (Gupta et al., 2024; Aggarwal et al., 2024; Yue et al., 2024). RouteLLM and EquiRouter select models before
generation (Ong et al., 2025; Lai et al., 2026); Dekoninck et al. (2025) unify routing and cascading.
We extend dollar-denominated evaluation to voting and discussion (Kapoor et al., 2025; Zellinger and Thomson, 2025).

#### Financial numerical QA.

FinQA and TAT-QA pair tables with text for arithmetic QA (Chen et al., 2021; Zhu et al., 2021; Srivastava et al., 2024).
Prior work uses program-of-thought prompting and critic agents (Chen et al., 2023; Khatuya et al., 2025; Fatemi and Hu, 2024).
FinMAN cascades reasoning stages, MoCA-Agent verifies programs, and BudgetVerify allocates verification
(Liu et al., 2025; Abdallah et al., 2026; Jenq and Shen, 2026). We replay reference programs to trace operand errors.

### 3 Experimental Setup

#### 3.1 Data

FinQA dev (883 questions) is used to choose the baseline and cascade rules.
The FinQA test set has 1,147 questions.
We exclude 100 test items inspected during piloting before freezing. The remaining 1,047 form the main split.
For cross-dataset transfer, we evaluate all 699 arithmetic test questions of TAT-QA (MIT license), focusing on the 695
questions complete across all five models and three methods (App. P).

#### 3.2 Models

We use five models from five providers: qwen3.8-flash (Qwen), deepseek-flash (DeepSeek), glm-5.3 (GLM),
kimi-k3.1-pro (Kimi) and gpt-6.1-sol (GPT), ordered by input price; all calls were made in November 2026.
Each model runs at its minimum API reasoning setting, fixed across Single, Vote, and Discussion.
Qwen and DeepSeek disable thinking (temperature 0 single, 0.7 vote/discussion; 512-token cap), whereas GLM, Kimi
(4,096-token cap), and GPT (1,024-token cap) require low reasoning effort (provider-default/1.0 temperature). Truncated
answers count as empty (App. C, Table 8).

#### 3.3 Methods

All methods share one prompt and one JSON output format: the final number and an object of the operands the model
says it used (App. A).

• 
Single: one call.

• 
Vote: three independent calls; the answer is the strict majority after number normalization. On FinQA,

| y^vote={yif ​|{k≤3:yk≡y}|≥2,∅otherwise,{y}_{vote}={cases}y&if |\{k≤ 3:\ y_{k} y\}|≥ 2,\\
&otherwise,{cases} |
| (1) |
where ≡ means exact equality of normalized FinQA answers. TAT-QA groups normalized answers by agreement with the earliest cluster member using its numerical tolerance (App. P). Post-hoc voting variants handle ties and invalid draws separately (App. M).
If no two valid answers agree, the question has no answer (∅).

• 
Discussion: three agents answer independently; each then reads the three first-round answers and
operands, recomputes, and answers again.
Round 2 is aggregated by the same majority rule and falls back to round 1 whenever round 2 has no valid majority (Eq. (7), App. B).

#### 3.4 Scoring and Cost

L0 (0.5% relative tolerance, 0.01 near zero, percent/unit matching) is the sole prespecified
confirmatory scorer. We also report post-hoc L2 to account for FinQA gold errors and format
variation. L2 combines an independent two-annotator audit of 200 main-split items (183 where all five models agreed
against L0 and 17 other L0-wrong items with multi-model agreement, 196/200196/200 agreement, Cohen’s
κ=0.961=0.961) with a uniform rule for unrounded outputs, percent conversions, and unit scales.
L2 raises GLM single from 64.66% to 88.54% (+250 items: +175 from the audit, then +75 from the format rule);
Table 21 traces L0, L1 (audit only), and L2.

For question set QQ and method mm, Acc⁡(m)=|Q|−1​∑i∈QIm,iAcc(m)=|Q|^{-1}_{i Q}I_{m,i} and mean cost
c¯​(m)=|Q|−1​∑i∈Qcm,i{c}(m)=|Q|^{-1}_{i Q}c_{m,i} use API costs cm,ic_{m,i} computed from the logged tokens for calls in 𝒞m,iC_{m,i}
(App. B, Eq. (5)) in USD (6.6929 CNY/USD).

### 4 Cascade Design and Test

#### Rule family.

A cascade is a chain of two or three models (m1,…,mL)(m_{1},,m_{L}) in increasing order of input price.
Every level except the last answers several times and checks one signal sℓ∈{0,1}s_{ℓ}\{0,1\}; if sℓ=1s_{ℓ}=1, its answer
is kept, otherwise the question escalates.
Let y1,y2,y3y_{1},y_{2},y_{3} be the three independent vote samples at that level and OkO_{k} the kk-th reported numeric operand multiset:

| sA​2=𝟏[y1≡y2],sA​3=𝟏[all pairs agree],sM​3=𝟏[∃k≠l:yk≡yl],sO​3=sA​3𝟏[O1=O2=O3],{gathered}s_{A2}=1[y_{1} y_{2}],s_{A3}=1[all pairs agree],\\
s_{M3}=1[ k l:y_{k} y_{l}],\\
s_{O3}=s_{A3}1[O_{1}=O_{2}=O_{3}],{gathered} |
| (2) |
M3 keeps the majority answer. An invalid answer among the two draws for A2 or three draws for A3, M3, and O3 forces escalation.
The last level gives a single answer or a vote (2020 chains ×× 44 signals ×× 22 final methods =160=160 rules).
For each question, the cascade stops at ℓ∗=min⁡{ℓ:sℓ=1}ℓ^{*}=\{ℓ:\ s_{ℓ}=1\} (or LL if none passes), outputs
y^=y^mℓ∗{y}={y}_{m_{ℓ^{*} } }, and incurs cost ccasc=∑ℓ≤ℓ∗cmℓc_{casc}=_{ℓ≤ℓ^{*} }c_{m_{ℓ} }.
Because every level reuses logged calls, all rules are evaluated offline.

#### Baseline and rule selection.

Discussion was not run on dev (Table 14), so dev selection covers single and vote methods only.
The baseline B∗B^{*} is the most accurate fixed method on dev, GLM single (566/883, 64.10%).
For the primary test, we keep agreement-gated rules with dev cost ≤30%≤ 30\% of B∗B^{*} (9 of 160) and pick the top
three in accuracy (P1–P3). Two secondary tests pick one rule each on dev: S1 is the most accurate rule cheaper than
Kimi single (tested for accuracy superiority over B∗B^{*}), and exploratory S2 is the most accurate under 50% of B∗B^{*}’s cost (tested for
non-inferiority, App. F). These secondary tests form a separate family.

#### Test.

We test non-inferiority H0:Acc⁡(r)−Acc⁡(B∗)≤−δH_{0}:\ Acc(r)-Acc(B^{*})≤- with δ=3=3 pt (Wellek, 2010)
and cost cap c¯​(r)≤κ​c¯​(B∗){c}(r)≤{c}(B^{*}) (κ=0.3=0.3 for P1–P3, κ=0.5=0.5 for exploratory S2; for S1, δ=0=0 and cap is
Kimi single; App. B, Eq. (6)).
We use a one-sided paired bootstrap with 20,000 resamples (Efron and Tibshirani, 1993) and within-family Holm
adjustment at α=0.05=0.05 (Holm, 1979); a rule passes when it meets both the accuracy criterion and the point-estimate cost cap.
The rules and B∗B^{*} are frozen on dev before the main test-set cascade analysis (Apps. E–F).

### 5 Results

Figure 2: Cost and accuracy on the 1,047-question main split under post-hoc L2.
(a) Each dot is a model’s single answer; lines go to three-sample plurality voting (dashed, triangle) and
Eq. (7) two-round discussion (solid, square). The dotted line marks GLM single (88.5%). The blue diamond is
exploratory cascade S2 at 41% of GLM single’s cost; the oracle (95.8%) is above the axis.
(b) L2 accuracy difference of each cascade rule from GLM single with paired-bootstrap 95% intervals. The right column
gives each rule’s cost relative to GLM single and its cost cap; all rules meet their cap under cached billing. Primary rules P1–P3
fail the −3-3-point non-inferiority test; exploratory S2 passes under both L0 and L2. †S1 is tested for superiority and
fails. Pass/fail decisions use one-sided Holm-adjusted pp-values (Table 4).

Model
Method
Correct
Acc. (%)
Tie fb.†
Plu.‡
Cost
××single
Qwen
Single
890
85.00
–
–
0.15
1.00××
Vote
850
81.18
84.53
85.00
0.30
2.00××
Discussion
914
87.30
–
–
0.63
4.19××
DeepSeek
Single
870
83.09
–
–
0.10
1.00××
Vote
836
79.85
81.95
82.43
0.17
1.77××
Discussion
882
84.24
–
–
0.37
3.80××
GLM
Single
927
88.54
–
–
1.37
1.00××
Vote
887
84.72
89.78
90.54
2.14
1.56××
Discussion
949
90.64
–
–
5.00
3.66××
Kimi
Single
929
88.73
–
–
3.76
1.00××
Vote
918
87.68
87.77
88.25
6.29
1.67××
Discussion
934
89.21
–
–
11.69
3.10××
GPT
Single
931
88.92
–
–
1.92
1.00××
Vote
930
88.83
88.83
89.11
5.44
2.83××
Discussion
928
88.63
–
–
9.65
5.02××

Table 1: Fixed methods on the 1,047-question main split under post-hoc L2. Cost is mean per question in 10−310^{-3} USD at official list prices (6.6929 CNY/USD; total USD/CNY spend in Table 12); the last column is cost relative to the same model’s single answer. Bold row: the most accurate fixed method on dev (GLM single), used as baseline B∗. Discussion uses Eq. (7) round-1 fallback on any non-majority round 2. †Tie fb.: three-way tie returns agent 1. ‡Plu.: earliest valid leader even with <3<3 valid draws. Per-question oracle (cheapest correct fixed method for each question): 1,003/1,047 (95.80%).

#### 5.1 Spending More Buys Repetition

#### Strict voting penalizes abstention; plurality recovers invalid/split draws.

With three-way ties broken by the first draw (tie fallback), voting shifts accuracy by only −0.10-0.10 to +0.67+0.67
points over the matched first sample across all five models (App. M,
Table 24). Strict majority abstains on ties and trails single answers by 0.10–3.82 points at
1.56–2.83×× cost (Table 1). Plurality—returning the earliest valid leader even with <3<3
valid draws—recovers invalid/split items (GLM: 84.72% strict → 89.78% tie-fb → 90.54% plurality, +2.01+2.01 pt
over single and +1.43+1.43 pt over first draw at 1.56×× cost); 5-model plurality reaches 90.93% (952/1,047, +2.39+2.39 pt
at 5.34×5.34× cost, $7.30 vs. $1.37 ×10−3× 10^{-3}/q).

#### Discussion adds at most 2.3 points for 3–5×× cost.

Discussion shifts accuracy by −0.29-0.29 to +2.29+2.29 pt (Qwen 87.30%, DeepSeek
84.24%, GLM 90.64%, Kimi 89.21%, GPT 88.63%) at 3.10–5.02×× cost (Table 1,
Figure 2a); GLM discussion adds 2.10 pt at 3.66×× cost, barely exceeding GLM plurality.

#### Model choice dominates method choice.

Kimi single costs 38×38× DeepSeek single ($3.76 vs. $0.10 ×10−3× 10^{-3}/q) for +5.64+5.64 pt (88.73% vs. 83.09%);
GLM single (88.54%) is within 0.4 pt of Kimi (88.73%) and GPT (88.92%) at 36% and 71% of their respective costs. Single answers span 5.83 pt,
leaving 7.26 pt of oracle headroom (95.80%, 1,003/1,047) above GLM single.

#### 5.2 Discussion Settles Ties, Not Errors

→arrow correct
correct →arrow
Model
nn
W
∅
W
∅
∅→
Net
Qwen
1,047
17
46
0
1
36
+62
DeepSeek
1,047
15
34
2
0
30
+47
GLM
1,047
12
64
2
4
8
+70
Kimi
1,047
2
8
0
1
7
+9
GPT
1,046
2
1
2
0
2
+1

Table 2: Round-1 to round-2 changes in discussion (FinQA main split, post-hoc L2). Each round is aggregated by majority on its own; W = wrong answer, ∅ = no valid majority. Net = round-2 correct minus round-1 correct (before Eq. (7) fallback retains the C→∅arrow items). GPT has one question with a missing second round. Full 3×33× 3 transitions are in Table 19 (App. I).

Table 2 aggregates each round independently. Wrong-to-correct flips are rare: 17, 15, 12, 2, and 2 of
1,047 items (≤1.6%≤ 1.6\%). Gains come from resolving round-1 no-majority items (46 Qwen, 34 DeepSeek, 64 GLM), while round
2 also turns empty items wrong (36 Qwen, 30 DeepSeek) and breaks 1–6 correct majorities; round-1 fallback
retains C→∅arrow items (App. I). Reading peers breaks ties, not
wrong consensus (Huang et al., 2024).

#### 5.3 Self-Agreement Flags Likely Errors

Model
A2
A3
M3
O3
Qwen
+25.8 (75)
[19.9, 32.0]
+23.5 (66)
[18.5, 28.8]
+43.7 (90)
[34.0, 53.0]
+23.8 (62)
[19.0, 28.7]
DeepSeek
+24.3 (74)
[18.3, 30.5]
+18.9 (65)
[13.8, 24.2]
+55.8 (91)
[45.5, 64.6]
+18.1 (60)
[13.3, 23.0]
GLM
+7.1 (70)
[2.7, 11.9]
+8.6 (57)
[4.6, 12.8]
+15.5 (91)
[7.6, 25.1]
+9.7 (52)
[5.9, 13.7]
Kimi
+25.9 (86)
[18.5, 34.0]
+22.3 (82)
[15.9, 29.3]
+70.9 (96)
[55.7, 80.7]
+16.9 (73)
[11.9, 22.4]
GPT
+49.8 (94)
[37.4, 61.2]
+46.3 (93)
[34.7, 57.4]
+78.8 (97)
[63.1, 86.5]
+33.2 (89)
[24.4, 42.6]

Table 3: Consistency signals on the FinQA main split (post-hoc L2). Each cell: accuracy of an independent single answer when the signal passes minus when it fails (points), and in parentheses the share of questions where it passes (%). Brackets: 95% Newcombe score interval for the difference; every lower bound is above zero. Signals are computed from the model’s own vote samples.

Table 3 compares independent single-answer accuracy when each consistency signal passes versus fails.
All 20 model–signal pairs separate right from wrong under L2 (every Newcombe 95% lower bound >0>0),
with gaps from +7.1+7.1 pt (GLM A2) to +78.8+78.8 pt (GPT M3). However, M3 passes on 89.8–96.9% of items, leaving small
failing sets (32–107 items) and low escalation rates; A2 and O3 escalate more often.

#### 5.4 Spending Less Rarely Holds Accuracy

Rule
Chain
Signal
Acc. (%)
Δ vs. B∗ (pt) [95% CI]
Holm pp
Cost (% of B∗) [95% CI]
Cap
Esc. (%)
Pass
L0 (prespecified scorer)
P1
DeepSeek →arrow GLM
M3
62.85
−-1.81 [−-3.72, +0.10]
0.335
22.3 [20.4, 24.2]
30
8.9
–
P2
Qwen →arrow DeepSeek
M3
62.08
−-2.58 [−-4.58, −-0.57]
0.679
22.7 [22.1, 23.2]
30
10.2
–
P3
Qwen →arrow DeepSeek (vote)
M3
61.32
−-3.34 [−-5.44, −-1.24]
0.679
23.2 [22.6, 23.8]
30
10.2
–
S1†
GLM →arrow Kimi
M3
64.57
−-0.10 [−-1.72, +1.53]
0.563
185.0 [178.3, 191.8]
275
9.4
–
S2 (expl.)
Qwen →arrow GLM
A2
63.51
−-1.15 [−-2.67, +0.38]
0.017
40.9 [38.1, 43.8]
50
25.0
✓
Post-hoc L2
P1
DeepSeek →arrow GLM
M3
85.29
−-3.25 [−-5.16, −-1.34]
1.000
22.3 [20.4, 24.2]
30
8.9
–
P2
Qwen →arrow DeepSeek
M3
86.34
−-2.20 [−-4.11, −-0.29]
0.604
22.7 [22.1, 23.2]
30
10.2
–
P3
Qwen →arrow DeepSeek (vote)
M3
85.48
−-3.06 [−-5.06, −-1.05]
1.000
23.2 [22.6, 23.8]
30
10.2
–
S1†
GLM →arrow Kimi
M3
89.88
+1.34 [−-0.19, +2.87]
0.050
185.0 [178.3, 191.8]
275
9.4
–
S2 (expl.)
Qwen →arrow GLM
A2
88.35
−-0.19 [−-1.53, +1.15]
<<0.001
40.9 [38.1, 43.8]
50
25.0
✓

Table 4: Cascade analysis on the 1,047-question main split under prespecified L0 (top) and post-hoc L2 (bottom, same rules). B∗ = GLM single (64.66% under L0, 88.54% under L2; $1.37×10−3× 10^{-3} / 9.15×10−3× 10^{-3} CNY per question). Final stage is single unless marked (vote). Primary rules P1–P3 test −3-3-point non-inferiority under a 30% cost cap; secondary rules form a separate family: †S1 tests superiority under the cost of Kimi single, exploratory S2 tests non-inferiority under a 50% cap. Intervals: paired bootstrap, 20,000 resamples; pp: one-sided, Holm-adjusted within each family (1.0001.000 reflects Holm truncation at 1). Esc. = share of questions escalated to the second model.

#### Pre-registered 30%-cap cascades fail; exploratory S2 holds at 41% cost.

Table 4 and Figure 2b compare the five selected rules with B∗B^{*}
(GLM single: 64.66% under L0, 88.54% under L2). Under cached billing, P1–P3 meet the 30% cap (22–23%) yet fail the 3-point non-inferiority test under both scorers: −3.34-3.34 to −1.81-1.81 pt under L0 (Holm p≥0.335p≥ 0.335) and −3.25-3.25 to −2.20-2.20 pt
under L2 (p≥0.604p≥ 0.604). P1 (DeepSeek→GLM, M3) drops 3.25 pt ([−5.16,−1.34][-5.16,-1.34]) under L2 because M3
accepts ∼91% of cheap answers. Exploratory S2 (Qwen→GLM, A2) escalates 25.0% at 40.9% cost
and passes (−1.15-1.15 pt under L0, p=0.017p=0.017; −0.19-0.19 pt under L2, p<0.001p<0.001). S1 fails the L2 superiority test (+1.34+1.34 pt, p=0.0502p=0.0502).
Under FinQA’s official execution-result comparison, P1 fails again while P2 and P3 pass (Table 23).

#### Accuracy-ordered cascades and feature routing.

Excluding inverted Qwen→DeepSeek chains via L2-accuracy dev ordering (App. H,
Table 15A) leaves P1 best ≤30%≤ 30\% cost, trails GLM single up to 70% dev cap (−0.38-0.38 to
−0.67-0.67 pt), and yields strictly positive net-value CIs only above 100% GLM cost.
A 1-call logistic router learns to escalate from a single cheap answer using question, table, and Qwen
operand-grounding features from FinQA dev. At 30.0% cost, it escalates 17.9% of items and reaches 88.92% (+0.38+0.38 pt,
[−1.24,+1.91][-1.24,+1.91]), beating 3-call M3 cascades by 2.6–3.6 pt with zero-crossing net value
(+$3.1+\$3.1 per 1,000 questions, [−$6.0,+$11.7][-\$6.0,+\$11.7], Table 15B).

#### 5.5 Why Agreement Misses Errors

#### Error correlation and wrong-answer concentration.

Letting em,i=1−Im,ie_{m,i}=1-I_{m,i}, cross-model single-answer error correlation under L2 is ϕ=0.45=0.45–0.570.57 across
non-Kimi/GPT pairs and ϕ=0.75=0.75 between Kimi and GPT (91 jointly wrong items; Table 20), vs. 0.710.71–0.900.90
under L0. Within-model vote correlation is higher still (ϕwithin=0.640_{within}=0.640–0.9420.942 under L2).
Rather than scattering across unrelated numbers, wrong draws concentrate on identical errors (App. B,
Table 7): on FinQA items with ≥2≥ 2 valid wrong vote draws, models form a wrong majority
on 63.5% (Qwen) to 98.9% (GPT) of items (76.2–100.0% on TAT-QA), and across model pairs, 27.6–69.7% of valid joint
single errors (52.4–82.9% on TAT-QA) output the exact same wrong number.

#### Operand-replay evidence.

On FinQA main, 1,798 single answers remain wrong after rounding-aware replay (861 fail reference/context checks; 101 lack a
usable number). Replaying reference programs with reported operands reproduces 323/836 testable errors (38.6%, or 18.0% of
all 1,798 errors), partitioned into 106 other single substitutions, 28 adjacent table cells, 59 two-operand replacements, 60 sign/direction errors, 57 scale/unit errors, and 13 other formula changes (Figure 3; App. J). Across model pairs, 16–23 jointly wrong pairs match single substitutions,
and in 15–22 both replace the same slot with the same wrong value (Figure 1, App. J).

Figure 3: Replay evidence for 1,798 residual single-answer errors across five models (main split; percentages use all 1,798 errors). The 323 reproduced errors fall into operand retrieval (blue) and sign, scale, or formula errors (teal). The unattributed group includes untestable errors and testable errors the replay did not reproduce.

#### 5.6 CoT, Reasoning Mode and Heterogeneous Discussion

On a frozen 300-question subset (App. O, Table 28, Figure 8),
zero-shot CoT raises single-answer cost 1.57–1.84××. Single-answer accuracy changes by +2.00+2.00 pt for Qwen
and DeepSeek, −1.33-1.33 pt for GPT, and −5.00-5.00 pt for GLM (mostly output-format failures, App. O).
Native Thinking raises single-answer cost 1.4–4.9×× (+0.33+0.33 to +3.67+3.67 pt, adjusted p≥0.64p≥ 0.64).
Heterogeneous Thinking discussion reaches 87.33% versus 88.00% for GPT single, with zero W→arrowC flips. CoT also raises the point estimates of cross-model error correlation (App. O), so longer reasoning does not diversify errors.

#### 5.7 Transfer to TAT-QA

| (a) Fixed methods |
| Model |
| Single |
| Tie fb. |
| Plu. |
| Disc. |
| Cost (10−310^{-3} USD) |
| Qwen |
| 87.34 |
| 87.63 |
| 87.77 |
| 89.64 |
| 0.09 |
| DeepSeek |
| 86.62 |
| 86.62 |
| 86.91 |
| 86.62 |
| 0.09 |
| GLM |
| 88.35 |
| 88.49 |
| 90.36 |
| 91.22 |
| 0.63 |
| Kimi |
| 90.36 |
| 91.37 |
| 92.09 |
| 91.08 |
| 2.43 |
| GPT |
| 89.93 |
| 90.22 |
| 90.65 |
| 90.65 |
| 1.68 |
| (b) Frozen FinQA cascades |
| Cascade |
| Acc. (%) |
| Δ vs. B∗B^{*} |
| Cost (% B∗B^{*}) |
| Pass |
| P1 |
| 87.77 |
| −-0.58 |
| 34.0% |
| – |
| P2 |
| 89.06 |
| +0.72 |
| 43.9% |
| – |
| P3 |
| 88.78 |
| +0.43 |
| 44.6% |
| – |
| S1 |
| 90.65 |
| +2.30 |
| 272.3% |
| ✓ |
| S2 (expl.) |
| 89.35 |
| +1.01 |
| 47.8% |
| ✓ |
Table 5: TAT-QA transfer on the 695-question complete split (T2 scorer; oracle 667/695 = 95.97%). Top: accuracy (%) and single-answer cost in 10−310^{-3} USD. Bottom: frozen FinQA cascades against GLM single (B∗B^{*}); P1–P3 pass accuracy non-inferiority under T2 but fail the 30% cost cap, while S1 and exploratory S2 pass (full tables in App. P).

Applying the same collection protocol and frozen cascade rules to the 695 complete TAT-QA items, scored under T2, shows how a narrower weak–strong gap shifts cascades without
breaking the shared-error bottleneck (Table 5; oracle 95.97%).
Tie-fallback voting stays within −0.43-0.43 to +1.01+1.01 pt of the first draw (ϕwithin=0.627_{within}=0.627–0.9140.914), whereas
plurality reaches 90.36% (GLM), 92.09% (Kimi, +1.73+1.73 pt), and 91.94% (5-model). Discussion gains 0.00–+2.88+2.88 pt
(GLM 91.22%) while W→arrowC flips stay ≤1.6%≤ 1.6\% (1–11 items), resolving round-1 ties (GLM 26, Qwen 13).
Because Qwen single trails GLM single by only 1.01 pt on TAT-QA (vs. 3.54 pt on FinQA) while GLM’s cost halves
($0.63×10−3× 10^{-3}/q), P1–P3 pass T2 accuracy non-inferiority (−0.58,+0.72,+0.43-0.58,+0.72,+0.43 pt; p≤0.017p≤ 0.017) yet fail the
30% cost cap (34.0–44.6%); exploratory S2 passes at 47.8% cost (+1.01+1.01 pt, p<0.001p<0.001) and S1 passes T2 superiority (+2.30+2.30 pt,
p=0.006p=0.006, 272.3% of GLM single cost against a Kimi single cap of 386%; fails T0). Cross-model ϕ stays 0.50–0.68, and replay attributes 205/399 (51.4%) single
errors, led by 126/205 (61.5%) sign/direction errors (Table 30).

### 6 What an Error Costs

Method
Δ.
Δ
Break-even hh
Δ [95% CI]
(pt)
(10−310^{-3} USD)
(USD/error)
kerr=1k_{err}=1
kerr=5k_{err}=5
kerr=20k_{err}=20
GLM single
+0.00
+0.00
ref.
0
(ref.)
0
(ref.)
0
(ref.)
GLM tie fallback
+1.24
+0.77
>0.062>0.062
+4.2
[−-2.3, +10.7]
+6.2
[−-2.9, +15.3]
+13.7
[−-5.2, +32.5]
GLM plurality
+2.01
+0.77
>0.038>0.038
+7.3
[+1.1, +13.4]
+10.5
[+1.9, +19.1]
+22.6
[+4.8, +40.3]
GLM discussion
+2.10
+3.64
>0.17>0.17
+4.8
[−-1.0, +10.6]
+8.2
[+0.1, +16.3]
+20.8
[+4.1, +37.5]
5-model plurality
+2.39
+5.94
>0.25>0.25
+3.6
[−-2.5, +9.8]
+7.5
[−-1.1, +16.0]
+21.8
[+4.1, +39.6]
P1 cascade
−-3.25
−-1.06
<0.033<0.033
−-12.0
[−-19.6, −-4.3]
−-17.2
[−-27.9, −-6.4]
−-36.7
[−-58.9, −-14.5]
P2 cascade
−-2.20
−-1.06
<0.048<0.048
−-7.8
[−-15.4, −-0.1]
−-11.3
[−-22.0, −-0.6]
−-24.5
[−-46.7, −-2.3]
P3 cascade
−-3.06
−-1.05
<0.034<0.034
−-11.2
[−-19.2, −-3.5]
−-16.1
[−-27.4, −-5.4]
−-34.5
[−-57.8, −-12.3]
Exploratory S2
−-0.19
−-0.81
<0.42<0.42
+0.0
[−-5.3, +5.4]
−-0.3
[−-7.8, +7.2]
−-1.4
[−-17.0, +14.1]

Table 6: Net value relative to GLM single on the main split (10−310^{-3} USD/q; h=V⁡(0.9+0.1​kerr)h=V(0.9+0.1k_{err}), V=$0.40V=\$0.40). GLM discussion uses Eq. (7); tie fallbacks and pluralities are post hoc. Break-even hh: beats GLM single only if errors cost <</>> this threshold. Bold entries mark base-scenario (kerr=5k_{err}=5) intervals strictly above zero. Results use post-hoc L2. All 32 methods: Table 27.

Let VV be manual answering cost per question, dd the share of AI errors caught by review, and kerrk_{err} the
uncaught-error loss in multiples of VV. Then h⁡(d)=V⁡[d+(1−d)​kerr]h(d)=V[d+(1-d)k_{err}]. Under equal review cost and detection rates, and excluding false-rejection costs (App. N),
Δ​NVi=h⁡(d)​(IA​i−IB​i)−(cA​i−cB​i)_{i}=h(d)(I_{Ai}-I_{Bi})-(c_{Ai}-c_{Bi}), yielding the break-even cost per error

| h∗=c¯​(A)−c¯​(B)Acc⁡(A)−Acc⁡(B).h^{*}={ {c}(A)-{c}(B)}{Acc(A)-Acc(B)}. |
| (3) |
Seven students solved FinQA dev items in a median 1.13 min (V=$0.40V=\$0.40 at $21.30/h, App. K).
The base scenario (d=0.9d=0.9, kerr=5k_{err}=5) gives h=$0.56h=\$0.56. The pooled detection rate in a small source-review
study (10/13 errors, 76.9%, 95% CI [49.7,91.8]%[49.7,91.8]\%) gives h=$0.77h=\$0.77 at the same kerrk_{err}
(App. N).

Figure 4: Net value vs. GLM single across error cost hh (L2 main split; 95% CIs for GLM plurality and P1).
Band spans $0.56 and $0.77 stakes; markers: base values; legend: h∗h^{*}.

#### One accuracy point dwarfs cascade savings.

At d=0.9d=0.9, one accuracy point is worth $5.62 per 1,000 questions. Under L2, P1–P3 save about $1.06 in API
spend per 1,000 questions but drop 2.20–3.25 pt, losing $11.3–$17.2 in net value (95% CIs below zero).
Exploratory S2 saves $0.81 in API spend per 1,000 questions, yielding net value −$0.26-\$0.26 ([−$7.8,+$7.2][-\$7.8,+\$7.2], h∗=$0.42h^{*}=\$0.42).
TAT-QA P2, P3, and exploratory S2 also have net-value intervals spanning zero
(Figure 4, Tables 6, 27, 37).

#### Small break-even gains are hard to detect.

At h=$0.56h=\$0.56, GLM plurality and discussion break even at 0.140.14 and 0.650.65 pt on FinQA. Following Card et al. (2020),
we estimate the minimum detectable accuracy effect (MDE) at 80% power and two-sided α=0.05=0.05 from
paired item outcomes. For Di=IA​i−IB​iD_{i}=I_{Ai}-I_{Bi} and disagreement rate q^=Di2¯{q}={D_{i}^{2} },

| MDE80≈2.80​q^−D¯2n−1.MDE_{80} 2.80{ { {q}-{D}^{2} }{n-1} }. |
| (4) |
Against GLM single, plurality and discussion disagree on 65 and 62 of 1,047 FinQA items (MDEs 2.15 and
2.10 pt), and 44 and 48 of 695 TAT-QA items (2.67 and 2.78 pt). For all 31 FinQA methods, the MDE exceeds the break-even margin by 1.4–27××
(Figure 5). Powering a FinQA comparison for GLM plurality’s 0.14-pt margin would take roughly
240 times as many items.

Figure 5: Break-even accuracy margin vs. 80%-power MDE for 31 FinQA methods vs. GLM single (L2 main split,
log axes). Teal methods cost more (must gain ≥≥ margin); amber methods cost less (may lose ≤≤
margin). All 31 lie in the shaded MDE>marginMDE>margin region.

GLM plurality’s +2.01+2.01 pt and discussion’s +2.10+2.10 pt
(Table 6) are near these detection limits, and a blind two-sided audit of 240 main-split items leaves both gains uncertain. For the 852-item sampling frame, their gains over GLM single are +0.79+0.79 pt ([−2.5,+4.0][-2.5,+4.0]) and +2.32+2.32 pt
([−0.8,+5.6][-0.8,+5.6]), with net-value intervals spanning zero (App. L).
Under T2, TAT-QA has positive net-value intervals for GLM discussion, Kimi tie-fallback and plurality, five-model plurality,
and S1 (Table 37).

### 7 Discussion and Conclusion

In our financial numerical QA experiments, extra calls primarily resolve ties and recover invalid outputs.
Models repeat the same wrong values and operands (Figure 1), so shared mistakes can persist through
voting and discussion and pass agreement gates. On FinQA, primary cascades lose net value at base
error cost while model choice moves accuracy 5.8 pt.
Break-even gains (0.14–0.65 pt) fall below test-set MDEs (2.10–2.78 pt), so cost-aware evaluations should set
margins from error costs and compare against independent verification (Chen et al., 2023; Fatemi and Hu, 2024).

### Limitations

Our evaluation covers FinQA and TAT-QA with three vote samples, two discussion rounds, and agreement-gated cascades
(plus a dev operand-grounding check on FinQA).
On TAT-QA, no dev set was collected (transferring the frozen FinQA rules directly), the 50-item format check leaves the released gold unchanged, four items were blocked by provider content filters (leaving 695 complete items), and DeepSeek
calls were logged during daytime peak hours (2×2× list price; main tables report unified off-peak pricing).
CoT, native Thinking, and heterogeneous-discussion ablations run on a 300-question FinQA subset (Thinking excludes GLM
and Kimi), and deep neural routers or dedicated neural verifiers remain untested. Because L2 was frozen after observing test
logs, L0 remains the sole prespecified confirmatory scorer. The 200-item audit targeted L0-wrong consensus cases, and the separate two-sided audit covers an 852-item sampling frame (App. L). Model configurations reflect November 2026 provider defaults, and
error-cost parameters derive from small student samples. FinQA is public; a perturbation check on DeepSeek shows a non-significant 2.9-point drop (App. G).

### Ethics Statement

We use the public FinQA and TAT-QA datasets (both MIT license) for research evaluation only. Reviewers in the source-based review study
were campus student volunteers unacquainted with the authors, paid 70 CNY ($10.46) per hour and reported only in
aggregate after written informed consent. Institutional ethics approval covers both human-participant studies (the
independent-answer timing study and the multi-form source-based review study).
