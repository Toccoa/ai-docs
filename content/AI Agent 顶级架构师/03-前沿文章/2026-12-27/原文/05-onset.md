# 原文存档｜Clarification Timing under a Fixed Search Budget

> 来源：arXiv 2612.41080　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.41080
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

Top-leading solutions for deep search let an agent issue many searches on behalf of a user and return a grounded answer, and increasingly let it ask a clarifying question when a request admits several readings. The agent must then decide when to ask: before the first search, or after a round of exploration, on the presumption that what it finds will make the question better informed. Whether this presumption holds matters, because searches and user turns are both metered, and exploration draws on the same budget that later has to find the evidence for the reading the user holds. However, a search queries the corpus and not the user. When the agent and the user share a prior over readings, search results show which readings have retrievable evidence and say nothing about which one the user means. In end-to-end evaluations the moment of asking changes together with the model, the question and the number of searches, so its effect stays confounded. To solve this problem, we present Onset, a controlled protocol that moves one yes/no clarifying question along a fixed search budget and holds everything else constant, using real ambiguous questions, a static corpus of real web-search snippets, a preset oracle answerer and exact evaluation over the hidden intent. On 792 test questions with four searches, asking first raises success from 0.283 to 0.446, and asking after three searches gives up 0.016 of this gain, all of it through lost evidence. With a free question and a uniform prior the loss is no longer detectable at eight searches, and in an exploratory subgroup analysis it reverses for questions with four or more readings. The experiment involves no language model and no human, and characterizes the decision rather than any deployed agent. Our protocol also provides insights into budgeting user interaction in agentic search, and its code and results will be released.

#### Keywords:

Figure 1. Under a shared prior, search reveals which readings have evidence and never which reading the user holds. (a) A question before search sends the whole budget of eight searches to the user’s reading, and its evidence appears at the sixth search. (b) Seven exploratory searches surface evidence for another reading, and the one search left after the question misses the user’s reading.A user asks an agent an ambiguous question while holding the reading 2017 in mind. Below, two timelines over the same question with three readings. In the first, a clarifying question precedes eight searches that all go to the user's reading and the sixth finds evidence. In the second, seven searches are spread over three readings before the question and the last search finds nothing.

### 1. Introduction

Recently, there has been a trend of delegating open-ended information needs to deep search agents, which plan a question, issue dozens of searches, read what they find and write a grounded answer (Xi et al., 2025; Zhang et al., 2025b; Nakano et al., 2021; Jin et al., 2025; Zheng et al., 2025). A request such as “Who won the best actor award for the Oscars?” has one reading per ceremony, and the user means only one of them. We call each candidate interpretation a reading and the one the user holds the intent. Clarifying questions resolve such requests in conversational search (Aliannejadi et al., 2019; Zamani et al., 2020a; Keyvan and Huang, 2022), and recent benchmarks report that search agents ask too rarely and gain when they do (Deng et al., 2025; Huang et al., 2026; Tao et al., 2026). An agent can place the question at one of two moments, before the first search or after a round of exploration, and the second choice rests on the presumption that exploring first lets the agent ask a better-informed question.

However, one concern naturally arises: a search queries the corpus, not the user. Figure 1 tests the presumption on a real test question with three readings and a budget of eight searches. In Figure 1(a) the agent asks whether the user means 2017 before it searches, all searches then go to that reading, and its evidence appears at the sixth search. In Figure 1(b) the agent spreads seven searches over the three readings, surfaces evidence for 2015, which the user never meant, and its single remaining search after the question misses. Both agents learn the intent from the same answer. More importantly, when the agent and the user share one prior over readings, retrieved evidence leaves that prior untouched, because it shows which readings are answerable and carries no signal about the user. Exploration can therefore improve a question only through answerability, and it pays for this with the budget that has to find the evidence. This trade-off is hard to see in end-to-end benchmarks, where the moment of asking changes together with the model, the wording of the question and the number of searches. Timing has been isolated for long-horizon task agents by injecting a clarification at controlled steps (Gulati et al., 2026), where a late answer wastes executed actions, but in search the presumption is different, since exploration is expected to improve the question itself. The trade-off matters now because research agents meter both searches and user turns (Feng et al., 2026), so a mistimed question spends two scarce resources at once.

In this work, we present Onset, a controlled protocol that isolates the moment of one clarifying question, and we rethink clarification timing in three aspects. First, episodes come from real data: ambiguous questions with annotated readings and a corpus of real web-search snippets, so that answerability is measured and not assumed. Second, all policies share the prior, the search rule and the total budget, and differ only in when they ask and which yes/no question they choose, so that any difference is attributable to timing or selection. The budget is matched because unequal search budgets alone can produce apparent gains (Chen and Chen, 2026f). Third, each policy is evaluated exactly over the prior and the answers, so that no difference arises from sampling the user.

Our study exhibits several compelling facets. First, one question at the start lifts success from 0.283 to 0.446 under four searches, and the same question asked after three searches reaches 0.429. Second, intent accuracy is identical at every timing (0.779), so the whole loss of a late question is lost evidence, and perfect foresight of answerability recovers at most 0.009. Third, the ordering is conditional: the loss is no longer detectable at eight searches, and for questions with four or more readings a question after half of an eight-search budget is better by 0.016. Information-gain selection does not improve on a fixed single-reading question.

Figure 2. Onset in three stages, shown on the question of Figure 1. (1) Each ambiguous question yields readings with a shared prior 𝒑{p}, and BM25 over real snippets records on which result page the evidence for each reading appears. (2) Policies share the budget BB and the search rule and differ in when they ask and which subset SS they ask about. (3) Every hidden intent i⋆i^ is enumerated with its prior weight.Three panels. Episode construction from an ambiguous question, readings, a prior and a snippet corpus. Budgeted policies with three question times and three question rules. Exact evaluation that enumerates hidden intents and reports intent accuracy, coverage and success.

### 2. Related Work

Clarification in Search and Question Answering. Conversational search lets a system take the initiative and ask the user for missing information (Radlinski and Craswell, 2017; Zamani et al., 2023; Zhang et al., 2018; Christakopoulou et al., 2016; Azzopardi et al., 2018). Clarifying questions have been studied as question retrieval and selection (Aliannejadi et al., 2019; Aliannejadi et al., 2021b; Rao and Daumé III, 2018), question generation (Zamani et al., 2020a; White et al., 2021; Lee et al., 2023), large-scale click data (Zamani et al., 2020b), refinement by reinforcement learning (Hu et al., 2020), simulated and real user response (Sekulić et al., 2022; Zou et al., 2023), and the decision of whether to ask at all (Wang and Ai, 2021; Kuhn et al., 2022; Zhang and Choi, 2025). Ambiguity itself is documented by question sets with annotated readings (Min et al., 2020; Stelmakh et al., 2022) built on real search queries (Kwiatkowski et al., 2019), and it can be handled without a question by answering every reading (Kim et al., 2023) or by diversifying the ranked results over the possible intents (Agrawal et al., 2009; Santos et al., 2010; Clarke et al., 2008). A review that leaves the product version unstated creates a related ambiguity for shopping assistants (Chen and Chen, 2026i). Though impressive, most of these studies treat the question as a turn in a dialogue and do not charge it against a retrieval budget.

Clarification with Language Models. Language models often answer an ambiguous request without asking (Zhang et al., 2024b; Deng et al., 2023). They can be trained to ask from simulated conversations or from the expected outcome of future turns (Andukuri et al., 2024; Zhang et al., 2025a), prompted to elicit preferences (Li et al., 2025c), or guided by the information that an answer is expected to bring (Hu et al., 2024; Kobalczyk et al., 2025). Agents that act for a user face the same decision before and during execution (Qian et al., 2024; Zhang et al., 2024a). Uncertainty also drives automatic decisions outside dialogue, as when interaction detectors use prediction variance as a confidence threshold (Chen et al., 2024a). Our question rules follow the same information-based criteria, and we vary when the question is asked.

Interactive Deep Search Agents. Agents interleave reasoning with retrieval (Lewis et al., 2020; Yao et al., 2023; Press et al., 2023; Trivedi et al., 2023), decide when to retrieve (Jiang et al., 2023; Asai et al., 2024; Jeong et al., 2024), and learn to search over many steps (Jin et al., 2025; Li et al., 2025a; Li et al., 2025b; Zheng et al., 2025), with success measured on questions whose evidence is hard to find (Wei et al., 2025). Companion studies of search agents measure how often their queries coincide and reach the same sources (Chen and Chen, 2026e), in which order to call checking tools (Chen and Chen, 2026b) and how some sites treat a declared agent differently from a browser (Chen et al., 2026a). Benchmarks for search agents now include ambiguous or underspecified requests and measure whether language models detect the ambiguity, ask useful questions and use the answers (Deng et al., 2025; Tao et al., 2026; Feng et al., 2026; Huang et al., 2026; Park et al., 2026), typically with a simulated user. These evaluations compare models and prompting strategies end to end. Closer to our question, Gulati et al. (Gulati et al., 2026) inject ground-truth clarifications at controlled points of long-horizon agent trajectories and find that their value depends on the kind of missing information, and Wang et al. (Wang et al., 2026) model the choice between asking a human and searching for a missing detail as a dynamic program under limited human attention. Onset studies the placement of a question along a fixed search budget, where exploration could inform the question, and removes the language model so that the effect of timing can be computed exactly on real retrieval data.

Value of Information and Search Budgets. Information value theory prices an observation by the decision it improves (Howard, 1966; Lindley, 1956), and the same principle governs when to stop searching among alternatives (Weitzman, 1979), when to keep computing (Russell and Wefald, 1991) and when an interface should interrupt its user (Horvitz, 1999). Economic models describe how searchers trade queries against assessments (Azzopardi, 2011; Azzopardi, 2014), and strategies that request feedback before or after presenting results have been compared by their costs and benefits in conversational search, where clarifications work better when asked first (Aliannejadi et al., 2021a). For agents, explicit tool-call budgets change how search should be planned (Zhang et al., 2026), and a memory with a limited recheck budget has to decide which stored fact to verify (Chen and Chen, 2026c). Such effects are visible only when a protocol changes one factor at a time, a requirement also raised for evaluation-awareness tests (Chen and Chen, 2026d) and shutdown evaluations (Chen and Chen, 2026h). Onset applies this principle to one clarifying question and holds the budget, the prior and the search rule fixed.

### 3. Method

Onset has three stages (Figure 2): episode construction (§3.2), budgeted policies (§3.3) and exact evaluation (§3.4).

#### 3.1. Preliminary

Problem Statement. An episode is an ambiguous question qq with KK readings q1,…,qKq\_\{1\},,q\_{K}, each with a set of gold answers, and a prior 𝒑{p} over readings that the agent and the user share. The user’s intent i⋆∼𝒑i\^{p} is hidden. The agent may issue BB searches and ask one yes/no question, and it finally commits to a reading ı^ with its retrieved evidence. A search names a reading kk and returns the next page of five results for the query qkq\_{k}, the annotator-written rewrite of the reading, so the agent is idealized and does not have to formulate queries. The flag eke\_{k} is set once any retrieved snippet contains a gold answer of reading kk, which models an ideal reader and lets a search for one reading surface evidence for another. The agent keeps posterior weights 𝒘{w}, initialized to 𝒑{p}, and success requires the right reading together with its evidence:

| (1) |
| Succ=𝔼i⋆∼𝒑[ 1[ı^=i⋆]ei⋆].Succ={ {E} }\_{i\^{p} }[1[=i^]e\_{i^}]. |
We also report intent accuracy 𝔼 1[ı^=i⋆]{E}1[=i^] and coverage 𝔼​ei⋆{E}e\_{i^}.

#### 3.2. Episode Construction

Questions come from the development set of AmbigNQ (Min et al., 2020). We keep questions whose first multi-answer annotation has two to six readings with non-empty answers, which gives 1,121 questions, and split them by a hash of the question identifier into 329 validation and 792 test questions. The corpus is the set of 156,956 distinct title and snippet pairs that the AmbigNQ annotators received from a web search engine, pooled over the training and development sets, so it also contains results retrieved for the test questions themselves. It is ranked with BM25 (Robertson and Zaragoza, 2009) with common default parameters (k1=0.9k\_\{1\}{=}0.9, b=0.4b{=}0.4) that are not tuned. For every reading we precompute eight result pages and mark the pages on which answer strings of each reading occur after normalization (Karpukhin et al., 2020). The test questions have 2.89 readings on average (391 with two, 215 with three and 186 with four or more) and 2,289 readings in total. Evidence is scarce in this corpus. The query of a reading surfaces its own evidence on the first page for 36.6% of the test readings and within eight pages for 54.6%, which bounds every policy and makes the budget matter. Each query is truncated to its top 40 results, and a reading without evidence there counts as a failure under every policy. The validation questions serve one purpose: they estimate the hazard h⁡(n)h(n) that the query of a reading first surfaces its own evidence on page nn, with h⁡(0)=0.397h(0){=}0.397 and h⁡(1)=0.126h(1){=}0.126.

#### 3.3. Budgeted Policies

Shared Search Rule. Every policy spends searches with the same myopic rule,

| (2) |
| kt=arg⁡maxk:ek=0wkh(nk),k\_{t}=\_{k:e\_{k}=0}w\_{k}h(n\_{k}), |
where nkn\_{k} is the number of pages already read for reading kk. Searching stops early when every reading with positive weight has evidence or has exhausted its eight pages. The agent commits to the reading with the largest weight among those with evidence, and to the largest weight overall when none has evidence.

Question Rules. A question names a subset SS of readings, and the user oracle answers a=𝟏[i⋆∈S]a=1[i^ S]. Fixed asks about the single most probable reading. IG maximizes the information gain of the answer, and VoI maximizes the expected value of the decision that follows it:

| (3) |
| SIG S\^{IG} |
| =arg⁡maxS⁡Hb​(∑k∈Swk),=\_{S}H\_{b}(\_{k S}w\_{k}), |
| SVoI S\^{VoI} |
| =arg⁡maxS⁡∑aP⁡(a)​maxk​wka​ρk​(r),=\_{S}\_{a}P(a)\_{k}w\^{a}\_{k}\_{k}(r), |
where HbH\_{b} is the binary entropy, 𝒘a{w}\^{a} is the normalized posterior after answer aa, rr is the number of searches left, and ρk​(r)\_{k}(r) equals 1 if ek=1e\_{k}=1 and 1−∏t<r(1−h⁡(nk+t))1-\_{t<r}(1-h(n\_{k}+t)) otherwise. VoI is the only rule that uses what earlier searches revealed. The foresight bound replaces ρk\_{k} with the true indicator that the query of reading kk surfaces evidence within rr searches, which no deployable agent knows.

Timing. With B′B^ searches available, the question is asked at the start (before any search), at half (after ⌊B′/2⌋ B^/2 searches) or late (after B′−1B^-1 searches), and earlier if no useful search remains. The question is free (B′=BB\^{=}B) in the main setting and costs one search (B′=B−1B\^{=}B{-}1) in a sensitivity setting. Two references complete the comparison: no question, and an intent oracle that knows i⋆i^.

#### 3.4. Exact Evaluation

For each question we enumerate all KK intents and both answers and weight every trajectory by its probability, so each metric is an exact expectation per question and the only randomness is the resampling of questions. We report means over the test questions with 95% intervals from 2,000 paired bootstrap resamples, in which the statistical unit is the question. Differences between two policies are paired within questions, and an interval that contains zero is reported as inconclusive. Sensitivity settings replace the uniform prior with a Zipf prior over annotation order, charge the question one search, or flip the oracle’s answer with probability 0.1, in which case the agent applies Bayes’ rule with the known flip rate. For the question of Figure 1 and eight searches, the start question succeeds for two of the three intents and the late question for one (Figure 2). No language model, live web access or human answerer is involved. Every policy is a deterministic rule, the whole study runs on a CPU in a few minutes, and code, full implementation and per-question results will be released.

Table 1. Test results with a uniform prior and a free question. Success is given for four budgets BB, and intent accuracy, coverage and searches used for B=4B{=}4. Gray rows are references that no agent can deploy.

| Success ↑ |
| B=4B{=}4 |
| Policy |
| B=1B{=}1 |
| 2 |
| 4 |
| 8 |
| Intent |
| Cover. |
| Used |
| No question |
| 0.234 |
| 0.260 |
| 0.283 |
| 0.303 |
| 0.389 |
| 0.471 |
| 3.51 |
| Fixed, start |
| 0.336 |
| 0.393 |
| 0.446 |
| 0.477 |
| 0.779 |
| 0.502 |
| 2.93 |
| IG, start |
| 0.336 |
| 0.394 |
| 0.443 |
| 0.476 |
| 0.779 |
| 0.501 |
| 2.94 |
| VoI, start |
| 0.336 |
| 0.393 |
| 0.446 |
| 0.477 |
| 0.779 |
| 0.502 |
| 2.93 |
| VoI, half |
| 0.336 |
| 0.376 |
| 0.434 |
| 0.477 |
| 0.779 |
| 0.481 |
| 3.16 |
| VoI, late |
| 0.336 |
| 0.376 |
| 0.429 |
| 0.471 |
| 0.779 |
| 0.475 |
| 3.34 |
| IG, late |
| 0.336 |
| 0.375 |
| 0.424 |
| 0.465 |
| 0.779 |
| 0.477 |
| 3.35 |
| Foresight bound |
| 0.341 |
| 0.402 |
| 0.455 |
| 0.485 |
| 0.779 |
| 0.503 |
| 2.92 |
| Intent oracle |
| 0.381 |
| 0.456 |
| 0.520 |
| 0.558 |
| 1.000 |
| 0.520 |
| 2.67 |

### 4. Experiments

#### 4.1. Effect of Clarification

Table 1 shows that one yes/no question is worth more than any amount of additional search in the tested range. Without a question, success grows from 0.234 to 0.303 as the budget grows from one to eight searches. A question at the start reaches 0.336 with a single search and 0.446 with four, a paired gain of 0.162 over no question at B=4B{=}4 (95% interval [+0.147, +0.177]). The asking agent also stops earlier and uses 2.93 of its four searches where the agent without a question uses 3.51. The intent oracle reaches 0.520, so one binary answer closes about two thirds of the gap between no question and full knowledge of the intent, and the remainder belongs to questions with three or more readings.

#### 4.2. Effect of Timing

Delaying the question lowers mean success at every budget from two to six searches. At B=4B{=}4, VoI drops from 0.446 at the start to 0.434 at half and 0.429 late, and the paired loss of the late question is 0.016 ([+0.008, +0.025]). The loss shrinks as the budget grows. At B=8B{=}8 it is 0.006 with an interval of [−-0.001, +0.013] that contains zero, so the two timings cannot be distinguished there and we do not claim that they are equivalent. The effect is also concentrated in a minority of questions. At B=4B{=}4 the two timings have identical expected success on 89.4% of the test questions, the start question is better on 6.9% and the late question on 3.7%. Figure 3(a) shows the two curves approaching each other while both stay far above the curve without a question.

#### 4.3. Mechanism Analysis

The intent column of Table 1 explains the loss. Under a uniform prior, a truthful yes/no answer about any subset SS leaves a uniform posterior on one side of the split, so the committed reading is correct with probability

| (4) |
| P⁡(ı^=i⋆)=|S|K⋅1|S|+K−|S|K⋅1K−|S|=2K,P(=i^)={|S|}{K}\{1\}{|S|}+{K-|S|}{K}\{1\}{K-|S|}=\{2\}{K}, |
whatever the subset and whenever the question is asked. Intent accuracy is 0.779 for every asking policy and 0.389 without a question. The entire effect of timing therefore sits in coverage, which falls from 0.502 to 0.475 at B=4B{=}4 because exploratory searches go to readings that the answer later rules out. The foresight bound measures the most that exploration could return. An agent that knows in advance which readings are answerable gains 0.009 over the start question at B=4B{=}4 and at most 0.009 at any budget, less than the 0.016 that a late question costs. For questions with two readings the bound is exactly zero, since both possible questions are equivalent. A related limit appears when agents simulate the outcome of an action, which mostly restates what they already believe (Chen and Chen, 2026a).

Figure 3. Timing across budgets on the 792 test questions (unit: question). (a) Success of VoI asked at the start and late, with the two references and marginal 95% bootstrap bands. Paired start−-late intervals are in Section 4.2. (b) Paired difference in success between asking at half and at the start, by number of readings KK (questions in parentheses), with 95% paired bootstrap intervals.Left: success against budget for no question, a late question, a start question and the intent oracle. Right: paired success difference between half and start timing against budget for questions with two, three, and four or more readings.

Search Cost. An early answer also saves searches, because the shared rule stops once the readings that remain possible have evidence. At B=8B{=}8 the start question uses 5.14 searches on average, the late question 6.29, and the agent without a question 6.46. A late question therefore pays twice: it reaches lower coverage and it spends more of the budget to get there.

#### 4.4. Number of Readings

Figure 3(b) and Table 3 separate the test questions by KK. With two readings (391 questions) one answer settles the intent, the start question matches the intent oracle (0.552 at B=4B{=}4), and the late question loses 0.022 at B=4B{=}4 ([+0.009, +0.036]), because every earlier search on the other reading was wasted. With four or more readings (186 questions) one binary answer leaves several candidates, and the agent has to hedge after the question anyway. Here the half-time question reaches 0.314 against 0.298 for the start question at B=8B{=}8, a paired gain of 0.016 ([+0.005, +0.028]), which is consistent with the larger foresight gain in this group (0.024). This subgroup analysis was run after the main comparison and is not corrected for multiple comparisons, so we report it as exploratory.

Table 2. Sensitivity of the timing effect on the test questions. Success without a question and with VoI at the start and late, and the paired difference start −- late with its 95% interval.

| Setting |
| BB |
| None |
| Start |
| Late |
| Start −- late |
| Uniform prior, free question |
| 4 |
| 0.283 |
| 0.446 |
| 0.429 |
| +0.016 [+0.008, +0.025] |
| 8 |
| 0.303 |
| 0.477 |
| 0.471 |
| +0.006 [−-0.001, +0.013] |
| Question costs one search |
| 4 |
| 0.283 |
| 0.423 |
| 0.409 |
| +0.014 [+0.006, +0.022] |
| 8 |
| 0.303 |
| 0.473 |
| 0.463 |
| +0.009 [+0.002, +0.017] |
| Zipf prior |
| 4 |
| 0.380 |
| 0.509 |
| 0.486 |
| +0.022 [+0.014, +0.032] |
| 8 |
| 0.412 |
| 0.547 |
| 0.536 |
| +0.010 [+0.003, +0.018] |
| 10% answer noise |
| 4 |
| 0.283 |
| 0.408 |
| 0.401 |
| +0.007 [+0.002, +0.013] |
| 8 |
| 0.303 |
| 0.441 |
| 0.439 |
| +0.003 [−-0.002, +0.008] |
Table 3. Test success by number of readings KK (question count in parentheses) for VoI at three timings, with a uniform prior and a free question. Gray columns are the two references.

| Readings |
| BB |
| None |
| Start |
| Half |
| Late |
| Foresight |
| Oracle |
| K=2K{=}2 (391) |
| 4 |
| 0.368 |
| 0.552 |
| 0.536 |
| 0.531 |
| 0.552 |
| 0.552 |
| 8 |
| 0.390 |
| 0.586 |
| 0.582 |
| 0.575 |
| 0.586 |
| 0.586 |
| K=3K{=}3 (215) |
| 4 |
| 0.236 |
| 0.397 |
| 0.391 |
| 0.381 |
| 0.411 |
| 0.507 |
| 8 |
| 0.256 |
| 0.436 |
| 0.426 |
| 0.423 |
| 0.442 |
| 0.557 |
| K≥4K{≥}4 (186) |
| 4 |
| 0.160 |
| 0.277 |
| 0.269 |
| 0.271 |
| 0.300 |
| 0.467 |
| 8 |
| 0.176 |
| 0.298 |
| 0.314 |
| 0.308 |
| 0.322 |
| 0.500 |

#### 4.5. Question Selection and Sensitivity

Selecting the question by information gain does not help. At the start, IG and Fixed differ by 0.003 at B=4B{=}4 with an interval of [−-0.006, +0.001], and under a uniform prior VoI selects the same single-reading question as Fixed when it asks at the start. Selection matters slightly after exploration, where VoI exceeds IG by 0.005 ([+0.002, +0.009]) for late questions at B=4B{=}4, because only VoI uses the answerability that the searches revealed. Table 2 repeats the timing comparison under three changes. When the question costs one search, asking still beats not asking from B=2B{=}2 (0.336 against 0.260, a gain of 0.076, [+0.063, +0.089]), and with a single unit of budget the question leaves no search and success is zero against 0.234. A Zipf prior raises all policies and keeps the ordering. Under both changes the loss of a late question remains detectable at B=8B{=}8 (+0.009 and +0.010), so the inconclusive result of the main setting is specific to it. With 10% answer noise the loss at B=4B{=}4 is smaller and at B=8B{=}8 it is inconclusive, since its interval contains zero.

#### 4.6. Implications for Agent Design

Three practical readings follow, each limited to the conditions tested here. First, when a request has two or three plausible readings and the budget is a handful of searches, the question belongs before the first search, and its wording matters less than its position. Second, exploring before asking is justified only when it can change what is asked, which requires many readings, enough budget to hedge afterwards and a selection rule that uses answerability, as VoI does. Third, a question that costs one search still beats no question at every tested budget of two or more, so charging the interaction against the budget does not change the recommendation. Whether language-model agents, which must also discover the readings and phrase the question, follow the same pattern is an empirical question that Onset does not answer.

### 5. Conclusion

We isolated the timing of a clarifying question under a fixed search budget. In our setting a question before the first search is the better default for small budgets, because exploration can inform the question only about answerability and this information is worth less than the searches it consumes. The advantage is not universal. With a free question and a uniform prior it becomes undetectable at eight searches, and it reverses for questions with many readings. Two analyses were added after a first evaluation run: the foresight bound, and the subgroup by number of readings, which has no correction for multiple comparisons. After the results were frozen, a bug in the commit rule was fixed and the whole evaluation was rerun, which changed only intent accuracy. Limitations. The answerer is a preset oracle and not a human, readings, their prior and their annotator-written queries are given to the agent, evidence is detected by answer-string match in short snippets ranked by BM25, and the search rule is myopic. The corpus is a static pool of the snippets that annotators retrieved, including for the test questions, so evidence is probably easier to find than on the live web, and no live search is performed. The shared prior is the assumption that makes search uninformative about the intent. If a corpus reflects how popular each reading is among users and the agent starts from a different prior, exploration could also update that prior, and we do not test this case. Measuring the prior of a model separately from what it reads, as has been done for shopping agents (Chen and Chen, 2026g), would be a starting point. All numbers come from one dataset, one corpus and one retriever. Transfer to another domain is a problem of its own, which domain adaptation studies in vision address directly (Chen et al., 2023; Chen et al., 2024b; Chen et al., 2024c). The study therefore characterizes a decision problem on real retrieval data and does not measure the ability of language models to detect ambiguity or to phrase questions, and answers of reasoning models can change when a problem is only reworded (Chen et al., 2026b). Extending Onset to generated readings, learned search policies and recorded human answers is a natural next step.

Generative AI Usage. Claude (Anthropic) was used to write and run the experiment code on a CPU, analyze the frozen results, draft and revise the text, draw the figures and check the references. OpenAI Codex coordinated revisions, transferred the available records and checked submission materials. No generative model is part of the studied system, and every reported number is produced by scripts from the frozen result files.
