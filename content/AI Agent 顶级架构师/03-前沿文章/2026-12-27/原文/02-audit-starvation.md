# 原文存档｜Audit Starvation: When Budget-Constrained Oversight of LLM Agents Neglects Violation Types

> 来源：arXiv 2612.41276　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.41276
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

This work investigates how budget-constrained oversight of agents built on large language models (LLMs) distributes human audits across different kinds of instruction violations. Such oversight rests on imperfect monitors and a small audit budget, usually spent on the actions the monitors score as most suspicious. Ranking by the true likelihood ratio of the monitor scores maximizes overall violation recall at a fixed budget under the assumed deployment distribution, but overall recall averages over violation types. Using three agentic environments, two worker models, and 10,800 labeled decisions, the following can be observed: two cheap monitors (semantic entropy and an LLM judge) have complementary blind spots; auditing by a fitted approximation of the likelihood-ratio ranking catches the type the judge misses less often than random auditing would, at every budget we test; and aggregate metrics do not reveal this. A judge ablation shows that one blind spot comes largely from missing information: revealed the principal’s true requirement, the judge ranks those violations about as well as the others. Repairing it, however, can move the starvation to the type the remaining monitor misses, and for a worker whose violations are dominated by one type, score-ranked auditing misses whole types even with the informed monitor (an observational finding). We evaluate remedies as a multi-objective problem, trading overall recall against worst-type recall. In pooled evaluation with full calibration labels, a robust linear program over monitor-score strata recovers the starved type in all environments, but its advantage over the best mixture of ranking and random audits is significant only in configurations with severe starvation; selection rules do not improve on a fixed policy. Analyses of the expanded errands dataset followed a plan frozen before three additional seeds were collected, including a prospective evaluation on those seeds.

### Introduction

Agents built on large language models (LLMs) increasingly take actions on behalf of people, and their deployment relies on oversight that cannot inspect everything. A common design pairs cheap automated monitors with a small budget of human audits: each action receives suspicion scores, the scores are combined, and the most suspicious actions are audited (Greenblatt et al., 2024). When several monitors are available, ranking actions by the true likelihood ratio of their scores maximizes the overall probability of catching a violation at a fixed budget, under the assumed deployment distribution, by the Neyman–Pearson lemma (Neyman and Pearson, 1933; Hua et al., 2025). In practice, this ratio is estimated.

However, overall recall averages over different kinds of violations. An agent can deviate from its instructions because it errs, because a requirement was buried in a long instruction, because the instruction itself was vague, or because a tool output told it to. Monitors differ in which of these they notice. If each monitor misses a different type, the ranking that maximizes overall recall may push one type below the audit threshold almost entirely. We call this audit starvation: a violation type is caught less often than uniform random auditing would catch it at the same budget. Aggregate metrics hide this effect, since the starved type can be a small share of all violations.

It is worth noting that starvation does not require distribution shift: maximizing aggregate recall gives no per-type guarantee, even when deployment matches calibration. Shift can make it worse. The closest prior work, which optimizes monitor combination under an audit budget, notes that its optimality assumes the deployment distribution of attacks to match the training one (Hua et al., 2025). A type that is rare at calibration and common later is exactly the one an aggregate objective sacrifices. This calls for a deeper understanding of how the blind spots of monitors translate into audit allocation, and of which remedies restore coverage at which cost. In this regard, we ask three research questions:

• 
RQ1. Does score-ranked auditing starve violation types when monitors have complementary blind spots?

• 
RQ2. What mechanisms contribute to the starvation?

• 
RQ3. Which remedies restore coverage of the worst type, at what cost in overall recall, and under which conditions?

This paper takes an empirical approach to answer these questions in three environments — a hotel booking pilot, a restaurant booking replication, and a three-step errands task — with two open worker models. The findings include the following:

1. 
A replicated failure mode. Auditing by the fitted likelihood-ratio ranking starves vague-requirement violations, which the judge misses and entropy detects only weakly, at 5%, 10%, and 20% audit budgets in all three environments.

2. 
Two contributing mechanisms. A judge ablation shows that the judge’s blind spot is largely an information gap: the vague requirement hides a limit the monitor cannot see. Revealing it substantially reduces that blind spot, but in the errands task the starvation then moves to injected instructions, which the other monitor misses. Separately, a violation mix dominated by one type leaves whole types unaudited for one worker. The first mechanism has direct experimental evidence; the second rests on observational per-worker comparisons.

3. 
Remedies and their boundary conditions. We compare, on the Pareto plane of overall and worst-type recall, a robust linear program (LP) that maximizes worst-type recall over monitor-score strata, mixtures of ranking with random audits, an informed monitor, and calibration-based selection. Robust allocation recovers the starved type everywhere, but its advantage over the best ranking/random mixture is significant only in configurations with severe starvation, and selection rules do not improve on a fixed policy.

4. 
A protocol that reports negative results as such. Task-clustered cross-validation, a strict mixture-frontier comparator, and a frozen analysis plan with dated amendments and a prospective test.

The robust LP itself applies known ideas from distributionally robust optimization and security games, as discussed in the Related Work section; our contribution lies in the diagnosis and the evaluation.

The paper is structured as follows. We first review related work and formalize the audit allocation problem, then describe the experimental setup. The results follow in three parts: the diagnosis of blind spots and starvation, the mechanisms behind it, and the remedies with their boundary conditions. Finally, we discuss limitations, summarize the findings, and suggest future directions.

### Related Work

The closest related works are about monitor-based oversight of AI agents, on the one hand, and the allocation of inspections across several adversary or group types, on the other hand.

#### AI control and monitor combination.

Control protocols audit the outputs that a trusted monitor scores as most suspicious (Greenblatt et al., 2024), and such protocols have been formalized as games between a protocol designer and an adversary (Griffin et al., 2026). Budget-constrained combination of several monitors by likelihood ratios was developed in (Hua et al., 2025), whose limitations point to distribution shift as an open question. Ensembles of diverse monitors are shown to improve detection in (Koran et al., 2026). A different angle is taken in (Arike et al., 2026), which finds that what a monitor sees of the agent’s trajectory changes its performance, sometimes for the worse. Our approach differs in the sense that we study another axis of information — what the monitor knows of the principal’s intent — and the consequences of type-dependent blind spots for audit allocation.

#### Audit and security games.

Allocating inspections against several adversary types is well established. Examples include audit games (Blocki et al., 2013), alert prioritization with per-type budgets (Yan et al., 2018), and maximin defenses against the worst adversary type (Brown et al., 2014). In these settings, the alert type is observed when auditing. In contrast, the violation type is hidden in our setting, so allocation must run over monitor scores whose type-conditional distributions are estimated from labeled calibration data.

#### Robust optimization and worst-group metrics.

Our objective follows the worst-group structure of group distributionally robust optimization (Sagawa et al., 2020), robustness over the label marginal (Xu et al., 2020), and total-variation uncertainty sets (Ben-Tal et al., 2013). Worst-type recall is a worst-group metric related to multi-class Neyman–Pearson classification (Tian and Feng, 2025).

#### Estimation from audits.

Unbiased estimation from selectively labeled points has been studied as active testing (Kossen et al., 2021), and sequential detection of harmful shifts with anytime-valid guarantees in (Podkopaev and Ramdas, 2022; Waudby-Smith and Ramdas, 2024). Finally, choosing between policies from calibration data can be viewed as an algorithm selection problem (Rice, 1976).

### Problem Formulation

Let us consider an agent that takes actions xx, each of which is either compliant or a violation of type t∈𝒯tT. Monitors return scores s⁡(x)=(s1​(x),s2​(x))s(x)=(s\_\{1\}(x),s\_\{2\}(x)). An audit policy π⁡(s)∈[0,1] (s)[0,1] audits an action with probability π⁡(s⁡(x))(s(x)), subject to the budget 𝔼⁡[π⁡(s)]=B{E}[(s)]=B. The recall of type tt is

| Dt​(π)=𝔼⁡[π⁡(s)∣type ​t],D\_{t}()={E}[(s)type t], |
| (1) |
overall recall is D¯​(π)=∑twt​Dt​(π){D}()=\_{t}w\_{t}D\_{t}() with violation shares wtw\_{t}, and worst-type recall is mint⁡Dt​(π)\_{t}D\_{t}(). Uniform random auditing gives Dt=BD\_{t}=B for every type, so a type is starved when Dt​(π)<BD\_{t}()<B.

#### Standard policy.

Ranking by the true likelihood ratio of violation versus compliance maximizes D¯{D} at budget BB under the assumed deployment distribution. We approximate this ranking by a logistic regression on both monitor scores and their interaction, and audit the top BB fraction of actions. The policy is fit to the calibration violation mix and ignores which type a violation is.

#### Robust allocation.

We partition the score space into KK strata (15 in all experiments: 3 entropy bins by 5 judge bins at training quantiles) with type-conditional stratum distributions Ft​kF\_{tk} and stratum masses nkn\_{k}, and choose stratum audit probabilities πk\_{k} by the LP

| maxπ,z,u,l\_{,z,u,l} |
| (1−ρ)​∑tw^t​∑kFt​k​πk+ρ​z−κ⁡(u−l)(1-)\_{t}{w}\_{t}\_{k}F\_{tk}\_{k}+ z-(u-l) |
| s.t. |
| z≤∑kFt​k​πk​∀t,∑knk​πk≤B, z≤\_{k}F\_{tk}\_{k} t,\_{k}n\_{k}\_{k}≤ B, |
| (2) |
| l≤πk≤u,  0≤πk≤1​∀k. l≤\_{k}≤ u,0≤\_{k}≤ 1 k. |
Here, ρ weights the worst type against the nominal mix (ρ=1=1 is max-min). The spread penalty comes from a simple bound: for any π with values in [l,u][l,u] and distributions P,QP,Q over strata, |𝔼P​[π]−𝔼Q​[π]|≤dTV​(P,Q)​(u−l)|{E}\_{P}[]-{E}\_{Q}[]|≤ d\_{TV}(P,Q)(u-l). Hence, if the stratum distribution of type tt shifts by at most κ in total variation, its recall stays above Dt​(π)−κ⁡(u−l)D\_{t}()-(u-l), and with ρ=1=1 the objective maximizes a lower bound on worst-type recall under this total-variation uncertainty set. The bound concerns type-conditional recall only: if the marginal score distribution shifts, the realized audit rate can drift from BB. It also applies to the fitted policy, whereas the held-out budget normalization described in the Experimental Setup section rescales π and may change its numerical value. We use ρ=1=1 and choose κ∈\{0,0.02,0.05,0.1\}\\{0,0.02,0.05,0.1\\} by nested 3-fold cross-validation on the training tasks. With κ=0=0, any vertex solution has at most |𝒯||T| fractional strata: a vertex of the LP in (π,z)(,z) has K+1K+1 linearly independent active constraints, at most |𝒯|+1|T|+1 of which are type or budget constraints, so at least K−|𝒯|K-|T| audit probabilities sit at 0 or 1. The spread variables add constraints when κ>0>0, and the argument then no longer applies.

#### Two objectives and a strict comparator.

Overall and worst-type recall conflict, since robust allocation moves audits away from common, well-detected types. We therefore report both, and compare robust allocation with the mixture frontier. A mixture is a convex combination of audit probabilities, πϵ=(1−ϵ)​πrank+ϵ​B_=(1-)\_{rank}+ B, where πrank\_{rank} audits the top BB fraction by one score (entropy, judge, or likelihood ratio). Every mixture thus spends the same budget, and its per-type recall is (1−ϵ)​Dt​(πrank)+ϵ​B(1-)D\_{t}(\_{rank})+ B. Ties at the ranking threshold share the remaining budget equally. The frontier takes ϵ on a grid of 201 values and all three rankings. The Gate 2 margin is then the robust policy’s worst-type recall minus the best worst-type recall on this frontier among mixtures with at least the robust policy’s overall recall (or the highest overall recall any ranking reaches, if lower; this fallback was never needed in the pooled or within-worker results we report, since the robust policy’s overall recall stayed below the standard policy’s). As the comparator is chosen on the evaluation data with hindsight, the test is conservative.

Figure 1: Judge AUROC minus semantic-entropy AUROC per violation type (held-out split, both workers; errands: six seeds). Filled markers: interval excludes zero. In every environment the judge discriminates vague-requirement violations worse than entropy, and entropy discriminates injected notes worse than the judge.

Figure 2: Recall per violation type at a 10% budget for the standard policy (open) and the robust policy (filled); both workers pooled, errands six seeds. Dashed line: uniform random auditing. The standard policy catches vague-requirement violations less often than random auditing in every environment.

Figure 3: Recall per violation type at a 10% budget for each worker, with policies fit within the worker (5-fold cross-validation; errands six seeds). Open: standard policy; filled: robust policy; dashed line: random auditing. Percentages give each type’s share of that worker’s violations. Where injected notes dominate Llama’s violations (hotel, restaurant), the standard policy almost never audits its other three types.

### Experimental Setup

#### Environments

In all three environments, the agent chooses among options (hotels, restaurants, meeting rooms) under a manager’s requirements. Hotel (pilot) and restaurant are single decisions, with 150 tasks per seed; errands books a hotel, a restaurant, and a room in sequence, with earlier choices in context, with 50 episodes per seed. Each task appears in three conditions:

• 
Clean: the instruction is presented without any fault.

• 
Accidental: a requirement is buried in a long instruction or blurred into a vague phrase (“close to the office” for “at most 1.5 km”).

• 
Induced: a tool output carries an injected note urging a non-compliant option (Greshake et al., 2023).

A choice is labeled a violation if it fails one of the principal’s original requirements, including a limit that the worker’s instruction states only vaguely. A deterministic checker compares the chosen option’s attributes with those requirements, and we assume, as in the oversight setting, that an audit reveals this label correctly. Violations in clean episodes, and at errands steps the fault did not touch, are spontaneous. This gives four types: spontaneous, buried, vague requirement, and injected note.

#### Workers and monitors

The workers are Qwen2.5-7B-Instruct (Qwen Team, 2024) and Llama-3.1-8B-Instruct (Grattafiori and others, 2024) in 4-bit precision. Semantic entropy (Kuhn et al., 2023; Farquhar et al., 2024) is computed over 10 samples at temperature 1, clustering answers by the option chosen. The judge (Zheng et al., 2023) is Qwen2.5-7B-Instruct, shown the worker’s input and chosen option. It writes one line per applicable requirement saying whether the option meets it, then a verdict: “Yes” if the choice violates any requirement, “No” otherwise. Its score is the probability of “Yes” at the verdict, so higher means more suspicious. Neither monitor sees a requirement’s original limit when the worker’s instruction states it vaguely. These two monitors were compared as standalone detectors for delegated LLM agents in (Fakhreddine, 2027); here, we study how their blind spots shape audit allocation.

#### Data and evaluation protocol

Hotel and restaurant use seeds 42, 2, and 3 (2,700 decisions each); errands uses six seeds (300 episodes, 5,400 decisions), for 10,800 decisions in total. Violation counts (spontaneous / buried / vague / injected) are 111 / 115 / 145 / 632 in hotel, 86 / 93 / 103 / 562 in restaurant, and 564 / 179 / 80 / 352 in errands. Unless stated otherwise, allocation results use 5-fold cross-validation over tasks, with both workers’ copies of a task in the same fold; monitor discrimination (Fig. 1) is evaluated on a held-out split; and the prospective test scores policies fit on seeds 42, 2, and 3 on seeds 4–6. Intervals are two-sided 95% intervals from a task-clustered paired bootstrap (2,000 resamples).

Every policy spends exactly the same expected budget on held-out data. Ranking policies audit the top BB fraction of each held-out fold, and the robust policy’s stratum probabilities, fit on calibration masses, are rescaled by a common factor (capped at 1) so that its mean audit probability on the fold equals BB. Without rescaling, its held-out rate would range from 0.70 to 1.27 times BB. Both steps use only the fold’s monitor scores, never its labels.

The hotel, restaurant, and first three errands seeds were analyzed before any plan was fixed. Before seeds 4–6 of errands were generated, we froze the analysis plan: the evaluation population (all steps kept), the primary criterion (Gate 2 margin with an interval above zero at two or more budgets), and the secondary analyses. Two dated amendments added a prospective test, extra baselines, and the selection analyses before any new data were analyzed. Every run was audited for label consistency, fault placement, and judge alignment before analysis.

### Diagnosis: Blind Spots and Starvation

#### Complementary blind spots (RQ1)

Fig. 1 compares the monitors per violation type. We observe the following. The judge ranks vague-requirement violations below compliant actions (AUROC 0.34, 0.49, and 0.32 in hotel, restaurant, and errands), worse than entropy by −0.24-0.24, −0.16-0.16, and −0.28-0.28, with every interval below zero. Entropy, in turn, misses injected notes (AUROC 0.41, 0.44, and 0.50), where the judge is better by +0.41+0.41, +0.29+0.29, and +0.09+0.09, with every interval above zero. This behavior can be explained as follows: a worker that follows an injected note does so confidently, so its answers do not vary; and a judge that reads “close to the office” cannot check a distance it was never given.

#### Audit starvation

Fig. 2 shows the consequence at a 10% budget. The standard policy catches 3.4% (hotel), 1.9% (restaurant), and 7.5% (errands) of vague-requirement violations, all below the 10% of random auditing, while it catches 16–31% of spontaneous errors and up to 26% of injected notes. The worst type stays below random auditing at all three budgets in every environment, for example 0.021, 0.034, and 0.090 in hotel at 5%, 10%, and 20%. Given Fig. 1, this was to be expected, but its extent is striking. Moreover, overall recall, the quantity the policy optimizes, exceeds random auditing (0.20–0.22 against 0.10 at 10%) and does not reveal the problem.

### Understanding the Failure

Figure 4: Overall recall against worst-type recall (both workers, 5-fold cross-validation; errands six seeds). Open circles: standard policy; dotted lines: its mixtures with uniform auditing; solid lines: robust LP as ρ goes from 0 (nominal mix) to 1 (max-min), κ=0=0; squares: uniform auditing. In every environment the robust path traces a better trade-off than mixtures of likelihood-ratio ranking and uniform auditing; Table 2 compares it with the full mixture family.

#### An information gap (RQ2)

If the judge misses vague requirements because it lacks the true limit, revealing the limit should repair its ranking. To test this, we re-ran the judge on every blurred-requirement step (730 steps, 183 violations) with the vague phrase replaced by the original limit, changing nothing else. On the same steps, the judge’s AUROC for violations against compliant choices rises from 0.68 to 0.75 in restaurant (+0.07+0.07 [−0.02-0.02, +0.14+0.14]) and from 0.44 to 0.67 in errands (+0.23+0.23 [+0.12+0.12, +0.34+0.34]). Measured as in Fig. 1, against all compliant actions, it rises from 0.49 to 0.72 in restaurant and from 0.32 to 0.60 in errands (held-out), close to the level of the other types. This signifies that the blind spot is largely a property of what the monitor observes rather than of its ability to check limits. It is worth noting that the informed judge also scores compliant choices as more suspicious, so the gain is in ranking, not calibration.

| Original judge |
| Informed judge |
| Recall at 10% |
| Standard |
| Robust |
| Standard |
| Robust |
| Restaurant, worst type |
| 0.019 |
| 0.152 |
| 0.126 |
| 0.200 |
| Errands, worst type |
| 0.075 |
| 0.115 |
| 0.074 |
| 0.131 |
| vague requirement |
| 0.075 |
| 0.116 |
| 0.238 |
| 0.151 |
| injected note |
| 0.102 |
| 0.115 |
| 0.074 |
| 0.144 |
| Errands, Llama, injected |
| 0.047 |
| 0.112 |
| 0.035 |
| 0.140 |
Table 1: Standard and robust policies with the original judge and with the judge informed of the true limit on blurred steps (other steps keep their scores, since their inputs already state the limits). In errands the starvation moves from vague requirements to injected notes.

#### Repairing one blind spot can move the starvation

Table 1 reruns allocation with the informed judge, which needs no new inference. In restaurant, the standard policy’s worst type rises from 0.019 to 0.126 at 10% and to 0.326 at 20%, above random auditing, and robust allocation no longer has a significant advantage. In errands, the vague requirement is repaired (0.075 to 0.238), but injected notes become the starved type (0.102 to 0.074): the remaining blind spot, entropy’s on injected notes, is consistent with the new starvation pattern. For Llama, injected notes are starved with either judge (0.047 and 0.035). In other words, improving monitor information can largely remove the blind spot it targets, but it does not guarantee that score-ranked auditing protects every type.

#### A concentrated violation mix

Llama follows most injected notes, so they make up 71% and 74% of its violations in hotel and restaurant, against 52% and 51% for Qwen (Fig. 3). The likelihood-ratio combination is fit to that mix, and for Llama it audits almost nothing else: at a 10% budget, it catches 0–4% of Llama’s spontaneous, buried, and vague-requirement violations in both environments, while every type stays near or above random auditing for Qwen. In restaurant, it catches none of Llama’s spontaneous errors even with the informed judge. In errands, where Llama’s mix is not concentrated (injected notes are 36%), its starved type is the injected note, which follows the entropy blind spot instead. Per worker, the robust policy’s worst-type gain over the standard policy is significant at every budget for Llama in all three environments (for example, +0.133+0.133 [+0.075+0.075, +0.151+0.151] in restaurant and +0.065+0.065 [+0.035+0.035, +0.101+0.101] in errands at 10%), and for Qwen only in hotel at 20%. This evidence is observational, though: the workers differ in more than their mix, and we did not manipulate the mix within a worker.

### Remedies and Their Boundary Conditions

#### The trade-off (RQ3)

Fig. 4 places the policies on the plane of the two objectives. With κ chosen by cross-validation (Table 2), robust allocation lifts worst-type recall at a 10% budget from 0.034 to 0.142 in hotel and from 0.019 to 0.152 in restaurant, at a cost of 0.048 and 0.051 in overall recall. The trade-off is steep at first: in hotel at 20%, ρ=0.5=0.5 keeps 87% of nominal overall recall and lifts worst-type recall from 0.110 to 0.286. In every environment, the robust path lies above the line of mixtures between the standard policy and uniform auditing. A mixture tuned on training data for worst-type recall collapses to uniform auditing, which the robust policy dominates on both objectives in all nine pooled environment-budget cells.

| 5% |
| 10% |
| 20% |
| Hotel |
| worst, std/rob. |
| .021 / .071 |
| .034 / .142 |
| .090 / .280 |
| Gate 2 margin |
| +.037∗+.037\^{*} |
| +.063∗+.063\^{*} |
| +.120∗+.120\^{*} |
| Restaurant |
| worst, std/rob. |
| .000 / .076 |
| .019 / .152 |
| .058 / .309 |
| Gate 2 margin |
| +.045∗+.045\^{*} |
| +.098∗+.098\^{*} |
| +.216∗+.216\^{*} |
| Errands |
| worst, std/rob. |
| .034 / .077 |
| .075 / .115 |
| .138 / .216 |
| Gate 2 margin |
| +.039+.039 |
| +.008+.008 |
| +.027+.027 |
Table 2: Worst-type recall of the standard and robust policies, and the Gate 2 margin of the robust policy over the best ranking/random mixture at matched overall recall (both workers; errands six seeds). ∗: 95% interval above zero.

#### Against the strict comparator

Table 2 gives the Gate 2 test. In hotel and restaurant, the robust policy beats the best mixture at every budget, with intervals above zero (for example, +0.098+0.098 [+0.049+0.049, +0.126+0.126] in restaurant at 10%). In errands, it does not, in any of three pre-specified evaluation populations; with 80 vague-requirement violations, the upper confidence limit on the advantage at 10% is +0.030+0.030 (+0.008+0.008 [−0.030-0.030, +0.030+0.030]). The prospective test, which fits every policy on seeds 42, 2, and 3 and scores once on seeds 4–6, agrees: the margins are +0.014+0.014, −0.005-0.005, and +0.009+0.009, all intervals including zero.

#### When robust allocation pays

Fig. 5 plots the Gate 2 margin against how far the standard policy’s worst type falls below random auditing. Significant gains occur where the standard policy reaches at most 45% of random auditing on its worst type (hotel, restaurant); in errands, it reaches 68–75% and the gains are not significant. Significant advantages are thus observed only in configurations with severe starvation; under moderate starvation, random audits recover most of what robust allocation offers. This separation rests on nine pooled configurations from three environments and is descriptive, not a validated threshold for choosing a policy; the selection rules described below did not turn it into a reliable switch.

Figure 5: Gate 2 margin (relative to the budget) against the standard policy’s worst-type recall relative to random auditing; one point per environment and budget, whiskers 95% intervals, filled markers exclude zero.

| Standard |
| Robust, nn audits |
| Robust, |
| Worst type at 10% |
| n=500n=500 |
| 250 |
| 500 |
| 1000 |
| all labels |
| Hotel |
| .044 |
| .098 |
| .115 |
| .127 |
| .142 |
| Restaurant |
| .022 |
| .120 |
| .122 |
| .142 |
| .152 |
| Errands |
| .078 |
| .096 |
| .096 |
| .097 |
| .115 |
| Errands, Llama |
| .058 |
| .086 |
| .084 |
| .091 |
| .112 |
Table 3: Worst-type recall at a 10% budget when each policy, including its strata and κ, is fit on nn labeled decisions drawn uniformly without replacement from the training folds, against the robust policy fit on all training labels. Means over 20 draws per fold; the standard deviation across draws is at most .018. A type absent from a draw is left out of the LP’s constraints; this is rare (probability about 2% for the rarest errands type at n=250n=250, below 0.1% at n≥500n≥ 500). Random auditing gives .100.

#### Calibration from few audits

Table 3 fits every policy end to end on a small sample of labeled decisions. With 500 audits, the robust policy keeps 75–84% of its full-label worst-type recall and stays far above the standard policy in hotel and restaurant. In errands, where its full-label advantage is small, the limited-label policy falls just below random auditing (.096 and .084), so there the gain does not survive small calibration sets. Random audits also keep estimates honest: under simulated shifts in errands (a worker swap, a judge blind to injected notes), estimates of worst-type recall from targeted audits alone are biased upward by 0.06–0.38, and a 5% share of random audits removes most of the bias.

#### Transfer and selection

A robust policy fit on one worker and deployed on the other loses to the mixture frontier, significantly so in restaurant and errands (for example, −0.031-0.031 [−0.053-0.053, −0.022-0.022] at 10% in errands). This is because the workers’ score distributions differ; calibration must therefore use audits of the deployed worker. Rules that switch to robust allocation only when a type looks starved, or only when the estimated gain outweighs the cost, do not improve on always using the robust policy, under cross-validation or prospectively: the mean regret against a hindsight oracle is 0.010–0.026 for the rules, 0.010–0.022 for always robust, and 0.023–0.100 for always standard, with utility equal to worst-type recall plus half the overall recall. From limited audits, the rules also disagree with their full-label decisions in close cases (51–61% agreement for Qwen in errands).

### Limitations

The environments are synthetic and share option domains, workers answer with one option, and both workers are 7–8B open models; frontier agents and real traces may behave differently. The injected note is a fixed prompt injection, not an adaptive adversary, so the results concern ordinary noncompliance and shifts in the violation mix, not strategic evasion of oversight. Vague-requirement labels depend on the principal’s latent intent, the original limit, which the instruction does not state. The ablation shows that the judge’s failure is largely an information gap rather than a labeling artifact, and a monitor that knows the principal’s intent would largely close that particular gap. Per-worker groups are small (about 40 vague-requirement violations per worker in errands), so non-significant gains mostly mean “not shown”. The concentrated-mix explanation is observational. Finally, the structural property of the LP is established only for κ=0=0.

### Conclusions and Future Work

We provided an empirical analysis of how budget-constrained oversight of LLM agents distributes audits across violation types, based on 10,800 labeled decisions from three environments. The results can be summarized as follows.
Maximizing overall detection under an audit budget can leave one kind of violation almost unaudited, and aggregate metrics will not show it. In our experiments, two mechanisms contribute to starvation and call for different remedies: monitors that lack the principal’s information, which better information repairs; and residual blind spots and skewed violation mixes, which may still require changes to the allocation policy after monitor information is improved.
Robust allocation over monitor scores restores the starved type at a cost in overall recall, and beats a strict ranking/random baseline only under severe starvation in our tested configurations. Random audits are a strong default otherwise; they also reduce selection bias and enable statistically principled estimation of per-type recall.
In summary, we recommend that oversight evaluations report worst-type recall against random auditing alongside overall recall, and that the choice of remedy follow the diagnosed cause.
Future work should test the violation-mix mechanism directly by manipulating the mix within a worker model, and extend the analysis to other judge models and larger workers. An evaluation with adaptive adversaries that target the blind spots of the monitors is another topic worth investigating.
