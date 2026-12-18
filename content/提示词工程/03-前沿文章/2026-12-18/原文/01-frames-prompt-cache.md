# 原文存档｜Frames: The Prompt Cache as a Third Category of Agent Context, Beside Memory and Skills

> 来源：arXiv 2612.25352（Google）　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.25352
> 说明：本文件为原文存档（arXiv PDF 文本提取），供与中文译文对照。

---

### Abstract
Language agents manage two categories of context: Memory holds what the agent knows
(Park et al., 2023; Packer et al., 2023), and Skills hold how it works (Wang et al., 2023;
Anthropic, 2025). Both decide what enters the prompt, but neither governs what the prompt
costs. For long-running agents, input cost is dominated by the provider's prompt cache.
Across 206,753 model calls and 14,022 sessions recorded in a single developer's production
workspace on an agent harness for coding and productivity work between July and November
2026, 89.9% of prompt tokens were served from cache. Cache writes were only 9.3% of
prompt tokens, yet they accounted for 54–68% of input spend. A hit-rate dashboard reports
such an agent as healthy while most of its input budget goes to rewrites.

We propose Frames as a third category of agent context. A Frame is a named, versioned,
byte-stable prompt prefix paired with a sharing and lifetime policy, a per-call cost and reset
ledger, and a replay evaluation that prices policy changes on recorded traffic before
deployment. Like a skill, a Frame is a declarative file (FRAME.md) owned and versioned by the
user.

We make five contributions:

1. The Frame abstraction (§3): A formal definition of Frames, the FRAME.md file format,
and why Frames cannot be reduced to working memory.
## 2. Production measurement study (§4): An analysis of 206,753 calls with every cache
reset labelled by cause. The largest expense is not idle expiry (15% of write spend) but
warm prefixes the agent failed to read (59%).
## 3. System interventions and negative results (§5): Five harness changes that cut
weekly cache-write spend by 23% in replay, alongside two intuitive policies that lose
money: keep-alive pings (costing 6.5x the rewrites they spared) and a 1-hour cache
lifetime on interactive threads (+31% weekly write spend).
## 4. Observability and evaluation surfaces (§6): A shipped cache Bill and per-thread
X-ray that surface avoidable rewrites rather than hit rate, paired with a replay gate.

## 5. Empirical evaluation and scope taxonomy (§7–§8): An end-to-end implementation
of FRAME.md evaluated across three live experiments (34 threads): a project Frame
raises first-call cache reads from 16.3% to 72.9% (−61% first-call cost); lifetime:
auto breaks even on the third thread when arrivals are 7–15 minutes apart (−27%
first-call cost vs. 5m); and pinning 3 repository files eliminates opening file-read turns
(−40% whole-turn cost, −29% wall time)—followed by a data-driven design for six
Frame scopes beyond projects.
## 1. Introduction
An agent's context window is the sole interface between its accumulated state and what the
model sees on the next call. Prior work has organized that state into two categories, each
established by naming a structure, building it into an agent, and measuring its effect by
ablation:

- Memory. Generative Agents (Park et al., 2023) introduced the memory stream, a
natural-language log retrieved by recency, importance, and relevance, synthesized into
higher-level reflections. MemGPT (Packer et al., 2023) framed context management as
an operating-system problem: the context window is RAM, external storage is disk, and
the agent pages state between them.
- Skills. Voyager (Wang et al., 2023) introduced an indexed library of executable skills.
Anthropic's Agent Skills (2025) standardized skills as SKILL.md directories loaded via
progressive disclosure: roughly 100 tokens of metadata per skill sit in the prompt,
while the full instructions load only on demand. CoALA (Sumers et al., 2023) unified
both categories into working memory plus episodic, semantic, and procedural
long-term memory.

These categories govern what the model sees. They ignore a property that now governs agent
economics: providers price cached prefixes very differently from fresh tokens. On Anthropic's
API, writing to the 5-minute cache costs 1.25x the base input rate, writing to the 1-hour cache
costs 2.0x, and reading from cache costs 0.05–0.10x (Anthropic, 2025b). Because prompt
caches match strictly from the first byte, a single mutated byte early in the prompt converts
every subsequent token from a read into a write. Two agents sending semantically identical
context can differ several-fold in cost depending on prefix stability.

In the production agent harness we study, long-running threads carry prefixes of roughly
250k tokens assembled from 17 system blocks, an 85-tool declaration, and conversation
history. Although 89.9% of prompt tokens are read from cache, the 9.3% written to cache
represent 54% of input spend when reads are billed at 0.10x base and 68% at 0.05x (§4.1).

The operational question is not how often the cache hits, but which rewrites the agent caused
and could have avoided.

Neither Memory nor Skills owns this problem. A memory digest that re-renders hourly is valid
memory management that invalidates every block behind it. A skill loader that appends tools
mid-thread is valid capability management that forces a full rewrite. Existing APIs expose
low-level mechanisms (breakpoints, TTLs, session-affinity hints) and observability tools report
token counters, but no agent abstraction lets users inspect why a cache broke, declare the
prefix a group of calls shares, or price a cache policy on recorded traffic before shipping it.

We argue that the prompt cache is a third category of agent context, with its own user-owned
object, lifecycle, and evaluation: a Frame.

Skills are how the agent works. Memory is what it knows. Frames are what it keeps
resident, and what keeping it there costs.

In MemGPT's operating-system analogy, if the context window is RAM and external storage is
disk, the provider's warm KV prefix is the CPU cache, and a Frame is the pinned page frame
kept resident across calls.
## 2. Background
2.1 Provider Prompt Caching
Major LLM providers cache prompt prefixes under three main models:

Provider Caching Unit Caller Controls Lifetime Pricing Model
Anthropic Prefix up to a
cache\_control
breakpoint (max 4 per
request)
Breakpoint
placement, TTL
5 min or 1 h,
refreshed on
read
Write: 1.25x (5m) or 2.0x (1h)
base; Read: 0.05–0.10x base
OpenAI Automatic prefix
matching
prompt\_cache\_
key routing hint
Provider-man
aged
Discounted reads; no explicit
write fee

Provider Caching Unit Caller Controls Lifetime Pricing Model
Gemini API Explicit
CachedContent
resource
Create, update,
delete, TTL
Caller-specifi
ed
Per-hour storage fee plus
discounted reads

Three properties shape agent design:

1. Strict prefix matching: Any byte change at offset k invalidates all tokens after k.
## 2. Composite cache keys: The cache key includes request parameters beyond prompt
text, such as reasoning effort (§4.3).
3. Locality requirements: Because distributed serving pools partition KV caches across
replicas, a cache hit requires identical tools, identical leading bytes, identical
cache-key parameters, and session- or prefix-affinity routing (via a caller-supplied
affinity hint or gateway header where supported) to a serving replica holding the entry.
2.2 Existing Controls and Observability
In our agent harness, memory uses short-term, long-term, and archived stages with
reciprocal-rank fusion (RRF) retrieval over BM25 and vector indices, while skills use SKILL.md
progressive disclosure. Both categories provide user-facing objects, lifecycles, and
evaluations, yet both mutate the prompt without regard to byte offset or rewrite frequency.
Meanwhile, current cache tooling stops short of a context abstraction:

Surface Visible Metrics Caller Controls Pre-deployment
Policy Replay
Provider APIs Per-request read/write token
counts
Developer-level breakpoints, keys, TTLs No
LLM
observability
Cached tokens and cost per
trace
None No
Agent
applications
Context-window usage meter None (hardcoded by vendor) No

2.3 Baseline Cache Management Without Frames
Before introducing Frames, the harness managed prompt caching through six point
mechanisms, each added after a measured production loss:

## 1. System/tail split: A sentinel divides the system prompt into a static upper half
carrying the single system cache breakpoint and a volatile lower tail (current clock,
active goal state) rebuilt uncached on every call.
## 2. Three message breakpoints: The remaining three breakpoints sit on user messages:
the newest message, a lookback bridge when a turn emits more content blocks than
the provider's 20-block lookback window, and ordinal fallbacks pinned to every 4th
user message. Ordinal pinning replaced tail-relative placement after a trace showed 6
of 12 calls missing the cache.
## 3. Per-session block freeze: Blocks rendered from shared state (such as the skills
catalogue) are held byte-identical within a session until the session has been idle for 5
minutes or active for 1 hour.
## 4. Sibling sub-agent affinity routing: Sub-agents spawned by one parent share a
prefix-affinity hint derived from their common prefix, and the first call of a cold batch
runs before its siblings. Across 3 batches of 4 concurrent sub-agents, cache hits rose
from 15 of 36 calls to 25 of 28.
5. Scheduled-run prefix sharing: Unattended scheduled jobs share a prefix-affinity hint
and use the 1-hour TTL when the prefix recurred within the past hour (§5.1).
## 6. Default 5-minute TTL: All interactive sessions use the 5-minute TTL without
keep-alive pings (§5.2).

These six mechanisms are local to a single session or a single parent's sub-agent batch,
leaving three structural gaps:

- No cross-thread sharing for interactive work. Every new root thread uses its own
session ID for replica affinity, and its system breakpoint sits after per-thread blocks
(user preferences, memory digest, version-control state). Two threads in the same
project send identical tools, base instructions, rules, and skills, yet neither can read the
other's cache entry.
- Accidental block ordering. Prompt block order is determined implicitly by procedural
call order in the prompt assembler. Whenever a volatile block sits above a shared
block, mutating the volatile block forces a rewrite of everything below it (§4.4).

None
- Unversioned, untestable layouts. Because the prompt layout has no identifier or
version, cost regressions cannot be attributed to layout edits, and candidate layouts
cannot be evaluated before deployment.

A Frame closes all three gaps without replacing the six baseline mechanisms, which continue
to manage tokens after the frame breakpoint.
## 3. The Frame Abstraction
3.1 Definition
A Frame is a 4-tuple (Bytes, Policy, Ledger, Eval):

- Bytes: An ordered, compiled prefix comprising the tools declaration followed by
shared system blocks (base instructions, rules, skills catalogue, pinned documents) up
to a dedicated frame breakpoint, identified by a content hash.
- Policy: The sharing scope (project, job, role, fork, purpose, or team), the cache
lifetime (5m, 1h, or auto), block freeze rules, and pinned request parameters.
- Ledger: Per-call cache-read, cache-write, and uncached token counts, attributed to
the Frame version and paired with a classified cause whenever the cache resets.
- Eval: A trace replay that prices a candidate Frame policy against recorded call history,
paired with a quality evaluation whenever model-visible text or ordering changes.

A framed prompt is assembled strictly in order of decreasing stability:

| tools | frame blocks | thread blocks | conversation history | volatile tail |
  ^--- shared across scope ---^  ^--- per thread ---^           ^-- uncached -^
                 frame breakpoint ┘

Mid-thread updates to volatile state never mutate the Frame; they are appended to the
uncached tail as superseding notes.
3.2 Declarative Specification: FRAME.md
Following the SKILL.md pattern, a Frame is a human-readable file stored in the workspace
(frames/&lt;scope-id>/FRAME.md). Listing 1 shows the production FRAME.md evaluated in
§7:

None
---
name: agent-harness-eng
version: 1
lifetime: auto          # 5m | 1h | auto (upgrades to 1h when served within the
past hour)
layers:                 # shared system blocks, assembled first in this exact
order
  - base\_instruction
  - user\_rules
  - environment
  - python\_caps
  - tool\_inventory
  - skills\_catalog
  - memory\_guidance
pinned:                 # project files appended inside the shared prefix
  - path: AGENTS.md
    max\_bytes: 8192
  - path: src/turn/AGENTS.md
    max\_bytes: 4096
  - path: docs/adr/README.md
    max\_bytes: 8192
---
Shared prefix for harness engineering threads. Pinned files capture the repository
conventions nearly every thread reads in its opening turns. Per-thread blocks
(stored preferences, memory digest, VCS state) are excluded so they cannot split
the shared prefix.

The parser enforces scope safety: listing a thread-specific block (such as memory\_digest)
in layers is rejected at parse time because it would give each thread a distinct hash. Relative
paths in pinned resolve from the Frame's directory (frames/&lt;scope-id>/), while absolute
paths resolve directly; the paths in Listing 1 are shortened from absolute repository paths for
readability. The Markdown body documents the rationale for human reviewers and is omitted
from the prompt.

Compiling FRAME.md performs three actions:

## 1. Prefix reordering: The assembler moves the declared layers to the top of the
system prompt, appends pinned files, and inserts a frame marker.
## 2. Zero-extra-breakpoint placement: The request builder places the single system
cache breakpoint at the frame boundary rather than the end of the system prompt,
preserving all 3 message breakpoints for conversation history.

## 3. Content-addressed affinity routing: Where the serving layer or gateway supports
session- or prefix-affinity hints, framed calls supply an affinity key hashed from
(tools, frame\_bytes, model), while non-textual cache-key parameters (such as
reasoning effort and thinking budget) are held constant across the scope by harness
policy rather than hashed into the affinity key today. Threads with identical Frame
bytes are steered to the same serving replica; a thread whose Frame bytes differ
receives a distinct affinity key automatically. Every call logs its Frame identifier
(&lt;name>@v&lt;version>-&lt;12-hex-hash>).
3.3 Why Frames Are Not Working Memory
A natural question is whether a Frame is simply CoALA's working memory (Sumers et al.,
2023) renamed. Three properties separate them:

## 1. Byte identity vs. semantic equivalence: Reordering two paragraphs leaves
working-memory semantics unchanged but invalidates the Frame and forces a full
cache write. Memory optimizes relevance; Frames optimize byte stability.
## 2. Non-textual cache keys: Request metadata such as reasoning effort and thinking
budgets sit inside the provider's cache key (§4.3). No memory taxonomy includes API
parameters, yet mutating one invalidates the cache identically to mutating prompt text.
## 3. Economic decay and break-even: A Frame decays on a 5- or 60-minute wall-clock
timer, carries an upfront write premium (1.25x or 2.0x), and has a quantitative
break-even threshold against idle expiry.

Dimension Memory Skills Frames
Core question What does the agent
know?
How does the agent
act?
What stays resident in cache, at what
cost?
Artifact unit Fact, episode, or summary SKILL.md package FRAME.md and compiled prefix
Identity Semantic meaning Name and version Byte hash + cache-key parameters
Lifetime Days to permanent Until edited 5–60 minutes, refreshed on read
Unmanaged failure
mode
Hallucination or stale
recall
Missing or wrong
capability
Repeatedly rewriting warm prefixes

Dimension Memory Skills Frames
Primary evaluation Recall and response
quality
Task completion
rate
Input cost share + response quality
## 4. Production Measurement Study
4.1 Workload and Methodology
We analyze 206,753 model calls across 14,022 sessions from a single developer's production
workspace between July 26 and November 23, 2026 (containing no other user's data). The
workload combines interactive coding threads, spawned sub-agents, and recurring scheduled
jobs served through a commercial prefix-caching API. Every call records uncached,
cache-read, and cache-write tokens, the byte lengths of all 17 system blocks, the tool list, and
(from November 9, 2026; 27,533 calls) an automated reset-cause classification.

Metric Value
Prompt tokens read from cache 29.35 B (89.9%)
Prompt tokens written to cache 3.02 B (9.3%)
Prompt tokens uncached 0.28 B (0.9%)
Cache writes as share of input spend (reads at 0.10x base) 54.0%
Cache writes as share of input spend (reads at 0.05x base) 68.4%

To attribute writes across the full history, we built a trace-driven cache simulator that
reconstructs each session's timeline under configurable TTLs and provider rate ratios (1x base
input, 0.05–0.10x read, 1.25x 5-minute write, 2.0x 1-hour write). Across 182,108 calls in 12,468
sessions, the simulator matches the empirical cache hit rate within 0.1 percentage points
(89.5% vs. 89.6%). We report all costs as shares of cache-write spend so findings depend only
on relative price ratios.

4.2 Attribution of Cache Writes
Write Category (Full History) Share of Write Spend
Warm rewrite within TTL (prefix was live, but &lt;50% of prompt read from cache) 59%
↳ Interactive root threads 30%
↳ Spawned sub-agents 29%
↳ Context compaction (prompt shrank >30%) 1%
Incremental turn growth 14%
Session cold start 12%
Idle expiry over human wait 11%
Idle expiry over tool execution 4%

Finding 1: The dominant cache expense is failing to read warm prefixes (59%), not idle
expiry (15%). Contrary to the assumption that cache misses come primarily from users
pausing between turns, nearly three-fifths of write spend occurs while the previous call's
entry is still warm.

Within the labelled window (27,533 calls), warm rewrites break down into four causes:

Labelled Cause Share
of All
Writes
Mechanism
lookback 27% Turn emitted more content blocks than the 20-block lookback window,
stranding the prior breakpoint
invalidated:* 11% A prefix block mutated mid-thread (primarily the tools array, stored
preferences, rules, or memory digest)

Labelled Cause Share
of All
Writes
Mechanism
availability 8% Prompt and parameters were identical, but the request landed on a
serving replica without the warm entry or experienced capacity eviction
Compaction / over\_ttl / other 4% Context compaction or TTL boundary races

Two of the three main causes (lookback and invalidated:*, totaling 38% of all writes) are
harness-level Frame defects rather than serving-infrastructure misses; the remaining 50% of
writes in the labelled window are expected cold starts and incremental turn growth, and
full-history context compaction (0.8%, rounded to 1% in the table above) is likewise an
expected size reduction rather than an avoidable miss.
4.3 Non-Textual Cache Keys
Finding 2: Mutating a request parameter invalidates the cache even when prompt bytes
are identical. Prior to November 9, 2026, 59–96% of sub-agents each week read less than
half of their first call's prompt on call 2 (peaking at 96% in the week of November 2).
Root-cause analysis showed that the turn loop lowered the effort parameter from xhigh on
call 1 to medium on call 2. Across the production log, 720 of 720 sub-agents that lowered
effort missed the message cache on call 2, whereas 14 of 14 that held effort constant hit it.
Controlled traces on an isolated harness confirmed the mechanism (7 of 9 misses before
holding effort constant vs. 0 of 6 after). Pinning effort across a sub-agent's lifetime reduced
the weekly call-2 miss rate from 96% to 16% and then 1%.
4.4 Prefix Instability vs. History Length
Finding 3: Where a mutation lands matters more than its size. In one traced session, a
1,513-byte update to the MCP-servers block (the 15th of 17 system blocks) invalidated 262k
tokens of downstream conversation history. Adding cache breakpoints cannot prevent this
loss because every token after the mutated offset changes its prefix hash. Only relocating
mutable state below the conversation history—into the uncached tail—eliminates the rewrite.
4.5 Cold-Start Costs Across Callers
In a representative week, cold starts accounted for 29% of all cache-write spend, led by
unattended scheduled jobs (which generated 90% of sub-agent first-call write spend).
Scheduled jobs recurred every ~11 minutes (934 of 935 intervals fell between 5 and 60

minutes)—missing the 5-minute TTL—and used per-run session IDs for replica affinity, so only
8 of 1,419 runs read a prior run's prefix.

Conversely, forcing spawned task sub-agents to inherit their parent thread's cached prefix
loses money: task sub-agents run a median of 20 calls and would carry the parent's
~253k-token history instead of their own ~22k-token prompt, increasing weekly write spend by
16% in replay.
## 5. System Interventions and Negative Results
5.1 Five Prefix-Stability Interventions
Guided by §4, we implemented five harness changes and evaluated each by trace replay
before deployment:

Intervention Mechanism Net Replay
Savings (%
of Weekly
Write Spend)
Trade-off
Fixed tools
declaration
Freeze the tool array mid-thread; declare
40 on-demand tools with
defer\_loading (93 tokens vs. 18,039
full declarations)
~11% One extra model turn when an
on-demand tool is first requested
24-hour
preference
freeze
Deliver mid-thread preference edits as
tail notes instead of mutating the system
block
~2.4% Edits appear at the end of the
prompt rather than in the system
header
24-hour
memory-diges
t freeze
Hold the summary table of contents
constant for 24 hours (eliminating all 10
mid-thread re-renders in the test week)
~1.3% Digest item counts can lag by up to
24 hours
Shared
scheduled-job
prefix
Steer recurring jobs via a shared
prefix-affinity hint and upgrade to the
1-hour TTL when seen within the hour
(raising warm starts from 8 to 1,043 of
1,419 runs)
~9% (net of 2x
write fee)
Runs that do not recur within 1 hour
pay the 2.0x write premium

Intervention Mechanism Net Replay
Savings (%
of Weekly
Write Spend)
Trade-off
Disable
keep-alive
pings
Turn off background idle pings (§5.2) Eliminates a
6.5x net loss
Idle pauses >5 minutes incur a cold
rewrite

Combined, the five interventions reduce weekly cache-write spend by ~23% in replay.
5.2 Negative Results: Keep-Alive Pings and Long Interactive TTLs
Replay evaluation also rejected two policies that appear beneficial on intuition alone:

- Keep-alive pings lose 6.5x what they save. A background pinger sent 1,901
keep-alive requests over 14 days to prevent 5-minute idle expiries, spending 6.5x more
on ping tokens than the rewrites it prevented. Because a keep-alive must fire at ~240
seconds on every pause that might exceed 300 seconds—and 970 of 1,107 long tool
waits finished between 240 and 300 seconds anyway—most pings are wasted. Even
an oracle with perfect foresight of pause durations would save only 5% of historical
spend.
- A 1-hour TTL on interactive threads increases write spend by 31%. While 15% of
weekly root-thread write spend came from users returning after 5–60 minutes,
upgrading interactive threads to the 1-hour TTL raises their write multiplier from 1.25x
to 2.0x on every turn inside fast tool loops. Across 134 replayed root threads, a 1-hour
TTL from turn 1 increases weekly write spend by 31%; switching to 1-hour after the first
expiry increases it by 20%; even per-thread hindsight optimal selection saves less than
1%. At 2.0x write cost vs. 1.25x, a written token must be re-read after a 5–60 minute
pause at least 0.65 times to break even; interactive threads average 0.20. Live probes
also confirmed that sending a 1h marker on a warm 5m entry reads the entry without
extending its TTL.

These negative results motivate a core Frame design rule: do not expose raw TTL sliders or
keep-alive toggles without replay evaluation.

## 6. Observability and Evaluation Surfaces
To make Frames actionable to users rather than hidden in harness code, we shipped two
monitoring views and designed a pre-deployment gate:

- The Cache Bill. Instead of leading with cache hit rate, the /frames Bill headlines
avoidable rewrite share alongside total read and write shares, grouped by Frame
identifier (&lt;name>@v&lt;version>-&lt;hash>) and caller category. On a 7-day production
slice (91.5% token hit rate), the Bill identified 37% of cache-write spend as avoidable
rewrites.
- The Thread X-Ray. Selecting any session displays its most recent 40 calls as stacked
read/write bars with reset markers and ranks the session's costliest resets. On the
session used to build the page, the X-Ray isolated a 308k-token cold start, a
276k-token tool-list mutation, a 262k-token system-block mutation (§4.4), and two
context compactions (205k and 188k tokens), while showing that the system-block
mutation accounted for only 0.3% of weekly write spend across the workspace and did
not warrant a dedicated fix.
- Policy Replay and Quality Gate (design). Editing a FRAME.md marks the new version
unevaluated. Shipping requires (1) a cost replay over recorded project sessions
confirming lower projected spend and (2) an automated quality replay using the
harness's LLM-as-a-judge rubric whenever prompt ordering or pinned content
changes.
## 7. Empirical Evaluation of Project Frames
Following the ablation methodology of Generative Agents and Voyager, we evaluate
FRAME.md on live model calls by holding the agent, model, user profile, 220-skill catalogue
(~59k-token base system prompt), and project constant, varying only whether the project
directory contains the FRAME.md shown in Listing 1 (§3.2).
7.1 Experimental Setup
We launched 12 new root threads in a single engineering project in the first author's own
workspace (containing no other user's data) over 10.4 minutes (roughly 1 minute apart),
alternating between Frame off (odd threads, no FRAME.md) and Frame on (even threads,
FRAME.md active). Each thread issued a single engineering question requiring no tool calls,
isolating the first-call cold/warm behavior of a new thread. Costs are evaluated at standard
provider ratios: 1x base input, 0.05x cache read (0.10x in the base-token-unit tables of
§7.3–§7.4; at 0.10x, the 6-thread first-call cost reduction below is 58% vs. 61% at 0.05x), and
1.25x 5-minute cache write.

7.2 Results
Finding 4: A project Frame converts new threads' opening calls from cache writes into
cache reads, raising first-call cache reads from 16.3% to 72.9% and reducing first-call
input cost by 61%.

Metric (6 New Threads per Arm) Frame Off Frame On
Uncached input tokens 2,420 3,910
Tokens read from cache 58,127 283,020
Tokens written to cache 295,691 101,390
Mean prompt tokens per thread 59,373 64,720
Share of prompt read from cache 16.3% 72.9%
Relative first-call input cost 1.00x 0.39x (−61%)

Table 1 breaks down each thread in launch order:

Thread Arm Cache Read (tokens) Cache Write (tokens) Relative Cost (vs. Thread
1)
1 Off 0 58,535 1.00x
2 On 0 63,860 1.09x
3 Off 0 58,889 1.01x
4 On 56,604 6,886 0.18x
5 Off 58,127 1,067 0.06x
6 On 56,604 7,744 0.18x

Thread Arm Cache Read (tokens) Cache Write (tokens) Relative Cost (vs. Thread
1)
7 Off 0 59,441 1.02x
8 On 56,604 7,246 0.17x
9 Off 0 58,881 1.01x
10 On 56,604 7,240 0.17x
11 Off 0 58,878 1.01x
12 On 56,604 8,414 0.19x

Three behaviors stand out:

## 1. Write once, read five times: Thread 2 writes the 56,604-token compiled Frame
(agent-harness-eng@v1-aacd33e5a458) plus its thread-specific tail. Threads 4, 6,
8, 10, and 12 each read all 56,604 Frame tokens from cache and write only 6,886–8,414
thread-local tokens.
## 2. Unframed sharing is routing luck: Five of six unframed threads write their entire
~59k-token prefix from scratch because each uses its own session ID for replica
affinity. Thread 5 hits Thread 3's cache only because random load balancing landed on
the same replica—mirroring the 8-in-136 baseline warm-start rate (§4.5).
## 3. Break-even on the second thread: Pinning 3 project files enlarges the framed
prompt by ~5.3k tokens (+9% cold write cost on Thread 2), but each subsequent warm
thread costs ~82% less than a cold unframed thread, recovering the cold-start
premium tenfold on the very first reuse.
7.3 Lifetime Evaluation: When lifetime: auto Pays
To test arrivals spaced beyond the 5-minute TTL, we ran 10 new multi-call root threads (each
reading a repository file and counting its lines across 2–4 model calls) spaced 7.1–15.0
minutes apart across three arms: No Frame, Frame (5m), and Frame (auto). Because every
inter-thread gap exceeded 5 minutes, all 5-minute cache entries expired between threads.
Costs are expressed in base-input-token equivalents (1x base input, 0.10x cache read, 1.25x
5-minute write, 2.0x 1-hour write):

Mean per Thread No Frame (n=3) Frame, 5m (n=3) Frame, auto (n=4)
First-call tokens read from cache 0 0 28,302
First-call tokens written (of which 1h) 59,975 (0) 64,831 (0) 36,536 (14,151)
First-call share of prompt read from cache 0.0% 0.0% 43.0%
First-call cost (base-token units) 75,615 82,239 60,083 (−27% vs. 5m)
Whole-turn cost (base-token units) 96,245 105,795 80,962 (−23% vs. 5m)

In the auto arm, Thread 1 starts cold and writes a 5-minute entry (81,442 units). Thread 2
arrives 12.6 minutes later; seeing a prior call within the hour, auto promotes the 56,604-token
Frame to the 1-hour cache at the 2.0x write rate (124,676 units, +25% cumulative vs. 5m).
Threads 3 and 4 (arriving 7.4 and 15.0 minutes later) each read all 56,604 Frame tokens from
the 1-hour cache (17,115 and 17,099 units), bringing cumulative first-call cost 10% below 5m on
Thread 3 and 27% below 5m on Thread 4. Conversely, when threads arrive more than 5
minutes apart, a fixed 5m Frame costs 8.8% more than no Frame at all because its pinned files
enlarge every cold write without ever being shared. Two implementation details govern this
path: (1) the "served within the past hour" tracker is process-local, so restarting the harness
resets auto warmth back to a 5-minute cold cycle; and (2) subsequent calls inside Thread 1
also emit the 1-hour marker once the tracker records call 1, which reads Thread 1's warm
5-minute entry without extending its TTL (§5.2).
7.4 Pinned Files: Eliminating Opening Read Turns
To measure whether pinning frequently read files offsets their token overhead, we ran 12 new
threads (alternating 45 seconds apart so both arms stayed warm) comparing a 5m Frame
without pins (51,642 Frame tokens) against the same Frame with 3 pinned files (56,604
Frame tokens; +4,962 tokens). Each thread asked a question answered by one of the three
files and instructed the agent to read the file from disk only if the answer was not already in
context:

Mean per Warm Thread (5 Threads per Arm) Frame Without Pins Frame With 3 Pins
Model calls per turn 2.0 1.0

Mean per Warm Thread (5 Threads per Arm) Frame Without Pins Frame With 3 Pins
Threads issuing a file-read tool call 5 of 5 0 of 5
Frame tokens read on call 1 51,642 56,604
Whole-turn cost (base-token units) 28,185 16,936 (−40%)
Turn wall-clock latency 17.8 s 12.6 s (−29%)

When a thread needs a pinned file, having it resident in the Frame eliminates the tool call and
the second model turn altogether, cutting whole-turn cost by 40% and latency by 29% with
identical answer content. Because 4,962 pinned tokens cost ~496 base-token units per warm
call versus ~11,300 units for an extra file-read turn, a pinned file breaks even whenever
threads read it at least once every ~23 warm calls.
## 8. Frame Scopes Beyond the Project
A project is only one way to group calls that share a prefix. To determine where broader Frame
selectors would pay off, we categorized all 3,521 session-opening calls from November 9–23,
2026 by caller type:

Caller Category Opening Calls Share of Prompt
Read from Cache
Share of All Opening-Call
Writes
Scheduled-job runs 2,763 4.1% 74.3%
Interactive root threads 247 0.0% 12.1%
Role sub-agents (critic, fixer,
scout, etc.)
429 9.1% 8.3%
Ad-hoc sub-agents 66 0.6% 3.7%
Forked threads 16 15.4% 1.5%

Every caller category starts predominantly cold. While only the project scope is implemented
today (§7), the distribution above motivates six additional scopes:

## 1. Job Frame (scope: job:&lt;id>): Pins a recurring job's instruction, recurring input
files, and toolset ahead of per-run state. Across 2,724 same-job intervals, 0 recurred
within 5 minutes but 2,273 (83%) recurred within 1 hour (median 30 minutes)—the
exact regime where lifetime: auto upgrades to the 1-hour cache. Because 5 jobs
generate 78% of all scheduled runs, five FRAME.md files cover most of the volume.
## 2. Fleet Frame with Schedule Alignment (scope: fleet): Across all 39 scheduled
jobs, 726 of 2,762 consecutive runs already land within 5 minutes of another job.
Placing shared base instructions, rules, and tools in an outer Fleet Frame—and
allowing the scheduler to nudge jobs within their jitter tolerance into shared 5-minute
windows—lets disparate jobs read one shared 5-minute entry without paying the 2.0x
1-hour write fee. Whereas keep-alive pings failed by paying to hold the cache until a
caller arrived (§5.2), schedule alignment moves the caller to when the cache is warm.
## 3. Role Frame (scope: role:&lt;name>): Sub-agent specialists (critic, fixer, scout)
use a fixed charter and tool scope regardless of which parent thread spawned them.
Currently, sharing stops at the parent: 385 of 429 role starts read &lt;50% from cache,
yet 97 of those 385 launched within an hour of another parent running the identical
role, charter version, and model. Deriving replica affinity from (role,
charter\_hash, model) under lifetime: auto converts those cross-parent
starts into cache reads.
4. Fork Frame (scope: fork): A forked thread inherits its parent's conversation history
up to the branch point (median opening prompt: 99k tokens). Eight of 16 forks
launched within 66 seconds of the parent's last call while the parent's cache was
warm; 3 read 62k–100k tokens, proving prefix compatibility, while 5 missed and
rewrote 82k–98k tokens due to session-scoped replica affinity. A Fork Frame steers the
fork's opening call using the parent's affinity hint before switching to its own hint as
the histories diverge.
## 5. Briefing Frame (scope: briefing): When a coordinator fans out multiple
sub-agents over the same large artifact (a diff, log, or design doc), inlining the artifact
inside each worker's custom instruction breaks prefix sharing across siblings. A
Briefing Frame places shared task artifacts before the per-worker instruction for the
duration of the fan-out.
## 6. Purpose Frame (scope: purpose:&lt;tag>): Threads dedicated to a recurring
workflow outside a single project—such as code review, incident triage, or evaluation
judging—can select a Frame by workflow tag, pinning the rubric or runbook once
across a batch of evaluations.

Composition and Precedence. Frames stack at most two levels deep (an outer Fleet or Team
base Frame plus an inner Job, Role, or Project Frame) so they consume at most 2 of the
provider's 4 cache breakpoints, leaving 2 breakpoints for conversation history. When multiple
scopes match a call, the most specific wins: fork > role / job > purpose > project.
## 9. Limitations
- Single-workspace observational study: The production trace comes from one
power user's workspace with heavy scheduled-job and sub-agent traffic. While the
diagnostic taxonomy and Frame mechanics generalize, exact write-spend shares will
vary with workload mix.
- Controlled live evaluation scale: The three live experiments (§7) total 34 threads on
a single project and model; longitudinal evaluation across diverse tasks and automated
judge scoring on open-ended multi-step edits remain future work.
- Replay vs. live intervention savings: The 23% weekly savings in §5.1 are trace-replay
estimates; longitudinal live verification across a full release cycle remains future work.
- Provider and rate-ratio assumptions: Cost shares assume a single model's relative
rate ratios (1x / 0.05–0.10x / 1.25x / 2.0x) because historical rows did not log the model
per call, and our empirical study targets an explicit prefix-breakpoint API rather than a
storage-billed CachedContent or self-hosted vLLM prefix caches.
- Cross-user privacy side channels: Sharing a Team Frame across multiple users
introduces a cache-timing side channel (a fast cache hit can reveal whether guessed
text sits in a colleague's prefix) and requires access-control verification before
deployment.
## 10. Related Work
- Agent Memory: Generative Agents (Park et al., 2023) introduced reflective memory
streams; MemGPT (Packer et al., 2023) introduced OS-inspired virtual context paging;
CoALA (Sumers et al., 2023) formalized episodic, semantic, and procedural memory.
Frames extend the OS hierarchy one layer lower, from RAM paging to CPU cache
residency.
- Agent Skills and Tools: Toolformer (Schick et al., 2023) trained models to invoke APIs;
Voyager (Wang et al., 2023) built an ever-growing skill library; Anthropic's Agent Skills
(2025) standardized skills as progressively disclosed SKILL.md files, inspiring
FRAME.md.
- Prompt and KV Caching: Serving systems such as vLLM automatic prefix caching
(Kwon et al., 2023) and LMCache optimize engine-level KV reuse, while provider APIs
expose billing primitives. Frames operate one layer above the serving engine: they
govern how the agent orders, freezes, routes, and evaluates its prompt bytes so
engine-level caches actually hit.

## 11. Conclusion
Memory and Skills govern what an agent's prompt says; Frames govern what it costs to keep
saying it. In a production agent with an 89.9% cache hit rate, cache writes still consumed
54–68% of input spend, and 59% of that write spend came from warm prefixes the agent
itself invalidated or failed to route to. Treating the prompt prefix as a named, versioned,
replay-evaluated object yielded five harness fixes worth 23% of weekly write spend, ruled out
two money-losing heuristics, and—when compiled from a declarative FRAME.md file—raised
first-call cache reads on new project threads from 16.3% to 72.9%, cutting opening-call input
cost by 61%.
Acknowledgements
We thank Cody Kwok for his feedback on drafts of this paper.
