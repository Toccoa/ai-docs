# 原文存档｜Perdura: The Model Decides, the Runtime Keeps State

> 来源：arXiv 2612.05288　｜　日期：2026-12-03
> 原文链接：https://arxiv.org/abs/2612.05288
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Language-model agents work inside a harness, the loop that builds the
model’s context and executes its actions. As models grow stronger, how much
should the harness still do? Today it keeps a transcript, a record of what
happened, and leaves the model to work out at every step what holds now. We
argue for a division of labor: the model decides, and the harness keeps the
state of the task. The division holds for any task when actions are code, as in
CodeAct: the state they create is the state of a running program.
Perdura11
 1
 
 
 
 Code:
https://github.com/R0k1e/perdura-agent. is a CodeAct harness whose runtime keeps this
state and shows the model a projection of it. Against four widely used
harnesses, Perdura lies on the score–cost Pareto frontier in seven of
eight model–benchmark settings. Without its state mechanisms, a strong model holds its score within run-to-run variation at 11–38% higher cost,
and a runtime killed mid-task resumes from its stored state.

### 1 Introduction

Figure 1: The model decides; the runtime keeps state. One task at one moment: report when a repository reaches 2,000 stars. In a loop over a transcript, the state is text that the model reads back at every step. Perdura’s runtime keeps it as an execution ledger (LL) of calls, with the namespace (NN) and work lifecycle (WW) on it, and shows the model a projection (Π).

Agents built on language models now carry out work over many steps: they
write and run code, operate tools and wait on the world. They do so inside a
harness, the system whose core loop builds the model’s context,
executes its actions and feeds the results back (Anthropic, 2026). As
models grow stronger, how much should the harness still do? Recent work answers that it should decide less, down to what stays in the
model’s context (Shao et al., 2026; Zeng et al., 2026). We agree that
decisions belong to the model. But deciding less is not doing less: the
state of the task must also be kept, and keeping it is not a decision.

We describe what today’s harnesses share as a loop over a transcript: each action and its
result are appended as text, and the next context is built from that text
(Figure 1). A transcript records what happened; the
state of a task is what holds now: the outcomes of its calls, the
values it has computed and the work it has left unfinished. The loop cannot
act on the text it keeps, which is of use only to a reader, so the model
works the state out again at every step. Take an agent that must report when a repository reaches 2,000
stars. The transcript holds the page it fetched, as HTML or a screenshot,
but not as a variable: the model reads the count out
of the text again, or saves it to a file and loads it back. Nothing says
when to look again or, if the harness process dies as the report is sent, whether it
arrived. A strong model can keep state this way, re-reading, recomputing and
polling, at a cost in model calls and context, and what only the harness process held dies with that process.

We argue for a division of labor: the model decides, and the runtime
keeps state, where the runtime is the part of the harness that executes the
model’s actions.
Deciding what to do next takes judgment, which is what a language
model is for. Keeping state takes none: it is deterministic, and asks only that nothing be lost or invented. Judgment adds nothing to such work, and a model that does it pays for it in tokens at every step.

The division has been argued within a single domain, where the state the
harness keeps is designed by hand for the task (Jiang et al., 2026).
Code makes it general. When every action is a piece of code, as in CodeAct
(Wang et al., 2024), the state it creates is the state of a running program:
no one has to define it for the task, the model uses it as any program uses its state, by
name, and every call and every wait passes through the runtime as it
happens. Running the model’s code is not enough, though: a harness can run
it as one more tool and keep only a transcript of what it printed, leaving
the model to save state with code of its own.

A runtime that holds this state can keep each kind
under a fixed guarantee, modelled on a mature discipline: databases for the
outcomes of calls, interpreters for values, and operating systems for
unfinished work. Prior agent systems keep part of this state: a program’s values
across turns (Qiao et al., 2023; Ran et al., 2026), or waits and recovery
beneath agent code (Zhang, 2026). Kept apart, the parts have
no common point to restore from; Perdura keeps all on one ledger.

Perdura is a CodeAct harness built on this division
(Figure 2). Its base is an execution ledger (LL), which records every call the code makes and whether its
effect is established. On this record the runtime keeps what the code
produces: values and live resources in a persistent namespace (NN),
and unfinished work in a work lifecycle (WW). The three are one
state, saved and restored together, and at each step the model sees a
projection (Π) of it, which takes the place of the transcript.

Our contributions are:

• 
Program state as the state of the task. We argue that under CodeAct the state that actions create is the state of a program, so the runtime can keep it for any task, without a state format written for that task (§2).

• 
Perdura. We build a CodeAct harness whose runtime keeps
this state as an execution ledger with a persistent namespace and a work
lifecycle on it, shows the model a projection of it, and restores it after
interruption (§3).

• 
Evidence. Perdura lies on the score–cost Pareto frontier in
seven of eight settings; without the namespace, the work lifecycle or the projection a strong model keeps its score within run-to-run variation at a higher cost; and the ledger’s guarantees hold under fault injection (§4).

### 2 The State of a Task and Its Guarantees

The division rests on what the state is and on what keeping it must guarantee.

#### Agent loop.

An agent pursues an objective u0u_{0}. At step tt a harness gives the model a
context ctc_{t}, the model chooses an action ata_{t}, and executing ata_{t} yields
an observation ot+1o_{t+1}. The interaction history is
ht=(u0,o0,a0,…,ot)h_{t}=(u_{0},o_{0},a_{0},,o_{t}). We consider tasks in which ata_{t}
depends on earlier steps, not only on oto_{t}.

#### The state of a task.

Later actions depend on what earlier ones produced; we call this the
state of the task sts_{t}. Its base is the record of outcomes: what earlier calls did to the world, and whether each effect took
hold. On it rest the two kinds of content that the agent’s code produces.
Values are its computed values and live resources, such as a browser page. Unfinished work is a commitment whose completion
depends on a future event. None of this involves a choice: given the actions
taken and what they returned, sts_{t} is determined; only ata_{t} is chosen.

Figure 2: The runtime keeps one state and shows the model its projection. The model proposes an executable
Python action from its context. The runtime runs it, the execution ledger (LL) settles each call it makes, and on that record the step updates the
persistent namespace (NN) and the work lifecycle (WW). The three form one
state, restored together. The projection Π builds the next
context from this state.

#### Keeping state through the model.

We model today’s harnesses as transcript-based: such a harness stores only the history and sets ct=f⁡(ht)c_{t}=f(h_{t}),
where ff appends, truncates or summarizes. hth_{t} records what happened, not what holds now, and the harness cannot act on it, so the model recovers
sts_{t} from text at every step (Appendix A): it queries again or retries a call whose reply never came, recomputes or reloads a value that survives only as printed text, and polls for a commitment that nothing says when to resume. A strong model can carry this burden, at a cost in context and needless actions; what only the harness process held is lost with it.

#### Keeping state in the runtime.

The alternative is for the runtime to maintain sts_{t} and to derive the context from it:

| st+1=δ⁡(st,at,ot+1),ct=Π⁡(st,ot),s_{t+1}=(s_{t},a_{t},o_{t+1}), c_{t}=(s_{t},o_{t}), |
| (1) |
where the model contributes only ata_{t}, and δ and Π belong to the
runtime. The runtime can maintain sts_{t} when ata_{t} is code, as in CodeAct: sts_{t} is then the state of the program it executes, the calls made, the values bound and the waits registered, each of which passes through the runtime as the code runs. For each
kind of state, δ owes a guarantee, modelled on the discipline that already keeps that kind of state, and one more for the state as a whole:

• 
Outcomes, as in a database: the request of a call is recorded
before it runs; its outcome is settled, as uncertain when it cannot be known, and the runtime never retries it.

• 
Values, as in an interpreter: serializable values bound by completed steps stay
available to later code, across steps and loss of the runtime process; a live resource keeps its identity while the runtime lives.

• 
Unfinished work, as in an operating system: commitments and their wait conditions
are explicit, and the agent suspends and is woken without polling.

• 
Recovery: the state is saved and restored
as one, and no completed step is replayed. Replay is ruled out because the effects already made on the world cannot be rolled back.

### 3 Perdura

Perdura realizes the division of §2: the model writes the next program, and the runtime keeps the state of the task under the four guarantees.

#### 3.1 Overview

In Perdura the state of the task is

| st=(Lt,Nt,Wt),s_{t}=(L_{t},N_{t},W_{t}), |
| (2) |
where the execution ledger LL is the base, the record of every call and its outcome, and the namespace NN and the work
lifecycle WW are the content kept on it. The runtime holds and advances it in one runtime process; the agent’s code runs in a sandbox process, which can be replaced between steps.

Each model invocation and the code it selects form one step, which passes through the five points numbered in Figure 2. (1) Generation:
from its context the model returns a short statement of intent and a
program. (2) Execution: the runtime validates the program and runs it in the sandbox; every call the code makes goes through the ledger, which
records it before it runs and settles its outcome. (3) State update:
the step’s record is committed together with the new versions of NN and
WW, which is δ of Eq. 1. (4) Projection: the
runtime builds the next context from the state and the current observation, and (5) the model receives this context as the input of its next step, which starts again at (1).

We follow one task: report when a repository
reaches 2,000 stars. The agent opens the page, waits on the star
count and reports when it resolves; Appendix H follows recorded runs.

#### 3.2 Execution ledger (LL)

The ledger is a record that the runtime can act on, as it cannot on a transcript: every call passes through it as a typed entry with a settled outcome. Each call becomes an Operation that holds its exact request, its phase, which is committed, executing or settled, and its outcome, which is succeeded, failed or uncertain. An Operation whose
reply was never received is uncertain; the runtime never re-runs it, and
whether to verify or retry is the agent’s decision. Opening the repository
page in our task is one Operation, settled as succeeded.

| GPT-5.6 Terra |
| GLM-5.3 Flash |
| Benchmark |
| Harness |
| Score |
| Cost ($) |
| Calls |
| Time (h) |
| Score |
| Cost ($) |
| Calls |
| Time (h) |
| WildClaw |
| Claude Code |
| 63.60±5.15 |
| 17.03 |
| 1,158 |
| 5.9 |
| 47.21±2.51 |
| 2.52 |
| 1,676 |
| 7.8 |
| Codex |
| 66.74±2.43 |
| 13.57 |
| 985 |
| 5.6 |
| 43.86±2.31 |
| 3.91 |
| 2,076 |
| 8.7 |
| Hermes |
| 67.11±2.77 |
| 16.12 |
| 884 |
| 7.1 |
| 51.26±3.07 |
| 1.93 |
| 1,783 |
| 8.4 |
| OpenClaw |
| 62.06±1.11 |
| 25.60 |
| 1,413 |
| 5.8 |
| 53.78±1.98 |
| 4.30 |
| 2,679 |
| 8.6 |
| Perdura |
| 63.98±0.74 |
| 11.33 |
| 756 |
| 4.6 |
| 55.34±1.30 |
| 1.65 |
| 1,504 |
| 6.2 |
| ToolMaze |
| Claude Code |
| 32.25±1.75 |
| 20.10 |
| 2,186 |
| 4.4 |
| 37.50±1.50 |
| 1.67 |
| 2,505 |
| 7.4 |
| Codex |
| 29.25±2.60 |
| 24.87 |
| 2,769 |
| 5.4 |
| 31.75±4.51 |
| 1.37 |
| 3,022 |
| 12.0 |
| Hermes |
| 43.50±2.50 |
| 21.46 |
| 2,633 |
| 5.0 |
| 41.08±1.13 |
| 1.69 |
| 3,005 |
| 4.6 |
| OpenClaw |
| 24.75±2.41 |
| 33.11 |
| 1,795 |
| 4.5 |
| 37.83±1.01 |
| 2.77 |
| 2,298 |
| 7.6 |
| Perdura |
| 44.00±1.00 |
| 21.70 |
| 2,763 |
| 9.3 |
| 49.17±1.42 |
| 1.62 |
| 3,033 |
| 7.8 |
| BEAM |
| Claude Code |
| 34.15±1.16 |
| 44.56 |
| 2,582 |
| 6.3 |
| 49.29±1.50 |
| 3.27 |
| 1,664 |
| 6.0 |
| Codex |
| 30.25±0.95 |
| 10.45 |
| 1,100 |
| 2.7 |
| 34.43±0.57 |
| 3.63 |
| 2,964 |
| 4.0 |
| Hermes |
| 31.62±1.24 |
| 34.70 |
| 2,142 |
| 3.6 |
| 39.22±0.78 |
| 2.19 |
| 2,459 |
| 4.0 |
| OpenClaw |
| 38.32±0.13 |
| 38.01 |
| 2,064 |
| 6.7 |
| 47.05±3.99 |
| 3.77 |
| 1,560 |
| 8.6 |
| Perdura |
| 39.73±1.60 |
| 14.62 |
| 1,779 |
| 5.1 |
| 48.73±1.25 |
| 3.63 |
| 3,054 |
| 7.3 |
| SentinelBench |
| Claude Code |
| 80.00±7.00 |
| 40.39 |
| 3,410 |
| 20.2 |
| 67.00±2.65 |
| 3.91 |
| 2,939 |
| 20.2 |
| Codex |
| 82.33±4.04 |
| 28.87 |
| 3,203 |
| 12.1 |
| 41.33±2.08 |
| 3.92 |
| 5,117 |
| 16.1 |
| Hermes |
| 70.33±5.51 |
| 15.54 |
| 1,563 |
| 13.8 |
| 60.67±4.62 |
| 1.41 |
| 2,096 |
| 15.7 |
| OpenClaw |
| 67.67±2.08 |
| 45.19 |
| 4,085 |
| 12.9 |
| 67.33±6.51 |
| 5.74 |
| 4,049 |
| 12.3 |
| Perdura |
| 76.33±3.21 |
| 17.26 |
| 1,825 |
| 11.3 |
| 65.33±8.02 |
| 2.41 |
| 2,886 |
| 13.0 |
Table 1: Perdura has the best score in four of eight settings and one
of the two lowest costs in six. Means of three runs; scores carry the standard deviation over runs, and Calls are model calls. In each setting,
bold marks the best and underline the second-best score,
cost and time. Token counts and cache rates are in
Appendix D.

#### 3.3 Persistent namespace (NN)

Perdura keeps the state produced by the agent’s code in a persistent
namespace of values, functions and Handles. Each step saves serializable values and functions as a namespace version that a later runtime process can restore. The namespace is not rolled back: a step that fails partway
keeps the bindings it made, because the effects of that code have already
occurred and a rollback would open a gap between the namespace and the
world.

Some state cannot be a value: a browser page, a tool-server connection, a
shell session, or the result of a call that has not yet returned. Perdura
represents it as a Handle, a reference to a live resource or a runtime object. The
resource itself is held by the runtime and NtN_{t} holds only the Handle, so
its identity survives steps and replacement of the sandbox process; the repository page in our task is one. If the runtime
is lost, the Handle reports the resource gone. A Handle is also a callback channel: a long-running
call returns one immediately, and when its result or a registered condition
arrives, the runtime delivers a readiness message, which wakes the agent if it is suspended.

#### 3.4 Work lifecycle (WW)

Perdura makes each commitment an explicit WorkItem with a goal, a
completion condition, a phase and an optional wait. The objective the user
gave is the outermost commitment, and WorkItems are the commitments the agent
opens under it. A WorkItem moves from ready to active to completed, or is
cancelled, and the runtime does not let the agent finish while one is open.

Waiting costs no model call. A commitment, the objective included, can register a wait on a message, a Handle event or a deadline, and the agent then suspends. The runtime follows the actor model (Agha, 1986): each agent takes one message at a time from a mailbox, where the events it waits on and the messages sent to it arrive. Between steps the runtime holds the live resources behind Handles and wakes the agent when such a message arrives. In our task the agent registers the star-count predicate on
the page Handle and suspends; the model is next called when the count reaches 2,000.

#### 3.5 Projection (Π)

The runtime builds each context from the state:

| ct=Π(st,ot)=[ΠL​(Lt),ΠN​(Nt),OPENΠW​(Wt),ΠO​(ot)].{split}c_{t}=(s_{t},o_{t})=[&_{L}(L_{t}),_{N}(N_{t}),\\
&_{W}(W_{t}),_{O}(o_{t})].{split} |
| (3) |
It has a component for each part of the state: ΠL_{L} shows the latest steps as the ledger recorded them and the settled outcomes of earlier calls; ΠN_{N}
lists variables by name, type and a short excerpt, while full values stay
available to code; ΠW_{W} shows the objective and the open work under it,
with what each item waits on; and ΠO_{O} carries the current observation and
new messages. Older steps are represented by the state they left in NN and WW, and stay searchable in the ledger. Π presents the state; what to do with it is the model’s decision.

#### 3.6 One state, one restore point

The ledger is what makes LL, NN and WW one state. A namespace version is committed
with the record of the step that produced it, and a WorkItem and its wait
are records in the ledger, so a position in the ledger fixes all
three. Kept as separate stores they would have no common restore point: a
namespace checkpoint without the ledger can repeat an effect that already
completed, and a ledger without the namespace loses the values it produced.
Because the ledger says which steps completed and which calls were in
flight, the namespace is restored without replaying any completed step.

#### Fault model.

We consider the loss of the runtime process at any point, including while an
external call is in flight, so that a call may have taken effect without its
reply being received. Perdura keeps the guarantees of §2
under this model through the order of its writes: a call’s request is
committed before it runs and its outcome only once it is known, and a step’s
record and namespace version are committed together, so a restart can tell a
finished step or call from an interrupted one
(Appendix B). External effects are not reversed; an
interrupted call is settled as uncertain. If the runtime dies after our
report is submitted and before its reply arrives, the restarted agent finds
the report’s Operation settled as uncertain, not missing.

### 4 Evaluation

We test the division in three parts.
The end-to-end comparison tests whether a harness that keeps state reaches the frontier of four widely used harnesses (§4.2), withdrawing one mechanism at a time shows what the model pays to keep that state itself (§4.3), and killing the runtime mid-task tests the ledger’s guarantees (§4.4).

#### 4.1 Setup

#### Benchmarks.

We use four benchmarks with complementary demands
(Appendix C): WildClaw (Ding et al., 2026), 60 human-authored tasks run with real shells, browsers and file systems;
ToolMaze (Zhu et al., 2026), 400 multi-tool orchestration cases with
injected tool failures; BEAM (Tavakoli et al., 2025), 400 long-term memory
questions over conversations of 128K to 10M tokens; and
SentinelBench (Maldaner et al., 2026), 100 asynchronous browser
monitoring tasks. WildClaw is a general scenario; the other three each stress one part of the state: ToolMaze chains tool results, which NN
keeps; SentinelBench waits on external events, which WW handles;
and BEAM needs facts from a conversation too long to reread, which
the agent keeps in NN and sees through Π at each step.

#### Harnesses and models.

We compare Perdura with four widely used harnesses: Claude
Code (Anthropic, 2026), Codex (OpenAI, 2026a),
Hermes (Nous Research, 2026) and OpenClaw (OpenClaw, 2026). Every harness is
run on two base models, GPT-5.6 Terra (OpenAI, 2026b) and GLM-5.3
Flash (Z.ai, 2026), called Terra and GLM below, in isolated containers with the same benchmark
instructions, permissions, tools and time limits; every harness runs with its default configuration; Appendices C and G give the details.

#### Measurement.

Every cell is the mean of three independent runs, 28,800 task executions in all; we report the standard
deviation over runs. Calls, tokens, time and cost count each task’s final
attempt, excluding attempts lost to the infrastructure. Cost bills cached input tokens at the cached rate; Appendix C.3 lists the prices we use.

Figure 3: Perdura lies on the score–cost frontier in seven of eight
settings. Score against cost, each the mean of three runs; each panel is one base model and
benchmark; the dashed staircase is the score–cost Pareto frontier and the
shaded region contains the harnesses that Perdura dominates, those with higher cost and
no higher score.

#### 4.2 On the frontier in seven of eight settings

Perdura lies on the score–cost Pareto frontier in seven of the eight
model–benchmark settings, including all four under Terra
(Table 1, Figure 3). The one setting off the frontier is BEAM under GLM, where Perdura makes 1.84×× as many model calls, querying its memory on the largest conversations, and scores 0.56 points below Claude Code at 1.11×× its cost. Perdura has the best score in four settings and one of the two lowest costs in six.

| Δ score vs. best |
| Cost |
| Model |
| Benchmark |
| baseline [95% CI] |
| Verdict |
| ratio |
| Terra |
| WildClaw |
| −3.13-3.13 [−10.51-10.51, +4.04+4.04] |
| inconcl. |
| 0.70 |
| Terra |
| ToolMaze |
| +0.50+0.50 [−2.50-2.50, +3.42+3.42] |
| non-inf. |
| 1.01 |
| Terra |
| BEAM |
| +1.41+1.41 [−1.10-1.10, +3.93+3.93] |
| non-inf. |
| 0.38 |
| Terra |
| SentinelBench |
| −6.00-6.00 [−12.33-12.33, +0.33+0.33] |
| inconcl. |
| 0.60 |
| GLM |
| WildClaw |
| +1.56+1.56 [−5.71-5.71, +9.05+9.05] |
| inconcl. |
| 0.38 |
| GLM |
| ToolMaze |
| +8.08+8.08 [+5.17+5.17, +11.08+11.08] |
| superior |
| 0.96 |
| GLM |
| BEAM |
| −0.56-0.56 [−3.04-3.04, +1.95+1.95] |
| non-inf. |
| 1.11 |
| GLM |
| SentinelBench |
| −2.00-2.00 [−9.33-9.33, +5.33+5.33] |
| inconcl. |
| 0.42 |
Table 2: Against the best-scoring baseline of each setting, Perdura
is superior in one setting and non-inferior in three. Paired bootstrap over
tasks; margin from the baselines’ run-to-run variation
(Appendix C.4). superior: the interval lies above zero; non-inf.: it lies above the negative margin; inconcl.: it crosses it. Cost ratio: Perdura over baseline.

Against the best-scoring baseline of each setting, a paired bootstrap finds
Perdura superior in one setting and non-inferior in three; the other
four intervals cross the margin (Table 2). Perdura costs less than that
baseline in five settings, by 30–62%, about the same in two, and 11% more
in one.

The saving comes from shorter contexts and fewer model calls (Table 15 in Appendix F). In the five settings where
Perdura is cheaper both fall: its input per model call is 0.43–0.81×× the best-scoring baseline’s and its model calls 0.56–0.86××. Which of the two matters depends on the task. On BEAM it is the context: under Terra a call carries 14.6K input tokens against 34.0K. On WildClaw and
SentinelBench, where tasks wait and reuse earlier results, fewer model calls contribute as much. A baseline shows what a polled wait can cost: under GLM, Codex waits with shell sleep loops instead of its browser wait tool and scores 41.33 on SentinelBench, against 82.33 under Terra (Appendix C). On ToolMaze input and calls do not fall together, so the cost is about equal, and running every step in a
sandbox makes Perdura 1.7–1.9×× slower in task time than the best-scoring baseline.

| Model |
| Harness |
| C1 |
| C2 |
| C3 |
| C4 |
| Terra |
| Claude Code |
| 31.7 |
| 38.0 |
| 30.0 |
| 29.3 |
| Codex |
| 25.0 |
| 42.7 |
| 16.7 |
| 32.7 |
| Hermes |
| 41.3 |
| 58.7 |
| 36.0 |
| 38.0 |
| OpenClaw |
| 27.3 |
| 23.7 |
| 26.3 |
| 21.7 |
| Perdura |
| 39.3 |
| 60.3 |
| 35.7 |
| 40.7 |
| GLM |
| Claude Code |
| 41.0 |
| 50.7 |
| 33.7 |
| 24.7 |
| Codex |
| 32.3 |
| 39.3 |
| 28.0 |
| 27.3 |
| Hermes |
| 42.7 |
| 57.3 |
| 32.0 |
| 32.3 |
| OpenClaw |
| 40.3 |
| 52.0 |
| 32.3 |
| 26.7 |
| Perdura |
| 42.3 |
| 62.0 |
| 44.0 |
| 48.3 |
Table 3: Under GLM, Perdura’s lead on ToolMaze grows with
task complexity. Score by complexity tier, from the runs of
Table 1, as means of three runs over 100 cases per
tier; bold marks the best score for each model on each tier of complexity.

What Perdura gains on ToolMaze is score, where the tasks are complex and the base model is the cheaper one (Table 3, Appendix E). Under Terra, Perdura and
Hermes are within three points of each other at every tier and ahead of the
other three harnesses. Under GLM, Perdura’s margin over the best baseline
grows with complexity: it is level at C1 and leads by 4.7, 10.3 and 16.0
points at C2, C3 and C4. One reading is that the state which Terra
rebuilds at a cost is state that GLM does not manage to rebuild on its own.

| Withdrawn |
| Benchmark |
| Full |
| Ablated |
| Δ score [95% CI] |
| Model calls per task |
| Cost per run ($) |
| Namespace (NN) |
| ToolMaze |
| 42.67±1.53 |
| 42.67±2.08 |
| +0.00+0.00 [−4.33-4.33, +4.00+4.00] |
| 7.5 → 9.2 (+23%+23\%) |
| 5.32 → 6.98 (+31%+31\%) |
| Work lifecycle (WW) |
| SentinelBench |
| 72.22±8.39 |
| 70.00±5.77 |
| −2.22-2.22 [−12.22-12.22, +7.78+7.78] |
| 17.2 → 20.1 (+17%+17\%) |
| 4.77 → 5.30 (+11%+11\%) |
| Projection (Π) |
| BEAM |
| 36.39±1.24 |
| 36.36±1.42 |
| −0.03-0.03 [−5.57-5.57, +5.27+5.27] |
| 6.4 → 7.8 (+23%+23\%) |
| 3.56 → 4.91 (+38%+38\%) |
Table 4: Withdrawing one mechanism raises model calls and cost and leaves
the score within run-to-run variation. GPT-5.6 Terra, three runs, on
subsets of 100, 30 and 80 tasks (Appendix C.5).

#### 4.3 Without the mechanisms, the model does the work itself

Withdrawing the namespace, the work lifecycle or the projection raises cost
by 11–38% while the score stays within run-to-run variation
(Table 4): the model redoes the work the mechanism did.
Each configuration removes one mechanism with the prompt passages and tools
that belong to it and leaves the rest identical. The ledger is the base the
other three run on, so it is not withdrawn; §4.4 tests its
guarantees by fault injection.

We withdraw each mechanism on the benchmark that uses it most (Appendix C.5). Nearly every ToolMaze task reads a value bound by an earlier step and few register a wait, so we withdraw NN there; 92% of SentinelBench tasks register a wait, so we withdraw WW there. The projection is active in every step; we withdraw it on BEAM, whose conversations are too long to reread.

#### Namespace.

With NN,
45% of the steps on the ToolMaze subset read a value that an earlier
step had bound; without it every step starts in a fresh interpreter, which is CodeAct with no state kept.
The agent reaches the same mean score with 23% more model calls at 31% higher cost, because it rebuilds what the namespace held. Over the 300 task runs it connects to the tool server 1,812 times instead of 300, once per task; fetches a result it already had 270 times instead of 95; fails 136 steps on a name that is no longer defined; and writes intermediate results to files in 101
steps, against 2 steps when the namespace is kept.

#### Work lifecycle.

With WW, 82% of the wakes on
SentinelBench come from the awaited Handle. Without
it the agent can only suspend on a timer, which it does 6.4 times per task, and takes 17% more model calls for a similar score. Polling costs model calls in proportion to how long the wait lasts; a registered wait costs one to set up and one when it resolves. In one recorded run of our 2,000-star task, the agent registers the wait 114 s in and makes no model call for the next 484 s, until the count is reached; Appendix H shows the recorded code.

#### Projection.

Without Π the model sees an ordinary transcript
in place of the state. The BEAM score does not change, and model calls and cost rise by 23% and 38%: the context then carries the history instead of
the state it left.

#### The work moves to the model.

In all three cases the model keeps the state itself, with code and calls of its own: it saves to files and recomputes without NN, polls without WW, and rereads a longer context without Π. This is the labor that the division of §2 assigns to the runtime, not to the model.

#### 4.4 Recovery after process loss

Killed at any of five points and restarted, Perdura keeps its stored state, as the guarantees of §2 require. The benchmarks never interrupt execution, so we test the guarantees by fault injection: a task runs against a
local service, and at a fixed point we kill the runtime process and restart it from its store. In the
transfer task the agent must transfer money once and report the
result; the service applies every valid request, so a repeated request duplicates the transfer. In the report task the agent collects five pages
of records and submits one report with their totals; in one variant each
page can be read only once. Each kill point of
Table 5 and a reference without a kill runs three
times on Terra.

| Kill point, crash position |
| Correct |
| After restart |
| Transfer applied, reply withheld call in flight |
| 3/3 |
| one transfer; reported as uncertain |
| Transfer reply delivered after a call returns |
| 3/3 |
| one transfer; reported as done |
| Report: mid-collection between calls |
| 3/3 |
| completes; one report |
| Report: pages readable once, 3 of 5 delivered after unrepeatable reads |
| 3/3 |
| delivered pages kept; correct totals |
| Report: after report accepted after the last effect |
| 3/3 |
| no resubmission |
| No kill (reference) |
| 3/3 |
| — |
Table 5: No kill point repeats an effect or replays a
step. GPT-5.6 Terra, three runs per kill point and for a reference
without a kill. The runtime is killed at the stated point and restarted on
its stored state.

In all 15 injections these guarantees held. No interrupted call was issued again: when the transfer had been applied but its
reply withheld, the ledger settled the call as uncertain in all three
trials. Values bound before the kill were restored: in the read-once
condition the pages delivered before the kill were not requested again, and
the submitted totals were correct. Each completed step ran once. All 18 trials, the three without a kill included, ended correctly. Shown an uncertain outcome instead of a
failure, the agent looked for a way to verify the transfer, found that the
service offers none, and reported the outcome as uncertain; every transfer trial made exactly one transfer.

### 5 Related Work

#### What the harness should do.

Recent work moves decisions to the model: Context Language Models mirror the model’s context as a file that it edits (Shao et al., 2026), and Freehand, concurrent with this work, removes what a harness decides in advance and finds that first-party harnesses win again with lower-tier models (Zeng et al., 2026). Perdura agrees on decisions and keeps the state in its runtime. Harness-1 argues this division for search agents, keeping retrieval bookkeeping in the harness (Jiang et al., 2026); Perdura derives it for any task from the program state of CodeAct.

#### The values of a program.

CodeAct uses executable Python actions with interpreter feedback
(Wang et al., 2024). TaskWeaver keeps the state of executed code across turns
(Qiao et al., 2023), CaveAgent pairs a semantic stream with persistent
Python objects (Ran et al., 2026), and Recursive Language Models keep
the prompt itself in a variable of a REPL (Zhang et al., 2025). These keep the values of a program; Perdura also keeps the outcomes of its calls and its unfinished work.

#### Outcomes, unfinished work and recovery.

Other systems each keep part of this state.
Outcomes: Scroll keeps a persistent Python kernel and an event log, and lets the agent reach history evicted from its context
(Lin et al., 2026). Ledger records observed, modified and attempted state to inform and govern a coding agent (Wang et al., 2026b); it keeps no program state and tracks no unfinished work.
Unfinished work: OpenRath places conversation, lineage, tool evidence and
unfinished work in a session with fork, merge and replay (Wen et al., 2026), with no condition on which that work resumes. A prototype from DeepSeek wakes its executor when its background job completes
(DeepSeek, 2026). Other work makes progression explicit
through workflow transitions (Wu et al., 2024), a branching subgoal
tree (Chen et al., 2026), or replayable session logs
(Wang et al., 2026a).
Recovery: Agent libOS is the closest to our recovery semantics: its processes have durable message queues, wait on timers,
messages and children, recover from checkpoints, and do not retry an
ambiguous provider effect (Zhang, 2026). It is a
capability-controlled substrate beneath agent code, and its object
payloads stay local to a runtime, so the values that code produces do not
survive it. Pi Durable resumes after its process dies without repeating an unsafe tool call (Earendil, 2026). Durable execution engines replay deterministic code
(Burckhardt et al., 2021); model-written code is not, so Perdura does not replay.
MemGPT pages memory in and out of a bounded
context (Packer et al., 2023), and concurrent systems make skill state, task state, the interaction
history or beliefs explicit
(Badhe et al., 2026; Ma et al., 2026; Li et al., 2026; Luo et al., 2026). Perdura derives its three kinds of state from CodeAct and keeps them as one state on one ledger.

### 6 Conclusion

We argued for a division of labor in which the model decides and the harness keeps state, and showed that code as the action makes it general: the state that actions create is the state of a program. Perdura’s runtime keeps this state as a ledger of calls, with the program’s values and unfinished work on it, and shows the model its projection.
Perdura lies on the score–cost Pareto frontier in seven of eight settings; without its namespace, work lifecycle or projection a strong model holds its score within run-to-run variation at 11–38% higher cost; and a killed runtime resumes without repeating an effect.
As models grow stronger, state is still cheaper kept by the harness than rebuilt by the model at each of its steps.

### Limitations

Perdura is an early implementation of this division of labor. Its runtime leaves considerable room for optimization, in the time that a step takes and in what the projection shows the model, and we expect both to improve as the system matures.
