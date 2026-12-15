# 原文存档｜PreMortem: Predicting the Payoff of Agentic Code Changes

> 来源：arXiv 2612.21234　｜　日期：2026-12-13
> 原文链接：https://arxiv.org/abs/2612.21234
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Autonomous coding and research agents improve programs through iterative experimentation, yet most proposed changes fail to improve the target metric. We investigate whether LLM judges can predict the outcomes of these changes before costly execution. We introduce PreMortem, comprising 448 changes proposed, planned, implemented, and evaluated by state-of-the-art agents across 62 tasks in performance engineering, machine-learning, and GPU kernel optimization.

We evaluate twelve LLM judges under pointwise, pairwise, and listwise protocols, with access to improvement ideas, implementation plans, or code diffs. Given plans, eleven judges perform above chance in pointwise prediction (within-task AUROC: 0.602–0.728). The two strongest outperform the agent’s in-loop reviewer (0.609), which sees only ideas, but neither surpasses it when given the same information. Pairwise prediction proves harder: distinguishing gains from regressions yields accuracies of 0.608–0.649 with plans and up to 0.753 with diffs. Including near-ties further reduces accuracy to 0.514–0.575 with plans and at most 0.671 with diffs. We also uncover a systematic bias toward later changes: all twelve judges favor changes building on earlier accepted improvements, even when the earlier changes are better. Providing measured task history mitigates this bias for the three judges tested. Increased reasoning effort, web search, and unweighted judge ensembles yield no statistically significant improvements.

Finally, using recorded execution times, we find that ranking five candidate plans or diffs fails to reduce time per successful improvement, while pointwise filtering helps only when replacement ideas are sufficiently cheap to generate. Together, these findings reveal both the promise and limitations of LLM judges for improving the efficiency of autonomous experimentation.

### 1 Introduction

LLM agents that optimize software and research code typically proceed by trial and error: they propose a change for improvement, implement it, measure its effect, and retain it if the target metric improves (Romera-Paredes et al., 2023; Novikov et al., 2025; Lu et al., 2024; Jiang et al., 2025; Chan et al., 2024; Wijk et al., 2024). Unfortunately, only a few proposals pass this test – for example, in our runs, only 29% of the measured changes improve their task’s primary metric by more than 1%, while each attempt typically consumes tens of minutes of agent time for planning, implementation, and measurement (Appendix R). A predictor that could estimate, before execution, which changes will improve the metric would allow an agent to direct its budget to the most promising candidates.

Figure 1: Predicting the outcome of a code change before executing it. Top: an agent’s trial-and-error loop, in which each change is measured against its own starting code. Bottom: in PreMortem, a judge is shown the task and one of four views of a change, never its outcome, and answers one of three queries that are scored against the measurement.

Whether current LLMs can reliably predict such outcomes remains an open question. Prior work has found that off-the-shelf models perform close to chance when predicting which of two research ideas will yield better results (Wen et al., 2025), and that preferences between unexecuted machine-learning solutions can be predicted only to a limited extent (Zheng et al., 2026). At the same time, preference models built from frozen LLMs have been shown to improve an agent’s search when incorporated into its workflow (Foster et al., 2026). Our work builds on these findings in several ways. Rather than comparing separate ideas or solutions, we predict the measured gain of individual code changes relative to the existing implementation, across machine-learning research, performance engineering, and GPU kernels. We also examine how predictability changes as more information becomes available, from the initial idea to the implemented code diff, to understand at what point in the workflow outcomes can be predicted reliably. In addition, we compare the judgments of external models with the predictions made by the proposing agent during its own run. Finally, we distinguish between changes that build on previous modifications and those that are independent, and find that this distinction plays an important role in how accurately outcomes can be predicted.

To this end, we introduce PreMortem, a benchmark comprising 448 code changes proposed, planned, implemented, and evaluated by a state-of-the-art agent (Figure 1). We ask a judge to predict the outcome of each change using information available before the agent measures its performance. We consider four levels of information: the initial idea alone, the idea together with the current code, the idea and the agent’s plan, and the idea and plan together with the implemented code diff. We also consider three prediction protocols: pointwise, where the judge estimates the probability that a change improves the target metric; pairwise, where it chooses the better of two changes; and listwise, where it ranks five candidate changes. We evaluate twelve judges, including six proprietary and six open-weight models, and organize our analysis around five research questions:

RQ1 
How accurately can an LLM judge predict whether a code change will improve performance, and how does it compare with the agent’s own in-loop forecasts?

RQ2 
How well can a judge identify the best changes among multiple candidates?

RQ3 
How does prediction accuracy vary with the information available to the judge?

RQ4 
Can prediction accuracy be improved through task history, lessons learned from other repositories, the agent’s forecasts, additional reasoning, web search, ensembling, or code execution?

RQ5 
When does judging proposed changes before execution reduce the cost per successful change?

We summarize the main findings below, with detailed results and supporting evidence in Section 4.

• 
Pointwise predictions from plans exceed chance but remain modest (RQ1).
Eleven of twelve judges perform above chance, with the best reaching a within-task AUROC of 0.728. Two outperform the agent’s own forecast (0.609), which uses only the initial idea, but none outperform the agent when given the same information (Figure 3a).

• 
Pairwise selection is challenging, but code diffs help (RQ2, RQ3).
On unrelated gain–regression pairs (Figure 2), the strongest judges achieve 0.608–0.649 accuracy using plans, with two judges above chance. Diffs raise the best accuracy to 0.753, with six judges above chance. Controlling for planning order leaves plan-level results within their original intervals. Including all pairs with different outcomes, including near-ties, lowers the best accuracy to 0.575 with plans and 0.671 with diffs. A diff-swap control confirms sensitivity to code content.

• 
Judges systematically favor later changes (RQ2, RQ4).
When a later change builds on an earlier accepted improvement, the earlier change is better by construction, yet all twelve judges favor the later one more often than not (Figure 3b). Adding measured task history improves Claude Opus 5.5’s accuracy from 0.266 to 0.760, but similar gains on pairs with empty histories suggest that the improvement is not solely due to the added information.

• 
Additional feedback can help, but more reasoning and search do not (RQ4).
The agent’s written forecast improves GPT-6 Astra’s pointwise AUROC from 0.679 to 0.766. However, increased reasoning effort and web search yield no significant gains. Judge ensembles sometimes improve pointwise prediction but not selection. Judges also struggle to detect correctness failures: across three repositories, building and testing changes flags 4 of 5 broken changes, versus 3 of 5 detected by a tool-enabled judge.

• 
Judging improves efficiency only when replacement ideas are cheap (RQ5).
Based on recorded execution times, ranking five plans or diffs takes at least as much agent time per successful improvement as random selection, since all candidates must first be generated. Pointwise filtering can help when replacement ideas are cheap, but at estimated generation costs of 10–17 minutes, no gating strategy yields a statistically significant reduction.

#### Summary of Contributions.

(i) PreMortem, a benchmark of 448 agent-proposed code changes across 62 tasks with verified measured outcomes, the agent’s own pre-measurement forecasts, and controls against leakage of outcomes into the judge’s input. (ii) An evaluation protocol with within-task and chance-normalized metrics, order-balanced prompts, and task-clustered confidence intervals. (iii) An evaluation of twelve LLM judges across three query formats and four information conditions, with controls for planning order and for dependencies between changes.

### 2 Problem formulation and the PreMortem benchmark

#### 2.1 Problem formulation

A task τ consists of a code repository, an improvement goal, and a primary metric mτm_ with a known improvement direction. Each change cc comprises an idea, a plan, and an implemented diff applied to a starting code state scs_{c} (Figure 2). We measure its effect relative to this state:

| d⁡(c)=στ​(mτ​(sc⊕c)−mτ​(sc)),Δ⁡(c)=d⁡(c)|mτ​(sc)|,d(c)=_(m_(s_{c} c)-m_(s_{c})),(c)={d(c)}{|m_(s_{c})|}, |
| (1) |
where sc⊕cs_{c} c denotes the modified code and στ∈{+1,−1}_\{+1,-1\} ensures that positive values indicate improvement. The relative effect Δ⁡(c)(c) is defined when mτ​(sc)≠0m_(s_{c}) 0.

Figure 2: Unrelated and built-on changes in one agent run (illustrative values). Each change is measured against its own starting code, and an accepted change becomes the starting code of later changes. Top: a run with two accepted and two rejected changes. Bottom: the three relations between two of its changes, with the number of gain–regression pairs of each kind in PreMortem.

With threshold δ=1%=1\%, we label changes as gains if Δ⁡(c)>δ(c)>, regressions if Δ⁡(c)<−δ(c)<-, and neutral otherwise. For 137 changes with undefined relative effects, typically due to a zero baseline, we apply the same rule to d⁡(c)d(c) using an absolute threshold of 0.01. Changes failing correctness checks are labeled broken and have no measured effect. For measured changes, the binary label y⁡(c)∈{0,1}y(c)\{0,1\} indicates whether a change is a gain. We analyze broken changes separately in Section 4.4 and treat them as non-gains in an end-to-end variant (Appendix M).

Given task τ and a change representation xℓ​(c)x_{ℓ}(c) at information level ℓℓ, a judge ff makes predictions in three settings: pointwise, estimating the gain probability p^​(c)=Pr⁡(y​(c)=1){p}(c)=(y(c)=1); pairwise, estimating which of two same-task changes has the larger effect; and listwise, ranking five same-task changes by expected effect. Changes may have different starting codes because accepted improvements become the baselines for subsequent changes. We account for these differences as described in Section 2.4.

#### 2.2 Data Collection

We collect code changes generated between August and October 2026 by a proprietary autonomous research and engineering agent. For each task, the agent receives a repository, goal, and primary metric, and follows the iterative workflow in Figure 1. First, a proposer generates an idea and estimates its probability of success, while a reviewer scores its expected impact (0–10). We use both as complementary baselines (Section 3), capturing the predicted likelihood and impact of an improvement before planning or implementation. A planner then specifies an implementation plan and acceptance criteria, and an implementer produces a code patch (diff). The patch undergoes correctness checks and paired performance measurements against its starting code. If it meets the plan’s acceptance criteria, it is accepted as the starting code for subsequent changes (Figure 2).

As shown in Table 1, tasks span three domains: (i) performance engineering across nine open-source projects, including pandas, Apache Arrow, USearch, and FAISS (Douze et al., 2024); (ii) ML research from AutoResearchExam (Bespoke Labs, 2026); and (iii) GPU kernel optimization from SOL-ExecBench (Lin et al., 2026). Three models served as proposers, one per task: GPT-6 Astra generated 310 of 448 changes, with GPT-6.1 Sol and GPT-5.6 Sol generating the remainder. GPT-6 Astra and GPT-6.1 Sol also serve as external judges. Within each task, the same model performs all agent roles. To ensure label reliability, we verify outcomes against raw measurements and exclude failures attributable to the measurement harness rather than the code (Appendix A).

#### 2.3 Outcome labels, distribution, and reliability

We define gains as changes that improve the primary metric by more than 1%, matching the judges’ pointwise prediction task. By this criterion, 29% of 427 measured changes are gains. We do not use the agent’s acceptance decisions as labels because plans specify different acceptance criteria. For 137 changes with undefined relative effects, we instead use an absolute threshold of 0.01. These choices have little impact: varying the gain threshold to 0.5%, 2%, or 5% changes no judge’s plan-level AUROC by more than 0.02 on the tasks common to both labels. Using absolute effects for all AutoResearchExam changes alters only 18 of 317 labels, again shifting AUROC by at most 0.02 (Appendix A).

Table 1 and Figure 6 reveal substantial variation in gains across sources: 50% for open-source projects, 20% for AutoResearchExam, and 47% for SOL-ExecBench. To prevent judges from exploiting source-level differences, we evaluate discrimination within tasks (Section 3). Effects also cluster near zero with heavy tails: among 290 changes with defined relative effects, 130 are neutral; of the remaining 160, 71 have effects below 5% in magnitude and 27 exceed 50% (Figure 6).

We assess measurement stability through two complementary analyses. Resampling raw measurements for 141 changes yields a Cohen’s κ of 0.84 [0.77, 0.90]. Independently re-measuring 29 open-source changes on another machine preserves 79% outcome classes (κ=0.69=0.69) and the ordering of 41 of 47 gain–regression pairs. Excluding changes with effects below 5% in magnitude shifts Claude Opus 5.5’s plan-level AUROC from 0.728 to 0.737, with six judges outperforming the agent’s reviewer forecast. See Appendix Q for details.

Table 1: Composition of PreMortem. Outcome classes use the threshold δ=1%=1\% on the primary metric. “Accepted” counts changes that the agent retained under the acceptance criteria of their own plans. “Unrel.” and “Built on” count gain–regression pairs and five-change lists without and with a dependency between members (Section 2.4).

| Outcome |
| Pairs |
| Lists |
| Source |
| Tasks |
| Changes |
| Gain |
| Neutral |
| Regr. |
| Broken |
| Accepted |
| Unrel. |
| Built on |
| Unrel. |
| Built on |
| Open-source Projects |
| 13 |
| 78 |
| 39 |
| 16 |
| 17 |
| 6 |
| 11 |
| 61 |
| 6 |
| 21 |
| 4 |
| AutoResearchExam |
| 45 |
| 332 |
| 67 |
| 181 |
| 69 |
| 15 |
| 100 |
| 66 |
| 89 |
| 21 |
| 63 |
| SOL-ExecBench |
| 4 |
| 38 |
| 18 |
| 15 |
| 5 |
| 0 |
| 12 |
| 17 |
| 1 |
| 5 |
| 4 |
| Total |
| 62 |
| 448 |
| 124 |
| 212 |
| 91 |
| 21 |
| 123 |
| 144 |
| 96 |
| 47 |
| 71 |

#### 2.4 Change Types, Query Formats and Information Conditions

Same-task changes are not necessarily independent, as accepted changes become the starting code for subsequent ones. We classify a pair as built-on if the later change starts from code containing the earlier accepted change, and unrelated otherwise (Figure 2).

We evaluate judges in three formats: pointwise (score one change), pairwise (select the better of two), and listwise (rank five). Each list contains five same-task changes. For pairwise evaluation, we select within-task gain–regression pairs where measured outcomes agree with the agent’s grading (which treats accepted changes as gains). Of 2,545 within-task pairs of measured ideas, 243 are gain–regression pairs; requiring agreement with agent grading excludes 3 pairs (Appendix A). This set tests discrimination between clear gains and regressions. We also evaluate all list-member pairs with different measured effects, including near-ties (Section 4.2), and report additional pair types in Appendix P.
To control for position bias, we present each pair in both orders and each list in five balanced orders, averaging predictions across them (Appendix C).

Of the 240 gain–regression pairs, 96 are built-on; likewise, 71 of 118 lists contain at least one built-on relationship. By construction, the earlier change in each built-on pair is the gain and the later one the regression, since each pair contains exactly one of each. We analyze built-on pairs separately because agents would rarely choose between a change and its successor, and later code or diffs may reveal that the earlier change was accepted. Unless stated otherwise, pairwise and listwise analyses focus on 144 unrelated pairs and 47 unrelated lists. However, only 55 pairs and 21 lists share a starting code. Comparisons across different starting states measure improvements relative to each change’s own baseline, rather than which change to apply to a given state. We report shared-baseline comparisons, which directly address the latter question, separately in Section 4.2.

Judges receive the task description and one of four change representations (Figure 1): (i) idea alone, (ii) idea with code context, (iii) idea with plan, or (iv) idea, plan, and implemented diff. These conditions are not strictly nested: code context, drawn from files subsequently modified by the agent, appears only in (ii). The plan includes its summary, full text, kill criteria, and known conflicts. The diff includes only solution code, excluding tests, measurement scripts, and implementer-run logs (Appendices C and B). Thus, diff-level judgments concern implemented patches that could have been tested during development, rather than untested proposals. Judges never see the target change’s measured outcome; agent forecasts are supplied only in a separate condition (Section 4.4).

### 3 Experimental setup

#### Judges.

We evaluate six proprietary judges (GPT-6 Astra, GPT-6.1 Sol, Claude Opus 5.5, Claude Sonnet 5.5, Grok 4.7, and Gemini 3.7 Flash) and six open-weights judges: Kimi K3.1 Pro, Beam 1.0, and DeepSeek V4.1 Flash, served through an API, and JEV-27B System 2, JEV-27B System 1, and Clef-Flash, served locally. JEV-27B System 1 and Clef-Flash are decision models; JEV-27B System 2 is the same 27B backbone answering with generated reasoning. All reasoning models run at high reasoning effort, and all judges receive the same prompts (Appendix D).

In-Loop and Reference Baselines.
For a judge to be useful, its predictions should offer an advantage over the agent’s own estimates of success. We therefore compare the judges against two pre-measurement forecasts: the reviewer forecast, a 0–10 expected-impact score, and the proposer’s stated confidence. Both are based on the initial idea, before planning, and evaluated using the same metrics as the judges. Since plan-level judges have access to more information, differences in performance may reflect both predictive ability and additional context. To account for this, we also compare judges at the idea level and include a logistic regression baseline fitted to the reviewer’s scores (Appendix N). Additional baselines include a constant base-rate predictor for probabilistic evaluation and a heuristic that selects the later-planned change in pairwise comparisons (Appendix K).

Metrics.
For pointwise predictions, we compute AUROC within each task and average over the 32 tasks containing both gains and non-gains, to avoid confounding from task-specific gain rates. We also assess probability quality and calibration using the Brier score and expected calibration error. Pairwise accuracy is averaged over both presentation orders. For listwise predictions, we use NDCG@3 (Järvelin & Kekäläinen, 2002), normalized to 0 for an expected random ranking and 1 for a perfect ranking. Chance performance is 0.5 for AUROC and pairwise accuracy (Appendix E).

Since changes within the same task are not independent, we estimate uncertainty by resampling at the task level, and report 95% confidence intervals from task-level bootstrapping (Field & Welsh, 2007). We consider performance above chance when its confidence interval excludes the chance value. Appendix F additionally reports Holm-corrected (Holm, 1979) intersection–union tests (Berger, 1982) of whether each judge exceeds both chance and the agent’s reviewer forecast, treating the twelve judges within each query format as one comparison family. Results are robust to bootstrapping 33 repository families instead of tasks and to excluding any single family (Appendix E).

### 4 Results

In this section, we address the five research questions from Section 1 by examining prediction from implementation plans for individual and multiple changes (Sections 4.1 and 4.2), the effects of available information (Section 4.3), strategies for improving predictions (Sections 4.4 and 4.4), and their potential to reduce the agent’s cost per successful change (Section 4.5).

Figure 3: Plan-level predictions by twelve judges and the agent’s own forecasts.
Points show estimates with 95% confidence intervals (values in Tables 14 and 22).
(a) Pointwise: within-task AUROC for gain prediction.
(b) Pairwise: gain–regression selection accuracy for unrelated (filled) and built-on (open) pairs, where later changes build on earlier accepted ones.
(c) Pairwise: the same accuracy on the 27 unrelated pairs whose two changes have the same starting code and were proposed in the same batch (Section 4.2).
Dashed lines indicate chance; dotted lines show the later-planned selection heuristic, on all unrelated pairs in (b) and on the 27 pairs in (c).

#### 4.1 Pointwise prediction from the plan (RQ1)

We begin with the simplest query: given the implementation plan of a single change, can a judge estimate the probability that the change will be a gain?

Finding 1. Given implementation plans, eleven of the twelve judges distinguish gains from non-gains better than chance, achieving within-task AUROC scores ranging from 0.602 to 0.728. Two judges outperform the agent’s reviewer forecast, although the reviewer had access only to the initial idea. When restricted to the same information, no judge outperforms the reviewer.

Discrimination.
Figure 3a (values in Table 14, Appendix G) shows that most judges can predict gains from plans better than chance: eleven of twelve achieve AUROC confidence intervals above 0.5. Claude Opus 5.5 (0.728 [0.62, 0.83]) and JEV-27B System 2 (0.724 [0.63, 0.81]) perform best, although differences among judges are small relative to their confidence intervals. A more important question is whether judges improve upon the agent’s own forecasts. The reviewer’s forecast achieves 0.609, while the proposer’s stated confidence performs no better than chance (Table 14). On the same tasks, Claude Opus 5.5 and JEV-27B System 2 outperform the reviewer by 0.12 [0.03, 0.21] and 0.12 [0.04, 0.19], respectively. The remaining ten judges show no significant improvement (Appendix N). Both gains remain significant after Holm correction across twelve judges (adjusted p=0.0429p=0.0429 and 0.0108; Appendix F).

However, this advantage appears to come partly from having access to plans, which the agent’s reviewer did not see. When restricted to the idea, no judge significantly outperforms the reviewer. Even with plans, no judge outperforms a logistic regression fitted to reviewer scores (Table 35). This baseline attains 0.608 [0.49, 0.71], and Claude Opus 5.5 exceeds it by 0.12 [−-0.02, 0.26].

Finally, we test whether metadata that the agent already holds before measurement can substitute for a judge. A logistic regression (LR) classifier on such metadata (the task source, the position of the change in its run, earlier outcomes in the task, and the reviewer’s scores) achieves a within-task AUROC of only 0.543 [0.43, 0.65], compared with 0.602 to 0.728 for the judges. Adding a judge’s prediction to the LR classifier raises its AUROC for each of the four judges tested, by 0.05 to 0.08 (Table 34), indicating that the judges add information beyond this metadata.

Listwise ranking.
Judges struggle to rank multiple candidates. On unrelated lists, plan-level NDCG@3 ranges from −-0.139 to 0.231 (0 denotes random ranking), with the two GPT judges performing best (0.223 and 0.231). However, none significantly outperforms both chance and the reviewer forecast after Holm correction (Table 13). Access to code diffs improves rankings for five judges, with paired differences excluding zero (Appendix G). Two caveats matter: unlike pointwise prediction, which estimates the probability of exceeding a threshold, listwise ranking orders changes by expected improvement; moreover, changes may have different starting states. On the 21 lists sharing a starting state, the two GPT judges achieve 0.353 and 0.442 using plans (Section 4.2). We next examine the simpler task of choosing between two changes.

We provide two further analyses in the appendix: the probabilistic accuracy of the judges’ predictions, where eleven of twelve judges attain a lower Brier score than a constant base-rate prediction at the plan level (Appendix M), and the sensitivity of these results to the definition of a gain and to the set of units (Appendix F).

#### 4.2 Pairwise selection (RQ2)

Selecting among candidates is the decision an agent actually makes. We study it for pairs of changes, separately for unrelated and built-on pairs (Section 2.4).

Finding 2. Judges struggle to select the better of two unrelated changes from plans alone, achieving 0.608–0.649 accuracy on gain–regression pairs and no above-chance performance across all pairs with different effects. Code diffs improve accuracy in both settings. On built-on pairs, however, all twelve judges perform below chance, favoring later changes over earlier, successful ones.

Unrelated pairs.
Using plans, the five strongest proprietary judges achieve 0.608–0.649 accuracy on unrelated gain–regression pairs (Figure 3, Table 14), although three have confidence intervals overlapping chance and all open-weights judges perform at chance. With code diffs, GPT-6 Astra reaches 0.753 [0.68, 0.84], outperforming the agent’s stated confidence (Appendix N). The improvement from diffs is significant for four judges (Table 16).

Performance drops when including all pairs of list members with different measured effects, including near-ties: across 462 pairs from 47 unrelated lists, plan-level accuracy ranges from 0.514 to 0.575, with no judge significantly above chance. Diffs improve performance, with the best judge reaching 0.671 [0.58, 0.75] and four judges exceeding chance (Appendix J).

Impact of order.
The agent’s success rate tends to improve over a run: in 104 of 144 unrelated pairs, the gain was planned later, so a heuristic that always selects the later-planned change achieves 0.722 [0.59, 0.85] (dotted line in Figure 3b). Judges do not see planning times, but they also tend to favor later changes, with the five strongest selecting them in 53%–63% of unrelated pairs. This tendency does not explain their accuracy: when pairs with the gain planned later and pairs with the gain planned earlier are weighted equally, no plan-level judge’s accuracy changes significantly (Appendix K).

Decision-relevant subsets.
The pairs above compare changes that may start from different starting points and may have been proposed at different times. In practice, the decision an agent actually faces is which of the candidates to try next on the same code base. We therefore examine three subsets of the 144 unrelated pairs (Figure 2): the 55 pairs whose two changes have the same starting code; the 74 pairs whose two ideas were proposed in the same batch (the agent proposes several ideas at a time, before it implements them); and the 27 pairs that meet both conditions (Figure 3c; all values in Table 22, Appendix J). The two conditions are distinct: only 27 of the 74 same-batch pairs also have the same starting code. On the same-batch pairs, only GPT-6 Astra’s confidence interval excludes chance, both with plans (0.689 [0.53, 0.79]) and with diffs (0.723 [0.60, 0.78]), while the agent’s stated confidence (0.655) exceeds eleven of twelve plan-level judges. On the same-starting-code pairs, every judge’s plan-level accuracy is higher than on all 144 unrelated pairs, with four exceeding chance (GPT-6 Astra: 0.691 [0.55, 0.85]), compared with nine using diffs. However, these gains may reflect ordering bias: the gain was planned later in 42 of 55 pairs, and selecting the later-planned change (0.764 [0.64, 0.88]) outperforms every plan-level judge. On the pairs that meet both conditions, seven plan-level judges exceed chance (GPT-6 Astra and Grok 4.7: 0.741), while the later-planned heuristic achieves 0.704 [0.50, 0.89] and both agent forecasts remain at chance (0.574 and 0.500). This subset spans only eight tasks. Finally, on the 21 lists whose five changes have the same starting code, plan-level NDCG@3 is 0.353 and 0.442 for the two GPT judges, versus 0.223 and 0.231 on unrelated lists (Appendix J).

Sibling sets. The pairs that meet both conditions are the closest to an agent’s actual choice, but there are only 27 of them. We therefore collected this setting directly. On ten tasks, we ran the agent so that each round proposes five to eight ideas from one fixed starting code, plans all of them before implementing any, and measures every implemented change against that same starting code; we call the ideas of one round a sibling set. The resulting 75 sibling sets contain 106 pairs of siblings whose measured effects differ by at least two percentage points. On these pairs, the later-planned rule is at chance (0.528), and eleven of the twelve judges select the better of two siblings above chance from the plan (0.594–0.736). The diff adds nothing for the two strongest judges, and the agent’s reviewer forecast (0.675) is close to the best judge (Appendix L).

Built-on pairs.
On built-on pairs, judges’ preference for later changes becomes a liability: by construction, the later change is a regression (Section 2.4), so always selecting the earlier change would achieve perfect accuracy. Yet all twelve judges score below chance (0.141–0.365), with ten confidence intervals excluding 0.5 (Figure 3b, Table 14). They favor the later change in 64%–86% of pairs, even more often than in unrelated pairs. Crucially, the prompts reveal neither the dependency between changes nor their distinct starting states. Indeed, changes built on accepted changes are less likely to improve performance (21% vs. 37%). Missing code-state information may therefore contribute to this failure. Consistent with this explanation, the agent’s confidence achieves 0.827 accuracy when the earlier change’s outcome was known before proposing the later one (75 pairs), versus 0.643 otherwise (21 pairs; Appendix S).

Task history.
To test whether task-state information is useful, we provide three judges the outcomes that the task had measured before the earlier member of each pair was planned; this history never contains the outcome of either member. On built-on pairs, Claude Opus 5.5 improves from 0.266 to 0.760 [0.61, 0.85], while both GPT judges reach chance (0.490 and 0.500; Figure 5). However, comparable or larger gains occur on 9 pairs with empty histories (Table 54), weakening the explanation that added information drives the improvement. For single changes, history reduces Claude Opus 5.5’s plan-level AUROC from 0.728 to 0.661 (−-0.07 [−-0.12, −-0.02]; Table 56). This drop persists after controlling for the accompanying 80% interval request: interval-only AUROC is 0.732, exceeding the history arm by −-0.07 [−-0.13, −-0.02]. Neither GPT judge shows a significant difference. History slightly improves Brier scores for all three judges (Table 53), suggesting better probability calibration despite worse ranking for Claude Opus 5.5.

#### 4.3 Effect of the information condition (RQ3)

Figure 4 reports the performance under each information condition for both prediction tasks.

Finding 3. Plans yield the largest gains in pointwise prediction, while diffs yield the largest gains in pairwise accuracy on unrelated pairs. Judges’ predictions are sensitive to diff content.

Figure 4: Performance under each information condition. (a) Pointwise within-task AUROC. (b) Pairwise accuracy on unrelated pairs. Thin lines show individual judges and thick lines the mean of each group; dashed and dotted lines mark chance and the agent’s reviewer forecast. The idea + code condition is not contained in the plan and diff conditions.

For pointwise prediction, the plan provides the largest gain: mean AUROC across proprietary judges rises from 0.58 with the idea to 0.69 with the plan, with significant paired improvements for eight of twelve judges. Adding the diff barely changes the mean (0.70; Table 16). For pairwise comparisons of unrelated changes, however, the largest gain comes from the diff (Section 4.2), although it adds no benefit for the two strongest judges on sibling sets (Appendix L).

To test whether judges use the diff’s content rather than merely its presence, we replace each diff with one from another change on the same task, keeping the original idea and plan. Where substitutions are available, GPT-6 Astra’s pairwise accuracy drops from 0.746 to 0.379, below its plan-level accuracy, and its predictions track the substituted diff’s outcome (Appendix H).

#### 4.4 Prompt-level interventions and detecting correctness failures (RQ4)

Because plans are available before implementation, they offer a natural opportunity to improve predictions. We test whether judgments benefit from cross-repository lessons, agent forecasts, higher reasoning effort, web search, or ensembling. We also examine whether judges can detect correctness failures before measurement.

Finding 4. Lessons distilled from other repositories improve listwise ranking for both judges tested and pairwise selection for one, on a test split with pairs from 7 tasks and lists from 6. The agent’s forecast improves pointwise prediction for one of the two judges. In the configurations tested, higher reasoning effort and optional web search give no improvement whose interval excludes zero, and panels of judges help pointwise prediction in some configurations but never pairwise selection.

Figure 5: Change in pairwise accuracy under modifications of the plan-level prompt, on unrelated pairs unless noted, with 95% task-cluster bootstrap intervals. ∗*: the interval excludes zero. The first row compares plan + diff with the plan alone. Claude Opus 5.5 was included in the first three comparisons only. Values are in Table 39.

Lessons from other repositories and agent forecasts.
Using measured outcomes from the dev split, GPT-6 Astra distilled 24 lessons, including that most changes fail to improve performance and that aggressively optimizing surrogate objectives can be a warning sign (Appendix T). Adding these lessons to test-split prompts from disjoint repositories changes pairwise accuracy for GPT-6.1 Sol by 0.16 [0.10, 0.22] and GPT-6 Astra by 0.09 [−-0.09, 0.25], and improves listwise NDCG@3 for both (0.18 [0.06, 0.29] and 0.17 [0.05, 0.28]; Table 58). The pairwise test set spans 7 tasks, none open-source. Since some lessons capture agent-specific outcomes rather than general principles, these results suggest that knowledge about this agent transfers across repositories.

Adding to each change the expected impacts that the proposing agent wrote with its idea raises pointwise AUROC for GPT-6 Astra from 0.679 to 0.766 (0.09 [0.03, 0.17]) and for GPT-6.1 Sol from 0.688 to 0.725 (0.04 [−-0.01, 0.09]), with both outperforming the reviewer forecast alone. However, it improves neither pairwise accuracy (−-0.01 [−-0.07, 0.07] and 0.04 [−-0.02, 0.11]) nor listwise ranking (Table 36), and has no meaningful effect on GPT-6 Astra’s AUROC for sibling sets (−-0.01 [−-0.08, 0.05]; Appendix L). Thus, prior lessons help compare candidates, while agent forecasts provide complementary information for predicting individual outcomes.

Reasoning effort, web search, and ensembling. Raising the reasoning effort of the two GPT judges from low to extra high changes pairwise accuracy by only 0.02 [−-0.06, 0.08] and 0.05 [−-0.03, 0.09], and offering them unrestricted web search changes it by 0.05 [−-0.01, 0.11] and 0.05 [0.00, 0.12] (Figure 5). Averaging the pairwise choices of all twelve judges scores below GPT-6 Astra alone, and panels of judges selected on other repositories help only pointwise prediction, in some configurations (Appendix O).

Finding 5. Prompt-only judges cannot reliably detect correctness failures. Across three repositories, building the code and running repository tests without a model flags 4 of 5 broken changes, compared with 3 of 5 for a tool-using judge.

Detecting correctness failures.
Beyond predicting performance, agents must identify code changes that fail correctness checks before measurement, and predicting these failures would help agents avoid wasted experiments. Prompt-only judges barely distinguish broken from working changes within a task: across twelve judges and three information conditions, only one confidence interval excludes chance (Beam 1.0 with the diff; Appendix P). We therefore gave GPT-6.1 Sol access to each change’s code and tools to build and test it, but no network or benchmark access. Across three repositories that build offline, it flags 3 of 5 broken changes (exact 95% CI: [15%, 95%]) and 1 of 23 working changes, whereas the same model flags none from prompts alone.

However, simply building the code and running repository tests with a fixed command, without any model, flags 4 of 5 broken changes [28%, 99%] and 2 of 23 working changes, agreeing with the tool-using judge on 26 of 28 changes (Table 59). Both miss one broken change whose failure is not covered by the repository tests. An audit found no outcome-related files among those read by the judge, ruling out that source of outcome leakage. Thus, for these five broken changes across three repositories, executing tests detects failures that prompt-based judgments miss, with little apparent benefit from the judge itself. The tool-using judge takes a median of 92 seconds per change.

#### 4.5 Cost–benefit analysis (RQ5)

Although judges show predictive ability, their practical value depends on whether better decisions justify the cost of producing the information they need.

Finding 6. Ranking ideas roughly breaks even, while ranking five plans or diffs costs at least as much agent time per gain as random selection. Pointwise gating reduces time per gain only when replacement ideas are cheap to generate.

Ranking candidates.
An agent can rank ideas, plans, or implemented diffs and pursue only the top candidate. Although ranking improves the chance of a gain (Table 2), preparing five plans or diffs incurs substantial costs. Using the agent’s recorded median stage times, neither strategy reduces time per gain relative to random selection on any of the three sources. Ranking ideas, which are cheaper to generate, breaks even or yields modest savings (Appendix R). We estimate time per gain by dividing each policy’s summed median stage costs by its gain rate, measured over 21, 21, and 5 lists. Since measurement is relatively cheap (7.4–18.2 minutes per change; Table 52), judging may be more valuable when measurement dominates the cost of experimentation.

Table 2: Selection policies for one of five candidates, with GPT-6 Astra as the judge, pooled over the 47 unrelated lists of the three sources. Minutes: the agent’s median wall time per decision, averaged over the lists. Gain: the share of lists in which the retained change is a gain (for “all five”, in which at least one change is). Per gain: minutes per decision that yields a gain, computed before rounding. Gain rates carry no intervals. Table 50 (Appendix R) gives the values for each source.

| Policy |
| Minutes |
| Gain |
| Per gain |
| One at random |
| 33 |
| 28% |
| 117 |
| Judge ideas, build the top one |
| 36 |
| 32% |
| 112 |
| Judge plans, build the top one |
| 90 |
| 34% |
| 265 |
| Build all five, judge diffs, measure the top |
| 117 |
| 43% |
| 275 |
| Build and measure all five |
| 165 |
| 66% |
| 249 |
Gating single candidates.
Alternatively, an agent can score each candidate and reject it before paying for later stages. We evaluate idea-, plan-, and diff-level gates over 448 changes, using recorded stage times, judge latency, and thresholds selected on other repository families (Table 51). The benefit depends strongly on idea-generation cost. Using estimates from research-run span durations (10–17 minutes per idea), no gate significantly reduces pooled time per gain. The best, using the agent’s reviewer forecast at the idea stage, achieves 183 versus 209 minutes per gain without gating (−-25 [−-76, 11]). Plan and diff gates reject few candidates while incurring judgment costs on every attempt. With shorter wall-clock estimates (2–4 minutes per idea), however, idea gates using the agent’s confidence or GPT-6.1 Sol significantly reduce time per gain by 6060 minutes (95%95\% CI: [8,112][8,112]) and 5757 minutes ([1,110][1,110]), respectively. Treating ideas as free makes the best gate reject roughly 95% of candidates, implicitly assuming an unlimited supply. Thus, gating pays off only when generating replacements is cheap relative to implementing and measuring them.

### 5 Discussion

We first consider what the results imply for the design of agents, then why prediction before implementation is difficult, and finally what limits the study.

#### Implications for agent design.

Our results show where a judge is and is not informative. A probability elicited from the plan carries signal about whether a change will be a gain, and its Brier score is lower at the plan level than at the diff level (Appendix M); for one of the two judges tested, discrimination improves further on the benchmark, though not on sibling sets, when the judge is shown the agent’s written forecast. Selection among candidates depends on how the candidates arise. On the benchmark’s unrelated pairs it is weak from plans, not distinguishable from chance on all pairs of list members whose measured effects differ, and stronger once the code exists. On sibling sets, which the agent proposes together from one starting code, eleven of the twelve judges select above chance from the plan, and the diff adds nothing for the two strongest (Appendix L). To detect correctness failures, an agent should run the tests; a judge that only reads a change does not detect them, and a judge that runs the tests detects no more than the tests alone. Whether gating candidates on a judge’s probability saves time depends on the cost of a replacement idea. Adding a history section reduced the built-on error in the three judges tested, but it lowered the pointwise ranking of one judge, so we do not recommend it as it stands.

#### Why pre-implementation prediction is difficult.

These implications follow from where the predictive signal appears. From the idea alone, judges are only slightly above chance; most of the predictive signal arrives with the plan and the code, and in the configurations we tested neither additional reasoning nor optional web search at the plan level added to it. For the built-on error, one hypothesis is that the judges lack information about the current state of the code base: a plan reads the same whether it extends a weak starting point or one that has already absorbed the easy gains. The agent, which had observed the earlier results, made this error less often.

#### Limitations.

Scope. All changes come from one agent with proposers from a single model family, and 332 of the 448 changes come from AutoResearchExam (per-source results in Appendix J). Two judges share a model with the proposers. Labels. Most AutoResearchExam outcomes rest on a single measurement, and single-sample timing measurements can vary by more than the 1% threshold (Appendix Q); varying the threshold from 0.5% to 5% changes no judge’s plan-level AUROC by more than 0.02. Units. Intervals resample between 11 and 32 tasks. Pairs contrast a gain with a regression, and members of a pair may differ in starting code; Section 4.2 reports the pairs with a shared starting state, and Appendix L sets collected from one starting code. Interventions. The history, lessons, forecast, effort, and search studies cover two or three judges each, and the correctness study covers three repositories. Cost. The cost analyses are calculations on recorded times; measuring how a judge changes an agent’s search requires placing the judge inside the loop, as in Zheng et al. (2026) and Foster et al. (2026), which we leave to future work.

### 6 Related work

#### Predicting research and experimental outcomes.

Si et al. (2024) compare research ideas generated by LLMs and by humans through expert review, and LLMs have been used to forecast future events (Halawi et al., 2024) and benchmark scores from textual descriptions of an experiment (Park et al., 2025). Closest to our work, Wen et al. (2025) ask models which of two research ideas performs better and find that off-the-shelf models are near chance whereas a fine-tuned model with paper retrieval is substantially more accurate. Zheng et al. (2026) predict which of two machine-learning solutions will score higher before either is executed and use this predictor inside an agent. Foster et al. (2026) build research preference models from frozen pretrained LLMs, in an inference-only and an agentic variant, and integrate them into an agent’s search. Our PreMortem differs in what is predicted and in what is varied: each candidate is a concrete change to one code base with a measured effect relative to its own starting code, the tasks include performance engineering and GPU kernels, the judge’s input ranges from the idea to the implemented diff, the agent’s own forecasts serve as baselines, and changes that build on one another are analyzed separately. Like the inference-only models of Foster et al. (2026), our judges are used without task-specific training; the additions we test are in-context ones, namely the task’s measured history, lessons distilled from other repositories, and the agent’s written forecast. Unlike Zheng et al. (2026) and Foster et al. (2026), we evaluate the judges offline on recorded runs.

#### LLMs as judges and verifiers.

LLMs are widely used to evaluate model outputs (Zheng et al., 2023), with known biases for particular positions (Wang et al., 2023) and for their own outputs (Panickssery et al., 2024). In document ranking they rank lists (Sun et al., 2023), compare pairs (Qin et al., 2023), or score items individually, and aggregating over shuffled orders reduces position effects (Tang et al., 2023). For code, verifiers that read a candidate patch without executing it and verifiers that execute tests have complementary strengths (Jain et al., 2025), and continuous scores derived from token probabilities improve selection among candidates (Kwok et al., 2026). We compare the three query formats on the same candidates and present every list and pair in balanced orders. Two of our judges are decision models, which return a probability for each option from a single forward pass rather than from generated text (AutoTrust AI, 2026; Cloudflare, 2026).

#### Agents that modify code.

Coding agents resolve repository issues (Jimenez et al., 2023) and optimize program performance (Shypula et al., 2023). Research agents generate many candidate changes and select among them by measurement (Lu et al., 2024; Jiang et al., 2025). PreMortem quantifies how much of that measurement a judge could anticipate.

### 7 Conclusion

We introduced PreMortem to test whether language models can predict the measured outcome of agent-proposed code changes before the changes are measured. From the plan, most judges predict gains better than chance, and the best exceed the proposing agent’s idea-level forecast, an advantage that we observe only when the judge has the plan. On the benchmark’s unrelated pairs, selecting between candidates is weak from plans, where it is not distinguishable from chance on all pairs of list members whose measured effects differ, and stronger once the implemented code is available; on sibling sets proposed together from one starting code, eleven of the twelve judges select the better change above chance from the plan. On pairs in which a later change builds on an earlier accepted one, judges prefer the later change; a history section in the prompt reduces this. In a cost calculation on the recorded runs, ranking five candidates does not lower an agent’s cost per successful change, and gating single candidates lowers it only if replacement ideas are cheap. Whether a judge lowers that cost inside an agent’s loop is the main direction for future work.

#### AI use statement

The language models evaluated as judges are the subject of this study. The code changes in the benchmark were proposed, planned, and implemented by an autonomous agent built on language models (Section 2). An AI coding assistant was used to implement the evaluation and analysis code, to run the experiments, and to draft the text. The authors reviewed the code, the analyses, and the text, and take responsibility for the content.

#### Ethics statement

The benchmark contains code changes to open-source repositories and to public benchmark tasks, together with measurements that the agent recorded on its own hardware. It contains no personal data and involved no human subjects. Patches inherit the licenses of the projects they modify.

#### Reproducibility statement

Section 2 and Appendices A and B describe the construction of the benchmark and the leakage controls, and Table 6 lists every open-source repository with its starting commits and license. Appendix C gives the prompt templates, Appendix D the model identifiers and settings of the judges, and Appendix E the metrics. All bootstrap and permutation procedures use fixed seeds, and every reported number is computed from the stored answers by scripts in the released code.
