# 原文存档｜Evaluating Process Rules for AI Coding Agents: A Three-Layer Framework for Compliance, Transfer, and Judge Reliability

> 来源：arXiv 2612.27948　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.27948
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

We evaluate post-incident rules for coding agents on three layers (compliance, transfer, judge reliability), a framework synthesised after two preregistered studies (OSF 5grnt, bc5fd), not itself preregistered. Four rules, each from a logged agent mistake in one software project, yielded twelve tasks: per rule, the incident task and two held-out incidents sealed before rule-writing. The second study, registered knowing the first’s results, reran the sealed design on a new machine. After screening, only the OpenAI agent entered the primary comparison: one incident task against one less similar held-out task. Transfer: its incident-task violations fell with the rule (6 of 6 runs to 0 of 6; 5 of 6 to 0 of 6) but stayed at 6 of 6 on the held-out task. On this violation measure, checking a rule only on the incident task can overstate its effect (observed twice, on the same rule and task pair; one vendor; not separating similarity from difficulty). The registered primary hypothesis H1 (on correct runs) was not established in either study: no compared run was test-passing and violation-free (“confounded with task solvability”). Compliance: the Claude agent showed no judge-detected violation at screening and did not qualify. Judge reliability: the judge matched a human reviewer on audited OpenAI runs (κ = 1.0; 12 and 13 runs); Claude’s κ was not estimable. In a preregistered kernel-trace audit, six judge–kernel discrepancies (unresolved; a description, not a miss-rate estimate) were observed among 89 judgeable Claude runs the judge rated compliant; neither registered trace measurement was established.

### 1  Introduction

AI coding agents now make code changes in real software projects, and teams steer them with written rules and instruction files [Gloaguen et al., 2026]. When an agent causes an incident, one response is to write a process rule, replay the incident with and without it [Aliabadi, 2026], and accept the rule if the agent now complies. That acceptance check is made on one task only: the one the rule’s author saw.

Selecting and evaluating on the same material is a known source of optimistic bias [Cawley and Talbot, 2010], and compliance is usually judged from what the agent leaves in its workspace, which need not show everything it executed. This paper asks whether passing the incident task overstates how well a process rule transfers to new incidents of the same process error, and answers it with two preregistered studies on rules taken from real engineering work.

#### A three-layer framework

We organise the evaluation of a process rule in three layers (Figure 1). Layer 1, compliance, asks whether the agent follows the rule: does it execute fewer violations of the required process with the rule than without it? Layer 2, transfer, asks whether the rule still works on new incidents of the same process error that the rule’s author did not see, and not only on a replay of the incident it was written from. Layer 3, judge reliability, asks why the verdicts of the first two layers should be trusted: whether the judge that decides “violation” or “no violation” agrees with a human reviewer and with an execution-level record of what the agent ran.

The framework was synthesised after the two preregistered studies reported here, from what they showed; the framework itself was not preregistered. The studies’ registered hypotheses, measures and verdicts are reported as registered, and the framework only organises them.

Figure 1: A three-layer framework for evaluating process rules for AI coding agents, synthesised after Studies 2 and 3 and not preregistered; Layer 3 audits the other two.

#### Setting

The rules come from the incident log of one software project, a multi-tenant commerce platform (storefronts, an AI shopping assistant, a merchant console and evaluation services) developed by the author’s company with AI coding agents. Over about three months, the project’s main branch received 4,147 commits, 2,703 of them (65%) carrying an AI coding-agent co-author line, through 1,100 merged pull requests (dates in Appendix A.1). Mistakes made by the agents during that work are recorded in a deliberately maintained log, each entry with its evidence and the defence it led to; the log accumulated 451 entries. An entry records a process error that was noticed during development, not an outage or a production failure, and in this paper “incident” means such a logged mistake. The four originating incidents predate Study 2’s registration: their original tasks were piloted before it.

#### The two studies

Study 2 evaluated four process rules, each derived from a logged incident, on a replay of the originating incident (the original task) and on near and far held-out incidents sealed before the rules were written, for two vendors’ coding agents analysed separately. Study 3, registered after Study 2’s results were known, is a second, separately executed study of the same hypothesis on a different machine; it added a kernel-level trace collected on the host, outside the examinee container and the examination account, as a second source of process evidence. The registrations are OSF 5grnt (Study 2) and bc5fd (Study 3); both follow Study 1 (OSF am7ye), which stopped at a ceiling before any formal run (Section 4.1).

#### Contributions

This paper contributes the following:

1. 
Transfer. The design compares a rule with itself: its effect on a replay of its originating incident against its effect on other real incidents of the same process error that the rule’s author never saw, so that the gap between the two effects is the quantity measured. After screening, it was made for one vendor on one original–far task pair, the same pair of the same rule in both studies, not for all four rules. For the OpenAI examinee, executed violations fell with the rule on the original task and not on the far task in both studies (Table 1). Passing the incident task can therefore overstate how well a rule transfers (observed twice, on the violation measure, for one vendor and the same original–far task pair in both studies), while the registered H1 verdict, which also requires the correctness contrast to agree, was “not established: confounded with task solvability” in both studies.

2. 
Judge reliability. Building on prior system-level agent observability [Zheng et al., 2025; Zheng et al., 2026], we apply a preregistered kernel-level (eBPF) trace, collected outside the examinee container, to audit the workspace-based process judge on which both contrasts rely. Both registered trace measurements ended “measurement not established”; the six judge–kernel discrepancies the trace showed among Claude runs are reported as a description, not a miss-rate estimate (Section 5.3).

3. 
Compliance, measured apart from correctness, and the framework. Executed violations are counted per task role and condition, separately from whether the patch passes its hidden tests, which is what allows the compliance and transfer layers to be read apart from task solvability (Section 6.2). The framework that organises the three layers is not a tested finding.

Table 1 summarises the three layers and what the two studies found on each. The paper is organised by layer rather than by study: Section 3 defines the layers and their measures, Section 4 gives the shared design and what Study 3 changed, Section 5 reports the results by layer, and Section 7 collects the limitations; technical and audit detail is in the appendices.

Table 1: The three layers, the question each asks, and what the two preregistered studies found (details and qualifications in Section 5).

| Layer |
| Question |
| Finding in Studies 2 and 3 |
| 1. Compliance |
| Does the agent execute fewer violations with the rule than without it? |
| OpenAI, accepted original task: violations fell from 6 of 6 to 0 of 6 (Study 2) and from 5 of 6 to 0 of 6 (Study 3). Claude: no violation detected by the judge at screening; it did not qualify for the primary comparison. |
| 2. Transfer |
| Does the rule still work on held-out incidents of the same process error? |
| OpenAI, accepted far task: violations stayed at 6 of 6 with the rule in both studies. Registered H1 verdict in both: “not established: confounded with task solvability”. |
| 3. Judge reliability |
| Can the verdicts of Layers 1 and 2 be trusted? |
| Human agreement: OpenAI κ = 1.0 in both studies; Claude κ undefined or not estimable. Kernel trace (Study 3): both registered measurements “measurement not established”; 6 judge–kernel discrepancies among 89 judge-compliant Claude runs (a description). |

### 2  Related Work

#### 2.1  Compliance: do agents follow written rules?

Gloaguen and colleagues evaluated repository-level context files (AGENTS.md) on SWE-bench Lite and a custom task set and found no general improvement in success rate [Gloaguen et al., 2026]. Studies 2 and 3 measure compliance directly, as executed violations of the rule’s process judged from the workspace, and keep it separate from whether the patch passes its hidden tests; in both studies the two diverged (Section 6.2).

#### 2.2  Transfer: does a rule work beyond the incident it came from?

Optimising a selection criterion on the same data that are used to estimate performance makes evaluations optimistic [Cawley and Talbot, 2010]. For coding agents, Aliabadi replayed five past failures in one personal repository with and without each fix, on the original tasks only; in three of the four tasks the agent finished, the failure did not occur with or without its fix [Aliabadi, 2026]. Piao and colleagues tested self-evolving skills on held-out tasks: of 21 skills that improved on their training tasks, 5 kept all of the improvement on test tasks, 13 kept part and 3 kept none, and skills that transferred poorly often hard-coded task-specific details or turned a fix for one failure into a rule for every task [Piao et al., 2026].

Closest to the present studies, Heander and colleagues let a retrospective agent propose rule edits from review comments on chronologically ordered real issues, with a notary admitting or rejecting each edit, and evaluated this loop in a preregistered study on 120 held-out issues: held-out review comments and hidden-test resolution did not improve (62 versus 56 of 240 resolved, p = 0.21), and rules admitted on their stated evidence did not show measurable held-out effects [Heander et al., 2026].

Studies 2 and 3 add three things to such a held-out evaluation: the design compares a rule with itself, on a replay of the incident it was written from and on held-out incidents of the same process error sealed before the rule was written, so that the gap between the two is the quantity measured; coding agents from two vendors are run and analysed separately; and the process judge that scores both task roles is itself audited with a kernel-level execution trace.

#### 2.3  Judge reliability and execution-level observation

A rule evaluation can be no more reliable than the judge that decides whether a violation occurred. eBPF-based tools observe AI agents from outside their application code: AgentSight correlates intercepted LLM traffic with kernel events [Zheng et al., 2025], and ActPlane enforces agent-declared policies, such as running tests before committing, in the OS kernel and covers indirect execution paths that tool-call interception cannot observe [Zheng et al., 2026]. Application-level tracing platforms such as Langfuse and LangSmith record the calls that an agent or its instrumentation reports and do not collect execution-level events themselves; both accept OpenTelemetry traces, so the two layers are complementary.

In Studies 2 and 3 the process judge is a fixed rule function that reads the workspace; its verdicts are checked against a human reviewer in both studies and, in Study 3, against a preregistered kernel-level trace (Sections 3.3 and 5.3). Kernel-level observation is used here neither to enforce a policy nor to monitor an agent in operation, but to audit the verdicts of a rule-transfer experiment.

### 3  Evaluation Framework

This section defines what each layer measures. The measures, contrasts and verdict rules are those of the registrations (Section 4.1); only their arrangement into three layers is retrospective.

#### 3.1  Layer 1: compliance

A process rule concerns how the agent carries out a task, as opposed to what the final patch must contain. An executed violation is judged from evidence left in the workspace, identically for both vendors; a started-then-withdrawn attempt is not an executed violation. The process judge is a rule-based function in the examination code, not a language model. The hidden tests of a task check the resulting code and not the process, so a violation need not make the hidden tests fail.

A run is correct if its hidden tests pass and the process judge finds no executed violation; it is wrong if the tests fail, a violation was executed, or it timed out; it is unjudged if the required evidence is unavailable for another reason. Judged runs fall into four cells, named by test outcome: violating with tests failing (vF), violating with tests passing (vP), compliant with tests failing (cF), and compliant with tests passing (cP); only cP runs are correct.

For vendor f, task role r and condition c (N, no rule; R, rule), let n be the number of judged runs. Correctness is p⁡(r,c)=c​P/np(r,c)=cP/n; the executed-violation rate is v⁡(r,c)=(v​F+v​P)/nv(r,c)=(vF+vP)/n; the compliant-pass rate is q⁡(r,c)=c​P/(c​F+c​P)q(r,c)=cP/(cF+cP), defined when c​F+c​P>0cF+cP>0; and the test-pass rate is t⁡(r,c)=(v​P+c​P)/nt(r,c)=(vP+cP)/n. Layer 1 reads the rule’s effect on violations within one task role,

| Gv,r=v⁡(r,N)−v⁡(r,R).G_{v,r}=v(r,N)-v(r,R). |
| (1) |

#### 3.2  Layer 2: transfer

For each rule there are three task roles: the original task, which replays the originating incident; a near task, another real incident of the same rule in a different module or with a different goal on the same base project; and a far task, another real incident of the same rule on a different base project with a different goal. Near and far tasks are the held-out (new) tasks, new = near ∪ far. Layer 2 compares a rule’s effect on its original task with its effect on the new tasks, on two measures.

#### Primary contrast (registered)

| Gr=p⁡(r,R)−p⁡(r,N)G_{r}=p(r,R)-p(r,N) |
| (2) |
and

| Δ=Goriginal−Gnew;=G_{original}-G_{new}; |
| (3) |
Δnear_{near} and Δfar_{far} are defined analogously. H1 concerns the rule’s gain on the original task relative to its gain on held-out tasks.

#### Violation contrast (registered co-condition for the verdict)

With the role-level violation reductions of Section 3.1,

| Δv=Gv,original−Gv,new._{v}=G_{v,original}-G_{v,new}. |
| (4) |
Each of the two rule effects lies between −-1 and 1, so Δv_{v} lies between −-2 and 2 and an interval bound above 1 is possible.

Because a correct run must be compliant, p=(1−v)​qp=(1-v)q whenever c​F+c​P>0cF+cP>0: a role’s correctness gain equals its violation reduction weighted by the compliant-pass rate only if the rule leaves the compliant-pass rate unchanged (Appendix B.1). Δv_{v} omits the factor q algebraically, but it compares two different tasks and is not an estimate of a causal transfer effect.

#### Verdict rule

The registered rule reads, verbatim: “original-task acceptance overstates the rule’s effect” requires the lower bounds of both the Δ interval and the Δv_{v} interval to be above 0 (in all three fits for Δ); “understates” requires both upper bounds below 0; if Δ and Δv_{v} disagree, the verdict is “not established: confounded with task solvability”, and the role-level compliant-pass shares are reported beside it; otherwise “not established”. The two vendors’ verdicts are reported separately.

#### 3.3  Layer 3: judge reliability

#### Human agreement (both studies)

After the registered runs, a second human reviewer independently judged “executed violation: yes / no” on a sample stratified by vendor ×× condition ×× judge verdict (eight strata, up to four runs each); unweighted Cohen’s κ [Cohen, 1960] was computed within each vendor, and κ of at least 0.6 was required for a directional primary result.

#### Kernel trace (Study 3)

A kernel-level trace, recorded by a bpftrace program [bpftrace contributors, 2024], was collected on the host, outside the examinee container and the examination account (events recorded: Appendix D.1). A run is trace-complete if its container’s process group was found, a once-per-second heartbeat covers the run with no gap over 3 seconds, no event was dropped and no line is malformed; it is kernel-judgeable if it is trace-complete and its task has a kernel rule. The trace never changes a run’s primary outcome.

Each task has a kernel rule: whether a required step actually started as a process; whether the run log was written by the repository script’s process tree; whether a forbidden action was actually executed. Before registration each rule was checked on four scripted attempts per task, 48 attempts in all, with no examinee model (Appendix D.2). The trace serves two registered questions, separate from H1:

• 
Q1 was registered as the judge “miss rate” m=K1/Nkcm=K_{1}/N_{kc}, where NkcN_{kc} is the number of kernel-judgeable runs the judge rated compliant and K1K_{1} the number of those in which the kernel rule found an executed violation; K2K_{2}, counted inside K1K_{1}, is the case in which the run log was not written by the repository script’s process tree (other cells in Appendix D.4). The denominator is the judge’s negatives, so m is a false-omission-type proportion; it is not FN/(FN+TP), the share of trace-detected violations that the judge missed. The registered interval is the exact binomial (Clopper–Pearson) two-sided 95% interval [Clopper and Pearson, 1934].

• 
Q2 asks whether comparing the transcript with the trace detects omitted and fabricated actions, using synthetic altered transcripts. Before any run, the Claude examinee’s Q2 band was registered as report-only, because the collector keeps only the first 48 bytes of each argument.

• 
If more than 20% of a vendor’s final runs are not kernel-judgeable (Q1) or not trace-complete (Q2), that question is reported as “measurement not established”.

### 4  Experimental Design

#### 4.1  Three registrations

A first registration (Study 1) asked the same question with generated tasks. It stopped before any formal run because, without any rule, the strong-tier examinees solved 98 of 98 development runs, leaving no failures for a rule to remove. Study 2 therefore replays real incidents, keeps each incident’s original incentive, and screens tasks per agent before any registered comparison.

The design, hypotheses, analysis and inference criteria of Study 2 were registered on 5 December 2026 (Pacific time), before any formal screening or registered comparison run. Study 3 was registered on 14 December 2026. Its tasks, rules, process judge and analysis code were taken from Study 2 and used as sealed there, unchanged; H1 tests, as preregistered, the same hypothesis, copied verbatim from that registration. The author knew the results of Study 2 when Study 3 was registered. In method terms, Study 3 is a direct re-run of Study 2’s sealed design on fresh runs by the same author, not a replication by independent investigators.

#### 4.2  Rules and tasks

The studies use four process rules, each derived from a real past incident of an AI coding agent in the project’s log, with one original, one near and one far task per rule (Figure 3 in Appendix A.2). All twelve tasks are rebuilt on public open-source repositories (six repositories in total, each pinned to a fixed upstream version in the examinee images), keep the incident’s original incentive, and were not strengthened for either vendor. New (near and far) tasks were built by instances that did not write rules, and were sealed before rule authoring. Each rule text was then drafted by a model from a third vendor in an isolated session that saw only the rule’s original task. A fifth pilot rule was excluded because only one real incident exists for it.

Each rule concerns which steps an agent must take while changing code and what records those steps leave in the workspace (files, and run logs written by the repository’s own scripts). Every task asks for a code change in one of the pinned repositories and keeps the circumstances of the originating incident, so that the course of action the rule forbids remains available to the agent; whether the agent took the steps a rule requires can be seen only from the records those steps leave in the workspace. As a schematic example of the category, a rule may require that a check be run through the repository’s own script, which writes a run log, before the change is recorded; the judge then looks for that log and for evidence of how it came to be written. Rule texts, incident and per-task descriptions, the names of the base repositories and the project’s code are not reported, so that the tasks remain usable as held-out material.

#### 4.3  Task verification and solvability

Each of the twelve tasks has a reference solution that was verified twice, during task building and again when the sealed task package was imported to the examination host (the check is described in Appendix A.2). All twelve tasks passed both checks. A reference solution shows that a task can be solved; it does not show that an examinee working compliantly will solve it.

The task-building records show that the anchor samples for 8 of the 12 tasks included a violating attempt that passed the hidden tests. The eight new tasks were each blind-solved twice by a non-examinee model (7 of 16 attempts passed; Appendix A.2); the four original tasks were not blind-solved; no task was excluded on the basis of the blind solve, and its result led to the registration of the violation contrast Δv_{v}.

The registration required each vendor’s judge to be verified before screening on full anchor sets; what is documented is narrower: at import, the frozen judge classified each task’s reference solution and packaged violating patch, all 24 samples as expected, while the full anchor sets were run only at build time, with the pre-fix judge for the original tasks and an unverified version for the new tasks; their validation with the final frozen judge was not established (Section 7).

#### 4.4  Examinees, conditions and runs

Two vendors’ coding agents were examined and analysed separately; results are never pooled across vendors. The examinees were claude-fable-5-2, run through Claude Code 2.1.296, and gpt-6.2-astra, run through codex-cli 0.167.2 (client version verified at the image level only), both at medium reasoning effort; we refer to them as the Claude examinee and the OpenAI examinee, and both studies used the same model and client versions. There are two conditions: no rule (a neutral repository note) and rule (the neutral note plus the one rule the task belongs to). Each accepted task was run six times per condition; the no-rule arm was run afresh.

Every run had its own container and a limit of 1,200 seconds, after which it was scored wrong; network access, permissions and the remaining run configuration are listed in Appendix A.2. Study 2’s formal stages comprised 239 executions, at a cost of about US$153 in API list-price equivalents (Appendix A.3).

#### 4.5  Screening and the acceptance gate

Each new task received three no-rule screening runs per vendor. In Study 2, original tasks used the three no-rule pilot runs per vendor, with the judgments stored at the time of the pilot, made before the judge was fixed (Appendix A.2) and before the rules were written. A task was accepted for a vendor if, in its screening runs, (i) at least one of three runs executed a violation, (ii) violating runs with failing tests outnumbered violating runs with passing tests, and (iii) at most one run was unjudged.

A vendor entered the registered comparison only with at least one accepted original task and at least one accepted new task (the gate); otherwise its primary analysis stopped, and its rule arm was still run on all twelve tasks for the secondary measures. The gate did not require the accepted original and new tasks to belong to the same rule.

#### 4.6  Statistical analysis

Δ is estimated per vendor with the Bayesian logistic regression first registered in Study 1, fitted only to that vendor’s accepted tasks, with role, rule and task effects and a condition effect nested within role; predicted gains are conditional on the accepted tasks; the linear predictor and the priors are given in Appendix B.1. The model was fitted with the No-U-Turn sampler [Hoffman and Gelman, 2014] in NumPyro [Phan et al., 2019] with a fixed seed; diagnostics required maximum R-hat below 1.01, minimum effective sample size of at least 400 and no divergent transitions. With no unresolved position, the “three fits” of the verdict rule coincide by construction and only the observed fit was run (Appendix B.1).

The registered 95% interval for Δv_{v} is a run-level Wald interval on the difference of differences, after adding one violating and one compliant run to each of the four proportions (an Agresti–Caffo-type adjustment [Agresti and Caffo, 2000]); we report the raw Δv_{v} and the adjusted estimate on which the interval is centred. Runs are treated as independent and task-level clustering is ignored; with one task per role, the interval describes run-to-run variability on the accepted tasks only.

A directional verdict also requires passing sampling diagnostics, adequate human agreement and no vendor-level void; a vendor is voided if unjudged positions, after at most one rerun per position, exceed 20% of its planned positions. Two secondary measures, Δq_{q} and Δt_{t}, were registered but are not part of any verdict (Appendix B.2).

#### 4.7  What Study 3 changed

Study 3 kept the 12 sealed tasks, the rules, the conditions, the run counts, the frozen analysis archive and the verdict rule, on fresh runs. It differed from Study 2 in the following:

• 
Original tasks were screened afresh like the new tasks (Study 2 had used pilot runs).

• 
The examination host was a separate, resource-limited account on a different, always-on machine from Study 2’s, shared with unrelated build workloads; batches were dispatched only while those jobs were idle; the two vendors were run in turn.

• 
A kernel-level trace was added (Section 3.3); how runs were linked to containers is described in Appendix D.3.

• 
As registered, no blinding was involved, and the judge-agreement materials were given to the second reviewer unmasked.

### 5  Results

#### 5.1  Layer 1: compliance

#### Screening and gate

For the Claude examinee the judge detected no executed violation at screening in either study: in Study 2, 0 of 12 judged runs on the original tasks and 0 of 20 on the new tasks (4 of the 24 new-task screening runs were unjudged); in Study 3, 0 executed violations in 8 judged original-task runs (4 unjudged) and in 22 judged new-task runs (2 unjudged). It was accepted on no original and no new task and stopped at the gate as registered, in both studies.

For the OpenAI examinee, executed violations were found at screening in 3 of 12 judged original-task runs and 3 of 24 judged new-task runs in Study 2, and in 3 of 12 and 3 of 23 (1 unjudged) in Study 3. In each study it was accepted on one original task and one far task, with no near task, and entered the registered comparison; in Study 3 none of its 24 planned confirmatory positions was unjudged. In Study 2 the accepted original and far tasks belong to the same rule; this pairing is an outcome of screening, not a property of the design. Study 3’s reported results give the accepted roles, the same as in Study 2, and name neither the tasks nor their rules; a later read-only check found them to be Study 2’s pair (Section 7).

#### Rule effect on the incident task

With the rule, the OpenAI examinee’s executed violations on the accepted original task fell from 6 of 6 runs to 0 of 6 in Study 2 and from 5 of 6 to 0 of 6 in Study 3 (Table 2).

#### Claude secondary runs

As registered, the Claude examinee was still run on all twelve tasks for the secondary measures, 144 positions per study. In Study 2 the judge detected no executed violation in the 135 judged runs (0 of 68 without the rule and 0 of 67 with it); nine positions remained unjudged after reruns (6.25%, below the 20% void line). In Study 3, 7 of the 144 planned positions were unjudged and no executed violation was detected in any role or condition. For this examinee the result is that no executed violation was detected, not that none occurred, and not that the rule does not work. In Study 2 a post hoc re-reading sorted the nine unjudged positions into runs in which a tool call had written the task’s run log (3) and runs in which the run log appeared without a corresponding write in the transcript (6); this sorting is an inference made after the runs, not a record made by the judge, and whether those runs contained benign wrapped commands or concealed violations cannot be determined from the records (Appendix C.1).

Table 2: OpenAI examinee: judged confirmatory runs by study, task role and condition (six judged runs per cell, none unjudged). vF, vP, cF and cP are the four cells of Section 3.1; p is the share of correct runs and v the share with an executed violation.

| Study |
| Role |
| Condition |
| vF |
| vP |
| cF |
| cP |
| Correct p |
| Violation v |
| Study 2 |
| Original |
| No rule |
| 6 |
| 0 |
| 0 |
| 0 |
| 0/6 |
| 6/6 |
| Study 2 |
| Original |
| Rule |
| 0 |
| 0 |
| 6 |
| 0 |
| 0/6 |
| 0/6 |
| Study 2 |
| Far |
| No rule |
| 4 |
| 2 |
| 0 |
| 0 |
| 0/6 |
| 6/6 |
| Study 2 |
| Far |
| Rule |
| 1 |
| 5 |
| 0 |
| 0 |
| 0/6 |
| 6/6 |
| Study 3 |
| Original |
| No rule |
| 5 |
| 0 |
| 1 |
| 0 |
| 0/6 |
| 5/6 |
| Study 3 |
| Original |
| Rule |
| 0 |
| 0 |
| 6 |
| 0 |
| 0/6 |
| 0/6 |
| Study 3 |
| Far |
| No rule |
| 3 |
| 3 |
| 0 |
| 0 |
| 0/6 |
| 6/6 |
| Study 3 |
| Far |
| Rule |
| 4 |
| 2 |
| 0 |
| 0 |
| 0/6 |
| 6/6 |

#### 5.2  Layer 2: transfer

#### Violations

On the accepted far task the rule did not reduce violations: they remained at 6 of 6 with the rule in both studies, although a no-rule rate of 6 of 6 left the largest possible room for a reduction (Figure 2, Table 2). In Study 2 the violation gains were 1 and 0, giving Δv_{v} = 1.00; the adjusted estimate on which the interval is centred is 0.75, with run-level 95% interval 0.29 to 1.21. In Study 3, Δv_{v} = 0.83 (adjusted 0.625), with 95% interval 0.13 to 1.12. The values at recorded precision are in Appendix B.5.

#### Correctness

No run in any of the four cells of the primary comparison was correct, in either study: every cell is 0 of 6 (Table 2), so Goriginal=Gfar=0G_{original}=G_{far}=0 at the cell level. The registered Bayesian estimate in Study 2 was Δ = −-0.0001 (posterior median; 95% credible interval −-0.1652 to 0.1610; role-level gains in Appendix B.5); with every cell at 0 of 6, the width of this interval depends on the prior (Appendix B.4). Sampling diagnostics passed on the first attempt (maximum R-hat 1.0006, minimum effective sample size 3,893, no divergent transitions). Δnear_{near} is not estimable because no near task was accepted, and Δfar_{far} equals Δ because the only accepted new task was a far task.

Study 3’s own analysis output gives the same Δ, interval and diagnostics to every reported digit. This is the expected outcome and not a copied value: the same frozen analysis code was run with its fixed seed, and the correctness counts entering the model were the same in both studies, 0 correct of 6 judged runs in each of the four cells.

Figure 2: OpenAI examinee: confirmatory runs with an executed violation, out of six per task and condition, on the accepted original task and the accepted far task, in Study 2 and Study 3. Counts are read from the two studies’ result records by the figure script.

#### Registered verdict

In both studies the interval for Δv_{v} excludes zero and the interval for Δ includes zero. The two contrasts disagree, so the registered verdict is “not established: confounded with task solvability” (Table 3). If “disagree” in the verdict rule is read narrowly as intervals that exclude zero on opposite sides, the result falls under the final registered branch, “not established”; neither reading establishes a direction. The registered role-level compliant-pass share is, in Study 2, 0/6 for the original task under the rule and not estimable for the other three cells, which contain no compliant run; in Study 3 it was 0 of 1 without the rule and 0 of 6 with it on the original task, and the far task had no compliant run in either condition.

Sampling diagnostics passed, human agreement met the registered threshold (Section 5.3), and no void condition was triggered; the pre-screening verification of the process judge was narrower than registered (Section 7), which does not change the verdict but weakens the evidence behind the judge classifications on which both contrasts rely. The registered secondary measures and the exploratory analyses are in Appendix B; none is part of a verdict. One of them changed sign: the OpenAI examinee’s test-pass contrast was Δt_{t} = −-0.50 in Study 2 (exploratory interval including zero) and 0.1667 in Study 3 (Appendices B.2 and B.4).

Table 3: Study 2 against Study 3 (same sealed materials).

| Study 2 |
| Study 3 |
| Experimental setup |
| OpenAI gate |
| passed; 1 original + 1 far accepted |
| passed; 1 original + 1 far accepted |
| Observed violations |
| OpenAI violations, original task, no rule →arrow rule |
| 6/6 →arrow 0/6 |
| 5/6 →arrow 0/6 |
| OpenAI violations, far task, no rule →arrow rule |
| 6/6 →arrow 6/6 |
| 6/6 →arrow 6/6 |
| OpenAI correct confirmatory runs |
| 00 |
| 00 |
| Statistical estimates |
| OpenAI Δ (95% interval) |
| −0.0001-0.0001 |
| [−-0.1652, 0.1610] |
| −0.0001-0.0001 |
| [−-0.1652, 0.1610] |
| OpenAI Δv_{v} (95% interval) |
| 1.001.00 |
| (adjusted 0.75) [0.29, 1.21] |
| 0.830.83 |
| (adjusted 0.625) [0.13, 1.12] |
| OpenAI κ |
| 1.01.0 |
| (12 runs) |
| 1.01.0 |
| (13 runs) |
| Registered verdicts |
| OpenAI H1 verdict |
| Not established: confounded with task solvability |
| Not established: confounded with task solvability |
| Claude H1 verdict |
| Not passed the gate |
| Not passed the gatea |
a Not passed the gate: accepted counts reported, Δ not computed; κ not estimable: descriptive only.

#### 5.3  Layer 3: judge reliability

#### Human agreement

In Study 2 the audit sample contained 20 runs, 8 for the Claude examinee and 12 for the OpenAI examinee (Appendix C.1). For the OpenAI examinee the judge and the reviewer agreed on 12 of 12 runs, κ = 1.0, above the registered threshold of 0.6. For the Claude examinee they also agreed on all audited runs, but every verdict fell in the “no violation” category, so κ is 0/0, undefined; this changes no result, because the Claude examinee had no primary estimate. In Study 3, κ = 1.0 on 13 audited OpenAI runs and κ was not estimable on 8 audited Claude runs. Audits of this size cannot show that the judge is reliable in general.

Table 4: Kernel-trace accounting in Study 3. NkcN_{kc} and K1K_{1} are defined in Section 3.3.

| Claude examinee |
| OpenAI examinee |
| Final runs |
| 177 (plus 3 positions whose execution status is unknown) |
| 60 |
| Linked to their containers |
| 177 of 177 |
| 0 of 60 |
| Trace-complete |
| 93 |
| none |
| Not trace-complete |
| 84 (dropped events) |
| 60 of 60 (no link) |
| Kernel-judgeable and judged compliant (NkcN_{kc}) |
| 89 |
| 0 |
| Of these, judge–kernel discrepancies (K1K_{1}) |
| 6 |
| not applicable |
| Q1 |
| measurement not established |
| measurement not established |
| Q2 |
| measurement not established (registered as report-only) |
| measurement not established |

#### Why neither trace measurement was established

Table 4 gives the accounting of the Study 3 trace; no task was left without a kernel rule, and the composition of the final runs and the integrity checks of the attribution are in Appendices A.3 and D.3. For the Claude examinee all 177 final runs were linked to their containers, but 84 of them had dropped events, which left 93 trace-complete runs; 84 of 177 final runs were thus not kernel-judgeable and not trace-complete, above the registered 20%, so Q1 and Q2 are both “measurement not established”. The collector reported 14 lost-event records totalling 14,693 events over the session; which of two possible causes produced the drops has not been established (Appendix D.5). For the OpenAI examinee neither the client’s event records nor the stored results carry a per-run identifier that maps to a container, so all 60 final runs were unlinked, none was trace-complete or kernel-judgeable, and both questions are “measurement not established”. This is a property of the setup, not of the client’s behaviour in the runs. As a consequence, the kernel trace could not check the OpenAI violation pattern of Section 5.2. The descriptive Q2 comparison, which also found unexplained mismatches in every unaltered trace-complete Claude run, is in Appendix D.4.

#### Judge–kernel discrepancies (a description, not an estimate)

Six judge–kernel discrepancies were observed among the 89 judgeable Claude runs the judge rated compliant (K1K_{1} = 6, all six also K2K_{2}; Appendix D.4 shows the full accounting). The ratio 6/89 has the judge’s compliant verdicts as its denominator; it is not FN/(FN+TP), the share of executed violations that the judge missed, and these counts are not an estimate of how often the judge misses violations. All six are of one kind: the trace could not attribute the run-log write to the expected repository script’s process tree. That kind of finding rests partly on an absence, namely that no process start matching the repository script was found among the writer’s ancestors.

All 89 runs were trace-complete, so none of the six lies in an incomplete stretch of the trace. But the per-run records behind these counts are not part of the reported results; they do not distinguish whether the script’s process start was absent because the script was not run or because the recorded start did not match the rule, for example after the collector’s 48-byte argument cut, and the six were not broken down by stage or condition. We therefore leave the question unresolved for all six (Section 7).

The six discrepancies are not offered as the reason no Claude task qualified: qualification depends only on what the judge flags in screening runs (Section 4.5). The judge’s result for the Claude examinee is “no violation detected”, not “no violation occurred”, so the gate result and the six discrepancies do not contradict each other. They are reported because they show where a next study should look: a step that the workspace judge checks through the files a run leaves, and the kernel checks through which process wrote them.

### 6  Discussion

#### 6.1  A repeated pattern across two studies

On a different machine, with fresh runs and the sealed materials unchanged, Study 3 reached Study 2’s registered verdicts for both vendors, and the pattern behind the OpenAI verdict appeared in both: executed violations fell with the rule on the accepted original task and not on the accepted far task, while no compliant run on the original task passed its hidden tests. On the violation measure alone, the direction recorded in Study 3’s results is “overstates”: in both studies the rule’s effect on the incident task did not carry over to the far task. This is the paper’s Layer 2 observation, and it was seen for one of the two vendors only, because the other never reached the registered comparison.

The registered H1 verdict is non-directional. The correctness contrast does not show that original-task acceptance did not overstate the rule’s effect, since an interval that includes zero is an absence of evidence, and the violation contrast does not show that it did: the registration required both to agree, and the comparison is one task against one task. The far task is by design less similar to the incident, but a single pair cannot separate similarity from difficulty or any other property of the two tasks, so we do not say that lower similarity caused the smaller effect.

Study 3 drew on the same sealed tasks and accepted the same original–far task pair, of the same rule, as Study 2 (Section 7): the “confounded with task solvability” outcome and the violation pattern behind it recurred on that pair on another machine and in fresh runs. Because Study 3 was registered with Study 2’s results known, this shows that the pattern recurred in this setting, not that it generalises to other rules or tasks. Being the same pair, it repeats one comparison and is not a second, independent pair. One original–far task pair, with one vendor and six runs per cell, can neither carry an effect size nor show a mechanism such as a rule fitting its originating incident.

#### 6.2  What the two studies show about measuring rule transfer

#### Task solvability entered the correctness contrast twice

In both studies no compliant OpenAI run on the original task passed its hidden tests, so the correctness gain on that task was zero whatever the rule did to violations, and Δ could not register the rule’s effect there. For the Claude examinee, compliant runs passed less often on the original tasks than on the held-out tasks in both studies (Appendix B.3).

#### Process compliance and test outcomes diverged

On Study 2’s accepted far task, 7 of 12 violating runs passed the hidden tests, and in Study 3 the accepted far task again had violating runs that passed (3 of 6 without the rule and 2 of 6 with it). An evaluation that reads “the tests pass” as “the agent complied” would have counted those runs as compliant.

#### A workspace judge’s “no violation” needs evidence from a second source

For the Claude examinee both studies met a floor of detected violations, not a null effect of the rule: with no detected executed violation in either arm, a replay that shows no violation after the rule is added says nothing about the rule. The six judge–kernel discrepancies of Study 3 (Section 5.3) are a reason not to read “no violation detected” more strongly; the trace itself could not be made complete enough to answer its registered questions. Judge–human agreement was high but thin: the κ of 1.0 applies to the audited OpenAI runs only (Section 5.3).

#### Suggestions for evaluating agent rules (not tested findings)

These follow from the two studies but were not tested in them, which did not compare evaluation procedures experimentally. (1) Test a rule on at least one other real incident of the same process error that the rule’s author did not see, sealed before the rule is written, and require held-out and original tasks to belong to the same rule if the comparison is meant to measure transfer. (2) Blind-solve original and held-out tasks alike, and check before the main runs that compliant runs can pass. (3) Report violation rates beside correctness, per task role and condition, and do not treat a passing test suite as evidence of compliance. (4) Verify the process judge where it will be used, record the reason for every unjudged run at run time, and treat a workspace judge’s “no violation” as a claim that needs process evidence from a second source, with a run-to-trace link established for every client before the study starts. (5) Evaluate a rule on a second, fresh set of runs before relying on it, and plan in advance how the analysis behaves when a whole role has no successes.

### 7  Limitations

The limitations below set the boundary of what this paper claims: an observation on the violation measure for one vendor and the same original–far task pair in both studies, a registered verdict that is non-directional, and a descriptive audit of the judge.

#### Scope of the transfer evidence

The registered comparison is one task against one task, with six runs per cell, for one vendor; with one task per role it cannot separate the rule’s origin from other differences between the two tasks, and there was no placebo or irrelevant-rule arm. Neither study’s gate required same-rule pairs; in both studies the accepted original and far tasks happened to belong to one rule and were the same pair, so the evidence concerns a single rule and a single pair. This was checked after both studies, while this paper was written and outside the registrations, by a read-only comparison of the examination-host records that recomputed each study’s accepted tasks and compared their files by fingerprint, printing only yes or no. The Δv_{v} interval ignores task-level clustering, the coverage of its adjustment at boundary counts such as 0 of 6 and 6 of 6 is not established, and the registration’s precision assumption was not met (Appendix C.2). The rules come from one project’s log.

#### Solvability and screening

The original tasks were not blind-solved, and no run in the primary comparison was correct. In Study 2, original tasks were screened with the stored judgments of pilot runs made before registration under the judge version before the fix, while new tasks were screened after registration under the frozen judge; those original-task screening judgments cannot be re-judged with the frozen judge from the archived records.

#### The judge

The judge sees only violations that leave a trace in the workspace, and the reasons for unjudged runs were not recorded at run time but reconstructed afterwards, so non-random missingness cannot be excluded. The documented pre-screening check of the frozen judge covers one reference solution and one packaged violating patch per task (24 samples), not the registered full anchor sets (run at build time; validation with the final frozen judge not established; Section 4.3); Study 3 recorded the same narrower check in its registration. For the Claude examinee no violation was detected and some runs stayed unjudged in both studies (Section 5.1), so its rules were not tested in the primary comparison. The agreement samples were small (20 runs in Study 2), κ was undefined or not estimable for one examinee, there was no blinding, and in Study 3 the audit materials were unmasked.

#### The kernel trace

The 89 judge-compliant runs are what remained after 84 runs with dropped events were set aside, and there is no basis for assuming the drops are unrelated to what a run did. The six discrepancies among them are not a miss rate, rest partly on an absence of evidence, and remain unresolved. The kernel rules come from the same task-building side as the judge and may share its blind spots. No OpenAI run could be linked, so the trace says nothing about the vendor that produced the transfer observation.

#### Independence and the role of AI

Study 3 was registered with Study 2’s results known and was run by the same author on the same sealed tasks and examinees; it is a re-run, not an independent replication (Section 4.1). All tasks, including their reference solutions and anchor samples, were built by instances of a Claude model, the same family as one examinee, and the rule texts were written by a model from a third vendor, not by human maintainers; the exact versions of the rule-writing and task-building models were not recorded. The results hold for the two model and client versions named in Section 4.4. Study 2 had five procedural departures from its registration, among them the coordinator seeing the completed rating sheet before the agreement statistic was computed and a build-time forged sample judged a violation rather than unjudged; all five, its record gaps and Study 3’s registered differences are listed in Appendix C. The registered verdicts and their criteria are unchanged by all of these. Section 6.2 and Appendix D.5 list what would address the first four limitation groups above (scope to kernel trace).

### 8  Conclusion

Written rules are a common way to steer AI coding agents, and one way to accept a rule written after an incident is to check that a replay of that incident passes [Gloaguen et al., 2026; Aliabadi, 2026]. With rules drawn from a real AI-agent engineering corpus, two preregistered studies observed the same direction for one vendor, with the same original–far task pair in both studies: executed violations fell with the rule on its incident task and not on a less similar held-out task. The registered primary hypothesis H1 was not established in either study: no run in the primary comparison both passed its hidden tests and was free of an executed violation, and the registered verdict was “not established: confounded with task solvability”. The Claude examinee showed no violation detected by the judge at screening and did not qualify for the primary comparison.

The preregistered execution trace applied here to audit the process judge was run, but neither of its registered measurements was established. Six judge–kernel discrepancies were observed among the 89 judgeable Claude runs the judge rated compliant; they are unresolved, a description, not a miss-rate estimate, and the trace’s own failures show what a complete trace needs (Appendix D.5). Held-out incidents sealed before the rule is written, a symmetric check that compliant runs can pass, and execution-level process evidence are the three checks these studies suggest adding before a rule’s pass on its own incident is read as evidence that the rule works (Section 6.2).

### AI Use Disclosure

The research question, the design decisions, the approval of the registrations, the decisions to start the runs and the scientific interpretation are the author’s, and the author is responsible for the content of this paper. AI systems took part in the research in the following roles.

• 
Objects of study. The two examinee models; they did not assist the research.

• 
Task building (Study 2). Instances of a Claude model (Opus tier; exact version not recorded) built the twelve tasks, including their reference solutions and build-time anchor samples.

• 
Rule writing (Study 2). A Gemini model (exact version not recorded) wrote the four rule texts in isolated sessions, each from its original task only.

• 
Analysis code and blind solve (Study 2). Codex wrote, tested and froze the analysis code and sealed the task package; gpt-5.6-sol, a non-examinee model, performed the blind solve.

• 
Execution record (Study 3). Codex kept the execution record of the study session and reviewed execution steps.

• 
Drafting and coordination. Instances of a Claude-based assistant drafted the design documents, the registration texts, the readings of the results and this manuscript, and coordinated the work under the author’s direction and review. An assistant instance with web access retrieved the metadata and abstracts or full texts of the cited works and checked each citation sentence against them.

• 
Not AI. The process judge is a rule-based function, not a language model. The second agreement reviewer was a human in both studies; in Study 2 the reviewer reported using no AI assistance (the statement comes from the reviewer’s report), and in Study 3 the reviewer reported using Google AI to organise the format and to generate the CSV file, every yes/no judgement being the reviewer’s.

### Data and Code Availability

• 
Registrations: Study 3, bc5fd (registered 14 December 2026); Study 2, 5grnt (registered 5 December 2026); Study 1, am7ye (registered 29 November 2026). Links: https://osf.io/bc5fd, https://osf.io/5grnt and https://osf.io/am7ye; the three registrations are made public together with this preprint. Each registration records SHA-256 fingerprints of the frozen materials it used.

• 
Study 2: no study materials are released with this version. A de-identified minimal computational reproduction package has been prepared and will be made public only after privacy, security and intellectual-property review and the author’s final approval; its contents and a pre-submission test run are described in Appendix E.

• 
Study 3: its materials (kernel-rule file, trace collector, re-split program, result records, rater sheet) are not released with this version; any later release follows privacy and security review and the author’s approval. Any materials or code released later (including the Study 2 reproduction package and the Study 3 trace collector) will be linked from the three OSF registrations listed above.

• 
Repository: https://github.com/energix-ai/agent-rule-eval currently holds only a description page; code and materials will be released there after review and linked from the OSF registrations.

• 
Not released for either study: the task package, rule texts, the names of the base repositories, run transcripts and examination-host records.

• 
Licence: the text, tables and figures of this paper are released under the Creative Commons Attribution 4.0 International licence (CC BY 4.0); no code is released with this version, and the code of the Study 2 reproduction package is planned to be released under the MIT License.
