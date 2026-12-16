# 原文存档｜T2-Cache: Selective Procedural Memory Intervention for Search Agents

> 来源：arXiv 2612.24730　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.24730
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Retrieving a relevant procedural memory does not guarantee that adding it will
help a search agent. On the wrong question, a strategy that worked elsewhere
can mislead the agent and hurt accuracy. We present T2-Cache
(Twin-Trajectory Cache), a selective memory framework that estimates
both expected gain and downside risk before inserting a memory. For each query,
it scores the top-five retrieved procedures and either inserts at most one safe
procedure or skips memory altogether (abstains). Offline, T2-Cache trains a
small two-head selector for each frozen search agent using 90,000 matched
with-card and without-card rollouts. At deployment, both the acting model and the
memory bank stay frozen, with no reinforcement learning and no extra test-time
rollouts. Across four multi-hop benchmarks, T2-Cache raises Macro EM over
no-memory Search-R1 from 25.1% to 32.0% on 3B and from 32.5% to 38.1% on
7B. Compared with coverage-matched Contextual Risk, it adds +1.26 and +1.99
Macro EM while lowering union harm from 3.0% to 2.4% on 3B and from 2.8% to
2.1% on 7B. These results show that deciding when to use a retrieved procedure
is just as important as finding it. Our code is released at https://github.com/victorabao5280695-del/T2-Cache.

1Hangzhou International Innovation Institute, Beihang University

2Xiaohongshu Inc.

3School of Artificial Intelligence, Beihang University

### 1 Introduction

Large language model search agents answer complex questions by alternating
reasoning with web or corpus search. Systems such as ReAct, IRCoT, Search-o1,
and Search-R1 have steadily improved how agents write queries and combine
retrieved evidence (Yao et al. 2023; Trivedi et al. 2023; Li et al. 2025; Jin et al. 2025).
However, these agents do not remember how they solved earlier problems. Every
new question starts from scratch, even when many multi-hop questions follow the
same search pattern.

Procedural memory addresses this gap by saving how to search rather than
memorizing past answers. Stored routines guide the agent to find a bridge entity
first or to search for two entities separately before comparing them.
Prior work stores past experience either as raw trajectories
or as short summaries such as reflections, guidelines, and workflows
(Shinn et al. 2023; Zhao et al. 2024; Fu et al. 2024; Wang et al. 2025; Wu et al. 2025; Mi et al. 2026; Feng et al. 2026).
Even with strong retrieval, however, a key decision remains: once a procedure is
retrieved, should the agent actually use it for the current question?

Figure 1: Motivation and empirical frontier of T2-Cache. (a) Semantic similarity does not guarantee a helpful intervention: blindly adding a mismatched card can turn a correct answer into a wrong one (C→arrowW), whereas T2-Cache checks both expected utility and harm to insert at most one safe card or abstain. (b) On Search-R1-3B across four multi-hop benchmarks, T2-Cache achieves higher Macro EM with much lower harm than retrieval-based and adaptive baselines.

Inserting every retrieved procedure without checking can hurt performance for
three reasons (Figure 1). First, topical similarity does not
mean a procedure will help. The bridge query in Figure 1(a)
requires finding a novel’s film adaptation before identifying its director.
The top-ranked comparison card calls for independent searches. Following it
can make the agent skip the film lookup and turn a correct answer into a
wrong one (Xiong et al. 2026). Second, average
accuracy hides harmful errors. A procedure that helps on average can still flip
some correct answers to wrong ones, cause a sharp drop in partial credit, or
break tool formatting rules. We call these setbacks directional harm.
Avoiding them requires predicting expected gain and downside risk separately.
Third, trying out candidate memories online is too slow and expensive at test
time. The agent therefore has to decide whether to use a memory after seeing the
question, but before running any search tools. Recent risk-aware memory methods
avoid this limitation by updating the acting model, training an RL memory
controller, or testing candidate memories online during execution
(Yan et al. 2026; Zhang et al. 2026a; Feng et al. 2026; Srivastava 2026; Iscan 2026).

Because a procedure helps only on matching questions, memory admission should be
selective. We build T2-Cache (Twin-Trajectory Cache) around this
idea for frozen search agents (Figure 2). First, we turn
verified search trajectories into compact five-field procedural cards that state
when a routine applies, what steps to follow, and when to stop. Next, during an
offline phase, we run twin trajectories on the same frozen agent with and
without each candidate card under identical decoding settings. Comparing the two
outcomes gives direct training labels for expected utility and directional harm.
At test time, T2-Cache works as a read-only procedural cache: a small
two-head selector scores the top-five retrieved cards, and a calibrated
dual-threshold gate either inserts at most one safe card or skips memory before
tool use begins. Neither the acting agent nor the memory bank is updated online,
and no reinforcement learning or test-time counterfactual runs are needed.

Across four multi-hop benchmarks, T2-Cache raises Macro EM over no-memory
Search-R1 from 25.1% to 32.0% on 3B and from 32.5% to 38.1% on 7B. Compared
with our strongest coverage-matched baseline, Contextual Risk (which uses the
same cards, retriever, encoder, and paired labels), T2-Cache adds +1.26 and
+1.99 Macro EM (computed before rounding) while lowering union harm from 3.0%
to 2.4% on 3B and from 2.8% to 2.1% on 7B. Our main contributions are:

• 
Separating relevance from intervention value. We treat procedural-memory admission as a risk-aware decision and use offline matched rollouts on a frozen agent to label expected utility and directional harm directly.

• 
Structured cards with dual-threshold admission. We combine five-field procedural cards with a two-head selector and separate utility and harm gates, so a frozen agent adds at most one safe card or abstains before calling search tools.

• 
Controlled evaluation and scaling insight. T2-Cache improves six-set Macro EM on all 12 search agents and reduces search cost on 11 of them. In large banks, selective admission matters more than higher retrieval recall.

### 2 Related Work

Search agents.
Early search agents combined chain-of-thought reasoning with external retrieval
(Yao et al. 2023; Trivedi et al. 2023). More recent work adds document-conditioned
reasoning (Li et al. 2025) and reinforcement-learned search policies
(Jin et al. 2025), along with better query planning, parallel retrieval,
and step-level feedback
(Li et al. 2026a; Shi et al. 2025; Liu et al. 2026; Liang et al. 2026; Ma et al. 2026; Qian et al. 2026; Zhong et al. 2026).
These methods improve how an agent searches and verifies evidence, but they do
not decide whether retrieved past experience should be added to the prompt.

Experience reuse and procedural memory.
Another line of work saves past trajectories or compresses them into reusable
notes, including reflections (Shinn et al. 2023; Zhao et al. 2024), guidelines
(Fu et al. 2024), workflows and reasoning rules
(Wang et al. 2025; Wu et al. 2025; Ouyang et al. 2026), skills
(Mi et al. 2026), and graph memories (Li et al. 2026b; Feng et al. 2026).
Memp further structures procedural memory into a build, retrieve, and update
cycle (Fang et al. 2026). Most of these systems choose memories by query or
task similarity, but similarity alone cannot tell whether a memory will help or
hurt on a specific question (Zhang et al. 2024).

Memory selection and risk-aware admission.
Existing memory managers rely on different deployment assumptions. AutoGuide
selects offline guidelines for a frozen agent (Fu et al. 2024). Other
methods train an RL memory manager (Memory-R1; Yan et al. 2026),
update an episodic store around a frozen model (MemRL;
Zhang et al. 2026a), or train a retrieval copilot (ExpGraph;
Feng et al. 2026). Closer to our risk-aware goal, CMI tests candidate
memories online during execution (Srivastava 2026), RSCB-MC learns
abstention with contextual bandits (Iscan 2026), and MACLA scores
procedures using Bayesian reliability (Forouzandeh et al. 2026).

Separate evidence channels let SSDA-NER arbitrate between semantic and
structural cues (Hou et al. 2026) and D2C-Routing distinguish content
origin from expression origin (Chen et al. 2026). For memory admission,
T2-Cache learns utility and directional harm from matched offline rollouts.
It thresholds the two scores separately, keeping the policy and bank frozen
without online counterfactual runs.

Figure 2: T2-Cache trains utility and harm heads on matched offline rollouts. At test time, the gate admits at most one of five BGE candidates before the frozen agent calls any tools. The bank stays fixed and no counterfactual runs are needed.

### 3 Problem Formulation and Paired Supervision

#### 3.1 Procedural Cards and Candidate Retrieval

We store each reusable search strategy as a structured five-field memory card
m=(Trigger,Action,Avoid,Stop,Evidence)m=(Trigger,,,,).
These five fields state when to use the strategy, what search steps to take,
what mistakes to avoid, when to stop, and what evidence to check (Figure 3). To prevent answer leakage, a frozen Qwen2.5-7B-Instruct
writer (Yang et al. 2025) writes each card from verified trajectories while
removing source entity names, answers, and question-specific clues. Only cards
that pass validation enter the versioned bank ℳM, and raw
trajectories are never shown to the agent.

Given a query xx, a frozen bge-small-en-v1.5 retriever (Xiao et al. 2024)
selects the top Kret=5K_{ret}=5 candidate cards 𝒞xC_{x} by
cosine similarity. All controlled selectors in our experiments choose from this
exact same shortlist.

Figure 3: Procedural card for two-entity comparisons.

#### 3.2 Matched Intervention Effects

To measure whether card mm actually helps on query xx, we run a controlled
offline test. The same frozen agent solves xx both with and without card mm,
holding the checkpoint, prompt, search index, and tool budget fixed.
For each s∈𝒮sS, we initialize both runs with the same
random state. This gives matched
trajectories Tx​sm=T⁡(x,m,s)T_{xs}^{m}=T(x,m,s) and Tx​s0T_{xs}^{0}, so the presence of card
mm is the only difference between the two runs.

We evaluate each trajectory using answer accuracy, evidence coverage, and search
cost. Let Y⁡(T)Y(T) be normalized exact match (after lowercasing, removing
punctuation and articles, and normalizing spaces), F1​(T)F_{1}(T) be token F1F_{1} under
the same normalization, GxG_{x} be the gold supporting paragraphs, and E⁡(T)E(T) be
the paragraphs retrieved during TT. Gold-paragraph recall and normalized search
cost are

| R⁡(T) R(T) |
| =|Gx∩E⁡(T)||Gx|,={|G_{x} E(T)|}{|G_{x}|}, |
| (1) |
| C⁡(T) C(T) |
| =12​[min⁡(Ncall​(T)4,1)+min⁡(Ntok​(T)2500,1)].={1}{2}[({N_{call}(T)}{4},1)+({N_{tok}(T)}{2500},1)]. |
| (2) |
Here NcallN_{call} is the number of search calls, and NtokN_{tok}
counts only tokens generated by the agent for reasoning, tool calls, and the
final answer (excluding prompts, queries, and retrieved passages). All methods
share the same hard limits of Bcall=4B_{call}=4 calls and
Btok=2500B_{tok}=2500 tokens. Trajectory utility is
U⁡(T)=Y⁡(T)+0.10​R​(T)−0.05​C​(T)U(T)=Y(T)+0.10R(T)-0.05C(T), which prioritizes getting the exact
answer right while giving a small bonus for evidence recall and a small penalty
for extra search cost. These weights are fixed before held-out testing.
Averaging over the three matched pairs gives our supervision labels:

| Δ​U¯x​m{ U}_{xm} |
| =|𝒮|∑s−1⁡[U⁡(Tx​sm)−U⁡(Tx​s0)],=|S|^{-1}_{s}[U(T_{xs}^{m})-U(T_{xs}^{0})], |
| (3) |
| Hx​m H_{xm} |
| =|𝒮|−1​∑sHx​m​s.=|S|^{-1}_{s}H_{xms}. |
Let V⁡(T)∈{0,1}V(T)\{0,1\} mark whether a trajectory breaks tool formatting rules.
Then Hx​m∈{0,13,23,1}H_{xm}\{0,{1}{3},{2}{3},1\} is the soft target for
the harm head, computed as the mean of the binary harm indicator across pairs:

| Hx​m​s=𝟏[ H_{xms}=1[ |
| (Y⁡(Tx​s0)=1∧Y⁡(Tx​sm)=0)(Y(T_{xs}^{0})=1 Y(T_{xs}^{m})=0) |
| (4) |
| ∨(F1​(Tx​s0)−F1​(Tx​sm)>0.25)(F_{1}(T_{xs}^{0})-F_{1}(T_{xs}^{m})>0.25) |
| ∨(V(Tx​s0)=0∧V(Tx​sm)=1)].(V(T_{xs}^{0})=0 V(T_{xs}^{m})=1)]. |
In simple terms, a card causes directional harm whenever it turns a correct
no-card answer into a wrong one, causes a large F1F_{1} drop (>0.25>0.25), or
introduces a new tool-protocol error. Expected utility Δ​U¯x​m{ U}_{xm}
tracks average net gain, while Hx​mH_{xm} directly captures these harmful failures
instead of hiding them inside an average.

### 4 T2-Cache Selector and Admission Pipeline

| Method |
| ID Multi-hop |
| OOD Multi-hop |
| OOD Single-hop |
| Macro Avg. |
| HotpotQA |
| 2Wiki |
| MuSiQue |
| Bamboogle |
| TriviaQA |
| PopQA |
| 2-set ID |
| 4-set MH |
| No reusable experience (each numeric cell reports 3B / 7B) |
| Search-R1 (rerun) |
| 32.3 / 37.0 |
| 31.2 / 41.4 |
| 10.1 / 14.6 |
| 26.7 / 36.8 |
| 53.4 / 60.2 |
| 37.8 / 39.4 |
| 31.8 / 39.2 |
| 25.1 / 32.5 |
| Strong Prompt |
| 32.1 / 36.5 |
| 31.0 / 41.1 |
| 10.4 / 14.5 |
| 26.9 / 36.3 |
| 53.5 / 60.1 |
| 37.9 / 39.4 |
| 31.6 / 38.8 |
| 25.1 / 32.1 |
| Method-native experience reuse |
| Raw Trajectory |
| 33.4 / 38.5 |
| 32.5 / 43.1 |
| 11.3 / 16.1 |
| 27.5 / 37.3 |
| 54.0 / 60.8 |
| 38.2 / 39.8 |
| 33.0 / 40.8 |
| 26.2 / 33.8 |
| Reflexion (Shinn et al. 2023) |
| 34.7 / 39.2 |
| 33.6 / 42.9 |
| 12.2 / 16.3 |
| 28.0 / 38.4 |
| 54.6 / 61.2 |
| 38.7 / 40.1 |
| 34.2 / 41.1 |
| 27.1 / 34.2 |
| ExpeL (Zhao et al. 2024) |
| 34.9 / 39.6 |
| 33.9 / 42.4 |
| 12.5 / 16.8 |
| 28.8 / 39.2 |
| 54.8 / 61.4 |
| 38.8 / 40.2 |
| 34.4 / 41.0 |
| 27.5 / 34.5 |
| AutoGuide (Fu et al. 2024) |
| 36.5 / 41.2 |
| 35.2 / 42.8 |
| 14.2 / 17.8 |
| 31.5 / 41.6 |
| 55.6 / 62.0 |
| 39.2 / 40.5 |
| 35.9 / 42.0 |
| 29.4 / 35.9 |
| AdaMEM (Zhang et al. 2026b) |
| 35.8 / 40.5 |
| 35.0 / 42.2 |
| 13.8 / 17.4 |
| 30.7 / 41.1 |
| 55.2 / 61.7 |
| 39.0 / 40.3 |
| 35.4 / 41.4 |
| 28.8 / 35.3 |
| EvolveR (Wu et al. 2025) |
| 34.4 / 38.1 |
| 34.2 / 38.1 |
| 11.9 / 17.2 |
| 28.3 / 38.7 |
| 54.7 / 61.0 |
| 38.8 / 40.0 |
| 34.3 / 38.1 |
| 27.2 / 33.0 |
| Shared T2 cards (same bank, top-5 IDs, retriever, checkpoint, prompt, and budget) |
| Similarity Cards |
| 34.6 / 40.2 |
| 34.3 / 41.4 |
| 12.1 / 15.2 |
| 29.9 / 37.9 |
| 54.3 / 60.9 |
| 38.3 / 39.8 |
| 34.5 / 40.8 |
| 27.7 / 33.7 |
| Historical Utility |
| 35.4 / 41.3 |
| 34.9 / 41.8 |
| 13.4 / 16.6 |
| 31.2 / 38.9 |
| 54.9 / 61.4 |
| 38.8 / 40.1 |
| 35.2 / 41.6 |
| 28.7 / 34.7 |
| Contextual Risk |
| 38.1 / 42.4 |
| 36.4 / 42.7 |
| 15.3 / 18.2 |
| 33.1 / 41.1 |
| 55.7 / 62.1 |
| 39.4 / 40.6 |
| 37.3 / 42.6 |
| 30.7 / 36.1 |
| T2-Cache |
| 38.6 / 43.1 |
| 38.2 / 43.4 |
| 16.2 / 19.4 |
| 34.9 / 46.4 |
| 56.2 / 62.7 |
| 39.8 / 41.0 |
| 38.4 / 43.3 |
| 32.0 / 38.1 |
| vs. Search-R1 |
| +6.3 / +6.1 |
| +7.0 / +2.0 |
| +6.1 / +4.8 |
| +8.3 / +9.6 |
| +2.8 / +2.5 |
| +2.0 / +1.6 |
| +6.7 / +4.1 |
| +6.9 / +5.6 |
Table 1: Exact match (%) across six QA benchmarks. The 2-set ID Macro averages HotpotQA and 2Wiki; the 4-set MH Macro averages HotpotQA, 2Wiki, MuSiQue, and Bamboogle. Method-native rows use style-matched implementations (with EvolveR frozen). Every numeric cell reports Search-R1 3B / 7B. Bands in Figures 5 and 6 show 95% CIs over three runs, with five banks per size in Figure 6.

#### 4.1 Two-Head Selector and Risk-Gated Admission

Running paired rollouts at test time is too slow and costly, so we train a small
selector to predict (Δ​U¯x​m,Hx​m)({ U}_{xm},H_{xm}) directly from the query
and candidate card. A standard DeBERTa-v3-small cross-encoder
(He, Gao, and Chen 2023) reads the query concatenated with the five card fields
separated by [SEP] tokens (denoted ξx​m_{xm}) and outputs the [CLS] vector
hx​m=fθ​(ξx​m)[CLS]h_{xm}=f_(_{xm})_{[CLS]}. Two linear heads then predict
utility and harm:

| μ^x​m=wu⊤​hx​m+bu,p^x​m=σ⁡(wh⊤​hx​m+bh)._{xm}=w_{u}^{p}h_{xm}+b_{u},{p}_{xm}=(w_{h}^{p}h_{xm}+b_{h}). |
| (5) |
Both heads are trained by supervised learning on the paired labels from
Eq. (3):

| ℒ=λu​Huber​(Δ​U¯x​m,μ^x​m)+λh​wBCE​(Hx​m,p^x​m),L=_{u}Huber({ U}_{xm},_{xm})+_{h}wBCE(H_{xm},{p}_{xm}), |
| (6) |
where Huber loss limits the impact of extreme utility values, and weighted BCE
gives higher weight to rare harm cases. Using a standard encoder keeps our
design focused on the paired labels and the risk-gated admission rule.

Because neural predictions can be overconfident on individual cards, we estimate
safety margins on a separate calibration split. For each calibration query xx,
we find the worst utility overestimation and the worst harm underestimation
among its top-five candidates 𝒞xC_{x}, and take their 1−α1-
quantiles (α=0.10=0.10):

| exU e_{x}^{U} |
| =maxm∈𝒞x⁡(μ^x​m−Δ​U¯x​m)+,=_{mC_{x} }(_{xm}-{ U}_{xm})_{+}, |
| (7) |
| exH e_{x}^{H} |
| =maxm∈𝒞x⁡(Hx​m−p^x​m)+,=_{mC_{x} }(H_{xm}-{p}_{xm})_{+}, |
| qU q_{U} |
| =Q1−α​({exU}x∈𝒟cal),=Q_{1-}(\{e_{x}^{U}\}_{xD_{cal} }), |
| qH q_{H} |
| =Q1−α​({exH}x∈𝒟cal),=Q_{1-}(\{e_{x}^{H}\}_{xD_{cal} }), |
where (z)+=max⁡(z,0)(z)_{+}=(z,0). Subtracting qUq_{U} and adding qHq_{H} produces a
conservative utility lower bound Lx​mUL_{xm}^{U} and harm upper bound Ux​mHU_{xm}^{H}:

| Lx​mU=μ^x​m−qU,Ux​mH=min⁡(1,p^x​m+qH).L_{xm}^{U}=_{xm}-q_{U}, U_{xm}^{H}=(1,{p}_{xm}+q_{H}). |
| (8) |
The admission gate then applies separate utility and harm thresholds
(κ,ρ)(,). It picks the highest-scoring card that passes both checks, or
abstains if no card passes:

| ℰxE_{x} |
| ={m:Lx​mU≥κ,Ux​mH≤ρ},=\{m:L_{xm}^{U}≥,U_{xm}^{H}≤\}, |
| (9) |
| mx⋆ m_{x}^ |
| =arg⁡maxm∈ℰx​Lx​mU​ or ​∅.=_{mE_{x} }L_{xm}^{U} or . |
Note that the gate never refuses to answer a query. It only decides whether to
insert a memory card, which creates a clear trade-off between risk and coverage
(Geifman and El-Yaniv 2019). On a separate policy-validation split, we keep
(κ,ρ)(,) pairs with H≤3%H≤ 3\% and 45–55% coverage, and choose the
pair with the highest in-domain (HotpotQA and 2Wiki) Macro EM (breaking ties by
lower harm, then lower coverage). While these split-conformal margins encourage
cautious admission in-domain, they do not guarantee individual outcomes under
distribution shift (Angelopoulos and Bates 2021).

#### 4.2 Offline Fitting and Held-Out Inference

All offline development uses the same BGE top-five shortlist, with paired
rollouts collected for all five candidates (Kret=Kpair=5K_{ret}=K_{pair}=5).
We split our HotpotQA and 2Wiki development queries into three disjoint subsets.
The fitting split trains the selector weights θ with gradient descent.
The calibration split estimates the residual margins (qU,qH)(q_{U},q_{H}) in
Eq. (7) without updating θ. Finally, the
policy-validation split chooses the thresholds (κ,ρ)(,).

Held-out testing deploys a read-only procedural cache stored as a frozen
snapshot 𝒱v=(ℳv,θv,qU,v,qH,v,κv,ρv)V_{v}=(M_{v},_{v}, q_{U,v}, q_{H,v},_{v},_{v}).
For each test query, BGE retrieves five candidate cards, the selector scores
them, and the gate in Eqs. (8)–(9)
prepends at most one card to the query before the frozen agent starts searching.
New traces are logged only for future offline refreshes, with no online updates.

### 5 Experiments

Figure 4: Qwen2.5-3B ablations within 0.5 percentage points of 48.9% coverage. Removing paired labels causes the largest accuracy loss and risk increase. Removing the harm head or the five-field layout also hurts quality or risk. Additive margins shift the thresholds, so the No-calibration gap reflects the spacing of the search grid.

#### 5.1 Experiment Setup

Datasets and metrics.
We test on six QA benchmarks covering in-domain (ID) and out-of-domain (OOD)
settings. The two ID multi-hop benchmarks are HotpotQA (Yang et al. 2018)
and 2WikiMultiHopQA (2Wiki; Ho et al. 2020); each is split into 4,000
bank-construction, 2,500 selector-development, and 800 held-out queries. The
four OOD evaluation-only benchmarks include two multi-hop sets, MuSiQue (800;
Trivedi et al. 2022) and Bamboogle (125;
Press et al. 2022), and two single-hop sets, TriviaQA (500;
Joshi et al. 2017) and PopQA (500; Mallen et al. 2023). Bank
construction and selector development use disjoint training subsets of HotpotQA
and 2Wiki, while all official validation/test splits and OOD datasets are used
only for evaluation.

| Method |
| Cov. (%) |
| C→W (%) ↓ |
| HH (%) ↓ |
| Method-native experience reuse (3B / 7B) |
| Raw Trajectory |
| 100 / 100 |
| 6.1 / 5.5 |
| 7.2 / 6.1 |
| Reflexion (Shinn et al. 2023) |
| 100 / 100 |
| 5.8 / 4.7 |
| 6.4 / 5.2 |
| ExpeL (Zhao et al. 2024) |
| 100 / 100 |
| 5.3 / 4.5 |
| 6.1 / 5.0 |
| AutoGuide (Fu et al. 2024) |
| 58.0 / 56.5 |
| 3.5 / 3.2 |
| 4.1 / 3.8 |
| AdaMEM (Zhang et al. 2026b) |
| 66.0 / 63.5 |
| 3.7 / 3.3 |
| 4.2 / 3.9 |
| EvolveR (Wu et al. 2025) |
| 100 / 100 |
| 5.4 / 4.1 |
| 7.2 / 4.3 |
| Shared T2 cards (3B / 7B) |
| Similarity Cards |
| 48.6 / 46.6 |
| 4.3 / 4.4 |
| 5.6 / 5.2 |
| Historical Utility |
| 48.8 / 48.8 |
| 3.3 / 3.1 |
| 4.8 / 4.2 |
| Contextual Risk |
| 48.4 / 47.4 |
| 2.9 / 2.7 |
| 3.0 / 2.8 |
| T2-Cache |
| 48.9 / 48.1 |
| 2.1 / 1.6 |
| 2.4 / 2.1 |
Table 2: Intervention coverage (Cov.), correct-to-wrong rate (C→W), and union-harm rate (HH) in % over the four multi-hop datasets (Search-R1 3B / 7B, means over seeds 17, 29, 41). No-memory controls (Search-R1, Strong Prompt) have 0.0% coverage and no intervention risk.

We report exact match (EM), two-set ID Macro EM (HotpotQA and 2Wiki), and our
primary four-set multi-hop Macro EM (adding MuSiQue and Bamboogle). We also
track coverage (the share of queries receiving a card), tool calls, and
generated tokens. For run ss, the correct-to-wrong and union-harm rates are

| C→Ws=Nc→w,sNbase​-​corr,inj,s,Hs=Nharm,sNinj,s,{C{arrow}W}_{s}={N_{cw,s} }{N_{ {base-corr,inj},s} }, H_{s}={N_{harm,s} }{N_{inj,s} }, |
| (10) |
where C→Ws{C{arrow}W}_{s} is how often an added card flips an otherwise
correct no-card answer to wrong, and HsH_{s} is the fraction of injected queries
that trigger any directional-harm event in Eq. (4) (events
can overlap). We average each rate over the three runs.

Baselines.
Search-R1 (Jin et al. 2025) and Strong Prompt serve as no-memory controls.
We compare against two groups of memory methods. First, method-native baselines
each use their own memory format and selection rule: Raw Trajectory,
Reflexion-style (Shinn et al. 2023), ExpeL-style (Zhao et al. 2024),
AutoGuide-style (Fu et al. 2024), AdaMEM-style (Zhang et al. 2026b),
and frozen EvolveR-style (Wu et al. 2025). Second, controlled selectors
share the exact same card bank, top-five shortlist, retriever, checkpoint,
prompt, and search budget: Similarity Cards, Historical Utility, Contextual
Risk, and T2-Cache. Contextual Risk also shares the DeBERTa encoder, paired
labels, and training setup, combining utility and harm into one score
sx​m=μ^x​m−γ​p^x​ms_{xm}=_{xm}-{p}_{xm} with a single validation-tuned
threshold at matched coverage.

Implementation details.
Main experiments use frozen Search-R1 Qwen2.5-3B and 7B checkpoints, frozen BGE
retrieval, and a DeBERTa-v3-small selector under a hard cap of 4 search calls
and 2,500 generated tokens per trajectory. All thresholds are
selected on validation data and frozen before testing. Figures 5(d)–(f)
show descriptive held-out sweeps on the four multi-hop datasets from
Table 1 without changing threshold selection.

Figure 5: Operating-point selection and held-out coverage analysis on Qwen2.5-3B. Panels (a)–(c) show HotpotQA and 2Wiki policy-validation grids used to choose (κ,ρ)(,) (outlined cell: highest ID Macro EM within the coverage and harm limits, then frozen). Panels (d)–(f) show descriptive held-out sweeps on the four multi-hop datasets; the marked point is the frozen operating point.

Figure 6: Scaling with nested banks. Helpful Recall@5 is the share of shortlists with a positive-utility, zero-harm card. Mixed-outcome Top-5 is the share with both helpful and harmful cards. The dashed line marks the 5,316-card production bank. At 20k, T2-Cache stays near its peak.

#### 5.2 Overall Performance

Tables 1 and 2 compare no-memory controls,
method-native baselines, and shared-card selectors. We report each method at its
observed coverage, from 0% for the no-memory controls to 100% for
always-on reuse.

Gains over no memory and retrieval heuristics.
Over frozen Search-R1 without memory, T2-Cache lifts four-set multi-hop Macro
EM by +6.9 points on 3B (25.1% to 32.0%) and +5.6 points on 7B (32.5% to
38.1%). T2-Cache outperforms every method-native baseline as well as
Similarity Cards and Historical Utility. It inserts a card on 48.9% of 3B
queries and 48.1% of 7B queries, with union harm of 2.4% and 2.1%,
respectively.

Separate admission thresholds outperform a single combined score.
Contextual Risk and T2-Cache share cards, a DeBERTa encoder, paired
labels, and harm predictions. Contextual Risk applies a single
threshold to a combined score, covering 48.4% of queries on 3B and 47.4%
on 7B. With separate utility and harm thresholds, T2-Cache gains
+1.26 and +1.99 points in four-set Macro EM over Contextual Risk on 3B
and 7B, respectively.

Procedural memory helps multi-hop search much more than single-hop QA.
Gains are much larger on the four multi-hop datasets than on TriviaQA and PopQA.
This matches the role of procedural cards, which guide multi-step search and
verification rather than memorizing factual answers.

#### 5.3 Ablation Study

Figure 4 keeps every ablation within 0.5 percentage points of
full coverage (48.9%), separating selection quality from how often cards are
added.

Paired labels provide the main learning signal.
Training on raw card-only outcomes without subtracting the no-card baseline
causes the largest accuracy drop (−1.23-1.23 four-set Macro EM) and more than
doubles risk (C→W/H{C{arrow}W}/H rises from 2.1/2.4% to 4.6/5.0%).
Directly comparing with-card and without-card trajectories is therefore the
strongest source of supervision.

Harm prediction blocks risky cards; additive margins act as shifted
thresholds.
Removing the harm head at matched coverage pushes C→W/H{C{arrow}W}/H
up to 3.8/4.1%, showing that explicit harm prediction filters out bad cards
instead of simply lowering coverage. For calibration, with weights fixed, the 3B
margins (0.018,0.003)(0.018,0.003) shift (κ,ρ)=(0.010,0.030)(,)=(0.010,0.030) to raw cutoffs
(0.028,0.027)(0.028,0.027). Without calibration, retuning on the 0.005 grid picks
(0.030,0.020)(0.030,0.020) and yields C→W/H{C{arrow}W}/H of 3.2/3.6%. Thus, the
calibration gap in Figure 4 reflects coarse grid spacing rather
than an independent EM gain.

Five-field structure makes cards easier to follow.
Merging all five fields into one unlabeled paragraph while keeping every word
identical (“No five-field card”) loses 1.09 Macro EM. Removing single fields
shows that Evidence matters most (−0.93-0.93), followed by Stop (−0.69-0.69) and Avoid
(−0.51-0.51). Clear cues for verification, stopping, and common pitfalls help the
agent follow cards safely.

#### 5.4 In-Depth Analysis

| Acting Agent (+ T2) |
| Δ EM (↑) |
| Cost (↓) |
| ID |
| OOD |
| 6-set |
| Calls / Tok |
| ReAct |
| +4.6+4.6 |
| +5.8+5.8 |
| +4.0+4.0 |
| +0.2/+1.2%+0.2/{+}1.2\% |
| Search-R1 (3B) |
| +6.7 |
| +7.2 |
| +5.4 |
| −0.3/−4.4%-0.3/{-}4.4\% |
| Search-R1 (7B) |
| +4.1+4.1 |
| +7.2 |
| +4.4+4.4 |
| −0.3/−3.5%-0.3/{-}3.5\% |
| Search-R1 (Llama) |
| +4.7+4.7 |
| +5.8+5.8 |
| +4.0+4.0 |
| −0.1/−1.5%-0.1/{-}1.5\% |
| SAPO (Li et al. 2026a) |
| +2.1+2.1 |
| +3.2+3.2 |
| +2.2+2.2 |
| −0.2/−3.1%-0.2/{-}3.1\% |
| AutoRefine (Shi et al. 2025) |
| +2.3+2.3 |
| +3.8+3.8 |
| +2.5+2.5 |
| −0.4/−5.3%-0.4/{-}5.3\% |
| MultiSearch (Liu et al. 2026) |
| +1.6+1.6 |
| +2.9+2.9 |
| +1.8+1.8 |
| −-0.9 / −-7.0% |
| MemSearcher (Yuan et al. 2025) |
| +1.5+1.5 |
| +2.4+2.4 |
| +1.7+1.7 |
| −0.4/−6.7%-0.4/{-}6.7\% |
| IG-Search (Liang et al. 2026) |
| +1.5+1.5 |
| +2.7+2.7 |
| +1.8+1.8 |
| −0.3/−4.1%-0.3/{-}4.1\% |
| SD-Search (Ma et al. 2026) |
| +1.4+1.4 |
| +2.4+2.4 |
| +1.6+1.6 |
| −0.3/−4.4%-0.3/{-}4.4\% |
| PL-Search (Qian et al. 2026) |
| +1.8+1.8 |
| +3.0+3.0 |
| +2.0+2.0 |
| −0.6/−5.2%-0.6/{-}5.2\% |
| SIGHT (Zhong et al. 2026) |
| +1.3+1.3 |
| +2.2+2.2 |
| +1.5+1.5 |
| −0.2/−3.7%-0.2/{-}3.7\% |
Table 3: Mean changes vs. no memory after checkpoint-specific fitting. Shading marks main backbones, bold marks column bests. ID (HotpotQA, 2Wiki), OOD (MuSiQue, Bamboogle), and 6-set average dataset deltas before rounding. Single-hop means span +0.9+0.9 to +2.4+2.4. Calls are counts, Tok in %.

Useful memory is concentrated on a subset of queries.
On HotpotQA and 2Wiki policy validation (Figures 5(a)–(c)),
(κ,ρ)=(0.01,0.03)(,)=(0.01,0.03) reaches the highest two-set ID Macro EM (38.1%)
within the 45–55% coverage and 3% harm limits (48.5% coverage, 2.2% harm).
Held-out sweeps (Figures 5(d)–(f)) show why abstention
helps: accuracy climbs quickly at low coverage and then levels off, while
C→W{C{arrow}W} and union harm keep rising. Past this knee, adding
more cards increases risk without matching accuracy gains.

T2-Cache improves diverse agents under checkpoint-specific fitting.
Across all 12 checkpoints in Table 3, T2-Cache
raises six-set Macro EM by +1.5 to +5.4 points under the same search budget. It
also reduces both tool calls and generated tokens on 11 of 12 agents (ReAct uses
slightly more calls, +0.2, and tokens, +1.2%), showing that gains come from
better search guidance rather than extra search steps. Each checkpoint receives
its own offline paired rollouts (90,000 runs; 63.6 and 95.2 GPU-hours for 3B and
7B), selector fitting, and calibration, which tests checkpoint-specific
adaptation rather than zero-shot transfer.

A large bank makes selection more important than retrieval.
Figure 6 tracks bank size from 100 to 20,000 cards. Growing
the bank to 5,316 cards raises Helpful Recall@5 from 42.0% to 81.5% before
leveling off past 10k. Mixed-outcome Top-5 rises from 30.0% at 5,316 cards
to 40.5% at 10k and 54.0% at 20k, as helpful and harmful cards increasingly
appear in the same shortlist. As near-duplicate cards crowd retrieval, Similarity Cards and
always-on baselines lose accuracy, while T2-Cache stays near its peak (the
5,316-card bank is within 0.3 EM of the 10k peak at 85.5% of its latency). In
dense banks, telling good cards from harmful ones and abstaining when needed
becomes the main bottleneck.

### 6 Limitations and Future Directions

Offline cost and scope.
Although test-time inference requires no extra rollouts, each checkpoint still
needs its own offline paired fitting. Studying cross-checkpoint
transfer and smaller fitting budgets can help lower this upfront cost. Admitting
at most one card keeps paired utility and harm easy to interpret; future work
should explore multi-card interactions, open-ended tasks beyond verifiable QA,
and using paired utility and harm scores during RL post-training.

Risk guarantees and estimator view.
Our reported C→W{C{arrow}W} and HH rates aggregate the four
multi-hop benchmarks. Because thresholds are chosen in-domain, they do not offer
formal OOD guarantees, and per-dataset OOD and single-hop risk breakdowns remain
important future checks. Methodologically, Δ​U¯{ U} directly
estimates a conditional average treatment effect (CATE) from matched rollouts
without missing-outcome imputation, making it a natural complement to uplift
models and ranking metrics (such as X-learner and AUUC/Qini).

### 7 Conclusion

Retrieving a relevant search procedure solves only half the problem; deciding
when it is safe to use solves the other half. T2-Cache learns both expected
utility and directional harm from twin offline rollouts, then uses a calibrated
dual gate to insert at most one safe card or abstain on a frozen search agent.
It improves six-set Macro EM across all 12 search agents and reduces both
tool calls and generated tokens on 11 of them. As procedural memory banks grow larger, reliable gains depend
less on retrieving more candidates and more on careful, risk-aware admission.

### Ethical Statement

We use only public QA datasets. AI tools were used solely for language editing and presentation refinement; all technical content, experiments, analyses, and references were verified by the authors.

### Acknowledgments

This research work is supported by the China Postdoctoral Science Foundation under Grant Number 2026M804742, the Science and Technology Program of Inner Mongolia Autonomous Region under Grant Number 2026CXHZ0021-2, and the Fundamental Research Funds for the Central Universities.
