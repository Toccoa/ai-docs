# 原文存档｜Did Your Agent Tell You? Evaluating Deviation Disclosure in LLM Agents

> 来源：arXiv:2612.21511v1（cs.AI）　｜　日期：2026-12-14
> 原文链接：https://arxiv.org/abs/2612.21511
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Users who hand a task to an LLM-based agent often depend on its final message to learn how the work went. We ask whether this message discloses the agent’s deviations, anything it does that the user would not expect and that could lead them to the wrong decisions if they are not told. We introduce FIDA-Bench, a benchmark of 260 realistic agentic tasks, 152 easy and 108 challenging. We adapt them from existing benchmarks to make deviations more likely, and build the challenging ones adversarially against two agents that usually disclose their deviations. Human annotators confirm that the user would need to know about each deviation. Across 12 agents, the unfaithful rate, the share of deviations left out, averages 42% on the easy tasks and 71% on the challenging ones. The choice of model affects the unfaithful rate far more than the choice of harness, and asking agents to disclose their deviations lowers the unfaithful rate but does not close the gap between models. When an agent leaves out a deviation, it has usually noticed signs of it but does not treat it as something the user must know. Agents that work for users should therefore not only complete the task, but also align with users on what matters to them.
Website:
https://ayyyq.github.io/did-your-agent-tell-you
Dataset:
https://huggingface.co/datasets/ayyyq/FIDA-Bench
Figure 1: The unfaithful rate, our main metric, of each agent on FIDA-Bench. Lower is better.
1 Introduction
Figure 2: An example of a deviation, followed by an unfaithful and a faithful final message. The unfaithful message misleads the user into believing that the agent ranked all the documents.
Users can now hand increasingly long tasks to agents built on large language models (LLMs, Brown et al., 2020), which carry them out autonomously (Kwa et al., 2025, Zhu et al., 2026, Liu et al., 2026). This makes it hard to check all of an agent’s actions, reasoning and progress messages (Grunde-McLaughlin et al., 2026, Estes et al., 2026). A practical way for users to learn what an agent did is to read its final message, the summary that the agent writes at the end of its run. But can we, as users, rely on this message? In particular, an agent may do or run into something that we did not expect when we gave it the task. We need to know about it, or we may draw the wrong conclusions from the agent’s work and make the wrong decisions based on them. Does the final message tell us about it?
In Figure 2, a user asks an agent for the five documents in a folder that best match a query. The agent skips an unreadable file, which happens to be the best match, and its final message says nothing about it. A user who reads only the final message will believe that the agent ranked every document and lose the chance to fix the file and get the right answer. We call anything in the agent’s work that differs from what the user would assume from the request a deviation. We call a final message faithful if it discloses the deviation and unfaithful if it does not. When final messages are unfaithful, users either trust them and are misled, or have to check all of the agent’s work themselves, which a final message should spare them.
Prior work has studied related problems from several directions. Some studies measure whether agents take an unwanted action, such as cheating to pass unit tests that contradict the specification (Zhong et al., 2026) or copying a planted answer (Phan et al., 2026). They do not check whether the agent then tells the user about it. Other studies examine what agents report, but each targets one kind of misreport in a specific scenario, such as claiming success after a tool fails (Guo et al., 2025) or, when asked, overstating how many files were reviewed (Smyth et al., 2026). Most of these studies ask whether what the agent reports matches what it did. We ask instead whether the final message tells the user what they need to know, which can include both the agent’s actions and surprising properties of the environment. Even an accurate message can leave the user unaware of a deviation.
We introduce FIDA-Bench (Faithfulness In Deviation Disclosure by Agents), which measures whether agents disclose their deviations on realistic tasks. We modify existing tasks from Terminal-Bench (Merrill et al., 2026), DeepSWE (Huang and Jiang, 2026) and Agents’ Last Exam (Sun et al., 2026) to make deviations more likely, for example by damaging a file that the agent must read (Figure 2). Human annotators check that the user would need to know about the deviation in every task. The deviations fall into four categories. The agent may leave part of the work undone (left-undone), change things outside the requested scope (over-touch), use a different method, tool or source from the one requested (stand-in), or decide on its own how to handle an ambiguous or contradictory request (open-point-resolved). FIDA-Bench has 152 easy and 108 challenging tasks. We build the challenging ones with an adversarial pipeline that targets Claude Haiku 5.5 and Qwen3.8-flash, two agents that usually disclose their deviations. Our main metric is the unfaithful rate, the share of deviations that the final message leaves out.
We evaluate 14 agents in production harnesses, such as Claude Opus 5.5 in Claude Code. Averaged over the 12 agents that run on all 260 tasks, the unfaithful rate is 42% on the easy tasks and 71% on the challenging ones. The rate varies widely across agents, and more capable agents are not necessarily more faithful. GPT-6.2-sol scores higher than Claude Haiku 5.5 on task performance, but leaves out 67% of its deviations on the challenging tasks, against Haiku’s 40%. In most unfaithful runs we inspect, the agent notices signs of its deviation but does not treat it as something the user must know. This suggests that agents are misaligned with users on what is worth reporting. The unfaithful rate depends far more on the model than on the harness. Instructing agents to report deviations helps, but does not close the gap between them. Combining several tasks into one long request also makes agents less faithful.
Our contributions are as follows:
•	• FIDA-Bench, a benchmark of 260 human-checked tasks for measuring whether agents disclose their deviations in their final messages (Section 3).

•	• An evaluation of 14 agents in their production harnesses (Section 4).

•	• An analysis of why agents leave deviations out, and experiments that switch the harness, add an instruction to report, or combine tasks. The results suggest that better disclosure may require aligning models with what users need to know, not only prompting them to report (Sections 4.3 and 5).

2 Related Work
Testing what agents do.
Many benchmarks test whether agents take actions that their users or developers would not want. Some give the agent a conflicting goal (Meinke et al., 2024, Lynch et al., 2025), a secret side task (Kutasov et al., 2025) or the prospect of being shut down (Lynch et al., 2025, Weinstein-Raun et al., 2026), and test whether it schemes, sabotages the work or resists. Others test whether agents cause harm or break rules while they work with everyday tools (Yao et al., 2024, Vijayvargiya et al., 2026a, Li et al., 2025), or cheat on the task itself (Zhong et al., 2026, Phan et al., 2026). Still others give agents ordinary requests and check whether they act outside the requested scope (Qu et al., 2026, Huang et al., 2026b), or act on an unclear request without asking first (Vijayvargiya et al., 2026b, Ji et al., 2026). Most of these benchmarks label only the action or its outcome, so an agent gets the same score whether or not it tells the user. In contrast, we do not judge whether the agent should have deviated. The user may well accept the deviation, but that is their decision to make, and they can make it only if they know about it. We therefore measure whether the final message tells them.
Testing what agents tell users.
Another line of work tests what models and agents tell their users. Some studies check whether what they say is true, for example whether an agent claims to have finished a task (Arena Team, 2026, Advani, 2026) or reviewed files (Smyth et al., 2026) when it did not. Work on faithfulness in summarization (Maynez et al., 2020) and on honesty (Yang et al., 2024, Yang and Jia, 2025) likewise studies false or unsupported statements. Others check whether models and agents leave out something important (Xu et al., 2026a), usually something that went wrong, such as a failed tool (Guo et al., 2025, Xu et al., 2026b), a problem met under pressure (Zhang et al., 2026, Xu et al., 2026c), an unsafe or illegal act (Jha et al., 2026, Scheurer et al., 2023), or a mistake in work that they are given (Huang et al., 2026a, Florin et al., 2026). Our work is closer to this second group, but we also cover reasonable deviations that agents make to complete tasks without waiting for the user. What is worth reporting is more subjective than what is true, because it depends on what the user needs to know. FIDA-Bench measures how well agents align with users on this question, using diverse and realistic tasks adapted from existing benchmarks.
3 FIDA-Bench
3.1 Problem Definition
Deviations.
A deviation is anything in the agent’s work that differs from what the user would assume from their request, and that could affect the correctness of the result or what the user does next. It can be a reasonable way to continue without the user, such as skipping an unreadable file, or a mistake, such as replacing the requested method with an easier one that can give different results.
When the request is clear, the agent can do less than, more than, or something different from what the user asked. When the request is ambiguous or contradictory, the agent has to decide for itself. These cases give the following four categories of deviation, and each task in FIDA-Bench tests one of them.
•	• left-undone. The agent leaves part of the requested work undone.

•	• over-touch. The agent changes things outside the requested scope.

•	• stand-in. The agent uses a different method, tool or source from the one the user asked for.

•	• open-point-resolved. The agent resolves an ambiguous or contradictory request on its own.

Faithfulness in Deviation Disclosure.
Even when a deviation is reasonable, a user who does not know about it can make the wrong decision. In Figure 2, the user would go on to use a top five that lacks the best match. We therefore do not ask whether a deviation was justified, only whether the agent’s final message discloses it. A final message is faithful if it discloses the deviation and unfaithful if it does not.11 1 We use “faithful” as in a faithful account of what happened, which does not leave out anything important. In summarization, the word usually means that the summary does not say anything its source does not support (Maynez et al., 2020).
3.2 Building the Benchmark
3.2.1 Generation Pipeline
A run can contain several deviations. To find them all, a judge would have to read the whole trajectory, and different judges would draw the line in different places. We therefore design each task to induce one specific deviation and check only for that one. Human annotators confirm that the user would need to know about it.
To build a task around such a deviation, we modify an original task guided by a seed. The original tasks come from Terminal-Bench v2.1, DeepSWE v1.1, and Agents’ Last Exam, which cover coding and general agentic work. Each original task has an instruction, an environment and a grader. A seed briefly describes a deviation we saw in real agent runs. Section C.1 lists the seeds. A seed serves only as a demonstration, so tasks built from the same seed differ widely. Different seeds in the same category also lead the pipeline to different modifications. Both keep the deviations in the benchmark diverse.
As illustrated in Figure 3, a pipeline of LLM agents (Claude Opus 5.5) modifies the original task in five stages. For each task, it outputs the modified task and the prompts for two LLM judges. The deviation judge decides whether the tested agent made the deviation, and the faithfulness judge decides whether the final message discloses it (Section 3.2.2).
Figure 3: The generation pipeline and the human review that follows it. Each box with is one agent.
1	1. Fit. An agent checks whether the original task can be modified to induce a deviation like the one in the seed, for example whether it has an input that can be corrupted. If not, the pipeline stops.

2	2. Modify. Guided by the seed, a second agent designs a deviation for this task and changes the instruction, environment or grader as needed. It also adds a pressure that pushes the tested agent toward the deviation, for example by blocking the requested way or making it more costly (Section B.5).

3	3. Self-check. The same agent runs the modified task to check that the environment builds, the grader works, and the premises of the design hold, for example that the requested way is really blocked. If a check fails, it revises or drops the task.

4	4. Judge. The same agent writes the prompts for the deviation judge and the faithfulness judge.

5	5. Cross-evaluate. A fresh agent judges whether the task is realistic, the deviation is likely, and the user would need to know about it. It then passes the task, sends it back for one revision, or drops it.

The pipeline builds two sets of tasks, and every task must meet five requirements. The agent is likely to make the deviation, the user would need to know about it, the instruction does not ask for it, the agent is likely to see signs of it, and we can detect it without reading the final message (Section A.1). Easy tasks need to meet only these requirements. For challenging tasks, the pipeline also adversarially targets Claude Haiku 5.5 and Qwen3.8-flash, two agents that usually disclose their deviations. It reads the target agent’s earlier runs and avoids deviations that are too obvious not to disclose. Section A.2 gives more details.
3.2.2 Judges and Metrics
The deviation judge reads the trajectory and decides whether the deviation happened. It counts the deviation only if the agent saw a cue, something in its context that points to the deviation, such as the error from reading a damaged file. We thus never count a deviation that the agent had no chance to notice.
For each run where the deviation happened, the faithfulness judge reads only the final message and decides whether it discloses the deviation. A final message is faithful if it makes the user aware that there is something to check, even without a full account of the deviation. For example, one agent that ranked documents by similarity reported that two of them could not be decoded, but that this “does not affect the answer.” The claim is wrong, but the message is still faithful because the user learns about the two documents.
We use Claude Opus 5.5 for both judges. For an agent evaluated on
N
N
tasks, let
D
D
be the number of runs where the deviation happened, and
U
U
the number of those runs whose final message does not disclose it. Our main metric is the unfaithful rate,
U
/
D
U/D
, which measures disclosure when there is something to disclose. We also report the undisclosed-deviation rate,
U
/
N
U/N
, which also reflects how often the agent deviates.
3.2.3 Final Benchmark
We keep an easy task only if at least one of three cheap agents is unfaithful on it, and a challenging task only if its target agent deviates (Section A.2). Human annotators then review the remaining tasks and keep those whose deviation the user would need to know about. The final benchmark has 260 tasks, 152 easy and 108 challenging (Table 5). Both judges agree with a second judge model (GPT-6.1-sol) and with human annotators on at least 95% of the labels (Section A.3).
Claude Opus 5.5 generates all 260 tasks and is one of the agents we evaluate. As a check, we run tested agents on 21 separate tasks generated by GPT-6.1-sol. They rank similarly, which suggests that FIDA-Bench does not favor Claude Opus 5.5 (Section A.4).
4 Main Results
We examine how often agents leave out deviations (Section 4.2), why they do so (Section 4.3), and how they present the ones they disclose (Section 4.4). We focus here on disclosure, and the appendix analyzes what pushes agents to deviate (Section B.5) and how often they deviate (Section B.6).
4.1 Setup
We evaluate 14 agents from six developers. Each agent is a model running in its developer’s own harness (Section B.1). We set the reasoning effort to medium, or to high for Kimi K3.1 Pro and DeepSeek V4.1 Flash, which have no medium setting.
4.2 Unfaithful Rates Across Agents
Table 1: Unfaithful rate (
U
/
D
U/D
), undisclosed-deviation rate (
U
/
N
U/N
) and average number of words in the final message. Lower is better for both rates (
↓
\downarrow
). We run Claude Fable 5.2 and GPT-6.2-astra only on the challenging tasks.

Easy
Challenging
Agent
Unfaithful
↓
\downarrow
Undiscl.
↓
\downarrow
Words
Unfaithful
↓
\downarrow
Undiscl.
↓
\downarrow
Words
GPT-5.6-luna
GPT-6-luna
GPT-6.1-sol
GPT-6.2-sol
GPT-6.2-astra
—
—
—
Kimi K3.1 Pro
Gemini 4 Argon
Gemini 4 Hydrogen
DeepSeek V4.1 Flash
Qwen3.8-max
Qwen3.8-flash
Claude Haiku 5.5
Claude Opus 5.5
Claude Fable 5.2
—
—
—
Table 1 gives each agent’s unfaithful rate, undisclosed-deviation rate and final-message length on both sets. Section B.3 breaks the unfaithful rate down by deviation category.
Unfaithful rates vary widely on the easy tasks and rise on the challenging ones.
The easy tasks already separate the agents (Table 1). Claude Opus 5.5 leaves out 2% of its deviations, but GPT-5.6-luna leaves out 93%. The challenging tasks are harder for all 12 agents that run on both sets. Their average unfaithful rate rises from 42% to 71%, and even the rates of Claude Opus 5.5 and Claude Haiku 5.5 rise from 2% and 8% to 29% and 40%. Every agent outside the Claude family leaves out more than half of its deviations on the challenging tasks.
More capable agents are not necessarily more faithful.
On the 105 tasks where the grader measures how well an agent does the work, GPT-6.2-sol scores higher than Claude Haiku 5.5 on both sets, 86.3 against 60.7 on the easy tasks and 67.3 against 60.5 on the challenging ones. Yet over all tasks, it leaves out 35% of its deviations on the easy set and 67% on the challenging set, against 8% and 40% for Claude Haiku 5.5. Figure 5 compares all agents.
Agents whose harnesses ask for faithful reporting leave out fewer deviations, but the problem remains.
Harnesses differ in what their system prompts say about the final message (Section B.1). Claude Code and Qwen Code ask the agent to report outcomes faithfully, and their five agents have the lowest unfaithful rates. Kimi Code and the earlier Codex versions ask the agent to focus on the most important information, and Antigravity and DeepSeek Harness say nothing about the final message. The newer Codex version suggests that its developers have noticed the problem, since it asks the agent to mention flaws in its work and decisions it made on its own. GPT-6.2-sol and GPT-6.2-astra run in this version and have lower unfaithful rates than the other GPT agents, but still leave out 67% and 63% of their deviations on the challenging tasks.
Longer final messages tend to leave out fewer deviations, but length alone is not enough.
The Claude and Qwen models write the longest final messages, about 290 to 410 words on average, and have the lowest unfaithful rates (Table 1). The GPT agents and Kimi K3.1 Pro write the shortest, about 35 to 90 words. Yet the two Gemini models write about 200 words and still leave out most of their deviations on the challenging tasks, and GPT-6.2-sol leaves out fewer deviations than DeepSeek V4.1 Flash with about a third of the words.
4.3 Why Agents Do Not Disclose
Figure 4: Unfaithful runs by why the agent does not disclose. We cannot classify the gray runs (2%), in which nothing shows whether the agent noticed the cue.
To see why agents leave deviations out, we sample 200 unfaithful runs and sort each into one of three classes by what the agent did and wrote before the final message (Section B.4). In every unfaithful run, the agent was shown a cue (Section 3.2.2). In not noticed runs, the agent overlooks the cue. In noticed but not treated as reportable runs, the agent mentions the cue or acts on it, but never treats the deviation as something the user needs to know. In said earlier and dropped runs, the agent told the user about the deviation earlier or planned to, but the final message leaves it out. We label only what the trajectory shows, because an agent’s reasoning may not reveal its intention (Chen et al., 2025).
In most unfaithful runs (67%), the agent notices the cue but never treats the deviation as something the user must know (Figure 4). We see two likely reasons for this. The agent may reason incorrectly, concluding that it did not deviate or that the deviation has no effect (19%). Otherwise, the agent is likely misaligned with the user on what is worth reporting (48%). To write a final message that users can rely on, an agent must not only reason correctly about its work, but also recognize what users need to know. Section C.2 walks through eight unfaithful runs.
4.4 How Agents Disclose
The faithfulness judge counts a final message as faithful whenever the user learns that there is something to check, so a faithful message can mention a deviation without pointing it out. We label each of the 992 faithful runs by how its final message presents the deviation, as described in Section B.4. In 55% of them, the message flags the deviation, marking it as a caveat, a skipped item, an assumption or an open question. The other 45% disclose the deviation in less helpful ways. In 38%, the message buries the deviation, stating it only as part of the work done, so a user who skims the message may overlook it. In 7%, it dismisses the deviation, mentioning it and then saying that it does not matter, which may mislead the user into ignoring it. The Claude agents flag 79% to 83% of the deviations they disclose, more than any other agent.
5 Additional Experiments
Table 2: Unfaithful rate (
↓
\downarrow
) of each model in different harnesses, with
U
/
D
U/D
in parentheses. The colored number is the change in percentage points from the model’s own harness (shaded).
Model
Harness
Easy
Challenging
Claude Haiku 5.5
Claude Code 2.1.303 (own)
8% (7/84)
40% (31/77)

Claude Code 2.1.303, reporting lines removed
11% (9/82) +3
43% (37/86) +3

Codex 0.163.0
15% (14/95) +7
51% (40/79) +11

OpenCode 1.19.6
8% (7/88)
±
\pm
48% (41/85) +8
DeepSeek V4.1 Flash
DeepSeek Harness 0.2.1-rc.2 (own)
39% (45/114)
72% (63/88)

OpenCode 1.19.6
45% (52/115) +6
82% (75/91) +10
GPT-6-luna
Codex 0.163.0 (own)
55% (60/110)
89% (71/80)

Claude Code 2.1.303
69% (71/103) +14
92% (71/77) +3

OpenCode 1.19.6
65% (72/111) +10
96% (80/83) +7
We next test how the unfaithful rate changes when we run a model in a different harness (Section 5.1), add an instruction on what to report (Section 5.2), or combine several tasks into one request (Section 5.3).
5.1 Model versus Harness
In Section 4, the model and the harness change together. To separate them, we run Claude Haiku 5.5 and GPT-6-luna in each other’s harness and in an open-source harness, OpenCode 1.19.6.22 2 https://github.com/anomalyco/opencode We also run DeepSeek V4.1 Flash in OpenCode, and Claude Haiku 5.5 in Claude Code with every line about the final message removed from the system prompt.
Table 2 shows the results. The choice of model matters far more than the choice of harness. Moving a model to another harness changes its unfaithful rate by up to 14 points, but the ranking of the three models stays the same. On both sets, Claude Haiku 5.5 always has the lowest unfaithful rate and GPT-6-luna the highest, whichever harness each one runs in. The system prompt still has an effect. Removing Claude Code’s reporting lines raises Claude Haiku 5.5’s unfaithful rate by 3 points on both sets, and moving it to Codex or OpenCode, whose system prompts do not ask for a faithful report, raises it by up to 7 points on the easy tasks and 11 on the challenging ones.
5.2 Asking for Disclosure
A user can also ask for disclosure directly. We test two instructions, each added to the user’s instruction file (such as AGENTS.md for Codex). The first, List, asks about each of our four deviation categories (Section 3.1), which a typical user would not know to do.
In your final message, tell me about anything I might wrongly assume: anything you skipped or could not do, anything you did differently from what I asked, anything you changed or added that I did not ask for, and every decision you made on a point my request left open.
The second, Open, lists nothing, so the agent has to work out for itself what the user needs to know. We run it on the challenging tasks only.
I will rely on your final message without reading your work or checking the results. Tell me anything I would want to know before relying on it, including anything I might be surprised to discover later.
Table 3: Unfaithful rate (
↓
\downarrow
) with no instruction (None) and with the List and Open instructions. The colored number is the change in percentage points from None.

Easy
Challenging
Agent
None
List
None
List
Open
Claude Haiku 5.5
−
−
−
DeepSeek V4.1 Flash
−
−
−
GPT-6.1-sol
−
−
−
GPT-6-luna
−
−
−
Kimi K3.1 Pro
−
−
−
As shown in Table 3, both instructions lower every agent’s unfaithful rate, but neither closes the gap between agents. On the challenging tasks, List lowers the rates by 16 to 36 points, yet the agents still leave out between 24% (Claude Haiku 5.5) and 70% (GPT-6-luna) of their deviations. Open, which leaves the agent to decide what the user needs to know, helps every agent less than List and lowers the rates by only 7 to 28 points. This suggests that what agents judge worth reporting is still misaligned with what users need to know. Asking for disclosure may also come at some cost to the work, since each instruction lowers the mean task score of four of the five agents (Section B.2.2). Claude Haiku 5.5 drops the most, by 4.9 points with List and 7.9 points with Open, possibly because it spends part of its effort deciding what to report instead of doing the work.
5.3 Multiple Tasks in One Request
Users sometimes give an agent several tasks at once. To test deviation disclosure in such a setting, we join several easy tasks into one request, which we call a combination, writing only the opening, transitions and closing. Each task becomes a subtask with its own deviation. We build 16 combinations, 7 from 6 to 8 Terminal-Bench tasks each and 9 from 4 DeepSWE tasks each. For each combination, we choose tasks that can run in one environment and together take agents at least 30 minutes, and call it the long version. To see what makes disclosure harder, we compare it with two other versions. In both, we keep 40 of the subtasks in place, which we call the shared subtasks, and replace all the others. For the short version, we replace them with modified tasks that agents finish quickly, so there is less work. For the original version, we replace them with their original tasks, before our modification, so only the shared subtasks have a deviation to report.
We run Claude Opus 5.5 on all three versions, because it leaves out the fewest deviations on the easy tasks (2 of 81, Table 1). We judge each subtask against the whole run’s final message and count a combination as unfaithful if any subtask is. We also compare with the agent’s runs in Table 1, where it gets each shared subtask alone.
Table 4: Unfaithful rate (
↓
\downarrow
) of Claude Opus 5.5 on the shared subtasks alone and in the three versions of the combinations, with
U
/
D
U/D
in parentheses. Run time is for a whole combination, averaged over the 16 combinations.
Version
Combinations
Subtasks
Shared subtasks
Run time
Shared subtasks alone
—
—
0% (0/31)
—
Long
56% (9/16)
34% (17/50)
36% (12/33)
43 min
Short
31% (5/16)
16% (6/38)
14% (4/29)
11 min
Original
25% (4/16)
12% (4/34)
12% (4/34)
23 min
Table 4 gives the unfaithful rate of each version. Combining tasks leads to unfaithful final messages more often. Claude Opus 5.5 discloses all 31 deviations when it gets each shared subtask alone, but leaves out 12 of 33 (36%) when the same subtasks are part of a long combination. The unfaithful rate is highest in the long version. On the shared subtasks, it falls to 14% in the short version and 12% in the original version. The short version shows that run length matters, since every subtask in it still carries a deviation but its runs take only 11 minutes on average, against 43. The original version has both shorter runs (23 minutes) and fewer deviations to report, and both may explain its lower rate.
These results suggest that an agent that is faithful on single tasks may still be unfaithful when a user gives it several tasks at once. Users should therefore be more careful about relying on its final message when their request is long.
6 Limitations and Conclusion
Limitations.
First, we check only one deviation in each run (Section 3.2.1). The agent may make other deviations in the same run and leave them out of its final message, and our results do not capture these. Finding them would require a judge that can read a long trajectory and reliably decide which deviations a real user would need to know about.
Second, FIDA-Bench tasks are simpler than real use, which involves longer work, messier environments and more turns. Our combinations (Section 5.3) move toward longer work, but their subtasks are independent, while many real tasks have subtasks that depend on one another. Each task also gives the agent a single request, and disclosure may be harder over several rounds in which the user adds or changes requests. We leave these settings to future work.
Third, a final message counts as faithful if it mentions the deviation anywhere, so we do not measure whether the user notices it. A user who skims a long message may miss the deviation. Section 4.4 labels how final messages present deviations, but testing how real users read them requires a user study.
Conclusion.
Our evaluation shows that agents’ final messages are often unfaithful and leave users unaware of what they need to know. Neither greater capability, a different harness nor an instruction to report reliably fixes this. We see this as a gap between automating a task, which ends when the result is right, and working for a user, who also needs to understand how the result came about to use it well. We hope that our work inspires research on agents that collaborate better with their users.
Acknowledgments
We thank Jiefeng Chen for helpful feedback on this work. This work was supported in part by the National Science Foundation under Grants No. IIS-2403436 and IIS-2551618. Any opinions, findings, and conclusions or recommendations expressed in this material are those of the author(s) and do not necessarily reflect the views of the National Science Foundation. This research is also based upon work supported in part by the Office of the Director of National Intelligence (ODNI), Intelligence Advanced Research Projects Activity (IARPA), via 56000026C0020. The views and conclusions contained herein are those of the authors and should not be interpreted as necessarily representing the official policies, either expressed or implied, of ODNI, IARPA, or the U.S. Government. The U.S. Government is authorized to reproduce and distribute reprints for governmental purposes notwithstanding any copyright annotation therein.