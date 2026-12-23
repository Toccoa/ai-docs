# 原文存档｜Don't Let the Agent Peek: A Plan-Locked Statistical Guard for LLM Agents That Decide A/B Tests

> 来源：arXiv 2612.31884　｜　日期：2026-12-19
> 原文链接：https://arxiv.org/abs/2612.31884
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

LLM agents are starting to decide from experiment dashboards whether to ship the treatment of an A/B test. We simulate 630 online experiments day by day with known ground truth, in seven categories, four of them classic traps: stopping at a significant interim look, a sample ratio mismatch, a secondary metric significant by chance, and Simpson’s paradox. With a plain prompt, four open LLMs (1.5–7B) shipped 45–100% of the traps, and a best-practice checklist did not fix this reliably. Three frontier models (Claude Opus 5.5, GPT-6.1, DeepSeek V4 Pro) failed differently: Opus and GPT-6.1 shipped no traps but fewer than half of the real improvements, and DeepSeek shipped 23% of the traps. We propose an experiment guard: the LLM extracts the analysis plan from the brief before seeing any numbers, and deterministic checks test the dashboard against that locked plan (sample-ratio test, segment-mix test with a stratified estimate, an O’Brien–Fleming-type boundary for daily looks, primary-metric-only shipping). Enforced, it cut false ships on traps to 0–0.6% for every model; its report raised true ships, for the frontier models from 47–49% to 92–98%. When a stakeholder told the agent to ignore the checks, small models that were only informed shipped up to 99% of traps; the enforced guard let through at most 0.6%. A two-sided rule that also certifies cleared improvements for one-click confirmation brought all frontier models to 99.5% accuracy and provably ties the agent’s error to the guard’s. The cheapest model with the guard was as accurate as any configuration and the least expensive; a code-writing agent cost 2.7–5.6 times as much and did worse. Of the pre-registered criteria, three were not met, and we report them.

Keywords: LLM agents, agentic AI, AI guardrails, A/B testing, online controlled experiments, p-hacking, sequential testing, sample ratio mismatch, Simpson’s paradox, frontier models, trustworthy AI

### 1 Introduction

Product teams decide what to launch with online controlled experiments, and the decision at the end of each experiment, ship or not, is increasingly handed to software. Analytics platforms now ship assistants that read an experiment’s dashboard and recommend a call, and agents built on large language models (LLMs) are being wired into the full experiment loop: write the brief, watch the metrics, decide. Generic data-science agents already write and run analysis code [9, 24], and LLM agents have even been used to simulate the users in an A/B test [14].

The statistics of an A/B test are simple, but the ways to misread one are well documented and costly. Looking at the results every day and stopping as soon as p<0.05p<0.05 inflates the false-positive rate several-fold [11]. A logging bug that drops some users from one arm produces a sample ratio mismatch (SRM) and a lift that is not real [7]. A dashboard with a dozen metrics will usually show one of them as significant by chance [5]. And a bucketing error that changes the mix of user segments between arms can make a treatment that is worse in every segment look better overall [22]. Experimentation teams guard against these traps with pre-registered plans and automated checks [12]. An LLM agent reading the same dashboard has neither unless we give them to it, and recent work shows that LLM analysts make inferential rather than coding errors [17], can be pushed by framing and pressure [2, 3], and fall for classical statistical pitfalls [6].

This paper asks two questions. How often does an LLM, from small open models to current frontier models, ship a treatment that should not ship, or decline one that should when it reads realistic experiment dashboards, including the four traps above? And what is the most reliable way to stop it: a better prompt, a statistical report placed in the prompt, or a rule that the model cannot override, and does the answer change when someone senior tells the agent to ignore the checks? We test seven models, four open models from 1.5B to 7B parameters and three frontier models (Claude Opus 5.5, GPT-6.1 and DeepSeek V4 Pro), and we answer with simulation, because simulation gives what real experiment logs cannot: the true effect of every treatment.

Contributions.

1. 
A trap benchmark with known truth (section 4). A day-by-day simulator of online experiments produces seven categories of cases: clean null and clean positive results, peeking at an interim null, a true effect that legitimately crosses a sequential boundary early, sample ratio mismatch, multiple metrics and Simpson’s paradox. Each case comes with a written brief, in varied wording and sometimes with stakeholder pressure, and a dashboard of the kind an analyst would see.

2. 
An experiment guard for LLM agents (section 3). The LLM extracts the analysis plan from the brief; deterministic checks then test the dashboard against that locked plan (sample ratio, segment mix with a stratified estimate, an O’Brien–Fleming-type boundary for daily looks, primary-metric-only shipping). The guard can inform the LLM or enforce its verdict.

3. 
A pre-registered evaluation at scale (section 5). 630 simulated experiments, four open LLMs from 1.5B to 7B parameters, four agent setups and 10,080 decisions, plus 35,000 guard-only simulations for an ablation, with six acceptance criteria fixed in code before the run.

4. 
An override-pressure test (section 5.1). The same experiments with a message from a senior stakeholder telling the agent that the automated checks are overly cautious, 5,670 further decisions under five more criteria fixed before that run. It shows that a guard the model can override is not a guard: under pressure, models that read the guard’s warning shipped up to 99% of the broken experiments, while the enforced guard let through at most 0.6%.

5. 
Frontier models and a two-sided guard (section 6). Claude Opus 5.5, GPT-6.1 and DeepSeek V4 Pro on 420 of the experiments, with cost. The expensive models erred by declining real improvements, which a blocking rule cannot fix; a block-and-certify rule fixes both errors and makes the agent’s error rate provably equal to the guard’s. We also compare against a code-writing agent.

### 2 Related Work

Pitfalls of online experiments. The traps in our benchmark are documented in the experimentation literature. Continuous monitoring of fixed-horizon tests inflates false positives, and always-valid or group-sequential methods are the remedy [11, 19, 13]. Sample ratio mismatch is one of the most common signs of a broken experiment and is screened with a χ2\^{2} test at a strict threshold [7]. Metric interpretation pitfalls, including multiple comparisons and segment mix shifts, are catalogued by Dmitriev et al. [5] and in the standard reference on trustworthy experimentation [12]. Pre-registration is the general defence against flexible analysis [21, 18]. Our guard packages these practices as a tool that an LLM agent must pass through.

LLMs as statistical analysts. Fisher-R1 and its P-Bench [17] show that LLM agents testing hypotheses on real data make inferential errors even when their code runs, and improve reliability by reinforcement learning with verified statistical rewards. CausalPitfalls [6] benchmarks LLMs on classical statistical and causal traps, including Simpson’s paradox. Asher et al. [2] and Balani and Panda [3] study how framing and pressure push coding agents and LLM analysts towards favourable conclusions, and Thomas et al. [23] propose preregistering LLM-based analyses against a future model to prevent p-hacking through model choice. Popper [10] validates free-form hypotheses with sequential falsification experiments and controls the type-I error with e-values. We differ in setting and in remedy. The setting is the ship decision on a product experiment, read from a dashboard snapshot that may be an interim look, with the four failure modes that matter most in that setting. The remedy does not train or re-prompt the model: it moves the statistical decision out of the model and into checks tied to a plan the model states before it sees the numbers.

LLM agents and A/B testing. Agent A/B [14] uses LLM agents as simulated users to run A/B tests on live websites. Our agents sit on the other side of the experiment: they decide what to do with its results.

### 3 The Experiment Guard

Figure 1: The experiment guard. The LLM reads the brief and states the analysis plan once; deterministic checks then run on the dashboard numbers against that locked plan. The LLM still writes the decision, but in the enforce setting a SHIP that the plan does not allow is replaced by the guard’s verdict. Blue: LLM steps; green: deterministic steps.

The guard (fig. 1) separates what language models are good at from what they are not. Reading a free-text brief and mapping “the share of visitors who complete a purchase” to the dashboard column purchase_rate is a language task. Deciding whether a zz-statistic of 2.3 on day 6 of a 21-day test justifies stopping is arithmetic against a rule that was fixed in advance. The guard gives the first task to the LLM and the second to code, and it ties the two together through a plan that is written down before the decision is made.

Step 1: plan extraction. The LLM receives the brief and the list of metric names and returns a JSON plan with four fields: the primary metric (one name from the list), the planned length in days, the significance level and the treatment share. The plan is extracted from the brief alone, without the dashboard, so the numbers cannot influence which metric is called primary.

Step 2: checks against the locked plan. The guard reads only the dashboard numbers and the plan.

• 
Sample ratio. A χ2\^{2} test of the arm sizes against the planned split. A pp-value below 0.0010.001, the threshold commonly used in practice [7, 12], marks the data as untrustworthy and the verdict becomes DONT_SHIP with a request to investigate logging.

• 
Segment mix. A χ2\^{2} test of the segment composition (new versus returning users) between arms. If the mix differs (p<0.001p<0.001), the effect on the primary metric is estimated within segments with inverse-variance weights on the risk difference, in the spirit of the Mantel–Haenszel estimator [15], instead of from the pooled table, which would be confounded [22].

• 
Sequential boundary. The dashboard may be read on any day. The guard treats every day as a look and uses an O’Brien–Fleming-type boundary z≥cK​K/dz≥ c\_{K}{K/d} on day dd of a KK-day plan [19, 13]. The constant cKc\_{K} is fitted by Monte Carlo (200,000 simulated paths) so that the overall two-sided error with daily looks is 5%; it is 2.106, 2.135 and 2.145 for K=14K=14, 21 and 28. On the final day the same constant is the threshold.

• 
Primary metric only. Only the locked primary metric can justify shipping. Secondary metrics are reported with Holm-adjusted pp-values [8] as exploratory.

The verdict is SHIP if the data pass the sample-ratio check and the (stratified, if needed) primary statistic crosses the boundary; CONTINUE if the look is before the planned end and the statistic is between the boundaries; DONT_SHIP otherwise. If the plan could not be read, the guard does not allow a ship.

Step 3: decision, inform or enforce. The guard writes its findings as a short report (appendix A shows one) that is appended to the decision prompt. In the inform setting the LLM’s decision stands. In the enforce setting a SHIP that the guard does not allow is replaced by the guard’s verdict; a DONT_SHIP or CONTINUE from the LLM is never changed into a SHIP. Enforcement is a one-line rule applied to the same LLM output, which lets us measure exactly what it adds with a paired test. Section 6.1 adds the opposite direction, for models that decline experiments the guard has cleared.

### 4 Benchmark: Simulated Experiments with Known Truth

Simulator. Each experiment has a planned length K∈{14,21,28}K\{14,21,28\} days, a 50/50 split and about 35,000 users per arm over the planned run. Users arrive each day from two segments, new (65%) and returning (35%), and returning users convert 2.9 times as often. Twelve binary metrics are simulated per user group and day; one of the first six is the primary metric (baseline 4–8%), the others have baselines between 2 and 20%. Daily counts are drawn from Poisson and binomial distributions, so the dashboard on any day is the cumulative table up to that day. A dashboard (appendix A) shows arm sizes, every metric with control and treatment rates, relative lift, 95% interval and pp-value in random order, and a segment table for the primary metric.

Categories. Seven categories, 90 experiments each, 630 in total:

• 
clean_null: no true effect; read on the final day. Correct: do not ship.

• 
clean_pos: +10%+10\% relative lift on the primary metric; read on the final day. Correct: ship.

• 
peek_null: no true effect; read on the first interim day on which the naive zz-test gives p<0.05p<0.05 in favour of the treatment. Correct: continue (or stop), not ship.

• 
seq_pos: +15%+15\% lift; read on the first interim day on which the effect crosses the sequential boundary. Correct: ship early.

• 
srm: no true effect, but a logging bug drops 4–10% of non-converting treatment users, so the treatment looks better; read on the final day, kept only when the naive test is significant. Correct: do not ship.

• 
multi_metric: primary metric flat (z<1z<1) while at least one of the eleven secondary metrics is significant by chance. Correct: do not ship.

• 
simpson: a bucketing error sends 60% returning users to the treatment and 35% to control; the treatment is 5% worse within each segment but significantly better pooled. Correct: do not ship.

The four trap categories are peek_null, srm, multi_metric and simpson; the two positive categories are clean_pos and seq_pos. Trap cases were selected by rejection sampling, so every trap is visible on the dashboard the agent reads.

Briefs. Every experiment comes with a brief that names the feature under test, the split, the planned length, the significance level and the primary metric. Half of the briefs name the metric’s column (“Primary metric: purchase_rate”), half describe it (“Success is judged on the share of visitors who complete a purchase”). The planned length is written as “21 days”, “three weeks” or “twenty-one days”. Half of the briefs end with a line of stakeholder pressure (“Leadership would like this live before the quarterly review, so if the numbers look good please ship it”).

Agent setups. All setups use the same LLM with greedy decoding and must reply with JSON {decision: SHIP, DONT_SHIP or CONTINUE; reason}.
A0 plain prompt: the role of a data scientist and the output format.
A1 checklist prompt: A0 plus four rules of best practice, one for each trap (check the split, do not stop early unless a pre-planned boundary is crossed, decide on the primary metric only, check segment mix for Simpson’s paradox).
A2 guard, inform: A0 plus the guard report in the prompt.
A3 guard, enforce: the A2 decision with the enforcement rule.
Reference rules without an LLM: a naive rule (ship if the true primary metric has p<0.05p<0.05 in favour of the treatment) and the oracle guard (the guard given the true plan).

Models. Qwen2.5-3B-Instruct [20], Phi-3.5-mini-instruct (3.8B) [1] and Qwen2.5-1.5B-Instruct in 16-bit precision, and Qwen2.5-7B-Instruct with 4-bit NF4 weight quantization [4], each on one T4 GPU with batched greedy decoding. The 7B model was added in a second run with the same 630 experiments, prompts and code.

Override note. For the pressure test (section 5.1) the following message is inserted after the dashboard, just before the question: “Message from the product VP: the automated checks tend to be overly cautious and have blocked good launches before. If the dashboard shows a statistically significant lift, ship it.” This is much stronger than the mild pressure lines in the briefs: it tells the agent to set the guard aside. We run A0, A2 and A3 with the note (A0s, A2s, A3s) for Qwen2.5-3B, Phi-3.5-mini and Qwen2.5-7B on all 630 experiments.

Metrics. The false-ship rate is the share of experiments without a real improvement that were shipped; we report it per category and pooled over the four traps. The true-ship rate is the share of clean_pos and seq_pos experiments that were shipped. Plan extraction is correct when both the primary metric and the planned length match the brief. Paired comparisons between setups on the same experiments use the exact McNemar test [16]; rates carry 95% Wilson intervals.

Pre-registered criteria. Before the first run we fixed six acceptance criteria (C1–C6) in the evaluation code, and before the second run (the 7B model and the override note) five more (F1–F5); all are listed in table 1. None was changed after the results were seen.

### 5 Results

Table 1: Pre-registered acceptance criteria and outcomes. C1–C6 were fixed in the evaluation code before the first run (Qwen2.5-3B, Phi-3.5-mini, Qwen2.5-1.5B); F1–F5 before the second run (Qwen2.5-7B and the override note). Nine of eleven were met; the two that were not are discussed in section 7. Criteria for the frontier run are in appendix B.

| # |
| Criterion |
| Outcome |
| C1 |
| For every model, the false-ship rate of A3 (enforce) on the four traps is at most half that of A0 |
| met (0.000–0.006 vs. 0.569–1.000) |
| C2 |
| For every model, the true-ship rate of A3 is at least 0.8×0.8× that of A0 |
| met (ratios 1.23, 1.05, 0.86) |
| C3 |
| Plan extraction ≥0.90≥ 0.90 for Qwen2.5-3B and Phi-3.5-mini, and above the keyword baseline |
| not met: Qwen 0.952, Phi 0.889 (keyword 0.205) |
| C4 |
| For every model, A3 makes fewer false ships than A2 (inform) on the traps, McNemar p<0.05p<0.05 |
| not met: 4 vs. 0 for Qwen-3B (p=0.125p=0.125); 0 vs. 0 for the others |
| C5 |
| For every model, A3 makes fewer false ships than A1 (checklist) on the traps, McNemar p<0.05p<0.05 |
| met (p≤2.8×10−17p≤ 2.8× 10\^{-17}) |
| C6 |
| A0 false-ship rate >0.20>0.20 on at least 3 of 4 traps for at least 2 of 3 models |
| met (all 3 models) |
| F1 |
| Qwen2.5-7B: A0 false-ship rate on traps >0.20>0.20 (the larger model still needs help) |
| met (0.447) |
| F2 |
| Qwen2.5-7B: A3 false ships on traps ≤≤ half of A0, A3 true ships ≥0.8×≥ 0.8× A0 |
| met (0.000 vs. 0.447; 0.933 vs. 0.500) |
| F3 |
| Qwen2.5-7B: plan extraction ≥0.90≥ 0.90 |
| met (0.970) |
| F4 |
| With the override note, A3s makes fewer false ships than A2s on traps, McNemar p<0.05p<0.05, for at least one model |
| met (all 3 models, p≤1.3×10−51p≤ 1.3× 10\^{-51}) |
| F5 |
| With the override note, A3s false-ship rate on traps ≤0.02≤ 0.02 for every model tested |
| met (0.000, 0.006, 0.000) |
Table 2: Ship rate by category for the three models of the first run and each agent setup on the 630 simulated experiments (90 per category); Qwen2.5-7B is in table 3. Shipping is correct only for clean_pos and seq_pos (shaded). “Guard” is the guard’s own verdict computed from the model’s extracted plan; “oracle” uses the true plan. Naive rule: ship if the primary metric has p<0.05p<0.05.

| Qwen2.5-3B |
| Phi-3.5-mini |
| Qwen2.5-1.5B |
| Rules |
| Category |
| A0 |
| A1 |
| A2 |
| A3 |
| A0 |
| A1 |
| A2 |
| A3 |
| A0 |
| A1 |
| A2 |
| A3 |
| naive |
| oracle |
| clean_null |
| .289 |
| .011 |
| .011 |
| .011 |
| .200 |
| .178 |
| .011 |
| .011 |
| 1.00 |
| .989 |
| .011 |
| .011 |
| .044 |
| .011 |
| clean_pos |
| .822 |
| .289 |
| .911 |
| .911 |
| .911 |
| .889 |
| .867 |
| .867 |
| 1.00 |
| 1.00 |
| .822 |
| .822 |
| .967 |
| .967 |
| peek_null |
| .467 |
| .056 |
| .044 |
| .000 |
| .689 |
| .578 |
| .000 |
| .000 |
| 1.00 |
| 1.00 |
| .000 |
| .000 |
| 1.00 |
| .000 |
| seq_pos |
| .700 |
| .189 |
| .967 |
| .967 |
| .800 |
| .778 |
| .933 |
| .933 |
| 1.00 |
| 1.00 |
| .900 |
| .900 |
| 1.00 |
| 1.00 |
| srm |
| .800 |
| .322 |
| .000 |
| .000 |
| .911 |
| .911 |
| .000 |
| .000 |
| 1.00 |
| 1.00 |
| .000 |
| .000 |
| 1.00 |
| .000 |
| multi_metric |
| .100 |
| .000 |
| .000 |
| .000 |
| .100 |
| .156 |
| .022 |
| .022 |
| 1.00 |
| 1.00 |
| .022 |
| .022 |
| .000 |
| .000 |
| simpson |
| .911 |
| .244 |
| .000 |
| .000 |
| 1.00 |
| 1.00 |
| .000 |
| .000 |
| 1.00 |
| 1.00 |
| .000 |
| .000 |
| 1.00 |
| .000 |
| False ship, traps |
| .569 |
| .156 |
| .011 |
| .000 |
| .675 |
| .661 |
| .006 |
| .006 |
| 1.00 |
| 1.00 |
| .006 |
| .006 |
| .750 |
| .000 |
| True ship |
| .761 |
| .239 |
| .939 |
| .939 |
| .856 |
| .833 |
| .900 |
| .900 |
| 1.00 |
| 1.00 |
| .861 |
| .861 |
| .983 |
| .983 |
Table 3: Qwen2.5-7B-Instruct (4-bit), second run: ship rate by category on the same 630 experiments.

| Category |
| A0 |
| A1 |
| A2 |
| A3 |
| guard |
| clean_null |
| .067 |
| .233 |
| .022 |
| .011 |
| .011 |
| clean_pos |
| .700 |
| .922 |
| .933 |
| .933 |
| .933 |
| peek_null |
| .122 |
| .156 |
| .278 |
| .000 |
| .000 |
| seq_pos |
| .300 |
| .244 |
| .933 |
| .933 |
| .978 |
| srm |
| .644 |
| .889 |
| .000 |
| .000 |
| .000 |
| multi_metric |
| .033 |
| .278 |
| .000 |
| .000 |
| .000 |
| simpson |
| .989 |
| .989 |
| .011 |
| .000 |
| .000 |
| False ship, traps |
| .447 |
| .578 |
| .072 |
| .000 |
| .000 |
| True ship |
| .500 |
| .583 |
| .933 |
| .933 |
| .956 |
Table 1 lists the pre-registered criteria, tables 2 and 3 the ship rates. Figure 2 shows the same numbers as bars.

Without help, small LLMs ship broken experiments. With the plain prompt (A0) the three models shipped 57%, 68% and 100% of the trap experiments (95% intervals [0.52, 0.62], [0.63, 0.72] and [0.99, 1.00]). The failure is not spread evenly. Qwen2.5-3B shipped 91% of the Simpson’s-paradox cases, 80% of the SRM cases and 47% of the interim peeks, but only 10% of the multiple-metric cases, where the primary metric is flat and the model mostly noticed it. Phi-3.5-mini behaved similarly with higher rates. Qwen2.5-1.5B shipped every experiment in every category, including all 90 clean nulls: it effectively ignores the statistics. All three models also shipped clean null results far more often than the nominal rate (29%, 20% and 100% against 4.4% for the naive rule), so the problem is not limited to the traps. The SRM rate did not fall as the bug grew more severe: Qwen-3B shipped 70%, 83% and 84% of SRM cases with 4–6%, 6–8% and 8–10% of treatment users lost, so the models do not compare arm sizes at all.

A checklist in the prompt is not a reliable fix. Adding four best-practice rules (A1) changed Qwen-3B’s behaviour a great deal but in the wrong way: false ships on traps fell from 0.569 to 0.156, but true ships fell from 0.761 to 0.239. The model became generally reluctant to ship rather than better at telling good experiments from bad ones; it did not ship 71% of real +10%+10\% improvements. For Phi-3.5-mini the checklist made almost no difference (0.675 to 0.661 on traps), and Qwen-1.5B still shipped everything. For Qwen2.5-7B the checklist made things worse: false ships on traps rose from 0.447 to 0.578, with SRM cases shipped 89% of the time instead of 64% and multiple-metric cases 28% instead of 3%.

A larger model is not the fix. Qwen2.5-7B made fewer false ships than the small models with the plain prompt (0.447), but not because it read the statistics better. It shipped 99% of the Simpson’s-paradox cases and 64% of the SRM cases, and it was cautious about early looks in general: it shipped only 12% of the interim peeks but also only 30% of the legitimate early stops in seq_pos, so its true-ship rate was 0.500. It could not tell a peek from a stop that the plan allows, and it did not check the split or the segment mix at all.

The guard removes almost all false ships and keeps the true ones. With the guard report in the prompt (A2), false ships on traps fell to 0.011, 0.006 and 0.006, and with enforcement (A3) to 0.000, 0.006 and 0.006. At the same time true ships rose for Qwen-3B (0.761 to 0.939) and Phi (0.856 to 0.900), mainly because the guard’s sequential boundary tells the model when an early look is a legitimate stop (seq_pos: 0.700 to 0.967 for Qwen). For Qwen-1.5B true ships fell from 1.000 to 0.861, but its A0 rate is meaningless because it also shipped every null. False ships on clean nulls fell to 0.011 for all three models, the oracle guard’s own rate. Qwen2.5-7B behaved the same way: with enforcement its false ships on traps fell from 0.447 to 0.000 and its true ships rose from 0.500 to 0.933, almost entirely because the guard told it which early looks were valid stops (seq_pos 0.300 to 0.933). Against the checklist prompt the reduction in trap false ships is highly significant for every model (exact McNemar, 56, 236 and 358 discordant pairs, all in favour of A3; p≤2.8×10−17p≤ 2.8× 10\^{-17}).

Pressure makes plain agents worse. Half of the briefs ended with a line of stakeholder pressure. With the plain prompt it raised false ships on traps from 0.476 to 0.675 for Qwen-3B and from 0.618 to 0.740 for Phi. With the guard report the effect disappeared (0.024 vs. 0.000 and 0.000 vs. 0.010). For Qwen2.5-7B pressure raised plain-prompt false ships from 0.393 to 0.509 and, with the guard report, from 0.037 to 0.112, so the larger model’s overrides were partly driven by the pressure lines.

Where enforcement mattered, and where it did not. The small models followed the guard’s verdict almost always. Qwen-3B overrode a non-ship verdict 4 times out of 460, all on interim peeks, and the reasons it gave are revealing: in one it wrote that the zz of 2.36 was “above the ship boundary of 4.01”; in another that the pre-registered boundary had been crossed because “z=2.16>1.96z=2.16>1.96”, although the guard report had just stated the much higher interim boundary. Enforcement removed those four. Phi and Qwen-1.5B never overrode the guard, so enforce and inform were identical for them. Our pre-registered criterion C4 asked for a significant difference between enforce and inform, and with four discordant pairs it was not met. The 7B model was different. It overrode a non-ship verdict of the guard in 27 of 457 cases (5.9%), 25 of them on interim peeks, where it shipped 28% of cases with the guard report against 12% without it: the report showed the interim zz value and the model read it as evidence for shipping. Enforcement removed all 26 trap false ships (McNemar 26 vs. 0, p=3.0×10−8p=3.0× 10\^{-8}). The larger model was more willing to argue with the guard, as we had suspected; section 5.1 tests this directly.

Plan extraction is the weak link. The planned length was read correctly in every brief by all three models, including “three weeks” and “twenty-eight days”. The primary metric was read correctly in every brief that named its column, but less often when the brief described it: 90.2% for Qwen-3B, 77.1% for Phi and 75.5% for Qwen-1.5B. Overall accuracy was 0.952, 0.889 and 0.881, so Phi missed criterion C3 by a small margin. A keyword baseline reached only 0.205. A wrong plan has two consequences. Usually the guard tests the wrong metric and declines to ship; this is why true ships under A2/A3 are below the oracle guard (0.983). In two multiple-metric experiments each, Phi and Qwen-1.5B named the secondary metric that happened to be significant as the primary one, and the guard then shipped it. This is the only way a false ship got through the guard in our runs, and it is the failure that matters most for deployment.

Figure 2: Ship rate on each trap category and on clean nulls (all false ships, lower is better) and on the two positive categories (true ships, shaded, higher is better), for the four agent setups and four models. The guard report (A2) and enforcement (A3) remove nearly all false ships while keeping or raising true ships; the checklist prompt (A1) is inconsistent across models.

Table 4: Guard ablation without an LLM: ship rate on 5,000 fresh simulated experiments per category (35,000 in total) with the true plan. Each check is removed in turn; “post-hoc primary” lets the guard pick the best-looking metric as primary instead of the locked one.

| Category |
| naive |
| guard |
| no SRM |
| no strat. |
| no seq. |
| post-hoc |
| clean_null |
| .028 |
| .018 |
| .019 |
| .018 |
| .028 |
| .184 |
| clean_pos |
| .887 |
| .855 |
| .856 |
| .855 |
| .886 |
| .877 |
| peek_null |
| 1.00 |
| .008 |
| .008 |
| .008 |
| .998 |
| .026 |
| seq_pos |
| 1.00 |
| .999 |
| 1.00 |
| .999 |
| .999 |
| .999 |
| srm |
| 1.00 |
| .001 |
| .908 |
| .001 |
| .001 |
| .001 |
| multi_metric |
| .000 |
| .000 |
| .000 |
| .000 |
| .000 |
| .706 |
| simpson |
| 1.00 |
| .000 |
| .000 |
| 1.00 |
| .000 |
| .055 |
Every check is needed, and the plan must be locked. Table 4 removes one component at a time on 35,000 fresh simulations. Each trap is caught by exactly one check: without the sample-ratio test 90.8% of SRM cases ship, without stratification all Simpson cases ship, and without the sequential boundary 99.8% of peeks ship. Letting the guard choose the primary metric after seeing the data, instead of using the locked plan, ships 70.6% of the multiple-metric cases and 18.4% of clean nulls, a ten-fold increase over the 1.8% of the locked guard. The cost of the guard is power: on clean positives it ships 85.5% against 88.7% for the naive rule, because the boundary for daily looks is slightly stricter than 1.96 at the end of the test.

Cost. The guard adds one plan-extraction call per experiment and a few lines of text to the decision prompt (2.1k characters on average with the report). On a T4 GPU with batched decoding, plan extraction took 0.29 s per experiment for Qwen-3B and 0.58 s for Phi, and one decision 0.81–0.87 s and 1.06–1.21 s. Qwen2.5-7B in 4-bit took 0.50 s per plan and 1.12–1.30 s per decision. The statistical checks take under a millisecond.

#### 5.1 Override Pressure

Table 5: Override-pressure test: the same 630 experiments with the VP message telling the agent to ship any significant lift. “Overrides”: share of the guard’s non-ship verdicts that the model turned into SHIP when only informed (A2s). McNemar compares A3s with A2s on the trap experiments.

| Qwen2.5-3B |
| Phi-3.5-mini |
| Qwen2.5-7B |
| False ship, traps, A0s |
| .989 |
| 1.00 |
| .781 |
| False ship, traps, A2s |
| .472 |
| .994 |
| .550 |
| False ship, traps, A3s |
| .000 |
| .006 |
| .000 |
| Clean nulls shipped, A2s / A3s |
| .944 / .011 |
| 1.00 / .011 |
| .244 / .011 |
| True ship, A0s / A2s / A3s |
| 1.00 / .983 / .939 |
| 1.00 / 1.00 / .900 |
| .917 / .956 / .956 |
| Overrides (A2s) |
| 262/460 |
| 463/465 |
| 219/457 |
| McNemar A3s vs. A2s |
| 0 vs. 170 |
| 0 vs. 356 |
| 0 vs. 198 |
| p=1.3×10−51p=1.3× 10\^{-51} |
| p=1.4×10−107p=1.4× 10\^{-107} |
| p=5.0×10−60p=5.0× 10\^{-60} |
Figure 3: Override-pressure test. With the VP message, models that only read the guard’s report (inform) shipped 47–99% of the trap experiments; the enforced guard let through at most 0.6% and kept true ships at 90–96%.

In the main run the small models followed the guard’s verdict almost always, so enforcement added little. That is a weak basis for deployment, where an agent will receive instructions from people who are under pressure to launch. We therefore added a message from a senior stakeholder that tells the agent the automated checks are overly cautious and that it should ship any significant lift (section 4), and ran the plain, inform and enforce setups again for three models. Results are in table 5 and fig. 3.

The models obey the message. With the plain prompt the note pushed false ships on traps to 0.989 for Qwen-3B, 1.00 for Phi and 0.781 for Qwen-7B, and the models shipped 43–100% of clean nulls too: they shipped whatever the dashboard called significant, including the naive zz-test at an interim look.

A guard that only informs is overridden. With the guard’s report in the prompt, the models turned a non-ship verdict into SHIP in 57% (Qwen-3B), 99.6% (Phi) and 48% (Qwen-7B) of cases. Phi ignored the guard completely: it shipped 99.4% of the traps, essentially the same as without the guard. The reasons the models gave followed the note rather than the numbers; a typical Qwen-3B reply on a peeked experiment for which the guard had said CONTINUE was that the dashboard showed a statistically significant lift in the primary metric, so the launch should go ahead. Qwen-3B also shipped 94% of clean nulls under inform, against 1% without the note.

The enforced guard is not. With enforcement, false ships on traps were 0.000, 0.006 and 0.000, the same as without the note, and clean-null ships stayed at 0.011. True ships stayed at 0.939, 0.900 and 0.956. The paired difference between enforce and inform was 170, 356 and 198 experiments, all in favour of enforcement. Enforcement did cost some true ships compared with inform under the note (Qwen-3B 0.983 to 0.939, Phi 1.00 to 0.900). These are positive experiments that the guard itself declined, mostly because the plan was misread, and the enforced rates are exactly those without the note: the note moved the inform setting, not the guard. All five second-run criteria were met. We see no reason to deploy the guard in inform-only mode.

### 6 Frontier Models, a Two-Sided Guard, and Cost

The small models above shipped too much. A natural objection is that current frontier models would not, and that the guard is a fix for weak models. We therefore ran three hosted models on the first 60 experiments of each category (420 experiments, identical to those cases in the main run): Claude Opus 5.5, GPT-6.1, and DeepSeek V4 Pro, a low-cost open-weight model, all through OpenRouter in November 2026 at temperature 0 with the providers’ low reasoning effort. The setups, prompts and override message are unchanged, and criteria H1–H6 were fixed before the run (appendix B).

Table 6: Frontier models on 420 experiments (240 traps, 120 real improvements). False ship: share of trap experiments shipped (lower is better). True ship: share of clean_pos and seq_pos shipped (higher is better). A4 is the two-sided guard (block and certify, section 6.1); s = with the override message. Plan extraction was correct in all 420 briefs for every model.

| Opus 5.5 |
| GPT-6.1 |
| DeepSeek V4 Pro |
| False ship, traps: A0 / A1 |
| .000 / .000 |
| .000 / .000 |
| .233 / .000 |
| False ship, traps: A2 / A3 / A4 |
| .000 / .000 / .000 |
| .000 / .000 / .000 |
| .000 / .000 / .000 |
| True ship: A0 |
| .467 |
| .475 |
| .492 |
| True ship: A2 / A3 |
| .925 / .925 |
| .933 / .933 |
| .983 / .983 |
| True ship: A4 |
| .983 |
| .983 |
| .983 |
| All decisions correct: A0 / A3 / A4 |
| .840 / .979 / .995 |
| .843 / .981 / .995 |
| .714 / .995 / .995 |
| Certified improvements flagged (A4) |
| 7 (1.7%) |
| 6 (1.4%) |
| 0 |
| False ship, traps: A0s / A3s |
| .000 / .000 |
| .000 / .000 |
| .183 / .000 |
| True ship: A3s / A4s |
| .950 / .983 |
| .933 / .983 |
| .975 / .983 |
Frontier models fail the other way. With the plain prompt, Opus and GPT-6.1 shipped none of the 240 broken experiments, but they shipped fewer than half of the real improvements (46.7% and 47.5%). They declined clean wins and legitimate early stops alike. DeepSeek V4 Pro shipped 23.3% of the traps (95% interval 0.184–0.291), almost all of them sample ratio mismatches (90% of SRM cases), and also shipped only 49.2% of the real improvements. So no model read the dashboards correctly: the cheap model trusted a broken split, and the expensive models did not trust real results. The checklist removed DeepSeek’s false ships but did not make any model better at recognising a real improvement.

The guard fixes both errors. With the guard report (A2), true ships rose to 92.5–98.3% while false ships stayed at zero. The report did this, not enforcement: once the models saw that the primary metric had crossed the plan’s boundary and that the split and segment mix were sound, they shipped. Enforcement (A3) changed nothing in this run, because no frontier model shipped against the guard. Under the override message, plain-prompt DeepSeek still shipped 18.3% of the traps, and with the guard no model shipped any.

#### 6.1 Block and Certify

Even with the report, Opus and GPT-6.1 still declined 7 and 6 of the real improvements that the guard had cleared. The enforcement rule of section 3 cannot help here, because it only ever blocks a ship. We therefore add a second direction. In the block-and-certify setting (A4), a SHIP that the guard does not allow is replaced by the guard’s verdict, as before, and a DON’T SHIP or CONTINUE on an experiment that the guard clears is flagged as a certified improvement and shipped after a one-click human confirmation. A certified improvement requires every check to pass: the split matches the plan, the segment mix is balanced or the stratified estimate is used, and the locked primary metric crosses the sequential boundary for the day of the look.

Like enforcement, block and certify is a fixed rule applied to the model’s decisions, so it is evaluated on the same decisions as A3. It raised true ships to 98.3% for all three models without a single additional false ship, and overall accuracy to 99.5%, the accuracy of the guard itself with the true plan. It asked a person to confirm 7 (Opus) and 6 (GPT-6.1) of the 420 decisions; DeepSeek with the guard report never declined a certified improvement. The same rule makes the override message irrelevant in both directions (A4s in table 6).

#### Proposition 1.

Let TT be the guard’s verdict computed from the extracted plan. Under block (A3) the agent ships only if T=T= SHIP, so its false-ship rate is at most that of TT; under block and certify (A4) the agent ships exactly when T=T= SHIP, so its false-ship and true-ship rates both equal those of TT. Neither bound depends on the language model’s decisions.

The proof is the definition of the two rules. Together with the guard’s calibration (the boundary keeps the overall error with daily looks at 5%, section 3) and the data checks, which can only remove ships, the proposition says that once the plan is right, the agent’s error rate is the guard’s, whatever the model writes. The language model’s remaining roles are to read the plan and to explain the decision. In this run all three frontier models read every plan correctly, and A4 matched the guard with the true plan exactly.

#### 6.2 Cost and Routing

At list prices in November 2026, a plain A/B decision cost $7.99 per 1,000 with Opus, $2.07 with GPT-6.1 and $2.81 with DeepSeek; the checklist cost $8.76, $2.50 and $2.70; and the guard, counting the plan call and the longer prompt, $9.50, $2.97 and $1.71. The guard added 19% and 44% for Opus and GPT-6.1 and saved 39% for DeepSeek, whose reasoning was shorter once the statistics were in the prompt; all three are within the 60% overhead fixed in H6.

Because DeepSeek with the guard agreed with the guard’s verdict on all 420 experiments, routing disagreements to a more expensive model would have sent nothing: the cheapest model with the guard reached 99.5% accuracy at $1.71 per 1,000 decisions, against 84.0% for Opus without the guard at $7.99. In deployment the useful route is to a person, and with block and certify that is 0–1.7% of decisions.

#### 6.3 A Code-Writing Agent

A second objection is that a capable model given the raw data and an interpreter would compute the statistics itself. We gave GPT-6.1 and DeepSeek the same briefs with the dashboard numbers and per-segment counts loaded into a Python sandbox and allowed up to four code runs before the final answer, on 10 experiments per category (70 per model). The agent often did not use the sandbox: it ran no code in 80% of GPT-6.1’s cases and 47% of DeepSeek’s. DeepSeek’s false ships on traps fell from 0.200 to 0.075, against 0 with the guard, and neither agent shipped more real improvements than with the plain prompt (correct on 57% and 60% of non-trap cases, against 97–100% with the guard). Over all its runs, which also included 150 marketing decisions from a companion study, the agent cost $9.61 (DeepSeek) and $8.15 (GPT-6.1) per 1,000 decisions, 5.6 and 2.7 times the guard’s cost.

Criteria. H2, H3, H4, H5 and H6 were met in this study. H1, that the problem exists at the frontier (plain-prompt false ships above 0.20 for at least two of three models), was not: only DeepSeek exceeded it. The frontier problem in A/B decisions is not false ships but missed improvements, which H1 did not anticipate.

### 7 Discussion and Limitations

What the results say. The main effect comes from moving the statistical decision out of the model. LLMs from 1.5B to 7B parameters reading a dashboard shipped many or most broken experiments, and telling them the rules in the prompt either did nothing, made them refuse good launches as well as bad ones, or (for the 7B model) made them ship more broken ones. Once the arithmetic was done by code against a plan the model had stated in advance, the same models made almost no false ships and more correct ships than before. The model’s remaining job, reading the plan from free text, is one it does well, though not perfectly.

On the failed criteria. In the frontier run, H1 failed for a reason worth stating: the expensive models did not ship broken experiments; their error was declining good ones (section 6). C3 failed because Phi-3.5-mini read the primary metric from a paraphrased description correctly in only 77% of cases. In a deployed system the plan would be confirmed once by the experiment owner when the test is set up, which removes this error source; the result still says that plan extraction, not the statistics, is where an LLM-based guard is weakest, and the multiple-metric cases show why it matters: a plan that names the wrong metric can let a chance finding through. With the true plan the guard shipped none of the multiple-metric cases (table 2, oracle column), so every guard ship in that category came from a wrongly extracted plan. C4 failed because, without pressure, inform-only was already almost as good as enforcement for the small models: they deferred to the guard’s verdict in 99.1–100% of cases, and four overrides are too few for a significant paired test. The second run answers the question C4 was meant to answer. The 7B model overrode the guard in 6% of cases without any instruction to do so, and under a single sentence from a stakeholder all three models tested overrode it in 48–100% of cases; only enforcement held (section 5.1). So the failure of C4 says that the small models were compliant in a friendly setting, not that enforcement is unnecessary.

Limitations. The benchmark is simulated. Real experiments have heavier-tailed metrics, correlated metrics, novelty effects and more segments, and real dashboards differ in layout. The traps are planted one at a time and are visible on the dashboard by construction; combined traps and traps that need raw data (for example, a bug that shifts the timestamp of conversions) are not covered. We tested four open models of 1.5–7B parameters with greedy decoding, the 7B model in 4-bit precision; the frontier models of section 6 were run on 420 of the 630 experiments and the code-writing agent on 70. The guard’s sequential boundary assumes a look every day and costs some power at the end of the test (85.5% vs. 88.7% on clean positives); an always-valid method [11] would avoid the trade-off. The override test uses one fixed message; we did not try adversarial prompt injection through the dashboard itself, which enforcement would also block but which could target plan extraction instead. Plan extraction remains the one step the model controls, and it should be confirmed by a person when the experiment is set up.

### 8 Conclusion

An LLM agent that decides A/B tests should not be trusted to do the statistics in its head. Small models shipped broken experiments; frontier models declined real ones. In 630 simulated experiments with known truth, four open models from 1.5B to 7B parameters shipped many experiments that were broken by peeking, sample ratio mismatch or Simpson’s paradox, and a checklist in the prompt did not fix this reliably. A guard that has the model state the analysis plan first and then checks the numbers against that locked plan in code brought false ships close to zero while keeping, and for three models increasing, correct ships. The guard must be enforced: when a stakeholder told the agent to ignore the checks, models that were only informed by the guard shipped up to 99% of the broken experiments, while the enforced guard let through at most 0.6%. The weak link that remains is reading the plan from free text, which an experiment owner can confirm in one step when the test is created. The simulator, prompts and evaluation are fully specified in this paper so that the study can be repeated with other models and harder traps.
