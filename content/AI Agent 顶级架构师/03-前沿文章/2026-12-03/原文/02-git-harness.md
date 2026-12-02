# 原文存档｜Everything Is a Commit: git-harness, a Git-Native Coding Agent Harness

> 来源：arXiv 2611.40368　｜　日期：2026-11-30
> 原文链接：https://arxiv.org/abs/2611.40368
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Production coding agent harnesses routinely reinvent five subsets of version control: session trees, file snapshots, context compaction, subagent worktrees, and memory folders.
Because these subsystems live in separate logs and mutable directories, rewinding files desynchronizes conversation history and rewriting prefixes invalidates KV-caches.
We present git-harness, an open-source, zero-dependency coding agent harness that builds directly on Git’s object model and plumbing.
Every turn, workspace snapshot, offloaded tool output, and subagent branch becomes an immutable Git object in an isolated namespace, so the host repository stays untouched.
This single store provides atomic conversation-and-code rewind, append-only prompt prefixes, exact recall of compacted history, and single-file Git bundle reproducibility.
On the 89-task Terminal-Bench v2.1 sweep, git-harness matches Pi (79/8979/89 vs. 76/8976/89, p=0.549p=0.549), runs at 68.5​s68.5s vs. 72.9​s72.9s median duration, and lowers mean API cost by 16%16\% ($0.238\$0.238 vs. $0.282\$0.282; median $0.150\$0.150 vs. $0.141\$0.141).
It adds only 0.55%0.55\% median Git overhead and exports valid forensic bundles on all 89 runs.
Across 240 cross-harness trials spanning four frontier models, git-harness remains competitive (up to 14/1514/15 on Opus 5.5 with the updated runtime) with zero Anthropic timeouts and shows where harness designs differ in cost, latency, and failure modes.
Code is available at https://github.com/HJSang/git-harness.

### 1 Introduction

Modern coding agents pair a language model with a runtime harness to run shell commands, edit files, and execute tests [16, 13, 5].
Systems such as SWE-agent, OpenHands, Prime Agent, Claude Code, Pi, and Codex already solve realistic containerized engineering tasks [10].
Beyond model weights, every harness must manage four kinds of state: the active prompt window, ephemeral tool outputs and worker sandboxes, durable conversation and file history, and cross-session memory.

Source-code audits show that production harnesses differ mainly in prompts and interfaces while repeatedly reinventing the same five subsystems over disconnected stores (Table 1) [2].
This fragmentation causes recurring failures.
Rewinding files without rewinding conversation triggers hallucinated edits, while rewriting earlier prompt prefixes invalidates inference KV-caches on long trajectories.
Dropping failed subagents destroys diagnostic traces, and writing unvalidated notes into mutable folders enables cross-session memory poisoning [5].

Every one of those five subsystems is already a special case of Git’s content-addressed object model.
We therefore introduce git-harness, a zero-dependency TypeScript harness built directly on Git’s native plumbing (Figure 1).
Private shadow indices commit conversation events and working trees atomically into isolated Git namespaces without touching git status or user branches.
Because turn commits are immutable and prompt construction walks only first-parent links, second-parent subagent merges preserve worker history while keeping the parent prefix byte-identical for KV-cache reuse.
Oversized tool outputs offload to content-addressed Git blobs, while compacted history stays verbatim searchable through a disposable SQLite index.
Every run also exports a portable Git bundle that survives even hard timeouts.

Table 1: Five version-control subsystems reinvented by production coding harnesses [2, 5], contrasted with git-harness’s native Git primitives.

| Subsystem |
| Production Harness Implementation |
| git-harness Primitive |
| Session trees |
| Custom append-only JSONL trees with parent links (Pi, Claude Code, Codex). |
| Immutable commit DAG under refs/harness/sessions/*. |
| Workspace snapshots |
| Separate pre-edit backup folders (Claude Code file-history/, backups/) decoupled from chat logs. |
| Private GIT_INDEX_FILE shadow tree committed atomically per turn. |
| Context compaction |
| Lossy LLM summarization rewriting active prompt prefixes (Pi, Claude Code, Codex). |
| First-parent projection, blob offloading, and disposable FTS5 recall. |
| Subagent isolation |
| Detached git worktree checkouts (Claude Code, Codex) or ephemeral workers (Prime Agent) unlinked from parent logs. |
| Linked worktrees on refs/harness/agents/* joined via second-parent merge commits. |
| Persistent memory |
| Mutable, unversioned Markdown folders (Claude Code memory/*.md, CLAUDE.md, Codex AGENTS.md). |
| Gated commits on refs/harness/memory and skills with provenance links. |
Git Context Controller (GCC) [15] uses Git only as a metaphor over custom markdown directories inside the workspace, whereas git-harness executes directly on Git’s object database and leaves the host repository clean.
Prime Agent [5] pairs a persistent Python REPL with custom disk persistence and unvalidated online skill updates.
In contrast, git-harness enforces atomic conversation-and-file commits, deterministic pre-commit gates, and append-only prompt prefixes at the storage layer.
Every run exports per-step timing and token telemetry alongside its Git bundle, which helps separate harness bugs from model capability limits [12, 18].

We evaluate git-harness to test whether a Git-native storage layer is practical and competitive alongside established harness designs.
On the 89-task Terminal-Bench v2.1 sweep [10], git-harness matches Pi (79/8979/89 vs. 76/8976/89, p=0.549p=0.549) with 68.5​s68.5s vs. 72.9​s72.9s median duration and 16%16\% lower mean API cost.
Git checkpointing adds only 0.55%0.55\% median wall time, and all 89 runs export valid bundles with zero harness crashes.
A four-arm ablation on 15 feature-active tasks isolates blob offloading, stuck-loop guardrails, and Turn-0 subagents; disabling always-on subagents cuts median cost by 55%55\%.
Across 240 matrix trials spanning four frontier models and five harnesses, git-harness achieves comparable Pass@1 with zero Anthropic timeouts and shows how harness choices shape cost, latency, and failure modes (Table 6).

### 2 Architecture

Figure 1 shows the six-layer architecture of git-harness.
Lower layers own Git storage and session commit graphs (§2.1–2.3); middle layers execute tools, offload blobs, and coordinate worktree subagents (§2.4); upper layers handle cold search, memory, and operational guardrails (§2.5–2.6).

Figure 1: Six-layer acyclic architecture of git-harness. Layers 0–1 ground every session turn and workspace snapshot in Git plumbing, while Layers 3–4 attach to the minimal four-tool Layer 2 runtime exclusively through narrow tool and hook interfaces, keeping initial prompt overhead compact without polluting the host repository.

#### 2.1 Six-layer acyclic architecture

git-harness is organized into six strictly acyclic layers where lower layers never import higher ones.
Layer 0 handles Git object storage, Layer 1 manages session DAGs and prompt projection, and Layer 2 runs the core tool loop and hooks.
Layer 3 coordinates worktree subagents, Layer 4 provides cold-recall search and versioned memory, and Layer 5 exposes CLI and RPC surfaces.
Layers 3 and 4 attach to Layer 2 only through narrow tool and hook interfaces.
This separation keeps the default prompt compact when optional features are disabled.
The runtime has zero npm dependencies and runs natively on Node.js (≥22.18≥ 22.18).
It uses built-in SQLite for disposable search indexing and system git for all persistent storage.

#### 2.2 Mapping agent state onto Git’s object model

A single LLM call conditions only on fixed weights and its active prompt window.
Everything else lives outside the model.
git-harness maps each external state tier directly onto a native Git primitive (Figure 2):

• 
Blobs (oversized tool outputs): Large outputs go straight to Git’s object database. The active prompt receives only a short preview and a blob pointer.

• 
Trees (private workspace snapshots): Each mutating turn captures the working directory through a private shadow index. The user’s staging area and branches remain untouched.

• 
Commits and Refs (sessions, subagents, memory, skills): Conversation events and workspace trees share one immutable commit on isolated refs. Model-agnostic trailers allow swapping adapters mid-session.

• 
Second parents, Notes, and Bundles (provenance and portability): Dual-parent merges link compacted or delegated history without polluting the first-parent spine. Git notes store verification verdicts, and a disposable SQLite FTS5 index rebuilds cold search directly from Git objects.

Figure 2: Git-backed agent state organization. Explicit transitions move data between the active prompt window and durable Git objects (blobs, shadow trees, commits, refs, and notes) without mutating prior prompt prefixes or polluting the host repository.

#### 2.3 Shadow-index plumbing, atomic DAG, and append-only prefixes

#### Private shadow index (Layer 0).

Standard Git commands mutate .git/index and HEAD, colliding with user staging areas and branches.
Layer 0 avoids this by passing a private index file via GIT_INDEX_FILE.
It runs git add -A and git write-tree into that shadow index without touching user branches.
For non-Git workspaces such as containerized benchmarks, detached --git-dir mode provides full versioning with zero .git footprint.
Layer 0 also guards against nested unborn .git directories and excludes compiled artifacts, VM disk images, and files over 25​MiB25MiB.
On read-only steps, it skips workspace hashing and reuses the parent commit’s tree SHA in 3​–​8​ms3--8ms.

#### Atomic session commits (Layer 1).

Each turn commit stores the turn’s events, state metadata, the exact post-step working tree, and an optional summary on compaction or subagent merges.
Structured Git trailers record the model name, token counts, cache hits, and workspace tree SHA.
Because conversation and files share one immutable commit, rewinding to any commit SHA restores both atomically while keeping the discarded path on an abandoned branch.

#### Append-only prompt prefixes.

Let HtH_{t} be the tip of the session branch after step tt.
Prompt projection Π⁡(Ht)(H_{t}) walks git rev-list --first-parent back to the nearest compaction anchor or root.
Committed Git objects are immutable, forward turns append along the first parent, and subagent merges attach via the second parent.
As a result, Π⁡(Ht)(H_{t}) stays a byte-identical prefix of Π⁡(Ht+1)(H_{t+1}) across every forward non-compacting step, given a fixed system prompt, tool schema, and offload previews.
Actual cache hits still depend on provider-side TTL and eviction, which lie outside the harness.

#### 2.4 Wave-parallel runtime, blob offloading, and subagent orchestration

#### Minimal four-tool runtime and optional stateful Python REPL (Layer 2).

Layer 2 exposes four core tools (read, write, edit, bash) with wave-parallel execution.
Contiguous read-only or parallel-safe calls run concurrently with deterministic output ordering, while mutating calls serialize the wave.
Adopting the persistent Python REPL idea from Prime Agent [5], an optional python_repl tool keeps heavy libraries (PyTorch, NumPy, SciPy, Stan) resident across turns and restarts automatically on timeout or crash.
Two lightweight guards protect long runs: a per-step streaming watchdog aborts hung model responses, and a pre-exit Git diff hook catches stray temporary files.
The read tool handles line ranges, multimodal images, historical commit files, skill documents, and offloaded blobs.
Any tool output over a threshold (8​KiB8KiB default for bash) is written to Git’s object store and replaced in the prompt with a head-and-tail preview plus a blob pointer.
This combines observation masking [8] with exact on-demand retrieval.

#### Git-native subagent lifecycle (Layer 3).

Subagent orchestration follows four stages:

1. 
Spawn: Creates an isolated subagent branch, either forked from parent context or started as an orphan. It can also provision a linked worktree seeded with the parent’s uncommitted files.

2. 
Run: Executes either the native runtime loop or an external CLI runner under one interface.

3. 
Review: Runs shell verification gates inside the subagent’s worktree and stores structured verdicts in Git review notes.

4. 
Integrate: Acquires a per-session lock to prevent ref races across parallel workers. It supports squash-merging with three-way conflict checks and dual-parent provenance, cherry-picking, or archiving dropped branches.

#### Boundary-only agent-to-agent communication.

Some harnesses coordinate running workers through live message queues or shared chat buses [5].
git-harness instead mediates agent-to-agent communication strictly at Git branch boundaries (spawn and integrate).
Parent context and uncommitted files flow downward at spawn time.
Verification verdicts and compact summaries flow upward through Git notes and dual-parent merge commits, while dropped worker branches remain searchable via cold recall.
This design gives up mid-flight peer steering.
In return, it never rewrites the parent prompt prefix, serializes merges without ref races, and preserves complete commit-level auditability.

#### 2.5 Exact retrieval of compacted history and gated memory/skills

Persistent project memory and versioned skills reside on dedicated orphan Git branches.
Every proposed update passes deterministic pre-commit gates that reject leaked API keys, private keys, malformed frontmatter, or oversized files.
Each accepted commit records a second-parent link back to its originating session commit, which directly addresses cross-session memory contamination [5].
Exact retrieval of compacted history (cold recall) uses a disposable SQLite FTS5 index over all harness branches.
This index can be wiped and deterministically rebuilt from Git objects at any time.

#### 2.6 Operational lessons for long-horizon runs

Running git-harness across hundreds of long-horizon tasks revealed four practical engineering lessons enforced across Layers 1–5:

#### Lesson 1 (Graceful Synthesis Handoff on Step Budget).

Action step budgets should be decoupled from final handoff synthesis.
When an agent hits its step limit mid-tool-loop, hard-stopping discards verified findings in favor of pre-tool narration.
git-harness instead runs one final tool-disabled synthesis call, commits it to the branch, and reports the step-limit stop reason explicitly.

#### Lesson 2 (Complete Cold-Storage Indexing).

Archiving or rewinding removes a branch from active first-parent projection, never from cold search.
The FTS5 index covers active sessions, subagents, archived and abandoned branches, and memory.
Before each recall query, it checks a fingerprint of current harness ref tips and rebuilds only when a ref has changed.

#### Lesson 3 (Monotonic Oscillation Guardrails and Timeout Forensics).

A sliding-window churn detector that fires on multiples of kk silently stalls once edits fill window WW with Wmodk≠0W k 0.
For example, W=10W=10 and k=3k=3 saturate at count 1010 and never hit 1212.
Our stuck-loop hook pairs sliding-window density with a monotonic per-path edit counter plus step-budget and wall-clock notices.
It also gates subagent recovery hints on whether subagents are enabled.
To preserve forensics on hard timeouts, git-harness atomically refreshes its Git bundle on commit 1, every 10 commits, compaction, SIGTERM, and exit.

#### Lesson 4 (Wire-Protocol Fidelity and Prefix-Invariant Image Bounding).

Interleaved reasoning models need prior reasoning content echoed on assistant messages; otherwise they re-derive state on every turn.
Adaptive-thinking models require high streaming output ceilings (64​K64K auto-SSE on Anthropic) and strict argument validation on write so truncated calls never coerce to empty files.
They also need continuation recovery after hitting output limits and explicit refusal telemetry.
Finally, capping inline multimodal images at 44 per compaction window prevents decode collapse without mutating earlier prompt prefixes.

### 3 Evaluation

Our evaluation addresses four research questions:

• 
RQ1 (Overhead and prefix reuse): Does native Git plumbing scale to large repositories at low overhead while preserving append-only prompt prefixes on long-horizon tasks?

• 
RQ2 (Single-seed component ablation): How do blob offloading, stuck-loop guardrails, and always-on subagent delegation affect latency, cost, and timeouts?

• 
RQ3 (Cross-harness comparison): How do five harness architectures (git-harness, Pi, Prime Agent, Claude Code, Codex) differ in accuracy, Anthropic prompt-cache economics, tool usage, and failure modes across four frontier models?

• 
RQ4 (Debugging lessons and unpacked DAGs): What failure modes did Git bundle forensics uncover during development, and what do unpacked commit graphs look like in practice?

Following recent evaluation standards [4, 19], we report paired non-parametric tests (exact McNemar and Wilcoxon signed-rank), bootstrap confidence intervals, and raw-log-verified API costs.

#### 3.1 RQ1: Scaling microbenchmarks, synthetic ablations, and full 89-task sweep

#### Repository scaling.

Shadow-index turn commits stay under 100​ms100ms (p95p_{95}) even at 20,00020{,}000 tracked files plus 500500 ignored files (Table 2, Figure 3).
With workspace mutations on every turn, median commit latency scales from 28.2​ms28.2ms at 100100 files to 66.2​ms66.2ms at 20,00020{,}000 files.
Warm prompt projection stays flat at 0.1​ms0.1ms regardless of repository size.

Table 2: Git shadow-index latency scaling (100100 to 20,00020{,}000 tracked files + 500500 ignored files).

| Tracked Files (NN) |
| commitTurn p50 |
| commitTurn p95 |
| project Warm |
| project Cold (21 msgs) |
| 100100 |
| 28.2​ms28.2ms |
| 50.8​ms50.8ms |
| 0.1​ms0.1ms |
| 11.3​ms11.3ms |
| 1,0001{,}000 |
| 30.9​ms30.9ms |
| 55.1​ms55.1ms |
| 0.1​ms0.1ms |
| 12.8​ms12.8ms |
| 5,0005{,}000 |
| 36.7​ms36.7ms |
| 60.3​ms60.3ms |
| 0.1​ms0.1ms |
| 12.8​ms12.8ms |
| 10,00010{,}000 |
| 47.3​ms47.3ms |
| 72.7​ms72.7ms |
| 0.1​ms0.1ms |
| 14.9​ms14.9ms |
| 20,00020{,}000 |
| 66.2​ms66.2ms |
| 92.9​ms92.9ms |
| 0.1​ms0.1ms |
| 14.3​ms14.3ms |
Figure 3: Shadow-index scaling. Persistent GIT_INDEX_FILE commitTurn latency remains below 100​ms100ms (p95p_{95}) at 20,00020{,}000 tracked files while project(HEAD) remains flat.

#### Constructed synthetic P1 ablations (npm run eval).

Four deterministic synthetic rubric scenarios isolate each architectural mechanism from LLM decoding variance (Table 3).
Active prompt size drops by 76.5%76.5\% compared to unmasked linear transcripts.
Multi-compaction KV-cache retention rises from 47.5%47.5\% (an 88-message sliding window) to 91.0%91.0\%.
Cold recall after three compactions rises from 10%10\% (active context only) to 100%100\%, while subagent handoffs compress context to 3.0%3.0\% and preserve full parent2 provenance.

Table 3: Synthetic P1 ablation scorecard (npm run eval).

| ID |
| Metric |
| git-harness |
| Baseline |
| P1-POLLUTION |
| Active Context Reduction |
| −76.5%-76.5\% (1,0541{,}054 ch) |
| 0.0%0.0\% (4,4894{,}489 ch) |
| P1-KVCACHE |
| KV-Cache Prefix Hit (25 turns + compact) |
| 91.0%91.0\% |
| 47.5%47.5\% (sliding window) |
| P1-RECALL |
| Cold Recall Precision (after 3 compactions) |
| 100%100\% (10/1010/10) |
| 10%10\% (1/101/10 active-only) |
| P1-HANDOFF |
| Subagent Handoff Compression Ratio |
| 3.0%3.0\% + parent2 |
| 100%100\% (inline transcript) |

#### Full 89-task Terminal-Bench v2.1 sweep.

We evaluated git-harness against Pi on all 89 Terminal-Bench v2.1 tasks [10] (k=1k=1) using an identical OpenAI-compatible reasoning endpoint, identical timeouts, and identical Harbor sandboxes (Table 4, Figures 4 and 5).

Table 4: Clean full 89-task Terminal-Bench v2.1 sweep (k=1k=1, identical reasoning model and timeouts; 10:1 cache pricing: $3\$3/1M uncached input, $0.30\$0.30/1M cached input, $15\$15/1M output).

| Metric |
| pi |
| git-harness |
| Tasks Passed (Clean Full-Sweep Pass@1) |
| 76/8976/89 (85.39%85.39\%) |
| 79/8979/89 (88.76%88.76\%) |
| McNemar Exact Two-Sided pp |
| — |
| p=0.549p=0.549 (77 vs. 44) |
| Failures (Logic / AgentTO / VerifTO / Crash) |
| 1010 / 22 / 11 / 00 |
| 99 / 11 / 00 / 00 |
| Agent Duration (Median / Mean) |
| 72.9​s72.9s / 231.2​s231.2s |
| 68.5​s68.5s / 194.6​s194.6s |
| Est. API Cost (Median / Mean, 10:1 cache) |
| $0.141\$0.141 / $0.282\$0.282 |
| $0.150\$0.150 / $0.238\$0.238 |
| Per-Task KV-Cache Hit (Mean / Median) |
| 86.19%86.19\% / 87.39%87.39\% |
| 86.95%86.95\% / 88.72%88.72\% |
| Weighted Live KV-Cache Hit Rate |
| 93.71%93.71\% |
| 94.08%94.08\% |
| Git Checkpoint Overhead (Median / Mean) |
| — |
| 0.545%0.545\% / 1.248%1.248\% |
| Portable session.bundle Survival |
| — |
| 89/8989/89 (100%100\%, 42.5​KB42.5KB med) |
Figure 4: KV-cache efficiency across 89 Terminal-Bench v2.1 tasks. (a) Empirical CDF of per-task KV-cache hit rate (median 88.72%88.72\% vs. 87.39%87.39\% for Pi, paired Wilcoxon p=0.525p=0.525); (b) weighted uncached prefill rate (1−Rcache1-R_{cache}), 5.92%5.92\% for git-harness vs. 6.29%6.29\% for Pi.

Figure 5: Cost and Git overhead across 89 tasks. (a) Paired estimated API cost under 10:1 cache pricing (mean $0.238\$0.238 vs. $0.282\$0.282, total $21.16\$21.16 vs. $25.14\$25.14); (b) empirical CDF of Git checkpoint overhead (% wall time), with median 0.55%0.55\% and mean 1.25%1.25\%.

git-harness solves 79/8979/89 (88.8%88.8\%) tasks compared to Pi’s 76/8976/89 (85.4%85.4\%) with zero crashes and one timeout (+3.4​pp+3.4pp, McNemar exact p=0.549p=0.549, 77 vs. 44 discordant pairs; Table 4).
An initial sweep with always-on Turn-0 subagents enabled scored 72/8972/89 (80.9%80.9\%); the 79/8979/89 run reflects a second, tuned configuration with eager Turn-0 subagents disabled (chosen after RQ2) and the persistent python_repl enabled (used on 19/8919/89 tasks for 8282 calls).
Under this setup, git-harness finishes faster than Pi on both median (68.5​s68.5s vs. 72.9​s72.9s) and mean (194.6​s194.6s vs. 231.2​s231.2s) duration.
It lowers mean API spend by 15.8%15.8\% ($0.238\$0.238 vs. $0.282\$0.282; total $21.16\$21.16 vs. $25.14\$25.14), while median per-task cost is slightly higher ($0.150\$0.150 vs. $0.141\$0.141).
Live KV-cache hit rates are statistically indistinguishable from Pi (88.72%88.72\% vs. 87.39%87.39\% median, Wilcoxon p=0.525p=0.525; 94.08%94.08\% vs. 93.71%93.71\% weighted), consistent with treating append-only prefixes as a structural property of the harness, not a measured hit-rate advantage over Pi on this endpoint.
Git checkpointing adds only 0.55%0.55\% median wall time, and all 89/8989/89 trials export valid bundles (42.5​KB42.5KB median) even across timeouts.

#### 3.2 RQ2: Single-seed component ablation (15 feature-active tasks)

To see how individual mechanisms behave on long tasks, we selected the 15 most feature-active tasks under 950​s950s from the initial full-harness 89-task sweep (72/8972/89).
We then toggled off one mechanism at a time (k=1k=1): blob offloading, stuck-loop guardrails, and always-on subagent delegation.
Because this ablation uses one seed (n=15n=15, k=1k=1) on tasks drawn from the same sweep, Pass@1 deltas are underpowered and timeout counts reflect single-run events (Table 5, Figure 6).

Table 5: Single-seed (k=1k=1) 4-arm component ablation on the 15 most feature-active Terminal-Bench v2.1 tasks (plus pi reference). Costs include root + nested subagent tokens under 10:1 cache pricing.

| Configuration |
| Pass@1 |
| Timeouts |
| Med / Mean Dur |
| W-KV-Cache |
| Med / Mean Cost |
| Total Cost |
| pi (reference) |
| 12/1512/15 (80.0%80.0\%) |
| 11 |
| 144.4​s144.4s / 367.8​s367.8s |
| 91.86%91.86\% |
| $0.253\$0.253 / $0.307\$0.307 |
| $4.60\$4.60 |
| Full git-harness |
| 11/1511/15 (73.3%73.3\%) |
| 00 |
| 404.1​s404.1s / 417.7​s417.7s |
| 96.16%96.16\% |
| $0.442\$0.442 / $0.651\$0.651 |
| $9.76\$9.76 |
| −- No blob:// offload |
| 10/1510/15 (66.7%66.7\%) |
| 33 |
| 419.9​s419.9s / 795.4​s795.4s |
| 96.69%96.69\% |
| $0.571\$0.571 / $0.904\$0.904 |
| $13.56\$13.56 |
| −- No StuckLoopHook |
| 10/1510/15 (66.7%66.7\%) |
| 22 |
| 429.7​s429.7s / 561.3​s561.3s |
| 96.85%96.85\% |
| $0.350\$0.350 / $0.678\$0.678 |
| $10.17\$10.17 |
| −- No subagent (Git core) |
| 14/1514/15 (93.3%93.3\%) |
| 00 |
| 296.5​s296.5s / 470.9​s470.9s |
| 97.76%97.76\% |
| $0.201\$0.201 / $0.649\$0.649 |
| $9.73\$9.73 |
Figure 6: Single-seed 4-arm component ablation on 15 feature-active Terminal-Bench v2.1 tasks. Removing blob:// offloading or StuckLoopHook coincided with container timeouts and +34%​–+90%+34\%--+90\% mean duration increases, whereas disabling eager Turn-0 subagent delegation lifted Pass@1 to 14/1514/15 (93.3%93.3\%) and cut median cost by 55%55\%.

Disabling blob offloading nearly doubled mean wall time (418​s418s to 795​s795s), raised total spend by 39%39\%, and coincided with three timeouts (Table 5).
This aligns with prior evidence for observation masking [8].
Disabling stuck-loop guardrails raised mean duration by 34%34\% and coincided with two timeouts.
Disabling always-on subagents moved the opposite way.
Keeping only the Git core lifted Pass@1 from 11/1511/15 to 14/1514/15 with zero timeouts, raised weighted KV-cache hit rate to 97.8%97.8\%, and cut median per-task cost by 55%55\% ($0.442\$0.442 to $0.201\$0.201).
This echoes Prime Agent’s observation that current models struggle to decide when to spawn subagents [5].
We therefore ran git-harness with subagents disabled by default in RQ3.

#### 3.3 RQ3: Multi-model and cross-harness comparison

To test how harness designs interact across model families [18, 3], we evaluated five harnesses across four frontier models.
Four harnesses ran per model (240240 matrix trials) on the same 15 Terminal-Bench v2.1 tasks in isolated Docker containers at high reasoning effort.
git-harness, Pi, and Prime Agent ran across all four models; Claude Code ran on Opus 5.5 and Fable 5.2; and Codex ran on self-hosted DeepSeek v4.1 and GLM 5.3.
We parsed all token and cost metrics directly from raw agent session logs.
Harbor’s summary file undercounts Claude Code streaming output tokens by 48×–62×48×--62× and zeroes usage fields on timeouts, omitting $19.97\$19.97 (22.4%22.4\% of total Anthropic spend).
Because each cell covers n=15n=15 tasks (11 task =6.7​pp=6.7pp), this matrix tests cross-model parity, cost behavior, and failure modes rather than fine-grained Pass@1 rankings.

Table 6: Four-model evaluation across five harnesses (four per model, 1616 cells ×15=240× 15=240 matrix trials, plus 3131 wire-protocol validation trials and 3030 latest-runtime Anthropic trials) on 15 hard Terminal-Bench v2.1 tasks. TO: container timeouts; Med Dur: median wall time. Anthropic dollar costs use effective unit rates inferred from claude-code’s cumulative modelUsage ledger (Opus 5.5: $4/$20/$0.20/$5\$4/\$20/\$0.20/\$5; Fable 5.2: $8/$40/$0.20/$10\$8/\$40/\$0.20/\$10 per 1M fresh-in/out/cache-read/cache-write; see Limitations).

| Model (high) |
| Harness |
| Pass@1 |
| TO |
| Med Dur |
| Spend ($/Pass) |
| Claude Opus 5.5 |
| git-harness |
| 14/1514/15 (93.3%93.3\%) |
| 00 |
| 280​s280s |
| $8.39\$8.39 ($0.60\$0.60) |
| pi 1.7.0 |
| 12/1512/15 (80.0%80.0\%) |
| 00 |
| 128​s128s |
| $4.65\$4.65 ($0.39\$0.39) |
| prime-agent 0.10.5 |
| 13/1513/15 (86.7%86.7\%) |
| 1∗1^{*} |
| 146​s146s |
| $7.01\$7.01 ($0.54\$0.54) |
| claude-code |
| 13/1513/15 (86.7%86.7\%) |
| 00 |
| 264​s264s |
| $7.88\$7.88 ($0.61\$0.61) |
| Claude Fable 5.2 |
| git-harness |
| 13/1513/15 (86.7%86.7\%) |
| 00 |
| 849​s849s |
| $30.69\$30.69 ($2.36\$2.36) |
| claude-code |
| 14/1514/15 (93.3%93.3\%) |
| 11 |
| 271​s271s |
| $22.54\$22.54 ($1.61\$1.61) |
| prime-agent 0.10.5 |
| 12/1512/15 (80.0%80.0\%) |
| 00 |
| 297​s297s |
| $17.83\$17.83 ($1.49\$1.49) |
| pi 1.7.0 |
| 12/1512/15 (80.0%80.0\%) |
| 2∗2^{*} |
| 382​s382s |
| $22.35\$22.35 ($1.86\$1.86) |
| DeepSeek v4.1 |
| git-harness |
| 12/1512/15 (80.0%80.0\%) |
| 2∗2^{*} |
| 824​s824s |
| local |
| prime-agent 0.10.5 |
| 10/1510/15 (66.7%66.7\%) |
| 00 |
| 446​s446s |
| local |
| pi 1.7.0 |
| 9/159/15 (60.0%60.0\%) |
| 11 |
| 590​s590s |
| local |
| codex 0.77.0 |
| 4/154/15 (26.7%26.7\%) |
| 44 |
| 680​s680s |
| local |
| GLM 5.3 |
| git-harness |
| 7/157/15 (46.7%46.7\%) |
| 22 |
| 249​s249s |
| local |
| pi 1.7.0 |
| 7/157/15 (46.7%46.7\%) |
| 22 |
| 275​s275s |
| local |
| prime-agent 0.10.5 |
| 8/158/15 (53.3%53.3\%) |
| 22 |
| 322​s322s |
| local |
| codex 0.77.0 |
| 6/156/15 (40.0%40.0\%) |
| 55 |
| 835​s835s |
| local |
∗Includes timeout trial(s) whose final workspace still passed pytest verification (both DeepSeek v4.1 git-harness timeouts passed pytest). On Claude Opus 5.5 and Claude Fable 5.2, git-harness ran with --python-repl, --step-timeout-sec 300, and zero timeouts; its sole Opus 5.5 failure is Anthropic’s third-party Cyber Safeguards refusal on feal-linear-cryptanalysis.

Figure 7: Four-model cross-harness Pass@1 and wire-protocol debugging deltas. (a) Pass@1 across four frontier models and five harnesses (four per model, n=15n=15 per cell); (b) before-after Pass@1 deltas from applying Lesson 4 wire-protocol fixes to git-harness.

Figure 8: Anthropic prompt-cache and cost breakdown across 120 trials. (a) Total spend scales almost linearly with output and thinking tokens (r=+0.976r=+0.976 on per-model price-normalized cost) because prompt-cache reads are 100×–200×100×--200× cheaper than output tokens; (b) total spend per passed task including failures and timeouts.

#### Anthropic prompt-cache behavior and cost per pass.

Across 120 Anthropic trials (Table 6, Figures 7 and 8), raw session logs show all four harnesses achieving 89.0%​–​93.2%89.0\%--93.2\% weighted prompt-cache hit rates.
Because cached input reads cost roughly two orders of magnitude less than output tokens, output and thinking volume drives almost all spend (r=0.976r=0.976 on price-normalized cost).
Initial prompt size has negligible effect (r=0.027r=0.027), even though Claude Code (17.6​K​–​19.0​K17.6K--19.0K median Turn-0 tokens) and Prime Agent (13.3​K​–​13.4​K13.3K--13.4K) start with 6×–9×6×--9× larger Turn-0 prompts than git-harness (2.3​K2.3K) and Pi (2.8​K2.8K).
Note that the Anthropic git-harness cells in Table 6 reflect a re-run on our newer runtime (--python-repl and --step-timeout-sec 300), whereas the other harnesses kept their single initial matrix run.
In cost per pass, git-harness trades higher output volume for solving harder tasks.
On Opus 5.5, git-harness reaches 14/1514/15 (93.3%93.3\%) at $0.60\$0.60/pass and is the only harness to solve filter-js-from-html.
That cost per pass sits slightly below Claude Code ($0.61\$0.61) and above Prime Agent ($0.54\$0.54) and Pi ($0.39\$0.39).
On Fable 5.2, git-harness solves 13/1513/15 with zero timeouts, including filter-js-from-html for $2.36\$2.36.
Its average cost per pass on Fable 5.2 is $2.36\$2.36, the highest of the four harnesses (Prime Agent $1.49\$1.49, Claude Code $1.61\$1.61, Pi $1.86\$1.86), and its median duration (849​s849s) is roughly 3×3× that of Claude Code (271​s271s) and Prime Agent (297​s297s).
Longer extended-thinking traces and more turns (14.014.0 median steps in raw logs vs. 7.07.0 for Pi and 8.08.0 for Claude Code) explain both the extra spend and wall time; sam-cell-seg alone used 200.5​K200.5K output tokens ($8.84\$8.84).

#### Tool usage patterns.

Even with 12–22 registered tools in Claude Code, Anthropic models routed 81%​–​91%81\%--91\% of calls through Bash.
They never called Grep, Glob, Agent, or TodoWrite.
Similarly, Prime Agent routed 98.7%98.7\% of calls through its persistent Python REPL and made zero recursive subagent (rlm.spawn) or online refinement (refine.run) calls across inspected trials.
Its strong results on GLM 5.3 (8/158/15) and DeepSeek v4.1 (10/1510/15) come from stateful in-memory Python execution, not recursive subagent calls.

#### Provider API vs. first-party safeguards.

On feal-linear-cryptanalysis (n=1n=1 task), all 6/66/6 third-party API runs across Opus 5.5 and Fable 5.2 (git-harness, Pi, Prime Agent) terminated at Step 2.
Anthropic’s Cyber Safeguards refused each run right after reading feal.c, whereas both first-party Claude Code runs proceeded and passed (Appendix A, Case Study B).
Although observed on one task, this shows that provider safety policies can treat first-party and API clients differently on security-adjacent benchmarks.

#### Per-harness failure modes.

Each harness showed recurring failure modes across models.
Codex suffered edit-and-test oscillation timeouts, including 127127 consecutive edits to one file on make-mips-interpreter and 113113 repeated test runs on filter-js-from-html.
Pi stalled inside blocking synchronous shell calls (1,847​s1{,}847s on regex-chess).
Prime Agent deadlocked for 3,148​s3{,}148s on leaked async shell handles after already passing the task’s tests (Appendix A, Case Study C).
git-harness exported valid bundles on all 60/6060/60 runs at 0.35%0.35\% mean Git overhead (0.12%0.12\% excluding one nested git clone cache outlier).

#### 3.4 RQ4: Wire-protocol debugging lessons and unpacked DAG forensics

#### Before-after debugging deltas (Figure 7b).

Auditing portable bundles and per-step profiles across our four models turned up three wire-protocol bugs in earlier git-harness runs.
These are before-after bug fixes on our own harness, and on DeepSeek v4.1 two fixes shipped together.
They are practical debugging lessons, not single-factor controlled ablations.
First, dropping prior reasoning traces on DeepSeek v4.1 forced the model to re-derive state every turn and dropped Pass@1 to 6/156/15 with 55 timeouts.
Echoing prior reasoning and capping inline images at 44 per compaction window lifted Pass@1 to 12/1512/15 and cut total output tokens by 14.4%14.4\%.
On video-processing, bounding inline PNG frames also resolved a decode collapse caused by 30​–​5730--57 repeated images.
Second, capping Anthropic adaptive-thinking models at 16​K16K output tokens with forgiving write coercion caused truncated writes to fail silently.
This bug dropped Fable 5.2 from 13/1513/15 to 10/1510/15 and trapped Opus 5.5 on make-mips-interpreter in an 1111-turn empty-write loop (180.2​K180.2K loop tokens; 223​K223K tokens and $4.81\$4.81 total) before timeout.
Raising the streaming ceiling and rejecting missing write content solved make-mips-interpreter in 551​s551s for $1.53\$1.53 (Appendix A, Case Study A) and lifted Opus 5.5 from 12/1512/15 (80.0%80.0\%) to 13/1513/15 (86.7%86.7\%) in Figure 7b. Adding python_repl and the step watchdog later lifted Opus 5.5 to 14/1514/15 (93.3%93.3\%) in Table 6.

#### Unpacked DAG case studies.

Appendix A reproduces unpacked commit graphs from session.bundle alongside cross-harness side-by-side forensics.
In winning-avg-corewars, the parent spawns three concurrent subagents (strategy-a/b/c) that consume 1.18​M1.18M worker tokens across isolated branches.
Three dual-parent merge commits (869c43da, 64a967aa, 42c612eb) then integrate the results while keeping parent context under 13.5​K13.5K tokens.
In path-tracing-reverse, a 243243-step run (247247 commits) maintains a 99.3%99.3\% live KV-cache hit rate.
At Step 224, a dual-parent compaction anchor (c5a8756c) drops active context from 160.0​K160.0K to 1.5​K1.5K tokens, followed by 2​–​4​ms2--4ms FTS5 recall queries on Steps 239 and 241.

### 4 Related Work

#### Coding agent harnesses and harness engineering.

SWE-agent [16] formalized Agent-Computer Interfaces (ACIs), while OpenHands [13, 14] introduced a modular event-stream runtime and SDK.
Recent empirical work treats harness engineering as its own discipline [2, 11, 3].
Controlled factorials show that harness variance can exceed model variance by 7.8×7.8× [18], while longitudinal studies quantify how harness changes shift accuracy on fixed models [12].
Several recent systems also explore automated harness synthesis [9, 6, 7].
Architecturally, Prime Agent [5] is closest to our work.
It combines a persistent IPython REPL (RLM abstraction), async recursive subagents over live message queues, and a typed Continual Harness on custom disk persistence.
Prime Agent prioritizes programmatic expressivity and live messaging, while noting open issues with irreversible actions and contaminated online skill updates.
git-harness instead prioritizes a minimal, zero-dependency Git storage layer with atomic chat-and-file rewind, boundary-only branch merges, deterministic pre-commit gates, and append-only prompt prefixes (Table 7).
We adopt Prime Agent’s persistent Python REPL pattern as an optional Layer 2 tool while keeping all state, orchestration, and provenance strictly Git-native.

Table 7: Architectural comparison of git-harness against contemporary coding agent harnesses.

| Capability |
| git-harness |
| Prime Agent |
| GCC |
| OpenHands |
| pi |
| Storage substrate |
| Native Git plumbing |
| Custom disk/daemon |
| .GCC/ MD |
| Event log + FS |
| JSONL |
| Co-atomic chat + FS rewind |
| Yes (1 commit) |
| Separate |
| Partial |
| No |
| No |
| Zero host-repo pollution |
| Yes (shadow idx) |
| N/A |
| No (.GCC/) |
| Container |
| N/A |
| Append-only prompt prefix |
| Yes (-1st-par) |
| Not reported |
| No |
| Event-stream |
| Append-only |
| Agent-to-agent comm. |
| Branch merge + notes |
| Async queues |
| Manual merge |
| Event bus |
| None |
| Multi-agent provenance |
| parent2 + notes |
| Queue tree |
| Manual merge |
| Sub-events |
| None |
| Pre-commit memory gates |
| Unit-tested |
| Noted open issue |
| No |
| No |
| N/A |
| Portable single-file trace |
| git bundle |
| Log dir |
| Dir |
| Log dir |
| JSONL |

#### Git-based agent state and memory.

Git Context Controller (GCC) [15] models agent memory using Git metaphors (COMMIT, BRANCH, MERGE) inside a custom .GCC/ markdown directory.
EvoGit [1] coordinates decentralized code evolution through a Git phylogenetic graph.
git-harness drops the metaphor and runs directly on Git’s object database, private shadow indices, linked worktrees, and notes.
This unifies sessions, workspace snapshots, blob offloading, subagents, memory, and skills without touching user branches.

#### Context compression and KV-cache economics.

ACE [17] evolves itemized context playbooks to prevent context collapse, while Lindenbauer et al. [8] show that observation masking matches LLM summarization at lower cost.
git-harness’s blob offloading pairs observation masking with content-addressed retrieval.
First-parent projection keeps prompt prefixes append-only purely at the harness layer across any provider that supports prefix caching.

#### Evaluation rigor for coding agents.

Terminal-Bench [10] provides realistic containerized CLI tasks.
HAL [4] and the Agentic Benchmark Checklist (ABC) [19] set standards for cost-normalized evaluation, paired significance testing, and transparent reporting, which we follow throughout Section 3.

### 5 Conclusion and Limitations

git-harness offers an alternative way to structure a coding agent harness: putting all five subsystems directly on Git’s content-addressed object model replaces five separate stores with one zero-dependency runtime.
Our evaluation tests whether this Git-native design holds up in practice alongside existing harnesses.
On the 89-task Terminal-Bench v2.1 sweep, git-harness matches Pi (79/8979/89 vs. 76/8976/89, p=0.549p=0.549), lowers mean latency (194.6​s194.6s vs. 231.2​s231.2s) and mean cost ($0.238\$0.238 vs. $0.282\$0.282; median $0.150\$0.150 vs. $0.141\$0.141), adds 0.55%0.55\% median Git overhead, and achieves 100%100\% bundle survival.
Across 240 cross-harness trials spanning four frontier models and five harnesses, git-harness achieves comparable Pass@1 with zero Anthropic timeouts, while taking longer and costing more per pass on Fable 5.2 because of extended thinking traces.
Our trajectories also point to three practical lessons: eager Turn-0 subagent delegation hurt accuracy and cost in our single-seed ablation, output tokens and timeout tail-risk govern Anthropic spend, and portable forensics expose wire-protocol bugs that otherwise hide behind fixed-model scores.

#### Limitations.

Several boundaries scope these findings.
First, all Terminal-Bench v2.1 runs use a single seed (k=1k=1) and n=15n=15 cross-model slices, so small accuracy differences (p=0.549p=0.549 on the 89-task sweep) are underpowered. Both the 79/8979/89 sweep (up from 72/8972/89 with full subagents) and the Anthropic git-harness cells also reflect a second runtime pass on the same benchmark, not an untouched held-out suite.
Second, RQ1 used one OpenAI-compatible endpoint, Anthropic dollar figures rely on effective unit rates inferred from Claude Code’s usage ledger (not a published rate card), and live KV-cache hits still depend on provider-side TTLs and eviction outside the harness.
Third, boundary-only subagent merges intentionally give up mid-flight peer steering (unlike queue-based systems such as Prime Agent [5]), and Layer 4’s memory promotion gates are covered by unit tests, not an adversarial memory-poisoning benchmark.
Addressing these bounds requires multi-seed evaluation of the frozen runtime on held-out benchmarks.
