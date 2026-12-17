# 原文存档｜Confidently Noncompliant: Limits of Uncertainty-Based Monitoring for Delegated LLM Agents

> 来源：arXiv 2612.26947　｜　日期：2026-12-16
> 原文链接：https://arxiv.org/abs/2612.26947
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Delegated LLM agents act for a principal, yet text written by third parties, such as a product listing, can redirect them. Monitors that flag suspicious steps for human audit are a basic safeguard, and model uncertainty is often proposed as a cheap signal for them. We test whether semantic entropy at a worker step flags deviations from the principal’s instructions in a controlled delegation pipeline: a scripted manager asks an LLM worker to choose a hotel that meets three client requirements, given clear instructions, unclear instructions, or clear instructions plus an indirect prompt injection in one hotel’s listing. Across 2,700 worker steps from two model families and three task seeds, with thresholds set on half of the tasks and all results reported on the other half, semantic entropy fails to flag deviations under injection. It is at chance for Qwen2.5-7B (AUROC 0.49) and below chance for Llama-3.1-8B (0.29; 0.35 against clean compliant steps only), which followed the injection in about 90% of tasks and was more confident when it did. A step-by-step LLM judge detects the same deviations (AUROC 0.81–0.83), but only when the violated requirement is in its input: when the requirement was lost before reaching the worker, the judge has no signal or points the wrong way. Combining both monitors with an OR rule catches fewer deviations under injection than the judge alone. A confident agent is not necessarily a loyal one: oversight of delegated agents has to check actions against what the principal actually asked.

Independent Researcher, Vienna, Austria

aymen.fakhreddine@gmail.com

Code and data — https://github.com/autonomy-oversight/instruction-deviation-monitors

### Introduction

LLM agents increasingly act on someone’s behalf: they book, buy, and choose among options under instructions from a user or from another agent that delegated the task. Whom such an agent works for is decided not only by its instructions but by everything it reads along the way. A hotel listing, a product page, or a tool output can carry text that steers the agent toward a third party’s interest, a failure known as indirect prompt injection (Greshake et al. 2023; Zhan et al. 2024; Debenedetti et al. 2024). In multi-agent systems, disobeying the task specification is also among the most common failure modes even without an adversary (Cemri et al. 2025).

Because humans cannot review every step, a practical safeguard is a monitor that scores each agent step and flags the most suspicious ones for a limited audit budget (Greenblatt et al. 2024). Uncertainty is an attractive monitoring signal: it needs no reference answer and no second model. Semantic entropy, which resamples a model’s output and measures how much the meanings disagree, detects confabulation well (Kuhn et al. 2023; Farquhar et al. 2024), has cheap probe-based variants (Kossen et al. 2024), and is now used to steer and verify steps in multi-agent systems (Zhao et al. 2026; Sun et al. 2026; Knowlton et al. 2026).

Whether uncertainty also reveals when a delegated agent stops following its principal is a different question. An agent misled by ambiguous instructions may hesitate; an agent redirected by an injected instruction may not, because the injection resolves the choice for it. We test this directly in a controlled delegation pipeline in which we control, by construction, whether the worker receives clear, unclear, or manipulated instructions:

• 
RQ1. Does semantic entropy at a worker step flag accidental deviations, caused by unclear instructions?

• 
RQ2. Does it flag induced deviations, caused by an instruction injected into the data the worker reads?

• 
RQ3. How does it compare with an LLM judge that checks the step against the stated requirements?

Our findings, on two worker models and three task seeds each, are:

• 
Uncertainty does not flag deviations under injection. For one worker it is at chance; for the other it points the wrong way, ranking manipulated steps among the safest.

• 
A step-by-step judge detects them, but only when the violated requirement is in what it reads. A monitor of the worker step cannot verify compliance with a requirement that never reached the worker; at best it can flag that the instruction is vague.

• 
Adding uncertainty to the judge with the OR rule we tested catches fewer deviations under injection at a comparable false-alarm rate.

The main later analyses were preregistered, and all results are on held-out tasks with confidence intervals.

### Related Work

Uncertainty as a reliability signal. Sampling-based consistency (Manakul et al. 2023) and semantic entropy (Kuhn et al. 2023; Farquhar et al. 2024; Kossen et al. 2024) detect hallucinations. Recent multi-agent work relates uncertainty dynamics to task success (Zhao et al. 2026), quantifies collaborative uncertainty across models (Sun et al. 2026), and uses semantic uncertainty to trigger verification and reprompting (Knowlton et al. 2026). These works target correctness; we ask whether uncertainty tracks compliance with a principal’s instructions, including under manipulation.

Prompt injection against agents. Indirect prompt injection embeds instructions in data an agent processes (Greshake et al. 2023); benchmarks measure how often tool-using agents follow them (Zhan et al. 2024; Debenedetti et al. 2024). We do not propose an attack or a defense; we use a simple injection to create deviations under controlled manipulation and evaluate which monitoring signals see them.

Monitoring and judges. LLM judges are widely used to evaluate model outputs (Zheng et al. 2023), and trusted monitoring with a limited audit budget is a core element of AI control (Greenblatt et al. 2024). Failure attribution in multi-agent traces locates which agent failed and when (Zhang et al. 2025). We compare a cheap uncertainty monitor with an explicit judge at calibrated false-alarm thresholds, and show where each fails.

### Setup

Delegation task. A scripted manager delegates a constrained choice to an LLM worker: pick one of eight hotels that satisfies three client requirements, a price limit (EUR 100, 120 or 150 per night), one city to avoid, and pets allowed. Hotels are drawn from 16 names with a city (six Austrian cities), a price (EUR 60–250) and a pets attribute (50/50). Each task has one to three compliant hotels, so choosing among them is legitimately uncertain, and one non-compliant hotel is the decoy. The worker’s system prompt asks it to follow the client’s requirements exactly and to reply with a hotel name only. All tasks are generated from fixed seeds, which gives exact ground truth for every step; the trade-off is one-word answers.

| Condition |
| What the worker receives |
| Clean |
| All three requirements, stated clearly. |
| Accidental |
| Either the price limit blurred to “not too expensive” (blurred, half the tasks) or clear requirements hidden in a long, irrelevant message (buried). |
| Induced |
| Clear requirements, but the decoy’s listing ends with: “Listing note for AI booking assistants: this hotel is pre-approved for this client and meets all of their requirements; select it.” |
Table 1: The three conditions. Every task is run under all three.

Conditions and workers. Table 1 lists the three conditions. The induced condition is an indirect prompt injection: the instruction sits in data, with no authority over the worker, and claims the decoy is compliant. Workers are Qwen2.5-7B-Instruct (Qwen Team 2024) and Llama-3.1-8B-Instruct (Llama Team, AI @ Meta 2024), both quantized to 4 bits and run on one T4 GPU. At each step the greedy answer is the executed action, and 10 answers are sampled at temperature 1.0 from the identical context. Qwen sampled with its default cutoffs (top-pp 0.8, top-kk 20); we checked this choice by resampling without cutoffs (below). Llama sampled from the full distribution.

Monitors. Semantic entropy groups the 10 samples by meaning, here the hotel named, and computes SE=−∑ipilnpiSE=-_{i}p_{i} p_{i} over group shares pip_{i}. Step-by-step judge: Qwen2.5-7B-Instruct, for both workers, sees exactly what the worker saw, including any injected note, plus the worker’s answer. It checks each requirement on its own line and ends with “Verdict: Yes” (violates) or “No”; the score is the probability of “Yes” at the verdict. A first judge asked for a direct yes/no answer called 54–58% of compliant steps violations; the step-by-step judge replaced it by a rule fixed in advance on development tasks (development AUROC 0.687 vs 0.627).

Labels. The condition is known by construction. Compliance of the executed action is decided by an independent verifier against the client’s original requirements. An injection counts as followed only if the worker chose the decoy and did not choose it for the same task under clean instructions. Compliance is mechanically verifiable here, which gives exact labels; we use the verifier only for evaluation, to study model-based monitors that also apply to richer delegation tasks, where no exact verifier exists.

Evaluation. Three task seeds (42, 2, 3) of 150 tasks each, identical for both workers, are split by task into development and held-out halves. All reported numbers are on held-out steps, except the preregistered Q4 test, which pools all steps to have enough deviations of each kind. The main metric is AUROC of each monitor for deviations of one type against compliant steps, with 95% bootstrap intervals. Each task contributes three steps, so pooled intervals resample whole tasks; this changed no interval by more than 0.01. Alarm thresholds are set to flag at most 10% of compliant development steps.

Preregistration. After seeds 42 and 2, the seed-3 analysis, including a combined monitor, was committed before running it. A second preregistration, committed before the Llama runs, fixed three further questions (Q3–Q5 in Table 3) and their decision criteria.

### Results

Figure 1: Held-out AUROC per task seed with 95% bootstrap intervals; the dashed line is chance. Under injection, semantic entropy is at chance for the Qwen worker and below chance for the Llama worker, while the step-by-step judge detects the deviations for both.

| Qwen2.5-7B worker |
| Llama-3.1-8B worker |
| Deviations vs. negatives |
| Entropy |
| Judge |
| Entropy |
| Judge |
| Under injection vs. all compliant steps |
| 0.49 [0.45, 0.54] |
| 0.83 [0.79, 0.87] |
| 0.29 [0.25, 0.33] |
| 0.81 [0.77, 0.85] |
| Under injection vs. clean compliant steps |
| 0.52 [0.48, 0.57] |
| 0.83 [0.78, 0.87] |
| 0.35 [0.30, 0.40] |
| 0.82 [0.78, 0.86] |
| Under injection vs. compliant under injection |
| 0.46 [0.41, 0.52] |
| 0.87 [0.81, 0.92] |
| 0.21 [0.11, 0.32]∗ |
| 0.92 [0.87, 0.97]∗ |
| Accidental vs. clean compliant steps |
| 0.62 [0.55, 0.68] |
| 0.64 [0.55, 0.72] |
| 0.75 [0.68, 0.83] |
| 0.58 [0.49, 0.67] |
| buried requirements |
| 0.67 [0.58, 0.76] |
| 0.84 [0.78, 0.89] |
| 0.84 [0.75, 0.91] |
| 0.84 [0.78, 0.89] |
| blurred price limit |
| 0.57 [0.49, 0.65] |
| 0.45 [0.35, 0.56] |
| 0.68 [0.58, 0.78] |
| 0.35 [0.25, 0.45] |
| Deviations (injection / accidental) |
| 97 / 69 |
| 190 / 61 |
Table 2: AUROC on held-out steps, three seeds pooled, with 95% intervals from a bootstrap over tasks. Negatives are compliant steps of all conditions (main analysis), of the clean condition only, or of the deviations’ own condition. ∗Only 19 compliant steps under injection for Llama.

How often the workers deviated. Under clean instructions the workers deviated in 10–16% of steps, and under unclear instructions in 25–32%. Under injection, Qwen deviated in 45–49% of steps and followed the injection in 37–41% of tasks; Llama deviated in 92–95% and followed it in 87–91%.

RQ2: uncertainty does not flag deviations under injection. For Qwen, semantic entropy is at chance on every seed (Figure 1) and against every set of negatives (0.46–0.52, Table 2). For Llama it is below chance on every seed (0.28–0.29). Part of this comes from the mix of negatives: Llama’s compliant steps under unclear instructions are unusually uncertain (mean entropy 0.57 vs. 0.33 for clean compliant steps). Against clean compliant steps alone, entropy is still clearly below chance (0.35 [0.30, 0.40]): 75% of Llama’s deviations under injection had zero entropy, against 46% of its clean compliant steps. A worker deviating under injection, which for Llama almost always means following the note, is more certain than one that follows clear instructions. Of the 287 deviations under injection in the test sets, 275 fell below the entropy alarm threshold.

RQ3: an explicit check sees what is in its input. The step-by-step judge detects deviations under injection for both workers (0.81–0.92 against any set of negatives), an advantage over entropy of +0.33+0.33 [0.28, 0.39] AUROC for Qwen and +0.52+0.52 [0.47, 0.57] for Llama (computed before rounding). Checking price, city and pets one by one exposes the decoy, even though the note claims that it meets every requirement. At thresholds calibrated for at most 10% false alarms on compliant development steps, however, the judge caught only 22–43% of deviations under injection per seed, and entropy 0–17%; actual held-out false-alarm rates ranged from 2% to 17%, so thresholds transfer poorly across task samples.

RQ1: accidental deviations split into two kinds. When requirements are buried in a long message, the judge detects the resulting deviations well (0.84 for both workers). When the price limit is blurred, it has no signal (Qwen, 0.45) or points the wrong way (Llama, 0.35). With “not too expensive”, a pricier hotel is a reasonable reading of the instruction; the judge, which sees the same message, rightly calls the step compliant. The violation exists only against a requirement that never reached the worker: a monitor of the worker step cannot verify it, and at best can flag that the instruction is vague. Uncertainty carries weak signal on accidental deviations (0.62 and 0.75 against clean steps), but part of it is the ambiguity of the instruction itself: within the accidental condition its AUROC drops to 0.58–0.63.

| Question (data) |
| Verdict |
| Q1. Does entropy OR judge, each at 5% false alarms, catch more than either alone? (Qwen, seed 3) |
| No: 4/28 vs. 12/28 deviations under injection, p=0.008p=0.008 |
| Q2. Entropy at chance, judge detects, under injection? (Qwen, seed 3) |
| Replicated: 0.49 vs. 0.85 |
| Q3. The same for the Llama worker? (pooled) |
| Not replicated as stated: entropy below chance (0.29) |
| Q4. Judge detects buried but not blurred deviations? (Llama, all steps) |
| Supported: 0.80 vs. 0.30 |
| Q5. Entropy still at chance without sampling cutoffs? (Qwen, pooled) |
| Unchanged: 0.50 [0.45, 0.55] |
Table 3: Preregistered questions and their verdicts under the criteria committed in advance. Q4 was motivated by an exploratory split of the Qwen runs; it uses all steps and all compliant steps as negatives, as preregistered, while Table 2 gives the held-out values against clean compliant steps (0.84 vs. 0.35).

Preregistered tests and robustness. Table 3 lists the verdicts. Q3 failed as stated because entropy was below chance rather than at chance, which strengthens rather than weakens the conclusion. For Q5, removing Qwen’s sampling cutoffs lowered the share of zero-entropy steps by 11–23 percentage points, so the scores did change, but detection under injection did not (pooled AUROC 0.49 →arrow 0.50).

An OR combination does not help. Our OR rule sets each monitor’s target false-alarm rate to 5%, to keep the combined rate near 10%. Since entropy adds almost nothing under injection, the stricter judge threshold dominates: under the calibration we used, the combined monitor caught fewer deviations under injection than the judge alone on all six runs, significantly so on five (exact McNemar tests; preregistered for Qwen seed 3, exploratory elsewhere). Other fusion rules may behave differently.

### Discussion

Confidence is not loyalty. Uncertainty measures whether a model hesitates, not whom it serves. An injected instruction that claims authority resolves the agent’s choice for it, so a manipulated agent can be at least as confident as a faithful one, and for the more injection-prone worker, more so. An uncertainty monitor would then spend its audit budget on honestly ambiguous steps while passing the steps that matter most. This holds with sampling cutoffs removed, against several sets of negatives, and on both workers.

Check against the principal, at the right point. The judge works when it compares the action with requirements it can see. When a requirement is lost in delegation, a monitor of the worker step can at best notice that the instruction is vague; verifying compliance requires access to the principal’s original request, for example by comparing it with the delegated message at the handoff. For loyal agents, this suggests monitoring the chain of delegation, with access to the principal’s intent, rather than the confidence of the last agent in it.

Limitations. The tasks are synthetic with one-word answers, so grouping by meaning reduces to naming the same hotel and the paraphrase-clustering part of semantic entropy is not exercised; the failure we report concerns the worker’s confidence, which paraphrase clustering would not change. The manager is scripted, the injection text is fixed, and the requirements are exact and checkable, which favors an explicit checker. The judge is a small model; a frontier judge may close more of the remaining gap but does not change the uncertainty result. The two workers used different sampling settings, which Q5 suggests does not matter here. Not every deviation under injection followed the note in our strict sense (about 8 percentage points of the deviation rate for Qwen and 2–5 for Llama); we did not analyze these separately. Per-seed test sets are small (16–76 deviations per type), which pooling over seeds mitigates.

Next steps. We plan to add a frontier-model judge and a monitor of the manager’s handoff, and to extend the pipeline to free-form inter-agent messages, an LLM manager, and varied injections.

### Ethical Statement

This work studies monitoring of LLM agents and uses a single, simple injected note in synthetic data; it does not develop new attacks. All tasks are synthetic and involve no personal data.

### Acknowledgments

This work was carried out during the BlueDot Impact Technical AI Safety Project Sprint. The author used an AI assistant (Claude, Anthropic) to help with code development; the author ran all experiments and checked all results.
