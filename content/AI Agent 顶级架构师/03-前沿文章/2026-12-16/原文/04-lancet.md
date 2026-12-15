# 原文存档｜Fast Agent-native Filesystem Recovery via Dependency-Guided Rollback with Lancet

> 来源：arXiv 2612.19986　｜　日期：2026-12-12
> 原文链接：https://arxiv.org/abs/2612.19986
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Agent-native filesystem recovery is important for long-running tasks to rollback from user-unexpected file/directory modifications (e.g., due to LLM hallucination). However, existing approaches rollback all effects after a checkpoint, including effects on unrelated files/directories, wasting 54.02%–56.98% of task progress and increasing the token cost and time during recovery.

We propose Lancet, a new agent-native filesystem recovery framework that enables fast recovery after rollback. Our key idea is dependency-guided rollback, which undoes the dependent effects to user-specified files/directories while preserving other unrelated effects. However, this faces challenges such as the difficulty of identifying related effects and inconsistency between filesystem states and agent context. We thereby introduce techniques such as state tracer and state synchronizer to make dependency-guided rollback efficient and reliable. We implement Lancet on Linux OverlayFS over Ext4 and XFS, and integrate it with SWE-agent and Codex. Experiments driven by microbenchmarks and real-world workloads consistently show that Lancet limits effects by the user-specified files/directories, accelerating task recovery and reducing token cost.

### 1 Introduction

Recently, LLM agents, with a large language model (LLM) for reasoning and a harness for context management, are increasingly used in coding, office tasks, and system administration [1, 2, 3, 4, 5, 6]. The heart of LLM agents is tool using, where LLM selects tools (similar to function, e.g., read/write) and harness conducts tool calls to execute them. Tool calls modify filesystem states and produce effects on filesystems.

Unfortunately, LLM agents are prone to LLM hallucination [7, 8, 9], which causes user-unexpected tool calls and unsatisfactory modifications to files/directories. These unexpected modifications can accumulate and propagate to subsequent LLM reasoning and tool calls, leading to the final task failure [7, 8, 9]. To address this issue, filesystem for agents should support rollback, which allows agents to undo the effects of unexpected tool calls, and then redo the task from the rollbacked point [10, 11, 12], which we refer to as recovery.

Agent-native filesystem that uses filesystem checkpoint/restore, are proposed to support filesystem rollback and agent recovery. DeltaBox reduces the cost of frequent checkpoints via runtime layer switching [13], Crab uses agent turns to guide checkpoint capture [12]. BranchFS supports commit and abort through nested copy-on-write branches [11], and try uses semisolates to isolate and inspect filesystem changes before applying them [10]. Consequently, these works significantly improve the task success rate by 12.62%–46.67% via fast task recovery.

Despite these advances, we find that agent recovery is still deficient as these works rollback all effects after a checkpoint, including effects on unrelated files/directories.
Our motivation study (§3) show that there exist 86.8% of 946 clean agent traces (in SWE [1] and Terminal-Bench [14]) in where tool calls modify unrelated files or directories. Our further analysis shows that exsiting approaches rollback 54.02%–56.98% of unrelated effects, thereby significantly increasing the token cost and time during recovery (as LLM agents need to redo unrelated tool calls for recovery).

We thereby present Lancet, an agent-native filesystem recovery framework enables fast recovery after rollback. Our key idea is dependency-guided rollback, which undoes the dependent effects to user-specified files/directories while preserving unrelated effects. Specifically, Lancet identifies and follows the dependencies between tool calls of the user-specified files/directories to undo the effects selectively, and LLM agents recover without discarding unrelated effects.

However, designing a fast dependency-guided rollback system for agent-native filesystems is non-trivial, we thereby propose an array of techniques for Lancet: (1) to track dependencies between tool calls, we propose a state tracer to track filesystem operations (e.g., write/read) in an inode-centric manner, forming a directed tool-call dependency graph; (2) to identify affected tool calls, we propose a rollback set selection algorithm to identify the rollback set SS for user-specified files/directories, including affected tool calls (e.g., write(A) and read(A) in Figure 1) while preserving unrelated effects (e.g., write(E)); (3) to synchronize filesystem states and agent context (e.g., input prompts and LLM outputs), we propose a state synchronizer to restore compatible file versions and remove the corresponding call/result pairs from agent context, while preserving unrelated effects. Together, these techniques make dependency-guided rollback efficient and reliable.

We implement Lancet on Linux OverlayFS with Ext4 and XFS as backing filesystems, and integrate it with SWE-agent and Codex. Our evaluation covers 400 microbenchmark trajectories and 541 tasks from SWE-Bench Lite [15] and Terminal-Bench [14]. The experimental results suggest that Lancet can remove all affected tool calls and retains 100% of unrelated work in the microbenchmarks. On real-world workloads, it reduces token consumption relative to a state-of-the-art approach by 17.55–23.45% on SWE-Bench Lite and 25.39–44.69% on Terminal-Bench.

In a nutshell, this paper makes three contributions:

• 
We analyze LLM agent traces on SWE-Bench Lite and Terminal-Bench.
Unrelated work often intervenes between a tool call and another that
depends on it. Rollback to an earlier checkpoint discard that
work and force the agent to repeat otherwise valid tool calls (§3).

• 
We propose dependency-guided rollback across filesystem states and agent context.
Lancet tracks file dependencies and values reused from tool
results to identify affected tool calls, combine compatible file versions,
and synchronize agent context while retaining unrelated work
(§4).

• 
We implement Lancet on OverlayFS over Ext4 and XFS for SWE-agent
and Codex. Lancet removes affected tool calls, preserves unrelated work,
and reduces token use and workflow time on real-world tasks, with low
checkpoint resource overhead on both backing filesystems (§5).

### 2 Background

#### 2.1 LLM Agents and Effects

LLM agents are widely used in software development for refactoring,
documentation, and testing [16].
In the 2026 Stack Overflow Developer Survey, 65.9% of 17,464 respondents
reported using coding assistants or agents at work [17].

#### An introduction to the LLM agent.

An LLM agent is a software system in which an LLM selects tools and a harness
invokes them to complete a user-specified task [18, 1]. Each
invocation is a tool call, through which the agent reads files, edits code,
or executes programs as the task proceeds. These tool calls produce effects
on both on-disk filesystem states and in-memory agent context.

#### On-disk filesystem states.

Filesystem states include the files/directories present
in the workspace, file contents, and metadata (e.g., permissions) [1, 2].
Filesystem changes persist after a tool call completes. The workspace retains both edited sources and generated artifacts, allowing changes to propagate through files as execution continues. For example, a build reads the edited
sources and writes an executable. Reverting the source edit leaves the faulty
executable on disk.

#### In-memory agent context.

Agent context contains messages supplied
to the model on a given turn, including system instructions, user messages,
and tool results (outputs returned by tool calls) [19, 20].
For example, the agent passes an executable filename returned by the build to a later
test invocation [18, 21]. Deleting the executable leaves
the filename in context as long as the build result remains there. These messages carry instructions and observations that guide later model decisions. File changes do not automatically revise agent context, leaving references to earlier file versions.

Figure 1: Rollback scopes for interleaved tool calls.
A–E denote files. Red tool calls are faulty or affected; green
tool calls are unrelated. The dotted outline selects the write to A;
other outlines mark checkpoint or branch scopes. The arrow denotes a file dependency between tool calls.

#### 2.2 LLM Agents Need Rollback and Recovery

However, LLM hallucinations cause unexpected tool calls and
unsatisfactory modifications to files/directories [7, 8, 9].
In the 2025 Stack Overflow Developer Survey, 66% of respondents
to a question about problems with AI tools (n=31,476n=31{,}476) reported
solutions that were “almost right, but not quite” [22].
Among 567 Claude Code-assisted pull requests, 45.1% of merged
requests were revised [16].

#### Rollback and Recovery.

Rollback undoes the effects of unexpected tool calls on
files/directories, while recovery resumes task execution from
the restored state after rollback. Frequent errors and revisions
make efficient rollback essential for reducing the time and cost
of agent recovery.

#### Limitations of traditional rollback systems.

Traditional rollback systems (e.g., Git) restore earlier revisions of
tracked files, but tool calls also modify file relationships, metadata,
and files/directories outside version control. Git records file contents
and limited mode information, but not hard-link relationships, ownership,
or complete permission settings [23, 24].
Restoring tracked contents therefore leaves some filesystem changes
and untracked outputs in place. These limitations motivate rollback
support at the filesystem layer, which manages file relationships,
metadata, and the creation or deletion of files/directories.

#### 2.3 Agent-native Filesystems for Rollback

Recently, agent-native filesystems have been developed to address these
limitations by providing rollback mechanisms (e.g., checkpoint/restore and
branch abort) that undo the effects of unexpected tool calls and enable agents
to recover by resuming tasks from restored states. DeltaBox reduces checkpoint
cost through runtime layer switching [13], and Crab uses agent turns
to guide checkpoint capture [12]; BranchFS supports branch
commit/abort [11], while try isolates filesystem changes for
inspection before application or discard [10]. These approaches
differ in which effects they undo, as illustrated by the rollback scopes in
Figure 1. Tool call 4 writes an incorrect value
to A, which call 6 reads, while updates to B, C, D, and E remain valid and unrelated.

Table 1: Rollback granularity for LLM agents.
Numbers and A–E refer to tool calls and files in Figure 1.
Keeps lists the unrelated file updates retained after rollback.

| Tech. |
| Type |
| Scope |
| Keeps |
| try [10] |
| Specified call |
| Write to A |
| B, C, D, E |
| DeltaBox [13] |
| Pre-call |
| 4–6 |
| B, C, D |
| Crab [12] |
| Turn checkpoint |
| 3–6 |
| B, C |
| BranchFS [11] |
| Branch abort |
| Branch (1–6) |
| — |
| Lancet |
| Dependency-guided rollback |
| 4, 6 |
| B, C, D, E |

#### Specified call.

try isolates filesystem changes in semisolates for inspection
before application or discard [10]. However, rollback only undoes
the filesystem effects produced by the specified tool call, leaving related
effects. In Figure 1, discarding the write to A
leaves tool call 6 affected because try does not support rollback of related
tool calls.

#### Pre-call.

Restoring a checkpoint taken immediately before a selected tool call undoes
that call and every subsequent call. DeltaBox pairs DeltaFS layer
switching to return both to the same
checkpoint [13]. In Figure 1, restoring the checkpoint
before tool call 4 discards the unrelated update to E because DeltaBox
applies rollback to all subsequent calls without distinguishing affected calls from
unrelated calls.

#### Turn checkpoint.

Turn checkpoints start at agent turn boundaries. Crab selects checkpoint state
from observed OS effects and overlaps capture
with execution [12]. Rollback at turn boundaries does not separate affected and unrelated
calls within a turn. In Figure 1, restoring
the checkpoint before Turn 2 discards D, written before the faulty call 4,
and the later unrelated update to E.

#### Branch abort.

A branch or transaction boundary extends rollback to the entire speculative
execution.
BranchFS provides nested copy-on-write branches with commit/abort [11]. In Figure 1, aborting the leaf branch
discards all four unrelated updates to B, C, D, and E because BranchFS removes
all changes in the aborted branch, including unrelated updates made before and
after the faulty write to A.

Table 1 shows which unrelated file updates each mechanism retains in this example. Discarding only the faulty file effect retains related tool calls, while checkpoint rollback and branch abort discard unrelated work.
Even the checkpoint immediately before tool call 4 loses the valid update to E.
Lancet follows dependencies to remove affected tool calls while retaining
unrelated work. Building on this example, §3 measures how often these tool calls
interleave and the work discarded by each rollback scope.

### 3 Observations and Motivation

#### 3.1 Rollback Opportunities in Real-world

The example in §2.3 shows how checkpoint rollback
undoes an unrelated update. How often do these updates fall inside the
rollback scope in practice? We examine LLM agent traces for work
between a tool call and related later calls.

Figure 2: File dependencies and interleaving in real traces.
Percentage of complete clean traces with (a) file dependencies
and (b) dependency interleaving across files and agent context.
SWE and TB denote
SWE-Bench Lite and Terminal-Bench; NN lists trace counts for SWE-agent,
then Codex, for each benchmark separately.

#### Dependencies between tool calls.

By a dependency between tool calls, we mean that a later call relies on
filesystem states or tool results produced by an earlier call. For example,
in Figure 1, tool call 6 depends on tool
call 4 because it reads the value that call 4 writes to A, while tool call 5
updates E and remains unrelated to the changes to A.

#### Methodology.

SWE-agent and Codex each run 300 SWE-Bench Lite [15] and 241
Terminal-Bench [14] tasks with live LLM calls and no injected faults. Of
1,082 finished runs, we analyze 946 complete traces, including failed attempts and
traces without interleaving; 38 partial traces and 98 invalid captures are reported
separately. We trace file accesses and reuse of tool results to identify
dependencies, treating calls with uncertain context dependencies as related. Useful tool calls
access task files or build artifacts, or return nonempty task results; we exclude
adapter polling, patch retrieval, and submission. Codex read tracing covers traced
processes and their descendants; directory-existence checks exclude failed lookups.
Interleaving requires useful calls i<j<ki<j<k: ii changes files or returns a
result, kk depends on ii, and jj does not depend directly or indirectly on ii and
remains valid after removal of ii.

#### Observation #1. Unrelated work often occurs between tool calls
linked by dependencies.

Tracing dependencies through files and tool results, we find unrelated
tool calls between related tool calls in 821 of 946 complete traces
(86.8%, Figure 2(b)). On SWE-Bench Lite,
we find this pattern in 266/297 SWE-agent traces (89.6%) and 257/257 Codex
traces (100%). On Terminal-Bench, this occurs in 145/223 SWE-agent traces
(65.0%) and 153/169 Codex traces (90.5%). Interleaving therefore occurs
in at least 65% of traces for every combination of agent and benchmark.
Figure 1 illustrates this interleaving:
tool call 4 writes an incorrect value to A, which call 6 reads, while
call 5 makes an unrelated update to E in between. Restoring the checkpoint
before tool call 4 removes the faulty write and the related read, but also
undoes the valid update to E. As supporting data, Figure 2(a)
reports at least one file dependency in 245/297 SWE-agent and 256/257 Codex
traces on SWE-Bench Lite (82.5% and 99.6%) and in 125/223 SWE-agent and
149/169 Codex traces on Terminal-Bench (56.1% and 88.2%). This interleaving means that checkpoint rollback also discards unrelated
effects, even when the checkpoint is captured immediately before the faulty tool call.

#### 3.2 Rollback Scope Analysis

We often see unrelated work between related tool calls in real agent
traces (§3.1), just as in the rollback
example in §2.3. This raises two questions.
(1) Do existing rollback scopes discard a substantial amount of valid work?
(2) What determines how much they discard? On a live task, the sequence of tool calls varies from one run to the next. We therefore use scripted microbenchmarks to control trajectory length,
fault position, and recorded dependencies.

#### Methodology.

We compare the Ideal oracle with four competitors: try, Crab,
DeltaBox, and BranchFS. The Ideal oracle uses the scripted dependencies to withdraw the faulty
tool call and related calls while preserving every unrelated file update and
tool result. The original systems differ in the state they restore
(e.g., BranchFS discards the filesystem changes in a branch). To compare rollback of
filesystem states and agent context under the same conditions, we implement
the four policies in Table 1 on a common OverlayFS runtime.
All baselines receive the same faulty tool call and use the smallest rollback
set their policies permit to retain unrelated work. The Crab baseline
additionally receives the affected turns and withdraws every call in them.

#### Microbenchmark.

The microbenchmark contains 400 scripted tool-call trajectories. Of these,
100 vary trajectory length, 90 vary fault position, and 210 vary dependencies
and interleaving while keeping length and fault position fixed. Each turn
contains 16 tool calls executed by scripts without invoking the model. We count
affected calls removed and unrelated calls discarded.
We also refer to unrelated tool calls as valid calls. Percentages discarded
use all unrelated calls as the denominator.

#### Observation #2. Rollback discards more work as unrelated
tool calls accumulate within its scope.

We first vary trajectory length while keeping four tool calls affected. In
Figures 3(a)
and 3(b), increasing the trajectory from 16 to 160
tool calls raises the mean number of unrelated calls discarded from 12 to 56.8 for
Crab, from 8 to 116 for DeltaBox, and from 12 to 156 for BranchFS. At length 160,
these policies withdraw 60.8, 120, and 160 calls, respectively, although only four
calls are affected. The Ideal oracle withdraws only those four calls at every length.
The additional loss comes from unrelated work accumulated within
the rollback scope; the affected set remains fixed.

Figure 3: Work discarded by rollback across trajectory lengths and dependency patterns.
(a, c) Unrelated tool calls discarded; (b, d) tool calls in the rollback set.
(a, b) Trajectory length varies with four affected calls.
(c, d) The affected fraction varies among later calls in trajectories of length 160
with a fixed fault position. Points average ten cases.
Shaded bands in (b)–(d) show the corresponding 95% case-bootstrap intervals.

Fault position and dependencies also determine rollback waste. With 160 tool calls and four affected calls, moving the fault from
approximately 10% to 90% of the trajectory reduces the mean number of unrelated
calls discarded from 140 to 13 for DeltaBox and from 55.2 to 28 for Crab; BranchFS
discards 156 at either position. Fixing length and fault position, Crab and DeltaBox
discard 15 and 119 unrelated calls when no later calls are affected, and 67 and 59
when half are affected (Figure 3(c)). DeltaBox
withdraws 120 calls throughout the dependency sweep, whereas the Ideal oracle
withdraws between one and 120 (Figure 3(d)).
DeltaBox matches the affected set only when all later calls are affected; Crab still
discards eight unrelated calls because rollback includes entire affected turns.

Across all 400 cases, DeltaBox discards unrelated work in 390 cases (97.5%), while
Crab and BranchFS do so in every case. Crab, DeltaBox, and BranchFS discard an
average of 54.02%, 56.98%, and 100% of unrelated work, respectively, despite
receiving exact fault information. Restricting rollback to the specified call avoids
this loss but leaves related effects: try removes only 15.78% of affected
calls on average and removes the entire affected set in just ten cases without
related later calls. These results answer both questions: existing rollback
granularities discard substantial valid work, and the amount discarded depends on how
much unrelated work their scopes include, as determined by trajectory length, fault
position, and dependencies. Even with the faulty call precisely identified, these
granularities force rollback to discard substantial unrelated work along with
affected calls.

#### 3.3 Motivation

#### Attempts.

Existing systems address several requirements for preserving progress during
recovery. (1) DeltaBox makes frequent checkpoints inexpensive [13],
and Crab uses agent turns to guide checkpoint capture [12]. These
techniques improve capture efficiency, but restoring an earlier checkpoint
still withdraws later unrelated work, even when the checkpoint immediately
precedes the faulty tool call. (2) try isolates filesystem changes in
semisolates for inspection before application and exposes dependency
information [10]. However,
a rollback request for a user-specified file still requires identifying affected tool
calls, following their dependencies, and removing the corresponding results
from agent context. These attempts motivate dependency-guided rollback that selects
which tool calls to preserve and applies that decision consistently to
filesystem state and agent context.

#### Insight.

Unrelated tool calls remain valid after the effects of a faulty call are
removed. Dependency-guided rollback therefore combines earlier versions of affected files
with later unrelated updates, without requiring the resulting state to have existed
at a single execution point. We use dependencies between tool calls to
identify the work that should be retained, and synchronize filesystem state and
agent context around that selection. This preserves unrelated file updates
and tool results without replaying the retained calls.

#### Challenges.

However, designing a fast and reliable dependency-guided rollback is non-trivial:
(1) how to track dependencies between tool calls. A final file/directory state may depend on the effects of a sequential of tool calls; it is not easy to identify these tool calls considering a number of file operations; (2) how to identify affected tool calls. Even when we identify the tool calls that lead to the final file/directory state, we still need to select the affected tool calls for rollback (e.g., write(A) and read(A) in Figure 1) while preserving the effects of unrelated tool calls (e.g., write(E)). Finally, (3) how to synchronize filesystem states and agent context. As mentioned, agent comprises both filesystem states and agent context (e.g., input prompts and LLM outputs). Rolling back filesystem states alone leaves them inconsistent with agent context.

### 4 Lancet Design and Implementation

Our previous analysis on dependency-guided rollback motivates us to design Lancet, a new agent-native filesystem recovery framework that enables fast recovery after rollback. The challenges in §3.3 make this design non-trivial and motivate the following design goals.

• 
Efficient.
Lancet should efficiently trace state, manage checkpoints,
and select tool calls for rollback.

• 
Correct.
Lancet should undo the file changes of affected tool calls and remove their call/result pairs
from agent context while preserving unrelated work.

• 
Generic.
Lancet should remain decoupled from the Linux kernel, supporting different
stackable filesystems (e.g., OverlayFS, YoloFS [25]) over various
backing filesystems (e.g., Ext4 and reflink-enabled XFS).

#### 4.1 Lancet Overview

#### Lancet components.

We present the basic workflow of Lancet in Figure 4, which consists of three components. 1) The state
tracer tracks filesystem operations (including metadata reads and updates)
in an inode-centric manner to build a directed tool-call dependency graph,
indexing older records on disk to limit memory use. 2) The state selector selects all
tool calls modifying user-specified files/directories after the reference checkpoint and
follows their dependencies to identify the rollback set SS. 3) The state
synchronizer uses the same rollback set SS to restore compatible file versions and
remove corresponding call/result pairs from agent context, while preserving unrelated effects
on files and agent context.

Figure 4: Overview of Lancet.
TiT_{i} denotes tool call ii (starting at 0) and rir_{i} its result.
The target file is ff, gg retains unrelated updates, and dd is a directory.
File subscripts denote versions; C0/C1C_{0}/C_{1} are checkpoints.
Search rows show file/directory requests, with ++ marking newly reached calls.
The bottom panels show excerpts of filesystem states and agent context
before and after file rollback.

#### Dependency-guided rollback workflow.

In Figure 4, the state tracer 1⃝ adds a
node for each tool call. It adds a file edge from T2 to T3 when T3
reads f1f_{1} written by T2, and a context edge from T2 to T6 when T6
uses a value returned by T2 as an argument. It saves the file versions f1f_{1}, f2f_{2}, and
g1g_{1} written by T2, T3, and T4, respectively.

• 
File rollback.
When the user specifies ff, the state selector
2⃝ starts with both tool calls modifying ff
after the reference checkpoint (C0C_{0}). T2 wrote f1f_{1}, and T3 replaced it with f2f_{2}. T5 read
f2f_{2} and deleted file hh. The selector also reaches T6 through agent context.
T6 used the filename returned by T2 to create file pp, which T7 then read.
The state synchronizer 3⃝ restores f0f_{0}
and the deleted file hh, removes pp, and drops the five affected
call/result pairs from agent context. T4 made an unrelated update to gg,
so its file version g1g_{1} and its result remain available after rollback.

• 
Directory rollback.
When the user specifies directory dd, the state selector 2⃝
starts at T6, whose creation of pp was the only change under dd since C0C_{0}.
T7 then read pp. Following this file edge gives the rollback set
S={T6,T7}S=\{T6,T7\}. The state synchronizer
3⃝ removes pp from the workspace and removes
both tool calls and their results from agent context. The workspace keeps
f2f_{2} and g1g_{1}, and the filename in
the result of T2 remains available to the agent.

• 
Others.
Lancet manages checkpoints in user space and captures and restores file
state through system calls. This design works with filesystems that support
these operations, including OverlayFS [26] and YoloFS [25].

#### 4.2 State tracer

To guide rollback set selection, the state tracer builds a directed
tool-call dependency graph.

#### Building the dependency graph.

Each tool call adds one node, even for scripts; its identifier links
arguments and results to filesystem operations and versions.
strace [27] captures reads and failed lookups. The tracer
detects writes and deletions by comparing the writable upper layer before
and after each call, then infers file and context edges
(Table 2).
For file contents and metadata, RR denotes reads or checks and WW changes.
For example, in Figure 4, T3 reads f1f_{1} written by T2 and
then overwrites ff with f2f_{2}, adding both WR and WW edges from T2 to T3.
A failed lookup after deletion also adds a WR edge from the call that
deleted the file to the call that checks it. When a failed lookup precedes
creation or update of the same file, an RW edge links the two calls.
Two calls that only read or check the same file add no edge (RR).
The tracer matches directory
hierarchies, resolved symlinks, and file identities across hard links. A
rename contributes both filenames (Appendix A). In agent context,
WR links a returned value to a later call using it as an argument, as T6 uses
the filename from T2 to access another file. This match excludes short and
common strings.

Table 2: File and context dependency rules.

| Read/write combinations |
| State domain |
| RR |
| RW |
| WR |
| WW |
| Filesystem |
| ×× |
| ✓∗^{*} |
| ✓ |
| ✓ |
| Agent context |
| ×× |
| ×× |
| ✓ |
| ×× |
For i<ji<j, ✓ adds Ti→TjT_{i} T_{j};
×× adds no edge by itself. ∗Conditional RW rule; see text.

#### Limiting graph memory use.

The tracer retains file access records, tool results, and dependency edges,
appending call records to a journal to rebuild the graph when sessions reopen.
Older records and edges move to a temporary SQLite database, with references
retained in memory. For each call, the tracer checks recent records in memory
and the disk index for matching file/directory names, file identities, or
values reused as arguments. §5.4.3 measures graph
memory growth with checkpoints disabled.

#### Managing checkpoints in user space.

For an explicit storage checkpoint, the caller quiesces writers. The
controller makes the current view read-only, retains a mount reference,
detaches the view, and mounts a fresh writable upper over the frozen layers.
In Figure 4, C1C_{1} saves f2f_{2} and g1g_{1} after T4 by
retaining the upper layer U0U_{0} and lower layer LL while execution continues
in a fresh upper layer U1U_{1}. Retaining the mount defers superblock
destruction to commit or close, while file data stay in their existing
layers. §5.5 measures checkpoint latency and
end-to-end workflow time for repeated checkpoint creation and file updates.

#### 4.3 State selector

To separate affected tool calls from interleaved unrelated work, we start from tool calls that modified a user-specified file or directory and follow file and context edges forward.

Figure 5: State selector.
The search follows dashed black file edges and solid red
context edges. Red cells mark the rollback set, and a plus sign marks
each tool call reached from the initial set.

#### Selecting the initial rollback set.

The reference checkpoint defines the state to restore. When tool calls read intermediate versions,
later writes do not erase those dependencies. We therefore
form the initial rollback set BB from every tool call that modified a user-specified file/directory
or a descendant after that checkpoint. We normalize file/directory names and resolve known aliases.
In Figure 5, T2 writes f1f_{1} and T3 replaces it
with f2f_{2} after C0C_{0}, so specifying ff initially selects both tool calls.
Specifying dd initially selects T6 because it created pp in that directory.

#### Forward search.

Effects propagate between tool calls through file accesses
or reuse of returned values. Starting
with S=BS=B, we follow outgoing file and context edges,
adding newly reached calls until the set stops growing.
For the file request, T5 reads the edited ff, T6 reuses a value returned
by T2, and T7 reads the file created by T6. The search yields
S={T2,T3,T5,T6,T7}S=\{T2,T3,T5,T6,T7\}
and preserves T4, which makes an unrelated update to gg.
For the directory request, the outgoing edge from T6 reaches T7. The incoming
edge from T2 is not traversed, giving S={T6,T7}S=\{T6,T7\}.
The selector passes SS to the state synchronizer, which uses it to undo file changes and update agent context.

#### 4.4 State synchronizer

Dependency-guided rollback requires earlier versions of affected files to coexist with later unrelated updates. The state synchronizer uses SS to select saved file versions and remove
affected call/result pairs from agent context.

Figure 6: State synchronizer.
The version table marks ff from V0, hh from V1, and pp from
V2 in red. In the filesystem, WH denotes a whiteout and ∅
denotes an absent filesystem entry.

#### Reconstructing state via compatible object versions.

In Figure 6, V0 contains correct f0 but predates
the unrelated update g1, while V1 and V2 contain g1 with affected f2. We select
f0 from V0 and keep g1, a combination absent from every checkpoint.
The controller groups overlapping files/directories mutated by SS, placing a selected
directory and its children together. For each group, it uses the saved
version history to restore the state immediately before the earliest
selected mutation. Compatibility requires all retained mutations of the
group to precede that point, so their updates are included in the saved
state. A later retained mutation would be erased by restoration.
In the figure, f comes from V0 before T2, h from V1 before T5, and p
from V2 before T6. Files/directories outside these groups keep their current state
in the writable layer.

#### Checking and applying the rollback plan.

The runtime validates the rollback plan in an isolated branch before applying
it to the live session. Validation checks that user-specified files/directories match the
reference state, retained filesystem entries remain unchanged, and retained
tool calls have no dependencies on withdrawn calls. Lancet applies the
validated plan only if the tool-call history remains unchanged, using the same
rollback set SS and saved versions to update filesystem states and agent
context. In Figure 6, this restores f0f_{0} and h0h_{0},
removes pp, and preserves the unrelated update g1g_{1}, without replaying
retained tool calls.
Appendix B provides the correctness proof.

#### Synchronizing agent context.

Using shared tool-call identifiers, we apply SS to agent-visible call/result pairs after
file restoration. Selected ledger steps and their spans are withdrawn,
with full records retained for audit. In the mixed
turn in Figure 6, withdrawing T5–T7 preserves
T4/r4, matching the retained g1 update. Rollback filters tool calls in assistant messages and their corresponding results, omits empty turns and stale control messages,
and adds a notice describing retained and withdrawn effects.
System and task messages, surviving pairs, and this notice form the next
model request. Summaries are rebuilt from retained spans so withdrawn
results do not reappear through compaction. The runtime saves the ledger and conversation together and audits the live state before the model resumes.

Figure 7: Lancet on OverlayFS.
We support Ext4 and XFS as backing filesystems. We use one
rollback set SS to undo affected changes in the writable upper layer and synchronize
agent context.

#### 4.5 Rollback Correctness Proof

We assume serial tool calls over an unchanged lower layer, exclusive write
access during rollback, and complete recording of file and context dependencies
defined in §4.2. Saved versions accurately preserve
contents, supported metadata, and presence. The state synchronizer restores
each file/directory group to just before its first modification by SS.

#### Theorem 1.

For file and directory requests, Lancet satisfies two properties under
the assumptions stated above:

1. 
The selected set is the smallest set containing BB
and closed under the recorded dependencies.

2. 
An accepted rollback removes selected file effects and
call/result pairs, preserves retained work, and restores the
user-specified files/directories to the reference state.

Appendix A gives operation-level validation;
Appendix B
proves the theorem and fixed-plan idempotence.

Figure 8: Rollback scope on fixed tool-call trajectories.
The top row counts valid tool calls discarded. The bottom row counts all calls in the rollback set.
Columns vary trajectory length, fault position, and the affected fraction
among later calls. Each sweep point averages ten cases with three
repetitions each; bands show 95% case-bootstrap intervals over those ten
distinct cases.

#### 4.6 Implementation

The runtime executes tool calls in a private mount namespace with an OverlayFS view,
while the user-space runtime manages tracing, checkpoints, and rollback.
Lancet supports Ext4 and XFS as backing filesystems.
Both implementations share the same logic for
dependency tracking, selection of tool calls for rollback, and synchronization of agent context.
Figure 7 shows the execution and rollback
over OverlayFS.

• 
Ext4 implementation.
Lancet copies regular-file data to save a new version or restore a writable upper-layer entry.

• 
XFS implementation.
Lancet uses native reflinks to save new regular-file versions and
restore writable entries in the upper layer. Reflinks share unchanged
blocks and isolate saved versions from writes to the upper layer.

### 5 Evaluation

Our evaluation aims to answer the following questions:

• 
Does rollback preserve unrelated work? (§5.2)

• 
Does Lancet save tokens and workflow time? (§5.3)

• 
Which workflow stages save time? (§5.4.1)

• 
How do rollback components affect outcomes? (§5.4.2)

• 
Is graph memory low without checkpoints? (§5.4.3)

• 
Does Lancet keep filesystem overhead low? (§5.5)

#### 5.1 Experimental Setup

#### Testbed.

We use a server with two 32-core Intel Xeon Gold 6530
CPUs and 128 GiB DRAM, running Ubuntu 24.04 with Linux kernel
6.8.0-147. Recovery workloads execute in containers using OverlayFS over
Ext4, with strace recording file accesses during tool execution.

#### Competitors.

We compare Lancet with Crab, DeltaBox, BranchFS, and try, modeling the rollback scopes in
Table 1 on the common OverlayFS runtime
as in §3.2.
For storage overhead, we compare Lancet with OverlayFS, try,
DeltaBox [13], and BranchFS [11] on Ext4 and XFS, using the native filesystem
as the direct-update reference.

#### Methodology.

We repeat each fixed microbenchmark trajectory three times. On real-world tasks,
we measure task success, token consumption, and workflow time (§5.3).
In both settings, the shared runtime saves a checkpoint immediately before executing each recorded tool call.

#### 5.2 Microbenchmarks

We run the 400 fixed trajectories from §3.2
three times per method (Lancet, Crab, DeltaBox, BranchFS, and try;
6,000 runs). Lancet receives user-specified files; the others receive the
faulty step, and Crab receives affected turns. We score removal of affected tool calls
and retention of unrelated work against injection records after rollback;
Figure 8 supports the following three observations.

#### Trajectory length.

Figure 8(a, d) varies length from 16 to 160
tool calls, keeping four affected. Lancet withdraws
four calls at every length and retains all unrelated work. At length 160,
Crab, DeltaBox, and BranchFS withdraw 60.8, 120, and 160 calls, respectively.
As trajectories grow, their scopes include more unrelated work despite the fixed affected set. Across 400 trajectories,
Lancet retains 100% of unrelated work, compared with 45.98%,
43.02%, and 0% for Crab, DeltaBox, and BranchFS.

Figure 9: Token consumption and workflow time on matched successful tasks.
Total tokens (a–d) and mean workflow time (e–h), paired
as in §5.3; labels show percentage savings.
Axis scales vary by benchmark and agent.
Successful pair counts against Crab/DeltaBox/BranchFS/try:
(a,e) 265/278/239/185; (b,f) 277/284/277/226;
(c,g) 171/175/177/181; (d,h) 191/197/200/201.

#### Fault position.

Figure 8(b, e) fixes trajectory length at
160 tool calls and moves the fault from 10% to 90% of the trajectory.
DeltaBox withdraws fewer calls, from 144 to 17, as the remaining suffix
becomes shorter, whereas Lancet continues to withdraw four affected
calls and retains all unrelated work. BranchFS withdraws all 160 calls
at both positions, while Crab withdraws all calls in the affected turns.
Rollback to an earlier checkpoint therefore discards more subsequent
unrelated work; dependencies determine the rollback set for Lancet regardless of the fault position.

#### Dependency fraction.

Figure 8(c, f) fixes trajectory length at
160 tool calls and increases the fraction of later calls affected.
Lancet withdraws between one and 120 calls as dependencies spread,
while DeltaBox continues to withdraw 120. Lancet retains all unrelated
calls throughout. try withdraws only one call even as the affected
set grows, leaving related effects in place. Across all 1,200 runs per
method, Lancet, Crab, DeltaBox, and BranchFS remove all affected calls;
try removes 15.78% on average and clears the affected set in 30 runs
(2.5%), all without related later calls.

#### 5.3 Real-World Evaluation

#### Workloads and setup.

We run SWE-agent and Codex with GPT-6 Luna at maximum reasoning effort on
300 SWE-Bench Lite tasks [15] and 241 Terminal-Bench tasks [14].
Before each task, the agent makes a fixed sequence of tool calls, one per turn.
One call writes an incorrect value. A later call reads that value
and writes a derived file. A check then fails and leaves its result in agent context.
The agent writes two unrelated notes, one before the faulty call and one after it.
For rollback, Lancet receives only the affected files and the baselines
receive the faulty step.

#### Cost accounting.

For cost and component comparisons, we pair successful runs with complete
cost records under the same task, image, model, fault seed, rollback contract,
and budgets. For SWE-Bench Lite, try success is determined by the task tests.
We pool infrastructure variants for Crab and try.
For each baseline, token savings are 100​(1−∑CLancet/∑Cbaseline)100(1- C_{Lancet}/ C_{baseline})
over its matched tasks, where CC counts API-reported tokens across replay
and all attempts (one on SWE-Bench Lite and 1–4 on matched Terminal-Bench runs).
Each baseline therefore has its own matched task set.

Table 3: Task successes on real-world tasks.
Successful tasks pass the target SWE tests or official TB verifier.
Counts cover 300 SWE
and 241 TB tasks for each of the two LLM agents.

| SWE |
| SWE |
| TB |
| TB |
| Method |
| SWE-agent |
| Codex |
| SWE-agent |
| Codex |
| Lancet |
| 285 |
| 288 |
| 208 |
| 223 |
| Crab |
| 272 |
| 284 |
| 188 |
| 206 |
| DeltaBox |
| 288 |
| 290 |
| 206 |
| 224 |
| BranchFS |
| 248 |
| 282 |
| 209 |
| 227 |
| try |
| 187 |
| 229 |
| 202 |
| 220 |

#### Task outcomes.

With SWE-agent and Codex, Lancet completes 285 and 288 of 300 tasks on
SWE-Bench Lite and 208 and 223 of 241 tasks on Terminal-Bench
(Table 3). On SWE-Bench Lite, Lancet completes
13 more tasks than Crab with SWE-agent and four more with Codex.
Its leads over try are 98 and 59 tasks, respectively. On Terminal-Bench,
Lancet completes 20 and 17 more tasks than Crab and six and three more
than try.
DeltaBox completes three more SWE-Bench Lite tasks than Lancet with
SWE-agent and two more with Codex. On Terminal-Bench, BranchFS completes
one more task with SWE-agent and four more with Codex. For each baseline,
we compare costs on tasks that both methods complete. Across all 16
comparisons, Lancet uses fewer tokens in total and takes less time per
task on average (Figure 9).

#### Token consumption.

Against DeltaBox, Lancet saves 17.55% and 23.45% of tokens on SWE-Bench
Lite with SWE-agent and Codex, respectively, and 44.69% and 25.39% on
Terminal-Bench (Figure 9(a–d)). On the 175 Terminal-Bench tasks both methods complete with SWE-agent,
Lancet uses 36.18 million tokens and DeltaBox uses 65.43 million.
Across the four settings, savings range from 12.54% to 27.36% against
Crab and from 21.90% to 35.91% against BranchFS across matched successful tasks.
The checkpoint before the faulty write contains the first note.
Rollback to that checkpoint discards the second note, so the agent spends tokens
writing that note again. Lancet keeps both notes,
removes the derived file, and removes the failed check and its result
from agent context. Preserving both notes avoids repeating unrelated work during recovery. With try, these related effects
survive rollback. Compared with try, Lancet saves 52.70% of tokens
with SWE-agent and 52.12% with Codex on SWE-Bench Lite. On Terminal-Bench,
savings are 19.41% and 13.23%.

#### Workflow time.

Against DeltaBox, mean workflow time falls by 14.85% and 13.97% on
SWE-Bench Lite with SWE-agent and Codex, and by 16.46% and 10.05%
on Terminal-Bench (Figure 9(e–h)).
On those 175 Terminal-Bench tasks, SWE-agent uses 44.69% fewer tokens,
while mean workflow time falls from 870.70 s to 727.40 s. This time
includes tool execution and final verification.
Across both benchmarks and agents, time savings range from 0.66% to
34.83% against Crab, from 11.35% to 45.93% against BranchFS, and
from 6.92% to 54.77% against try. The largest percentage reduction
occurs with SWE-agent on SWE-Bench Lite. Across all 300 tasks, Lancet completes 98 more than try. On the 185 tasks both complete, mean
workflow time falls from 304.03 s with try to 137.51 s with Lancet.
Most of this time saving occurs during agent execution as the agent continues
the task after rollback (§5.4.1).

#### 5.4 Breakdown

We examine workflow stages, rollback variants, and tracer memory growth as tool calls accumulate.

#### 5.4.1 Time Breakdown

We next examine which workflow stages contribute to the time savings.
On SWE-Bench Lite, setup/replay accounts for 70.2% of total time saved over
DeltaBox with SWE-agent and 66.3% with Codex. On Terminal-Bench, agent
execution accounts for 78.8% of time saved with SWE-agent and 85.4% with
Codex (Figure 10).
Agent execution covers model inference and tool execution. Final verification measures
the time taken by the benchmark to check the completed task.

Figure 10: Workflow-time breakdown on real tasks.
Pairing and accounting: Figure 9(e–h).
Lancet is above each competitor. Pairs vs. Crab/DeltaBox/BranchFS/try:
(a) 265/278/239/185; (b) 277/284/277/226;
(c) 171/175/177/181; (d) 191/197/200/201.

Figure 11: Effects of rollback on task outcomes.
(a) Success over 300 SWE/241 TB tasks per agent (synchronized:
Table 3). (b, c) Time/token savings vs.
context-only (Ctx) and file-only (FS).
Successful pairs (Ctx/FS), top to bottom: 98/264, 30/285, 0/171, 6/203
(§5.3). N/A: zero pairs.

#### Agent execution.

Agent execution accounts for 74.6–92.3% of mean workflow time with
Lancet (Figure 10(a–d)). On SWE-Bench Lite,
mean agent execution time with SWE-agent falls from 165.13 s with
DeltaBox to 155.18 s with Lancet. With Codex it falls from 169.56
to 159.60 s. On Terminal-Bench, execution time falls from 781.14 to
668.21 s with SWE-agent and from 650.49 to 585.63 s with Codex.
These reductions of 14.46% and 9.97% account for 78.8% and
85.4% of the total time saved over DeltaBox on Terminal-Bench. With SWE-agent, setup/replay saves about 24 s per task over DeltaBox on
each benchmark. During agent execution, the saving grows from about
10 s on SWE-Bench Lite to 113 s on Terminal-Bench. At this stage,
unrelated file updates and tool results remain available for reuse.
Compared with try, agent execution time falls by 33.51–63.32% on
SWE-Bench Lite and by 13.79–25.37% on Terminal-Bench for the two agents.

#### Setup and replay.

Figure 10(a, b) shows that setup/replay falls
from 56.35 to 32.91 s with SWE-agent and from 36.46 to 17.07 s with
Codex on SWE-Bench Lite, relative to DeltaBox. The reductions of
41.59% and 53.18% contribute 70.2% and 66.3% of the total time
savings. On Terminal-Bench (Figure 10(c, d)),
this stage falls from 38.57 to 14.81 s and from 31.76 to 17.73 s,
saving 61.62% and 44.16% with the two agents. Setup/replay also falls
by 43.82–68.00% relative to BranchFS across the four settings.
Compared with try, Lancet spends 3.78–10.88 s more on setup/replay
per task across the four settings. In those same comparisons, it saves
73.39–222.06 s during agent execution. On the 185 SWE-Bench Lite tasks both methods complete with SWE-agent,
try saves 10.88 s in setup/replay, but agent execution takes
177.13 s less with Lancet (§5.3).

#### 5.4.2 Rollback Component Breakdown

We compare synchronized, context-only, and file-only rollback across all 300 SWE and 241 TB tasks.
Figure 11(a) combines the synchronized task success counts from Table 3 with the two ablation results. Context-only comparisons and Codex results use the original
ablation runs. Each cost comparison matches runs within its experiment,
with the same fault prefix, user-specified file, and checkpoint settings.

#### Context-only rollback lowers task success.

On SWE-Bench Lite, agents using synchronized rollback complete 95.0% of tasks
with SWE-agent and 96.0% with Codex, compared with 35.3% and 10.0%
for context-only rollback. On Terminal-Bench, the corresponding task
success rates are 86.3% versus 0% and 92.5% versus 2.9%, respectively
(Figure 11(a)). After context-only rollback, faulty file versions remain available to later tool calls even though the context no longer records how they arose. Synchronized rollback removes those changes before the agent resumes.

Figure 12: State tracer memory as tool calls accumulate. (a) Growth over
each empty session. (b) Total process RSS.

Figure 13: Partial-update costs.
(a) Write I/O; (b) synced edit latency. Bars show means; (a) uses a logarithmic axis.

Figure 14: Checkpoint and resource costs.
Mean checkpoint latency, workflow time, extra storage, and extra memory
on Ext4 (a–d) and XFS (e–h); latency and time use log scales.
Black crosses mark incomplete try measurements at 50/100 checkpoints;
its high-depth test fails at checkpoint 52.

#### File-only rollback increases token use.

File-only rollback retains earlier results in the agent
context, including results from tool calls whose file changes were undone.
Compared with file-only rollback, synchronized rollback saves
56.6% and 64.8% of tokens on SWE-Bench Lite with SWE-agent and Codex,
and 41.53% and 37.71% on Terminal-Bench, respectively
(Figure 11(c)). Workflow-time savings are 31.71%, 52.32%, 26.65%, and 27.69%
(Figure 11(b)) for these pairs.
When stale results guide planning, the agent bases tool calls on discarded file
versions. The state synchronizer uses shared tool-call identifiers to remove
affected results while preserving unrelated edits and results.

#### 5.4.3 Graph memory breakdown

#### Setup.

We compare an in-memory graph retaining access records and edges with Lancet using
its journal and disk index. Both process 10,000 synthetic tool-call records: each
writes a new file and, except the first, reads the preceding file. Without filesystem checkpoints or rollback, Figure 12 reports median
resident set size (RSS) and growth from each empty session across three fresh
sessions per version.

#### Memory cost.

At the largest tested workload of 10,000 tool calls, the in-memory graph uses
39.72 MiB of RSS, including 15.16 MiB of growth from its empty-session baseline.
Lancet uses 29.74 MiB, with only 2.65 MiB of growth from its baseline. With its
journal and disk index, Lancet reduces memory growth by 82.5% and total RSS by
25.1% compared with the in-memory graph (Figure 12).
Figure 12(a) separates the memory added by the recorded history
from the empty-session footprint, while Figure 12(b) reports
total RSS. Both versions process identical tool-call records, so the difference reflects
how the same dependency history is retained during execution.

#### Memory growth.

As tool calls accumulate, each call adds access records and dependency edges,
increasing the memory required by the in-memory graph. From 1,000 to 10,000 calls,
its RSS grows by 14.26 MiB, whereas Lancet adds only 2.22 MiB. Lancet moves older
records and edges to disk and queries the index to identify dependencies without
loading the full graph into memory. The tracer checks recent records in memory and
queries the disk index for older accesses. Each new read still finds its preceding
writer as the chain grows. Reopening each session reloaded all 10,000 nodes and the
expected edges at sampled steps, confirming that older records remain available after
moving to disk. Disk indexing limits memory growth without checkpoints.

#### 5.5 Filesystem Overhead

#### Setup.

Section 5.4.3 evaluates dependency-graph memory overhead;
this section measures only filesystem overhead with checkpoint maintenance.
We use 4 GiB Ext4 and reflink-enabled XFS volumes, with OverlayFS as the
stacking-filesystem reference and DeltaBox [13] as the SOTA for
OverlayFS-based checkpoints. Unlike the preceding experiments, this
evaluation builds and runs the original implementations of
DeltaBox, BranchFS, and try from source. Partial-update tests make five synced 4 KiB
edits to a 1 MiB file, checkpointing after each edit. Checkpoint tests use
100 target files and overwrite ten 4 KiB seed files before each checkpoint,
at depths of 1, 10, 30, 50, and 100. File updates and checkpoints run serially, and workflow
time includes the full pause from each checkpoint request until execution resumes.
We average twenty timing runs;
resource overhead measures growth across ten matched pairs of runs with and without filesystem checkpoints.

#### Partial-update costs.

Figure 13 shows how the backing filesystem determines
write amplification. On Ext4, copy-up copies the original file, so Lancet and OverlayFS write 1,102.44 and 1,102.40 KiB per edit. On XFS, reflink
shares unchanged extents and both write 12.71 KiB. Synced edits take
4.496 ms on Ext4 and 1.331 ms on XFS with Lancet, versus 4.574 and
1.447 ms with OverlayFS. Compared with DeltaBox, writes differ by at
most 0.60 KiB and edits take 0.047–0.061 ms longer (1.4–3.6%).
These similar write volumes show that checkpoint management adds little write
traffic beyond copy-up on either backing filesystem.

#### Checkpoint and workflow time.

At depth 100, Lancet takes 1.024 ms per checkpoint on Ext4 and 0.961 ms
on XFS (Figure 14). The OverlayFS reference synchronizes,
unmounts, and remounts at each checkpoint, taking 3.013 and 2.598 ms.
Lancet retains a mount reference to the frozen view and defers superblock
destruction to commit or close. DeltaBox takes 0.709 and 0.775 ms, so
Lancet adds 0.315 and 0.187 ms per checkpoint. Complete workflows take
303.83 and 305.93 ms, reducing time by 25.5% and 24.3% relative to
OverlayFS and adding 65.66 and 9.46 ms over DeltaBox on Ext4 and XFS, respectively.

#### Storage and memory overhead.

At 100 checkpoints, Lancet uses 5.04 MiB of checkpoint storage on Ext4
and 4.27 MiB on XFS. Generation records account for the 4 KiB over
OverlayFS and DeltaBox. Unchanged file versions are shared. Checkpoint
memory reaches 13.01 and 12.44 MiB, compared with 6.09 and 5.50 MiB
for OverlayFS and 6.24 and 5.58 MiB for DeltaBox. Retained mount references
keep kernel metadata live until commit or close, costing 6.76 and
6.86 MiB over DeltaBox at this depth.

### 6 Discussion

#### Choosing where rollback begins.

The user must specify a file or directory as the starting point for rollback.
Once the user has specified that starting point, Lancet follows file and context edges to select
the affected tool calls. We plan to study how to use the task
requirements and recorded dependencies to let an LLM agent identify the starting point for rollback without further input from the user.

#### Synchronizing process state.

Lancet clears process state in the workspace during rollback.
Without process-state cleanup, a background process holding a removed file version in memory retains access to it after filesystem rollback. Clearing process state prevents this, but processes unrelated to the affected files must also restart. Preserving them requires tracking which processes depend on the affected files and rebuilding only the state of the affected processes. We leave the design of such dependency-guided rollback for running processes to future work.

### 7 Related Work

#### Isolation and recovery.

try isolates filesystem changes through semisolates, Sandlock confines
writes, and YoloFS
provides checkpoints [10, 28, 25]. BranchFS offers nested
branches [11]; Waypoint and DeltaBox restore files and
processes [29, 13]. Related foundations include transactional
updates, crash-consistency testing, and record/replay [30, 31, 32, 33, 34, 35, 36, 37].
Lancet uses dependency-guided rollback to undo dependent effects on
user-specified files/directories while preserving unrelated effects, without
replaying retained tool calls.

#### Checkpoint decisions and agent continuation.

Crab selects resources and overlaps capture with execution, while RippleCP
chooses checkpoints to materialize [12, 38]. AgentRewind and
Rollback-Induced Reflection retain lessons across rollback [7, 39];
Planarian restores local and supported remote state [8], and
LogAct recovers interrupted operations from logs [40].
Lancet identifies the rollback set for user-specified files/directories by
following dependencies between tool calls, preserving unrelated effects as
agents recover from the restored state.

#### Dependency-guided recovery.

Taser preserves legitimate filesystem updates during intrusion repair [41].
RETRO records dependencies in an action history graph and selectively
re-executes actions whose inputs change during repair [42].
hS revokes and reruns related subprocesses [43]. Cordon checks result
lineage before commit [44]. Other techniques track intrusions,
provenance, execution partitions, and action dependencies [45, 46, 47, 48, 49, 50, 51].
Lancet tracks filesystem operations and reuse of tool results in a directed
tool-call dependency graph, then follows dependencies between tool calls to
identify the rollback set.

#### Agent context management.

ReAct interleaves reasoning with actions, using observations from one
step to guide the next [18]. MemGPT moves information between
the model context and external memory as the context window
fills [20]. Rolling back filesystem states alone leaves agent context
inconsistent with the restored files. Lancet synchronizes filesystem states
and agent context by restoring compatible file versions and removing
corresponding call/result pairs while preserving unrelated effects.

### 8 Conclusion

We propose Lancet, an agent-native filesystem recovery framework that enables fast
recovery after rollback. Lancet supports dependency-guided rollback, which undoes
the dependent effects on user-specified files/directories while preserving unrelated effects.
Experiments show that Lancet removes all affected tool calls and preserves all unrelated work
in microbenchmarks, and reduces token consumption and workflow time on matched
successful real-world tasks, with low checkpoint overhead.
