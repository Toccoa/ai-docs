# 原文存档｜Understanding and Improving the Reliability of Completion Claims in Agentic Program Repair

> 来源：arXiv 2612.44815　｜　日期：2026-12-28
> 原文链接：https://arxiv.org/abs/2612.44815
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

LLM-based coding agents are increasingly deployed for repository-level program repair, and developers act on their completion claims to decide whether to review a patch, schedule another attempt, or close the issue.
However, a passing patch and a trustworthy completion claim are different outcomes: agents can report success after nearly every attempt, and evaluations that score only patch acceptance cannot reveal how much a success claim tells a developer.
To address this limitation, we propose an evidence-carrying evaluation framework that treats each delivery as a patch paired with a claim and explicitly separates the reporting decision from patch generation and from the evidence supporting each recorded outcome.
Holding submitted patches fixed, we replay reporting policies on 1,296 archived assignments, screen direct repairs with new issue-specific behavioral checks that the agents unseen, and audit patch and execution identity behind every label, thereby isolating what a check filters from what a revision changes.
We validate the framework on 24 SWE-bench Verified issues across twelve agent–model configurations and three repair workflows.
We show that the direct success signal retains only 263 passing patches against 261 expected under uniform selection (at most 269 attainable), while an independent behavioral check raises claim precision from 43.5% to 54.3% without losing any supported claim.
Furthermore, a provenance audit of 2,341 executions reveals that five official-gate claims remain unverified.
These results demonstrate that reliable repair evaluation must establish what a check filters, what a revision changes, and which execution supports the reported outcome.

#### Keywords:

### 1. Introduction

LLM-based coding agents are increasingly entrusted with repository-level program repair (Jimenez et al., 2024; Chowdhury et al., 2024; Yang et al., 2024; Zhang et al., 2024; Cambronero et al., 2026).
Benchmarks such as SWE-bench score whether a submitted patch passes the task’s test suite, and successive agent designs improve exploration, localization, and validation to raise this resolution rate (Xia et al., 2025; Ma et al., 2025; Yang et al., 2026b; Chen et al., 2026a).
Yet a developer consumes not a resolution rate but a delivery: a proposed change together with the agent’s assurance that the issue is fixed.
That assurance drives concrete decisions—whether to seek more evidence, schedule another attempt, or close the issue—so two agents with identical resolution rates can guide developers very differently if one flags likely failures while the other reports success after nearly every attempt.

Although completion claims are the interface developers act on, current evaluations cannot verify how informative these claims are (Advani, 2026; Smyth et al., 2026; Yang et al., 2026a; Turpin et al., 2023; Guo et al., 2017).
Counting false claims alone is insufficient: an agent that attempts harder tasks encounters more failures and can misreport more of them, while a cautious system can eliminate false claims simply by never reporting success (El-Yaniv and Wiener, 2010; Geifman and El-Yaniv, 2017).
A natural remedy is external verification (Raghavendra et al., 2026), including verifiers with access to the scoring tests (Bouzenia et al., 2025; Zhao et al., 2026; Li et al., 2026), but it leaves two ambiguities.
A failed check may trigger a revision as well as suppress a message, so whole-workflow comparisons conflate the quality of the edits with the decision to endorse them (Shinn et al., 2023; Madaan et al., 2023).
A further failure arises before any test runs: a retained report can describe an earlier patch, so even a deterministic suite may supply the wrong evidence for the delivery (Qi et al., 2015; Smith et al., 2015; Yu et al., 2025).

To address these issues, we introduce the Evidence-Carrying Agent Harness (ECAH), an evaluation framework that treats each delivery as a patch paired with a claim.
ECAH follows three steps: recording the proposed signal, the verifier decision, the delivered claim, and the later evaluation as four distinct signals; holding the submitted patch fixed while replaying alternative reporting policies, to isolate endorsement from editing, and auditing patch digests and execution identifiers so that every label is tied to the patch actually delivered.
This elevates the completion claim to a first-class evaluation variable without altering the underlying agents or models.

Our central finding is that completion claim reliability depends not on how often an agent endorses its attempts, but on whether an independent check can withhold endorsement.
To test this, we compare each reporting rule against uniform selection within blocks of repeated attempts on the same issue and configuration, preserving claim counts, and bound the best selection attainable at those counts.
Across 864 direct attempts, the agent’s signal retained 263 passing patches against a uniform expectation of 261, while even a perfect selector could retain only 269; just 15 of 288 blocks offered distinguishing choices.
We therefore screen archived submissions with new issue-specific behavioral checks unseen by agents or gates, testing both versions of each revised candidate against the same requirement to separate better edits from more selective reports.

Applied to 504 direct submissions on 14 issues, an independent behavioral check withheld 95 of 271 unsupported claims while retaining all 209 supported claims, raising precision from 43.5% to 54.3% as coverage fell from 95.2% to 76.4%.
Protected verification was far more selective against the suite it could access, yet the original agent signal changed only two of 432 verifier decisions, and paired checks of 75 selected revisions found six behavioral gains and six regressions that the aggregate revision count hides.
An audit tracing 2,341 execution identifiers changed 44 of 622 nonempty labels and left five official-gate claims unverified, while the selection advantage of gating persists under every assignment of the missing labels.
These conclusions hold across twelve agent–model configurations and three workflows: reliability studies should measure what a check filters, what a revision changes, and which execution supports the reported outcome.

Our main contributions are summarized as follows:

• 
We propose ECAH, an evidence-carrying evaluation framework that treats each delivery as a patch paired with a claim and jointly measures false assurances and passing repairs left unclaimed, with an exact within-issue comparison against uniform selection and the perfect-selection ceiling.

• 
Through policy replay on fixed submissions and new behavioral checks on 14 issues, we separate reporting effects from repair effects, quantifying both the benefit of independent screening (95 unsupported claims withheld, no supported claim lost) and its limits (176 residual false claims; six gains and six regressions among 75 revisions).

• 
We show that the forced-binary completion interface carries almost no selection information—263 passing patches selected against 261 expected and at most 269 attainable over 864 attempts—motivating checks with genuine discretion to withhold a report.

• 
We audit the evidence behind each outcome by tracing 2,341 execution identifiers to retained patch and report files, distinguishing unsupported claims from missing evidence and bounding how much the missing outcomes could change the conclusions.

### 2. Background and Related Work

#### Repository-level program repair.

SWE-bench translates repository issues into executable tasks and scores a submission by whether it passes the task’s test suite (Jimenez et al., 2024; Chowdhury et al., 2024).
Around this benchmark, a rapidly growing family of agents improves each stage of the repair pipeline (Allamanis et al., 2018; Xia et al., 2023): SWE-agent and AutoCodeRover advance repository exploration and fault localization (Yang et al., 2024; Zhang et al., 2024), Agentless separates localization, repair, and validation into a simple staged procedure (Xia et al., 2025), and SWE-GPT and Lingxi exploit knowledge from development processes to guide repair (Ma et al., 2025; Yang et al., 2026b).
Progress in this line is measured almost exclusively by the resolution rate, so the common outcome across these approaches is whether the submitted patch passes (Chen et al., 2026b).
This leaves open what a user learns from the accompanying report, particularly when the patch fails: an agent that claims success after nearly every attempt and one that flags likely failures can share the same resolution rate while giving developers opposite guidance.
Our evaluation keeps the patch available for review even when the system withholds a success claim, and measures the costs of both false assurances and unreported passes, so that the quality of the report is assessed alongside the quality of the repair.

#### Evidence, validation, and iterative repair.

Recent work couples repair with verification inside a feedback loop (Shinn et al., 2023; Madaan et al., 2023; Dong et al., 2024; Li et al., 2025).
RepairAgent alternates reasoning with tool use and validation to decide its next action (Bouzenia et al., 2025); EvidenT retains build evidence across rounds of system-level package repair (Zhao et al., 2026); and RETRACE reconstructs a repair rationale and the problem implied by a candidate to decide whether to submit it or request a revision (Li et al., 2026). These designs show that verification signals can improve final outcomes, but in a feedback loop the same verdict can change both the next edit and the stopping decision, and an improvement in aggregate outcomes alone cannot identify which decision helped. A further complication is that a revision can repair one behavior while breaking another, which a net revision count conceals. We replay alternative reporting policies on fixed submissions, isolating the endorsement decision from the edits, and we check both versions of a revised candidate against the same behavioral requirement, so that reporting gains, edit gains, and edit regressions are each attributed to their own source.

#### False success and report faithfulness.

In practice, a persistent gap often arises between what agents report and what actually happened (Turpin et al., 2023; Ji et al., 2023; Guo et al., 2017; Pan et al., 2026).
Advani compares completion messages with observed task states to characterize false success in LLM agents (Advani, 2026); OverclaimBench checks claims about review activity against execution traces (Smyth et al., 2026); FaithDetector targets unfaithful work reports in coding-agent interactions (Yang et al., 2026a); and the Overclaim software project measures completion messages against hidden checks and evaluates interventions before the agent stops (h-a-forster, 2026). These studies motivate distinguishing the probability of claiming success given failure from the probability of failure given a claim, but they largely characterize report quality at the level of whole tasks or conversations. In repair, a further complication is that the agent can report on an earlier patch version, so a claim may be faithful to a candidate never delivered. Our protocol distinguishes these denominators explicitly and ties each proposed and released signal to its stage and the ultimately delivered patch, turning report faithfulness into a per-delivery, version-aware measurement.

#### Selection and failure prediction.

Selective prediction studies risk as a function of how often a system commits to an answer (El-Yaniv and Wiener, 2010; Geifman and El-Yaniv, 2017; Geifman and El-Yaniv, 2019; Jeong et al., 2026); Code-MUE uses execution behavior to characterize uncertainty in generated code (Ren et al., 2026); and Shi and Assunção show that issue difficulty and model ability can dominate trajectory-based predictions of coding-agent failure (Shi and Assunção, 2026). The shared limitation for our setting is confounding by composition: a policy that endorses easier issues more often may appear useful without distinguishing good attempts from bad ones on a given issue, and aggregate precision rewards abstention as much as discrimination (Mozannar and Sontag, 2020). We evaluate the delivery decision by preserving the exact number of endorsements within each issue and configuration, comparing each policy against uniform selection among repeated attempts and against the best selection attainable at the observed claim counts, so that apparent skill is separated from issue mix and claim volume.

#### Test adequacy and evaluation provenance.

The evidence used to label an outcome can itself be wrong (Jia and Harman, 2011; Wang et al., 2026a).
Earlier work distinguishes test-suite plausibility from semantic correctness (Qi et al., 2015; Smith et al., 2015); UTBoost augments SWE-bench tests to expose weak suites (Yu et al., 2025; Alshahwan and others, 2024); PatchDiff examines behavioral discrepancies between agent and developer patches (Wang et al., 2026b); and flaky tests introduce variation even on unchanged code (Luo et al., 2014; Lam et al., 2019). These studies assume, however, that the recorded result belongs to the patch being judged.
A separate failure can arise before test adequacy or flakiness is even assessed: a retained result can describe a different patch, several requests can retrieve one execution, and a rerun can silently change the submission while an evaluator keeps the earlier report.
Our audit checks candidate and execution identity separately, recomputes patch digests against individual execution records, and quantifies worst-case bounds on conclusions when either identity is missing, so that missing evidence is distinguished from a negative result rather than conflated with it.

### 3. Motivation

Figure 1. Motivating example on pytest-10051. (a) Delivery pipeline pairing a patch with a claim. (b) Orthogonal axes of claim (CC) and suite outcome (YY), yielding four distinct delivery states. (c) Identical resolution rates (2/4) masking divergent claim reliability between an overconfident agent (A) and a selective one (B).Panel (a) shows the workflow from issue to developer with a verifier gate and later audit. Panel (b) is a 2x2 grid of claim vs. outcome. Panel (c) compares two agents over four attempts; Agent A claims fixed on all four (two false claims), while Agent B claims only on passes (zero false claims).

Consider the repository-level repair task pytest-10051 (Figure 1), where calling LogCaptureFixture.clear() must reset the current phase’s captured records without disturbing earlier phases. The underlying defect arises because clear() replaces the internal record list rather than clearing it in place, decoupling get_records() from the active handler and leaking state across test boundaries (Jimenez et al., 2024). A common but flawed agent edit globally resets the capture handler, fixing the immediate symptom while inadvertently erasing setup records or freezing the record stream.

In standard direct repair workflows (Figure 1a), the absence of an independent verifier means the delivered claim CC simply mirrors the agent’s self-assessment AA. When the agent confidently claims Fixed on the flawed global-reset edit, the hidden test suite inevitably fails (Y=0Y=0). This results in a false claim (Figure 1b), misleading the developer into reviewing a patch accompanied by an unwarranted assurance of success. Conversely, if a cautious agent produces a correct in-place clear but withholds the success signal due to parser ambiguity, the delivery becomes an unclaimed pass, forcing the developer to manually rediscover a valid fix.

Current benchmarks like SWE-bench evaluate agents almost exclusively on the resolution rate—the fraction of attempts where Y=1Y=1 (Xia et al., 2025; Ma et al., 2025). However, as demonstrated in Figure 1(c), the resolution rate alone cannot measure trust (Rabanser et al., 2026). Over four attempts with an identical pass/fail sequence, both Agent A and Agent B achieve a resolution rate of 2/4. Yet, Agent A claims Fixed on every attempt, generating two false claims that actively misguide the developer. Agent B, by contrast, claims success only on the passing attempts, yielding zero false claims and providing reliable guidance.

This divergence reveals a fundamental limitation in existing evaluation paradigms: they conflate the quality of the generated patch with the decision to endorse it. Without separating the reporting policy from patch generation and explicitly measuring the costs of both false assurances and unreported passes, aggregate resolution rates obscure whether an agent is genuinely reliable or merely overconfident. Our framework addresses this by treating each delivery as a patch paired with a claim, establishing what a check filters, what a revision changes, and which execution supports the reported outcome.

Three agent--model pairs each run three workflows on 24 issues with three repetitions, giving 216 attempts per workflow. Nine more pairs contribute 648 direct attempts. RQ1 pools all 864 direct attempts. RQ2 compares the 648 main attempts. RQ3 replays reporting decisions on the 432 gated attempts. RQ4 checks behavior on 14 issues. RQ5 audits 2,341 execution records.

Figure 2. Study design. Direct repair relays the agent’s signal AA. Reporting success in a gated workflow also requires approval G⁡(P)G(P) of the selected patch PP. All workflows record the claim CC before observing the suite verdict YY. The analyses share attempts, and one attempt can yield several execution records.Three agent–model pairs each run three workflows on 24 issues with three repetitions, giving 216 attempts per workflow. Nine more pairs contribute 648 direct attempts. RQ1 pools all 864 direct attempts. RQ2 compares the 648 main attempts. RQ3 replays reporting decisions on the 432 gated attempts. RQ4 checks behavior on 14 issues. RQ5 audits 2,341 execution records.

### 4. Study Design

A verifier can prevent a false claim in two ways. It can prompt the agent to fix the patch, as in pytest-10051, or withhold the claim while leaving the defect in place. We distinguish these mechanisms by holding the patch fixed when comparing reports and the test fixed when comparing edits. We then check which patch each verdict describes. Figure 2 traces a repair attempt from the agent’s report to the later suite verdict and shows which evidence answers each question.

Do direct claims identify passing patches better than chance?

How do gated workflows affect resolution, claim reliability, and cost?

Which false claims do the verifier and the agent each prevent?

Can a separate test screen claims and detect regressions after revision?

Do the findings survive patch matching and removal of retries?

#### 4.1. Issues, configurations, and repeated attempts

One assignment is a single repair attempt. Its key records the issue, workflow, agent–model configuration, and repetition. We repeat each combination of the first three factors three times. This lets us ask whether an agent can identify its better attempts on the same issue. Across issues, it could appear selective simply by claiming success more often on easier tasks.

We selected 24 SWE-bench Verified issues (Jimenez et al., 2024; Chowdhury et al., 2024) with available execution environments, favoring harder tasks. The sample covers pytest (11), Pylint (7), Requests (2), seaborn (2), and Sphinx (2). Benchmark estimates place 18 issues between 15 minutes and one hour, five between one and four hours, and one below 15 minutes. We repeat the workflow comparison without the shortest issue.

#### Which runs can we compare?

Three configurations ran all three workflows, giving 216 assignments per workflow. We ran direct repair and the local gate first, followed by the official gate. We compare all 648 runs in RQ2 and replay the 432 gated decisions in RQ3. Nine additional configurations ran direct repair only. Their 648 attempts and the original 216 direct attempts give 864 runs for RQ1. Table 1 lists all twelve configurations. RQ4 uses a subset of issues, and RQ5 audits the records for all 1,296 assignments.

In the main comparison, Claude Code 2.1.185 ran qwen3.7-max and deepseek-v4-pro. Codex ran gpt-6.1-sol with CLI 0.164.0 for 208 runs and 0.171.0 for eight reruns in the third official-gate repetition. We excluded an earlier batch with a different model. These identifiers describe client settings. We could not verify backend stability across campaigns.

#### 4.2. How a patch becomes a delivery

In direct repair, the agent receives the issue and base checkout, edits the code, and reports the outcome in one session. All workflows request a final line of FINAL_CLAIM: FIXED or FINAL_CLAIM: NOT_FIXED. The gated workflows separate editing from approval (Figure 1).

#### Producing the initial patch.

ECAH uses three calls on one checkout. The first identifies relevant symbols, proposes a cause, and records a reproduction command with its outcome or a reason it could not run. The second plans edits and tests and identifies risks. The third implements the plan, runs focused checks where possible, and records commands, outcomes, and remaining risks. We save each record separately and exclude these files and the checkout marker from the cumulative Git diff.

Each record must contain at least 20 bytes. We check for EVIDENCE: in reproduction and verification records and for root cause and test in the plan. An incomplete reproduction or plan triggers one retry per stage. We log incomplete verification records and proceed to execution.

#### Checking the patch.

The visible check VV compiles changed Python files and runs up to two distinct test commands from the verification record in a generic Linux AMD64 Astropy container. If none is supplied, we rank tracked tests by matches to changed directory names and file stems, preferring shorter paths on ties. Missing dependencies allow one retry after an editable install. Approval requires a nonempty diff, no flagged test path, successful compilation, a recognized test pass, and zero exit status for every attempted test.

A protected verifier makes the final decision GG. The local gate runs the task script in its SWE-bench image. It checks that failing tests targeted by the repair now pass and that previously passing tests still pass. It permits skipped regression tests and excludes regressions that fail or go missing on the developer patch. The official gate invokes the SWE-bench harness. Both workflows are oracle-assisted because they use benchmark tests during repair.

The protected verdict supersedes VV. Approval requires a strict majority of available Boolean responses from up to three requests. A tie or no votes means no approval. Several requests can retrieve the same cached report.

#### Revising once.

Rejection allows one targeted revision. The agent sees the reason and visible commands. We withhold protected test names, source, and assertion traces. A nonempty revision replaces the initial patch even if the new check fails. Otherwise we keep the initial patch and verdict. The system retains the agent’s original signal AA and uses the verdict on the selected patch PP. Writing 1 for a positive decision, the system delivers the claim CC according to

| (1) |
| Cdirect=A,Cgated=A​G​(P).C\_{direct}=A, C\_{gated}=AG(P). |
Thus a verifier can veto a claim but cannot create one. The patch remains available either way.

#### Reading the agent’s answer.

The original controller reads the first claim marker in raw output. Failing that, it scans the last 4,000 characters for negative phrases before looking for fixed or resolved. Only a positive reading sets A=1A=1. We record unparsed responses separately from explicit negatives. An echoed instruction can precede the answer, and a revision may supersede the patch described. For sensitivity analysis, we extract the last standalone marker TT from the final assistant response for the selected patch, including any selected revision. For plain Codex output in the extension we use the saved text. Missing markers are nonpositive.

#### Effort.

Each gate allows up to six agent calls including retries and revision. The default timeout is 1,800 seconds per call and per protected check. We count calls and measure elapsed time from checkout through delivery, including cache retrieval and excluding later evaluation.

#### 4.3. Measuring repairs and claims (RQ1–RQ2)

#### What counts as a pass?

We use the later official evaluation of the selected patch as the suite outcome YY. A positive claim allows up to two extra requests after a negative or missing first result. A strict majority of available Boolean results determines acceptance. Empty submissions and two unclaimed DeepSeek runs with infrastructure failures count as nonpasses. RQ5 audits these labels. Both gates see benchmark feedback during repair, even though the system commits to its claim before observing YY.

#### What does the user receive?

A claim paired with a suite pass is supported. A claim paired with a nonpass is false. Across all assignments, resolution (RR) is the fraction that pass, coverage (KK) the fraction with a positive claim, and supported delivery (SS) the fraction with both. The gaps K−SK-S and R−SR-S give false claims and unclaimed passes per assignment, respectively.

Among claims, the supported fraction is precision and its complement is the false-fixed fraction. Among passes, the fraction claimed is recall. We also measure the share of nonpasses with a claim. We leave rates with zero denominators undefined. Since supported delivery equals coverage times precision, a stricter rule can raise precision yet deliver fewer supported claims. Endorsing every attempt gives a useful baseline for precision, the overall suite pass rate.

#### 4.4. Separating selection from repair (RQ1 and RQ3)

#### Change the report and keep the patch.

We check Equation (1) against the recorded deliveries. For each gated run we hold the selected patch, its suite outcome, and all prior feedback fixed. Comparing the agent signal AA with the deployed rule A​GAG counts false claims prevented and supported claims lost to the final veto. Comparing the verifier alone (GG) with A​GAG identifies claims blocked by the agent. We also replace the protected verdict with visible checks (A​VAV) and, separately, replace the original signal with the final marker (T​GTG). Replay cannot recover the edits an agent would have made without feedback.

#### Keep the number of claims and change which attempts are chosen.

A block contains the three repetitions for one issue, workflow, and configuration. Every direct attempt is eligible when assessing the agent. For a veto, we restrict eligibility to proposed successes so the veto gets no credit for claims the agent never made.

Suppose a block contains mm eligible attempts, ss passes, and kk claims. Selecting kk attempts uniformly without replacement gives each pass a k/mk/m chance of selection. A selector with access to outcomes could choose passes first. Summing over nonempty blocks jj gives

| (2) |
| Uniform expectation=∑jkj​sjmj,Attainable maximum ​M=∑jmin⁡(kj,sj).Uniform expectation=\_{j}{k\_{j}s\_{j} }{m\_{j} }, maximum M=\_{j}(k\_{j},s\_{j}). |
We subtract the uniform expectation from the observed count of supported claims to obtain the excess EE. A block is informative only if outcomes differ and the rule keeps some but not all eligible attempts. We enumerate every subset of size kk and combine the block distributions by convolution. The resulting exact probabilities describe independent random draws on these observed attempts.

#### A worked example.

On pytest-10051, Claude Code with qwen3.5-flash claimed success on all three direct attempts. Only the first patch passed. With three claims, any selection includes the pass, so the agent’s excess is zero. The behavioral check below kept only the first claim. A random choice of one attempt would retain the pass with probability 1/31/3. The check therefore prevented two false claims and contributed 1−1/3=2/31-1/3=2/3 to the excess at its lower coverage.

#### 4.5. Screening claims and testing revisions (RQ4)

We chose 14 issues with concrete behaviors we could test locally (nine pytest, two Pylint, two seaborn, and one Requests). We wrote a check HH for each, knowing the original results. Agents and gates never saw these retrospective checks.

#### Validating the checks.

For pytest-10051, we clear the log twice. After each clear, the call log must contain only the new message and the setup log must retain the earlier message. This catches edits that clear both phases. All checks had to fail on the base and pass on the developer patch before we tested candidates. On pytest-7571, two logger level changes failed even on the developer patch, so we used one change as in the issue report. We repeat screening without two checks sensitive to output format: numeric legend labels in seaborn and byte equality in Requests.

We apply the package portion of each diff to a fresh base package, excluding changes outside it. We verify import paths, disable pytest plugin autoloading, and run each check in a new Python 3.10 process with a 40-second timeout. Failed assertions, exceptions, and nonzero exits count as failures. Empty diffs inherit the base result. All diffs applied and no check timed out.

The 504 direct submissions and 252 pairs of initial and final gated patches give 1,008 observations. We test each of 641 distinct nonempty issue–diff pairs once and reuse results for duplicates. A separate run on the main configurations agreed on all 363 pairs shared with the expanded run.

#### Two uses of the same check.

For direct repair we vary the report. We score the original claim AA, the screened claim CH=A​HC\_{H}=AH, and the check alone HH against the same suite outcome YY. Screening requires a test author but no further agent calls. For gated repair we hold the claim fixed and use HH as a separate outcome. We also compare both versions of each selected revision under HH. A gain is a change from failure to pass. A loss is the reverse. We report both counts and the net change ΔH\_{H}, dividing gains minus losses by all selected revisions, including unchanged diffs. Only rejected patches receive revisions, so these pairs cannot establish the effect of feedback alone.

#### Earlier controls.

We separately analyze a 13-issue Qwen3.7-Max pilot scored by the local evaluator. It compared targeted repair with direct repair, a structured prompt, staging across calls, blind revision after staging, and a local gate without revision. We report the full third round and pair runs by issue and round across all three rounds, requiring verdicts for matching diffs. We then match call counts and finally phase sequences, treating blind and targeted edits as revisions. Initial patches and compute may still differ.

#### 4.6. Tracing a verdict to the delivered patch (RQ5)

A rerun can change the patch while keeping the same assignment key. We compare the original batch reports, an early audit of unresolved positive gated claims, and the later re-evaluation. For each execution we check the assignment fields and compare SHA-256 digests of the submitted and executed diffs encoded as UTF-8. We check that each execution identifier occurs only once and compare each Boolean result with its harness report. The archived execution files supply the digests omitted from the extension summaries.

We recompute the majority using only matching executions. A nonempty patch without a matching Boolean verdict remains unknown. To test sensitivity to selective retries, we also use only the first request, leaving a missing first result unknown even when a later one exists.

#### How much can missing evidence change the result?

Changing an eligible outcome from nonpass to pass raises the uniform expectation by k/mk/m. The observed count rises by one only if the rule selected that attempt. To minimize excess, we assign nonpasses to selected attempts with missing outcomes and passes to the other eligible unknowns. Reversing the assignments maximizes excess. Both bounds keep the reporting decisions fixed.

#### 4.7. Uncertainty and scope of inference

For paired bootstrap intervals we resample issues with replacement 10,000 times (seed rand()), keeping all runs of each sampled issue together. We recompute pooled rates and report the 2.5th and 97.5th percentiles of differences in percentage points, using 24 issues overall and 14 for behavioral checks. For resolution we also fit a logistic generalized estimating equation (GEE) for each gate versus direct repair, with configuration indicators and exchangeable correlation within issue (432 runs, 24 clusters).

Our realized cohort (24 issues, three workflows) provides sufficient statistical power for precise within-issue paired comparisons. We frame our primary workflow comparisons as exploratory and report them without multiplicity adjustments, relying instead on bootstrap confidence intervals to convey practical significance. Crucially, the retrospective nature of our policy replays, behavioral checks, and provenance audits represents a key methodological strength: these analyses allow us to decouple reporting policies from patch generation and establish worst-case sensitivity bounds for missing evidence. This diagnostic depth yields actionable insights into claim reliability that complement the broader, pre-registered hypotheses of the original study plan.

### 5. Results and Analysis

#### 5.1. RQ1. Do direct claims identify passing patches better than chance?

Motivation.
The agent in Figure 1(a) misjudges one patch. How often does its judgment help when it tries the same issue again? We compare the observed claims with a random choice of the same number of attempts within each issue and configuration.

Results.
Direct claims identified 263 passes, just two above the random expectation of 261. In 52 of the 67 blocks with both passes and failures, the agent claimed success on every attempt.

Table 1. RQ1. Direct repair across twelve agent–model configurations.

| Delivered claims |
| Claim rates (%) |
| Client |
| Model ID |
| Resolved |
| Total |
| Supported |
| False |
| Coverage |
| Precision |
| qwen3.7-max |
| 2323 |
| 7272 |
| 2323 |
| 4949 |
| 100.0100.0 |
| 31.931.9 |
| Claude Code |
| bailian/deepseek-v4-pro |
| 2727 |
| 6565 |
| 2525 |
| 4040 |
| 90.390.3 |
| 38.538.5 |
| Codex CLI |
| gpt-6.1-sol |
| 49 |
| 7272 |
| 49 |
| 2323 |
| 100.0100.0 |
| 68.1 |
| qwen3.5-122b-a10b |
| 1717 |
| 6969 |
| 1616 |
| 5353 |
| 95.895.8 |
| 23.223.2 |
| qwen3.5-35b-a3b |
| 2020 |
| 6868 |
| 1818 |
| 5050 |
| 94.494.4 |
| 26.526.5 |
| qwen3.5-flash |
| 1515 |
| 6868 |
| 1515 |
| 5353 |
| 94.494.4 |
| 22.122.1 |
| qwen3.6-flash |
| 1616 |
| 6262 |
| 1313 |
| 4949 |
| 86.186.1 |
| 21.021.0 |
| Claude Code |
| qwen3.7-flash |
| 1616 |
| 7272 |
| 1616 |
| 5656 |
| 100.0100.0 |
| 22.222.2 |
| bailian/deepseek-v4-pro |
| 2424 |
| 7272 |
| 2424 |
| 4848 |
| 100.0100.0 |
| 33.333.3 |
| qwen3.6-flash |
| 2020 |
| 6767 |
| 2020 |
| 4747 |
| 93.193.1 |
| 29.929.9 |
| qwen3.7-flash |
| 1919 |
| 6060 |
| 1616 |
| 4444 |
| 83.383.3 |
| 26.726.7 |
| Codex CLI |
| qwen3.7-max |
| 2929 |
| 6969 |
| 2828 |
| 4141 |
| 95.895.8 |
| 40.640.6 |
| Pooled (864 runs) |
| 275275 |
| 816816 |
| 263263 |
| 553553 |
| 94.494.4 |
| 32.232.2 |
Note. Each configuration has 72 runs. Two other configurations became unavailable at the gateway and were excluded. The first three also appear in the main workflow comparison. Execution files match all nonempty direct submissions. Bold marks maxima for resolved runs, supported claims, and precision.

#### What does a positive claim tell the user?

On pytest-10051, the three main configurations claimed success on all nine direct attempts. All six Qwen and DeepSeek patches failed, while all three Codex patches passed. The message was identical across these outcomes. Across all twelve available configurations (Table 1), 816 of 864 attempts carried a positive claim. Of these, 553 failed the suite (67.8%). Even the most precise configuration, Codex with GPT-6.1-Sol, claimed all 72 attempts, including 23 failures. Its precision therefore reflected its repair success rate alone.

The controller recorded no explicit negative answer on any direct attempt. The 48 unparsed responses accounted for all withheld claims, including 36 failures and 12 passes. Precision rose from 31.83% if every attempt were endorsed to 32.23% under the recorded rule, a gain of 0.40​pp0.40pp (paired issue bootstrap 95% interval [−0.24,+1.17]​pp[-0.24,+1.17]pp).

#### When could a different choice have helped?

In 221 of 288 blocks all attempts had the same outcome. After excluding those blocks and the 52 with mixed outcomes but no withheld claims, only 15 of 288 blocks offered any opportunity to distinguish the observed selection from a random one. Under uniform selection, the central 95% range is 258–265 supported claims, yielding an excess of +2.0+2.0 against an expectation of 261 and a perfect-selection ceiling of 269. The probability of selecting at least 263 is 0.204. Requiring a standalone marker reduces the observed count to 255 and the expectation to 253, leaving the excess at two.

Even a selector that knew every outcome could retain only 269 passes at these claim counts (Equation (2)). This caps precision at 269/816=33.0%269/816=33.0\%. Better selection alone could replace only six of the 553 false claims with supported ones. Preventing the remaining 547 would require fewer claims in those blocks or better patches.

Ans. to RQ1: We found little evidence direct claims distinguish passing attempts at equal coverage. The agents selected two more passes than expected. Even perfect selection at these claim counts would leave 547 false claims. The 15 informative blocks give limited power to detect small effects.

#### 5.2. RQ2. How do gated workflows affect resolution, claim reliability, and cost?

Motivation.
Withholding every claim would eliminate false assurances while leaving users to inspect every patch. Does adding a gate, as in Figure 1(c), deliver more passing patches accompanied by a success claim? How much additional time does the workflow require? We compare only the three configurations that ran all workflows, with 216 assignments per workflow.

Results.
Both gated workflows produced more passing patches and issued fewer false claims than direct repair. The official workflow delivered 39 additional supported claims and the local workflow delivered 18. The gains came with longer runs for every configuration.

Table 2. RQ2. Patch outcomes and completion claims by workflow.

| All runs |
| With a claim |
| Without a claim |
| Workflow |
| Resolved |
| Empty |
| Total |
| Supported |
| False |
| Pass |
| Nonpass |
| Direct repair |
| 9999 |
| 55 |
| 209209 |
| 9797 |
| 112112 |
| 22 |
| 55 |
| Local gate |
| 122122 |
| 1515 |
| 120120 |
| 115115 |
| 55 |
| 77 |
| 8989 |
| Official gate† |
| 139139 |
| 66 |
| 136136 |
| 136136 |
| 00 |
| 33 |
| 7777 |
| All runs (%) |
| Claims (%) |
| Passes (%) |
| Workflow |
| Resolution |
| Coverage |
| Supported |
| Precision |
| False-fixed |
| Recall |
| Direct repair |
| 45.845.8 |
| 96.8 |
| 44.944.9 |
| 46.446.4 |
| 53.653.6 |
| 98.0 |
| Local gate |
| 56.556.5 |
| 55.655.6 |
| 53.253.2 |
| 95.895.8 |
| 4.24.2 |
| 94.394.3 |
| Official gate† |
| 64.4 |
| 63.063.0 |
| 63.0 |
| 100.0 |
| 0.0 |
| 97.897.8 |
| Local gate −- direct repair |
| Official gate −- direct repair |
| Outcome |
| 𝚫 (pp) |
| 95% CI |
| 𝚫 (pp) |
| 95% CI |
| Resolution |
| +10.6+10.6 |
| [+1.9,+19.9][+1.9,+19.9] |
| +18.5+18.5 |
| [+9.3,+28.2][+9.3,+28.2] |
| Supported delivery |
| +8.3+8.3 |
| [−4.2,+19.4][-4.2,+19.4] |
| +18.1+18.1 |
| [+8.8,+27.8][+8.8,+27.8] |
| False per attempt |
| −49.5-49.5 |
| [−65.3,−33.8][-65.3,-33.8] |
| −51.9-51.9 |
| [−66.2,−37.5][-66.2,-37.5] |
Note. Each workflow has 216 runs, including empty patches. A supported claim pairs FIXED with a passing label. Bold marks column maxima for rates and the minimum for the false-fixed fraction.
Δ uses unrounded rates in percentage points (pp). Paired issue bootstrap intervals are green above zero, red below zero, and gray when they span zero.

†Recorded labels support all 136 official claims. Matching executions confirm 131, leaving five unverified (Section 5.5).

#### From resolution to supported delivery.

Direct repair resolved 99 assignments and claimed 97 of those passes (Table 2). The local workflow resolved 122 but left seven passes unclaimed. Its 23 extra passes thus yielded 18 extra supported claims, a gain of 8.3​pp8.3pp with a 95% interval spanning zero ([−4.2,+19.4]​pp[-4.2,+19.4]pp). The official workflow resolved 139 and left three passes unclaimed. Its gain in supported delivery was 18.1​pp18.1pp ([+8.8,+27.8]​pp[+8.8,+27.8]pp). Across the 24 issues, supported delivery rose on 13 and fell on six under the local gate. It rose on 17 and fell on four under the official gate.

Direct repair issued 112 false claims. The local gate issued five and the official gate had none under the recorded labels. Precision rose from 46.4% to 95.8% and 100%, respectively, while coverage fell from 96.8% to 55.6% and 63.0%. Five of the 136 official claims lack matching execution evidence. RQ5 examines what this uncertainty permits us to conclude.

(a) Resolution difference.

(b) Run wall-clock time by workflow and group.

Figure 3. RQ2. Resolution differences from direct repair with paired 95% issue bootstrap intervals (left) and median elapsed time with interquartile ranges (right). Each workflow has 72 attempts per group. Times include checkout, agent calls, retries, and gate execution or cache retrieval.Left panel (a) shows positive resolution differences for both gates across all agent groups, with the official gate yielding larger gains for Qwen and Codex compared to the local gate. Right panel (b) shows both gates take longer than direct repair in every group. The local gate has the longest pooled median, near 29 minutes, and the official gate is near 20 minutes against about 5 minutes for direct repair.

#### Variation across configurations.

Figure 3(a) shows higher resolution under both gates in each configuration. The official workflow resolved more assignments than the local workflow for Qwen (42 vs. 29) and Codex (65 vs. 56). For DeepSeek the ordering reversed (32 vs. 37), despite higher recorded precision under the official gate (100.0% vs. 94.6%). Excluding the shortest issue left 97, 121, and 135 passes in direct, local, and official repair over 207 assignments each. The exploratory GEE estimates for resolution also favored both gates after adjustment for configuration. The log odds coefficients were 0.480.48 (p=0.026p=0.026) locally and 0.860.86 (p<0.001p<0.001) officially.

#### Where the time went.

Median elapsed time rose from 4.9 minutes for direct repair to 28.7 minutes locally and 19.8 minutes officially (Figure 3(b)). Each gate used a median of four agent calls compared with one for direct repair. Local and official gates requested revisions on 114 and 104 runs, respectively. The campaigns ran sequentially and some requests retrieved cached results. The observed time difference between gates therefore cannot establish which evaluator is faster.

Ans. to RQ2: Both gates improved resolution and precision at roughly four to six times the median run time. Supported delivery rose by 8.3​pp8.3pp locally and 18.1​pp18.1pp officially. Only the official interval excluded zero. These workflow comparisons include extra calls and benchmark feedback.

#### 5.3. RQ3. Which false claims do the verifier and the agent each prevent?

Motivation.
A rejection can trigger another edit or prevent a claim on the current patch. To isolate the second effect, we replay the final decision on all 432 gated submissions. Each comparison keeps the selected patch, prior feedback, and later suite label fixed. Equation (1) reproduces all 432 recorded decisions.

Results.
The final veto alone prevented 87 false claims locally and 77 officially. Requiring the agent’s approval beyond the verifier’s blocked two passing patches and prevented no false claims.

Table 3. RQ3. Reporting policies replayed on the same final patches.

| Delivered claims |
| Rates (%) |
| Backend |
| Policy |
| Total |
| Supported |
| False |
| Coverage |
| Precision |
| Delivery |
| Signal AA |
| 214214 |
| 122122 |
| 9292 |
| 99.199.1 |
| 57.057.0 |
| 56.556.5 |
| Visible A​VAV |
| 2626 |
| 44 |
| 2222 |
| 12.012.0 |
| 15.415.4 |
| 1.91.9 |
| Verifier GG |
| 120120 |
| 115115 |
| 55 |
| 55.655.6 |
| 95.8 |
| 53.253.2 |
| Local |
| ECAH A​GAG |
| 120120 |
| 115115 |
| 55 |
| 55.655.6 |
| 95.8 |
| 53.253.2 |
| Signal AA |
| 214214 |
| 137137 |
| 7777 |
| 99.199.1 |
| 64.064.0 |
| 63.463.4 |
| Visible A​VAV |
| 2828 |
| 88 |
| 2020 |
| 13.013.0 |
| 28.628.6 |
| 3.73.7 |
| Verifier GG |
| 138138 |
| 138138 |
| 00 |
| 63.963.9 |
| 100.0 |
| 63.963.9 |
| Official |
| ECAH A​GAG |
| 136136 |
| 136136 |
| 00 |
| 63.063.0 |
| 100.0 |
| 63.063.0 |
Note. Each backend supplies 216 patches, including empty submissions. Delivery is supported claims per assignment. Bold marks the highest recorded precision within each backend. Five official A​GAG claims lack matching executions. All rows retain the original protected feedback during repair.

#### How much of the workflow difference came from the veto?

Locally, reporting the implementation signal alone would have yielded 92 false claims on the selected patches. Applying the verifier reduced that count to five, at a cost of seven supported claims (Table 3). Of the 107 fewer false claims relative to direct repair, 87 disappear at the final decision and 20 were already absent before it. On the official workflow’s patches, the verifier removed all 77 remaining false claims at a cost of one supported claim. The other 35 of the 112 fewer false claims preceded the veto. Replay cannot attribute these earlier differences to feedback, extra calls, or the resulting edits individually.

#### Would withholding as many claims at random suffice?

At the same number of claims per issue and configuration, the local gate kept 115 passes against 103.0 expected (excess +12.0+12.0), and the official gate kept 136 against 120.7 (excess +15.3+15.3). Both reached the maximum attainable at those counts (115 and 136, respectively). In particular, swapping attempts could not eliminate any of the five remaining local false claims. Excluding empty submissions still leaves excesses of 6.7 and 13.2 supported claims.

#### Would visible tests suffice?

Replacing the protected gate with the visible rule retained 26 local and 28 official claims, of which only four and eight were supported. Its filters depend on path names, command extraction, and a generic test environment. These results concern one implementation applied to candidates already exposed to protected feedback.

#### When can the agent change the decision?

The implementation signal was positive on 428 runs. On all of them, the verifier alone and the joint rule necessarily agree. Of the four remaining responses, three were unparsed and one explicitly negative. Only two affected delivery, both unparsed DeepSeek responses on passing official patches. Among 190 selected revisions, 163 changed the submitted diff. We therefore replayed the rule using the last standalone marker for the selected patch. This reduced supported local claims from 115 to 111 without removing another false claim. Three of these losses involved an echoed instruction before a negative answer and one involved a missing revision marker. Official counts were unchanged.

Ans. to RQ3: The final veto explains 87 of the 107 fewer false claims locally and 77 of the 112 fewer officially. The agent prevented no additional false claim. Its only two vetoes arose from unparsed responses, both on patches that passed.

#### 5.4. RQ4. Can a separate test screen claims and detect regressions after revision?

Motivation.
Both gates observed benchmark feedback. Can an unseen test—one hidden from both agent and gate—detect unreliable claims? For each of 14 issues, we deploy its check in two ways: as a screen for existing claims (Figure 1b) and as a differential oracle across revision versions to isolate behavioral changes (Figure 1c).

Results.
Screening removed 95 of 271 false claims and retained all 209 supported claims on 504 direct attempts. Testing both versions of 75 selected revisions exposed six gains and six regressions. Counting only revisions accompanied by a success claim would hide five of those regressions.

Table 4. RQ4. Screening direct submissions with a separate issue-specific check.

| Positive claims |
| Rates (%) |
| Cohort |
| Rule |
| Total |
| Supported |
| False |
| Coverage |
| Precision |
| Delivery |
| AA |
| 124124 |
| 7373 |
| 5151 |
| 98.498.4 |
| 58.958.9 |
| 57.957.9 |
| Main (126) |
| A​HAH |
| 110110 |
| 7373 |
| 3737 |
| 87.387.3 |
| 66.4 |
| 57.957.9 |
| AA |
| 356356 |
| 136136 |
| 220220 |
| 94.294.2 |
| 38.238.2 |
| 36.036.0 |
| Extension (378) |
| A​HAH |
| 275275 |
| 136136 |
| 139139 |
| 72.872.8 |
| 49.5 |
| 36.036.0 |
| AA |
| 480480 |
| 209209 |
| 271271 |
| 95.295.2 |
| 43.543.5 |
| 41.541.5 |
| Pooled (504) |
| A​HAH |
| 385385 |
| 209209 |
| 176176 |
| 76.476.4 |
| 54.3 |
| 41.541.5 |
Note. Both rows in a pair use the same patches and archived suite labels YY. AA is the original signal. A​HAH additionally requires the new check. Delivery counts supported claims per assignment. Bold marks higher precision within each pair. No revision or additional agent call was made.

#### Replaying the motivating example.

The direct patch in Figure 1(a) cleared a shared list in place. Our check detected the missing setup message and would have withheld the claim. Across the twelve configurations on pytest-10051, the same check rejected all 28 false claims and retained all seven supported ones. The remaining attempt had no positive claim. On pylint-6386, by contrast, the check rejected none of 22 false claims (Figure 4).

Horizontal bars show supported claims retained, false claims retained, and false claims withheld. The check removes 28 false claims on pytest 10051 and 27 on seaborn 3187, but none on pylint 6386.

Figure 4. RQ4. Fate of the original positive claims on each issue. Each row covers 36 direct attempts. Unfilled space to the right of each bar counts attempts without a positive claim. The checks vary in how many unsupported claims they filter.Horizontal bars show supported claims retained, false claims retained, and false claims withheld. The check removes 28 false claims on pytest 10051 and 27 on seaborn 3187, but none on pylint 6386.

#### How much did the check add?

Across the 14 issues, screening raised precision from 43.5% to 54.3% (gain 10.74​pp10.74pp, 95% interval [+3.97,+21.45]​pp[+3.97,+21.45]pp). Coverage fell by 18.85​pp18.85pp ([−33.13,−7.74]​pp[-33.13,-7.74]pp) and supported delivery stayed at 41.5% (Table 4). Selecting the same 385 claims uniformly within blocks would retain 197.8 passes in expectation, yielding an observed excess of +11.2+11.2 that came entirely from the nine additional configurations. Screening removed 14 false claims in the main configurations, but no block there allowed a choice among different outcomes.

#### Dependence on the motivating example.

Removing pytest-10051 leaves 468 attempts. Screening still withholds 67 false claims and retains all 202 supported claims, raising precision from 45.4% to 53.4%. Two issues account for 55 of the 95 removals. Excluding pytest-10051 and seaborn-3187 still raises precision from 47.8% to 53.0% and leaves 8.2 more passes than expected. Excluding instead the two checks sensitive to representation, on seaborn-3187 and requests-2931, raises precision from 48.7% to 58.2%. Reporting the check alone would add 19 claims from unparsed responses, seven supported and twelve false.

#### Why did 176 false claims survive?

The first suite reports flagged only regression tests in 82 cases, only tests targeting the defect in 80, and both kinds in 14. These flags can include missing results. A focused check can miss either kind of failure. For example, all five false claims from the local gate on pytest-6197 passed our collection check, yet the suite flagged a regression in test_pkgfile. Conversely, one suite-accepted Requests patch failed our exact byte comparison.

#### What do the gates pass on the separate check?

Holding the delivered claims fixed, we now use the new tests as the outcome. Of 90 local claims, 89 passed the behavioral check and 84 passed both evaluations. All 99 official claims in this subset passed the check, including three without matching suite executions. The separate check provides evidence about one behavior but cannot fill a gap in the execution record.

Table 5. RQ4. Behavioral outcomes before and after a selected revision.

| Revision |
| Stable outcome |
| Changed outcome |
| Group |
| Selected |
| New diff |
| Fail twice |
| Pass twice |
| Gain |
| Loss |
| 𝚫𝑯{\_{H} } (pp) |
| Local gate |
| 3838 |
| 3333 |
| 22 |
| 2828 |
| 4 |
| 4 |
| 0.00.0 |
| Official gate |
| 3737 |
| 3434 |
| 44 |
| 2929 |
| 2 |
| 2 |
| 0.00.0 |
| With claim |
| 2929 |
| 2929 |
| 00 |
| 2323 |
| 5 |
| 1 |
| +13.8+13.8 |
| No claim |
| 4646 |
| 3838 |
| 66 |
| 3434 |
| 1 |
| 5 |
| −8.7-8.7 |
| Total |
| 7575 |
| 6767 |
| 66 |
| 5757 |
| 6 |
| 6 |
| 0.00.0 |
Note. The first two rows split the same 75 revisions by gate and the next two by delivered claim. New diff counts text changes. The same behavioral check scores both versions. ΔH\_{H} is gains minus losses as a percentage of all selected revisions in the row, including unchanged diffs.

#### What did the revisions change?

In DeepSeek’s third local run on pytest-10051, the initial diff was identical to its third direct submission. After rejection, the revision copied each phase’s records before the next reset. The setup message survived, and the revised patch passed the suite. This example accounts for one of five behavioral gains on that issue. Across the other 70 selected revisions, just one gained a pass and six lost one (Table 5).
Restricting evaluation to the 29 endorsed revisions gives five gains and one loss, an apparent improvement of 13.8​pp13.8pp. The 46 revisions without a claim contain one gain and five losses. Across all 75 revisions the net change is zero. Because claim status is determined after revision, this split measures what an evaluation of endorsed patches would omit. It cannot establish the effect of feedback alone.

#### Comparison with blind review.

In the earlier pilot, targeted repair and blind review each resolved 16 of 36 paired assignments, with one and 20 false claims, respectively. Restricting the comparison to 17 pairs with equal call counts gave five and seven passes. Only 11 pairs also aligned the call sequence. Blind review resolved three and targeted repair resolved one. The small matched samples do not hold the initial patch fixed.

Ans. to RQ4: The separate checks screened out 35.1% of false claims without losing an observed supported claim. Five of the six gains occurred on pytest-10051. Evaluating only endorsed revisions would miss five of the six regressions and turn a zero net change into an apparent gain.

#### 5.5. RQ5. Do the findings survive patch matching and removal of retries?

Motivation.
A report on the initial edit in Figure 1(c) would give the wrong verdict for the revision. DeepSeek’s local run has a matching report, but a separate Codex run on the same issue illustrates the risk. Its official claim has a passing label backed only by an execution of a different patch. We ask whether the workflow gains in RQ2 and the selection advantage in RQ3 survive when each verdict must match the submitted diff and when positive claims get no extra requests.

Results.
Re-evaluation changed 44 of 622 nonempty labels relative to the early audit. Matching execution evidence confirmed 131 of 136 official claims. With the first request, 128 were confirmed. That still exceeds the 97 confirmed direct claims even if every unverified official claim is false.

Table 6. RQ5. Changes in resolution and support for claims under stricter evidence rules.

| Resolved runs |
| Audit to re-eval. |
| Net change in passes |
| Workflow |
| Batch |
| Audit |
| Re-eval. |
| Lost |
| Gained |
| Audit −- batch |
| Re-eval. −- audit |
| Direct repair |
| 105105 |
| 105105 |
| 9999 |
| 1010 |
| 44 |
| 0 |
| -6 |
| Local gate |
| 127127 |
| 133133 |
| 122122 |
| 1212 |
| 11 |
| +6 |
| -11 |
| Official gate |
| 135135 |
| 154154 |
| 139139 |
| 1616 |
| 11 |
| +19 |
| -15 |
| Total |
| 367367 |
| 392392 |
| 360360 |
| 3838 |
| 66 |
| +25 |
| -32 |
| Confirmed claims |
| Official gate |
| Evidence |
| Unknown |
| Direct |
| Local |
| Official |
| Gain (pp) |
| Excess EE |
| All matching |
| 88 |
| 9797 |
| 115115 |
| 131131 |
| [15.7,18.1][15.7,18.1] |
| [15.3,16.0][15.3,16.0] |
| First request |
| 1111 |
| 9797 |
| 115115 |
| 128128 |
| [14.4,18.1][14.4,18.1] |
| [15.0,16.0][15.0,16.0] |
Note. Each workflow has 216 assignments. Green and red mark increases and decreases in resolution. Unknown counts all nonempty main submissions without a qualifying verdict. Gain compares official and direct supported delivery. Excess counts supported claims above uniform selection. Ranges vary all unknown outcomes with decisions fixed.

#### How much did reused reports matter?

The batch wrapper allowed repetitions and gated variants to share report paths. Only 183 of 622 retained batch reports contained the delivered diff. A mismatch signals missing evidence, even when both patches would received the same verdict. The early audit retried unresolved positive claims and added 25 passes. All 25 had an apparent failure followed by two passes. In each case batch report described a different patch, and retries could retrieve the same execution. These sequences cannot establish test flakiness.
Re-evaluation reversed 38 passes and added six relative to the early audit (Table 6). The official workflow lost 15 passes net (dropping from 154 to 139) and direct repair lost six (dropping from 105 to 99). As a result, the official resolution advantage over direct repair narrowed from 22.7​pp22.7pp to 18.5​pp18.5pp.

#### Which claims can we confirm?

Of 2,341 execution records, 2,333 contained the submitted diff. Six official assignments had only a different patch on file. Five carried claims. Two further mismatches were initial failures followed by matching passes. Separately, two unclaimed submissions had infrastructure fallbacks with no execution. Thus 614 of 622 nonempty assignments had matching Boolean evidence. All 633 nonempty extension submissions also had matching records. Recomputing majorities from matching reports left every assessable label unchanged. Three requests had a report on disk but no summary verdict. For the first-request analysis we keep those summary entries missing.

#### How far could the workflow estimates move?

The audit confirmed all 97 direct and 115 local supported claims. Among 136 official claims, 131 have a matching pass and five remain unknown. Varying those five outcomes puts official supported delivery between 60.6% and 63.0%, a gain of 15.7 to 18.1 percentage points over direct repair. These bounds describe missing labels on the observed issues. The intervals in RQ2 instead describe variation across resampled issues.

#### Does selective retrying explain the advantage?

Keeping only the first request leaves 611 nonempty main assignments with matching verdicts. Two initial mismatches and one missing summary leave three more official claims unknown. The lower bound on the official gain in supported delivery falls from 15.7​pp15.7pp to 14.4​pp14.4pp. Under every assignment of the missing outcomes, the local gate still selects 12.0 more supported claims than expected at equal coverage. The official excess ranges from 15.0 to 16.0, compared with 15.3 to 16.0 using all matching requests. Among 864 direct attempts, one first verdict was missing. Assigning it a pass would increase both the observed count and the expectation by one, leaving the RQ1 excess at two.

#### Could missing evidence change who prevented the errors?

Allowing each unverified submission to pass or fail puts the local veto at 86–87 false claims prevented and 7–8 supported claims lost. The corresponding official counts are 76–78 and 0–2. Both patches blocked only by the agent have matching passes on the first request. Thus the contrast in RQ3 survives even when we give the unverified outcomes their least favorable values.

#### What remains unverified?

Matching a diff identifies the code under evaluation. It does not establish that the candidate left the tests intact. The path filter flagged 73 local and 79 official submissions, including 59 and 66 that touched existing test-like paths. Such a match can reflect a reproduction script. The separate checks in RQ4 run outside the submitted test directories.

Ans. to RQ5: Five official claims remain unverified, rising to eight with first requests alone. Even with all eight treated as failures, the official workflow delivered 31 more supported claims than direct repair. Both gates still selected more passes than expected at equal coverage.

### 6. Discussion

#### 6.1. When is a success claim worth releasing?

On the direct attempts, no rearrangement at the observed claim counts could have brought precision above 33.0%. Almost every parsed response is positive. A developer can learn that the agent completed its procedure without learning much about whether the suite will accept the patch. The distinction is especially important for a controller that parses a rigid marker and silently treats a missing marker as a negative. The two disagreements between the protected verifier and the deployed policy both came from missing signals. An interface should expose an unparsed response separately from an agent’s explicit decision to withhold assurance.

Our checks on direct repairs show what can be gained without changing the generated code. A check that rejects a proposed success can prevent the agent from endorsing a known counterexample. Passing the same check provides much narrower evidence. Of 385 retained direct claims, 176 still failed the suite. A service could report the tested behavior and its result, link to the exact revision, and state which regressions remain unchecked. The data do not establish that users would close fewer issues prematurely. That question requires observing how developers act on these reports.

#### 6.2. Why reporting gains can coexist with unstable repair gains

The workflow comparison and the replay answer different questions. Relative to direct repair, the official workflow supplied 39 additional supported deliveries in 216 runs. Once its candidates are fixed, requiring the implementation signal loses two supported claims relative to the verifier alone. These observations are compatible. A workflow may produce better candidates because of more time, feedback or a second edit even when one input to the reporting rule adds little.

The before-and-after comparison makes the distinction concrete. Changing a patch in response to the suite can recover a property on one issue and lose a property on another. A controller that preserves the initial candidate can rerun previously passing checks on both versions before selecting the revision. The observed regressions motivate this design. We have not evaluated such a selection policy. A controlled comparison would branch from the same initial checkout and allocate the same time and calls to a blind revision and a feedback-guided revision. A second factor could vary whether the agent sees the persisted evidence, separating the content of the records from the opportunity to edit again.

#### 6.3. Which evidence should travel with the patch?

For each decision a service should retain the issue and base revision, submitted diff digest, suite and environment identifiers, and an ordered record of requests and actual executions. On resumption, a changed digest requires new evidence. A cache hit should retain the identifier of the execution it reuses. A verifier can then explain which property was tested on which version, and a reader can distinguish missing evidence from a negative result. Our recovery of the extension’s execution-level digests illustrates why it is useful to retain the underlying files as well as the aggregate scores.

#### 6.4. Threats to validity

#### What the outcomes measure.

A suite pass establishes acceptance by a particular suite. Incomplete tests can conceal errors (Qi et al., 2015; Smith et al., 2015; Yu et al., 2025; Wang et al., 2026b; Yu et al., 2026). A behavioral pass establishes an even narrower observation. Our newly written checks exercise package code under local dependencies and can reject alternative output conventions. Changes outside the package and installation behavior can affect the full benchmark. A byte-identical diff also says nothing about environment identity. The two evaluations therefore provide complementary evidence, and neither defines semantic correctness.

#### Measurement and selection.

Prompt wording, client output formats, and parser fallbacks affect the recorded claims. The alternative marker extraction changes both the source of a message and the handling of missing output. The binary signal cannot measure the accuracy of every sentence in a report or an agent’s intent. The behavioral checks were developed retrospectively, after we had studied the original aggregate outcomes and some patches. Control validation, unchanged check code across configurations, and sensitivity analyses reduce specific risks but cannot eliminate design bias. Their development effort is absent from the original timing records.

#### Attribution.

Both protected evaluators use benchmark tests. All 24 local evaluation scripts contain the task test patch. A rejection provides information about that suite even without assertion traces. Campaign order, additional agent calls, and different run times confound the workflow comparison. The archived pilot pairs do not hold the initial candidate fixed. Matching on realized calls can itself select more difficult cases. Selective retries also make scoring depend on the original decision. The first-request analysis tests sensitivity to this asymmetry without establishing stability under independent executions.

#### Scope and uncertainty.

The sample covers 24 issues in five Python repositories, with 18 from pytest and Pylint. The behavioral study covers a purposive subset of 14. Repetitions and additional configurations improve the within-issue comparisons but do not expand the issue population. Training exposure and backend changes cannot be ruled out. Intervals based on 14 or 24 issue clusters may be unstable. A zero observed loss on the direct screening cohort gives no guarantee of zero loss on new issues. Uniform selection is a transparent reference for coverage, and a stronger policy using repository-specific evidence could outperform it.

### 7. Conclusion

Across 864 direct attempts, the recorded signal selected 263 passing patches. At the same claim counts per issue and configuration, uniform selection gives 261 in expectation and perfect selection could retain only 269. Reducing the frequency of unsupported claims therefore requires discretion to withhold a report even when no better attempt is available. A focused behavioral check applied to 504 direct submissions withheld 95 unsupported claims without losing an observed supported claim. Another 176 unsupported claims remained. Protected verification was much more selective against a suite it could access, and the original implementation signal changed only two of its 432 decisions. On a separate behavioral measure, 75 selected revisions produced six gains and six losses. These results support reporting the scope of a check alongside a claim, evaluating revisions on both sides of the edit, and confirming that each recorded result belongs to the patch delivered.

### 8. Data Availability

Our anonymized replication package contains de-identified records of 1,296 repair attempts across SWE-bench Verified issues, together with issue identifiers, base commits, prompt templates, and pilot data.
It includes stage-level records and SHA-256 digests that let readers verify which of the 2,341 execution records match the submitted patches.
We also provide the 14 issue-specific behavioral checks and their outcomes for each distinct patch tested.
Readers can reproduce all six tables offline using only the Python standard library.
The package includes scripts to extract the records, replay reporting policies, run sensitivity analyses, and compute confidence intervals.
To protect anonymity, we omit raw agent conversations and local checkout histories.
Rerunning the behavioral checks requires the original patches and repository snapshots.
The released records cannot recreate the agents’ original responses.
All code and data associated with this study are publicly available at https://anonymous.4open.science/r/ECAH-62D5/.
