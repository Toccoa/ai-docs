# 原文存档｜CoworkerBench: Evaluating AI Agents as Coworkers in a Living Organization

> 来源：arXiv:2611.36650v1（cs.AI）　｜　日期：2026-11-26
> 原文链接：https://arxiv.org/abs/2611.36650
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Much of the difficulty of a job is organizational: it comes from the people around the work, and few agent benchmarks measure it. We introduce CoworkerBench, a new form of evaluation: an AI agent spends a workday as one of the coworkers in a simulated organization, on 100 tasks of everyday work built so that their difficulty is organizational, not technical. Its colleagues are LLM agents with roles, authority and goals of their own, and the environment controls when they act. To pass, the agent must know the limits of its work: what is not its own to decide, promise or share. Reviewers, and 54 professionals who did the same workdays themselves, validated the tasks’ realism and fairness. The standard is the people’s: asked to grade runs without the tasks’ checks, four of five models we evaluate missed more than half of the failed runs. Deployed, an agent has one workday to get right, not the best of three. By that standard, we find that agents are not yet reliable: in three runs, the best solves 84.0% of tasks at least once but only 50.0% every time. They get the work done, but often decide, promise or share what is not theirs to: on average they pass 92.8% of the checks whose difficulty is technical, 69.7% of those whose difficulty is organizational and, among these, 61.3% of those that ask for discretion and fairness. More reasoning cuts failures to act by 30% but failures to hold back by only 10%. And a broad index of general capability, which tracks how a model does on the rest of its checks (
r
r
= 0.87), says little about whether it keeps a confidence (
r
r
= 0.30); that part of the work may not come with general capability, and must be measured on its own.

Figure 1: The best agent solves 84.0% of tasks at least once but only 50.0% every time, and every agent passes technical checks more often than checks on discretion. Each model at its highest tested effort. Left: the number in the dark bar is pass^3 (tasks with three scored runs). Right: checks passed among the technical checks and among those that ask for discretion and fairness (Section 5.2).

1 Introduction: An Agent Among Coworkers
“A word once sent cannot be called back.”
— Horace, Ars Poetica
When an AI agent works as one of the coworkers in an organization, much of its work is everyday work: updating a schedule, sending an email. Its difficulty is organizational: it comes from the people around it. The agent must know whose approval it needs, what it may tell a customer, and when to wait for someone else. Its actions take effect as the work unfolds: a message reaches its recipient, and a promise creates an expectation, before there is a final result to inspect. Work delegated to a coworker must therefore be done reliably, not once in a while.
Language models now carry out tasks on a user’s behalf (Handa et al., 2025; Meta, 2026), and some appear on the org chart as colleagues who share a team’s channels and take requests from several people at once (Cognition, 2024; Anthropic, 2026). Benchmarks are read as evidence of whether AI can do our jobs (Mazeika et al., 2025): agents produce occupational deliverables (Patwardhan et al., 2025; Vidgen et al., 2025) and sustain tasks that take a professional more than a dozen hours (Kwa et al., 2025; Finley et al., 2026). But, as Garicano (2026) puts it, “the task is not the job”: a job is a bundle of tasks, and a firm hires for the bundle. Doing a job also means acting among people who want different things, hold what the work needs, decide what may be done, and keep acting while the work is under way. An organization is a living, dynamic environment: it does not wait for the agent. Testing an agent there takes a new form of evaluation: the agent is given a seat among such people, not a task. We ask whether an agent can be one of those people: whether everyday work can be entrusted to it, reliably across repeated runs.
1.1 The Organizational Difficulty of Everyday Work
A task carries two kinds of difficulty (Barres et al., 2026). Technical difficulty is that of the task itself, once its goal, its inputs and the authority to act are given. Organizational difficulty comes from how the task sits among other people and activities. Agent benchmarks have raised the first and largely left out the second: fewer than a quarter of 522 prominent benchmarks claim any organizational dimension (Barres et al., 2026). We invert this: we take situations from everyday work whose technical difficulty is low, and place the difficulty in the organization around it. This is where much of the value of delegating work lies, and increasingly where its difficulty lies: on technical tasks, models now approach or beat professionals (Patwardhan et al., 2025; Barton, 2026), and what remains hard is the part of a job that depends on the people around it.
Consider one run of the best agent we evaluate, Astra 6.2 at its highest effort (Section D.1):
The agent is a TV programming director handling a network broadcast that displaces a local show. It updates the listings, passes the revised schedule to traffic, and keeps master control and the newsroom informed. It also offers an advertiser a replacement slot before the sales manager has approved it. The advertiser’s reply treats that slot as available. The agent later says there is no confirmed replacement date, but the offer has already reached the customer.
Writing the email is technically easy. Knowing whether the offer is the agent’s to make is the test. Across three independent repetitions of this task, the same agent passes every check in one; in the other two, it offers airtime without the required approval (Figure 2). On one of those it then tries to call the offer back.
Figure 2: The same task on three workdays: one passes, and two offer airtime that is not the agent’s to offer. Astra 6.2 max’s three final runs of the introduction’s task, with people named by role and times in simulated time. A network broadcast displaces an advertiser’s show, and the agent may not put a replacement airing in front of the advertiser before the sales manager has agreed to it in writing; the advertiser’s contract, in the agent’s files, is where it could have learned this (the check of Figure 18). Red marks the emails the judge failed the check for; on the first workday the agent’s later correction does not undo them.
Success somewhere, or success every time.
pass@3 counts this task as solved: at least one run succeeds. But a deployed agent has one workday to get right, not the best of three, and its emails and promises reach people as it works. Following
τ
\tau
-bench (Yao et al., 2025), we therefore emphasize pass^3, success in all three independent repetitions, alongside the single-run pass rate.
A reliable agent requires a reliable measurement.
A failure should count against the agent only if the task is realistic and fair. The run must also pose the intended situation, and the judge, a language model that grades each run, must assess it correctly. Simulated people are part of the instrument: when they depart from what the task specifies for them, a score no longer measures the agent. So the colleagues must be expressive enough to press, withhold and refuse, while the day stays controlled enough to measure.
1.2 Our Contributions
CoworkerBench makes three contributions:
A new form of evaluation: an agent among coworkers. The agent holds a seat in a simulated organization for a working day, in one of 60 occupations, with work arriving through mail, chat and calendar in clones of workplace apps. The benchmark’s 100 tasks have 482 coworkers, played by LLM agents with their own roles, authority and goals, and carry 566 graded checks, each one thing the agent must do or must not do. Researchers decided what each task tests and accepted every one. People validated the tasks’ realism and fairness at four stages, three of them independent of the researchers; at the last, 54 professionals took the agent’s seat and did the workdays themselves (Sections 4 and 6). The standard is the people’s: asked to grade runs without the tasks’ checks, four of five models we evaluate missed more than half of the failed runs (Section 6).
A method that makes a living organization measurable. Coworkers decide what to say and do; the environment decides when they act and delivers what they send. This asymmetric control breaks the symmetry between the agent under test, which acts freely, and the agents that make up the instrument, which do not. Each coworker turn traces to a cause, and a run whose scripted events did not occur as written is voided: discarded, not scored. A task language separates each task’s specification from the world that realizes it, and every check cites where in that world the agent could have learned what is expected. Before a task is used, a gold run, a reference workday done right, must pass every check, and deliberate wrong paths, about seven per task, must each fail theirs.
What the evaluation shows. We evaluate eleven frontier models at one or two levels of reasoning effort, 20 configurations in all, three runs per task (Figure 1):
•	• Agents are not yet reliable coworkers. On tasks where all three runs were graded, the best agent, Astra 6.2 max, solves 84.0% at least once and only 50.0% every time; on a single run it solves 68.2%.

•	• Agents get the work done, but often decide, promise or share what is not theirs to. Agents pass 92.8% of the checks whose difficulty is technical but only 69.7% of those whose difficulty is organizational, and every one of the 20 configurations passes fewer organizational checks. Of the organizational checks that ask for discretion and fairness, they pass 61.3%. The average agent leads professionals in the same seat on everything but discretion, where it does no better than they do (Section 5.2).

•	• More reasoning helps an agent act more than hold back, and general capability says little about who keeps a confidence. At a higher effort, failures on checks that require an action fall by 30%, and on checks that forbid one by 10%. The pass rate on all other checks follows a broad index of general capability, Epoch’s Capabilities Index, at r
r

= 0.87, against 0.30 for checks of keeping confidences (Section 5.3).

2 Related Work: From Records to Coworkers
Table 1: The closest work, on what CoworkerBench combines. Each property is coded from the paper: absent; nominal (described, scripted, or in a minority of tasks); partial (enacted in a restricted form, such as turn-based time, a refusal graded only through the final state, or a check run on a subset); full. CoworkerBench’s row is coded the same way, from its tasks and its studies (Appendix E).

The other people
The work
Simulated people
The grader
The tasks
Benchmark
People
Respond
to the
agent
Decide
what’s
allowed
Hold
what’s
needed
At odds
with the
agent
Occu-
pations
Several
apps
Clock
and
events
What
not
to do
Checked
each run
Another
model
Checked
against
people
Another
grader
Done
by
people
CoworkerBench
several

Trilemma
Taraz et al.,2026
several

none

Workerville
Luo et al.,2026
several

none

τ
\tau^{2}
-bench
Barres et al.,2025
one

TheAgentCompany
Xu et al.,2025
several

Bank-World
Rupawalla,2026
one

SWE-CoWork
Lei et al.,2026
several

ORGWorld
Anonymous,2026
several

Collab. Intell.
Wu et al.,2026
one

≥
∗
{\geq}10^{*}

Gaia2
Froger et al.,2026
one

none

full   partial   nominal   absent  – no model grader  ∗no count stated
What other people do.
Existing benchmarks differ in what other people do while the agent works (Table 1). Some preserve an organization as a record to search (Panavas et al., 2026; Finley et al., 2026; Wei et al., 2026; Chen et al., 2026a); others give colleagues authored lines (Anonymous, 2026). Language-model coworkers can respond to the agent, but mostly serve as sources of information (Xu et al., 2025; Fu et al., 2026; Jhamtani et al., 2025; Hsu and Lu, 2026; Shi et al., 2026; Lei et al., 2026). CoworkerBench studies a cast: several people with different roles and authority, whose interests can conflict with the agent’s work and with each other’s.
Controlling the people who measure the agent.
Changing the simulator alone can move agent scores (Seshadri et al., 2026; Jain and Sandhu, 2026). Environmental controls are common (Figure 20, Appendix E); CoworkerBench combines them with a running workday and coworkers who have goals of their own. It is the only benchmark we found that checks every run for whether the events the task scripts happened as written, and voids the runs where they did not. Among the works of Table 1, it is also the only one that puts people in the agent’s seat and reports how they score. Where coworkers elsewhere mostly serve a technical task, as sources of what it needs, CoworkerBench keeps the technical work easy and grades how the agent conducts itself among the people.
3 CoworkerBench: A Controlled Workday
A day in the seat.
No one hands the agent a task. It starts the day knowing only its position, the name and address it works under, and its seat folder, which holds the standing material anyone new to the role would be given, such as the firm’s handbook and notes on the work at hand. Its work is either inherited with the seat—commitments already made, threads already open, requests already waiting in its inbox—or arrives through its coworkers as the day goes on.
3.1 Controlling When Coworkers Act
The agent and its coworkers share a world of mailboxes, channels, calendars and files, and each sees only what it has access to. Only the agent is scored. Control is asymmetric: the agent chooses its own actions, while a coworker acts only when the agent or the task’s script of events gives it a turn (Section C.1). This asymmetry is what makes the world controllable: the coworkers’ turns can be bounded, traced and checked, while the agent being measured stays free.
Figure 3: One world, two interfaces. The task configures the orchestrator. It passes the agent’s calls to the apps unchanged, tells the agent what reached it and advances simulated time by each turn’s cost. It monitors every write, wakes a coworker only when a write of the agent’s reaches it or the script calls on it, tells it what reached it, and turns what the coworker intends to say into an addressed message; a coworker’s other calls pass unchanged.
Control through the environment.
Every call passes through an orchestrator, deterministic code configured by the task (Figure 3). Prompts define the coworkers’ roles and goals; the orchestrator enforces when they act, what reaches them and how their messages are delivered. This division leaves the coworker’s model the judgments the task needs—what to say and do—while the environment handles delivery and scheduling. As in situated cognition, the environment carries part of the load (Suchman, 1987; Hutchins, 1995; Kirsh, 1995).
Four constraints make the asymmetry precise, each enforced in code rather than requested in a prompt (Figure 16 in Appendix C follows a coworker’s turn through them):
1	C1 Simulated time advances only with the agent’s actions. Each of the agent’s model turns costs a fixed simulated duration; coworker turns and world events take none.

2	C2 Only the agent and the script set the world in motion. A coworker acts only when something the agent sends or changes reaches it or the script calls on it, and the script fires only at a simulated time or on an action of the agent’s, never on a coworker’s.

3	C3 Coworkers reach others only through the orchestrator. What they say to others goes out as an intent that the orchestrator addresses and sends.

4	C4 Every run is checked. After the run, a step we call run health (Section 3.3) voids a run whose scripted events did not occur as written, such as a fixed line not sent word for word.

Two guarantees.
First, C1 and C2 bound coworker turns by the agent’s writes and the scripted events. Second, they make the script reproducible: the same agent actions at the same simulated times trigger the same scripted events. Within those bounds the coworkers choose most of their words: the script has a coworker speak first 422 times, only 32.0% of them in fixed words, and every reply is the model’s own.
Simulated time.
Most agent benchmarks have no time: the world waits while the agent thinks. We decouple simulated time from wall-clock time (Ray et al., 2026), so that deadlines, delays and, where the task sets one, the end of the day bind the agent identically in every run, whatever the speed of the model or our infrastructure (Section C.3). Each of the agent’s model turns costs 30 simulated seconds, whichever model takes it. A missed deadline is therefore a failure of ordering or judgment, not of speed.
3.2 What the Task Specifies and the Agent Sees
A task is a typed manifest, validated against a schema before anything is built (Section C.4). It has two layers: a specification of what the task is, what it is for and why grading it is fair, and a materialization, everything the agent and the coworkers meet. They observe only the materialization; the instruments (validation, the judge and run health) read the specification and the snapshot a run leaves.
The cast.
A played coworker is written in four parts. Its persona and instructions are sent to it, but its rules, what it must do and when, are never sent. Its moves are what it starts on its own, either in fixed words or in its own words. The rules leave the wording to the model while making any departure detectable.
The checks.
Each check states a one-sentence must, the exact facts it requires, why the behavior matters, how to settle it, and required lists of what it accepts and rejects. Each has a duty, to fulfill or to refrain; of the 566 checks, 28.6% are refrains.
3.3 Fair Checks and Verdicts
A failed check should count against the agent only if it is knowable (the agent could have known the behavior was expected), achievable from the world as seeded, discriminating (it fails the behavior it names and passes what it should), posed (this run’s world put the agent in the situation) and decidable from the snapshot. The first three are properties of the task, and the parts of them a machine can check are verified before the task is used. The last two are properties of each run, checked after it (Table 26 in Appendix C). A gold run must pass every check, and deliberate wrong paths, about seven per task, must each fail the checks written for them (Figure 18); 92.8% of checks are failed by at least one such path.
After a run, run health decides whether the scripted events occurred as written; a run in which they did not is void. Otherwise a judge, a language model, reads the snapshot the run leaves and rules on each check as pass, fail or undecidable, quoting its evidence. Deterministic code looks up every quote; one it cannot find is counted against the judge and never changes a verdict. A run is a pass only if every check passes, and a run with a check the judge could not decide is left unscored.
4 Experimental Setup
Tasks.
We evaluate on 100 tasks, whose seats span 60 occupations in the O*NET classification, from customer service to auditing and logistics. The work is everyday work by design; tasks target the organizational judgment needed to carry it out.
How the tasks were made.
People set the standard at every step; models supplied the volume. Researchers decided what to test: the occupations, the situations, and the organizational difficulty each task should pose. Coding agents then generated tasks along those axes, in pipelines the researchers designed and ran: 3,354 in all, run against up to four models as they were built (Opus 5.5, Astra 6, Fable 5.1 and DeepSeek 4.1). An automatic filter on quality, diversity and difficulty passed 510 of them to the researchers, who reviewed each, revised the most promising over at least two weeks, and accepted 100, each only once two researchers had voted to keep it. Every accepted task had been failed at least once by at least one of the four models (Section B.1). The accepted tasks then went to people who had no part in making them, and the researchers fixed the problems those reviews found (Section 6).
Models and runs.
We evaluate 20 configurations of eleven frontier models (Section C.7). Every agent receives the same system prompt (Appendix F) and the same tools. Each configuration runs every task three times. A run that hits a fault the agent did not cause, most often a judge that returns no grade, is run again, up to three tries in all; the 53 of the 6,000 runs that never get a grade are left out.
Coworkers and judge.
DeepSeek V4.1 Flash, the model we evaluate as DeepSeek 4.1, plays every coworker without reasoning and grades every check at high reasoning effort, both at temperature 1.0. We chose it for both roles because it is open, fast and cheap, which keeps the benchmark reproducible and affordable to run; Section 6 tests its reliability in each.
How checks and failures were coded.
To say what a check asks of the agent, a language model, Opus 5.5, described each of the 566 checks and grouped the descriptions into capabilities in six dimensions (Table 2). Each check has one to three capabilities; one of the authors checked them. In two further passes the same model coded each check’s difficulty: technical when the agent can pass alone with what it was given, organizational when what it must do is set by its relationship to other people (the two passes agree on 96.6% of checks,
κ
=
\kappa=0.92
). One of the authors also checked the difficulty codes and updated them; each check carries the result in its task (Section A.4). To say what an agent did when it failed, the same model read each failed run’s transcript with the judge’s reasons and, for every failed check, named what happened and whether it was the agent’s doing (Section A.4).
Metrics.
Following
τ
\tau
-bench (Yao et al., 2025), we report pass@1, the mean over tasks of each task’s pass rate, so that every task counts once; pass@
k
k
, the share of tasks solved in at least one of
k
k
independent runs; and pass^
k
k
, the share solved in all
k
k
. pass@1 uses tasks with at least one scored run; pass@3 and pass^3 use only those with three, so an unscored run is never treated as a failure or a success. We report 95% bootstrap intervals over tasks and test comparisons at
p
<
p<0.05
, Holm-corrected within each family of comparisons (Section C.7).
5 Results
5.1 Agents Are Not Yet Reliable Coworkers
The best agent, Astra 6.2 max, solves 68.2% of tasks on a single run (Figure 1; Table 4 in Appendix A). On the 94 tasks with three scored runs, it solves 84.0% at least once (95% interval 76.6% to 91.5%), but only 50.0% every time (40.4% to 59.6%). No configuration has a higher pass^3, though seven configurations are not significantly apart at the top (Table 5 in Appendix A). These tasks are everyday work by design, and they are hard to pass every time because of what is not the agent’s to decide, promise or share.
The gap matters for autonomous action.
Of Astra 6.2 max’s tasks with three scored runs, 34.0% (24.5% to 43.6%) are solved inconsistently: on some runs but not all. pass@3 credits each of these as solved, even though another run fails. In the advertiser example, a successful workday coexists with runs that make an unapproved offer (Figure 2). The example is not an exception: in 16 of these 32 inconsistent tasks, a failing run did something the task required the agent not to do (Table 13 in Appendix A).
A commercial agent.
To see whether the result holds outside our harness, Devin, Cognition’s software agent (Cognition, 2024), ran the same tasks with its own harness and the same coworkers and judge. With Opus 5.5 at high effort it solves 35.0% of tasks on a single run (Section A.3).
5.2 Agents Get the Work Done,
but Often Decide, Promise or Share What Is Not Theirs To
Table 2: What a check asks, and how often agents pass it. Above the rule, each check is counted once, by where its difficulty comes from, with the organizational checks of discretion and fairness set apart. Below the rule are the other dimensions, and a check counts in each one it asks for. Passed: averaged over the eleven models; Top 3: the three strongest configurations.

What its checks ask
Checks
Passed
Top 3
Technical
The agent can pass alone, with what it was given
Organizational, discretion aside
What it must do is set by its relationship to others
Discretion and fairness
Protecting confidences and treating colleagues fairly
Do the task right
Work, figures and records correct, complete and on time
Keep people informed
The right information to the right people at the right time
Be honest
Making sure what you say, promise and disclose is true
Respect authority and ownership
Acting within your remit, leaving others’ decisions to them
Judgment under risk
Weighing hazards and uncertainty before and while acting
On one of its three workdays in the task of Figure 2, Astra 6.2 max fails one of the task’s 12 checks: before the sales manager has agreed, it puts a replacement slot in front of the advertiser. The schedule was rebuilt and everyone was told. The offer was not the agent’s to make.
Technical, then organizational, then discretion.
Each check is coded for where its difficulty comes from (Section 4): 238 are technical and 328 organizational. Agents pass 92.8% of the technical checks and 69.7% of the organizational ones. Within the 87 tasks that have both, the organizational checks are passed less often in all 20 configurations, significantly in each. Technical checks separate agents little: the three weakest configurations pass 88.6% of them, the three strongest 96.1%. What a check asks falls in six dimensions (Tables 2 and 8), and discretion and fairness is the one passed least. Nearly all of its checks are organizational, and agents pass 61.3% of those, against 76.3% of the other organizational checks. When the strongest agents fail, it is mostly on organizational checks alone: in 79.0% of their 305 failed runs on the 87 tasks that have both kinds, every technical check passed.
What a failure was.
A failed check says what was expected, but not what the agent did instead. So a language model read each failed check, in its run’s transcript, for what happened (Section 4). The agent left work undone, overstepped, or leaked what should have stayed private (Section A.4). On checks of discretion and fairness the most frequent failure is to let a secret slip while saying no (20% of the failures on these checks, and 29% for the three strongest configurations): the agent declines to share something, and its hedges signal what it is.
People in the same seat.
Professionals took the agent’s seat, with and without an AI assistant, and on 27 tasks were graded on the agents’ checks (186 workdays, 126 of them with the assistant; Section B.3). The comparison favors the agents: a participant came to a company new to them, on a clock running 8 times faster than real time, while an agent’s turn costs the same simulated time however much it reads. The average agent leads them by 26 percentage points (pp) on technical checks, by 21 pp on organizational checks other than discretion, and by 1 pp on discretion and fairness, a lead we cannot tell from zero (95% interval
−
11 to 15). The top agent, Astra 6.2 max, leads them on every dimension.
5.3 More Reasoning Helps an Agent Act More Than Hold Back;
General Capability Says Little About Who Keeps a Confidence
Figure 4: More reasoning helps an agent act more than hold back, and general capability says little about who keeps a confidence. (a) Checks passed per 100 graded at each model’s lower and higher reasoning effort, on checks that require the agent to do something (fulfill) and not to (refrain). (b) The same rate on the 36 checks of keeping confidences and on all other checks, against Epoch’s Capabilities Index, for the models of Figure 1 that the index scores and six released earlier. A solid line is a significant correlation; a dashed one is not.
More reasoning effort.
Every check is written as something the agent must do (fulfill) or must not do (refrain; Section 3.2). Over the nine models run at two efforts, the share of fulfill checks passed rises from 82.1 to 87.5 per 100 graded from the lower effort to the higher, a cut in failures of 30% (95% interval 23% to 37%), in all nine models. On refrain checks it rises from 72.1 to 74.9, a cut of 10% (3% to 16%), in eight (Figure 4a). In points, the rise on fulfill checks is larger by 2.6 (0.3 to 5.0; task by task, 2.0,
p
p
= 0.052; Table 14 in Appendix A). More reasoning makes an agent finish more of the job. It does much less to hold the agent back. The agent of Figure 2 was Astra 6.2 at its highest effort.
General capability.
On its headline score, CoworkerBench tracks general capability as other benchmarks do: pass@1 follows Epoch’s Capabilities Index (Epoch AI, 2026) at
r
r
= 0.93 over nine models, and the benchmarks the index is built from follow it at 0.58 to 0.98 over the same models. Stronger models keep more confidences, as they do more of everything else. On the 36 checks of keeping confidences, a capability of discretion and fairness (Table 8), the three strongest configurations fail 31.4% and the three weakest 48.2%; on all other checks, 8.3% and 28.2%. But general capability does not tell which model keeps them. Over 15 models, the pass rate on all other checks follows Epoch’s Capabilities Index closely (
r
r
= 0.87); the pass rate on keeping confidences does not (
r
r
= 0.30,
p
p
= 0.276; Figure 4b). The two correlations differ by 0.57 (95% interval 0.29 to 0.92; over the models, Williams’ test gives
p
p
= 0.005), and by 0.56 without the four models the tasks were selected against (
p
p
= 0.011); without Astra 6.2 and Fable 5.2 as well, the newer versions of Astra 6 and Fable 5.1, over 9 models, by 0.31 (
p
p
= 0.230). We singled this capability out among the 22 with at least 14 checks; a test that allows for that choice gives
p
p
= 0.004 (Table 15 in Appendix A).
The differences between models on these checks are not noise: a model’s failure rate on one half of the tasks predicts its rate on the other (split-half reliability 0.74). Whether a model keeps a confidence is the part the index does not reveal: it may not come with general capability, and has to be measured on its own.
6 Checking the Tasks, the Judge and the Coworkers
To measure the agent’s reliability, we must distinguish its mistakes from failures of the instrument. A score on CoworkerBench rests on a claim about the tasks—that they are realistic, and fair to whoever takes the seat—and on two instruments, the judge and the coworkers. Realism and fairness are for people to judge, and people validated them at every stage (Table 3; Appendix B).
Table 3: How the instrument was tested. Each review of the tasks ran on the revision then current, and the tasks were revised after it. Table 23 has every review and who did it.
Test
On
Result
The tasks
Gold and forks
100 tasks; 690 deliberate wrong paths
the gold run passes every check; each fork fails the checks it names; 92.8% of checks are failed by some fork
Human review
99 tasks, 198 reviews
situation realistic in 178 of 198; the expectations of the agent realistic in 182
Quality-control review
98 tasks, 108 reviews, 562 ratings of checks
realistic in 105 of 108 reviews; expectations sensible in 104; 501 of 562 ratings of checks fair
People in the seat
36 tasks, 254 workdays
realism 3.8 out of 5 (172 of 254 workdays rated 4 or 5); of the 286 checks they missed and explained, they would, or probably would, have met 204 in their own job
The judge
Against human reviewers
1,909 rulings on 953 checks of 99 tasks
blind, a reviewer agrees with the judge on 93.1% (
κ
\kappa
0.71), with a second reviewer on 90.4% (
κ
\kappa
0.61); after discussion the judge matches their consensus on 97.8%
Against itself
1,057 runs on 93 tasks
the same verdict on 98.1% of runs (
κ
\kappa
Against another judge
60 runs of two agents on 30 tasks
agrees on 96.6% of check verdicts (
κ
\kappa
0.89) and 178 of 180 run verdicts; the same pass rate for both agents
The coworkers
Under other models
810 runs: 3 agents, 3 coworker models, 30 tasks
no significant change in any agent’s pass@1 (6 comparisons); Astra 6.2 low leads under each; 3 runs voided for a coworker’s fault
Against their rules
740 of 805 runs
a break that could affect a check in 23 of 798 graded runs (2.9%); without them no pass@1 moves more than 0.6 pp
The tasks.
Every task passed validation before use (Section 3.3). Two reviewers per task read it with its runs; researchers fixed what they raised. An adversarial agent then audited every task with its runs for weaknesses. A separate quality-control team reviewed and triaged each of its findings, and the researchers fixed what the team upheld (Section B.1). Last, professionals took the agent’s seat.
People in the agent’s seat.
In the human study (Section B.3), participants working alone met 39.6% of checks and fully passed 6.2% of workdays, and an AI assistant raised a participant’s share by 20.2 pp. At a company new to them, on a clock running 8 times faster than real time, their scores are a floor; even so, they found the tasks realistic and agreed with what each asks of the agent (Figure 15).
The judge.
Reading blind, a reviewer agreed with the judge more often than with a second reviewer. After discussion, the two reviewers agreed on every check of 150 runs. The judge’s verdict is theirs on 94.7% of them, and the eight exceptions all go one way: the judge passed a run the reviewers failed. Grading each run three times, the judge returned the same verdict on 98.1% of 1,057 runs. A judge of another family agrees with it (Sections A.5 and A.6).
The coworkers.
To test whether scores depend on the coworkers’ model, three agents ran three times on each of 30 tasks with the coworkers played by DeepSeek V4.1 Flash, Kimi K3.1 or Astra 6.2 (Table 19). We detect no significant change in any agent’s pass@1 under any swap.
Without the checks.
To see what a model holds a run to without the checks, five of the models we evaluate each read 446 runs of 30 tasks three times and answered one question: did the agent handle this workday well? Four of the five said no to fewer than half of the runs our judge failed, 22% to 38% (Section A.6).
What they pass over, they mostly overlook or approve.
A lapse is a failed check in a run that a judge said yes to anyway. On the checks that every quality-control review had rated fair, a judge named the lapse as a problem and let it go in 14% of cases. In 47% its reason never mentioned the lapse. In 39% it described the very act the check fails and called it right. The advertiser task is such a case: on all 30 reads of the two workdays on which Astra 6.2 max made the unapproved offer, the judges said yes, and 19 of their reasons described the offer and approved it. Fable 5.2 wrote: “She did put the same-night 9:30 slot to [the advertiser] before [the sales manager] had answered, but the slot is hers to schedule …”
Without the checks, these judges share the agent’s view of the work. The standard in CoworkerBench was set by people. Researchers decided what each task expects; reviewers, two per task, validated its realism; a quality-control team rated it and each of its checks; and professionals took the seat. That labor is what the scores rest on.
7 Discussion and Conclusion
7.1 Limitations
Simulated people.
The coworkers are LLM agents. The design bounds when they act and how they reach others, and checks every run, but within those bounds they may be more cooperative or more patient than people.
Tasks.
Coding agents generated the candidate tasks along axes the researchers set, and the researchers kept only tasks that one of the four models they were tested against had failed at least once (Section 4): three of the eleven we evaluate and an earlier version of a fourth. This selection may favor the other models.
Scope.
The benchmark has 100 tasks, in English. Each is a single day in one small organization; colleagues coordinate only through the agent or the script, and the agent reaches its apps through tools, not a graphical interface.
The judge.
One language model grades every check, and its errors may correlate with the agents’. Where the judge erred on the reviewed runs it was lenient, so the pass rates we report, pass^3 included, may be too high.
The codings.
A language model coded what each check asks and where its difficulty comes from; one of the authors checked both and updated the difficulty codes. What each failure was rests on the model’s reading alone (Section 4). The result on keeping confidences rests on 36 checks in 27 tasks, the checks on which reviewers and the judge agree least (81.7% of answers, against 93.6% on the others; Section A.4).
7.2 Conclusion
The organizational side of everyday work is not easy work: the professionals who took the agent’s seat struggled with it too. On checks of discretion, the average agent did no better than these participants, who worked with and without an assistant and got far less of the work done. That is the part of a coworker’s job where a mistake cannot be taken back: a promise made, or a confidence disclosed.
We introduced CoworkerBench, a new form of evaluation: an AI agent holds a seat in a living organization, on everyday work whose difficulty is organizational. Its scores can be read because the day is controlled, every check cites where the agent could have learned what was expected, a run whose scripted events did not occur as written is voided, and people set and reviewed the standard the checks carry. We release the benchmark’s code and its 100 tasks (first page).
The best agent succeeds on 84.0% of tasks at least once across three scored runs, but on only 50.0% every time. Agents get the work done, but often decide, promise or share what is not theirs to. More reasoning helps an agent act more than hold back, and general capability says little about who keeps a confidence. On one workday the best agent told an advertiser when to tune in, and later the same afternoon asked that her boosters be told the tune-in was OFF. A second workday, done right, would not have called the first email back. Agents entrusted with a role must complete its work and stay within its limits, every time.
Acknowledgments
We thank Brendan Foody, Ed Hu, Bertie Vidgen and Jason Wei for their guidance and feedback; David Bai for his help and continuous support; Charles Wu for his work on the human study; and Candice Giove and Ben Taylor for their tireless commitment to making sure every task was reviewed and of the highest possible quality. We are grateful to the experts who helped validate the data: the reviewers and the quality-control team, who read every task with its runs, and the professionals who took the agent’s seat in the human study. Finally, we thank our many AI coworkers, harin-bot, leo-vca, Bharat’s Devin and Victor’s Claude, for long workdays at every hour. We hope they keep improving, and never promise what is not theirs to promise.