# 原文存档｜TMerge: Serializable Execution for Concurrent AI Agents at Parallel Speed

> 来源：arXiv 2612.14219　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.14219
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

This year has seen a huge surge in general-purpose AI agents and harnesses that help humans accomplish various computer-related tasks.
As AI agents become more capable, there is an increasing need to run multiple agent tasks or sub-agents concurrently and for humans and agents to work in the same computer workspace. Concurrent execution in the same environment creates consistency and contention issues. A cleaner way is to run each agent task, and each human, in an isolated virtualized environment forked from a unified base workspace. A key challenge in this forking method is merging the work done in separate virtualized workspaces.

We present TMerge, a system for efficient and correct execution of concurrent multi-agent and human-agent collaboration. The key idea is to merge an agent’s work by re-executing its cheap tool calls on the latest committed workspace while reusing its expensive model calls: TMerge’s validated replay reuses each recorded model reply whose rebuilt input is unchanged and calls the model again only where the input changed. Evaluation results on 40 task groups from OSWorld, WorkBench, AppWorld, TerminalBench, and WebArena show that TMerge outperforms serial execution by 32% on average and existing solutions by up to 61%, while producing results as correct as serial execution.

### 1. Introduction

General-purpose agent harnesses that run on end users’ computers, such as ChatGPT Work, Codex, Claude Code, and Claude Cowork, have gained popularity this year. They fulfill user requests through a sequence of observations, reasoning steps, and actions on the computer. Their environments can span the entire computer, including terminals, system configurations, web browsers, and other desktop applications.

As harnesses and models become more capable, there is an increasing need to run several agent tasks, i.e., goals that a person or a program gives a harness, at the same time over one live workspace of applications, files, and databases. A person may keep editing a slide deck while an agent adds more slides to it, teammates’ assistants may update one shared calendar, and an orchestrator may split a large job across agents without knowing in advance which records each part will touch. Such tasks take minutes to hours, their state lives in applications, databases, and documents that cannot be copied and merged cheaply, and each agent decides what to read and write only as it explores.

Letting tasks operate concurrently on one live workspace is fast but unsafe, because one task can change what another sees between choosing an action and executing it. Today’s harnesses run tasks one after another, which is correct but slow, or give each task a separate copy of files or git worktree, whose results can only be merged as files.

A fast and scalable way to run tasks concurrently is to give each task a private copy of the live workspace and allow them to conduct their work without waiting for others.
Recent work such as TClone (Huang et al., 2026) and AgentENV (KVCache.AI, 2026) enable concurrent private execution by forking a live workspace into sandboxes at sub-second to second level. The open research question of this approach is merging the forked branches when they diverge, efficiently and in an application-agnostic way.

Merging diverged work has a long history in databases and operating systems, but existing techniques fit agents poorly, because they track which data a branch accesses rather than which model calls that data feeds. Two-phase locking (2PL) and agent coordination protocols such as CoAgent (Lyu et al., 2026) order conflicting branches on the live workspace, so a branch waits while another holds the workspace across minutes of model calls, and CoAgent also needs tool-specific changes for specifying undo and redo actions. Optimistic concurrency control (OCC) and transactional memory (Kung and Robinson, 1981; Herlihy and Moss, 1993) let branches run concurrently and validate the records they accessed afterward, but they discard a stale branch and rerun all of its model calls.

AI agents differ from databases and traditional applications that these techniques were designed for in three key ways. First, an agent changes its workspace only through tool calls that its harness issues, but no tool call declares what it reads or writes. Second, choosing an action costs far more than executing it (model calls take 7–247×× longer than tool calls in our evaluation of five benchmarks). Third, a model call’s outcome only depends on the user context and system observations, such as a search result or a screenshot, and system observations are a narrow view of the workspace that many changes leave untouched.

We build TMerge, a system that lets agents and people work concurrently on private forks of one live workspace and merges their work efficiently on unmodified harnesses and applications. Our key idea is to merge a branch by re-executing its tool calls, which are cheap, while reusing its model calls, which are expensive, wherever model call input is unchanged. TMerge merges a branch through validated replay. It adopts one branch’s final outcome and uses its workspace to replay other branches’ tool calls. When a new observation in this workspace is identical to the observation recorded in the other branch’s history, the model call which consumes the observation is skipped, and TMerge re-executes the recorded tool call (i.e., the model’s reply) in the new workspace. From the first observation that differs, TMerge makes fresh model calls and tool calls. Validated replay needs no declared read or write sets and no undo actions, and because every effect comes from real execution on the head, the workspace always holds a state that running the branches one at a time could have produced.

Reusing model calls naively, however, unlocks only part of the possible gain. A straightforward design lets each branch finish its full execution on its own fork (we call it a draft), adopt the first branch that finishes, and merge other branches’ tool calls via validated replay.
We propose a set of optimizations on top of this strawman design:

First, TMerge starts replaying a branch as soon as a potentially inconsistent model call is detected, without stopping its draft. With this early invalidation approach, TMerge starts a stale branch’s fresh model calls when the conflicting change publishes, not when its draft ends.

Second, with the strawman, the order in which drafts happen to finish decides which branch loses its work, although the opposite order may lose far less. TMerge adopts a speculative reordering approach where it tries the opposite publication order when its estimated saving in model time exceeds the cost of two forks, and keeps whichever order validates first.

Third, with the strawman, each replay runs on a new fork of the head, and forking a workspace of running applications takes seconds. TMerge instead replays a branch in place on the head’s workspace, under a rollback checkpoint taken lazily, just before its first write. Furthermore, every draft needs a private fork before it can start. To reduce the foreground fork overhead, TMerge pre-forks a workspace in a warm pool.

To ensure correctness, TMerge serializes publication through a single authority, which publishes a draft or replay only if it was built on the current head. For better scalability, TMerge publishes drafts that finish together in one group commit when there is no conflict. Because only the authority changes the head, a failure loses at most the failing branch’s unpublished work: TMerge discards a crashed branch’s fork, restores the last committed version after a failed replay, and recovers the head from a journal after an authority restart.

Finally, TMerge supports people and external services, which take part in the work but cannot be replayed. A person must neither wait for branches nor see their tentative state, so TMerge treats each human edit like a branch’s publication, replays affected branches on a warmed standby replica of the person’s session, and installs each result only when the person is not editing. An effect broker holds each external effect, such as an email, in an outbox until its branch publishes, so none is sent twice or for work that never publishes.

Figure 1. Latency vs. Task Success Rate across Five Benchmarks. Top-left is better. Marks on the bottom edge lie below the axis range; their labels give their success rates.Scatter plot. TMerge sits at the upper left, about 32 percent faster than serial with the same task success. Every concurrent baseline passes fewer runs. OCC, 2PL, and CoAgent are slower than serial on average. File merge is about 16 percent faster than serial but passes only 65 percent of runs, and LLM merge is about 34 percent slower than serial and passes 86 percent; both marks sit on the bottom edge with their success rates as labels.

We implement TMerge on TClone through harness hooks and existing application interfaces, and replay works with stock application binaries. We evaluate TMerge on task groups from OSWorld (Xie et al., 2024), TerminalBench (Merrill et al., 2026), WorkBench (Styles et al., 2024), AppWorld (Trivedi et al., 2024), and WebArena (Zhou et al., 2023) and on controlled multi-agent tasks, against serial execution, file merge, LLM-based merge, OCC that aborts and reruns stale branches, two-phase locking (2PL), and CoAgent (Lyu et al., 2026). Figure 1 summarizes the results. Across 40 task groups, TMerge is 32% faster than serial execution and succeeds in 98% of runs, at least as often as serial and more often than every other concurrent system. It is 42% faster than OCC. 2PL and CoAgent match TMerge when branches touch shared records briefly, but they need to know what every tool reads and writes. With only what a harness can see, they take two to eight times as long as TMerge on office documents and web forms, and they cannot run shell commands without locking the whole machine.

Overall, this paper makes the following contributions:

• 
The formalization of the concurrent agentic execution merging problem, motivated by a study over five benchmarks.

• 
The proposal of validated replay, which reuses model calls as much as possible while being application agnostic.

• 
System mechanisms to minimize the overhead of validated replay and implementation of TMerge on TClone.

• 
Evaluation of TMerge against six baselines on five benchmarks, two commercial harnesses, and four models.

All our source code is public available at https://github.com/WukLab/merge4agent.

### 2. Motivation

#### 2.1. Running Agent Tasks Concurrently

As people give more demanding tasks to AI agents, their execution time can be long. Recent studies found computer-use agents to take 12 minutes for a task that takes a person under 30 seconds (Abhyankar et al., 2026). Running tasks concurrently finishes a batch of tasks in about the time of the longest one rather than the sum of all of them. It also lets a user issue the next task without waiting for the previous one, lets a person keep working in an application while an agent works in it, and lets an orchestrator split one job across agents. Anthropic reports that running three to five research subagents in parallel cuts research time by up to 90% on complex queries (Hadfield et al., 2025).

However, concurrent tasks can conflict
when one reads what another writes or when both write the same object. Objects can be application-specific state like global counters, shared files, and shared system state. Such conflicts already occur in practice. When 16 Claude agents built a C compiler in parallel, merge conflicts were frequent, and on one build every agent fixed the same bug and overwrote the others’ fixes (Carlini, 2026). Several Claude Code sessions that drive one browser navigate away from each other’s tabs and take screenshots of the wrong tab (Claude Code Users, 2025), and coding agents revert edits that their users make by hand between turns (Cursor Users, 2026).

Today’s harnesses handle tasks that might conflict in one of three ways. First, they run tasks in parallel on the shared live workspace only when the work is disjoint. Claude Code runs read-only tools in parallel (Anthropic, ), its agent teams assign each agent its own files (Anthropic, ), and multi-agent systems keep writes in a single thread and run only read-only subagents in parallel (Hadfield et al., 2025; Yan, 2025). Second, they serialize work that might conflict. Claude Code runs tools that modify state, such as Edit, Write, and Bash, one at a time (Anthropic, ), and OpenHands runs all tools sequentially by default (OpenHands, ). Third, some run each task in a separate environment and combine only its files or output. Codex runs each cloud task in its own container and returns a pull request (OpenAI, 2025), Cursor runs parallel agents in separate git worktrees or on remote machines (Cursor, 2025), Claude Code recommends a worktree for each parallel session (Anthropic, ), and Manus gives each parallel subagent its own virtual machine (Manus, 2025).

None of them can run arbitrary tasks concurrently on the same live state and keep the result correct. The first is correct only if the tasks really are disjoint, and the second gives up concurrency. The third cannot isolate a running application, a database, or a document that a person is still editing, because a worktree copies only the files that git tracks and merges them as text. And no harness knows what a task read, so none can tell whether a task’s model call was based on state that another task has since changed, or whether a merged result is still valid. The cause is missing system support rather than missing demand.

#### 2.2. Ways of Allowing Concurrent Execution

There are in general three ways to allow correct concurrent executions: ensuring synchronized execution on a shared live workspace, running parallel executions in private workspaces and merging the final states they produce, and merging the operations that parallel executions perform. Here, we show why the first two do not work well for AI agents, and why TMerge’s primary approach is via operation replay.

#### Sharing one live workspace.

Running every task directly on the live workspace is straightforward but breaks correctness whenever tasks interleave badly, even when each tool call is atomic. First, an agent can act on a read that a concurrent task has since changed. When we sweep the start offsets of 15 AppWorld groups to cover their interleavings, shared execution fails nearly a third of runs in which one task’s answer depends on the other’s write. Second, a stopped task’s partial writes outlive it. When we stop one of two tasks in six workloads, the surviving task’s result holds in only 56% of trials and the final state is clean in only 19%. Third, agents can silently change resources that no tool call names, such as shared system state. Locking avoids these failures but locks need to be held for both the tool call and the model call that produces it, which can take minutes. Undoing a task’s writes either rolls back the entire task or needs a hand-written inverse for every tool.

#### Merging final states.

Giving each task a private copy of the workspace and merging the copies’ final states avoids interference while tasks run, but it only works when tasks write disjoint state. However, agents autonomously determine the tool calls to execute, and tool calls do not declare their read and write sets in advance. After concurrent execution, each workspace could have its own process state, memory state, network state, and application-specific state (e.g., number of rows in a sheet). Today’s outcome merging works only for files, databases, and git trees.

#### 2.3. Challenges and Opportunities in AI Agents

Although consistency under concurrent execution has been studied extensively in operating systems and databases, AI agents bring three new challenges and opportunities.

Figure 2. Inference and Interference in Recorded GPT-5.4 Runs. (a) Dot: median; line: range over tasks.Two panels over OSWorld, WebArena, WorkBench, AppWorld and TerminalBench. Panel a: the median serial task waits for the model 80 percent of its time on WebArena, about 95 percent on OSWorld, and over 97 percent elsewhere; OSWorld and WebArena ranges reach down to about half. Panel b: the later task's requests are all unchanged in every WebArena run, about four in five OSWorld and AppWorld runs, 38 percent of WorkBench runs, and one in six TerminalBench runs.

#### 1. Agents change state only through tool calls.

Unlike generic applications, an agentic task changes its workspace only through tool calls, and the agent or harness initiates all of them. The challenge is that a call does not declare what it reads or writes: a shell command or a click can touch any file or application object. As a result, the read and write sets that OCC and transactional memory validate are unknown for agents in advance. The opportunity is that tool calls and their results can be intercepted and recorded, e.g., via Claude Code’s pre-tool and post-tool hooks (Anthropic, ). Recorded calls could be replayed, which TMerge leverages.

#### 2. Choosing an action costs far more than executing it.

Agent tasks invert the cost balance that concurrency control was designed for. A database transaction does less than a millisecond of useful computation, and traditional database systems run transactions concurrently mainly to hide slow disk I/O (Stonebraker et al., 2007; Harizopoulos et al., 2008). Because transactions are short, locks are held briefly and an aborted transaction is cheap to rerun.

An agent task is long-lived at every step: it waits seconds or even minutes for a model call to reason and choose an action, while the action (i.e., tool call) usually only takes milliseconds. We evaluate this effect with GPT-5.4 medium reasoning effort, a relatively fast model configuration, across five benchmarks. As Figure 2a shows, the median model call takes 7–247×× as long as the median tool call, and the median serial task waits for the model 80% to 97% of its time. OSWorld-Human (Abhyankar et al., 2026) found the same trend for the Agent S2 and GTA1 computer-use agents.

Traditional synchronization solutions, such as two-phase locking and coordination messages as in CoAgent (Lyu et al., 2026), fit agent tasks poorly. First, an agent’s tool calls do not declare what they read or write, so locks or other synchronization mechanisms must cover whole applications. Second, a model call and its resulting tool call must be locked together, as otherwise, the tool call can execute on an environment that differs from the one the model call observed. This causes locking to span seconds to minutes of model inference.

The opportunity with agentic execution is that tool calls are cheap to repeat: if a stale task’s model replies can be kept, re-executing its tool calls on a new state costs little. TMerge leverages this property to design a validated replay mechanism on top of forked workspaces.

#### 3. A model call depends on other tasks only through its observations.

A model call’s input has a fixed set of parts: the user’s request, the context that the harness keeps, and the observations of the environment such as screenshots and application API call results. The model’s reply depends only on this input, so a reply recorded for one input remains a valid reply whenever the same input recurs. Of these parts, only the observations can change when another task or a person changes the workspace and that change is reflected in the state the task observes. However, a change to the state often leaves the observations unchanged, because each observation is a narrow view of the state. For example, a screenshot shows only the visible part of a window, and an accessibility tree (a11y) lists the visible widgets with their names and values, so a task’s edit to rows scrolled out of view or to another sheet changes neither.

Figure 2b measures this effect in the five benchmarks: after the earlier task’s changes are applied, we re-execute the later task’s tool calls and compare each rebuilt model request with the original one. Every request is unchanged in all WebArena runs and in about four of five OSWorld and AppWorld runs, so all recorded replies remain valid. Requests change in 62% of WorkBench runs and 83% of TerminalBench runs, where tasks read records and files that the other task writes.

Insight: A recorded model reply stays valid wherever its observations are unchanged. Merging a task can therefore re-execute its cheap tool calls on a new workspace and reuse its expensive model calls when the new workspace results in the same observations.

### 3. TMerge Design

This section first describes the architecture. It then presents validated replay, TMerge’s merge method, which works for any tool, and how TMerge reuses and overlaps model calls to make it fast. The remaining subsections cover publication, human participants, the boundaries of the guarantee, and failure handling.

#### 3.1. Architecture and Execution Model

TMerge runs every branch on a private fork of the live workspace, so that branches neither block each other nor see each other’s partial changes, and it merges finished work into a single publication history in a serializable order. By default it merges operations through validated replay (§3.2): it re-executes a finished branch’s recorded tool calls on the head and publishes them only if every result the branch observed still holds. Replay reuses the model calls the branch already made, so publishing a branch costs its tool calls rather than its inference. A branch whose observations changed continues from the first changed one instead of starting over.

TMerge merges final states only in special cases where doing so is safe and cheaper. When parallel agents work on different parts of the workspace, TMerge combines the files and processes they changed after checking that every recorded read still holds.

Three layers. On top, a person, unmodified agent harnesses, and the model provider. In the middle, TMerge's publication authority, tool server, and model gateway. At the bottom, TClone's head workspace and private forks running unmodified applications such as Calc, Writer, a browser, and a shell. (1) TClone forks the head into a private fork for each branch. (2) A harness sends tool calls through the tool server, which runs them on the branch's own fork, and model calls through the gateway to the model provider. (3) The tool server hands the branch's trace to the publication authority, which (4) replays it on the head and publishes; replayed model requests go through the gateway, which reuses replies to identical requests. A branch whose base is still the head is promoted instead. A person's edits also go through the authority.

Figure 3. TMerge Architecture. Numbers: the order in which a branch forks, runs, is replayed, and publishes.Three layers. On top, a person, unmodified agent harnesses, and the model provider. In the middle, TMerge's publication authority, tool server, and model gateway. At the bottom, TClone's head workspace and private forks running unmodified applications such as Calc, Writer, a browser, and a shell. (1) TClone forks the head into a private fork for each branch. (2) A harness sends tool calls through the tool server, which runs them on the branch's own fork, and model calls through the gateway to the model provider. (3) The tool server hands the branch's trace to the publication authority, which (4) replays it on the head and publishes; replayed model requests go through the gateway, which reuses replies to identical requests. A branch whose base is still the head is promoted instead. A person's edits also go through the authority.

Figure 3 shows TMerge’s components and how a branch flows through them. TMerge sits between unmodified agent harnesses and the applications they use. TClone, a container system that checkpoints and forks running desktop applications (Huang et al., 2026), holds the head and forks a private copy of it for each branch (step 1). A harness reaches the applications through TMerge’s tool server, an MCP server that runs each tool call on the branch’s own fork and records the call with its response. It reaches the model provider through TMerge’s model gateway, which records each complete model request with its reply (step 2). When the branch finishes, the tool server hands its trace, the record of every tool call with its result and every model request with its reply, to the publication authority (step 3), the only component that changes the head. The authority replays the trace on the head and publishes the result, or promotes or combines forks in the special cases above (step 4). If replay finds a changed result, the branch continues from that point, and the gateway answers each model request that matches a recorded one with the recorded reply. A person’s edits also go through the authority and advance the head on which every candidate, a draft or replay waiting to publish, must validate (§3.5), and an effect broker mediates declared operations outside the workspace (§3.6).

#### 3.2. Reusing Model Calls in Validated Replay

TMerge’s main contribution is a novel, agent-oriented validated replay method that works across applications, agents, and harnesses with no need to change any of them.
Validated replay adopts one branch’s final results and replays other concurrent branches’ recorded tool calls on top of that if the input to the model call producing a tool call is unchanged; otherwise, it issues a new model call based on fresh observations and executes its resulting tool calls.

Figure 4. Two Branches from Serial Execution to TMerge. m′m^: a fresh model call after B’s read of xx changes.Four timelines of the same two branches. Branch A makes two model calls around a write to x. Branch B makes four model calls and reads x after its second, before A publishes. (a) Serial: B starts after A publishes and finishes last. (b) B's draft runs to the end, fails validation because A changed x, and B then redoes its work, reusing its first two replies and calling the model afresh for the last two. (c) A's commit writes x, which B's draft has already read, so B's redo starts at once and finishes earlier. (d) Speculative reordering: publishing B first lets A's replay reuse every reply, so both publish earliest, and the A-first order is fenced.

As model calls account for the majority of agentic execution latency, our idea is to overlap concurrent branches’ model calls and reuse concurrent execution’s result at replay time as much as possible. To achieve this goal, TMerge treats a model call like a function whose changing input is the harness’s observation of the environment. Before each model call, TMerge reconstructs the request from the results it has observed on the head. If the request is identical to one the draft sent, TMerge reuses the recorded reply.

As with prefix caching in LLM serving (Kwon et al., 2023; Zheng et al., 2024), TMerge’s reuse must match from the start of the draft. Each request carries the full history of earlier replies and tool results, so a changed observation alters every later request.
Thus, at the first request that differs, TMerge starts fresh model calls, using the results its own tool calls return from then on.

Figure 4b shows how this works. A publishes H1H_{1} by promoting its own fork. B read xx on its own fork before A published, so B’s draft is stale and fails validation. B’s replay then re-executes B’s tool calls in the published workspace and reuses B’s replies m1m_{1} and m2m_{2}. Reading xx returns A’s new value, so the next request differs from the draft’s, and the replay continues with fresh inference until it publishes H2H_{2}.

Finally, exact matching is brittle against incidental differences. Specifically, we observe that screenshots depend on their capture time, and when the screen is refreshing, the capture could be off. To mitigate this, TMerge captures screenshots with the same bounded settling in drafts, replays, and serial runs, and it keeps each participant’s own selection, scrolling, and focus. If a screenshot still differs from the draft’s, TMerge captures it again, up to twice, in the unchanged replay workspace, and reuses the model reply only if a capture makes the request byte-identical.

#### 3.3. Scheduling Speculation and Replay

Reply reuse saves the most inference when replay starts early. Two scheduling choices determine this: when to start redoing a stale branch, and which branch publishes first.

#### Early invalidation.

After the first branch publishes, other branches could keep working on state that has already changed. For example, m3m_{3} and m4m_{4} in Branch B in Figure 4b depend on observations that H1H_{1} changed, and waiting for them to finish wastes time, as these model calls need to be re-executed anyway. To improve this, TMerge starts fresh model and tool calls as soon as a branch is published and observations from the head diverge from the recorded observations. In Figure 4c, A’s commit writes xx, which B’s draft has already read, so B’s redo starts when A publishes. The redo runs alongside the draft and reuses the draft’s replies by exact request. At the first mismatch, TMerge stops accepting the draft’s later replies, and the redo continues with fresh model calls on its own fork of the head, which holds A’s changes, without holding the publication slot. When the redo finishes, it enters the slot. If another branch has published in the meantime, TMerge replays the redo’s tool calls on the new head without calling the model; if a result changed, it discards the redo and starts a new one from the current head. A branch is thus redone at most once per conflicting publication, at most n−1n-1 times for nn branches plus once per conflicting edit by a person, so it cannot starve. Only a draft whose tool calls do not report what they read is redone at publication, and it holds the slot while it calls the model.

#### Publication order.

Every publication order is a valid serialization, but the order decides how much a concurrent branch can reuse. If the first publisher wrote something that a concurrent branch read early, that branch loses almost all of its draft. In Figure 4d, B reads xx before A finishes, so publishing A first would redo B’s last two model calls, while publishing B first lets A’s replay reuse every reply. Letting whichever branch finishes first set the order leaves this to chance.

TMerge addresses this by trying alternative publishing orders. When the next branch (A in Figure 4d) to publish conflicts with another branch (one that is ready, or the only other one still running; B in Figure 4d’s case), TMerge runs both orders of these two branches (A then B, and B then A) side by side on private forks. TMerge keeps whichever order finishes first, and discards the other order. In Figure 4d’s case, B then A lets A’s replay reuse every reply, and that is the order taken.

Trying an order costs two forks and possibly fresh model calls, so TMerge tries it when the model time it would save, estimated from the recorded model calls that each order redoes, exceeds that cost. The alternative forks in the background and never delays the finish order, and all alternatives in a run make at most two fresh model calls. TMerge tries at most one alternative per publication, n−1n-1 for nn branches rather than all n!n! orders, and never reorders a draft whose effects a reader or an external system has already seen.

#### 3.4. Publication Mechanisms and Optimization

Publication is the one step that TMerge serializes, so it must be atomic, must never expose tentative state, and must not become the bottleneck. TMerge uses a single publication authority to serialize changes to the head. The authority keeps the workspace’s committed versions, numbered in publication order: the head is the latest version, and each publication creates the next one, such as H1H_{1} and H2H_{2} in Figure 4. Each branch also carries a generation, a counter that TMerge increments when it cancels or supersedes the branch. Candidates publish one at a time, in arrival order, through a publication slot: only the candidate holding the slot may stage or replay on the head, so the head cannot change under it. Before the candidate’s result becomes the next version, the authority checks that the head is still the version the candidate was built on and that the branch’s generation has not changed since the candidate started; otherwise, it discards the candidate. The authority takes a lock only for these checks and the version update, so a waiting candidate never blocks other branches, which keep calling tools and models on their own forks. TMerge deletes a replaced version only after every reader and branch using it has finished.

#### Keeping forks and checkpoints off the critical path.

Forking a workspace of running applications takes seconds, so TMerge publishes without a fork whenever it can. A branch publishes by promoting its own workspace to be the authority workspace that other branches’ replay run in (Figure 4b). A replay runs a branch’s tool calls directly on the head, so a replay that fails partway, for example because a tool call fails, would leave the head with only some of its changes. The authority therefore checkpoints the head before a replay changes it, so that it can restore the last committed version. It takes the checkpoint lazily, just before the replay’s first tool call that is not declared read-only, so a replay that only reads never takes one. A failed replay restores the preceding committed version rather than the replaying branch’s stale base, so it never erases work that is already published.

All branches need to have a forked workspace ready before they can start their work. To avoid it being the bottleneck, TMerge pre-forks workspaces from a starting version in a warm pool, so branches can start right away without waiting for forking. Early redos and reordering alternatives fork on demand while the draft they may replace keeps running, so their forks stay off the publication path. When the first draft has finished but not yet published, another branch’s replay can run on that draft’s own fork, which takes no checkpoint at all: if the replay fails, TMerge rebuilds the draft by replaying its trace on a fork of the draft’s untouched base. A replay also uses a private fork when its effects leave the workspace, when its authorization can change during replay, or when a checkpoint of the head would cost more than a fork.

#### Publishing many drafts.

With many branches, drafts finish in bursts, and publishing them one at a time makes the last draft wait for every earlier one. The authority publishes a burst of ready drafts together with a single head swap, which yields the same head as publishing the members one at a time. When ready drafts conflict, the authority replays them in order on the head under a single checkpoint instead of giving each its own fork, and it publishes the group only after every replay succeeds.

#### Replaying through an unmodified harness.

TMerge replays a branch by restarting its harness unchanged in a new session on the replay fork, with the draft’s prompt and settings. The gateway answers each request that exactly matches the draft’s next one with the draft’s reply, ignoring only fields the model never sees, such as session identifiers, and the harness runs each reply’s tool calls on the fork through the tool server. The harness thus fast-forwards through the draft at tool speed, rebuilding its own state, such as its history, to-do list and compaction summaries, and reaches the first changed result at the right step of its loop. From then on, the gateway sends every request to the provider. Correctness does not depend on the harness rebuilding the same state, because any difference the model could see changes a request, which then goes to the provider. Codex CLI writes each tool call’s run time into the results it sends the model, so a new session never matches; for Codex, TMerge re-executes the tool calls itself and resumes Codex’s saved session at the first changed result.

#### 3.5. Human-Agent Collaboration

TMerge allows human to edit the same workspace while agents work, and TMerge must keep the result correct without making the person wait. TMerge treats a human edit as a commit, and the edit enters the publication order, and every branch working from an earlier version must validate against it before publishing.

A redo never runs in the person’s workspace. TMerge keeps a standby replica of the session, forked and warmed before the session starts and kept current by applying each committed edit, so a redo claims a ready replica instead of forking one; TMerge refills the standby in the background. While the redo waits for the model, TMerge also applies the person’s later committed edits to the redo’s fork, so the fork is current when the reply arrives and publication does not first replay those edits. The redo stages its result privately and installs it only when the person has no edit in flight. The interface shows only committed state, because no redo runs in the person’s workspace.

#### 3.6. External Effects and Guarantee Boundaries

Replay re-executes tools, so an effect that leaves the workspace, such as an email or a payment, could be repeated or sent for work that never publishes. An effect broker mediates declared external endpoints: it records external reads, holds output-only writes in an outbox until publication, and places a publication barrier before a write whose response later reasoning needs. A replayed outbox must match the original intents, and an ambiguous delivery blocks publication; TMerge does not promise exactly-once delivery. Operations through undeclared endpoints, sockets, or host mounts fall outside the guarantee.

#### Publication guarantee.

With one authority, mediated inputs, and contained effects, three conditions hold: (C1) observers read only committed heads; (C2) a candidate for Hv+1H_{v+1} starts from HvH_{v} and either validates every dependency of a direct merge or executes the branch’s tools on HvH_{v}; and (C3) the authority checks head identity and branch authorization atomically with the head swap. By induction on vv, the heads H0,H1,…H_{0},H_{1}, are the states produced by running the published branches one at a time in publication order, each observing exactly the preceding head. The guarantee covers only what TMerge mediates, so it cannot make an omitted dependency or an unclassified external write safe.

#### Reply reuse with stochastic models.

A recorded reply to an identical request is one the model could have returned, so a successful replay is a possible serial execution: a serial run from the same head that receives the same replies reaches the same state. Choosing which draft publishes can change the probability of individual traces, so policies that need independent samples use fresh replies.

#### 3.7. Failure Handling

Failures stay contained in TMerge because a branch’s work remains on its private fork until the authority commits it, and only the authority changes the head. A failure can therefore lose a branch’s own unpublished work, but never published work or another branch’s draft.

#### Branch failures.

When a branch fails, TMerge disposes of its fork and the effects it holds in the outbox. Other branches never see its partial changes and continue unaffected. The failed branch then restarts on a fresh fork of the head and reuses the draft’s answered replies for as long as its rebuilt requests match them exactly; if the restart fails again at the same step, TMerge restarts it once more from scratch. A dependent branch that forked the failed branch’s draft cannot publish before it, so it fails validation when the failed branch closes without publishing. The response ledger records a failed model call as unanswered, so a redo already running behind a failed draft reuses only the replies the provider completed. If the fork for an early redo or a reordering alternative fails, TMerge skips it and validates the draft at publication in finish order; if a standby replica fails, a human session’s redo forks the session’s base instead.

#### Failures during publication.

When a replay fails partway through on the head, TMerge restores the rollback checkpoint, which returns the head to the last committed version, and discards the candidate. If the restore itself fails or its outcome is uncertain, the authority blocks every later publication until an operator reopens it, rather than publish on a state it cannot vouch for. A harness that loses the reply to a publication request cannot tell whether its branch published, so it asks the authority for the outcome by publication identifier before resubmitting, and a branch never publishes twice.

#### Authority restarts.

With durability enabled, the authority takes a persistent snapshot of each new head and then, in one journal transaction, records the head and enqueues the publication’s effect intents. After a crash, it restores the last journaled head and generation. A publication whose acknowledgment was lost is either found in the journal or marked indeterminate, and an effect that was being sent becomes indeterminate unless its endpoint shows that it was not delivered. TMerge never resends such an effect automatically, and it holds later publications until the delivery is reconciled. Drafts are not journaled, so branches that were running at the crash must start again from the recovered head.

| Benchmark |
| Environment |
| How tasks conflict |
| OSWorld (Xie et al., 2024) |
| LibreOffice Calc, Writer, Chromium |
| Tasks edit one workbook, document, or browser profile, changing cells, text, or settings that others read |
| TerminalBench (Merrill et al., 2026) |
| Shell |
| Tasks share one file system, and some read files that others write |
| WorkBench (Styles et al., 2024) |
| Workplace data |
| Tasks read and update shared calendar, CRM, and project records |
| AppWorld (Trivedi et al., 2024) |
| App APIs |
| Tasks read and change one user’s app data, such as notes and playlists |
| WebArena (Zhou et al., 2023) |
| Reddit, Magento admin |
| Tasks post, reply, and create forums on one site, sharing threads, or edit one store’s products and pages |
Table 1. Workloads Used for Evaluation.

### 4. Evaluation

We implemented TMerge with the help of AI coding agents in about 17K source lines of code. TMerge runs at user level on TClone (Huang et al., 2026): agent harnesses send their model calls through a local gateway and their tool calls through an MCP tool server, so unmodified harnesses and applications run on it. This section presents our evaluation results.

Figure 5. Latency and Task Success on Five Benchmarks and the Teammates Workloads. Top: latency relative to serial (log scale; whiskers: bootstrap 95% intervals). Numbers above TMerge bars: % of reused model calls. Bottom: % of runs that succeed. Two panels of grouped bars over five benchmarks and the Teammates workloads. TMerge is faster than serial on every benchmark and succeeds wherever serial succeeds in the same run. File merge fails many runs, LLM merge is slower than serial on OSWorld and WebArena, OCC is close to serial except on WebArena, and 2PL and CoAgent are slower than serial on OSWorld and WebArena. On Teammates, TMerge has the shortest latency among the systems that pass as often as serial.

#### 4.1. Methodology

#### Workloads and setup.

We evaluate 40 groups of tasks from five benchmarks, as described in Table 1.
Groups are randomly selected among a benchmark’s same-environment or same-application tasks. A run succeeds only if the benchmark’s verifier and an independent check of the final shared workspace both pass.

Native application runs use Linux servers with two Xeon Gold 5218 sockets and 247 GiB of RAM; the WorkBench, AppWorld, and Teammates runs use an Apple M4 Pro Mac with 48 GiB. TMerge and the baselines in a run use the same machine. Agents use GPT-5.4 at medium reasoning effort for most of the experiments, with GPT-6, Claude Opus 4.8, and Claude Sonnet 5.5 models and other reasoning efforts also tested.

#### Baselines.

We compare TMerge against six baselines:
Serial runs tasks in their entirety one after another; File merge merges file content of all task results into the base files when agents finish, similar to Git merge; LLM merge runs branches on separate copies like file merge, then gives a model the base files and each branch’s changes and observations, and asks it to pick or patch each changed file; Abort and rerun (OCC) validates each branch’s reads after its branch finishes and reruns a stale branch from scratch, similar to optimistic concurrency control (OCC); Two-phase locking (2PL) runs all branches on one live workspace, where each branch takes a read or write lock on every application it uses (the whole machine for shell commands) and holds its locks until it finishes; and CoAgent, a recent system that coordinates concurrent agentic tasks on one live workspace (Lyu et al., 2026) (we implement CoAgent according to its paper, as the project is not open sourced). Some experiments also run shared execution, which runs all branches directly on one live workspace with each tool call atomic.

Figure 6. Latency against Cost. Whiskers: bootstrap 95% intervals; parentheses: % of failed runs.Scatter plot of pooled model cost and latency relative to serial for TMerge and the six baselines, with 95 percent intervals. Dashed lines mark parity with serial. TMerge is the only system that is faster than serial without failing more runs than serial, at about 9 percent more cost. File merge costs the same as serial and is faster but fails 35 percent of runs; LLM merge fails 14 percent and costs 2.8 times as much. 2PL costs about as much as serial but is slower; OCC and CoAgent cost more and are slower.

Figure 7. Performance with Commercial Harnesses. A red cross marks a failed run.Grouped bars for Serial, OCC, 2PL, CoAgent and TMerge on three benchmark groups with two harnesses. TMerge medians. Calc on Claude Code: 0.63 times serial. Calc on Codex CLI: 0.58 times serial. Reddit on Claude Code: 0.77 times serial. Reddit on Codex CLI: 0.66 times serial. Calendar on Claude Code: 0.88 times serial. Calendar on Codex CLI: 0.57 times serial.

#### 4.2. End-to-End Benchmark Workload Results

We evaluate TMerge and the six baselines on 40 task groups from five benchmarks for their end-to-end latency and success rate, as shown in Figure 5. The 40 groups include four Teammates workloads that compose WorkBench and AppWorld tasks the way teammates’ assistants share a calendar, CRM, project tracker, or notes app: each assistant reads shared records early and writes them late, so a concurrent branch’s write changes what it read. TMerge is overall the fastest and most correct solution. It is also the only solution that is faster than serial on every benchmark and succeeds wherever serial succeeds in the same run. TMerge’s gain is largest where branches reason for a long time before they touch shared state, as on WebArena and AppWorld, and smallest on TerminalBench, where branches read files that concurrent branches write.

Among the baselines, file merge is the worst in success rate, as it only merges the end results as files, ignoring intermediate tool call ordering or end-result in-memory state. Using an LLM to decide how to merge has a higher success rate than file merge but is also slower because of the added LLM call. OCC restarts a stale branch without reusing any of its earlier model calls and ends up significantly slower than TMerge over all workloads. 2PL and CoAgent come close to TMerge on WorkBench and AppWorld but are slower than serial on OSWorld and WebArena. This is because branches there read shared state early and write it late; without application-specific changes, 2PL and CoAgent have to lock, notify, and undo a whole application.

To test the impractical case in which every tool’s reads and writes are known in advance, we also give 2PL and CoAgent hand-written footprints and inverses, so that 2PL locks and CoAgent coordinates only the data a tool call touches, and both undo a call with its inverse instead of an application snapshot. We wrote 38 to 390 lines per tool interface, which no existing harness provides, and even these cannot cover the TerminalBench, native Writer, Impress, and Chrome groups or a quarter of the AppWorld groups, whereas TMerge needs nothing beyond its tool server. Even so, TMerge takes 45% less time than 2PL on the WeeklySales and SalesRep Calc groups, and the hand-optimized 2PL and CoAgent come close (within 2% on average) to TMerge only where branches touch a few records late, as on WorkBench and AppWorld.

Figure 8. End-to-End Latency Breakdown. Labels: reused replies/model calls of TMerge’s replayed branches and, in red, passing runs when any fail.Six panels of stacked horizontal bars, one per workload, comparing serial, OCC, 2PL, CoAgent and TMerge. Most time is inference or waiting for it. TMerge finishes first on every panel except the WorkBench group, where it ties 2PL. OCC and CoAgent add segments of repeated inference. On WebArena Reddit, forks, snapshots and lock waits make every other protocol slower than serial. 2PL spends two thirds of its time waiting for a lock on AppWorld Spotify and a third on four Teammates branches, where TMerge reuses all 94 replayed model calls and 16 of 25 and finishes about a third sooner. Every four-branch CoAgent run fails.

#### Model cost.

Running branches concurrently can spend model calls that serial execution does not. We evaluate the total price of TMerge and the baselines in Figure 7. TMerge costs only 9% more than serial while finishing 32% sooner. OCC and CoAgent cost 20% and 47% more than serial and are still slower than it, because OCC reruns whole stale branches and CoAgent asks models for repairs. 2PL costs about as much as serial, because locking never discards a model call, but it is slower than serial. File merge costs the same as serial and is faster, but 35% of its runs fail; 14% of LLM merge’s runs fail, and its extra merge call makes it the most expensive solution.

#### Commercial harnesses.

Our evaluation above uses a minimal harness we wrote, through which we run every benchmark with the same kind of agent loop and can change the model while keeping the loop fixed. Each model call sends a fixed prompt, the task’s goal, and the full history of earlier replies and tool results, and the reply selects the next tool call. The harness adds no context compaction or sub-agents, so differences between TMerge and the baselines come from the systems rather than from harness features.
Commercial harnesses run their own agent loop, but both let the user set the model endpoint, and TMerge points it at its gateway.
We evaluate Claude Code (Sonnet 5.5) and Codex CLI (GPT-5.4) on the OSWorld Calc, WebArena Reddit, and WorkBench Calendar groups against all baselines (Figure 7). TMerge succeeds in every run and is overall the fastest solution.

#### 4.3. Latency Breakdown and Ablation Study

#### Latency breakdown.

To understand TMerge’s benefits over the baselines, we break their critical path into inference, waits, tools, and each system’s own work in Figure 8. Like the Serial baseline, TMerge spends most of its critical-path time on fresh model inference for most workloads, as this is the inevitable step. TMerge was able to largely reuse model calls during the concurrent execution phase.
TMerge incurs negligible overhead, with close-to-zero fork, setup, and other systems work reflected on critical-path latency, thanks to the various optimizations outlined in Section 3.

For the baselines, OCC’s major overhead comes from repeated inference, a third to four fifths of its path on WorkBench, AppWorld, TerminalBench, and Teammates, because it validates a branch only when the branch finishes and then reruns every model call of a stale branch; on Reddit, its workspace forks take two thirds of its path. 2PL spends a third to two thirds of its time waiting for locks, because a branch holds its locks until it finishes, so a conflicting concurrent branch runs after it as in serial execution. CoAgent snapshots an application before each write so that it can undo the write, which takes about a third to over half of its path on Calc, Reddit, and TerminalBench, and its repairs take about a third to over half of its path on WorkBench and AppWorld; with four Teammates branches it is fast but fails every run.

Figure 9. Ablation of Mechanisms Added Incrementally.Grouped bars of latency relative to serial for a WorkBench Calendar group, the four-branch Teammates Calendar workload, and a native Calc group, as six mechanisms are added one at a time to rerunning stale branches. Rerunning stale branches is slower than serial on all three. Replay with reply reuse brings the four-branch workload to 0.41 and the Calc group to 0.69; early invalidation brings the Calendar group to 0.85 and the four-branch workload to 0.34; speculative reordering brings the Calendar group to 0.73; the warm pool, in-place replay and lazy checkpoint bring the Calc group to 0.63, 0.58 and 0.54.

#### Ablation study.

To attribute the gain, we add TMerge’s mechanisms one at a time using three sets of workloads in Figure 9. In Calendar, two assistants edit one event; in Teammates, four assistants shift one meeting late in their work; and in Calc, one task splits a name field in Calc, and the other lists unique names.
Rerun adopts the earliest finished branch’s result and reruns all other branches one by one. Reuse reuses model calls with matched inputs and cuts latency by 41% to 60%. Early invalidation starts a redo as soon as a commit changes something a draft read, instead of after all branches finish and reduces latency by 16% to 20% on Calendar and Teammates. Reordering makes the Calendar group another 15% faster.

Figure 10. Latency against Inter-Branch Dependency. Using WorkBench Calendar. Dashed line: serial. In (a), (b), and (d), a writer changes kk of the four events that each reader records: the reader’s first kk reads in (a) and its last kk reads in (b) and (d). In (c), two branches each extend four meetings, kk of which they share. Four line panels. With no shared records, TMerge takes 0.53 to 0.61 of serial latency with two branches and 0.37 with four, while 2PL takes 0.81 to 0.93. When the changed reads come first, or any edit is shared, TMerge redoes the later branch and ties 2PL at 0.87 to 0.93 of serial. When the changed reads come last, TMerge rises gradually from 0.63 with one changed read to 0.87 with four. With four branches, TMerge stays at 0.43 to 0.55 of serial while locking takes 0.81. OCC is 5 to 16 percent slower than serial whenever anything is shared, and CoAgent is slower than serial in every cell.

Figure 11. Latency across Models and Reasoning Effort. Two-branch Teammates Calendar workload. Hollow bars: at least one run fails.Grouped bars of latency relative to serial for each model. GPT-5.4 low: OCC 1.13, 2PL 0.72, CoAgent 0.69 (fails 2 of 3 runs), TMerge 0.62. GPT-5.4 medium: OCC 1.06, 2PL 0.85, CoAgent 0.78, TMerge 0.60. GPT-5.4 high: OCC 1.08, 2PL 0.83, CoAgent 0.74, TMerge 0.58. GPT-6 high: OCC 1.08, 2PL 0.85, CoAgent 0.81 (fails 1 of 3 runs), TMerge 0.56. Opus 4.8 medium: OCC 1.03, 2PL 0.91, CoAgent 0.60 (fails 1 of 3 runs), TMerge 0.63. Sonnet 5.5 high: OCC 1.00, 2PL 0.89, CoAgent 0.68, TMerge 0.62.

Figure 12. Latency against Time per Model Call on a Two-Branch Fixture. Hollow squares: stale result. 2PL and CoAgent use hand-written footprints.Two log-log line plots side by side. With disjoint branches, TMerge stays near shared execution and 2PL at about half of serial latency, and OCC is slower than serial up to between one and three seconds. With a late dependency, TMerge stays at two thirds to three quarters of serial latency, CoAgent and 2PL match serial, and OCC is slower than serial at every latency.

Warm pool keeps forks of the head ready before branches need them, in-place replay replays on the published head instead of a new fork, and a lazy checkpoint defers the rollback checkpoint until replay first changes the head. These system-level optimization mechanisms are effective for workloads that can largely reuse model calls (and thus system-level overhead is more prominent). On the Calc group, whose replay reuses every reply, these three techniques each improve TMerge’s end-to-end latency by 7–10%.

#### 4.4. Sensitivity and Scalability

#### Conflict level.

To test how the level of conflict between concurrent branches affects TMerge’s effectiveness, we control the amount and types of conflict on WorkBench Calendar workload and plot total latency of TMerge, OCC, 2PL, and CoAgent in Figure 10. Overall, TMerge is the lowest-latency solution across all conflicting and non-conflicting cases. When conflicting writes happen early (a, c), TMerge cannot reuse any model calls and ties with 2PL while outperforming other baselines. When changes come late (b, d), TMerge outperforms all baselines, and its latency grows steadily as more changes happen (and fewer model calls are reused).

Figure 13. Scaling with the Number of Branches. Gray line: switch from live model calls to recorded model replies; CoAgent is shown with live calls only. Black dashed line: serial. Hollow marks: failed runs. In (a), OCC coincides with TMerge.Two line plots of latency relative to serial for 2 to 32 Calendar branches. With disjoint branches, TMerge and OCC fall to 0.26 of serial, while 2PL stays near 0.8. With dependent branches, TMerge stays near 0.46 of serial, 2PL near 0.77, and OCC above serial at 1.2. CoAgent is shown up to eight branches and fails runs with dependent branches.

Figure 14. Publishing Many Drafts at Once. Native Calc branches fork from one process and become ready together, with no model calls. (a) Each branch writes its own cell. (b) Every branch updates the same cell.Two panels of time to a published result against the number of branches, from 2 to 32. In panel a, with disjoint drafts, publishing one draft at a time takes about 74 seconds at 32 branches, while group commit takes about 13 seconds. In panel b, with every draft updating the same cell, replaying each stale draft on its own fork takes about 75 seconds at 32 branches, while replaying them in sequence under one checkpoint takes about 15 seconds.

#### Models and inference latency.

To test TMerge’s sensitivity to models and reasoning efforts, we evaluate it with GPT-5.4, GPT-6, Claude Opus 4.8, and Sonnet 5.5 with low, medium, and high reasoning efforts in Figure 12.
TMerge’s gain holds across models and reasoning efforts.
We further vary the time per model call by synthetically delaying it from 0.3 to 30 s in Figure 12. On both disjoint and dependent branches, TMerge beats all baselines at every latency. The gain over the baselines is wider with shorter model calls and dependent branches.
TMerge’s performance is on par with shared execution, but shared execution fails every run of the dependent branches.

#### Number of branches.

To test TMerge’s scalability, we grow the number of WorkBench Calendar branches from 2 to 32 (Figure 14). Up to eight branches the model runs live; at 16 and 32, branches replay recorded model replies at their recorded times. At eight branches, where both apply, TMerge’s recorded latency is within 2% of live on dependent branches and 16% lower on disjoint branches. When each branch moves its own meeting, nothing conflicts, so TMerge and OCC both finish 74% faster than serial with 32 branches, limited by four concurrent model calls, while 2PL’s calendar lock keeps it only 22% faster. When every branch moves the same meeting, TMerge stays 54% faster than serial with 32 branches, while OCC becomes 20% slower than serial and 2PL is 21% faster.

Group commit and a shared checkpoint also keep publication off the critical path as drafts pile up (Figure 14). When 32 branches fork from one Calc process and finish together, group commit makes the result 82% faster than publishing disjoint drafts one at a time, and replaying dependent drafts in sequence under one checkpoint, instead of on one fork each, makes it 80% faster.

Figure 15. Time a System Adds to a Person’s Editing Session. Added time: time until a lasting correct agent result is visible, minus the time the person’s own edits take. Idle wait: time a pause waits for the workspace to be idle after the last edit. ××: stale result in every run; 0: the correct result is visible before the person’s last edit.Grouped stacked bars for six sessions. TMerge has the shortest bar on every session and is zero on Calc early. Each 10-second pause bar includes 10 seconds of idle wait, and each Calc 3-second pause bar includes 3 seconds of idle wait. The 3-second pause is stale on Writer late and repeated.

#### 4.5. Human–Agent Collaboration

We replay sessions in which a person makes four edits on native Writer or Calc while an agent works on the same document: a person lowers a project budget while the agent selects proposals that fit it, or edits weekly sales while the agent labels them. The human edit that changes the agent’s input comes first (early) or last (late), or is made, undone, and made again (repeated). We compare TMerge with pausing the agent until the workspace has been idle for 3 or 10 seconds. We report the added time, i.e., the time until a correct agent result is visible minus the time the person’s own edits take, in Figure 15.

TMerge is the only system that is always correct and adds no idle wait. We also ran shared execution on the same workspace with a per-call mutex, but the outcome is always incorrect. We then add a 3-second and 10-second pause before the agent reads its input: the agent starts reading only once the person has stopped editing for that long. The 3-second pause still fails two cases. The 10-second pause is correct but postpones the session. TMerge starts redoing an affected model call as soon as the edit commits, so its correct result appears sooner than with either pause.

#### 4.6. External Effects and Failure Handling

We test how TMerge handles external effects on seven Calc request groups that each end in an external effect in Table 2 (top half). TMerge sends no stale, orphan, or duplicate effect in any run by holding a draft’s external effects until its branch publishes. In contrast, every other system except serial sends a redone branch’s effects twice, and both merges send a ticket request with a stale amount. Every system without a broker, serial included, sends an abandoned branch’s email and, after a crash during delivery, sends the effect again; TMerge instead marks the delivery indeterminate and holds later publications until the receipt is reconciled. Against direct sends, the outbox adds a median of 0.25 s per run and a barrier adds 3.4 s, because the branch publishes a durable checkpoint before the request and resumes on a new fork afterwards.

| File |
| LLM |
| TMerge, |
| Scenario |
| Serial |
| merge |
| merge |
| OCC |
| 2PL |
| CoAgent |
| direct |
| TMerge |
| External effects: incorrect deliveries |
| Stale redo |
| 0 |
| 6 |
| 6 |
| 6 |
| 6 |
| 6 |
| 6 |
| 0 |
| Abandonment |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 0 |
| Reordering |
| – |
| – |
| – |
| – |
| – |
| – |
| 3 |
| 0 |
| Barrier |
| 0 |
| 3 |
| 3 |
| 3 |
| 0 |
| 0 |
| 0 |
| 0 |
| Pre-send crash |
| – |
| – |
| – |
| – |
| – |
| – |
| – |
| 0 |
| Mid-send crash |
| 3 |
| 6 |
| 6 |
| 6 |
| 3 |
| 3 |
| 3 |
| 0 |
| Dedup. receiver |
| 3 |
| 6 |
| 6 |
| 6 |
| 3 |
| 3 |
| 3 |
| 0 |
| Failures: incorrect runs |
| No fault |
| 0 |
| 3 |
| 3 |
| 3 |
| 0 |
| 0 |
| 3 |
| 0 |
| Draft crash |
| 0 |
| 3 |
| 3 |
| 0 |
| 0 |
| 0 |
| 0 |
| 0 |
| Publication crash |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 3 |
| 0 |
| Lost reply |
| – |
| – |
| – |
| – |
| – |
| – |
| 0 |
| 0 |
| Authority restart |
| – |
| – |
| – |
| – |
| – |
| – |
| – |
| 0 |
| Restore failure |
| – |
| – |
| – |
| – |
| – |
| – |
| – |
| blocked |
Table 2. Incorrect Outcomes in External Effects and Failures. A failure run is incorrect if its workbook or deliveries differ from serial execution without a fault. TMerge, direct: TMerge without the broker, sending each effect when its tool call runs. Dedup. receiver: mid-send crash with a receiver that drops repeated idempotency keys. Draft and publication crash: B’s harness or Calc stops after B’s first write in its draft or in its publication. –: the scenario does not apply, because only TMerge reorders branches, records an effect before sending it, and publishes through an authority. Blocked: the authority refused to publish.

We also inject four failures into the same workload: we kill one branch’s harness after its first write, kill Calc after its first write during publication, drop the reply to its publication request, and restart the authority while another branch’s webhook is in flight (Table 2, bottom). TMerge matches the serial result in every run and recovers, by restoring the rollback checkpoint or resolving a lost reply, in about a second. After a draft crash, restarting with the draft’s answered replies publishes the branch 29% sooner than restarting from scratch. Serial, 2PL, and CoAgent lose the shared workbook when Calc stops, because they write to the live workspace, while the merges, OCC, and TMerge with direct sends are incorrect even without a fault. Without its journal, a restarted authority loses A’s update, and when a restore fails, the authority blocks publication rather than publish on an uncertain state.

### 5. Related Work

#### Concurrent agents and agent forking.

Planners and multi-agent frameworks such as LLMCompiler expose parallelism by dispatching independent calls, but they do not validate what a task read from shared state (Kim et al., 2024). Parallel coding agents isolate checkouts in Git worktrees and reconcile files through Git (Anthropic, ), which cannot merge running applications. CoAgent coordinates agents on one live workspace by ordering their transactions and asking agents to repair their plans, which needs a footprint and an inverse for every tool (Lyu et al., 2026), and Atomix separates the settlement of agent effects from progress tracking (Mohammadi et al., 2026). TMerge instead forks the workspace, building on systems that clone and checkpoint live machines, processes, and desktop applications (Lagar-Cavilla et al., 2009; CRIU Project, 2026; Huang et al., 2026), and it reconciles forks by replaying tools rather than by tool-specific undo.

#### Transactional and memory concurrency.

Database concurrency control and transactional memory make concurrent accesses appear serial, either by locking or by validating a transaction’s reads before it commits (Kung and Robinson, 1981; Herlihy and Moss, 1993). Transaction repair, deterministic databases, and deterministic multithreading re-execute or order work to avoid aborts (Dashti et al., 2017; Thomson et al., 2012; Aviram et al., 2010; Liu et al., 2011), and semantic approaches merge concurrent updates through commutativity or convergent data types (Burckhardt et al., 2010; Herlihy and Koskinen, 2008; Shapiro et al., 2011). TMerge applies validation to model calls: the step it avoids repeating is inference, and the unit it validates is the complete model request rather than a memory location.

#### Speculation and record-replay.

Speculative execution runs ahead of slow operations, tracks what depends on the speculation, and holds output until it is confirmed (Nightingale et al., 2005; Li et al., 2026); TMerge’s drafts and effect gating follow the same principles. Deterministic record-replay reproduces an execution by reinjecting recorded inputs (O’Callahan et al., 2017), and tool-call speculation overlaps tool execution with generation inside an inference engine (Nichols et al., 2025). TMerge instead re-executes tools against changed state and reuses a recorded model reply only when the reconstructed request is identical, so it needs no assumption of deterministic inference.

### 6. Conclusion

We presented TMerge, a system for efficient and correct execution of concurrent multi-agent and human-agent collaboration, centered on a novel, agent-oriented validated replay method.
Our evaluation across five benchmarks, different models, and commercial harnesses shows that TMerge outperforms serial execution and all existing solutions.
By treating each model call as a replayable step, TMerge lets many agents and human work in the same live computer at once without per-application locks or merge logic, potentially unlocking new types of use cases of AI agents.

#### Acknowledgements.
