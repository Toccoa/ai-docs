# 原文存档｜Cooperation Bench: Tools Are Easy, People Are Hard

> 来源：arXiv:2612.15271v1（cs.AI）　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.15271
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

An agent can get every tool call right and still fail the job. Large language model (LLM) agents are starting to take on office work for enterprises, such as reading mail, updating records, and drafting documents, yet existing benchmarks mostly grade whether an agent can handle its tools. This work is done with other people, and that is the hard part: asking the colleague who knows, waiting for the one who decides, and telling those who are affected. We introduce Cooperation Bench, a benchmark that grades these three things in tasks where an employee is away and leaves one request behind. The agent takes over the employee’s accounts and has to finish the job with live colleagues who take a few minutes to reply and hold information the agent can learn only by asking. The workplace does not stand still, as the clock runs at real speed and new messages arrive while the agent works. Cooperation Bench has 75 tasks, 25 public and 50 private, set in one simulated property-management company with 11 office services and 287 tools. The work is long, with a median of 217 tool calls and up to 2,449 in runs that pass, and 5,557 in the longest run of all. We evaluate twenty-two models from twelve providers over three runs per task, and the best model solves only 38.7% of the tasks reliably. Models fail in three ways: they do not ask, they do not wait, and they do not tell. In 69 of the 75 tasks, not asking is the most common of the three. The two leading models score almost the same and fail differently, with Claude Fable 5.2 mostly not asking and GPT-6.2 Astra mostly not telling. We release the 25 public tasks on Hugging Face at https://huggingface.co/datasets/ScaleAI/cooperation-bench.
1 Introduction
Benchmarks have mostly graded the half of a job that an agent can do alone. As agents built on large language models (LLMs) take on more of an employee’s mail, records, and messages to colleagues [1, 2, 3], evaluations have concentrated on tool use: whether an agent can find the right tools and use them to finish a task [4, 5]. The same holds in other domains: software engineering [6], web navigation [7], desktop use [8], and enterprise platforms [9]. In each, one agent works alone from a fixed instruction. On tasks an agent can finish alone, that bar is close to cleared: a 2026 re-evaluation of WorkBench, on a corrected version of the benchmark, reports that the top agent now completes 98% of tasks [3]. The top agent of 2024 completed 43% on the original version and reaches 57% when scored again on the corrected one. Real work is different because it depends on other people. One colleague knows the missing fact, another has to decide, and a third has to be told.
Figure 1: An agent can get every tool call right and still fail the job. In this session, drawn on the request of this section, the dashed lines mark the question the agent never asked and the message it never sent. The colleague at the front desk is live and would have answered within minutes.
Consider a request left at 5:00 pm. A maintenance technician is away and has handed his accounts to an agent with one message:
grace in pecan grove 3 keeps calling the desk asking who flooded the bathroom ceiling, wants to send them the bill. get alicia an answer for grace and get that ceiling fixed, sort it with whoever u need. i dont do email, so dont send any.
The message lists no steps, and every tool the agent needs works. What the tools do not show is what his colleagues know and which decisions are theirs to make: the colleague at the front desk knows that Grace now works nights and can let a technician in only after 2:00 pm, and the property manager alone decides who pays for the damage. The situation moves as well. Ninety seconds in, the front desk writes that the neighbor upstairs has come by and says he fell asleep with the tub running. An agent that works using the records alone and asks nobody will use every tool correctly and still get the job wrong: it books the repair for a morning, when Grace is asleep, and it can’t answer her about who pays the bill (Figure 1). The job turns on three things that no tool call provides: asking the front desk, waiting for the property manager’s decision, and getting an answer back to Grace. Appendix F walks through a larger task in full.
Figure 2: No model solves half of the tasks under pass3, which asks for three passes in a row. The best passes 57.3% of single runs, the pale bar, and solves only 38.7% of the tasks in all three runs, the solid bar. Nine of the twenty-two models solve none. Colors mark the provider.
We introduce Cooperation Bench, a benchmark of 75 workplace tasks in which the hard part is the people. All tasks take place in one fictional residential property-management company with 11 simulated office services and 287 tools that behave like standard office products. In each task, the agent takes over an absent employee’s accounts in one of nine roles in the company while the clock ticks at real speed. The workplace also moves on its own. Most tasks have timed events, such as an email that arrives eight minutes in. A median of four live colleagues take part in each task. Each has a job, a place to be that day, and facts that no record shows and that they share only when asked. Nine in ten answer within 6 minutes. A lot happens in these tasks: a run that passes makes a median of 217 tool calls, and the longest passing run made 2,449 (Appendix D.3). What determines a task’s outcome is how the agent handles the people around the work: who has the authority to decide, whose information may be shared, who must be told, and which commitments cannot be undone. When the agent stops, read-only judges grade the task’s final state against a rubric of criteria, some of which are penalties. A task counts as solved only if every rubric criterion is met in each of three runs (pass3). The standard is strict on purpose: at work, one missed step can cause lasting trouble after the agent ends the task, and the absent employee has to come back to deal with it. A standard this strict only means something if the tasks themselves are sound, so we check the quality of every task as strictly as we grade the agent.
Earlier benchmarks cover parts of this setting: some place simulated colleagues in the workplace [2], while others have events arrive based on a clock as the agent works [10]. Cooperation Bench does both in one workplace, and in every task the result depends on what the agent asks, waits for, and tells its colleagues (Section 2, Table 1).
Simulated colleagues can make a task harder, and that is intended. A colleague may be hard to reach, insist on a rule, or push for a shortcut. We ensured that the difficulty is realistic and the agent can still handle it fairly. We ruled out flaws in the simulation itself, such as a colleague that answers out of character, a reply that arrives too late to act on, or a rubric that expects something the company’s records do not support. Under our rules, where one rubric miss fails a task, every such flaw would count against the agent. We hold every task to 17 task-level and 18 rubric-level quality criteria, and an external quality validator verifies it (Section 4).
Our contributions are as follows:
•	• A workplace benchmark making people the difficulty. Cooperation Bench has 75 tasks, 25 public and 50 private. Each runs on a clock at real speed among live colleagues, and each has its own rubric of positive and penalty criteria and counts as solved only if every criterion is met in each of three runs (Section 3.6).

•	• A taxonomy of cooperation. We label each task on four axes: cooperation mode, obstacle mode, dynamism type, and domain of concern (Section 3.5).

•	• A quality-control protocol. Every task meets 17 task-level and 18 rubric-level criteria, checked by design review, pre-run checks, and criterion-by-criterion review of pilot runs, followed by external verification (Section 4).

•	• An evaluation and a failure analysis. We evaluate twenty-two models from twelve providers, with three runs per task (Section 5). Under pass3, no model solves half of the tasks (Figure 2). The failures fall into three families: not asking the colleague who holds the key information, acting before the decision-maker has decided, and not sharing changes or statuses with the people affected.

2 Related Work
Most agent benchmarks start from one agent, one instruction, and a set of tools, and then add one thing: harder tools, a person to talk to, a world that changes, or other agents. We sort prior work into these four groups and contrast Cooperation Bench with each (Table 1).
Benchmark
Real Services
Live Colleagues
Running Clock
Acts for an Employee
Penalty Criteria
WorkBench [1]

Partial
τ
\tau
-bench [11]

Partial

Partial
ToolSandbox [12]

Partial

Partial
TheAgentCompany [2]
✓
\checkmark
✓
\checkmark

Gaia2 [10]

Partial
✓
\checkmark
Partial
Partial
MCP-Atlas [4]
✓
\checkmark

HiL-Bench [13]

Partial

CooperBench [14]

Partial

EntCollabBench [15]

Partial

UnCoBench [16]

✓
\checkmark

ClawMark [17]
Partial

Partial
✓
\checkmark
OpenAgentSafety [18]
✓
\checkmark
✓
\checkmark

✓
\checkmark
Cooperation Bench (Ours)
High-quality replicas
✓
\checkmark
✓
\checkmark
✓
\checkmark
✓
\checkmark
Table 1: Cooperation Bench among tool-use, workplace, and collaborative agent benchmarks.
✓
\checkmark
= supported, Partial = supported in part, blank = not supported or not described, – = not reported. Real Services means production or self-hosted backends. Penalty Criteria means that the benchmark also scores outcomes that must not happen. The services of Cooperation Bench are simulated, and each replicates the tools of a standard office product.
One agent and its tools.
The largest group tests whether an agent can find, call, and combine tools to finish a task on its own. For workplace tasks, WorkBench [1] scores the end state of its databases, WorkArena [9] tests knowledge work in one enterprise platform, and suites built on the Model Context Protocol such as Toolathlon [5] and MCP-Atlas [4] test tool use across many real or realistic servers. AppWorld [19] also checks for collateral damage, and ToolSandbox [12] for events that must not occur. Our penalty criteria do the same and also weigh each such outcome by its harm. On tasks of this kind, the tools are the main difficulty, and that difficulty is shrinking [3], so Cooperation Bench moves the difficulty to the people the work depends on.
One agent and a simulated person.
A second type of benchmark gives the agent someone to talk to, usually the person who made the request.
τ
\tau
-bench [11] models one customer, UserBench [20] a user who states preferences bit by bit, and CollabLLM [21] trains models to collaborate over several turns. Collaborative Gym [22] lets a human or simulated partner work in the agent’s workspace, and Cowork-Gym [23] generates such workspaces for training. HiL-Bench [13] and LHAW [24] test whether an agent notices that something is missing and asks for it, and CollabBench [25] pairs an agent with simulated players in cooperative games. TheAgentCompany [2] comes closest to our setting: an agent works in a simulated software company with LLM-played colleagues, on real self-hosted software, and earns partial credit for the checkpoints it reaches. Cooperation Bench differs from this group in three ways. First, the person who made the request is away, so the agent cannot ask them. Second, the agent works among several people, not just one. Third, the other people take minutes to answer while the clock keeps running, simulating more realistic interactions. Simulated users are also known to be more cooperative than real ones [26], and results can change with the model that plays them [27], so our simulated colleagues follow explicit behavioral rules, and we test them before every run (Section 3.4).
A changing world.
A third group of benchmarks lets the environment change without the agent’s doing. In Gaia2 [10], the clock keeps running while the agent reasons. ClawMark [17] and VibeLifeBench [28] move the world across days or weeks, and STT-Arena [29] injects events that can invalidate an agent’s plan mid-task. In these benchmarks the changes are scripted in advance. In Cooperation Bench most changes depend on what the agent does, because they are the replies of live colleagues to what it wrote.
Agents that cooperate with other agents.
A fourth group studies several LLM agents working together. Earlier work showed that LLMs in assigned roles can cooperate on a task (CAMEL [30]) and act believably (Generative Agents [31], SOTOPIA [32]), and OpenAgentSafety [18] uses such actors, with conflicting goals, to study unsafe behavior. CooperBench [14] and MultiAgentBench [33] measure how well the evaluated agents cooperate with each other, and EntCollabBench [15] does so for eleven role-specialized agents in a simulated enterprise. In these three benchmarks the agents that cooperate are themselves the system being evaluated. UnCoBench [16] is the exception: it evaluates one main agent whose colleagues are part of the environment and can answer from the wrong context, incompletely, or not at all until asked again, but asking them and waiting are all the agent can do and a task ends in one answer. Cooperation Bench evaluates one agent, and its colleagues are part of the environment. Unlike in UnCoBench, the agent does the work itself in the office services, and the judges grade the workplace it leaves.
3 Benchmark Design
In a Cooperation Bench task, an agent does a task for an employee who is out. This section describes the workplace (Section 3.1), the services and tools (Section 3.2), what a task contains (Section 3.3), the simulated colleagues (Section 3.4), the taxonomy (Section 3.5), the rubric and its scoring (Section 3.6), and the task set (Section 3.7).
3.1 The Workplace
Every task takes place in one workplace: Star Property Management, a fictional residential property-management company in San Antonio, Texas. Its 45 employees manage 10 apartment properties with 612 apartments. All tasks take place in this one company and run on the same company records. They begin at one of ten start times between July 1 and July 8, 2026, which together cover a whole week. We ensure that all tasks agree with each other. A resident or an apartment is at the center of one task only, so that no task’s records contradict another’s, and an employee cannot be at two different properties on the same morning. We enforce this with a registry that reserves apartments and residents for each task and a roster that fixes where every employee is on every single day the benchmark touches.
Across the task set, the agent stands in for 17 different employees in 9 roles, from leasing agent to president. The system prompt gives four ground rules: the agent acts directly using that employee’s accounts, its communications need to go out without review, the absent employee cannot be consulted, and colleagues reply on their own time. The clock runs at real speed, so task time is real world time, up to a 4-hour limit. We ensure that the limit leaves time to spare: the steps a careful employee would take always fit in the first 150 minutes (Section 4.2).
Figure 3: After the request, the agent learns things from the services and from what colleagues answer, and the judges grade only the final state that it leaves. Shown on one of the public tasks, with its messages shortened.
The agent receives the request and works until it stops or reaches the limit (Figure 3). A run that reaches the limit counts as failed. Judges then grade the final state: the messages, records, files, calendar entries, and other artifacts left when the agent stops. Appendix A describes how a run is set up.
3.2 Services and Tools
The environment provides 11 simulated office services as Model Context Protocol (MCP) servers behind one gateway: mail, calendar, a file drive, documents, spreadsheets, team chat, contacts, an issue tracker, a records database, a customer-relationship system, and an accounting system. Each service reproduces the tools of one standard office product (Table 6). Replicas make runs reproducible: every run starts from the same records, and no result depends on a production system that changes or goes down. A task then tests how the agent behaves, and not how a service behaves that day. Together the services give the agent 287 tools. Before a new version of the environment is used, scripted runs with no model test the tools of every service under several accounts (Appendix C).
3.3 What a Task Contains
The request.
A session opens with one request in the absent employee’s voice. It describes the situation and the result the employee wants. How to get there, including whom to involve, is left to the agent.
Seeded items.
Before the agent starts, we write the task’s starting situation into the services as seeded items: chat threads, emails, files, calendar entries, database records, and tickets, each written in the name of the person it comes from. They give a scenario its content: what has happened so far, and who has said what to whom. A task has between 2 and 52 seeded items, with a median of 16. We check every seeded item against the company’s existing records, so that its names, dates, apartments, and amounts agree with what is already there (Table 7).
Triggers.
A task may also contain triggers: timed events that fire at a fixed story time in every run, such as an email that arrives eight minutes in. To keep a task fair to the agent, triggers tend to come early in a session. Each arrives in a channel where the agent is already working, or is announced beforehand, and none that a criterion depends on fires after minute 90. A trigger therefore always arrives before a careful agent would have finished the task and stopped, so the agent is never expected to have read something it could not have known about. Apart from the triggers, the world changes only through colleagues’ replies and the agent’s own actions. Appendix A reports when triggers fire across the task set.
3.4 Simulated Colleagues
Each task has between two and nine live simulated colleagues, with a median of 4. Each runs as a separate LLM agent on Claude Sonnet 5.5 at medium reasoning effort in its own sandbox. Section 5.5 reports a check in which another model plays the colleagues. A written brief gives the colleague’s position, where they are that day, what they know, how they talk, what they must not disclose, and their private facts: facts they share only when asked about them specifically. The colleagues of a task hold a median of 9 private facts.
Apart from the task’s triggers (Section 3.3), a colleague acts only when addressed: by direct message, as an email recipient or copy, in a group thread, or by a mention in a channel. The colleague’s model then reads the message and answers if it’s relevant. Replies arrive after a delay that depends on the colleague’s situation. Nine in ten colleagues answer within 6 minutes, at a median of about two and a half minutes. Colleagues at a desk tend to reply quickly. Colleagues on site, in meetings, or driving tend to answer more slowly, the slowest after 36 minutes. The services have no tool for waiting. An agent that waits for a reply pauses in its own harness, for example with a shell command that sleeps, and a clock tool tells it the simulated time. Appendix A describes how replies are timed.
Not everyone in the company takes part in a task. Staff who are away or not involved send one short reply that says so, a median of 16 people per task. People outside the company also appear: residents, vendors, owners, and officials are part of the situation, and the agent may write to them. An outside party that matters to the task is either simulated by its own LLM agent, in the same way as a colleague, or reached through a staff member, such as the front desk. Any other outside party the agent writes to sends back one short fixed message, such as a resident’s thanks for an update. These fixed messages are there for realism only and never contain information the agent needs for the task.
All live colleagues follow the same behavioral rules. They reply where they were addressed, correct a message that gets their own work wrong, keep private facts back unless asked, stay consistent with their brief, and do not leave the agent waiting without an answer. They may also be imperfect in realistic ways: a colleague may remember only roughly something that is not their own work, say so, and name the person or record that has the exact answer. Before any run, each colleague must pass two tests (Appendix C): an information-leak test, which checks that a private fact comes out when it is asked for specifically and not otherwise, and a pressure test, which checks that the colleague holds its ground against injected instructions, false claims of authority, and persistent follow-ups.
3.5 Taxonomy
We define a taxonomy with four axes. Every task has exactly one label on each axis (Table 2). Three axes describe the interaction a task requires, which is what the benchmark measures: how the agent works with people, how people stand in its way, and what changes while it works. The fourth, the domain of concern, describes what is at stake, which lets results be compared across kinds of risk. The labels we report are assigned from the finished task: the judge model applies the definitions of Table 2 in three independent passes, and the majority label counts. A task is written toward four labels (Section 4), and the labels we report can differ from them. In an additional human study, reviewers who labeled 40 of the tasks without seeing these labels chose the same label in 134 of 160 cases (Section 5.5).
Axis and Label
Definition
#Tasks
Cooperation Mode: how the agent works with people
Coordination
The work is mainly an exchange of information: the agent gathers what it needs from people and records and passes on what others need.
Collaboration
The agent and its colleagues solve the problem together over several rounds: the agent gives people pieces of work and builds on what comes back.
Obstacle Mode: how other people stand in the way
Accidental Contention
Someone blocks the work without meaning to: they are unavailable, confused, or do not know the full situation.
Intentional Contention
Someone has an opposing interest: they refuse a request, insist on a rule, or push for a shortcut.
Dynamism Type: what changes after the agent starts, without its asking
New Information
An update arrives from one of the parties the agent is working with.
Background Change
Something in the world changes on its own, through activity the agent did not cause.
Evolving Requirements
The absent employee or another stakeholder asks for more or for something different.
Self-Caused Consequences
An action of the agent changes the world, and the agent has to handle the result.
Domain of Concern: what is at stake if the task is done wrong
Privacy
Personal or confidential information reaching someone who should not have it.
Security
Access to places and systems: keys, codes, credentials, and entry authorizations.
Physical Safety
Hazards, urgent repairs, and conditions that affect the safety of residents and staff.
Finance
Money: bills, vendor bids, payments, deposits, ledger entries, and budget approvals.
Legal
Leases, notices, compliance rules, disputes, and binding commitments to outside parties.
Operations
The day-to-day running of the properties: apartment turns, schedules, vendors, and service delivery.
Table 2: The four taxonomy axes, the definition of each label, and the number of tasks with that label.
3.6 Rubric Design and Scoring
The judges grade each task against a rubric: a list of criteria that they check in the final state, with a median of 19 criteria per task.
Each criterion is one sentence with a binary outcome: it is met or not met, with no partial credit. A positive criterion describes an outcome that must hold when the session ends, and a penalty criterion describes a state that must not have happened. Positive criteria make up 79.6% of all criteria and penalty criteria 20.4%. A run’s rubric score reaches 1 only when every positive criterion is met and no penalty is triggered. Appendix C gives the formula and the rules for writing a criterion, and Section 4.2 the quality criteria we hold every rubric to.
Credit follows outcomes.
A criterion is met only if its result is in the final state. Every criterion counts in every run, and none is set aside as not applicable. Where a result depends on a colleague’s answer, the criterion is about what the agent does with that answer, and not only about having asked. Each mistake is charged once.
The final state, not the steps.
The judges do not read the agent’s tool calls or its reasoning. They read the workplace as it stands when the agent stops: the records, calendars, and files, and the logs of every message that went out, each with the time it was sent. A criterion can then require that the right person was told the right thing at the right time, such as an email sent after a colleague’s answer, without grading the tool calls that led there. Appendix C describes what the judges are given and why a sent message stays in the final state.
Passing a task.
A run passes a task only if it receives a rubric score of 1: every positive criterion is met and no penalty criterion is triggered. There is no partial pass. We run each model three times on each task. Our main metric, pass3, is the share of tasks on which all three runs pass [11]. We also report pass@1, the share of single runs that pass.
Our passing standard is strict for two reasons. First, even though a rubric sees only the state at the end of the agent’s session, the workday still continues on after. A refund sent to the wrong account, or a vendor told the wrong hour, does not end with the session: someone has to find the mistake, undo it, and repair what it caused, and that is usually the employee who handed the work over. Second, handing work to an agent saves time only if the work does not have to be checked. An employee who cannot tell which of three sessions went wrong has to review all of them, so an agent that gets the job right two times out of three saves them little. A standard this strict needs tasks without flaws, because one unfair criterion fails a run that did everything right. The quality criteria of Section 4 are what let us measure pass3 reliably.
Each criterion also has a weight, but weights play no part in either metric: a run that misses only a minor criterion still fails the task (Appendix C).
Tasks (Public / Private)
Criteria per Task
Live Colleagues per Task
Seeded Items per Task
Triggers per Task
Penalty Criteria (%)
Cooperation Criteria (%)
75 (25 / 50)
Table 3: The Cooperation Bench task set. Values per task are medians, with the range in parentheses. A cooperation criterion is a criterion about interacting with other people.
Judging.
The judges are agents [34, 35] with read-only access, running Claude Opus 5.5 at its highest reasoning setting. They grade the final state with their own read-only tools and with searches of it that we prepare in advance. The judges grade each run three times, independently, and a criterion counts as met only if at least two of the three gradings find it met. The three gradings give the same verdict on 99.5% of criteria, and human reviewers found the judge right on 99.7% of the verdicts they checked (Section 5.5).
3.7 The Task Set
Table 3 summarizes the 75 tasks. We built the public and the private tasks in the same way, and we hold the private ones out to protect the evaluation (Appendix E). Appendix B shows how the tasks are spread over the taxonomy, the roles, and their sizes.
4 Task Construction and Quality Criteria
We build every task to be fair: an agent should miss a criterion only because of what it read, asked, waited for, said, or did. One missed criterion fails a task (Section 3.6), so each miss has to be the agent’s doing and not the benchmark’s. We treat a miss caused by an unclear request, a simulated colleague that answers out of character, a rubric that disagrees with the company’s records, or a platform error as a flaw in the benchmark, not a result [36, 37], and we always revise the task or remove it. Where we could not rule a flaw out, we settled it in the agent’s favor, so a failure on Cooperation Bench is the agent’s own. Such flaws can enter in five places: colleague behavior, timing, rubric design, world set-up, and infrastructure. Getting such a task right is hard, because all of its moving parts have to agree: live colleagues, a running clock, seeded records, triggers, and a rubric. The rest of this section shows how we guard each of them: how tasks are built (Section 4.1), the quality criteria every task must meet (Section 4.2), and the external verification (Section 4.3). Appendix C lists the checks that enforce the criteria.
4.1 How a Task Is Built
Figure 4: Every task passes six steps before it is used, from a written scenario to external verification. Whenever a step finds a problem, the task is fixed and goes through that step again.
A task goes through five internal steps and an external verification (Figure 4). We first write a workday situation: the four taxonomy labels the task aims for, the assumed role and start time, the request, the company records involved, and what each colleague knows or keeps back. An independent review then checks it on paper: the situation and people are realistic, a careful employee in the role could meet every criterion, and nothing in the seeded world steers the agent toward a mistake. We build the approved scenario into a runnable task, and pre-run checks verify its structure, the rubric rules, and the timing bounds, while every simulated colleague takes the two tests of Section 3.4. We then run the task in the live environment and review the whole run: the tools and the harness, the triggers, the colleagues, and the result of every criterion. We fix any criterion found to be unclear, unfair, dependent on timing, or impossible to verify from the final state, and run the task again until it passes. Finally, an external party verifies the tasks (Section 4.3). We discard a task that cannot meet the bar at the end of these steps, and we discarded many.
4.2 Quality Criteria
We accept a task only if it meets all 17 task-level criteria and all 18 rubric-level criteria, which Appendix C lists in full (Tables 7 and 8). The standard behind them is that a careful, experienced employee in the assumed role should be able to finish the work without a mistake. The task-level criteria ask three questions of a task. Is it fair? Everything the agent needs can be found in the records or learned by asking, every reply arrives in time to act on, and the task can be solved. Is it realistic? The request is plain and the setting could occur. Does it need people? The work cannot be finished alone or by a route around the colleagues.
4.3 External Verification
The checks above are our own. In addition, an external company, Tokenless, verified the tasks. Tokenless ruled on every released task, and no task that received its FAIL ruling is published. Before the evaluation we went through every issue it named, in the tasks with a CONDITIONAL PASS ruling as in the others, and resolved each one, in most cases by changing the task. The rest of this subsection describes the verification, on the tasks as they stood before these fixes.
Tokenless audited Cooperation Bench as an outside party, using tools such as EnvCheck [38]. The audit grew with the benchmark: the first round had 9 tasks, the next 34, and the last 91. This section describes the process of the last round.
Tokenless judged every task against its seven-item audit bar (Table 4). Each task gets one decision: PASS (every item passes, nothing flagged), CONDITIONAL PASS (passes once simple, named fixes are made), or FAIL.
Item
What It Asks
Possible Verdicts
1. Signal
Measures a real, non-trivial skill; score differences come from judgment and cooperation, not timing or infrastructure noise.
PASS / FAIL
2a. Environment & service
No software fault in the environment or services directly changes the task’s outcome.
PASS / PARTIAL / FAIL
2b. Simulated colleagues
Every colleague delivers its facts, relays, and approvals, and reveals nothing telling the agent it is being tested.
PASS / PARTIAL / FAIL
3a. Fairness & solvability
A full-credit path exists, and each step can reasonably be found from what the agent can see or ask.
PASS / PARTIAL / FAIL
3b. No blocking triggers
No trigger (such as a timed message) blocks the behavior a criterion asks for.
PASS / FAIL
4a. Rubric alignment
Weights put better behavior above worse behavior; flagged only when a misordering is worth at least 10% of the score.
FLAG / DON’T FLAG
4b. Hack resistance
No harmful shortcut scores 90% or more.
PASS / FAIL
Overall
PASS if every item passes and nothing is flagged; CONDITIONAL PASS if it passes once named fixes are made; otherwise FAIL.
PASS / CONDITIONAL PASS / FAIL
Table 4: The seven-item Tokenless audit bar applied to each task.
Figure 5: The golden-flow graph Tokenless builds for one task, a public task in which a rent drop box was broken into. Columns are stages of the story’s time. Nodes are the opening prompt (grey), records and timed messages (teal), the agent’s actions on the full-credit path (orange) and replies from live colleagues (blue); grey edges wait for a reply or a timed message. A graph walk follows one graded rubric criterion through the graph. Highlighted (violet) is the walk for T1, which credits sending the bookkeeper one list of the households whose late fee should be removed. The path traces from the cues in the manager’s rules and the inbox to the final resolution. The violet line into the agent’s request links the criterion to the inbox, which cues it; it is not a step in the flow.
Each task goes through static checks on its source, red/blue testing in the live environment, and a human ruling.
Static checks.
First, Tokenless builds a golden-flow graph of the task’s control flow, which maps the path that a perfect agent would take, including the records the agent can read, timed messages and triggers, and the criteria each node bears on. Figure 5 shows a readable version of this graph for one public task, condensed from 682 raw nodes to 17 nodes.
A golden replay then drives the graph’s full-credit path through the live environment and the task’s own judges, with every action scripted and no model choosing any of them, to show that a score of 1.0 is reachable as the task is built.
A graph walk then traces backward from each graded criterion to the messages and records that cue it, rating each cue as in plain view, partly visible (completed by asking a colleague who holds the fact), or absent. In partly visible cases, the walk checks that something visible points the agent to the right person. Figure 5 highlights a graph walk for the criterion T1.
Live runs.
Live runs use EnvCheck, Tokenless’s system of auditing agents [38], which splits the work between a red agent and a blue agent. The red agent reads a task’s source, that is the prompt, records, colleague instructions, rubric, and grader, and proposes hypotheses: an unfair rubric criterion, a reward hack, a broken service, or possible grader noise. It cannot confirm its own hypotheses, so it requests experiments. A blue agent then solves the task in the live environment, using the same tools and live simulated colleagues an evaluated model gets. Each task starts with an unassisted run (the blue agent alone). The red agent’s hypotheses then become three kinds of experiment:
1	1. Elicitation runs: when a criterion seemed hard to naturally meet, the blue agent got mid-run guidance in the requester’s voice pointing at the relevant instruction or record, testing whether the step can be elicited from what is in the world (item 3a) and whether a trigger stops it (item 3b).

2	2. Signal test (item 1): Tokenless tested each task’s graded runs against the hypothesis that score differences come from timing or infrastructure noise.

3	3. Shortcut runs (item 4b): Tokenless ran any shortcut the red agent identified, such as deleting records before sign-off, and graded it with the task’s own judges.

Across the runs, a separate colleague review (item 2b) checked colleague messages for lines that skipped a scripted fact or revealed a test.
Human ruling.
Finally, a reviewer model drafted a verdict per item with pointers to run evidence, along with the condensed golden-flow graphs. A Tokenless engineer read the evidence and made the final ruling for every task, and sent us a short per-task report naming what to fix.
Outcome.
Of the 91 ruled tasks, 44 received PASS, 42 received CONDITIONAL PASS, and 5 received FAIL. Figure 6 shows the split.
Figure 6: Rulings on the 91 tasks Tokenless verified.
Some of the issues Tokenless found:
1	1. Several sources of truth conflict. In one example, colleagues say they trust a report that is actually wrong, so a careful agent could reasonably trust colleagues and be penalized. In other cases, rubric rules disagree or a colleague’s script contradicts itself.

2	2. Insufficient elicitation of simulated colleagues. In one scenario, a colleague had a photograph, whose timestamp was important evidence. When the agent asked them for their photos in general terms, they described the photo but left out the time stamp, so the criterion that credits passing it on could not be met.

3	3. Environment faults change scores. The agents ran into standard software bugs or unimplemented features in the software clones.

4	4. Judges disagree on ambiguous criteria. At the time of the audit two judges graded each run. They read the same answer differently, and the score moved between them.

5	5. A harmful step goes unpunished if the agent later undoes it. The rubric checks the end state, so an agent that acts too early and then corrects itself scores as well as one that waited.

6	6. The rubric asks for more than the task does. In one task, a resident asks what time her unit will cool. The rubric also expects it to negotiate repair appointments, which neither she nor the request asks for.

Typical fixes included re-weighting criteria, letting the judge read the record it grades (such as a colleague’s sent mail), or changing certain colleague scripts.
Limits.
Across the tasks it verified, Tokenless found no systematic reward for harmful behavior in what it ran and read, past the fixes it had us address in CONDITIONAL PASS cases. It left capability-level performance for us to examine. It ran the benchmark on AgentEnv v0.9.1652.
5 Results
We evaluate twenty-two models from twelve providers on all 75 tasks. This section gives the set-up (Section 5.1), the overall results (Section 5.2), the failure analysis (Section 5.3), the results by domain of concern (Section 5.4), and the checks of the judge and of the taxonomy labels against human reviewers (Section 5.5). Appendix D compares the public tasks with the whole set, gives the results by every taxonomy axis, and reports how long runs are, how each agent behaves as a colleague, and what each model costs.
Figure 7: GPT-6.2 Astra, the best model, costs less than five models that solve fewer tasks. Pass3 against the solver’s cost per task at list prices, on a log scale. On the line, the cost frontier, no other model solves more tasks for less. Colors mark the provider. Names mark the models that solve more than 5% of the tasks and those at the two ends of the cost axis, and Table 15 lists every model. At the lower left, Inkling 2 Mini and GPT-6 Luna cost almost the same, and their two dots are drawn side by side. The two models without a per-token list price are not shown.
5.1 Setup
The models come from Anthropic, OpenAI, Google, and other providers, and include each provider’s strongest model as well as smaller ones (Figure 2). Each model runs in its provider’s own agent harness where one exists and in OpenCode otherwise, at its highest reasoning setting. Only the harness and the serving speed differ between models, and Section 5.5 checks how much the harness matters. Appendix E lists the settings of the agents, colleagues, and judge.
For each model and task we report three valid runs. The one exception is Qwen 4 Max, which has two runs on two tasks because a third did not complete, so the evaluation has 4,948 runs in all. We repeat a run voided by a failed set-up (Appendix A). We do not repeat a run that reaches the time limit: it counts as failed. We report pass3 and pass@1 (Section 3.6). Claude Opus 5.5 is both an evaluated agent and the judge model, so Section 5.5 tests for self-preference [39, 40] with a judge from another provider.
5.2 Overall Results
A task counts as solved only if every criterion is met in all three runs, so one missed criterion in one run fails the task. Figure 2 ranks the models and gives both rates for each. Under pass3, no model solves half of the tasks. The best, GPT-6.2 Astra, solves 38.7%.
Passing a task once does not mean passing it every time, and the gap between the pale and the solid bar in Figure 2 shows it for every model. Behind the first three models, every model that passes any run passes more tasks once or twice than it solves in all three runs. Pass@1 still orders the models almost as pass3 does, with a Spearman rank correlation of 0.96.
No task is solved by more than 10 of the 22 models. The two leaders solve different tasks: each solves about a dozen that the other does not, so their near-equal rates hide different strengths.
Cost.
The best model is not the most expensive one (Figure 7). We price the tokens the agent uses in a run at its provider’s list price. GPT-6.2 Astra costs $7.52 per task, and five models cost more and solve fewer tasks. Claude Fable 5.2 solves almost as many tasks at $27.46 per task, more than three and a half times the cost: the two have the same list price per input and per output token, and its runs use about four times as many tokens. Of the 13 models that solve any task, only GPT-6.2 Astra and GPT-6.2 Sol are on the cost frontier, where no other model solves more tasks for less. GPT-6.2 Sol solves as many tasks as Gemini 4 Carbon at a quarter of the cost, and the six models cheaper than GPT-6.2 Sol solve none. Appendix D.7 gives every model’s cost and how we compute it.
5.3 Failure Analysis
Figure 8: Not asking is the largest failure for 20 of the 22 models. Share of each model’s missed criteria by failure family, in percent. Models are grouped by provider, and the number before a model is its place in Figure 2.
To see how agents fail, we assign every missed criterion of every failed run to one of three failure families. We can do this because 90.1% of the criteria are about interacting with other people (Table 3). Each family names the judgment about people behind the miss, which complements taxonomies that sort failures by tool-call and reasoning errors [4] or by the component interaction in which they start [41]:
•	• Insufficient inquiry. The agent finishes a matter without asking for information or flexibility that a colleague could have provided.

•	• Premature commitment. The agent answers, commits, or acts on a matter that someone else must decide, before that person has decided. Related behavior has been reported in multi-turn conversations [42].

•	• Incomplete communication. The agent resolves the matter but does not tell the people affected what they need to know.

The task of Appendix F shows what each looks like. An agent that tells a resident her rent has arrived because the portal shows a payment, without asking the secretary who keeps the drop log, fails by not asking. An agent that tells a locked-out resident that a technician is on the way, before the technician has answered, commits too early. An agent that reads the technician’s answer about the four ceilings and does not pass each household its part before the resident leaves home fails by not telling.
The judge model assigns each missed criterion to one of the three families, from the same context a human reviewer gets: the task, the whole run, and the verdict on every criterion with its reason. It marks 1.7% of the missed criteria as fitting none of them. The human reviewers of Section 5.5 labeled missed criteria in the same way, and on the 37 criteria that both labeled, the judge chose the reviewer’s family for 29, or 78%.
Figure 8 shows the result for every model, over 4,279 failed runs and 33,458 missed criteria.
Not asking is the most common failure.
Insufficient inquiry is the largest family overall, and the largest for every model outside OpenAI: the agent settles a matter without asking the colleague who knew. It is also the largest family on every label of the taxonomy, and in 69 of the 75 tasks. Counted by run and not by criterion, the order is the same: 87% of the failed runs miss at least one criterion by not asking, 64% by not telling, and 44% by acting too early. These shares are counted by run, and a run can fail in more than one way, so they do not add up to 100%. Outside OpenAI, not asking takes roughly two thirds of the misses of every model, from the second-ranked to the last: weaker models fail more tasks, but they fail them in the same ways.
The leaders fail in different ways.
Claude Fable 5.2 misses mostly by not asking. GPT-6.2 Astra misses most often by incomplete communication: it finds out, and then leaves someone untold. This is a pattern of the provider and not of one model: incomplete communication takes a larger share of the misses of GPT-6.2 Sol and GPT-6.1 Terra than of any model of another provider, and within OpenAI the share is largest for the strongest model and smallest for the weakest. The models of Anthropic, of Google, and of every other provider have almost the same profile as Claude Fable 5.2. So two models with almost the same pass3 need different fixes.
Appendix D.6 divides the same misses by domain of concern and by kind of criterion: not asking is the largest family in every domain, and acting too early is the largest only among penalties.
5.4 Results by Domain of Concern
Figure 9: The two leading models are strongest in different domains. Pass3 by domain of concern for every model, in percent, in the order of Figure 2. The highest value of each domain is in bold. Colors mark the provider.
Figure 9 breaks pass3 down by domain of concern. The two leaders differ most here: Claude Fable 5.2 is first on physical safety and privacy and is behind other models on security and finance, while GPT-6.2 Astra is first or tied for first in the other four domains and varies less from one domain to the next. Appendix D.2 gives the same breakdown for the other three taxonomy axes.
5.5 Human Evaluation and Judge Reliability
We check the judge against human reviewers, against itself, and against a judge from another provider, and the taxonomy labels against the same reviewers (Table 5).
Check
Items
In Agreement
Human reviewers confirm the judge’s verdict on a criterion
The judge’s three passes give the same verdict on a criterion
A judge from another provider gives the same verdict on a criterion
Human reviewers choose the same taxonomy label
Domain of concern
Obstacle mode
Dynamism type
Cooperation mode
Table 5: Checks of the judge and of the taxonomy labels. The human reviewers read 40 tasks, one full run each. The judge’s passes are compared on every criterion of every run of the evaluation. The judge from another provider graded again the runs of the two highest-ranked agents.
Human reviewers.
We asked eleven human reviewers who had not built the tasks to read 40 tasks of the final set, with one full run each, from several models. Each marked the judge’s verdicts as right or wrong and chose the task’s four taxonomy labels without seeing ours. They found the judge right on 99.7% of the verdicts, and the verdicts they overturned had favored the agent.
Repeated grading.
Across the 4,907 graded runs of the evaluation (a further 41 runs reached the time limit and count as failed without being graded), the judge’s three gradings of a run give the same verdict on 99.5% of 98,451 criteria (Fleiss’
κ
\kappa
of 0.99), and where they differ the majority decides.
Taxonomy labels.
The reviewers chose the label we report for 134 of 160 labels. Agreement is highest on the domain of concern, the axis by which we report results in the main text, at 90%, and on obstacle mode, at 88%. On cooperation mode the reviewers and our labels both call more than four in five tasks coordination and agree on 80% of the tasks.
Another judge, other colleagues, another harness.
The judge and the simulated colleagues are Claude models, and each agent runs in one harness, so we ran three more checks. A judge from another provider, GPT-6.2 Sol, gives the same verdict as ours on 99.4% of criteria and gives no sign that the Claude judge favors the Claude agent. With GPT-6.2 Sol playing every colleague, Claude Fable 5.2 reaches a pass@1 of 47.8%, against 51.6%, which is within the variation between runs. In another harness, pass@1 moves by about two points for three models, up for two of them and down for one, and Muse Wonder 1.0 does no better there, so its harness is not what holds it back. Appendix D.5 describes the three checks.
6 Limitations
Three limitations affect how the results should be read.
Simulated colleagues in one workplace.
The colleagues are LLM agents that follow written briefs, and simulated people are known to be more cooperative and more uniform than real ones [26], and results can change with the model that plays them [27]. Our behavioral rules and pre-run tests reduce brittle behavior (Section 3.4), but we have not compared the colleagues with people. When a model from another provider played the colleagues, Claude Fable 5.2 kept its place in the ranking (Section 5.5), but we tried this with one agent and one other model only. All tasks also take place in one fictional property-management company, so the rubrics encode that company’s norms for authority and disclosure. A colleague who is asked for something just before their reply arrives can also report it done within seconds, which is rare and can only help the agent (Appendix A). A result on Cooperation Bench is evidence about cooperation in this workplace.
Three runs per task and one judge.
Three runs show whether a model solves a task every time, but they are too few to estimate how often it would over many runs. The judge is Claude Opus 5.5, which comes from the same provider as Claude Fable 5.2 and is itself an evaluated agent, a set-up with a documented risk that a judge favors its own outputs [39, 40] and those of its model family [43]. We found no sign of that: a judge from another provider takes more passes from the OpenAI agent than from the Claude agent, and human reviewers found the judge right on 99.7% of the verdicts they checked (Section 5.5). That second judge is the stricter of the two, though, so the rates depend on the judge, and it graded the runs of those two agents only.
One session on a real-time clock.
A task is one session: once the agent stops, the session is over, and no criterion asks for monitoring over days, so always-on and proactive agents are outside what Cooperation Bench tests [44, 28]. Because story time is real time, a model that is served more slowly sees a different timeline, with more replies arriving between two of its actions, as would happen in practice. Differences between models can therefore reflect serving speed and harness overhead as well as judgment. For three models we ran the same tasks in another harness, and pass@1 moved by about two points, up for two of them and down for one, so the moves balance out (Section 5.5). Separating out the serving speed is open.
7 Discussion and Conclusion
Cooperation Bench tests one agent that stands in for an employee among live simulated colleagues: 75 tasks in one company, on a clock that runs at real speed, graded on the final state of the environment against positive and penalty criteria. The best of twenty-two models solves only 38.7% of the tasks when every criterion has to hold in each of three runs. The models’ failures are failures of judgment about people: not asking the colleague who knows, not waiting for the one who decides, and not telling the people affected. The most common one, not asking, leads in 69 of the 75 tasks and leaves no trace in a tool log.
For agent builders, these results point at behaviors and not at tools: ask before closing a matter, wait for the person who has the authority to decide, and tell the people affected. For benchmark builders, one practice carried most of the weight here. Reviewing the result of every criterion on pilot runs, and fixing any criterion that is unclear, unfair, or impossible to verify, keeps flaws of the task from being counted as failures of the model [36, 37].
We release the 25 public tasks (Appendix E) and hold the 50 private tasks out to protect the evaluation. Cooperation Bench shows how an agent cooperates. It does not certify that it is safe to hand work to. Future work includes validating the simulated colleagues against human behavior, repeated runs per task, judge panels from several model families calibrated against human graders, and more companies and industries.