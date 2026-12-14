# 原文存档｜Promptly Crashed: Systematic Crash Consistency Testing for LLM Agents

> 来源：arXiv 2612.18011　｜　日期：2026-12-11
> 原文链接：https://arxiv.org/abs/2612.18011
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

LLM agents are evolving into heavy file system users that execute long-horizon coding and computer-use tasks over persistent files.
As these complex workflows issue millions of file system operations per task, they become increasingly prone to power outages and software crashes that corrupt data on disk.
Unlike traditional storage systems such as file systems and databases, whose update protocols are engineered once and hardened over years, an LLM agent dynamically synthesizes an ad-hoc write workflow for each task; yet, what a power failure or kernel crash leaves on disk remains unstudied.

Traditional crash consistency checkers fall short on agentic workloads, as they lack the agent workload semantics needed to effectively explore the huge crash state space.
We propose PromptCrash, a cross-layer crash consistency checking framework for agentic LLM workloads.
PromptCrash traces agent execution across the file system and agent runtime layers to map each system call to its issuing tool call, using these workload semantics to prioritize and prune crash states under the file system persistence model.
Using PromptCrash, we evaluate 767 tasks across four popular agent benchmarks and multi-agent team workloads, identifying 185 crash consistency bugs across Claude Code and Codex agents.
Our study further reveals that stronger LLMs can trigger even more bugs, durable snapshots remain vulnerable to crashes, and multi-agent coordination protocols amplify failures, showing that crash-safe agent systems must co-design storage durability with agent workload semantics.

### 1 Introduction

Table 1: Myths about crash consistency in agentic LLM workloads contrasted with our empirical findings.

| Myth |
| Reality |
| Section |
| M1: Existing crash consistency checking tools apply directly to agentic LLM workloads. |
| Existing frameworks such as ALICE, CrashMonkey, and ParaCrash miss most crash consistency bugs and produce many false positives, because they lack agent workload semantics. |
| §3.8 |
| M2: Making the native file edit tools of an agent atomic is sufficient to keep it crash-safe. |
| Agents often bypass built-in file edit tools with custom scripts, shell commands, and external tool calls that are prone to crash consistency issues. |
| §4.2 |
| M3:
Stronger LLMs are less prone to crash consistency bugs. |
| More capable models can trigger even more crash consistency bugs by executing more complex file update workflows. |
| §4.3 |
| M4: File system inconsistencies always cause agent task failures. |
| Many inconsistencies affect non-critical files that a relaunched agent can ignore or regenerate without degrading task performance. |
| §4.2 |
| M5: Resuming an agent from checkpoints will reliably recover from crashes. |
| Checkpointing only at tool call boundaries cannot guarantee atomicity for logical updates that span multiple tool calls. That can produce partial checkpoints that leave the workspace inconsistent, while resuming the session can mislead an agent into trusting corrupted files. |
| §4.4 |
With LLM agents growing rapidly in capability and popularity, users increasingly rely
on them for long-horizon coding and computer-use tasks [40, 28, 11, 58, 29].
Completing these tasks requires frequent file system interactions to read and update persistent states, such as codebases and datasets.
However, as deployments grow longer in execution horizons and scale across concurrent agents, these file system interactions are increasingly susceptible to interruptions by power outages or software crashes [17, 32, 64].
Such interruptions can expose crash consistency issues, leaving corrupted files on disk and causing agent tasks to fail after failure recovery.
Despite this risk, most recent agent systems research focuses on improving performance or guarding against untrusted actions under normal execution [67, 25, 12], leaving crash consistency for LLM agents largely unstudied.

Agentic LLM workloads interact with the file system in ways that fundamentally differ from traditional storage applications [50]. Conventional databases and key-value stores follow static, hand-engineered update protocols that carefully order file system calls. In contrast, an LLM agent dynamically composes a new write workflow for each task, mixing built-in file edit tools with shell commands and external utilities [2, 46, 67]. Over a single long-horizon task, these workflows can issue millions of file system operations. In addition, LLM agents are inherently non-deterministic, because stochastic decoding and dynamic reasoning produce different action sequences across runs [47, 4]. As a result, an agent may fail after crash recovery due to file corruption or its own limited task capability, making it hard to pinpoint whether a task failure stems from a crash consistency bug.

Traditional crash consistency checking tools, such as ALICE [50], CrashMonkey [43], and ParaCrash [56], cannot be directly applied to agent workloads. These frameworks target storage programs with a small number of file system operations (e.g., CrashMonkey bounds each test to three system calls). On long-horizon agent tasks, however, this volume of file system operations creates a vast space of crash points and candidate crash states that makes exhaustive search infeasible. Because existing tools also lack agent workload semantics, they cannot search this space efficiently, and therefore, do not scale. Finally, they assume deterministic checkers and recovery routines. As such, they cannot accurately pinpoint the root cause of a crash failure in non-deterministic agent workloads.

To address these challenges, we build PromptCrash, a cross-layer crash consistency checking framework for agentic LLM workloads.
PromptCrash performs multi-layer tracing across the agent tool call and file system call layers to map each file operation to its issuing tool call. Using these workload semantics, PromptCrash conducts semantic-aware crash state generation, prioritizing critical file categories and metadata operations that are likely to cause agent task failures.
To distinguish true
crash consistency bugs from harmless inconsistencies and non-deterministic agent failures, PromptCrash filters workload traces by their test outcomes and statistically evaluates the task success rate after crash recovery.
Beyond single-agent workloads, PromptCrash generalizes to multi-agent teams by tracking cross-agent file dependencies in
shared workspaces.
As a result, PromptCrash effectively detects deep crash consistency bugs that existing tools cannot find (§3.8).

We run PromptCrash on four widely-used agent benchmarks (Terminal-Bench 2.0 and 4.0 [40], TUA-Bench [11], and SWE-bench Verified [28]) across different LLM versions (§4).
Across these benchmarks, PromptCrash uncovers 185 crash consistency bugs across Claude Code [2] and Codex [46] agents,
along with multi-agent failures caused by cross-agent communication patterns (§4.5).
Our study also reveals several unexpected findings, as summarized in Table 1.
For example, stronger LLMs can trigger more crash consistency bugs than weaker models, because they execute more complex update workflows and often bypass atomic built-in file edit tools with custom scripts.
As another example, resuming an agent from checkpoints does not guarantee reliable crash recovery, because a checkpoint taken at a tool call boundary can itself be inconsistent if it splits a logical update across multiple tool calls (§4.4).
Our experiments consume a total of 18.8 billion LLM tokens, costing roughly $3.3K at standard API rates.

Overall, this paper makes the following contributions:

• 
We design and implement PromptCrash, the first semantic-aware, cross-layer crash consistency checking framework for agentic LLM workloads (§3).

• 
We conduct the first large-scale empirical crash consistency study of agentic LLM workloads, identifying 147 crash consistency bugs from Claude Code and analyzing their root causes (§4).

• 
We evaluate various recovery and prevention mechanisms for agent crash consistency, showing why they still leave agents vulnerable to crash consistency failures
(§4.4).

• 
We extend crash consistency checking to multi-agent teams, exposing team failures caused by cross-agent communication patterns and shared states (§4.5).

### 2 Background and Motivation

#### 2.1 LLM Agents Are Heavy File System Users

To handle real-world software engineering, data analysis, and computer-use tasks across many steps, LLM agents have evolved from stateless text generators into long-horizon file system workloads.
Each agent runs an LLM in an iterative loop of tool calls that read and modify user files such as source code, datasets, and documents.
These workloads are increasingly I/O intensive: across our benchmarks, a single task issues up to 15.2 million file system operations (§4.1).

Furthermore, agent file access patterns differ significantly from traditional storage applications.
Unlike a database or key-value store that follows a predefined update protocol, an agent dynamically composes a new sequence of file operations for every task, mixing built-in edit tools with shell commands, custom scripts, and external programs such as version control.
Multi-agent teams add another layer of complexity, as concurrent teammates often share a workspace and coordinate through the file system (§4.5).
Without a unified persistence protocol across these tools and teammates, agent interactions with the file system are complex and error prone.

#### 2.2 Can Agent Workloads Survive Crashes?

As agentic tasks become increasingly long-horizon, they are more likely to be interrupted by infrastructure failures such as power outages or by software failures.
At the infrastructure layer, an individual server fails 2.4 times per year [59, 32], and this failure rate scales proportionally with fleet size [53].
For example, an industrial-scale cluster experienced an interruption every 3.1 hours [36], and power distribution faults remain a leading cause of data center outages affecting 500 to 1,000 machines in a single incident [15, 17].

Even when the underlying infrastructure stays healthy, agent processes frequently experience abrupt terminations.
The public issue trackers of Claude Code and Codex contain over 3,000 crash-related issues and 500 out-of-memory reports [2, 45], and a recent study of agent runtime bugs documented over 250 command timeouts and mid-run session terminations [64].
Runtimes also terminate foreground shell commands by design after a fixed timeout (2 minutes by default in Claude Code [2]).

File system persistence and failure model. 
When such interruptions occur mid-task, their impact on agentic workloads depends on how the file system persists updates.
To improve I/O performance, modern file systems buffer writes in the OS page cache and reorder disk updates, which can persist operations out of program order and leave a crash state that never occurs during normal execution.
For example, under ext4’s ordered journaling persistence model, metadata operations can reach disk seconds before earlier data writes.
The set of permitted reorderings is defined by the file system persistence model, a contract between the file system and applications [50].
Any application that requires a stricter durability order than this contract guarantees must enforce it using fsync().
Thus, any crash state permitted by the persistence model that an application fails to tolerate is a crash consistency bug in the application rather than the file system.

Accordingly, our failure model captures both classes of interruptions at any point during an agent task.
First, power failures and kernel crashes discard the volatile OS page cache, leaving on disk only flushed updates and exposing out-of-order crash states permitted by the persistence model.
Second, process crashes and tool timeouts preserve the OS page cache and keep system calls in program order, but can interrupt a tool call midway through its system call sequence.
In this work, we adopt the ext4 ordered journaling abstract persistence model from ALICE [50] and Ferrite [7]. File system implementation bugs and storage media errors are out of scope.

Figure 1: Motivating example from TUA-bench [11] task 010-pivot-product-revenue, mapping agent tool calls (left) to system calls (right). Arrows mark ordering violations and brackets mark atomicity violations.

A motivating example. 
In Figure 1, we present a case study of how a Claude Code agent encounters crash consistency bugs when modifying a user spreadsheet in the TUA-bench task 010-pivot-product-revenue.
During the task, the agent backs up the spreadsheet, rewrites it in place using a Python document library, invokes LibreOffice to build a pivot table, and later copies the backup file back to retry the edit.
Under this ext4 abstract persistence model [50, 7], this single task exposes four inconsistency patterns that span both agent-issued commands and external tool calls:

• 
: The agent does not flush its backup file with fsync(), so its data can remain in the page cache when the journal commits the truncation of the original file. A power failure between these events leaves both copies empty.

• 
: LibreOffice calls fsync() only after rename(), so the rename can reach disk before the temporary file data is persisted, leaving the spreadsheet incomplete.

• 
: A crash while LibreOffice holds its lock leaves a stale lock on disk, blocking subsequent access to the spreadsheet.

• 
: The cp command issued by the agent truncates the target file before writing its content, so a crash between these operations leaves the file empty.

Both and come from ext4 persisting buffered writes out of order, while and result from atomicity violations across multiple file system calls. More importantly, such corruption causes the agent task to fail: under bug , the task success rate drops from 90% to 0% after recovery.

#### 2.3 Why Do Existing Checkers Fall Short?

Traditional crash consistency checking frameworks, such as ALICE [50], CrashMonkey [43], and ParaCrash [56], target traditional storage applications with fixed I/O workflows and deterministic execution.
Agentic LLM workloads, however, exhibit three characteristics that make these tools ineffective for crash consistency checking (§3.8).

Huge, dynamically generated crash state space. 
An agentic LLM workload dynamically composes a new sequence of file system operations for every task through shell commands and external tool calls, issuing up to 15.2 million operations per task (§4.1).
Exhaustively searching all crash state permutations of file system operations is therefore inefficient, while limiting the search to a few system calls [43] misses critical operations that trigger bugs.

Lack of agent workload semantics. 
Existing crash consistency checking frameworks lack three key aspects of agent semantics.
First, agents plan and execute work at the granularity of tool calls. A crash that interrupts a tool call mid-execution therefore goes undetected when it leaves the file system states consistent.
Second, without knowing the semantics of each file in an agent workflow (such as user inputs and version control states versus temporary caches or logs), existing tools cannot identify which crash states are worth exploring, wasting time on harmless states and producing many false positives.
Third, file system inconsistencies do not always lead to agent task failures, as an LLM agent can often ignore or repair partial damage to non-critical files.

Non-deterministic recovery procedure. 
Traditional storage systems run deterministic recovery routines such as write-ahead log replay or file system consistency checks.
In contrast, LLM agents exhibit non-deterministic behavior due to stochastic decoding and dynamic tool choices.
Identifying a crash consistency bug therefore requires statistically measuring end-to-end task outcomes to separate crash consistency failures from limits in agent capability.

Figure 2: Overview of PromptCrash. Blue boxes mark agent-aware components across five stages: multi-layer tracing (§3.2), semantic-aware crash state generation (§3.3), multi-layer recovery (§3.4), crash consistency testing (§3.5), and bug categorization (§3.6) to detect and classify agent crash consistency bugs.

### 3 PromptCrash Design and Implementation

#### 3.1 Overview

To address these challenges, we build PromptCrash, a framework for exploring crash consistency in agentic AI workloads. As shown in Figure 2, PromptCrash first records each workload’s execution traces at both file system call and agent tool call layers (§3.2). It then replays the recorded file system operations in orders permitted by the persistence model to generate crash states (the persisted storage states after a crash). Using semantics from the tool call traces, PromptCrash prunes and prioritizes these crash states by their likelihood of causing agent-level failures (§3.3).
After a crash, PromptCrash executes both file system and agent recovery procedures and restarts the agent workload (§3.4).
It first checks whether the recovered storage state is crash-consistent at the file system level. If not, it marks the state as an inconsistent crash state.
It then tests whether the relaunched agent can still complete the task on that recovered state. It will report the state as a crash-consistency bug, when recovery degrades end-to-end task success rate (§3, §3.6).

#### 3.2 Multi-Layer Tracing

Tracing an agent workload’s file system operations alone is not sufficient to efficiently detect crash consistency bugs. The file system call trace records the program order in which data is written to disk, but carries no semantic information about which agent-level action issued each operation. Such context is important for PromptCrash to explore the large crash state space and properly attribute crash consistency bugs.

PromptCrash therefore performs agent workload tracing at multiple layers.
At the tool call layer, PromptCrash instrument tracing hooks into the agent’s tool calls and callbacks to record each call’s start and end timestamps. At the system call layer, PromptCrash records every file system call parameters and their intervals, which includes file read/write() operations, metadata operations like create/rename(), and every persistent operations like fsync().

PromptCrash maps each system call to its issuing tool call by matching execution time intervals. For example, any write() to the target file of an apply_patch() call between its start and end timestamps is mapped to that tool call. Crash-state generation (§3.3) uses this mapping to prioritize likely inconsistent crash states during exploration.

To prevent false positives in crash consistency bug reports, PromptCrash verifies every trace and its mapping by replaying the parsed operations from the initial file system tree and checking that the result matches the final recorded workspace snapshot.
We exclude tasks that modify files through mmap because writes to mapped memory bypass write system calls, so PromptCrash cannot capture the modified bytes for exact workspace trace replay and verification.

#### 3.3 Semantic-Aware Crash State Generation

PromptCrash generates crash states from recorded file system operations and fsync() calls. A crash state is the state of persistent storage left behind after a crash and observed after recovery. For each point where a crash may interrupt execution, PromptCrash first replays the trace prefix in program order to produce a normal state. Every normal state is itself a candidate crash state, modeling a process crash or kill that leaves the OS page cache intact.

During a power failure or kernel crash, however, the order in which operations become persistent can differ from program order, and any operation not made durable by a later fsync() may be lost. To generate these crash states, PromptCrash drops each non-durable operation in a prefix along with all later operations that the persistence model orders after it. By default, PromptCrash uses the ext4 ordered journaling abstract persistence model [50, 7]. Under this model, for example, a later metadata update (such as unlink() or rename()) can persist before an earlier write operation, and an in-place overwrite of already allocated blocks can be reordered with surrounding metadata updates unless enforced by fsync().

Pruning crash states with agent semantics. 
Exhaustively checking every candidate crash state does not scale to agent workloads, as a single run can issue up to 15.2 million operations and produce billions of states. Across the agentic workloads we profile in §4.1, 69% of tool calls issue more than three file system calls and 25% of them issue at least 100 file system calls per invocation.

Existing crash consistency checkers avoid state explosion by placing a hard bound on the number of system calls [43], which ignores workload semantics and treat every file system operation as equally important.
In agent workloads, however, not all files and operations carry the same crash consistency risk.
For example, critical application data like input datasets, task outputs, and their backup files are more likely to impact the task success rate than caches, logs, or temporary scratch files. Metadata operations are also likely to cause inconsistencies. When a write operation is not persisted before a metadata update, the metadata change can remain on disk while the written file data is lost after a crash.

Therefore, PromptCrash ranks candidate crash states using the metadata collected from multi-layer tracing (§3.2) and the category of affected files so that higher risk crash states are explored earlier in the search. First, PromptCrash prioritizes crash states that involve unpersisted metadata operations or unpersisted data writes followed by metadata operations. PromptCrash then classifies the files affected by the persistence order into four priority categories: (1) user inputs, (2) critical task state (such as databases, Git metadata, and locks), (3) task outputs, and (4) intermediate files (such as caches, logs, and temporary files).
PromptCrash explores the top ranked crash states in this priority order under a fixed time budget (§4.1).

Tracking dependencies in multi-agent workloads. 
Coding agent frameworks such as Claude Code Agent Teams [2] and GitSwarm [54] partitions large tasks across teams of concurrent agents. These teammates share outputs and coordinate status through the file system using mechanisms like shared task lists or mailboxes. As multiple agents run in parallel, a single total order of file system operations cannot capture cross-agent data dependencies and would generate invalid crash states.
PromptCrash tracks cross-agent dependencies by identifying a read-from ordering whenever one agent reads a file modified by another agent. Therefore, any normal state containing the reader’s later operations must also include the latest visible write operations or metadata updates.
For multi-agent workloads, PromptCrash applies the same persistence model and semantic-aware crash state pruning (§4.5).

#### 3.4 Multi-Layer Crash Recovery

Not every crash state left on disk causes a user-visible tasks failure, because post-crash recovery can potential repair damaged files.
This is especially true for LLM agents, which can tolerate minor inconsistencies by regenerating corrupted files or inferring lost progress from partial workspace state (see our study in §4).
To separate harmless crash states from real crash consistency bugs, PromptCrash executes recovery at both levels: file system recovery to restore file system integrity, and agent recovery to relaunch the agent and resume the task.

File system recovery. 
When a machine reboots after a power failure or kernel crash, the file system runs its own recovery procedure (e.g., fsck [39, 38]) before any user process starts. For example, under ext4 ordered journaling, this step replays committed journal transactions so that internal file system structures (such as inodes and directory entries) remain consistent.
File system recovery, however, lack agent semantic information about which files belong to an agent’s task or which updates form a single atomic agent-level operation. As a result, missing updates from unpersisted writes, truncated files from interrupted tool calls, and cross-file mismatches remain on disk even after file system recovery.

Agent recovery. 
Unlike databases that run deterministic write-ahead log recovery upon restart [42], current mainstream coding agent frameworks do not automatically repair workspace files after an abrupt crash.
In practice, users and agent orchestration frameworks rely on two common recovery mechanisms: cold restart and session resume. To model this behavior, PromptCrash loads each crash state into a fresh container and relaunches the agent task under each supported recovery mode:

• 
Cold restart: starts a new agent session on the recovered disk state using only the original task prompt, without any pre-crash conversation history.

• 
Session resume: reloads the runtime’s saved pre-crash session transcript (e.g., via claude --resume) and prompts the agent to continue the task.

In addition to crash recovery, several agent sandboxes provide proactive prevention mechanisms such as edit-tool checkpoints [2, 23, 3] and tool-call snapshots [24, 16, 60].
However, our study shows that even checkpointing cannot prevent every crash consistency bug. For example, a snapshot taken between tool calls can still split a logical update that spans multiple calls.
Frequent snapshots also adds storage space and I/O synchronization overhead over long agent runs. We further evaluate these prevention mechanisms and their trade-offs across agent benchmarks in §4.4.

#### 3.5 Crash Consistency Testing

PromptCrash first tests each recovered crash state at the file system level by comparing it against oracle states, i.e., normal states aligned with tool call boundaries as if no crash occurred. If a crash state does not match any oracle state, PromptCrash flags it as an inconsistent crash state. An inconsistent crash state indicates a file system level mismatch, such as file content discrepancies or lost metadata. However, an inconsistent crash state does not always cause an agent task failure, because a relaunched agent can sometimes repair or work around partial file damage.

Figure 3: Non-deterministic agent behavior across repeated executions of the Terminal-Bench 2.0 fix-git task. Each row shows one execution and each box is one tool call. (a) Crash-free executions with 90% task success rate. (b) Agent restarts on a crash state after a mid-task crash leaves a stale Git lock. Only 3 of 10 runs detect and remove the stale lock to pass the verification tests.

To confirm bugs that lead to agent task failures, PromptCrash relaunches the agent on each inconsistent state and evaluates the outcome using the benchmark’s test suite. For example, SWE-bench [28] runs the repository’s unit tests to check whether a GitHub issue is resolved, and Terminal-Bench [40] runs verification scripts against the task specification.
PromptCrash also tests oracle states at tool call boundaries to expose inter-tool-call partial updates and partial team recovery failures that occur without file system corruption.

Handling non-deterministic agent behavior. 
Because LLM agents can fail tasks even without a crash and exhibit non-deterministic behavior due to stochastic decoding and dynamic tool choices, PromptCrash handles two factors when attributing failures to crash consistency bugs. First, if the original crash-free agent execution fails the task, we cannot tell whether a failed recovery is caused by the crash or by the agent’s inability to solve the task. PromptCrash therefore only tests states from agent traces that originally passed the benchmark tests.

Furthermore, repeated execution of the same agent task may produce different system call traces and test outcomes. For example, as illustrated in Figure 3, on the Terminal-Bench 2.0 fix-git task, Sonnet passes 90% of repeated runs when no crash occurs. However, a crash that interrupts the git merge command leaves a stale Git lock, causing 70% of relaunches to fail.
To control for this variance, PromptCrash measures both the crash-free baseline and the relaunched crash state over kk repeated trials (kk set to 10). A tested state is reported as a crash consistency bug if its relaunched task success rate drops below the crash-free baseline. Therefore, a crash consistency bug suggests that the underlying file system inconsistency cannot be masked by either file system recovery or the reasoning of a relaunched agent, and degrades end-to-end agent task performance.
In practice, the task performance degradation is severe. Across the 147 Claude Code bugs in our study (see §4), the task success rate drops by an average of 71.4%, with 60.5% of bugs dropping to a 0% pass rate.

#### 3.6 Crash Consistency Bug Categorization

PromptCrash generates a bug report for each tested agent workload and classifies every crash consistency bug by its root cause and damage severity.

Ordering and atomicity violations. 
PromptCrash classifies each crash consistency bug as either an ordering violation or an atomicity violation based on the file system operations involved in the crash states.
Given an unpersisted operation OAO_{A} in an inconsistent state, PromptCrash looks for a persisted operation OBO_{B} such that keeping both or omitting both produces an oracle state. If keeping OAO_{A} without OBO_{B} also produces an oracle state, the bug is an ordering violation (OAO_{A} must persist before OBO_{B}); otherwise, it is an atomicity violation (OAO_{A} and OBO_{B} must persist as one unit). For example, in Figure 1, and are ordering violations because persisting the data write without the later truncation or rename yields an oracle state, whereas and are tool call atomicity violations.

Severity grading. 
For each crash consistency bug, PromptCrash compares every affected file against its oracle state. Each damaged file is categorized by its file category (i.e., user inputs, critical
task state, task
outputs, and intermediate files, see §3.3) and extent of loss (completed missing, partial updates, or stale copy).
For example, in Figure 1, completed destroys the user’s file without any backup copies.

#### 3.7 Implementation

We implement PromptCrash in 10,802 lines of code across three components: an strace-based system call tracer, a C++ crash state generation and replay engine, and a containerized Python testing harness.
Tracing, crash state generation, and file system consistency checking in PromptCrash incur no LLM overhead. LLM API calls are used only for benchmark execution and recovery testing.

To scale end-to-end recovery testing across hundreds of benchmark tasks and their candidate crash states, the Python harness executes independent crash states in parallel inside lightweight Linux containers distributed across CloudLab [18] nodes.
Each node is equipped with two 10-core 2.20 GHz Intel Xeon Silver 4114 CPUs, 192 GB DDR4 RAM, and a 480 GB SATA SSD.
For each candidate crash state, a fresh container reconstructs the crashed workspace, applies the target recovery mechanism, relaunches the agent runtime, and executes the benchmark verification suite.

#### 3.8 Effectiveness of PromptCrash

Figure 4: Inconsistent states and crash consistency bugs detected by ALICE, ParaCrash, and PromptCrash across the TB2 and TB4 benchmark tasks.

Table 2: Crash consistency categories across TB2, TB4, TUA, and SWE with Claude Code models. O1 to O4 are ordering violations (A→BAarrow B, where BB persists before AA); A1 to A4 are atomicity violations. Each cell shows X/YX/Y: crash consistency bugs (XX) and inconsistent states (YY).

| TB2 |
| TB4 |
| TUA |
| SWE |
| Cat. |
| Pattern |
| Consequence |
| Opus |
| Sonnet |
| Haiku |
| Opus |
| Sonnet |
| Haiku |
| Opus |
| Sonnet |
| Haiku |
| Opus |
| Sonnet |
| Haiku |
| O1 |
| write(f) →arrow rename(f,g) |
| g empty or partial updates |
| 1 / 17 |
| 1 / 16 |
| 0 / 16 |
| 0 / 21 |
| 0 / 16 |
| 1 / 17 |
| 1 / 41 |
| 0 / 35 |
| 0 / 34 |
| 5 / 97 |
| 8 / 81 |
| 2 / 99 |
| O2 |
| write(f) →arrow rename|unlink|trunc|create(g) |
| f lost; g modified |
| 3 / 14 |
| 3 / 16 |
| 1 / 15 |
| 3 / 25 |
| 0 / 21 |
| 0 / 17 |
| 11 / 58 |
| 1 / 41 |
| 4 / 60 |
| 0 / 91 |
| 2 / 48 |
| 4 / 98 |
| O3 |
| write(f) →arrow write(g) |
| f stale |
| 0 / 14 |
| 0 / 14 |
| 0 / 8 |
| 0 / 14 |
| 0 / 15 |
| 0 / 11 |
| 0 / 44 |
| 0 / 41 |
| 0 / 38 |
| 0 / 4 |
| 0 / 3 |
| 0 / 2 |
| O4 |
| rename|create|unlink|trunc(f) →arrow overwrite(g) |
| f stale; g overwritten |
| 0 / 0 |
| 0 / 1 |
| 0 / 0 |
| 0 / 0 |
| 0 / 0 |
| 0 / 0 |
| 0 / 32 |
| 0 / 31 |
| 0 / 30 |
| 0 / 0 |
| 0 / 0 |
| 0 / 0 |
| A1 |
| [trunc(f), write(f)] |
| f empty or partial updates |
| 2 / 9 |
| 4 / 10 |
| 0 / 4 |
| 0 / 14 |
| 2 / 16 |
| 0 / 7 |
| 4 / 23 |
| 13 / 34 |
| 5 / 32 |
| 2 / 94 |
| 6 / 60 |
| 5 / 99 |
| A2 |
| [create(f), write(f)] |
| f empty or partial updates |
| 0 / 23 |
| 0 / 25 |
| 1 / 22 |
| 0 / 29 |
| 0 / 26 |
| 0 / 25 |
| 0 / 62 |
| 0 / 58 |
| 0 / 63 |
| 0 / 3 |
| 0 / 2 |
| 0 / 2 |
| A3 |
| [create(lock), …, unlink(lock)] |
| Stale lock |
| 0 / 12 |
| 1 / 9 |
| 0 / 12 |
| 0 / 4 |
| 0 / 1 |
| 0 / 5 |
| 0 / 15 |
| 2 / 9 |
| 0 / 18 |
| 12 / 94 |
| 11 / 61 |
| 26 / 100 |
| A4 |
| [write(f1), …, write(fn)] |
| Subset of files updated |
| 0 / 27 |
| 0 / 28 |
| 0 / 20 |
| 0 / 30 |
| 0 / 24 |
| 0 / 21 |
| 0 / 50 |
| 0 / 42 |
| 0 / 43 |
| 0 / 7 |
| 0 / 3 |
| 0 / 2 |
| Inconsistent file system states |
| 50 |
| 47 |
| 41 |
| 44 |
| 42 |
| 36 |
| 103 |
| 98 |
| 101 |
| 100 |
| 93 |
| 100 |
| Crash consistency bugs |
| 6 |
| 9 |
| 2 |
| 3 |
| 2 |
| 1 |
| 16 |
| 16 |
| 9 |
| 19 |
| 27 |
| 37 |
We compare our PromptCrash against ALICE [50], CrashMonkey [43], and ParaCrash [56] on the effectiveness of detecting crash consistency bugs on Terminal-Bench 2.0 (TB2) and Terminal-Bench 4.0 (TB4) [40] under the same one-hour time budget per task.
As shown in Figure 4, PromptCrash identifies 190 inconsistent states and all 23 crash consistency bugs.
In contrast, CrashMonkey detects 0 bugs, ALICE detects 6 bugs with 447 false positives, and ParaCrash detects only 8 bugs across 187 inconsistent states while generating over 1,200 false positives on harmless files.

Existing checkers miss critical crash consistency bugs as they lack of agent semantics.
CrashMonkey only checks file system level crash consistency, where none of the crash states leads to agent level test failure. In addition, it bounds its workloads to sequences of up to three system calls, whereas agentic tasks issue far more operations.
Both ALICE and ParaCrash are unaware of agent tool call boundaries, so they miss all 10 bugs caused by interrupted tool calls.
In addition, ALICE explores crash states by leaving only one file system operation unpersisted at a time, missing 3 more bugs that require losing multiple operations.
PromptCrash overcomes these limitations by incorporating agent semantics into crash consistency checking, detecting all 23 crash consistency bugs with zero false positives.

### 4 Crash Consistency of Agent Workloads

In this section, we employ PromptCrash to study the crash consistency of popular agentic workloads and answer four key research questions:

• 
Q1:
What crash consistency bug patterns dominate agentic workloads? (§4.2)

• 
Q2:
How do different LLM models affect crash consistency bugs and failure modes? (§4.3)

• 
Q3:
How effectively do post-crash recovery methods restore agent task performance? (§4.4)

• 
Q4:
How do crash consistency bugs scale in multi-agent systems? (§4.5)

#### 4.1 Experimental Setup

We evaluate four agent benchmarks comprising 767 unique tasks: Terminal-Bench 2.0 (TB2) and Terminal-Bench 4.0 (TB4) [40] for containerized software engineering and system administration workflows (TB2 and TB4 contain non-overlapping tasks), TUA-Bench (TUA) [11] for terminal-driven desktop and office file tasks, and SWE-bench Verified (SWE) [28] for repository-level GitHub issue resolution. Individual traces reach up to 15.2 million file system operations in a single run (§3.3).

Our default configurations uses Claude Code harness with three variants, Opus 5.5, Sonnet 5.5, and Haiku 5.5.
To evaluate model sensitivity (§4.3), we also run Codex with GPT-5.6 luna, GPT-6.1 Sol, Terra, and GPT-6 Astra.
All models run at their default reasoning effort, and all experiments execute in isolated containers under the ext4 abstract persistence model (§3.3) with cold restart recovery (see §4.4 for the effectiveness of other recovery mechanisms).
In our study, agent workload tracing consumes 2.1 billion LLM tokens and crash consistency testing consumes 16.7 billion tokens, costing roughly $3.3K in total at API pricing. This token usage comes solely from running the agent workloads. As with existing crash consistency checking tools, PromptCrash itself incurs no additional LLM token or API cost.

#### 4.2 Crash Consistency Bugs and Root Causes

Dominant failure patterns across agent benchmarks. 
Table 2 classifies inconsistent states and bugs across all Claude Code configurations on TB2, TB4, TUA, and SWE into eight categories.
Four of them are ordering violations (O1 to O4, where the file system persists operation BB before operation AA on power loss, violating their program order), and four are atomicity violations (A1 to A4, where multiple file system operations that must persist as one unit are only partially persisted after a crash).

Across the four benchmarks, PromptCrash identifies 147 bugs in total (51 ordering and 96 atomicity). Common failure patterns include O1 (a file rename persists while the earlier write to the source file does not) and A1 (a file is truncated before its new content is written). It is worth noting that not all inconsistent states lead to crash consistency bugs or agent task failures. For example, O3, O4, and A4 all generate file system level inconsistencies, but they do not cause any agent level task performance degradation.

Figure 5: Agent recovery from a corrupted spreadsheet on TUA-bench task 014-pivot-promo-revenue (Claude Code with Sonnet). Because LibreOffice renames the temporary file before calling fsync(), power loss persists the rename while losing the trailing ZIP index. After crash recovery, the relaunched agent scans the ZIP headers, inflates all 18 entries, and recovers the file.

Figure 5 illustrates this behavior on TUA task 014-pivot-promo-revenue, where a relaunched agent diagnoses a corrupted user file and rebuilds it from surviving bytes.
Following in Figure 5, LibreOffice renames a temporary file over the spreadsheet before calling fsync().
A power failure can therefore persist the rename while losing the trailing ZIP index of the spreadsheet, making the file unreadable.
When standard tools fail to open the damaged workbook after crash recovery, the relaunched agent inspects the raw file bytes directly.
It scans the archive to locate and extract all 18 intact ZIP entries, then repacks them into a valid spreadsheet.
After repairing the file, the agent passes all tests with a 100% success rate despite the file corruption left by the power failure.

Insight 1: Agent crash consistency bugs come from both ordering and atomicity violations, with atomicity violations accounting for nearly two-thirds of bugs. However, file system level inconsistencies do not always cause agent failures or degrade task performance.

Table 3: Crash consistency bugs by the category of damaged file across four benchmarks.

| File category |
| TB2 |
| TB4 |
| TUA |
| SWE |
| All |
| User inputs |
| 11 |
| 3 |
| 21 |
| 26 |
| 61 |
| Backup files |
| 2 |
| 3 |
| 16 |
| – |
| 21 |
| Git metadata |
| 2 |
| 0 |
| – |
| 8 |
| 10 |
| Lock files |
| 1 |
| 0 |
| 2 |
| 49 |
| 52 |
| Databases |
| 1 |
| – |
| 2 |
| – |
| 3 |
| All |
| 17 |
| 6 |
| 41 |
| 83 |
| 147 |
Figure 6: Attribution of inconsistent states (left, 499 relaunched Claude Code tasks) and crash consistency bugs (right, 147 bugs) by source command across TB2, TB4, TUA, and SWE. Agent-generated commands (blue) account for 82 of 147 bugs (56%), led by Python scripts and document save calls, whereas the atomic built-in edit tools of Claude Code cause zero confirmed bugs.

Bug distribution across file categories. 
Table 3 breaks down the 147 Claude Code bugs by the category of damaged file across all four benchmarks, showing a strong correlation between file category and workload type. Overall, user inputs and lock files account for over 71% of all bugs.
On TUA-bench in particular, 37 of 41 bugs damage user inputs or backup files as agents edit spreadsheets, presentations, and documents in place or create unpersisted backups before editing.
On SWE-bench, the dominant bugs shift to version control-related states, with lock files (49 of 83) and Git metadata (8 of 83) accounting for 69% of all SWE bugs. When a crash leaves a stale Git lock or corrupted index, git checkout can fail after the agent relaunches.

Bug attribution by source command. 
To further identify which commands introduce the failures, Figure 6 attributes each crash consistency bug to its source command.
Commands generated by the agent itself account for 82 of the 147 bugs (56%). Within the agent commands, Python and Node scripts cause the most bugs (34 of 152 tasks), followed by document save functions from Python libraries.
In contrast, the built-in edit tools of Claude Code cause no bugs because they write to a temporary file, call fsync(), and rename it over the target file. However, Claude Code still suffers severe data loss because agents often bypass those tools with custom scripts, shell redirects, and document save function calls.

Insight 2: Unlike traditional applications with static I/O paths, LLM agents dynamically compose shell scripts and invoke external tools that bypass atomic runtime editors, causing unrecoverable data loss and task failures.

#### 4.3 Sensitivity to Agent Runtime and Model

Figure 7: Crash consistency bugs and agent task success rate decrease across Claude Code and Codex models on the TB2 and TB4 benchmarks.

Figure 7 compares crash consistency bugs and task success rate decreases across Claude Code and Codex models on TB2 and TB4.
We observe that these metrics vary widely across runtimes and models.
This is because the native file edit tools of Claude Code perform atomic file updates, whereas the Codex apply_patch tool rewrites files in place. Different models also vary in how often they rely on custom shell commands and scripts instead of built-in editors.

Stronger models can trigger more bugs. 
More capable models do not avoid crash consistency bugs and can even trigger more of them.
On TB2 and TB4, Opus and Sonnet trigger 9 and 11 bugs compared to 3 for Haiku, with their task success rate decreases reaching more than 20%.
Similarly, on TUA-bench, Opus and Sonnet each trigger 16 crash consistency bugs compared to 9 for Haiku.

Figure 8: Case study on TUA-bench 021-fill-ramp-chart task with two Claude Code models. The stronger model Opus creates an unsynced backup before editing in place, destroys both copies on crash, whereas the weaker model Sonnet stages its edits in a new file and preserves the spreadsheet.

To further understand this counterintuitive pattern, we present a case study on TUA-bench 021-fill-ramp-chart task in Figure 8, where the agent must update an .xlsx file in place.
Under crash-free executions, both models passes the test.
However, their different write patterns eventual lead to different crash consistency behaviors.
The stronger LLM model Opus takes an extra precaution by copying the spreadsheet to /tmp/backup.xlsx and rewriting the original in place, without calling fsync().
A crash before the write to backup and after truncation of the original file empties both file copies, which reduces the tasks success rate from 100% to 0%. In contrast, Sonnet stages its edit in a new file before LibreOffice recalculates and calls fsync() on the output, preserving the data integrity of the spreadsheet across all tested crash states in our study.

Insight 3: Stronger LLMs do not prevent crash consistency bugs and can produce even more of them. Ensuring crash safety requires coordination across the model, agent runtime, and underlying file system.

#### 4.4 Effectiveness of Crash Recovery

We further evaluate the effectiveness of four post-crash recovery mechanisms for agentic LLM workloads: cold restart, session resume, edit-tool checkpoints, and durable tool-call snapshots.
As introduced in §3.4, cold restart launches a fresh agent session on the recovered storage state without prior history, whereas session resume reloads the saved pre-crash history to continue the task.
In addition, we also consider two proactive recovery mechanisms.
Edit-tool checkpoints (used by Claude Code [2], Copilot CLI [23], and Cursor [3]) save backup copies of files modified by built-in edit tools at each user prompt (excluding shell commands).
Durable tool-call snapshots (used by agent sandboxes such as Planarian [24], DeltaBox [16], and Crab [60]) checkpoint the entire workspace between tool calls to improve crash recoverability across failures.

Table 4: Remaining crash consistency bugs across recovery mechanisms (185 bugs in total, 147 from Claude Code and 38 from Codex).

| Mechanism |
| Bugs |
| Key limitation |
| Cold restart |
| 185 |
| No session context |
| Edit-tool checkpoint |
| 158 |
| Ignores shell commands |
| Session resume |
| 115 |
| Can resume from damaged files on disk |
| Tool-call snapshot |
| 20 |
| Multi-call semantic gaps; Storage overhead |
Figure 9: Task failure of tool-call snapshots on the TB4 coq-block-bound task (Codex Astra). Dashed lines mark tool call boundaries where durable snapshots are taken. Because the agent cuts the target theorem out of Main.v (shown as proof.v) before appending lemmas, intermediate snapshots lack the theorem, which a cold-restarted agent without the pre-crash transcript cannot recover.

Table 5: Multi-agent crash consistency bugs across 9 CooperBench tasks by failure categories, coordination protocol, and team size NN. T1 to T3 capture failures unique to multi-agent teams, and a single task can trigger bugs across multiple classes.

| Blackboard |
| Message Passing |
| GitSwarm |
| Class |
| Description |
| NN=2 |
| NN=4 |
| NN=8 |
| NN=2 |
| NN=4 |
| NN=8 |
| NN=2 |
| NN=4 |
| NN=8 |
| Ordering and atomicity violations (O1 to A4, Table 2) |
| 5 |
| 4 |
| 8 |
| 3 |
| 3 |
| 3 |
| 3 |
| 2 |
| 0 |
| T1 |
| Orphan updates |
| 0 |
| 0 |
| 2 |
| 0 |
| 0 |
| 0 |
| 2 |
| 0 |
| 1 |
| T2 |
| Damage propagation |
| 7 |
| 7 |
| 6 |
| 8 |
| 8 |
| 5 |
| 2 |
| 2 |
| 1 |
| T3 |
| Partial team recovery |
| 5 |
| 6 |
| 7 |
| 3 |
| 6 |
| 4 |
| 0 |
| 0 |
| 0 |
| Total crash consistency bugs |
| 17 |
| 17 |
| 23 |
| 14 |
| 17 |
| 12 |
| 7 |
| 4 |
| 2 |
Table 4 compares the crash consistency of four recovery mechanisms. Cold restart recovery has 185 crash consistency bugs (147 from Claude Code and 38 from Codex) across the four benchmarks (TB2, TB4, TUA, and SWE).
Session resume reduces remaining bugs to 115 by using session history to help the agent work around missing intermediate files, but it cannot recover user data that is missing from both disk and context.
Edit-tool checkpoints fail to prevent 158 crash consistency bugs. This is because they only checkpoint files modified by built-in editors while leaving files changed through shell commands unprotected. As a result, partial rollbacks can create cross-file mismatches, such as source files rolled back behind committed git history.

Durable tool-call snapshots are the most effective mechanism we evaluate as they reduce the remaining bugs to 20.
Despite their effectiveness, these snapshots carry both performance and correctness limitations.
Across I/O-intensive tasks in our benchmarks, taking a durable snapshot after every tool call incurs up to 34.6% execution time overhead and 14.1×× storage overhead. Taking snapshots at a coarser granularity reduces this cost, but increases the amount of task progress lost on a crash.
Moreover, even with tool-call snapshots, crashes can still expose bugs that violate the semantics of agentic workloads. These bugs fall into three patterns:

• 
Splitting multi-call logical updates. When a single logical update spans multiple tool calls, a snapshot may be taken partway through. A crash between calls then restores a file system state that is valid on disk yet semantically incomplete for the agent to resume the task. This pattern accounts for most of the remaining bugs under durable tool-call snapshots (15 of 20 bugs).

• 
Unsynchronized session history. Even with tool-call snapshots, agent runtimes often append to the session log without calling fsync(). As a result, a crash can persist the workspace snapshot for a completed tool call while losing the corresponding session history entry, leaving a resumed agent with a mismatch between the workspace state on disk and its saved session transcript.

• 
Misleading workspace states. Durable snapshots can preserve incorrect intermediate edits that the agent has not yet reverted, forcing a restarted agent to work from broken changes on disk. Conversely, a snapshot taken after the final edit can restore a completed workspace, causing a cold-restarted agent without session context to over-edit the finished solution.

To further illustrate how tool-call snapshots still fail, Figure 9 shows the execution of Terminal-Bench 4.0 task coq-block-bound with Codex Astra model.
The task asks the agent to prove target_theorem in Main.v (shown as proof.v) without changing its statement.
An initial cat call reads proof.v into the session history.
Because Coq requires helper lemmas to appear before the theorem that uses them, the agent invokes a python function call to cut target_theorem out of proof.v so it can append lemmas across a sequence of tool calls, before a final cat call restores the theorem and its proof from the session history.
Even with durable tool-call snapshots, any crash during the window between the cut and the final append could restore an inconsistent snapshot with no theorem in the file.
After a cold restart without the pre-crash session transcript, the agent cannot locate the missing theorem and fails to complete the task.

Insight 4: Tool-call snapshots prevent many crash consistency bugs for agentic workloads, but they incur non-trivial storage overhead and cannot guarantee full crash safety. Closing the remaining gaps requires snapshot mechanisms that account for agent semantics, such as grouping logical updates that span multiple tool calls into atomic units.

#### 4.5 Multi-Agent Crash Consistency

Coding agents increasingly run in multi-agent teams that split a task across concurrent sessions and coordinate through the file system.
We extend PromptCrash to multi-agent workloads and evaluate three coordination protocols on 9 CooperBench [30] tasks with Claude Sonnet 5.5: blackboard [2] (agent teams that update shared task JSON files in place and exchange messages through mailbox files), message passing [26, 51, 2] (agent teams that pass messages by renaming inbox files), and version control (GitSwarm [54], where peer agents work in separate git worktrees and coordinate by committing to a shared repository).
In blackboard and message passing, agents in the team share a single working tree and .git/index under a lead agent, whereas GitSwarm isolates the edits of each agent into its own worktree.

Table 5 summarizes the crash consistency bugs across coordination protocols and team sizes.
With team size equals to two, blackboard triggers 17 crash consistency bugs and message passing triggers 14, compared to only 7 bugs in GitSwarm.
In blackboard and message passing, teammates share a single working tree and .git/index, so a crash in one agent corrupts shared files or leaves a stale lock that blocks the entire team.
In contrast, GitSwarm isolates source edits into per-agent worktrees, so most crashes affect only rewritable coordination logs and restarted agents can continue from their surviving worktrees.

It is worth noting that single-agent crash consistency violations (O1 to A4) also reappear in multi-agent teams. For example, in-place JSON rewrites can overtake earlier inbox renames (O4), unpersisted inbox renames can leave empty mailbox files (O1), and unpersisted git commits can leave empty objects.
More importantly, multi-agent workloads also introduces the following three unique failure patterns:

• 
T1: Orphan updates. Teammates read peer coordination files through the page cache, so one agent can act on a write that is visible in memory but not yet durable on disk. If power fails, the resulting action persists while its triggering message is lost, such as code edits built on a missing assignment or a task marked complete without its report. Although each file stays intact, the team recovers to an inconsistent global state [19]. Atomic rename cannot prevent T1 because readers still see unpersisted data.

• 
T2: Damage propagation. Because Claude Code teammates share a single working tree and .git/index, an interrupted git command from one agent leaves a stale index.lock that blocks all teammates and the test grader. Every crash recovery fails because no agent removes a lock created by another session. Even in GitSwarm, the shared repository can propagate corruption across teammates. For example, an empty Git object can break later commits from other agents, and stale nomination records elect an outdated commit across the team.

• 
T3: Partial team recovery. Although Claude Code saves the session history of every member, recovery from crash restores only the lead agent by default [2]. Because the lead session history still lists active teammates and in-progress tasks, a plain session resume stalls waiting for missing teammates or forces the lead to redo the entire team workload. This failure scales with team size and fails roughly half of Claude Code tasks even without file corruption. Explicitly notifying the lead of the crash allows it to spawn replacement teammates and recover. GitSwarm also avoids T3 because each agent resumes its own session.

Insight 5: Multi-agent workloads introduce new crash consistency failures that scale with team size, including orphan updates, cross-agent damage propagation, and partial team recovery. Ensuring crash safety for agent teams requires isolating per-agent workspaces, persisting coordination files before publish, and coordinating recovery across all concurrent team members.

### 5 Related Work

Crash consistency testing. 
Prior work checks crash consistency in single node applications [50], distributed storage systems [1, 52], local file systems [7, 43, 31], persistent memory storage [34, 21], and parallel HPC I/O stacks [57, 56]. Model checking [62, 61] and formal verification [55, 33] check or prove crash safety in storage implementations.
These checkers often assume fixed programs with static write protocols, short workloads, and deterministic recovery routines.
In contrast, LLM agents dynamically compose a new write workflow for every task, mixing built-in file edit tools with shell commands and external utilities.
Moreover, agent recovery is inherently non-deterministic: repeated restarts from the same crash state can produce different outcomes [47, 4], and an agent can often mask or repair local file corruption through reasoning.
Unlike existing checkers, PromptCrash incorporates agent workload semantics to explore crash states efficiently and statistically evaluates end-to-end recovery outcomes to identify real agent crash consistency bugs.

Agent system reliability. 
Recent work studies software bugs and runtime failures in coding agents under normal execution [64, 66].
To safeguard against such software error and untrusted actions, coding agents implement mechanisms such as edit-tool checkpoints and Git rollbacks [2, 23, 3, 46].
Building on these mechanisms, research prototypes further explore transactional tool execution [12, 49, 41, 10], shared execution logs [25, 5, 6], workspace snapshots [60, 16, 24], and agent-native file systems [67].
However, these systems primarily target logic errors or security isolation rather than abrupt power loss.
In this work, we model multi-layer crash recovery (§3.4) and evaluate existing recovery mechanisms under file system crashes (§4.4). Our study uncovers that these mechanisms can leave critical files unpersisted and that even durable tool-call snapshots such as Crab [60] fail to guarantee full crash safety.
These findings show that classic storage durability techniques [42, 22, 9, 19, 44, 27] must be co-designed with agent workload semantics to ensure crash-safe agent execution across power loss.

Agent memory and multi-agent coordination. 
Modern LLM agents increasingly rely on persistent storage to manage long-term memory, storing it in local files [2, 46], organizing it into directory hierarchies [68], offloading it to external storage [48], or managing updates through transactions [14].
Multi-agent systems similarly rely on shared files to coordinate concurrent agents, using message pools and documents [26, 51], blackboards [20], Git repositories [54], and shared workspaces [2, 13, 35].
To improve reliability in these settings, recent studies analyze multi-agent collaboration failures [30, 8, 65] and propose concurrency control over shared state [37, 63] to prevent runtime issues such as stale reads and lost updates.
However, these efforts address coherence among live agents under normal execution rather than crash consistency across power loss.
PromptCrash complements this line of work by tracking cross-agent file dependencies to test multi-agent coordination protocols under file system crashes (§4.5).
Our study shows that crash-safe multi-agent coordination requires not only runtime concurrency control, but also per-agent workspace isolation, durable coordination protocols, and coordinated recovery procedure.

### 6 Conclusion

We present PromptCrash, a cross-layer crash consistency checking framework that conducts semantic-aware crash state exploration for agentic LLM workloads.
PromptCrash identifies 185 crash consistency bugs in Claude Code and Codex agents across four widely-used agent benchmarks.
It further uncovers unique crash consistency bugs in multi-agent workloads that closely depend on their coordination protocols.
Our study shows that stronger models, atomic built-in editors, and snapshot mechanisms are not sufficient to ensure full crash safety.
Achieving crash-safe agent execution requires cross-layer coordination across the agent runtime and file systems.
