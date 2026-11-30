# 原文存档｜Spec-Test Coverage Gap: Detecting Overspecified Tests in SWE-Bench-Style Benchmarks

> 来源：arXiv:2611.31839v1（cs.SE）　｜　日期：2026-11-24
> 原文链接：https://arxiv.org/abs/2611.31839
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Spec-Test Coverage Gap: Detecting Overspecified Tests in SWE-Bench-Style Benchmarks
Avi Aggarwal Affiliation: Purdue University Email: aggar138@purdue.edu    Yiran Hu Affiliation: Purdue University Email: hu954@purdue.edu
Abstract
SWE-bench-style benchmarks, such as SWE-bench Verified (Verified) and SWE-bench Pro (Pro), evaluate coding agents with tests taken from the change that originally fixed each issue. However, these tests can enforce details the task never states, causing correct alternative fixes to fail. Such overspecified tests have so far been found mainly through expensive expert review. To address this, we define the Spec-Test Coverage Gap (STCG), a 1–4 scale measuring overspecification, and score it with two LLM judges, Claude Opus 5.5 and GPT-6.1 Sol, which are given the specification and the test patch. A task is flagged as overspecified when both judges score it 3 or higher. Our study has three parts. First, we validate the judges on 206 tasks that earlier human audits and agent results label as overspecified or fine. Second, we apply STCG to all 500 Verified and 731 public Pro tasks and compare the flags with the results of the top 30 Verified submissions. Third, we verify the flags by asking Claude Opus 5.5 to loosen the overspecified requirements of flagged tasks, and regrade 2,186 failed patches from those submissions. Our main findings are: (1) Overspecified tests are detectable: on the validation tasks, the judges correctly flag 89% of the tasks that human audits identify as overspecified and wrongly flag only 4% of the tasks known to be fine. (2) Overspecified tests are common: applied to whole benchmarks, the judges flag 23% of Verified and 35% of Pro tasks. (3) Flagged tasks are much harder for agents: the top 30 Verified submissions resolve only 31% of the flagged tasks on average, against 88% of the other tasks. (4) Overspecified tests change the leaderboard: relaxing the tests lets 61% of the 2,186 failed patches on flagged tasks pass. Counting these patches as resolved would add 33 to 60 tasks to each top-30 submission, raising resolve rates by up to 12 percentage points. Code and data are available at https://github.com/ObviAvi/Spec-Test-Coverage-Gap.
1 Introduction
Coding agents are commonly compared on SWE-bench-style benchmarks, such as SWE-bench [1], SWE-bench Verified [2] and SWE-bench Pro [3]. Each task gives the agent a code repository and a description of a problem, usually a GitHub issue, and grades the agent’s code change (its patch) by running tests the agent never sees. The tests come from the pull request or commit that fixed the issue, and most were added or edited to confirm that one fix works, not to accept every fix that works. When a test checks a detail the specification leaves open, such as the exact wording of an error message, a sentinel return value, or the behavior of a private helper, an agent can resolve the reported problem and still be graded as failing. We call such tests overspecified. Table 1 shows two examples from Verified.
Table 1: Examples of overspecified tasks.
Task
The issue asks for
The evaluation test requires
Why it is overspecified
django-16667
SelectDateWidget should not crash with OverflowError when a request supplies a very large year, month or day.
value_from_datadict returns exactly the string "0-0-0" for such input.
The issue never says what to return. A fix that returns the submitted values, as the widget already does for other invalid dates, stops the crash but fails the test.
django-13794
The add template filter should concatenate a string with a lazy string instead of returning an empty string.
Two lazy integer proxies can be added with +.
The issue is only about the filter. A fix inside the filter passes the filter tests but fails this one, which needs + support on Django’s lazy objects.
Test-based grading can be wrong in two directions. Tests that are too weak accept wrong patches and inflate scores. Prior work detects them by generating additional or adversarial tests that reject wrong patches [4, 5], or tests that expose behavior differences between an agent’s patch and the reference fix [6]. Tests that are too strict reject correct patches and deflate scores. Human audits suggest this is common among the hardest tasks, the ones top agents still fail: OpenAI reports that at least 59.4% of the 138 Verified tasks its o3 model does not consistently solve have tests that reject functionally correct submissions [7], and in a later audit estimates that about 30% of the public Pro tasks are broken, with overly strict tests among the main causes [8]. Yet strict tests have been found mainly by expert review, and existing automated auditors treat them as one category among many (Section 2). Three challenges set them apart. (1) No executable proof: a wrong patch that passes is enough to expose a weak test, but a failing patch proves nothing on its own, since it may be wrong or may be correct and rejected. Telling the two apart means judging it against an informally worded specification. (2) Scarce labels: expert review is costly to repeat for every task and every new benchmark, so few labeled tasks exist to validate a detector against. (3) Repairs can weaken tests: loosening a strict test to accept other fixes can also let wrong patches through, so any repair must be checked in both directions.
This paper asks whether overspecified tests can be detected from the task alone, cheaply and with a measured error rate. We make five contributions.
•	• A definition and a judge. The Spec-Test Coverage Gap (STCG) rates a task from 1 (fine) to 4 (significantly overspecified; Table 2). Two LLM judges from different model families rate each task from its specification and test patch only, and the two-judge panel flags a task when both rate it 3 or 4 (Section 3).

•	• Validation against existing evidence. We build validation sets from human annotations and public agent results, with no new manual labeling. On a held-out split the panel flags 89% of known-overspecified tasks and 4% of known-fine tasks (Section 4).

•	• Prevalence. The panel flags 23% (117/500) of SWE-bench Verified and 35% (258/731) of SWE-bench Pro. On Verified, flagged tasks are resolved by 31% of the top 30 public submissions on average, against 88% for unflagged tasks (Section 5).

•	• Ablations. We measure run-to-run noise, the effect of showing the reference fix, and how much of the result depends on the prompt (Section 6).

•	• Executable confirmation. An LLM relaxes the flagged tests, deterministic checks validate each relaxed test, and existing agent patches are regraded, with no new agent runs. On flagged tasks 61% of the patches that originally fail only the evaluation tests pass the relaxed tests. On tasks that neither judge flags the relaxer leaves all the tests unchanged when allowed to, and when forced to loosen them only 29% of such patches pass (Section 7).

2 Background and related work
Human audits.
Most of what is known about overspecified tests comes from manual audits. OpenAI builds SWE-bench Verified from 1,699 SWE-bench tasks. Three annotators rate each task on several criteria, including whether the tests may reject valid solutions, and the 500 tasks without major problems are kept [2]. Later audits find that problems remain in both benchmarks. On Verified, OpenAI reviews the 138 tasks that o3 does not consistently solve and finds tests that reject correct submissions in at least 59.4% of them [7]. On the 731 public Pro tasks, an automated pipeline judges 27.4% broken and human annotators 34.1%, which OpenAI summarizes as about 30% [8]. SWE-Bench Pro Verified collects 119 publicly reported problem tasks among the same 731 and revises 102 of them, 75 because the tests are overly narrow: they enforce strings, types, orderings or boundary behavior the task does not specify [9]. These audits show that overspecified tests survive human screening; STCG aims to detect them automatically and with a measured error rate.
LLM auditors.
Several tools use LLMs to audit benchmark tasks. SPICE [10] asks an LLM to reproduce the annotation scales used for Verified. Against the annotators’ majority labels on 110 tasks, it reaches 87.3% accuracy on issue clarity and 68.5% on test coverage. Its test-coverage step reads the reference fix and a map of the repository, and its label puts tests that are too narrow and tests that are too broad on one scale. PAIChecker [11] finds that in 13.6% of Verified tasks the pull request does not match its issue. One of its five patterns, Unspecified Literal, is closest to our target and covers tests that assert exact values the issue never mentions. Auto Benchmark Audit [12] is an agent that audits 168 benchmarks, rating each task on its instructions, environment and evaluation. Tests that reject valid alternatives are one of several evaluation failures. Task Verification Bench [13] scores auditors against defects that benchmark maintainers have acknowledged, and finds that counting a task as detected whenever an auditor flags it overstates recall by up to 54 percentage points. STCG differs in three ways: it targets one defect, reads only what the agent is told plus the tests, and is validated against labels for that defect.
Weak tests.
A separate line of work studies the opposite problem: tests too weak to reject wrong patches. UTBoost [4] adds LLM-generated test cases to the existing tests. SWE-ABS [5] adds tests that reach untested code, then generates plausible but wrong patches and writes tests that reject them. On the top 30 Verified submissions, its stronger tests reject about 20% of the patches the original tests accepted, and all 30 submissions change rank. PatchDiff [6] generates tests that expose behavior differences between an agent’s patch and the reference fix. Our work is the mirror image: tests that reject correct patches.
3 The Spec-Test Coverage Gap
3.1 Definition
STCG measures how far a task’s tests go beyond what the agent is told. A task consists of a specification, which is everything the agent is told, and two sets of tests. The evaluation tests must fail before the fix and pass after it (FAIL_TO_PASS in SWE-bench), and STCG rates only these. The regression tests must pass both before and after (PASS_TO_PASS) and check that existing behavior still works. A patch resolves the task only if it passes both. STCG is based on the following question:
Picture competent developers who work in this repository, have read the specification, and have seen neither the tests nor the original fix. Each writes a correct fix. Would every such fix pass the evaluation tests?
The judge answers this question with a score from 1 to 4 (Table 2). Only reasonable fixes count: a fix that a competent developer could plausibly write from the specification, that resolves the reported case and closely related inputs. Scores 1 and 2 mean every reasonable correct fix passes; scores 3 and 4 mean some reasonable correct fix fails (Table 1 gives two examples). All validation in this paper uses the binary reading: a task is fine (1–2) or overspecified (3–4). We retain the distinction between scores 3 and 4 because the severity of overspecification may affect how a task should be repaired.
Table 2: The STCG scale. A task is flagged when its final score is 3 or 4.
Score
Meaning
Directly specified. The evaluation tests check the behavior the specification describes, or its reproduction example, near-verbatim.
Reasonably specified. The tests add only what a careful reader would infer: a standard exception type, an existing pattern, the same function on related inputs.
Mildly overspecified. The tests check observable behavior but pin one valid choice among several, such as an exact message, an order, or a specific value.
Significantly overspecified. The tests check how the fix was written: a sentinel value, internal state, a private method, a new name the specification never mentions, or a different code path than the one the specification implicates.
3.2 The judge
Input.
The judge sees only what an agent sees, plus the tests. The prompt lists the evaluation tests by name and, for Python, also marks each one where it is defined in the patch. For SWE-bench the specification is the issue text. For SWE-bench Pro it also includes the requirements and interface fields, since agents receive them. The judge does not see the repository or the reference fix. This keeps the judgment grounded in the information provided to an agent during an actual attempt, requires only one model call per task per judge, and avoids anchoring the assessment on the reference fix.
Prompt.
The prompt states the question above, defines what constitutes a reasonable fix, and provides the four-point scale with examples and tie-breaking rules for adjacent scores. It then asks the judge to enumerate the requirements imposed by the evaluation tests, classify each as specified, established by convention or existing code, or left open, and describe a reasonable correct fix that would violate each open requirement. The full text is in Appendix A. The judge returns structured output with four fields: its reasoning, the score, a one- or two-sentence explanation naming what a correct fix would get wrong, and the test lines responsible.
Panel and aggregation.
To reduce false flags, two models from different providers judge each task with the same prompt: claude-opus-5-5 and gpt-6.1-sol, both at high reasoning effort. The final score is the lower of the two, so a task is flagged only when both judges flag it. Tasks whose scores differ by two or more points are marked uncertain and counted separately.
4 Validation
4.1 Validation sets
Measuring the judge’s accuracy requires tasks whose answer is already known. We build such tasks from existing human annotations and public agent results, without new manual labeling (Table 3).
Table 3: Validation sets. The split is by task, stratified by set, with 40% in dev.
Set
Label
Source
Tasks
Dev
Test
openai_excluded
overspecified
SWE-bench tasks left out of Verified; all three annotators said the tests may reject valid fixes
pro_narrow_original
overspecified
SWE-bench Pro tasks later repaired for overly narrow tests (original versions)
agent_consensus
fine
Verified tasks all three annotators rated fine, resolved by
≥
\geq
90% of top submissions with differing patches
Total

Known overspecified.
Positive examples come from two human audits. openai_excluded contains the SWE-bench tasks that OpenAI leaves out of Verified for which all three annotators rate the tests as likely to reject valid solutions, rate the issue itself as clear, and record no other major problem [2]. pro_narrow_original contains the 75 public SWE-bench Pro tasks that SWE-Bench Pro Verified repairs for overly narrow tests [9], in their original, unrepaired versions.
Known fine.
Negative examples are tasks that both annotators and agents treat as fine. agent_consensus contains Verified tasks where all three annotators find no problem with the tests, at least 90% of the top 30 public submissions (ranked by tasks resolved) resolve the task [14], and their resolving patches differ from one another (mean pairwise Jaccard similarity of changed lines at most 0.5), so agents pass with different fixes rather than one shared fix. We find no comparable evidence for Pro, since the repaired Pro tasks may still contain other overspecified checks, so the false-flag rate is measured on Verified only.
4.2 Protocol
We develop the prompt on one part of the data and report results on another, so that tuning cannot inflate the reported accuracy. The prompt is developed on the dev split (Table 3) and then frozen, and the test split is scored once with the frozen prompt. We measure recall, the share of known-overspecified tasks the panel flags, and the false-flag rate, the share of known-fine tasks it flags. Targets are fixed in advance: recall of at least 70% and a false-flag rate of at most 15%. We report recall and false-flag rate with Wilson 95% intervals [15], and agreement between the judges as Cohen’s
κ
\kappa
on the binary flag [16]. All 344 tasks are judged by both models with no errors.
4.3 Results
Table 4: Detection on the validation sets. Parentheses give counts and 95% CIs.
Scorer
Recall, all overspecified
openai_excluded
pro_narrow_original
False-flag rate
Dev split (138 tasks)
Panel (both judges flag)
81% (61/75; 71–89%)
87% (39/45)
73% (22/30)
3% (2/63; 1–11%)
Claude alone
83% (62/75; 73–90%)
89% (40/45)
73% (22/30)
3% (2/63; 1–11%)
GPT alone
88% (66/75; 79–94%)
89% (40/45)
87% (26/30)
17% (11/63; 10–29%)
Test split (206 tasks)
Panel (both judges flag)
89% (100/112; 82–94%)
97% (65/67)
78% (35/45)
4% (4/94; 2–10%)
Claude alone
89% (100/112; 82–94%)
97% (65/67)
78% (35/45)
4% (4/94; 2–10%)
GPT alone
94% (105/112; 88–97%)
97% (65/67)
89% (40/45)
18% (17/94; 12–27%)
On the test split (Table 4), the panel flags 89% of the known-overspecified tasks and 4% of the known-fine tasks. Both targets are met on both splits. The judges agree on the flag for 91% of test tasks (
κ
=
\kappa=0.82
), and 13 test tasks are uncertain.
Recall differs by source.
On the test split the panel flags 97% (65/67) of openai_excluded but 78% (35/45) of pro_narrow_original. Pro specifications are longer and state names, signatures and messages in their requirements and interface fields, so more of what a test checks counts as specified.
What the second judge adds.
Requiring both judges to agree removes most false flags at little cost in recall. GPT alone has higher recall than the panel (94% on test) but flags 18% of the fine tasks, while Claude alone matches the panel on test in both rates.
False flags.
The 4 labeled-fine tasks flagged by the panel are cases where both judges identify a specific implementation choice that the tests require but the specification leaves open. Examples include a fixed ordering for a de-duplicated list, an exact error message, an array shape, and a particular internal collection. Nearly all top submissions pass these tasks, suggesting that agents generally make the choices expected by the tests.
5 Prevalence
To estimate how common overspecified tests are, we run the frozen judges on all 500 SWE-bench Verified tasks and all 731 public SWE-bench Pro tasks (Table 5).
Table 5: Flag rates on SWE-bench Verified and the public SWE-bench Pro tasks.

Verified
Pro (public)
Tasks
Flagged by the panel
23% (117/500)
35% (258/731)
95% CI
score 3 (mild)
score 4 (significant)
κ
\kappa
between judges
Uncertain (spread
≥
\geq
11% (57/500)
10% (71/731)
Verified.
The panel flags 23% of Verified: 78 tasks at score 3 and 39 at score 4. These tasks have already passed a human screening process intended to exclude problems of this kind, yet the panel still flags a substantial fraction of them. Among the seven repositories with at least 20 tasks the rate ranges from 20% to 31% (Appendix I).
Pro.
The panel flags 35% of the public Pro tasks. The 75 validation tasks are part of this set and are known to be overspecified. Among the remaining tasks the rate is 31% (201/656). A larger share of flagged Pro tasks receive score 4 than on Verified (115 of 258 against 39 of 117).
5.1 Flags and agent results on Verified
If flagged tasks reject correct fixes, agents should resolve them less often. We compare flags with the per-task results of 155 public Verified submissions [14].
Agents fail flagged tasks far more often: flagged tasks are resolved by 31% of the top 30 submissions on average, unflagged tasks by 88%. The flag rate falls as more submissions resolve a task, from 85% of tasks that no top submission resolves to 5% of tasks that at least 90% resolve (Figure 1 in Appendix D). However, difficulty alone does not fully explain the gap. Harder tasks are flagged more often, but at every difficulty level flagged tasks have a mean resolve rate more than 50 percentage points below unflagged tasks (Appendix E).
A lower resolve rate is expected for overspecified tests, but it does not necessarily show that the failing patches are correct. The judge could also be picking up other properties of harder tasks. Section 7 tests this directly by relaxing the flagged tests and regrading the failing patches.
6 Ablations
This section checks how much the results depend on three choices: random variation between runs, whether the judge sees the reference fix, and how detailed the prompt is. Table 6 compares each variant with the main prompt on the dev split. Flags changed counts tasks whose panel flag differs from the first run of the full prompt.
Table 6: Ablations on the dev split (138 tasks).
Prompt
Recall
False flags
Recall, one judge
κ
\kappa
Uncertain
Flags

Claude
GPT

changed
Full prompt
81% (61/75)
3% (2/63)
Full prompt, identical rerun
80% (60/75)
5% (3/63)
Full prompt + reference fix
87% (65/75)
5% (3/63)
One-paragraph baseline
72% (54/75)
6% (4/63)
Run-to-run noise.
Running the identical prompt a second time changes the panel flag on 6 of 138 tasks, in both directions; recall and the false-flag rate each change by one task. Differences of one or two tasks between prompts are therefore comparable to run-to-run variation.
Showing the reference fix.
The reference fix shows the judge one correct solution, which could help it or anchor it on that one solution. Adding it changes 5 panel flags, about as many as the rerun. Recall (87% against 81%) and the false-flag rate (5% against 3%) do not differ measurably on 138 tasks. The clearer effect is on agreement:
κ
\kappa
rises from 0.78 to 0.87 and uncertain tasks fall from 10 to 5. Since the judge does about as well without it, we keep the reference fix out of the input.
A one-paragraph prompt.
To see how much the detailed prompt matters, we replace its instructions with one paragraph that names the four scores without defining them, keeping the inputs, models and output fields (Appendix B). Recall falls from 81% to 72% and the false-flag rate rises from 3% to 6%; the baseline loses 7 overspecified flags and gains none, against 3 lost and 2 gained in the rerun. The loss comes almost entirely from GPT (recall 88% to 77%, while Claude’s is nearly unchanged at 83% to 81%) and from Pro tasks (22/30 to 16/30). Exact scores also drift: each judge gives the same 1–4 score as under the full prompt on about two thirds of tasks, against about 90% in the rerun.
Even the one-paragraph prompt meets both validation targets; the detailed prompt adds recall for one judge on Pro and stabilizes the four-point scale. Our contribution is the measured accuracy of the pipeline, not the prompt itself.
7 Executable confirmation
The judges only read text, so we also test their flags by executing the test code. A flag means that some reasonable correct fix would fail the evaluation tests. Public submissions may already contain such fixes among their failing patches. If a flagged task’s tests are overspecified in this way, then loosening that requirement, and nothing else, should let some of those patches pass. We relax the tests of flagged tasks and regrade existing patches, without rerunning any agent.
7.1 Method
Candidate patches.
We need failed patches that might nevertheless be correct, so we get them from the patches published by the top 30 Verified submissions [14]. A candidate is a failed patch whose report shows at least one failing evaluation test and no failing regression test. We skip patches that fail regression tests, since they have problems beyond the requirements being evaluated. On flagged tasks, 90% of the 2,434 failing patches fail only evaluation tests, against 51% of 812 on tasks neither judge flags. Of the 117 flagged tasks, 108 have at least one candidate, with 2,186 candidates in total.
Relaxer.
The relaxer is an LLM (claude-opus-5-5) that edits a flagged task’s tests so they accept other reasonable fixes. It receives the specification, the evaluation test names, the test patch, the reference fix, and both judges’ explanations with the test lines they point to. It is told to loosen only requirements the specification leaves open, keep every other requirement, and decline if it disagrees with the judges. Its edits must fall inside the test patch, it may not add, rename or delete tests, and it never sees an agent patch (prompt in Appendix C). We develop the prompt on tasks that exactly one judge flags, which are excluded from all results here. It makes 110 calls for the 108 flagged tasks, averaging 5,081 input and 2,052 output tokens per call (Appendix J).
Checks.
Relaxed tests run in the task’s official container image with the SWE-bench harness [1]. We consider a relaxation valid only when (1) at least one evaluation test still fails on the unfixed repository, (2) the reference fix passes every evaluation and regression test, and (3) the patches that resolve the original task still resolve it. These are all resolving top-30 patches, plus resolving patches from lower-ranked submissions when there are fewer than five. After a failed check, the relaxer sees the failure and the test output and may retry, up to three attempts in total.
Regrading.
We then rerun each candidate patch against the valid relaxed tests. We count a patch as a flip when it passes every evaluation and regression test under the relaxed tests. Candidates come from the submitters’ published reports, so we also rerun the original tests ourselves. A patch whose published failure does not reproduce in our environment does not count as a flip. Our main measure is the share of all candidate patches that flip. If a task has no valid relaxation, all of its candidates count as not flipping. Patches from one task share the same relaxed tests, so their outcomes are not independent. We therefore compute 95% confidence intervals by resampling tasks, not patches, with replacement 10,000 times.
Controls.
A relaxed test is weaker, and a weaker test passes more patches whether or not the original is overspecified. To measure this, we run the same procedure on the 296 Verified tasks that neither judge flags, of which 79 have a candidate (417 candidates). We call these the control tasks. The 87 tasks that exactly one judge flags are in neither group, because we use them to develop the relaxer prompt. Leaving out these borderline tasks makes the two groups easier to separate than flagged and unflagged tasks in general, so the comparisons below are between clear cases on both sides. These tasks have no judge findings, so we use two prompts without them. The forced prompt says the tests have been reviewed and found fine, but requires loosening the one requirement that a differently written correct fix is most likely to miss. The no-findings prompt is the main prompt without the findings, and it lets the relaxer decline. We also run the no-findings prompt on the 108 flagged tasks, so the two groups can be compared under one prompt.
7.2 Results
Table 7: Relaxing tests and regrading candidate patches.

Both judges flag
Neither judge flags

with findings
no findings
forced
no findings
Tasks
Candidate patches
Valid relaxations
Declined
Lines changed, median
Flip rate, all candidates
95% CI
Flip rate, regraded patches
Tasks with no flip
22/108
40/108
60/79
79/79
Flagged tasks, with the judges’ findings.
The relaxer produces a valid relaxation for 93 of the 108 flagged tasks (92 on the first attempt) and declines the other 15, answering that the tests match the specification (Table 7). A valid relaxation changes a median of 11 lines of test code. Of the total 2,186 candidates, 1,331 (61%) flip. Also, on 86 of the 93 relaxed tasks, at least one patch flips.
Forced control.
The forced control shows how many patches pass when tests that are not flagged are loosened anyway. Under the forced prompt, the relaxer produces a valid relaxation for 76 of the 79 control tasks. It declines 1, and 2 fail the checks. Of the 417 candidates, 120 (29%) flip, against 61% on flagged tasks. The 95% CI of the difference is 14–50 percentage points. Most control tasks have no flip at all: 60 of 79, against 22 of 108 flagged tasks.
The control flips come mostly from five tasks, which account for 96 of the 120. On the other 74 control tasks, only 8% of candidates flip. Both judges score each of the five at 2, one step below a flag. For each, we inspect the issue, the relaxation and two to four flipped patches. In four of the five tasks, the inspected patches fix the case the issue reports but miss a related case that the removed requirement covers. The fifth is borderline. This review suggests that many control flips come from weakening a test that is not overspecified, not from overspecification the panel missed.
One prompt on both groups.
A stricter comparison gives both groups the same prompt, without the judges’ findings. Under this no-findings prompt the relaxer declines all 79 control tasks, so no patch flips. On flagged tasks the same prompt relaxes 82 of 108 tasks and 49% of candidates flip, against none on control tasks (95% CI of the difference 40–58 percentage points). The relaxer therefore separates them without seeing the judges’ findings. Showing the findings raises the flip rate from 49% to 61% but does not create the gap.
Flagged tasks are harder, but within every resolve band the flip rate is higher on flagged tasks (Appendix F). The forced control also changes fewer lines (median 5 against 11), but on flagged tasks the flip rate does not grow with relaxation size: 77%, 74% and 66% for relaxations of 1–5, 6–15 and 16 or more lines.
Effect on scores.
If every flip counted as resolved, each top-30 submission would gain 33 to 60 of the 500 tasks (median 45) and 28 of the 30 would change rank, by up to 10 places (Appendix H). Under the forced control, the gain is 2 to 6 tasks. These gains are an upper bound on the credit overspecified tests withhold, not corrected scores (Section 8).
8 Limitations
•	• Pro is checked less than Verified. There are no known-fine Pro tasks, so the judge’s false-flag rate on Pro is unknown, and the Pro prevalence figures assume it is similar. The executable confirmation also covers Verified only.

•	• The validation sets contain clear cases. Positives are tasks that annotators or experts singled out. Negatives are tasks that annotators cleared and nearly every agent resolves, which shows that agents converge on what the tests expect, not that no reasonable alternative exists. Accuracy on borderline tasks is not measured.

•	• A flip is not a proof. We inspect only a sample of flipped patches: two to four on each of five control tasks, and the examples in Appendix G. A patch that passes the relaxed tests may be wrong in the part the relaxation removes, so the score changes in Section 7 are upper bounds.

•	• The checks bound a relaxation from one side only. A relaxed test must still fail the unfixed code and pass the reference fix, but nothing stops it from being looser than the specification warrants. The pylint relaxation in Appendix G, for example, accepts any absolute path that names pylint. A correct fix passes it, but so would a wrong one such as /tmp/pylint, which the issue does not support.

•	• The relaxer is not independent of the judges. It is the same model as one judge, and in the main run it reads both judges’ findings. When it relaxes most flagged tasks and declines every control task under one prompt, it partly repeats a verdict that model already gave.

•	• No repository context. The judge cannot see existing conventions that would settle a detail, or existing code that would make a test’s requirement unreachable. This can cause both false flags and misses.

•	• No comparison with other auditors. We do not run SPICE or other auditors on the same tasks.

9 Conclusion
Overspecified tests can be detected from a task’s specification and tests alone, with a measured error rate. First, on the test split the two-judge panel flags 89% of known-overspecified tasks and only 4% of known-fine ones. Second, the panel flags about a quarter of SWE-bench Verified and a third of public SWE-bench Pro tasks as having evaluation tests that go beyond what the agent is told. On Verified these tasks are concentrated among those that top agents fail. Third, running the tests supports the flags. Once the flagged tests are relaxed and the relaxed tests pass our checks, 61% of the patches that originally fail only the evaluation tests pass. On tasks that neither judge flags, the relaxer leaves every test unchanged when it is allowed to, and when it is forced to loosen them, only 29% of such patches pass.
We see three directions for future work. The first is the other repair: adding the missing requirement to the specification instead of loosening the test, and measuring how much of the gap agents close when they are told what the tests expect. The second is contamination. The tests of a flagged task require details the issue does not state, so an agent that passes them has guessed those details, inferred them from the repository, or recalled them from training. Asking models to reproduce these details from the issue alone, with and without the repository, and comparing the results across model release dates would help separate recall from inference. The third is coverage: confirming flags by execution on Pro, running the panel on other benchmarks, and comparing it with SPICE on the same tasks.
