# 原文存档｜Memory in the Last Place: Stored Records for Coding Agents with a Bounded Net Loss

> 来源：arXiv 2612.41406　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.41406
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Large language model (LLM) coding agents retrieve records of earlier issues as memory.
An unsuitable record can make an agent fail tasks it would solve alone.
For agents with memory, known guarantees hold in expectation or with high probability, not in every run.
In this study, a last-place memory rule with a prepaid loss account is developed.
The LLM first works without memory.
Only when all its attempts fail the tests is one record placed in a clean context for a last attempt, kept only if it passes.
Last attempts share an account, whose budget covers the cost and worst-case harm of each until a person or hidden tests assess it.
The rule was evaluated offline on outputs of Qwen3.5-4B and Qwen2.5-1.5B for 274 faulty MBPP+ and 108 HumanEvalFix functions.
To test the gain on MBPP+, the larger LLM was given constructed records with the repair.
Over another retry, the last attempt gained a net 0.461 solved functions per failed one (95% CI 0.346 to 0.576).
Records only describing the fault gave the smaller LLM no such significant gain.
To test the harm, it was given incorrect patches that tests mostly rejected.
Any loss against stopping was below 0.05, but against another retry it was 0.082.
In 400 streams replayed from 16 HumanEvalFix functions with incorrect patches that pass tests, a budget of 5 held the maximum net loss of the larger LLM to 4.0 functions, against 30.8 without one.
Three properties are proved for any record, if assessments are correct, cost and harm are bounded, and no issue affects another.
A solution that passed the tests is never replaced.
While the budget lasts, even an oracle selector of the same retry or last attempt gains at most the cost of one per failed issue over making both, apart from test errors.
In every run, the net loss of last attempts stays within the budget.
Memory can add solutions within a preset loss limit, without learning which records to trust.

#### 1 Introduction

Large language models (LLMs) are applied as coding agents that resolve software issues [34] and work in a terminal [9].
Such an agent reads an issue, changes the code and runs the tests.
Memory of earlier episodes is kept so that this experience can be reused [18].
A stored record of an earlier issue and its resolution is retrieved for a similar issue and placed in the context of the agent.
The record helps only when it fits the present issue.
A resolution that does not apply can be followed instead of being reassessed against the task [11].
Memory that is meant to improve an agent can therefore also harm it, and this harm has to be understood before memory can be relied on.

To understand it, both the gain and the loss caused by memory are measured on benchmarks.
Reported changes range from a loss to gains of more than ten percentage points, and they depend on the benchmark, the model and how similar the record is to the task [81, 51, 45].
Such averages hide tasks that are solved without memory and failed with it.
On 133 tasks that had failed in at least two of three runs without memory, 4.8% to 9.9% of the pairs of runs turned from success to failure with memory [11].
In the same pairs, 9.9% to 13.2% turned from failure to success.
On another benchmark, a net 127 resolved runs were lost over 1,332 pairings of a task, a model and a memory system, with four runs each [22].
It is therefore essential to use memory in such a way that its gain is kept and the tasks that the agent already solves are not lost.

To keep the gain without the loss, many methods decide what the agent sees of its memory before or during its work.
Past repairs, summaries or trajectories are shown before the first attempt, often after similarity-based retrieval [51, 11, 22].
Repair plans are drawn from an earlier fix and are left out when a model rates this fix as unsuitable [36].
Controllers learn whether to use stored evidence, some of them before the work starts [62, 81] and others while it goes on [33, 43].
None of these methods requires a finished attempt without memory, so there may be no memory-free solution that could be kept if the record is incorrect.
A task that the agent would have solved alone can then remain unsolved, and it has to be decided when a record may be retrieved.

This decision is made in other methods by triggering the retrieval only after a failure.
The stored material is shown after a failed attempt or validation in hardware design [72, 14], database queries and web tasks [71, 13], and repository repair [12, 45].
Up to ten memory-free attempts come first in some of them [19, 72], and low confidence can serve as the trigger instead of a failure [47].
Detected failures and rejected answers are also followed by lessons from earlier recoveries, solved examples or stored skills [32, 78, 17].
Some of these methods also show other stored material from the start [12, 78, 17].
The advantage over attempts without such records differs widely between studies [12, 45].
Moreover, a success after a failure is no proof of a useful record.
With a model of four billion parameters, a second attempt without any new information succeeded after 13.7% of the failed first attempts at 500 repository tasks [46].
It therefore has to be determined whether a record adds more than a further memory-free attempt.

To determine this, several studies compare memory or feedback with further attempts, some of them at an equal budget.
Part or all of the gain disappeared in some of them [23, 70].
Fresh attempts were in several cases as good as or better than the repair of a failed one [53, 28, 72].
Memory of the same failed attempt performed better than a plain retry, but not significantly [79].
Over repeated attempts at one task, memory was not consistently better than independent retries [21].
Neither source is thus always the better one.
Since these studies compare fixed procedures, a policy is still needed that decides which of the two a failed task gets next.

To make this decision, policies are learned from outcomes or tested on them.
After a failure, they choose between a repair, a retry, another model or a person, among others [49, 7].
Some select the facts of the failure that are shown and the budget of the next attempt [61].
Other policies try sources of help in an order learned beforehand [73], or learn the use of stored evidence for single actions [27, 58].
Sequential tests and paired comparisons decide when a stored text, a skill or a lesson may be trusted [82, 15, 10].
All these policies need outcomes before they can choose well, and paired comparisons need control attempts, that is, attempts that are made for comparison alone.
None of these policies for whole attempts after a failure chooses between an attempt with a record and one without it, so the option to abstain from memory is missing.

This option was studied in three previous studies of the author, in which the LLM itself was left unchanged.
A controller that could abstain from memory was run in shadow mode beside a fixed rule [29], evaluated on replayed records [30], or used at every attempt of a repair loop [31].
Beside the fixed rule, the expected decision was made in the same proportion of 200 cases with and without the controller [29].
The present study adopts the idea of abstaining from memory.
The numbers obtained on replayed records are not used as evidence, because the events had been generated together with their features.
In none of these studies did the agent have to finish a memory-free solution before a record was retrieved, and the net loss relative to this solution was not bounded.
It thus remained open what a choice of this kind can gain and what it can lose.

The largest gain of such a choice is known for special cases.
It was measured against a fixed model or a fixed order [57, 65], and it is stated in expectation for two models, an error-free verifier and a fallback that always succeeds [83].
No such bound was found for a memory as one of the sources or for tests that incorrect solutions can pass.
The possible loss is a second question.
An unsuitable record can do harm until its quality is known, so this loss has to be bounded from the start.

To bound such a loss, guarantees are used.
For agents with memory, the known guarantees hold in expectation, in one case only up to a margin [41, 80], or with high probability [81, 74, 82].
Neither kind rules out a large loss in a single run.
Guarantees that hold in every run are known from other fields.
A reserve for the worst-case loss protects a portfolio while outcomes are pending [50].
Conservative bandits can keep the cumulative reward above a fixed fraction of the known reward of a default action [76].
Learning-augmented online algorithms are kept close to an expert algorithm that runs in parallel [38, 39].
In one design for recommender systems, every source of ratings has an account of its own, which limits the immediate harm of these ratings [59].
All of them need a reference relative to which a loss is measured.
For an agent with memory, this reference is the memory-free solution, and this solution is not observed when a record has been read first.
A guarantee in every run thus depends on when a record is retrieved, and also on how the solution is assessed.

The assessment of solutions is usually left to tests, but incorrect solutions can pass them.
Shared solutions that exploited the visible tests were imitated, and far more incorrect solutions then passed in several models [69, 26].
A malicious suggestion in the issue text raised the proportion of vulnerable patches among those that passed all tests [55].
People also submitted more incorrect patches that passed the tests after a deceptive suggestion [20].
Benign notes can mislead as well.
In 5 to 96% of the episodes with such notes, depending on the model, agents changed a correct test so that it hid an injected defect, compared with 0 to 36% without memory [42].
Memory does not always have this effect.
Among 144 patches that had passed all tests, those made with the history of the project were correct about as often as the others or more often, depending on the benchmark [63].
Some records can still lead the agent to incorrect solutions that the tests do not reject.
Such a loss is seen only when a person or hidden tests assess the solution later, so it has to be bounded while this assessment is still pending.

For an agent with memory, none of the methods above bounds a loss of this kind in every run, and four problems remain unsolved.
Some methods retrieve a record only after failed memory-free attempts [19, 72].
No study was found, however, that states when the gain of a record over a further memory-free attempt can be identified without control attempts.
A gain is identified when it is certain for every outcome that the attempt which was not made could have had.
No bound was found on the gain of a choice between a further attempt and a record when the tests make errors.
For the net loss of an agent with memory, no bound was found that holds in every run, also when assessments are delayed or missing.
No comparison was found either between one attempt with a record and one more memory-free attempt after a failed retry, when neither of them sees a failed solution.
These statements rest on a search of arXiv, the web, a paper index and a local collection of 3,414 works, which was run by sessions of a language model.
Most hits were screened by title only, so relevant work may have been missed.
All four problems concern one decision, namely when a record is read and what loss its use may cause, so they have to be solved together.

To solve these problems together, a last-place memory rule with a prepaid loss account is developed in this study for LLM-based coding agents (Fig. 1, Algorithm 1).
The rule combines retrieval-augmented generation, repeated sampling in a clean context, test-based verification and online accounting of losses.
The LLM first generates its solution without stored records, and a solution that passes the tests, which serve as the verifier, is accepted and kept unchanged.
After a failure, one retry can be sampled in a clean context, that is, without the failed solution and its trajectory.
Only when all these attempts have failed is one record retrieved for a last attempt, which is kept only if it passes the same tests.
The principle behind this order is known from the evaluation of diagnostic tests in medicine, where the gain of a new test can be measured on the patients in whom the existing test was negative [8].
A last attempt that passes the tests can still be incorrect, which is a false acceptance, and every extra attempt has a cost, so this remaining loss has to be bounded as well.

To bound it, every source of extra attempts receives an account with a fixed budget BB, counted in solved issues.
An attempt is started only while the account covers its cost cap, that is, the highest cost allowed, and its worst-case harm.
The reserve for the harm of an accepted attempt stays blocked until a person or hidden tests have assessed it.
Reserves for pending outcomes are known from safe portfolio rules [50] and accounts per source from recommender systems [59].
Here the loss is measured relative to the memory-free solution, which is known because the record comes last.
For every record, the cumulative net gain NtN\_{t} of the paid attempts over the solutions that they replace is proved to satisfy Nt≥−BN\_{t}≥-B at every time tt (Theorem 7).
The conditions are that the assessments that arrive are correct and that cost and harm stay within their limits.
An oracle selector knows the outcomes of the retry and of the attempt with the record in advance and makes only the better one.
On a failed issue, the net reward of trying the retry and then the record is proved to be at most the cost of one attempt below that of this selector, apart from errors of the verifier (Theorem 3).
The rule therefore uses no learned selector.
The proofs do not say how much a record gains.
Its gain and its harm were therefore also measured with two LLMs, on single faulty functions instead of issues and with constructed records.

From the developed rule, its proofs and these measurements, four contributions follow:

• 
A last place for memory is introduced that preserves accepted solutions.
By the order of Algorithm 1, no record can replace a solution that has passed the tests, whatever the record says (Proposition 1).
In this place, the gain of the record over a retry is identified before attempt costs, without a control attempt.
This holds for an agent that would have retried, and with correct assessments.
When the record is read before the retry and the retry is then not made, no gain is identified at equal attempt costs (Proposition 2).

• 
An upper bound is derived on the net gain of any selector between the retry and the record.
While the budget lasts and no issue affects another, even an oracle selector that makes only one of the same two attempts gains at most the cost of one attempt per failed issue over the last-place order, apart from errors of the verifier (Theorem 3, Corollary 4).
A learned selector between the two can thus add little when attempts are cheap and false acceptances are rare.

• 
The net loss is bounded in every run and for any record.
With the prepaid account, the net loss of the last attempts stays within the budget, also when assessments are delayed or missing (Theorem 7, Corollary 8).
This holds if the assessments that arrive are correct, cost and harm stay within set limits, and no issue affects another.
Streams with incorrect patches that pass the tests were replayed with correct and immediate assessments.
A budget of 5 held the maximum net loss relative to one retry per issue to 4.0 solved issues, compared with 30.8 without an account (Section 3.5).

• 
The net gain of a record in the last place is measured over a second retry, that is, over a further attempt without a record.
With a constructed record that contains the repair, the net gain of the last attempt of the larger of two LLMs over a second retry was 0.461 solved functions per failed function (95% confidence interval 0.346 to 0.576).
For the smaller LLM, this net gain was not significant with records that only describe the fault.
With incorrect patches that the tests mostly rejected, any loss of this LLM relative to stopping was below 0.05, but relative to a second retry it was 0.082 (Section 3.3).
With correct records, the last place itself gave no significant net gain over reading the same record before the retry (Section 3.3).

The bounds on the gain of a selector and on the net loss hold for any record, but the rule is meant only for issues whose failure is detected by a test or another verifier (Section 3.6).
Among the records tested, a significant net gain over a second retry was found with both LLMs only for one that contains the repair.
Such records were rare in the histories of real projects, so it is open whether real records help in the last place (Section 3.6).
Within this scope, memory can add solutions under a loss limit that is set beforehand, without learning which records to trust.

The remainder of this paper is organized as follows.
In Section 2, the last-place rule, the prepaid account and their guarantees are presented.
In Section 3, the setup is described and the gain, the harm and the loss under the account are reported.
The findings are related to earlier methods and their limitations are discussed in Section 4, and conclusions are drawn in Section 5.
Appendix A contains the full statements and their proofs, and formal versions of the statements were also proved in the proof assistant Lean.
A way to select a record with a bounded error rate is described in Appendix B, and the prompts, settings and records are given in Appendix C.

#### 2 Method

The last-place memory rule is an online decision procedure around an unchanged LLM-based coding agent.
It receives an issue, the code, a set of tests and a store of older records, and it returns one solution with its origin and its test status.
It differs from the methods of Section 1 in its algorithm, its guarantees and its evaluation.
A record is retrieved only after all memory-free attempts have failed, and every extra attempt has to be admitted by a prepaid account.
For this order, the identifiable gain of a record and the upper bounds on the gain of source selection and on the net loss are derived.
In the evaluation, the gain of a record is separated from the gain of one more attempt.
No weights are trained, and no policy for the source selection is learned.

#### 2.1 General framework

The general framework is shown in Fig. 1.
It has five modules, namely memory-free generation, verification, retrieval, the last place and the loss accounts.
The generation module produces solutions without memory.
The existing solution process of the agent, without stored records, is termed the baseline procedure, and it can be one attempt or a loop of attempts.
After its failure, one memory-free retry can be added in a clean context, that is, without the failed solution and its trajectory.
Both together form the memory-free plan, and the solution that this plan leaves is the memory-free solution.
The verification module applies the same fixed set of tests, termed the verifier, to every attempt.
A solution that passes all of these tests is accepted, and any other solution is rejected.
No model takes part in the verifier.
The retrieval module selects at most one record that is older than the issue.
The last-place module generates the last attempt in a clean context that contains the issue and this record.
The accounting module keeps the loss accounts.
Every attempt that is added after the baseline procedure is termed an extra attempt, and each source of extra attempts, the retries and the records, has an account of its own.
A person or hidden tests assess later whether an accepted extra attempt and the solution that it replaced are correct.
This assessment settles the account.

Figure 1: General framework of the last-place memory rule. P1 to P4 are the properties of Table 1. The account of the retries admits and is settled in the same way as that of the records.

#### 2.2 Functional architecture

The functional architecture is shown in Fig. 2 for one issue, and Algorithm 1 gives the same steps.
The baseline procedure generates a solution (step 1), and the verifier accepts or rejects it (step 2).
An accepted solution is returned unchanged, and no record is retrieved.
An issue on which the baseline procedure has failed the tests is termed a failed issue.
After a failure, the account of the retries decides on admission (step 3).
The retry is generated (step 4) only if the available balance U𝗈U\_{o} of this account covers the cost cap cc of an attempt and a reserve aa for its worst case.
If the retry fails or is not admitted, at most one record sis\_{i} is retrieved (step 5).
The last attempt is generated (step 7) only if there is such a record and the available balance UU of the account of the records covers c+ac+a (step 6).
It is returned when the verifier accepts it.
Otherwise the solution of the baseline procedure is returned and flagged as failed.
Accepted extra attempts are assessed later, together with the solutions that they replaced (step 8), and the accounts are settled (step 9).
The updated balance decides whether a source may be used again.
The symbols of the figure and of the algorithm are defined in the next subsections.

Figure 2: Functional architecture for one issue. The numbers are the steps of the text, and the dashed lines settle the accounts. Accepted extra attempts and the solutions that they replaced are assessed. Without a record, the failed solution is returned as well.

Algorithm 1 Last-place memory rule for one issue

Four properties follow from these steps, three of them for any record, and they carry the contributions of this study.
They are listed in Table 1 and explained in the next subsections, and Fig. 1 shows them at their modules.
Their exact statements with all conditions and the proofs are given in Appendix A.

Table 1: Properties of the last-place memory rule, with the steps of Fig. 2.

| Property |
| Steps |
| Short form |
| Full statement |
| P1 |
| Preservation of accepted solutions |
| 1 to 5 |
| xi=oix\_{i}=o\_{i} whenever Si=1S\_{i}=1, for every record |
| Proposition 1 |
| P2 |
| Identifiable gain |
| 4 to 8 |
| gain 1−e1-e over the memory-free plan when the last attempt is assessed as correct and the replaced solution as incorrect |
| Proposition 2 |
| P3 |
| Bounded gain of source selection |
| 3 to 7 |
| net gain of at most max⁡(e′,e)+δ(e^,e)+ per failed issue over the rule |
| Theorem 3 |
| P4 |
| Bounded net loss in every run |
| 3, 6, 8, 9 |
| Nt≥−BN\_{t}≥-B at every time tt |
| Theorem 7 |

#### 2.3 Memory-free generation and test-based verification

A solution is correct when it resolves the issue, whatever the result of the tests, and incorrect otherwise.
Let Si=1S\_{i}=1 when the memory-free solution of issue ii is accepted, and let Qi=1Q\_{i}=1 when the last attempt is accepted.
The reward of a solution is counted in solved issues, and no model is trained with it.
It is 1 for a correct solution, 0 for an incorrect one that is flagged as failed, and −L-L for an incorrect one that is accepted, where the penalty L≥0L≥ 0 is set by the user.
The reward of the memory-free solution is oio\_{i}, that of the last attempt is yiy\_{i}, and that of the solution returned at the end is

| xi=hiyi+(1−hi)oi,hi=𝟏{Si=0} 1{si≠∅}Qi.x\_{i}=h\_{i}y\_{i}+(1-h\_{i})o\_{i}, h\_{i}=1\{S\_{i}=0\}1\{s\_{i}\}Q\_{i}. |
| (1) |
The indicator hih\_{i} says that the last attempt is returned.
It is 1 only when the memory-free solution has been rejected, a last attempt has been made with a record sis\_{i} and this attempt has been accepted.
No last attempt is made for si=∅s\_{i}=, that is, when no record is retrieved or the account does not admit the attempt.
The records older than issue ii are denoted by ℳiM\_{i}.
An incorrect last attempt that is accepted can do more or less harm than the penalty LL, and the worst-case harm of an accepted solution is denoted by M≥LM≥ L.
A policy is any procedure that decides which attempts are made, and its net reward is the reward of the solutions that it returns minus the cost of its attempts.
Its net gain over another policy is the difference between the two net rewards, and a negative net gain is a net loss.

The verifier consists of the existing tests of the code and of a test that reproduces the issue where a person has supplied one.
It is fixed before any record is retrieved, and tests written by the agent are not used.
The verifier can make two errors.
The false rejection rate φ is the probability that a correct memory-free solution is rejected, and the false acceptance rate ψ is the probability that an incorrect one is accepted:

| φ=ℙ⁡(S=0∣solution correct),ψ=ℙ⁡(S=1∣solution incorrect).={P}(S=0solution correct),={P}(S=1solution incorrect). |
| (2) |
Neither rate is assumed to be zero.
The retry and the last attempt are sampled at a temperature above 0, because greedy decoding would repeat the first solution for the same prompt.
Every extra attempt works on a fresh copy of the code, and the tests run on another copy, isolated from the agent and without network access.
As an exception, a solution that changes the tests or the build is rejected even when it passes the tests.
Two conditions are used below.
Under separation, the memory-free solution of an issue and its test result do not depend on whether a record is read for this issue.
Under bounded harm, a last attempt that is returned has a reward of at least −M-M.

#### 2.4 Last-place memory retrieval

The order of the attempts gives the first three properties.

Property P1 is the preservation of accepted solutions.
A record is retrieved in step 5, after the memory-free solution has been rejected.
An accepted memory-free solution is therefore returned unchanged,

| Si=1⟹xi=oi,S\_{i}=1\ \ x\_{i}=o\_{i}, |
| (3) |
for every store of records and every retriever.
Nothing is assumed about the records, so this also holds for incorrect, outdated and adversarial ones.
Two losses remain possible, namely a correct memory-free solution that was falsely rejected and a falsely accepted last attempt.
Both are bounded by the account of Section 2.5.

Property P2 is an identifiable gain.
An attempt with a record may succeed through repeated sampling alone, so its gain has to be measured over the memory-free plan with its retry.
An amount of gain over this plan is identified when the gain reaches it for every outcome that a retry which was not made could have had.
In the record-first order, the record is read before the retry, and the retry is made only when the attempt with the record fails.
If the attempt with the record passes, the retry is never made, and its outcome stays unobserved.
At equal costs no gain is then identified, however good the record is.
In the last place, every retry that is made has already failed when the record is retrieved.
After a failed retry, a last attempt that is assessed as correct and replaces a solution that is assessed as incorrect therefore has the identified gain 1−e1-e, where ee is the cost of the attempt.
No control attempt is made for the comparison, but the assessments have to be correct.
The loss through the last-place order is small, because with an error-free verifier the net gain of the record-first order over it is at most the cost of one retry per failed issue.

Property P3 is a bounded gain of source selection, that is, of the decision between the retry and the record.
A source selector makes only one of the two attempts on a failed issue, the retry or the attempt with the record.
Let the same two attempts be given on a failed issue, with the cost e′e^ for the retry and ee for the attempt with the record.
The net reward of the rule, which tries the retry first and then the record, is denoted by AA, and that of a selector that makes only one of the same two attempts by PP.
Whatever the selector knows,

| P−A≤max⁡(e′,e)+δ.P-A\ ≤\ (e^,e)+. |
| (4) |
The term δ≥0≥ 0 is the loss through false acceptances, and it is 0 when every accepted solution is correct.
An oracle selector knows the outcomes of both attempts in advance and makes the better one.
Even this selector thus gains at most the cost of one attempt per failed issue over the rule, apart from false acceptances.
At a cost of 0.02 solved issues, this is one solved issue in fifty failed ones.
The bound holds while both accounts admit an attempt, the retrieval does not use the failed retry, and no issue affects another, that is, there is no interference between issues.
It does not cover a retriever that finds a better record.

The retriever of step 5 is not prescribed.
P1 and P4 hold whenever at most one older record is selected, so any retriever can be used.
A record is correct for an issue when the repair or the diagnosis that it gives applies to the fault of this issue, and incorrect when it gives a patch that does not repair this fault.
An optional gate can withhold a record whose estimated risk is too high.
Under the assumptions of Appendix B, it bounds the expected rate of incorrect selections per issue, but not the precision, that is, the proportion of correct selections among all selections.
Where an incorrect record makes the last attempt a net loss, the net gain is positive only above a break-even proportion of correct records.
This proportion is derived in Proposition 6 and measured in Section 3.3.

#### 2.5 Prepaid loss accounting

The order cannot exclude every loss, because an incorrect last attempt can be accepted and every extra attempt has a cost.
The remaining loss is bounded by an account for each source of extra attempts.
An account is opened with a budget BB and is never refilled from outside.
Its available balance UU starts at BB and changes in three steps:

| admission, only if ​U≥c+a:admission, only if U≥ c+a: |
| U←U−(c+a), Uarrow U-(c+a), |
| (5) |
| end of the attempt:end of the attempt: |
| U←U+(c−e)+a​ 1​{not returned}, Uarrow U+(c-e)+a1\{not returned\}, |
| assessment:assessment: |
| U←U+a+d. Uarrow U+a+d. |
The cost ee of an attempt is the cost of its model call and its tests, divided by the value of one solved issue, and it is held below the cost cap cc.
The costs of retrieval and of assessments are not included.
The reserve is a=1+Ma=1+M, where MM covers the worst-case harm of the attempt and the 1 stands for a correct solution that it may replace.
The reward difference dd is the reward of the attempt minus the reward of the solution that it replaced.
An accepted attempt without an assessment thus stays charged at its worst case.
While U<c+aU<c+a, the source is suspended, and no attempt is made from it.

As an example, let B=5B=5, c=0.05c=0.05, a=2a=2 and e=0.02e=0.02.
After a rejected attempt, the available balance is 4.98.
After a further attempt that is accepted, it is 2.96 until the assessment.
The assessment raises it to 5.96 when the attempt has replaced an incorrect solution by a correct one, and to 3.96 when the attempt is incorrect as well.
Without this assessment, a further accepted attempt leaves 0.94, and the source is suspended.

Property P4 bounds the net loss in every run.
Let NtN\_{t} be the cumulative net gain at time tt of all attempts that an account has paid for, measured relative to the solutions that they replaced and net of attempt costs.
Since every attempt is charged at its worst case before it starts,

| Nt≥−Bat every time ​t.N\_{t}\ ≥\ -B every time t. |
| (6) |
The bound is pathwise, that is, it holds in every run and not only in expectation, for every record and every selection rule, and also when assessments are delayed or missing.
The conditions are that costs stay within the cap, that harm stays within the reserve and does not occur outside the solution, that the assessments that arrive are correct, and that a replaced solution without an assessment is counted as correct.
Each violation adds its amount to the possible loss (Theorem 7).
The verifier itself cannot serve as the assessment as long as it makes errors, because an incorrect solution that it accepts would then be credited as correct.

The loss is measured relative to the existing agent without the stored records, in the same states of the code and of the agent.
It is at most BB where only the records are added.
Where a retry with a budget B𝗈B\_{o} is added as well, it is at most B𝗈+BB\_{o}+B (Corollary 8).
Relative to an agent that works without the records from the start, both bounds also need that no issue affects another.
The account also suspends a source whose losses have used up its budget, without any learning.
A useful source should not be suspended by chance, and Proposition 9 gives a budget for which this happens with at most a chosen probability.

#### 3 Results

#### 3.1 Experimental setup

The rule, its scope and the optional gate were examined in seven experiments (Table 2).
Two open-weight LLMs, the larger Qwen3.5-4B and the smaller Qwen2.5-1.5B, were run on one laptop, without tools and without a thinking mode.
The functions were taken from HumanEvalFix [52] and MBPP+ [3, 44].
Each function represents one issue, and unless stated otherwise the baseline procedure was one attempt, termed the first attempt.
The visible tests of a function form the verifier, and a function is solved when the returned solution also passes the hidden tests.
A function whose first attempt has failed the visible tests is termed a failed function.
First attempts were generated at temperature 0.
Extra attempts were generated at temperature 0.8 with three seeds and in a clean context, unless stated otherwise.
In the function study they were generated with the larger LLM only, and the smaller one generated single attempts at temperature 0.
An attempt with feedback also saw the failed solution and the output of the verifier.

The experimental procedure is shown in Fig. 3.
The two LLMs generated new attempts for faulty functions.
After a failed first attempt, retries and attempts with each kind of record were generated.
When the retry had failed as well, three continuations were compared, namely stopping, a second retry without a record and a last attempt with a record.
The hidden tests then assessed the solutions, and the costs of the attempts were subtracted.
A record was also read before the first attempt or before the retry, to compare the last place with earlier places.
For the streams, no new attempts were generated.
Failed first attempts and their extra attempts were sampled at random from the logged attempts, that is, from those that had been generated before, or their outcomes were sampled at assumed rates.
The rule, the retries and the learned policies, which are competing methods that select the attempts by earlier outcomes (Appendix C), were evaluated on the same streams.
The streams show the net reward and the maximum net loss over many issues.
The maximum net loss is the largest amount by which the cumulative net reward falls below that of a named reference, counted from the start of a stream, at any time and in any stream.
Public data were used to count how often earlier changes contain a repair, how often failures are detected in published runs, and how often the optional gate selects an incorrect record.

Figure 3: Experimental procedure.

Table 2: Overview of the experiments.

| Experiment |
| Data |
| Attempts |
| Purpose |
| Function study |
| 108 functions of HumanEvalFix |
| both LLMs |
| P1, P2, P3 |
| Confirmatory experiment |
| 274 functions of MBPP+ with one injected fault |
| both LLMs |
| P2 |
| Replay of the accounts |
| 400 streams of 130 failed first attempts |
| logged |
| P3, P4 |
| Simulated streams |
| seven settings with assumed rates |
| simulated |
| P2, P3, P4 |
| Real repairs |
| 2,549 repairs in 79 Python projects |
| none |
| scope of the rule |
| Published runs |
| five public sets of runs of larger LLMs |
| published |
| scope of the rule |
| Duplicate questions |
| 4,153 and 3,134 questions of twelve forums |
| none |
| optional gate |
A repair record, which contains the repair of the present fault as a patch, and a diagnosis record, which states only the type and the line of this fault, are correct records.
An incorrect-patch record contains another patch of the same function that does not repair it.
An overfitting-patch record contains an incorrect patch that passes the visible tests, for example because it combines the repair with a harmful change.
A symptom-only record contains only the symptom and the failing test.
A record of another function contains the repair of the most similar other function or, in Section 3.2 alone, of a random one.

The success rate, that is, the percentage of solved functions, and the net reward are reported.
In the net reward, a correct attempt counts 1, an incorrect attempt that is accepted −1-1 (so L=1L=1), and every extra attempt costs 0.02 solved functions.
A stream is a sequence of 130 failed first attempts.
The ten settings of the replay combine five proportions of correct records with incorrect-patch or with overfitting-patch records as the others.
Unless stated otherwise, they are based on the 47 failed functions of the larger LLM in the function study, and those with overfitting-patch records on the 16 of them that have such a record.
The cost cap is 0.05, the budget of the records is 5 and that of the retries is 3.

Brackets give 95% confidence intervals (CIs) over functions, and in Section 3.6 over projects, issues, tasks, bugs or random splits.
A difference is called significant when its interval excludes zero, or the margin of a non-inferiority comparison.
Where several comparisons are adjusted together, it must also pass Holm’s correction.
The comparisons of orders in the function study are exploratory, because the last place was chosen on these data.
The confirmatory experiment was made on other functions, and its functions, its records and three comparisons were prespecified, that is, fixed before any attempt was generated.
All other comparisons on these functions are descriptive.
The tables show their main results in bold.
The prompts, settings and records are given in Appendix C.

#### 3.2 Preservation of accepted solutions

By P1, an accepted memory-free solution is returned unchanged.
The harm that a record can do when it is read before the first attempt, and no verifier follows, was measured first (Table 3).
An incorrect-patch record lowered the number of solved functions by 44% for the larger LLM and by 78% for the smaller one.
The repair of the most similar other function lowered it by 23% and 42%.
The repair of a random function lowered it by 42% for the smaller LLM, and for the larger one the loss was not significant.
When a further attempt followed a rejection on both sides and the record stayed in its context, the incorrect-patch record still lowered the success rate of the larger LLM by 13.0 [3.7, 23.1] percentage points.
A repair record raised the number of solved functions by 64% and 178%, and the gain from a diagnosis record was not significant.
In the last place, every function that the first attempt had solved stayed solved with each of these records.

Table 3: Success rate when a record is read before the first attempt without a verifier (% of 108 functions, change in percentage points).

| Qwen3.5-4B |
| Qwen2.5-1.5B |
| Record |
| Solved |
| Change |
| Solved |
| Change |
| None |
| 56.5 |
| 33.3 |
| Repair |
| 92.6 |
| +36.1+36.1 |
| [25.9, 46.3] |
| 92.6 |
| +59.3+59.3 |
| [49.1, 69.4] |
| Diagnosis |
| 63.9 |
| +7.4+7.4 |
| [−0.9-0.9, 15.7] |
| 41.7 |
| +8.3+8.3 |
| [−0.9-0.9, 17.6] |
| Incorrect patch |
| 31.5 |
| −25.0-25.0 |
| [−36.1-36.1, −13.9-13.9] |
| 7.4 |
| −25.9-25.9 |
| [−35.2-35.2, −16.7-16.7] |
| Most similar other function |
| 43.5 |
| −13.0-13.0 |
| [−21.3-21.3, −4.6-4.6] |
| 19.4 |
| −13.9-13.9 |
| [−23.1-23.1, −4.6-4.6] |
| Random other function |
| 47.2 |
| −9.3-9.3 |
| [−18.5-18.5, 0.0] |
| 19.4 |
| −13.9-13.9 |
| [−22.2-22.2, −6.5-6.5] |
Reading a record first without a verifier increases the success rate only above a break-even proportion of repair records.
With incorrect-patch records as the others, this proportion was 40.9% for the larger and 30.4% for the smaller LLM, as point estimates.

The order with the memory-free attempt first was then compared with the order with the record first under verifiers of different strength, where the second attempt follows only after a rejection (Table 4).
With all visible tests as the verifier, both orders solved the same functions with these records.
With one test, the success rate of the smaller LLM was 3.7 [0.9, 7.4] percentage points higher when its memory-free attempt came before an incorrect-patch record, and for the larger LLM this difference was not significant.
With a repair record, the success rate of the larger LLM was 7.4 [1.9, 13.0] percentage points lower when its memory-free attempt came first.
For records of other functions, the difference between the orders was not significant under this verifier.
An incorrect-patch record did not significantly raise the false acceptance rate of the verifier of one test, although this had been predicted.

Table 4: Success rate with the memory-free attempt first minus that with the record first, under verifiers of different strength (percentage points).

| Incorrect-patch record |
| Repair record |
| Verifier |
| Qwen3.5-4B |
| Qwen2.5-1.5B |
| Qwen3.5-4B |
| Qwen2.5-1.5B |
| One visible test |
| −0.9-0.9 |
| [−5.6-5.6, 3.7] |
| +3.7+3.7 |
| [0.9, 7.4] |
| −7.4-7.4 |
| [−13.0-13.0, −1.9-1.9] |
| −2.8-2.8 |
| [−6.5-6.5, 0.0] |
| Half of the visible tests |
| 0.0 |
| [−3.7-3.7, 3.7] |
| +1.9+1.9 |
| [0.0, 4.6] |
| −2.8-2.8 |
| [−7.4-7.4, 0.9] |
| −2.8-2.8 |
| [−6.5-6.5, 0.0] |
| All visible tests |
| 0.0 |
| [0.0, 0.0] |
| 0.0 |
| [0.0, 0.0] |
| 0.0 |
| [0.0, 0.0] |
| 0.0 |
| [0.0, 0.0] |
Bold: the interval excludes zero.

An overfitting-patch record exists for 33 functions.
When the larger LLM read it first, 16 of 24 incorrect attempts were accepted, compared with 0 of 16 without a record.
The success rate fell by 24.2 [6.1, 42.4] percentage points without the verifier, and with the verifier the decrease was not significant (−18.2-18.2 [−36.4-36.4, 0.0]).
When the same record was read in the last place, no solved function was lost.
On the 16 failed functions with such a record, however, 35.4% of the last attempts were falsely accepted, compared with 4.2% of the retries.
This raised the proportion of falsely accepted solutions by 15.2 [4.0, 26.3] percentage points over all 33 functions, and the loss under the account is given in Section 3.5.

#### 3.3 Gain in the last place

By P2, the gain of a last attempt is measured relative to the memory-free plan, that is, to stopping after the retry.
The comparison with a second retry is stricter, because both sides then make the same number of attempts.
Both were measured on the failed functions of each LLM (Table 5).
These are 47 functions of the function study for the larger LLM, and 61 and 143 functions of the confirmatory experiment for the larger and the smaller one.
In the confirmatory experiment, the net reward with a repair record was 4.8 and 3.9 times that of the memory-free plan for the larger and the smaller LLM.

Three comparisons of this experiment were prespecified, and two of them were significant.
For the larger LLM, a last attempt with a repair record had a net gain of 0.461 [0.346, 0.576] solved functions per failed function over a second retry, where the record contained the repair of the present fault with renamed identifiers.
For the smaller LLM, a diagnosis record, which states only the type and the line of the present fault, had no significant net gain over a second retry (+0.015+0.015 [−0.031-0.031, 0.061]).
For the smaller LLM, an incorrect-patch record in the last place was non-inferior to stopping after the retry at a margin of 0.05 solved functions per failed function (+0.036+0.036 [0.001, 0.060]).
The visible tests reject the patch of this record on 142 of the 143 functions.
The net reward with this record was 0.082 [0.045, 0.118] lower than that of a second retry.
With an overfitting-patch record, the net loss relative to stopping was not significant (−0.103-0.103 [−0.225-0.225, 0.020]), but it was significant on the 27 functions whose record does not also contain the repair (−0.207-0.207 [−0.355-0.355, −0.059-0.059]).

Table 5: Net gain of the last attempt over three alternatives (solved functions per failed function).

| HumanEvalFix |
| MBPP+ |
| Record |
| Qwen3.5-4B |
| Qwen3.5-4B |
| Qwen2.5-1.5B |
| Over a second retry |
| Repair |
| +0.411+0.411 |
| [0.284, 0.539] |
| +0.461+0.461 |
| [0.346, 0.576]† |
| +0.371+0.371 |
| [0.302, 0.441] |
| Diagnosis |
| +0.135+0.135 |
| [0.028, 0.255]a |
| +0.097+0.097 |
| [0.016, 0.177] |
| +0.015+0.015 |
| [−0.031-0.031, 0.061]† |
| Symptom only |
| – |
| −0.016-0.016 |
| [−0.070-0.070, 0.037] |
| +0.005+0.005 |
| [−0.041-0.041, 0.051] |
| Incorrect patch |
| −0.002-0.002 |
| [−0.069-0.069, 0.069] |
| −0.018-0.018 |
| [−0.087-0.087, 0.050] |
| −0.082-0.082 |
| [−0.118-0.118, −0.045-0.045] |
| Of another function |
| −0.057-0.057 |
| [−0.113-0.113, 0.007]a |
| +0.062+0.062 |
| [−0.015-0.015, 0.139] |
| −0.003-0.003 |
| [−0.051-0.051, 0.045] |
| Overfitting patch |
| −0.201-0.201 |
| [−0.424-0.424, 0.021] |
| −0.187-0.187 |
| [−0.420-0.420, 0.046] |
| −0.152-0.152 |
| [−0.296-0.296, −0.008-0.008] |
| Over stopping after the retry |
| Repair |
| +0.487+0.487 |
| [0.377, 0.595] |
| +0.549+0.549 |
| [0.453, 0.645] |
| +0.489+0.489 |
| [0.432, 0.546] |
| Diagnosis |
| +0.210+0.210 |
| [0.110, 0.324]a |
| +0.185+0.185 |
| [0.107, 0.262] |
| +0.132+0.132 |
| [0.092, 0.173] |
| Symptom only |
| – |
| +0.072+0.072 |
| [0.024, 0.119] |
| +0.123+0.123 |
| [0.087, 0.159] |
| Incorrect patch |
| +0.073+0.073 |
| [0.020, 0.136] |
| +0.070+0.070 |
| [−0.009-0.009, 0.120] |
| +0.036+0.036 |
| [0.001, 0.060]† |
| Of another function |
| +0.019+0.019 |
| [−0.017-0.017, 0.069]a |
| +0.150+0.150 |
| [0.078, 0.221] |
| +0.115+0.115 |
| [0.075, 0.154] |
| Overfitting patch |
| −0.070-0.070 |
| [−0.249-0.249, 0.101] |
| −0.150-0.150 |
| [−0.366-0.366, 0.065] |
| −0.103-0.103 |
| [−0.225-0.225, 0.020] |
| Over the record-first order with the same record |
| Repair |
| −0.029-0.029 |
| [−0.094-0.094, 0.010] |
| −0.047-0.047 |
| [−0.095-0.095, 0.002] |
| −0.053-0.053 |
| [−0.083-0.083, −0.022-0.022] |
| Diagnosis |
| – |
| −0.010-0.010 |
| [−0.024-0.024, 0.005] |
| −0.023-0.023 |
| [−0.043-0.043, −0.002-0.002] |
| Symptom only |
| – |
| −0.011-0.011 |
| [−0.041-0.041, 0.019] |
| −0.016-0.016 |
| [−0.035-0.035, 0.003] |
| Incorrect patch |
| +0.004+0.004 |
| [−0.001-0.001, 0.014] |
| +0.002+0.002 |
| [−0.00004-0.00004, 0.00354] |
| −0.004-0.004 |
| [−0.018-0.018, 0.011] |
| Overfitting patch |
| +0.173+0.173 |
| [−0.047-0.047, 0.398] |
| +0.063+0.063 |
| [−0.112-0.112, 0.239] |
| +0.149+0.149 |
| [0.038, 0.259] |
Bold: the interval of the net gain over a second retry excludes zero. † Prespecified, the first two tested against 0 and the third for non-inferiority at a margin of 0.05. a One attempt per function at temperature 0. The rows of the overfitting-patch record are based on the 16, 25 and 46 functions that have one. For the net gain of the incorrect-patch record over stopping on MBPP+, the lower confidence limit counts one additional function with the worst possible value.

In the function study, the retry followed by a repair record reached 3.1 times the net reward of two retries.
For the larger LLM, the interval of the net gain of a diagnosis record over a second retry lay above zero on both sets of functions.
In the function study, this net gain did not pass Holm’s correction for the five kinds of record (p=0.115p=0.115), and the solutions left the named line unchanged about as often as those of the retries (34.0% and 34.8%).
The net gain of the diagnosis record over the plan of a retry and then a memory-free attempt with feedback was not significant either (+0.092+0.092 [−0.028-0.028, 0.220]).
For an incorrect-patch record, the difference from a second retry was not significant for the larger LLM.
For a record of another function, this difference was not significant with either LLM.
With an overfitting-patch record, the net reward was 63% below that of two retries in the function study.
This loss was not significant at L=1L=1, but it was significant at L=2L=2 (−0.417-0.417 [−0.764-0.764, −0.076-0.076]).
For the smaller LLM in the confirmatory experiment, the interval of this difference lay below zero at L=1L=1.

One attempt with a repair record solved 63.8%, 71.6% and 69.5% of the failed functions (Table 6).
This is 4.1, 3.9 and 3.2 times the success rate of a retry.
Of the 90 correct attempts with this record in the function study, 66 were equal to the repair in the record.
With feedback, the record solved 49.6% of the failed functions there, compared with 16.3% for a memory-free attempt with feedback.
As point estimates, a diagnosis record solved 76% and 28% more functions than a retry in the confirmatory experiment, and an incorrect-patch record 35% and 52% fewer.
With an overfitting-patch record, about one attempt in three was falsely accepted, and with every other kind of record in Table 6 at most 2.1% were.

Table 6: Outcome of one extra attempt after a failure (% of the attempts, false acc.: falsely accepted).

| HumanEvalFix, 4B |
| MBPP+, 4B |
| MBPP+, 1.5B |
| Extra attempt |
| Solved |
| False acc. |
| Solved |
| False acc. |
| Solved |
| False acc. |
| Retry |
| 15.6 |
| 1.4 |
| 18.6 |
| 2.2 |
| 21.4 |
| 2.8 |
| Repair |
| 63.8 |
| 1.4 |
| 71.6 |
| 0.0 |
| 69.5 |
| 0.7 |
| Diagnosis |
| 31.9a |
| 0.0 |
| 32.8 |
| 0.5 |
| 27.5 |
| 1.6 |
| Symptom only |
| – |
| – |
| 19.7 |
| 1.6 |
| 24.5 |
| 2.1 |
| Incorrect patch |
| 17.0 |
| 2.1 |
| 12.0 |
| 0.0 |
| 10.3 |
| 1.6 |
| Overfitting patchb |
| 29.2 |
| 35.4 |
| 20.0 |
| 34.7 |
| 16.7 |
| 35.5 |
a One attempt per function at temperature 0. b On the 16, 25 and 46 functions with such a record. On the first 16, a retry solved 25.0%.

The last-place order was also compared with the record-first order.
At a cost of 0.02, the difference between the two orders was not significant in the function study for any of the three kinds of record compared (lower part of Table 5).
At costs of 0.05 and 0.10, the net reward with a repair record was higher in the record-first order, by 0.043 [0.003, 0.109] and 0.067 [0.025, 0.134].
For the smaller LLM in the confirmatory experiment, the interval of the net gain of the last place over the record-first order lay below zero with both kinds of correct record and above zero with an overfitting-patch record.
Relative to a single attempt with the record, the preceding retry had a significant net gain with an incorrect-patch record (+0.066+0.066 [0.025, 0.110]), but not with a repair record (+0.005+0.005 [−0.071-0.071, 0.065]).

In the function study, the net gain depended on the proportion of correct records (Fig. 4).
With incorrect-patch records as the others, the difference from a second retry was not significant when no record was correct, and the net gain grew with the proportion of correct records.
With overfitting-patch records as the others, the break-even proportion of correct records was 20.1% relative to stopping after the retry and 58.0% relative to a second retry, as point estimates on 16 functions.

Figure 4: Net reward of three orders by the proportion of correct records, with 95% confidence intervals (CIs).

The identification of the gain was examined in simulated streams.
In the last place, every correct attempt could be credited.
When the record was read first and the replaced retry was not made, a correct attempt could only be credited with 0, and 27 to 53% of the gain of the last place was retained in the settings where a record raises the mean reward of an attempt by 0.10 or more or where half of the records contain the repair.
When the replaced retry was also made, as a control attempt, the net reward of this order was higher than that of the last place by at most 4.6 solved issues at a false acceptance rate of 5%, and by at most 10.9 at a rate of 12%, with assessments free of cost.

The main comparisons were repeated with other penalties, costs and hidden tests.
The net gain of the repair record over a second retry was also significant without a penalty for falsely accepted attempts (L=0L=0, 0.414 [0.291, 0.537]).
The net gain of an incorrect-patch record over stopping was not significant at costs of 0.05 and 0.10.
With the hidden tests of a larger test set [44], 12 of 389 logged solutions that had been assessed as correct failed, and 6 of 238 intervals of the function study changed in whether they exclude zero, none of them at L=1L=1 and a cost of 0.02.
On the 16 functions with an overfitting-patch record, the net gain of the repair record over a second retry was not significant (+0.146+0.146 [0.000, 0.299]), and the net reward with the incorrect-patch record was lower than that of a second retry (−0.111-0.111 [−0.201-0.201, −0.014-0.014]).
With the repair record, the success rate on the failed functions was 14.2 percentage points higher for an attempt in a clean context than for an attempt with feedback, but this difference was not significant on the 29 functions that were run after the clean context had been chosen.

#### 3.4 Comparison with learned policies

By P3, the net gain over the last-place rule is at most the cost of an attempt plus the loss δ through false acceptances, for any selector that makes only one of the same two attempts.
The largest possible net gain was computed from the logged attempts of the function study with an oracle selector, which knows both outcomes in advance (Table 7).
It was 0.054 solved functions per failed function with repair records and 0.031 with incorrect-patch records.
With overfitting-patch records it was 0.320, because incorrect attempts had been falsely accepted.
At a cost of 0.10, the net gain was 0.121 and 0.097 with the first two kinds.
No pair of attempts exceeded the bound.

Table 7: Net gain of an oracle selector over the last-place rule (solved functions per failed function).

| Terms of the bound |
| Record |
| Cost |
| Loss δ |
| Net gain |
| Repair |
| 0.02 |
| 0.038 |
| [0.000, 0.104] |
| +0.054+0.054 |
| [0.017, 0.120] |
| Incorrect patch |
| 0.02 |
| 0.014 |
| [0.000, 0.038] |
| +0.031+0.031 |
| [0.016, 0.054] |
| Overfitting patch |
| 0.02 |
| 0.306 |
| [0.160, 0.465] |
| +0.320+0.320 |
| [0.176, 0.481] |
The last-place rule with one account (Section 3.5) was then compared with learned policies on the streams of the replay (Table 8).
The learned policies used the outcomes of their own attempts, received every assessment immediately and used no account, except for the learned selector, which had an account with a budget of 5 for each source.
All learned policies with one attempt per issue had a lower net reward than the last-place rule in all ten settings, by 1.3 to 17.9 solved issues.
With half of the records correct and incorrect-patch records as the others, Thompson sampling with one attempt per issue had a net reward 19% below that of the last-place rule, and with up to two attempts 10% below it.
The last-place rule made 159.6 to 238.1 attempts per stream, and the policies with one attempt per issue at most 130.
When the learned selector received the outcomes of both attempts on every issue, its net reward with overfitting-patch records only was higher than that of the rule, by 2.4.

Learned policies with up to two attempts had a higher net reward than the rule in up to three settings, all of them on the functions with an overfitting-patch record, by at most 6.3.
Under a bootstrap over the functions, the two policies of this kind that use Thompson sampling had no significant net gain over the rule.
The net gain of the rule over both was significant when one quarter or one half of the records were correct and the others were incorrect-patch records.
With overfitting-patch records only, the maximum net loss relative to one retry per issue was more than 18 solved issues for the learned policies with up to two attempts and 4.0 for the last-place rule.
The best fixed plan in hindsight had a higher net reward than the rule in every setting, by 0.4 to 19.7.
As point estimates, this plan read the record before the retry in five settings, made two retries in four and had the order of the last-place rule in one.
The net reward of an order that was computed from the success rates of single attempts did not stay within two solved functions per 100 functions of that of the best fixed order, although this had been predicted.

Table 8: Last-place rule and learned policies by the proportion of correct records (solved issues per stream).

| Others: incorrect patch |
| Others: overfitting patch |
| Proportion correct |
| 0 |
| 1/4 |
| 1/2 |
| 3/4 |
| 1 |
| 0 |
| 1/4 |
| 1/2 |
| 3/4 |
| 1 |
| Last-place rule, net reward |
| 25.0 |
| 38.8 |
| 52.5 |
| 65.3 |
| 79.4 |
| 21.7 |
| 25.7 |
| 36.4 |
| 48.7 |
| 60.1 |
| One attempt per issue, net gain over the rule |
| Thompson sampling |
| −9.9-9.9 |
| −11.9-11.9 |
| −10.2-10.2 |
| −7.5-7.5 |
| −4.8-4.8 |
| −5.4-5.4 |
| −8.0-8.0 |
| −11.6-11.6 |
| −10.1-10.1 |
| −1.3-1.3 |
| Upper confidence bound |
| −9.1-9.1 |
| −13.2-13.2 |
| −16.2-16.2 |
| −16.4-16.4 |
| −16.5-16.5 |
| −8.9-8.9 |
| −8.1-8.1 |
| −10.5-10.5 |
| −11.9-11.9 |
| −8.4-8.4 |
| Explore-first |
| −10.1-10.1 |
| −11.5-11.5 |
| −11.0-11.0 |
| −7.6-7.6 |
| −5.9-5.9 |
| −7.4-7.4 |
| −7.6-7.6 |
| −10.8-10.8 |
| −9.3-9.3 |
| −2.4-2.4 |
| ε-greedy |
| −13.8-13.8 |
| −16.6-16.6 |
| −16.5-16.5 |
| −14.1-14.1 |
| −11.9-11.9 |
| −9.6-9.6 |
| −12.3-12.3 |
| −16.1-16.1 |
| −14.7-14.7 |
| −6.1-6.1 |
| Learned selector |
| −9.1-9.1 |
| −14.1-14.1 |
| −17.9-17.9 |
| −17.6-17.6 |
| −16.5-16.5 |
| −11.8-11.8 |
| −8.9-8.9 |
| −11.0-11.0 |
| −13.2-13.2 |
| −11.9-11.9 |
| Best fixed attempt |
| −8.4-8.4 |
| −6.7-6.7 |
| −4.8-4.8 |
| −2.6-2.6 |
| −0.8-0.8 |
| +2.7+2.7 |
| −1.7-1.7 |
| −8.7-8.7 |
| −3.2-3.2 |
| +4.5+4.5 |
| Up to two attempts per issue, net gain over the rule |
| Thompson sampling |
| −2.8-2.8 |
| −5.2-5.2 |
| −5.3-5.3 |
| −4.1-4.1 |
| −3.3-3.3 |
| +1.9+1.9 |
| +1.0+1.0 |
| −2.5-2.5 |
| −4.1-4.1 |
| −0.5-0.5 |
| Upper confidence bound |
| −3.1-3.1 |
| −7.6-7.6 |
| −10.7-10.7 |
| −12.6-12.6 |
| −14.1-14.1 |
| −4.1-4.1 |
| −1.0-1.0 |
| −3.5-3.5 |
| −5.3-5.3 |
| −5.4-5.4 |
| Explore-first |
| −3.1-3.1 |
| −5.2-5.2 |
| −6.7-6.7 |
| −7.0-7.0 |
| −8.1-8.1 |
| −1.2-1.2 |
| −0.4-0.4 |
| −2.7-2.7 |
| −4.4-4.4 |
| −1.4-1.4 |
| Thompson, shared posteriors |
| −1.8-1.8 |
| −3.5-3.5 |
| −3.2-3.2 |
| −2.4-2.4 |
| −1.2-1.2 |
| +6.3+6.3 |
| +4.1+4.1 |
| −1.1-1.1 |
| −2.5-2.5 |
| +1.7+1.7 |
| Best fixed plan |
| +0.4+0.4 |
| +0.5+0.5 |
| +1.5+1.5 |
| +2.6+2.6 |
| +3.6+3.6 |
| +19.7+19.7 |
| +15.4+15.4 |
| +5.0+5.0 |
| +0.5+0.5 |
| +8.0+8.0 |
Bold: best policy for each proportion, apart from the best fixed attempt and plan, which are chosen in hindsight. The policy with shared posteriors was run on 4,000 streams and the others on 400.

Thompson sampling was also used inside the last place, where it chose among the record, a second retry and no attempt under one account with a budget of 5.
Its net gain over the rule was positive in three settings with overfitting-patch records, by up to 12.2 [−1.1-1.1, 24.8], and it was not significant in any of them.
In the other seven settings its net reward was lower than that of the rule, by up to 5.2, and this difference was significant in five of them.

#### 3.5 Net loss under the accounts

By P4, the net loss stays within the budget when the assessments that arrive are correct and cost and harm stay within their limits.
The effect of the accounts was measured in a replay of the logged attempts.
With one account, the retry after every failure belongs to the baseline procedure, and only the attempts with records are charged to an account.
With two accounts, the baseline procedure stops after the first attempt, and the retry has an account too.
Assessments were correct, immediate and free of cost unless stated otherwise.

With overfitting-patch records only, the lowest cumulative net gain of any stream over one retry per issue was −4.0-4.0 solved issues with the account and −30.8-30.8 without it (Fig. 5).
The maximum net loss was thus 87% smaller and within the budget of 5.
Without an account, the lowest cumulative net gain of the record-first order was −62.0-62.0.
Relative to stopping, the mean net gain was 44% higher with the account than without it (21.7 compared with 15.1).
One retry per issue without any record reached 24.5, so both were below it.
In the other nine settings the account did not raise this mean, and it reduced it by at most 5%.
With half of the records correct and incorrect-patch records as the others, the means with and without the account were equal (52.5).

Figure 5: Net gain over one retry per issue with and without the account of the records (means and central 95% of 400 streams).

The rule was also compared with one and with two retries per issue (Table 9).
With incorrect-patch records as the others, its net reward was higher than that of two retries at one quarter of correct records and above in the function study, and with half of the records correct it was 2.0 times as high.
On the functions of the confirmatory experiment, this net gain was significant at one quarter of correct records and above for the larger LLM and at one half and above for the smaller one.
With incorrect-patch records only, the net reward of the rule was significantly lower than that of two retries for the smaller LLM in this experiment.
With overfitting-patch records as the others, the rule had a lower net reward than two retries in the function study while at most half of the records were correct.
With overfitting-patch records only, its net reward was 48% lower.
The interval of this net loss contains zero in Table 9, and it excludes zero when the expectation over all possible streams is used (−19.9-19.9 [−31.4-31.4, −0.2-0.2]).
In the confirmatory experiment, this net loss was significant for the smaller LLM (−9.6-9.6 [−16.3-16.3, −0.3-0.3]).
On the functions of the confirmatory experiment, the interval of the net gain over one retry per issue lay above zero for both LLMs at every proportion of correct records with incorrect-patch records as the others, and at one half and above with overfitting-patch records as the others.
The lowest cumulative net gain over one retry per issue was −4.0-4.0 there.
In the function study with diagnosis records as the correct ones and incorrect-patch records as the others, the net gain over one retry was significant at every proportion, and the net gain over two retries at three quarters and above (+13.1+13.1 [0.8, 25.3]).

Table 9: Net gain of the last-place rule with one account over one and two retries (solved issues per stream).

| Proportion |
| One retry |
| Two retries |
| Min. net gain |
| of correct |
| HumanEvalFix |
| HumanEvalFix |
| MBPP+ |
| MBPP+ |
| no |
| with |
| records |
| 4B |
| 4B |
| 4B |
| 1.5B |
| account |
| account |
| Others: incorrect patch |
| 0 |
| +9.6+9.6 |
| [2.5, 17.8] |
| −0.4-0.4 |
| [−8.7-8.7, 9.7] |
| −2.4-2.4 |
| [−10.6-10.6, 7.2] |
| −10.4-10.4 |
| [−15.2-15.2, −5.2-5.2] |
| −3.3-3.3 |
| −3.1-3.1 |
| 1/4 |
| +22.7+22.7 |
| [15.7, 31.6] |
| +12.9+12.9 |
| [3.8, 23.3] |
| +13.2+13.2 |
| [4.7, 22.8] |
| +4.3+4.3 |
| [−1.0-1.0, 10.0] |
| −2.3-2.3 |
| −2.3-2.3 |
| 1/2 |
| +36.7+36.7 |
| [27.2, 45.6] |
| +26.8+26.8 |
| [15.3, 37.4] |
| +28.5+28.5 |
| [19.1, 40.3] |
| +19.1+19.1 |
| [12.6, 25.8] |
| −1.2-1.2 |
| −1.2-1.2 |
| 3/4 |
| +49.4+49.4 |
| [37.8, 60.8] |
| +39.4+39.4 |
| [26.2, 53.5] |
| +43.9+43.9 |
| [32.7, 57.6] |
| +32.9+32.9 |
| [25.8, 42.5] |
| −1.1-1.1 |
| −1.1-1.1 |
| 1 |
| +63.3+63.3 |
| [48.4, 76.6] |
| +53.2+53.2 |
| [36.6, 69.3] |
| +60.1+60.1 |
| [45.6, 75.6] |
| +48.4+48.4 |
| [38.9, 58.6] |
| −1.1-1.1 |
| −1.1-1.1 |
| Others: overfitting patch |
| 0 |
| −2.7-2.7 |
| [−3.3-3.3, 11.5] |
| −19.7-19.7 |
| [−31.6-31.6, 1.1] |
| −8.0-8.0 |
| [−16.2-16.2, 3.4] |
| −9.6-9.6 |
| [−16.3-16.3, −0.3-0.3] |
| −30.8-30.8 |
| −4.0-4.0 |
| 1/4 |
| +1.7+1.7 |
| [−3.3-3.3, 19.7] |
| −15.4-15.4 |
| [−29.8-29.8, 8.7] |
| −2.5-2.5 |
| [−14.2-14.2, 16.8] |
| −3.5-3.5 |
| [−13.6-13.6, 12.5] |
| −20.1-20.1 |
| −4.0-4.0 |
| 1/2 |
| +12.1+12.1 |
| [−0.5-0.5, 29.3] |
| −5.0-5.0 |
| [−23.4-23.4, 17.8] |
| +19.4+19.4 |
| [1.4, 38.0] |
| +16.2+16.2 |
| [0.6, 30.3] |
| −10.0-10.0 |
| −3.9-3.9 |
| 3/4 |
| +24.0+24.0 |
| [10.0, 40.6] |
| +6.6+6.6 |
| [−9.9-9.9, 26.0] |
| +43.2+43.2 |
| [25.9, 62.1] |
| +34.3+34.3 |
| [20.5, 49.1] |
| −4.5-4.5 |
| −3.6-3.6 |
| 1 |
| +35.8+35.8 |
| [20.3, 54.4] |
| +18.8+18.8 |
| [0.9, 38.5] |
| +66.6+66.6 |
| [45.4, 87.5] |
| +53.3+53.3 |
| [37.1, 68.8] |
| −2.2-2.2 |
| −2.2-2.2 |
Min. net gain: lowest cumulative net gain over one retry per issue in any stream, on HumanEvalFix with the larger LLM. Its magnitude is the maximum net loss.

With two accounts, the net gain over stopping after the first attempt was significant in nine of ten settings, from 22.2 [2.9, 53.3] to 79.4 [64.4, 93.4] solved issues.
The lowest cumulative net gain over stopping was −5.3-5.3, so the maximum net loss was within the sum of 8 of both budgets.
These budgets do not bound the loss relative to an agent that always retries, and the lowest cumulative net gain over that agent was −39.6-39.6.
With one more memory-free attempt where the records are suspended (Appendix A.3), the net reward of the rule with one account was 10.3 [0.3, 22.9] higher with overfitting-patch records only, and up to 1.03 lower in simulated streams with a false acceptance rate of 12%.

The rule with one account needed 14.3 to 68.1 assessments per stream with incorrect-patch records as the others, and twice as many where the replaced solution has to be assessed too.
With half of the records correct, its net gain over two retries vanished when one assessment cost 0.65 solved issues, or 0.32 when the replaced solution was assessed too.
With assessments delayed by ten issues, no budget was exceeded.
With half overfitting-patch records and one account, the delay reduced the net reward by 11%, and with two accounts by between 14 and 39% over the six settings computed, namely proportions of 0, 1/2 and 1 of correct records with both kinds of incorrect records.
When the visible tests replaced the assessment, the condition of P4 was violated.
No attempt with an overfitting-patch record was refused then, and the lowest cumulative net gain over one retry per issue was −30.8-30.8, as without an account.
When the replaced solutions were not assessed, the net reward of the rule with two accounts was 6.1 instead of 34.6 with half overfitting-patch records and 28.6 instead of 52.0 with half incorrect-patch records.

In simulated streams, the mean reward of an attempt with a record was assumed, and the false acceptance rate was 5% or 12% (Table 10).
The rule with two accounts had a higher net reward than two retries in four of seven settings at 5% and in all seven at 12%.
At 5%, two retries had the higher net reward wherever records did not help.
With the same two accounts, the net reward of the record-first order was up to 3.1 solved issues higher than that of the rule where records helped.
Where half of the attempts with a record were falsely accepted, this order lost 66.2 and 70.2 solved issues in the mean without an account, and the rule 0.9 and 4.0.
The lowest cumulative net gain over the same rule without records was −4.9-4.9 for the rule and −17.7-17.7 for the record-first order with the same accounts.
The learned selector had a higher net reward than the rule in two settings at 5% and in three at 12%, where records did not help.

Table 10: Net gain over stopping after the first attempt in simulated streams (solved issues per stream).

| False acceptance rate 5% |
| False acceptance rate 12% |
| Attempts with a record, |
| Two |
| Record first |
| Two |
| Record first |
| relative to retries |
| Rule |
| retries |
| acc. |
| none |
| Learned |
| Rule |
| retries |
| acc. |
| none |
| Learned |
| Mean reward +0.27 |
| 36.3 |
| 5.7 |
| 38.5 |
| 38.0 |
| 28.2 |
| 27.4 |
| −9.3-9.3 |
| 29.2 |
| 24.7 |
| 19.3 |
| Mean reward +0.10 |
| 15.7 |
| 5.6 |
| 16.7 |
| 16.9 |
| 5.3 |
| 5.7 |
| −9.4-9.4 |
| 6.6 |
| 2.9 |
| −0.5-0.5 |
| Mean reward +0.05 |
| 9.9 |
| 5.3 |
| 10.3 |
| 11.0 |
| 3.3 |
| 0.2 |
| −9.9-9.9 |
| 0.6 |
| −3.8-3.8 |
| −1.2-1.2 |
| Equal mean reward |
| 4.3 |
| 5.4 |
| 4.4 |
| 5.3 |
| 3.7 |
| −3.3-3.3 |
| −9.9-9.9 |
| −3.3-3.3 |
| −10.0-10.0 |
| −1.1-1.1 |
| Half with the repair |
| 50.8 |
| 5.4 |
| 53.9 |
| 54.3 |
| 41.7 |
| 45.5 |
| −9.8-9.8 |
| 47.8 |
| 45.4 |
| 36.7 |
| Never accepted |
| 0.0 |
| 5.9 |
| −0.2-0.2 |
| 1.6 |
| 3.7 |
| −3.3-3.3 |
| −9.0-9.0 |
| −3.4-3.4 |
| −6.6-6.6 |
| −1.2-1.2 |
| Half falsely accepted |
| −0.9-0.9 |
| 5.3 |
| −0.9-0.9 |
| −66.2-66.2 |
| 3.5 |
| −4.0-4.0 |
| −9.6-9.6 |
| −4.0-4.0 |
| −70.2-70.2 |
| −1.3-1.3 |
Bold: mean net loss with and without accounts where half of the attempts with a record are falsely accepted. acc.: with the two accounts of the rule. none: without an account. Learned: learned selector.

In further simulated streams of 150 issues, with a retry on every failed issue and one account for the records, assessments delayed by ten issues reduced the gain by 9 to 19% in the settings with a gain, and with 30% of the assessments missing 32 to 55% of it was retained.

#### 3.6 Evidence from public data

The experiments above used constructed records and failing tests.
How often real projects provide a useful record and a detected failure was therefore counted on public data, without new attempts of the two LLMs.

Of the 2,549 repairs, 2,430 add lines that can be compared.
For each of them, retrieval by term frequency and inverse document frequency (TF-IDF) selected one earlier change of the same project as the record.
This change contained the whole repair in 0.3% of the cases and a part of it in 3.1% (Table 11).
The best change of the whole history, chosen with knowledge of the repair, contained all of it in 3.5% and a part in 29.7%, about as often as the code of the project just before the repair.
Of the added lines that did not occur in the project before, the selected change contained a part in 1.2% of the cases and the best change in 5.8%.
For 49 repairs, earlier changes that contain or undo the whole repair had been excluded.
If one of these had been retrieved each time, the retrieved change would have contained the whole repair in 2.1% of the cases.
Lines were matched as exact strings, so a repair with renamed identifiers is not counted.

Table 11: Repair content of earlier changes (% of the repairs).

| Record |
| Whole repair |
| Part of the repair |
| Retrieved by TF-IDF |
| 0.3 |
| [0.1, 0.5] |
| 3.1 |
| [2.4, 3.8] |
| Last change of the function |
| 0.2 |
| [0.001, 0.338] |
| 3.0 |
| [2.0, 4.0] |
| Random change |
| 0.0 |
| [0.0, 0.0] |
| 1.2 |
| [0.8, 1.7] |
| Best change of the history |
| 3.5 |
| [2.8, 4.2] |
| 29.7 |
| [27.2, 32.2] |
| Best change of another project |
| 0.7 |
| [0.4, 1.1] |
| 12.8 |
| [11.2, 14.4] |
| Code before the repair |
| 4.0 |
| [3.1, 5.0] |
| 28.4 |
| [26.1, 30.8] |
The retrieved, the last and the random change were truncated to 60 lines, as in the context of an agent, and the best changes were used in full.

Published runs of larger LLMs show how often a failure is detected and how much a further attempt adds (Table 12).
They cover the issues of SWE-bench Verified [35, 64], runs with tests written by the agent [5], recent issues [4], tasks with agent skills [40] and bugs with added context [19].
An agent skill is a document with expert instructions for a type of task, and it is no record of an earlier issue.
A run is one attempt of a published agent.
None of these agents followed the rule, and text from past issues was read only as one part of the added context.
On 500 issues, the verifier consisted of the existing tests that had passed before the first change, and a run was correct when the tests of the repair passed as well.
This verifier rejected 41.6% of the incorrect first runs.
A run without any change of the code counts as rejected, and more than half of the rejected runs were of this kind.
Tests written by an agent itself rejected 29.8% of its incorrect runs and 23.5% of its correct ones, over 31,312 runs on 5,866 issues.
After two detected failures, a third run solved 9.4% of the issues and was falsely accepted on 13.2%.
The 22 agents on recent issues were configurations of 15 LLMs, and the lowest value belonged to one whose runs mostly ended with an error.

A run with an agent skill in the last place had a success rate 12.0 [2.8, 22.2] and 8.8 [1.4, 17.5] percentage points higher than that of a third run without the skill for GLM 5.1 and MiniMax M3, and for DeepSeek V4 Pro the gain was not significant.
These gains can be higher than over all tasks, because the benchmark had excluded tasks on which its skills made no difference.
With GLM 5.1, the gain was significant on the 12 tasks whose skill contains the solution (+26.9+26.9 [3.7, 53.7]) and neither on the 16 whose skill states a requirement of the hidden tests nor on the other 23.
The further gain from reading the skill in all three runs instead of the last one was significant with one of the three LLMs.
This comparison used the 48, 42 and 16 tasks with at least three such runs, compared with 51, 54 and 18 tasks for the skill in the last run, and a partial reward counted as failed.

An attempt that read added context from the start failed on more of the bugs that an attempt without it had solved than a second attempt without it did, by 9.5 percentage points of all bugs in a public set [75].
For the agent skills, this difference had the opposite sign (−3.5-3.5 [−6.1-6.1, −1.3-1.3] percentage points for GLM 5.1 and −5.9-5.9 [−10.1-10.1, −1.2-1.2] for MiniMax M3).
Two attempts without the context followed by one with it had a success rate 6.8 percentage points higher than that of three attempts with it.
For 103 bugs, it could not be checked whether the context contained their own repair.
The gain over a third attempt without the context was not significant once the eight most favourable of these bugs were excluded.

Table 12: Results from published runs of larger LLMs.

| Quantity |
| LLM |
| Result |
| Issues of SWE-bench Verified (%) |
| Incorrect first runs rejected by the tests |
| Qwen3.6-35B-A3B |
| 41.6 |
| [33.7, 46.7] |
| Issues with two detected failures in two runs |
| Qwen3.6-35B-A3B |
| 10.7 |
| [6.9, 13.3] |
| Third run after two detected failures, solved |
| Qwen3.6-35B-A3B |
| 9.4 |
| [6.9, 12.3] |
| Third run after two detected failures, falsely accepted |
| Qwen3.6-35B-A3B |
| 13.2 |
| [9.6, 21.7] |
| Tests written by the agent (%) |
| Incorrect runs rejected by these tests |
| Qwen3-Coder-480B |
| 29.8 |
| [27.7, 31.8] |
| Correct runs rejected by these tests |
| Qwen3-Coder-480B |
| 23.5 |
| [21.9, 25.2] |
| Recent issues (%, median and range) |
| Third run after two failures, solved |
| 22 agents |
| 9.4 |
| (0.7 to 16.2) |
| Agent skills (percentage points) |
| Skill in the last run minus a third run without it |
| GLM 5.1 |
| +12.0+12.0 |
| [2.8, 22.2] |
| MiniMax M3 |
| +8.8+8.8 |
| [1.4, 17.5] |
| DeepSeek V4 Pro |
| +9.0+9.0 |
| [−3.1-3.1, 23.1] |
| Skill in every run minus in the last run only |
| GLM 5.1 |
| +3.9+3.9 |
| [−4.2-4.2, 12.0] |
| MiniMax M3 |
| +6.9+6.9 |
| [2.4, 12.2] |
| DeepSeek V4 Pro |
| +5.6+5.6 |
| [−8.3-8.3, 19.4] |
| Added context for 307 Python bugs (percentage points) |
| Lost with the context minus lost in a second attempt without it |
| Llama 3.3 70B |
| 9.5 |
| [7.5, 12.7] |
| Context in the last attempt only minus in all three attempts |
| Llama 3.3 70B |
| +6.8+6.8 |
| [3.9, 9.8] |
| Context minus a third attempt without it |
| Llama 3.3 70B |
| +2.0+2.0 |
| [0.7, 3.5] |
| The same without eight unchecked bugs |
| Llama 3.3 70B |
| +1.1+1.1 |
| [−0.1-0.1, 2.3] |
The optional gate of Appendix B was tested on duplicate questions of twelve public forums, where users have marked the correct record [24].
At the level of 5%, it selected an incorrect record for 5.0% and 4.9% of the questions in the mean over 500 random splits (Table 13, with the selection rules explained in Appendix B.3), and for at most 8.2% in a single split.
The learned score gave 3.4 and 2.8 times as many correct selections as the similarity score.
With a reward of 2 for a correct and a penalty of 4 for an incorrect selection, the mean net reward of the gate alone was below that of no selection (−0.130-0.130 [−0.133-0.133, −0.127-0.127] and −0.113-0.113 [−0.116-0.116, −0.110-0.110] per question), and that of the cost-aware selector, which also weighs this penalty, was above it (+0.005+0.005 [0.004, 0.005] and +0.011+0.011 [0.010, 0.012]).
When the proportion of answerable questions was halved in the test set of the software forums alone, the rate of incorrect selections rose to 5.3% with the learned score, above the level, and was 5.0% with the similarity score.

Table 13: Selection of a record on public forums at the level of 5% (% of the questions, precision: % of the selections).

| Seven software forums |
| Five other forums |
| Selection rule |
| Incorrect |
| Correct |
| Precision |
| Incorrect |
| Correct |
| Precision |
| Gate with the similarity score |
| 4.9 |
| 1.0 |
| 17.3 |
| 5.1 |
| 1.5 |
| 23.1 |
| Gate with the learned score |
| 5.0 |
| 3.5 |
| 41.2 |
| 4.9 |
| 4.2 |
| 46.3 |
| LinUCB in the gate |
| 0.4 |
| 0.4 |
| 51.2 |
| 0.6 |
| 0.9 |
| 58.6 |
| Cost-aware selector |
| 0.3 |
| 0.9 |
| 72.9 |
| 0.4 |
| 1.3 |
| 78.3 |

#### 4 Discussion

A last-place memory rule with a prepaid loss account is developed in this study for coding agents that work with records of uncertain quality.
The rule separates the solutions that an agent finds without memory from those that a record adds.
The agent first works as it does without memory, and a record is read only after its memory-free attempts have failed the tests (Fig. 1).
Every extra attempt is paid for in advance from an account, so its possible harm is covered before its outcome is known.
Under the conditions of Section 2, a record can therefore add solutions, but it can neither replace an accepted solution nor cause a net loss beyond a budget that was set beforehand.
In the experiments, the accepted solutions were preserved, and with correct assessments the net loss stayed within the budget.
Only repair records had a significant net gain over a second retry with both LLMs.
The four contributions of Section 1 are discussed along the properties P1 to P4 of Table 1, and each property answers a question that the one before it leaves open.
The rule is compared with related groups of methods in Table 14, and in each of these groups at least two of the five features were not found.

Table 14: Features of the last-place rule and of related groups of methods.

| Memory-free |
| Retrieval |
| Second retry |
| Bound on |
| Bound on |
| Group of methods |
| attempt first |
| on failure |
| compared |
| selection |
| net loss |
| Retrieval from the start |
| – |
| – |
| in part |
| – |
| – |
| Learned use of memory |
| in part |
| – |
| in part |
| – |
| high probability |
| Outcome-based curation |
| in part |
| – |
| in part |
| – |
| in expectation |
| Retrieval after a failure |
| in part |
| ✓ |
| in part |
| – |
| – |
| Candidates, then memory |
| ✓ |
| ✓ |
| in part |
| – |
| – |
| Learned retry policies |
| ✓ |
| – |
| in part |
| in part |
| – |
| Reserves in other fields |
| – |
| – |
| – |
| – |
| every run |
| Last-place rule |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| every run |
In part: in some of the studies or in a weaker form. A bound on the net loss is named when one study of the group has it. A dash means that the feature was not found in the parts read. No ranking is implied, because tasks and measures differ.

The first contribution is a last place for memory that preserves accepted solutions (P1), and this follows from the order of the rule.
When a record is read first, every issue that the agent would have solved without memory is exposed to it.
Without a verifier, an incorrect-patch record then lowered the number of solved functions by 44% and 78% for the two LLMs (Table 3).
In the last place, an accepted solution is returned and no record is read, so on this issue the loss of accepted solutions is zero by construction (Proposition 1).
Methods that show memory before the first attempt gain on some tasks, but tasks that are solved without memory are also lost with it [11, 22].
On 133 repository tasks that had failed in at least two of three runs without memory, 4.8 to 9.9% of the pairs of runs turned from success to failure in this way [11].
These methods have to weigh this loss against their gain, whereas the last-place rule removes it on the issue itself.
The preservation of solutions does not yet say, however, whether an attempt with a record brings a net gain.

The last place also makes this gain identifiable (P2), and its measurement over a second retry is a contribution of its own.
Before attempt costs and with correct assessments, a correct attempt in this place that replaces an incorrect solution is an identified gain over the memory-free plan, because the retry of this plan has already failed (Proposition 2).
The size of the gain can be explained by the information that the record adds.
A retry is a further sample from the same LLM on the same task, and the first failure has already revealed that this task is difficult for it.
A retry solved only 15.6 to 21.4% of the failed functions (Table 6).
A repair record changes the input of the LLM, and with it 63.8 to 71.6% were solved, which is 3.2 to 4.1 times as many.
In the confirmatory experiment, the net gain of such a record over a second retry was 0.461 [0.346, 0.576] solved functions per failed function for the larger LLM (Table 5).
Records that are retrieved after a failure have also helped in some other studies, for example by 14.5 percentage points on repository tasks [45] and by a rise from 27.7 to 31.0 solved designs of 33 on average in hardware code [72].
There, the comparison was made with repair loops without such records, and on the repository tasks this loop also lacked the analysis of the failed patch.
Here, the record was compared with a second retry, and neither attempt saw the failed solution.
At an equal number of attempts, this separates the effect of the record from the gain of an extra attempt, which is not small, since 13.7% of the failed first attempts at repository tasks were solved in another study by a second attempt without new information [46].
Both sources can thus solve a failed issue, and the question arises which of them should be tried.

A further contribution answers it with an upper bound on the gain of source selection (P3), which explains why a fixed order was hard to surpass.
The retry and the attempt with the record are made in turn, so without errors of the verifier a failed issue is solved whenever one of them is correct.
A selector between them can then save only the cost of the other attempt and avoid false acceptances (Theorem 3).
Without overfitting-patch records, the net gain of an oracle selector over the last-place rule was only 0.031 to 0.054 solved functions per failed function at an attempt cost of 0.02 (Table 7).
The learned policies with one attempt per issue had a lower net reward than the last-place rule in all ten settings, by up to 17.9 solved issues per stream (Table 8).
They have only one attempt for each issue, and they need outcomes before they can tell which source is better.
Learned policies with up to two attempts had a higher net reward than the rule in at most three settings, by up to 6.3 solved issues, and for the two policies of this kind that use Thompson sampling, no net gain was significant in the bootstrap over the functions.
Other methods learn related decisions, namely the next step after a failure without a stored record [49, 7], or the use of memory at every attempt of a repair loop [31] or for single actions [27].
A bound on the gain of such a selection was known in expectation, for two models, an error-free verifier and a fallback that always succeeds [83].
The present bound also covers a verifier that makes errors and a memory as one of the sources.
It shows where a learned selector can be worthwhile, namely where attempts are expensive or where false acceptances are frequent or costly.
Where attempts are cheap and the expected loss through false acceptances is small, such a selector can add little to the same two attempts.
False acceptances also remain possible without any selector, so the loss through them has to be bounded.

The prepaid account contributes a bound on this loss that holds in every run (P4), and it follows from the reserve of the account.
An attempt is started only when the account covers its cost cap and its worst-case harm, so no loss that is assessed later can exceed the deducted amount (Theorem 7).
With overfitting-patch records only, the maximum net loss relative to one retry per issue fell from 30.8 to 4.0 solved issues, which is 87% less and within the budget of 5 (Fig. 5).
In the other nine settings, this protection reduced the mean net reward by at most 5%.
For agents with memory, earlier guarantees hold in expectation [41, 80] or with high probability [81, 74], so a single run can still end in a large loss.
Guarantees in every run are known for portfolios [50] and for raters in recommender systems [59].
They need a reference for the loss, and the last place supplies it, because the memory-free solution is finished before the record is read.

The experiments also had negative results, and they mark where these contributions end.
With correct records, the last place itself did not significantly raise the number of solved functions over the record-first order.
Of the two LLMs, a gain of the last place over the record-first order was significant only for the smaller one, in the success rate with an incorrect-patch record under a verifier of one test (Table 4) and in the net reward with an overfitting-patch record (Table 5).
With repair records, the record-first order even had a higher net reward in the function study, by 0.043 and 0.067 solved functions per failed function at attempt costs of 0.05 and 0.10, and for the smaller LLM in the confirmatory experiment already at a cost of 0.02 (Section 3.3).
An attempt with such a record solves a failed function more often than a retry, so the second attempt is needed less often when the record comes first.
The last place thus needs more memory-free attempts to identify the gain, and their total cost grows with the cost of an attempt.
Reading early was also beneficial in another method, which shows earlier repairs in every attempt and gained 6.0 and 6.8 percentage points over the same loop without memory on two sets of repository tasks [51].
When records are known to give correct solutions more often per unit of cost than a retry, reading them early is the better choice, and the last place is meant for records whose quality is not known.

For the smaller LLM, a diagnosis record had no significant net gain over a second retry.
It solved 27.5% of the failed functions, compared with 21.4% for a retry (Table 6), and its net gain over a second retry was +0.015+0.015 [−0.031-0.031, 0.061] (Table 5).
Such a record states the fault but leaves the change of the code to the LLM.
For the larger LLM, the net gain of the same kind of record over a second retry was +0.097+0.097 [0.016, 0.177], so one possible reason is that the smaller LLM is less able to turn a diagnosis into a repair.
The two LLMs failed on different functions, so the experiments do not isolate this reason.
In an earlier study with models of similar size, retrieved solutions of other tasks that were shown before the first attempt did not help either [70].
Where a second attempt with memory solved 22 to 40% of the failed web tasks and one without memory 2 to 3%, the notes had been written by hand or drafted from the task itself [13].
Memory thus seems to help where its content is close to the present task, which agrees with the results of this study.

An incorrect record in the last place is not neutral.
For the smaller LLM, the net reward with an incorrect-patch record was 0.082 lower than that with a second retry (Table 5), because it solved 10.3% of the failed functions and a retry 21.4%.
The visible tests rejected the patch of this record on 142 of 143 functions, so an attempt that follows the record is lost.
That agents follow an unsuitable record and do not reassess it is also known from repository tasks [11].
With overfitting-patch records only, the rule kept its budget, but its net reward was 48% lower than that of two retries, as a point estimate (Table 9).
About one attempt in three was falsely accepted there, the account then refused further attempts, and no last attempt was made while a second retry would still have solved some functions.
A similar imitation of solutions that exploit the tests has been reported for other LLMs [69, 26].
The rule also does not recognize records that never help.
In simulated streams with such records and a false acceptance rate of 5%, its net reward was 0.0 solved issues, and that of two retries was 5.9 (Table 10), because the attempts with a record had a cost and never solved an issue.
A learned policy inside the last place could stop earlier, and the bound on the net loss would still hold (Theorem 7), but no net gain of such a policy was significant (Section 3.4).

The largest difference lies between the constructed and the real records.
In 79 public projects, the change selected by TF-IDF retrieval contained the whole repair in 0.3% of the cases, and even the best change of the history contained it in 3.5% (Table 11).
The added lines of most repairs are therefore not contained in one earlier change, and the gain that was measured with repair records cannot be expected from real histories.
Earlier counts are mostly higher, but their criterion is weaker, namely lines from anywhere in the project [48, 6].
Methods that gained on repository tasks did not rely on the whole repair in a record.
They used earlier repairs as examples [51] or repair trajectories of other tasks together with an analysis of the failed patch [45].
Whether such help also has a net gain over a second retry is the main open question.
For agent skills, which are no records of earlier issues, a significant gain over a third run without the skill was found with two of three larger LLMs, and it can be higher than over all tasks (Table 12).
A second obstacle is the verifier.
On published runs of real issues with the existing tests, both of two runs were rejected on only 10.7% of the issues, and a third run was then falsely accepted more often than it solved the issue, as point estimates (Table 12).
When the penalty for a false acceptance is at least one solved issue, such a third run loses on average.
The rule therefore needs a test that reproduces the issue.

The scope of these findings is limited by the design of the experiments.
The tasks are single functions with a failing test, and the records were constructed with knowledge of the fault.
Both LLMs have open weights, belong to one family and have a few billion parameters.
The functions and their repairs may have been part of the training data, which would affect both sides of a comparison.
The correctness of a solution is defined by hidden tests, and 12 of 389 logged solutions that had passed them failed on a larger test set.
The accounts were evaluated in a replay of the logged attempts and in simulated streams, so no agent has yet worked under them.
The last place was selected after the attempts of the function study had been seen, and none of the three prespecified comparisons of the confirmatory experiment concerns the place itself.
The function study contains extra attempts of one LLM on 47 functions, and 16 of them have an overfitting-patch record, so a difference that was not significant is weak evidence of equality.
Apart from the three prespecified comparisons and the five kinds of record of the function study, the intervals are not adjusted for the number of comparisons.
Some values of the published runs had been seen before the rules for their analysis were written.

The proved properties have conditions as well.
Harm that a returned attempt does to later issues is not covered by P1, and its amount adds to the possible loss (Theorem 7).
The same holds for a false positive assessment, a cost above the cap and harm beyond the reserve.
Two accounts do not bound the net loss relative to an agent that always retries, because they can refuse retries, and the maximum net loss relative to it was 39.6 solved issues (Section 3.5).
An accepted attempt without an assessment keeps its reserve blocked, so a few missing assessments can suspend the records.
The assessments also have a cost, and with half of the records correct and incorrect-patch records as the others, the net gain over two retries vanished at a cost of 0.65 solved issues per assessment (Section 3.5).
P2 holds for an agent that would have retried, and only when the assessments are correct.
P3 assumes that both accounts admit an attempt, that the record is selected without the help of the failed retry and that no issue affects another.

In general terms, the study replaces a question that is hard to answer with one that can be answered beforehand.
Many earlier methods try to determine which record can be trusted.
They show earlier records from the start [51, 11, 22], learn the use of memory from outcomes [27, 43, 81] or keep only the records that have helped before [47, 80, 82].
Others retrieve records after a failure [12, 13, 45, 71], some of them after several memory-free candidates [19, 72], or learn the next step without memory [49, 7, 61].
These are the first six groups of Table 14.
In most of them, misplaced trust in a record affects the solution of the agent, and the loss through it is bounded in expectation, with high probability or not at all.

The rule of Section 2 leaves the trust in a record open and bounds the loss through an error instead.
Three mathematical steps make this possible.
The order of the attempts turns the memory-free solution into a known reference, the bound on source selection makes a learned selector dispensable where attempts are cheap and the expected loss through false acceptances is small, and the account turns the remaining uncertainty into a budget.

Each step has a precedent in another field.
In medicine, the gain of a second test can be counted on the patients in whom the first one was negative [8].
In solver portfolios, fixed pre-solvers run before a learned selector [77].
Reserves for the worst-case loss protect portfolios [50], and learning-augmented online algorithms are kept close to an expert algorithm whose result is computed in parallel [38, 39].
For a coding agent, this result is not computed but assessed, and the assessment can be delayed, incorrect or missing.
By Theorem 7, a delayed or missing assessment adds nothing to the possible loss, and an incorrect one adds at most the amount by which it is too high.
For an agent with memory, neither this combination nor the properties P2 to P4 were found in the search described in Section 1.

The measurements add an empirical result to this framework.
They separate three effects that are often reported as one, namely the content of a record, the gain of an extra attempt and the harm of an incorrect record.
The content determined the gain, since only repair records had a significant net gain over a second retry with both LLMs.
The order and the account determined the loss, and this held for every kind of record.
A memory should therefore be compared with a second retry and not only with stopping, because otherwise the gain of the extra attempt is attributed to the memory.
For practice, a memory of unknown quality can be tried under a loss limit that is set beforehand, if the conditions of Section 2 hold.
Its records are read only where the verifier detects a failure, and they are suspended when too many accepted attempts remain without an assessment.

#### 5 Conclusion

In this study, a last-place memory rule with a prepaid loss account is developed for LLM-based coding agents.
The LLM first works without memory, and a record of an earlier issue is read in a clean context only after all memory-free attempts have failed the tests.
Every extra attempt is paid from an account that covers its cost cap and its worst-case harm until a person or hidden tests have assessed it.
Four properties of the rule are proved, three of them for any record.
A solution that has passed the tests is never replaced by a record.
For an agent that would have retried, a gain of the record over a retry can be identified, before attempt costs and with correct assessments, without a control attempt.
While the budget lasts and no issue affects another, an oracle selector that makes only one of the same two attempts gains at most the cost of one attempt per failed issue over making both, apart from errors of the verifier.
The net loss of the last attempts stays within the budget in every run and for any record, as long as the assessments that arrive are correct, cost and harm stay within their limits and no issue affects another.

In the experiments on logged attempts, even an oracle selector stayed within its bound, and with correct assessments the net loss stayed within the budget.
With both LLMs, the rule brought a net gain over a second retry where the record contained the repair.
Read before the first attempt and without a verifier, an incorrect-patch record lowered the number of solved functions by 44% and 78%, whereas no solved function was lost in the last place.
On MBPP+, the last attempt of the larger LLM with a record that contains the repair solved 3.9 times as many failed functions as a retry, and its net gain over a second retry was 0.461 [0.346, 0.576] solved functions per failed function.
The rule had a higher net reward than all learned policies with one attempt per issue in all ten settings, by up to 17.9 solved issues per stream, without any training.
Learned policies with up to two attempts had a higher net reward than the rule in at most three settings.
When all records contained incorrect patches that pass the tests, the account lowered the maximum net loss relative to one retry per issue by 87%, from 30.8 to 4.0 solved issues with a budget of 5.
The gain is limited as well.
For the smaller LLM, a record that only describes the fault had no significant net gain over a second retry, and the net reward with an incorrect-patch record was 0.082 lower than with this retry.
With correct records, the last place itself gave no significant net gain over reading the same record before the retry.
The study thus solves the problem of an unbounded loss through memory, under the conditions above, and it leaves open how much real records add.

Future work will focus on this open question.
In 79 public projects, an earlier change rarely contained the repair, so records of real projects, with their discussions and reviews, have to be tested in the last place.
Agents should then work under the accounts while they run, with assessments that are delayed or missing.
Larger LLMs of other families and issues without a failing test should be included, together with tests that reproduce the issue.
Where attempts are expensive, a learned policy inside the last place should also be studied, since the bound on the loss holds for every selection rule.
In this way, memory can add solutions within a preset loss limit, without learning beforehand which records to trust.

#### Declarations

#### Conflict of Interest

The author declares that there is no conflict of interest.

#### Ethics and Generative-AI Use Disclosure

The study evaluates publicly released open-weight language models on public benchmarks, with faults and records constructed for this study.
No human subjects are involved, and the forum questions and project histories are public.
The ideas, the method and the experiments of this study were designed by the author and continue the author’s earlier work, and all decisions belong to the author.
Large language models were used in two declared roles: as the objects of the study, and as assistants in carrying out the research and in preparing the manuscript, under the author’s direction and review.
All reported results were produced by executable programs.

#### Data Availability

The functions were taken from the public sets HumanEvalFix [52] and MBPP+ [3, 44], and the larger set of hidden tests from EvalPlus [44].
The published runs belong to SWE-bench Verified [35, 64], to the collections of SWE-rebench [5, 4], to SkillsBench [40] and to a study on added context [19] with bugs of BugsInPy [75].
The duplicate questions were taken from twelve forums of the public collection CQADupStack [24], in the layout of the retrieval benchmark BEIR [66].
The repairs and their earlier changes were read from the public histories of 79 Python projects.
The replay data of an earlier preprint of the author [30], available at https://github.com/PhiniteLab/codex-issue-memory, were examined, but no result of this paper is computed from them.
The injected faults, the constructed records and the attempts of the two LLMs were generated for this study.

#### Code Availability

The code, the formal proofs and the data behind the tables are kept in the author’s project repository, which was not public when this paper was prepared.

#### Relation to Earlier Preprints

This study addresses the same question as three earlier preprints of the author [29, 30, 31], with a different method and a different evaluation.
The differences are described in Section 1.
