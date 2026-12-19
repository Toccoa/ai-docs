# 原文存档｜ODFuse: Observation-Dependency-Guided Step Fusion for Efficient Tool-Use Agents

> 来源：arXiv 2612.28010（Seoul National University）　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.28010
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

### Abstract

A multi-step tool-use LLM agent must end a step before any operation with an observation dependency: it cannot determine how it uses an intermediate result until it observes that result.
Existing agents such as vanilla CodeAct satisfy this dependency only implicitly: they stop after every short block of code and pay for a new round of model reasoning at every stop.
Fusing regardless removes those stops, but the agent then acts on evidence it has not seen.
We introduce ODFuse, a prompt-only extension of CodeAct agents that constructs each execution step according to observation dependency: it fuses observation-resolved operations and defers unresolved ones until their required evidence has been observed.
On two popular tool-use benchmarks (AppWorld and MCP-Universe) with four backbones, ODFuse takes 27–78% fewer steps than vanilla CodeAct, which cuts per-task cost by up to 50% in most settings at a limited loss of accuracy.
It also commits 86% fewer over-fusions on average than an agent that fuses regardless, on the benchmark where that agent errs most.

## 1 Introduction

Multi-step tool-use agents (Schick et al., 2023; Li et al., 2023; Qin et al., 2024; Zhou et al., 2024) operate in everyday applications (scheduling, emails, payments) under partial observability: the agent sees application state only through what its own calls return.
It alternates between acting and observing (Yao et al., 2023), and where each step ends is its own choice.
A step can run several operations, each a tool call or a computation on a call’s result, such as parsing or filtering.
An operation carries an observation dependency when the agent must observe an intermediate result before it can determine how the operation uses that result.
Operations without this dependency may join the current step; the others must wait.
Asked to update RSVPs as per their latest replies for a reunion party, the agent can fetch the replies but cannot write the update in the same step.
Only after the model has read a reply such as Tracy’s ‘Okay, my plans got canceled, I’ll be at the reunion!’ can the next step mark her as coming (Figure 1c).

Figure 1: Representative examples of observation dependency on AppWorld’s tools: a step
that fuses across the dependency (left; AggFuse, Section 2)
and ODFuse’s steps, which stop at it and observe (right). Pink marks
code the fused step wrote without observing, grey strikethrough marks the
observing step it skipped, and blue marks what ODFuse observed. Where each
step stops and what it observes come from the runs; the code is shortened, and the
code after each stop in (b) and (c), like the error in (b), is illustrative.

Existing agents satisfy this dependency only implicitly, at the price of more steps and higher cost.
They keep each step to a small chunk of operations, and so stop far more often than the dependency requires.
Each stop costs a new round of reasoning tokens.
When the next operation does not need to observe the previous result, those tokens are wasted.
Fusing regardless removes the stops the dependency requires: the agent then acts on evidence it has not seen, and a wrong guess either raises an error or silently leaves the task in the wrong state.
Section 2 measures both costs.

We introduce ODFuse, a step-construction rule for CodeAct agents (Wang et al., 2024) that fuses as many operations into one step as observation dependency allows, and so cuts per-task cost sharply while keeping accuracy close to vanilla CodeAct’s; it is given to the model as a prompt instruction and needs no additional component.
To realize this rule, we develop eager-ready fusion: each step takes every operation that is ready, meaning the observations it needs are already in hand, including the lookups that deferred operations wait on, so the evidence those operations need is observed by the next step.

We evaluate ODFuse on two tool-use agent benchmarks (AppWorld and MCP-Universe) with four reasoning-augmented LLM backbones (Gemini-2.5-Pro, GPT-5, Gemma-4-31B, and Qwen3.6-27B).
Compared with vanilla CodeAct, ODFuse takes 27–78% fewer steps, which cuts per-task cost by up to 50% in most settings at a limited loss of accuracy.
It also commits 86% fewer over-fusions on average than an agent instructed to fuse as far as it can, on the benchmark where that agent errs most.
A fusion detector, run on the emitted code, confirms that the criterion is what governs where its steps end.

## 2 Related Work

Fusing operations by data dependency.
Prior work fuses several tool operations into one step by data dependency: a later operation consumes a value an earlier one returns, and a runtime variable can carry it without a further model decision.
CodeAct exploits this within a block, since with executable code as the action space a value one call returns reaches the next as a variable (Wang et al., 2024); later work treats code as a concise, verifiable medium for tool invocation (Lu et al., 2025).
Planners make the same dependency explicit across a task.
Graph planners run each round’s independent calls in parallel and write a dependent call only after observing its inputs (Zhu et al., 2025; Wu et al., 2025b).
Compiler-style planners batch calls before execution (Kim et al., 2024; Singh et al., 2024), and ReWOO and Chain-of-Abstraction fix the plan or the reasoning chain first and substitute observations into it afterward (Xu et al., 2023; Gao et al., 2025).
LLMCompiler also replans, ending a plan once its planner can plan no further without executing it.
These methods account for observation dependency implicitly by waiting for results when a round or plan ends.
ODFuse makes it the explicit criterion for where a step ends: it adds a dependent operation to the step once the history fixes how the operation uses the result, and stops before one that must first observe it (Section 3 shows this criterion governs both cost and correctness).

Complementary efficiency levers.
Gating methods weigh the model’s own knowledge against external calls to decide when invocation is warranted (Qian et al., 2025; Xu et al., 2025a), work on tool retrieval and representation examines which tool is selected or exposed (Su et al., 2025; Xu et al., 2024; Shi et al., 2025), and further methods train for tool-use generalization or personalization (He et al., 2025; Xu et al., 2025b) or refine agent prompts and tool descriptions (Wu et al., 2025a; Yuan et al., 2025).
A further family shrinks what each call consumes or produces: compressing input prompts (Jiang et al., 2023; Jiang et al., 2024), pruning or compressing agent history (Xiao et al., 2025; Kang et al., 2025), or shortening per-call reasoning (Han et al., 2025; Qiao et al., 2025; Xu et al., 2025c).
They decide whether a call is made, which tool it uses, or how many tokens it consumes and produces; ODFuse decides how many observation-resolved operations run inside one step, and is complementary to all of them.

## 3 Observation Dependency Governs Both Cost and Correctness

An operation has an observation dependency on an earlier one when how it uses the earlier result cannot be determined from the current instruction and the execution history, so the model must read the result before it can decide what to write (Figure 2, right).
Figure 1 gives representative examples, in which the model must first observe which call exists, how a free-form result is laid out, or what a message means.
Every other dependency can be resolved without an observation: either the later operation needs only the state the earlier one leaves behind, such as logging in before using an app or creating a folder before a file inside it, or code written in advance decides how the later operation uses the earlier result (reading a field the response schema names, selecting by a criterion the task states, parsing a known format, or branching on a condition the task gives).
Either way, statement order carries the state and runtime variables carry the results, so both operations can share one step (left).

Figure 2: The two forms of a dependency. Left: no observation is needed; the
input is a field of the result, so both operations share one step.
Right: observation dependency; whether to invite depends on
what the reply says.

When an agent fuses two operations that an observation dependency separates, it writes the later one without the observation it needs, which can lead to incorrect behavior. We call this an over-fusion.
In Figure 1, the fused steps in the left column presume which call exists, how a free-form result is laid out, or what a message means; the right column shows the same operations written after the observation.
To see what over-fusion costs, we run an aggressive-fusion probe (AggFuse): the same vanilla CodeAct agent simply instructed to pack as many operations as possible into each step.
We count its over-fusions with a fusion detector that extracts candidate over-fusions from the emitted code.
Static analysis settles the candidates its rules cover, and an LLM judge settles the rest (Appendix B).
AggFuse over-fuses often and is also less accurate (Table 1): across the six task sets it commits up to 10.7 over-fusions per task and loses between 3.2 and 60.2 percentage points (pp) of accuracy.

| | Under-fusion | Over-fusion | Score | Cost (m$) |

| Task set | CA | AF | CA | AF | CA | AF | CA | AF |

| AW normal | 8.23 | 0.64 | 0.04 | 5.78 | 79.8 | 19.6 | 103.5 | 121.8 |

| AW challenge | 11.38 | 0.99 | 0.16 | 10.67 | 52.0 | 10.8 | 126.0 | 169.0 |

| Financial | 0.53 | 0.07 | 0.00 | 0.80 | 72.7 | 55.2 | 58.0 | 72.1 |

| Location | 5.83 | 0.49 | 0.03 | 1.74 | 81.7 | 75.7 | 97.9 | 74.9 |

| Repository | 9.18 | 0.32 | 0.00 | 1.14 | 65.1 | 61.9 | 123.4 | 87.6 |

| 3D Design | 6.89 | 0.16 | 0.00 | 1.53 | 68.4 | 55.3 | 74.6 | 76.8 |

Table 1: Under-fusions and over-fusions per task, beside the score and cost of the same runs, for vanilla CodeAct (CA) and AggFuse (AF) under Gemini-2.5-Pro on two AppWorld (AW) splits and four MCP-Universe domains (Section 5.1, which also defines Score and Cost; m$ is milli-USD per task).

Figure 3: Reasoning repeated at under-fusions. In steps 8–10, Vanilla CodeAct
(left) fetches one list per step, and each step restates the goal and
the plan (steps 9 and 10 also re-summarize earlier results); ODFuse
(right) fetches all four lists in one step and restates the goal and the plan
once.

The naive way to avoid over-fusion, stopping after each short group of operations as vanilla CodeAct does, leads to high cost.
Each stop costs a fresh round of hidden deliberation that restates the goal and the plan and re-summarizes earlier results (Section 5; Figure 3).
When the next step uses nothing from the observation a stop paid for, we call that stop an under-fusion.
We count them at the stops between two tool-calling steps and, on AppWorld, at the stops next to a documentation lookup, leaving out stops after a failed step; a stop is under-fused when nothing the next step does with the previous step’s output needs that output to have been observed (Appendix B).
By this count, most such stops in a vanilla CodeAct trajectory are under-fused on both benchmarks (Table 1; Appendix B).

## 4 ODFuse

ODFuse is a CodeAct agent that instructs the model to fuse operations into one step as far as observation dependency allows, so that a task takes fewer steps while the agent still acts on evidence it has observed.
It realizes this by eager-ready fusion: every ready operation, meaning the observations it needs are in hand, enters the current block, including the lookup each deferred operation is waiting on whenever that lookup is itself ready.
The right column of Figure 1 shows where ODFuse’s steps end on real AppWorld tasks.

Eager-ready fusion judges readiness only for the operations the agent is about to write, to strike a balance between the per-step overhead and the planning overhead (Figure 4).
The per-step overhead is the history the model re-reads and the goal and plan it restates at every step, so it grows as steps get smaller.
The planning overhead is the reasoning spent deciding which operations may join a step, and it grows steeply as the agent plans the rest of the task to find every operation the observation-dependency rule allows.
Planning that far ahead of what the agent has observed is a form of overthinking (Cuadron et al., 2025), where a model favors extended internal reasoning over interacting with its environment.
An agent asked to plan that far also writes operations before the results they need (Appendix A.5).

Figure 4: Why ODFuse stops at eager-ready fusion (schematic: the areas illustrate the trade-off and are not measured). The per-step overhead (grey) is paid again at every step, so it grows as steps get smaller. The planning overhead (orange), stacked on top, grows steeply as fusion approaches everything the observation-dependency rule allows. Their sum (black) is lowest near eager-ready fusion. Fusing past the rule, as AggFuse does, writes operations before the results they need (red).

Figure 5: ODFuse’s instruction, condensed to the parts that construct a step: which operations enter the block, including a fetch for each deferred one (Phase 1), and which results it prints for the next step (Phase 2). The full prompt is in our released code.22
2

https://anonymous.4open.science/r/odfuse-anon-B865/

Figure 6: Step construction in vanilla CodeAct and ODFuse on four schematic candidate operations; time runs downward. ODFuse selects the operations to run and the results to print according to the two phases of Figure 2.

The instruction builds each step’s code block in two phases (Figure 2); Figure 6 shows how the two phases handle four schematic operations, with vanilla CodeAct alongside.
The first phase decides what enters the block: every operation whose observation dependency is already satisfied and, for each operation it defers, a fetch of the observation that operation is missing, provided the fetch can itself be written from observations already in hand.
Here it admits A and B, defers C and D, and adds a lookup of X, because D needs X and the lookup itself needs nothing unobserved; C needs only A’s result, which A’s run provides.
Without that lookup, D would reach the next step with its dependency still unmet, and the agent would have to defer it again or over-fuse it.
The second phase decides what the block prints: what the next step must read, here A’s result and X, while a value used only as an argument passes on as a variable.
Step t{+}1 then runs C and D together, and the four operations take two steps.
Vanilla CodeAct runs A alone at step t and B at step t{+}1, so C and D still need steps of their own.

We implement the procedure as a prompt instruction inside a standard CodeAct loop (Wang et al., 2024): the model writes a single block, a stateful runtime executes it against the available apps, and whatever the block prints becomes its observation and is appended to the history for the next pass.
ODFuse needs no additional model call, verifier, or planning module, so it applies unchanged to any CodeAct agent.

## 5 Evaluation

### 5.1 Experimental Setup

Benchmarks.
We evaluate ODFuse on AppWorld (Trivedi et al., 2024) (test_normal, 168 tasks; test_challenge, 417 tasks) and MCP-Universe (Luo et al., 2025) (Financial Analysis, 40; Location Navigation, 35; Repository Management, 28; 3D Design, 19).
In MCP-Universe, we restrict to domains where vanilla CodeAct on Gemini-2.5-Pro scores above 50%, excluding Web Search (24%) and Browser Automation (30%); below that, the baseline completes too few tasks for a cost–accuracy trade-off to be read off the domain at all.
For MCP-Universe, we complete the tool descriptions with the output schemas that the released wrappers omit, identically for all methods (Appendix C.1).
We refer to each AppWorld split and each MCP-Universe domain as a task set, and to a (backbone, task set) pair as a configuration.

Backbone models.
We use four reasoning-augmented backbones from three developers, spanning both access
regimes: the proprietary Gemini-2.5-Pro (Google DeepMind, 2025) and
GPT-5 (OpenAI, 2025), and the open-weight
Gemma-4-31B (Google DeepMind, 2026) and Qwen3.6-27B (Qwen Team, 2026), both served locally.
Decoding is fixed per backbone and identical across the compared
methods; Appendix C.2 gives the setting
for every backbone.

Compared methods.
We compare three prompt-only variants that bracket the fusion axis, all sharing the same backbone, decoding settings, and tool interfaces to isolate the effect of the fusion scaffolding.
Vanilla CodeAct (Wang et al., 2024), the most accurate on average of the training-free baselines in Table 3, is the CodeAct loop under the benchmark’s released prompt.
Its step policy is the instruction write small chunks of code and only one chunk of code in every step, which restates the original CodeAct prompt’s attempt fewer things at a time; AggFuse and ODFuse modify this system prompt.
AggFuse is a vanilla CodeAct variant whose prompt instructs the agent to look as far ahead as possible and fuse as many operations as it can into a single step (prompt in our released code).
ODFuse (ours) applies selective fusion under the explicit observation-dependency check of Section 4.
Table 3 further compares against six training-free efficiency methods from prior work, on Gemma-4-31B.

Evaluation metrics.
For AppWorld, we use Task Goal Completion (TGC) (Trivedi et al., 2024): binary pass/fail based on state-based unit tests.
For MCP-Universe, we use Average Evaluator Score (AE) (Luo et al., 2025): fraction of evaluators passed per task (partial credit).
Cost is per-task spend, computed from token-type accounting under an ideal prompt cache that bills every repeated prefix at the cached-input rate (Table 7); since whether a provider serves a prefix from cache depends on server load and provider policy, we assume the theoretically attainable 100% prefix hit rate.
Appendix A.1 re-runs the same runs at the providers’ actual charges and with the cache disabled; the trend is unchanged, with ODFuse’s savings equal to or larger in most settings.

| | Vanilla CodeAct | AggFuse | ODFuse |

| | AppWorld | MCP-U | AppWorld | MCP-U | AppWorld | MCP-U |

| Backbone | TGC | m$ | AE | m$ | TGC | m$ | AE | m$ | TGC | m$ | AE | m$ |

| Gemini-2.5-Pro | 65.9 | 114.7 | 72.0 | 88.5 | 15.2 | 145.4 | 62.0 | 77.9 | 64.7 | 93.8 | 70.6 | 79.7 |

| GPT-5 | 75.5 | 240.7 | 69.0 | 115.1 | 13.5 | 413.5 | 71.2 | 65.3 | 76.4 | 129.4 | 72.8 | 89.0 |

| Gemma-4-31B | 73.1 | 11.3 | 74.6 | 8.9 | 37.9 | 7.6 | 66.7 | 2.8 | 76.7 | 9.8 | 75.5 | 5.8 |

| Qwen3.6-27B | 61.8 | 52.9 | 70.4 | 41.3 | 24.8 | 72.7 | 61.4 | 29.7 | 79.9 | 42.8 | 70.4 | 37.0 |

Table 2: Task Goal Completion (TGC, %) on AppWorld (mean of test_normal/test_challenge) and Average Evaluator Score (AE, %) on MCP-Universe (MCP-U; macro-averaged over its four domains), with per-task cost (m$) in milli-USD under ideal prompt-cache pricing.
Appendix A gives the values for each of the 24 configurations.

### 5.2 Does ODFuse Reduce Steps and Cost?

| | AW normal | AW challenge | Financial | Location | Repository | 3D Design |

| Method | TGC | m$ | TGC | m$ | AE | m$ | AE | m$ | AE | m$ | AE | m$ |

| Vanilla CodeAct | 83.3 | 8.91 | 62.8 | 13.70 | 79.9 | 4.02 | 87.4 | 6.46 | 67.8 | 19.86 | 63.2 | 5.42 |

| ODFuse (ours) | 84.5 | 8.18 | 68.8 | 11.39 | 79.9 | 2.89 | 85.3 | 6.10 | 63.2 | 10.02 | 73.7 | 4.25 |

| AggFuse (ablation) | 47.0 | 5.69 | 28.8 | 9.47 | 72.7 | 1.37 | 83.5 | 1.64 | 50.0 | 5.39 | 60.5 | 2.97 |

| One-line rule (ablation) | 76.2 | 6.62 | 57.3 | 9.63 | 70.8 | 2.66 | 87.1 | 5.70 | 64.7 | 9.16 | 68.4 | 2.55 |

| ReAct | 67.9 | 21.04 | 48.0 | 20.80 | 61.7 | 5.95 | 86.3 | 11.33 | 54.9 | 39.24 | 65.8 | 5.96 |

| ReWOO | 19.0 | 7.02 | 12.5 | 7.56 | 48.3 | 4.59 | 70.3 | 6.49 | 50.5 | 7.69 | 50.0 | 2.87 |

| LLMCompiler | 68.5 | 18.73 | 54.0 | 18.72 | 70.0 | 13.45 | 82.9 | 20.71 | 51.0 | 34.91 | 68.4 | 3.78 |

| TALE-EP | 79.2 | 9.29 | 54.4 | 13.01 | 55.7 | 5.63 | 78.9 | 20.79 | 55.3 | 35.71 | 68.4 | 3.84 |

| Chain-of-Draft | 82.7 | 11.22 | 57.6 | 15.17 | 59.2 | 4.06 | 86.1 | 14.92 | 53.7 | 34.94 | 63.2 | 3.40 |

| ACON | 81.5 | 12.25 | 56.1 | 15.57 | 51.7 | 8.79 | 84.5 | 10.59 | 58.1 | 32.58 | 60.5 | 6.56 |

Table 3: Efficiency baselines on Gemma-4-31B; metrics, pricing, and task sets as in Table 2. AW = AppWorld. Methods: vanilla CodeAct (Wang et al., 2024), ReAct (Yao et al., 2023), ReWOO (Xu et al., 2023), LLMCompiler (Kim et al., 2024), TALE-EP (Han et al., 2025), Chain-of-Draft (Xu et al., 2025c), ACON (Kang et al., 2025). The One-line rule (ablation) is vanilla CodeAct with its step policy replaced by a one-sentence statement of the criterion (Section 5.7).

ODFuse takes fewer steps than vanilla CodeAct in every one of the 24 configurations, by 27–78%, and costs less per task in 22 of them, by up to 50% (Table 6); averaged over each benchmark’s task sets, it is cheaper for every backbone on both benchmarks (Table 2).
The two configurations where cost rises are both Qwen3.6-27B: on Financial Analysis (+5.7%) the higher cost buys +4.9 pp accuracy, while on 3D Design (+27.5%) accuracy is unchanged.
No prior efficiency method matches the saving: under one protocol on Gemma-4-31B, ODFuse is cheaper than every prior method in Table 3 except ReWOO on five of the six task sets, and on the sixth, 3D Design, the three further methods that undercut it give up 5.3 to 10.5 AE for the saving.
ReWOO is cheaper only because it rarely finishes a task: it fixes its plan before observing a result, scores 19.0 and 12.5 TGC on the two AppWorld splits, and trails vanilla CodeAct by 13 to 32 AE on MCP-Universe (Appendix A.3).

The steps ODFuse saves differ by benchmark, but on both, many of them are fetches of what later calls need (Appendix A.4).
On AppWorld they make up 73–81% of the savings: documentation reads 32–47%, and logging in and lookups, which obtain the access token and the records that later calls use, another 30–42%.
A call has an observation dependency on its API’s documentation, but the read itself needs only the list of APIs, so ODFuse reads the documentation of several calls in one step, where vanilla CodeAct spends a step on each.
On MCP-Universe, which has neither documentation reads nor logins, lookups make up 28–46% of the saving and writes most of the rest, with lookups dominating on Location Navigation and writes on 3D Design.
In each of the 24 configurations, ODFuse logs in, looks up, and writes through about as many distinct APIs as vanilla CodeAct, so the saving comes from fitting the same calls into fewer steps.

### 5.3 Does It Preserve Task Performance?

Accuracy drops no more than 5 pp below vanilla CodeAct in every configuration, and improves in 12 of the 24, by up to +24.2 pp (Qwen3.6-27B on AppWorld test_challenge; Table 6).
Nine repeated runs on Gemma-4-31B confirm this: accuracy falls significantly on only one of the six task sets, by 1.29 pp (Section 5.5).
Fusing without the dependency check does not preserve accuracy: across the four backbones, AggFuse’s AppWorld TGC collapses to 13.5–37.9 against ODFuse’s 64.7–79.9, and on MCP-Universe its AE is 1.6–9.0 pp lower (Table 2).
We attribute much of this difference to where the steps end (Appendix B.2).
The fusion detector of Section 2 (Appendix B) shows that ODFuse, on Gemini-2.5-Pro and test_normal, stops needlessly far less often than vanilla CodeAct (2.06 against 8.23 under-fusions per task) and fuses too early more often but still rarely (0.26 against 0.04 over-fusions).
Against AggFuse, which fuses without checking, it commits 86% fewer over-fusions on AppWorld, averaged over the four backbones (Appendix B.2).
ODFuse is also more accurate than each of the six efficiency methods in Table 3 on five of the six task sets. On Location Navigation, ReAct (86.3) and Chain-of-Draft (86.1) score up to one point higher than ODFuse (85.3), but at 1.9\times and 2.4\times its cost (11.33 and 14.92 against 6.10 m$).
More task-specific analysis is in Appendix A.2.

### 5.4 Are the Savings Explained by Fewer Reasoning Rounds?

Most of the savings come from generating fewer rounds of hidden reasoning.
On the proprietary backbones, averaged over the six task sets, hidden reasoning is 5–17% of vanilla CodeAct’s token volume but 52–76% of its bill (Figure 8), and the model reasons once per step, so every step removed is one round of reasoning not generated.
Across the twelve configurations of Figure 8, ODFuse cuts 32–78% of the steps; reasoning tokens fall on ten of them, by as much as 55%, and within each backbone, apart from 3D Design and the two configurations where reasoning rises, the task sets where reasoning falls more are the ones where cost falls more.
The cost saving is smaller than the step saving in every configuration (Figure 7) because a fused step reasons over more of the task than any step it replaced.
The two configurations where reasoning rises instead, Gemini-2.5-Pro on Financial Analysis and Repository Management, are the two where reasoning takes the smallest share of the bill: input tokens are 38% and 49% of it, against at most 17% on GPT-5, and there the saving comes from the history that each removed step no longer feeds back to the model.

The efficiency baselines support the same explanation (Table 3).
Methods that shorten what the model writes per step (TALE-EP, Chain-of-Draft) or compress the history it re-reads (ACON) do not target the number of steps, so the model still reasons once per step: they take 13.5–19.4 steps on AppWorld test_normal, close to or above the 13.9 of vanilla CodeAct and far from the 5.8 of ODFuse, and none of the three is cheaper than ODFuse outside 3D Design.
ReWOO removes the stops by planning every call before execution, but its plan is a fixed list of calls with no loop, so it fails on AppWorld tasks whose number of calls depends on what earlier calls return, such as paging through a listing until it runs out (Appendix A.3).
LLMCompiler instead replans: its planner ends a plan once it can plan no further without executing it, which respects observation dependency only implicitly, since nothing tells the planner which calls must wait for a result, the question ODFuse answers for each operation; each plan also costs a planning call and a joining call.
It takes 16.4 steps on AppWorld test_normal, more than vanilla CodeAct’s 13.9 and ODFuse’s 5.8, and costs more and scores lower than vanilla CodeAct on five of the six task sets, spending 3.4\times what ODFuse does on Location Navigation (20.7 against 6.1 m$).

### 5.5 Run-to-Run Variation

Repeated nine times, the single-run findings hold: on all six task sets
ODFuse takes 26–65% fewer steps, a reduction significant on every
one, and costs 7.6–42.0% less, while accuracy falls significantly on only
one, Location, by 1.29 pp (Table 4). We repeat the comparison on Gemma-4-31B,
changing only the sampling seed, nine runs per method on each AppWorld split and
each MCP-Universe domain, and report beside each difference \delta^{\star}, the tightest cap on
accuracy loss the nine runs support: with 95% confidence ODFuse loses
less than \delta^{\star}. test_challenge gains on both axes: +7.99 pp,
ahead in all nine seeds (p=0.004), for 15.3% less cost. The mean accuracy is lower on three domains: Location by 1.29 pp,
Repository by 1.46 pp, and Financial by 2.04 pp, with
\delta^{\star} of 2.1, 3.2, and 4.4 pp.

| Task set | runs | Vanilla CodeAct | ODFuse | \Delta (pp) | p | \delta^{\star} (pp) |

| AW normal | 9 | 82.8\pm 1.3 | 83.5\pm 1.2 | +0.73 | 0.703 | 0.8 |

| AW challenge | 9 | 61.2\pm 0.9 | 69.1\pm 0.5 | +7.99 | 0.004 | 0.0 |

| Financial | 9 | 78.8\pm 1.6 | 76.7\pm 3.6 | -2.04 | 0.207 | 4.4 |

| Location | 9 | 86.1\pm 0.7 | 84.8\pm 0.8 | -1.29 | 0.039 | 2.1 |

| Repository | 9 | 67.6\pm 1.0 | 66.1\pm 2.1 | -1.46 | 0.250 | 3.2 |

| 3D Design | 9 | 58.2\pm 3.4 | 61.4\pm 2.7 | +3.22 | 0.125 | 0.0 |

Table 4: Repeated runs on Gemma-4-31B. Accuracy (TGC on AppWorld (AW), AE on MCP-Universe) is the mean over runs with its 95% confidence interval; p is the p-value from a paired Wilcoxon signed-rank test over seed-matched runs; \delta^{\star} is the accuracy loss ruled out by a one-sided 95% bootstrap lower bound on the mean of the nine per-seed differences.

### 5.6 Robustness to Prompt Wording

Rewriting ODFuse’s instruction three ways keeps its step saving and most of
its cost saving, and costs at most 5.3 pp of accuracy in all but one of the eighteen
(task set, rewrite) configurations (Table 5). We wrote three variations of
ODFuse’s fusion instruction in Figure 2 and ran each on
Gemma-4-31B: OD1 keeps the same sentences with different words, OD2 phrases
the same rules as commands to the model, and OD3 rewrites the instruction from
scratch. All eighteen configurations stay 20 to 69% below
vanilla CodeAct in steps, and the cost saving holds in sixteen of the eighteen.
The accuracy gain is robust on AppWorld too, where five of the six configurations beat
vanilla CodeAct and the sixth is 0.6 pp below it, and on test_challenge the
three rewrites finish within three tasks of one another (293–296 of 417), above
both ODFuse’s 287 and vanilla CodeAct’s 262. On MCP-Universe, four of the
twelve configurations beat vanilla CodeAct and one ties it; the other seven fall no more
than 5.3 pp below it, except OD3 on Financial Analysis at 12.5 pp. On
Location Navigation, where the nine runs of Section 5.5 already place
ODFuse 1.29 pp below vanilla CodeAct, the three rewrites sit 1.5 to 1.8 pp
below it, close to the original wording’s 2.0 pp. On 3D Design they score
5.3 to 10.5 pp below OD, whose single run of 73.7 lies above its nine-run mean of
61.4 (Section 5.5).

| | Accuracy (%) | Steps | Cost (m$) |

| Task set | CA | OD | OD 1 | OD 2 | OD 3 | CA | OD | OD 1 | OD 2 | OD 3 | CA | OD | OD 1 | OD 2 | OD 3 |

| AW normal | 83.3 | 84.5 | 83.9 | 82.7 | 85.7 | 13.9 | 5.8 | 5.8 | 5.9 | 5.9 | 8.91 | 8.18 | 8.15 | 8.58 | 8.73 |

| AW challenge | 62.8 | 68.8 | 70.3 | 71.0 | 70.3 | 18.1 | 7.3 | 7.4 | 7.5 | 7.5 | 13.70 | 11.39 | 11.59 | 12.11 | 12.62 |

| Financial | 79.9 | 79.9 | 77.4 | 75.2 | 67.4 | 3.5 | 2.3 | 2.8 | 2.2 | 2.8 | 4.02 | 2.89 | 3.64 | 2.99 | 3.48 |

| Location | 87.4 | 85.3 | 85.6 | 85.9 | 85.7 | 5.6 | 4.1 | 4.4 | 3.8 | 4.3 | 6.46 | 6.10 | 6.31 | 5.98 | 7.13 |

| Repository | 67.8 | 63.2 | 69.4 | 62.5 | 69.3 | 10.9 | 4.0 | 3.8 | 4.8 | 3.6 | 19.86 | 10.02 | 10.37 | 14.18 | 10.18 |

| 3D Design | 63.2 | 73.7 | 68.4 | 68.4 | 63.2 | 9.7 | 2.9 | 3.0 | 3.8 | 3.0 | 5.42 | 4.25 | 4.49 | 5.53 | 4.66 |

Table 5: Rewrites of the fusion instruction, on Gemma-4-31B, one run per configuration, over the AppWorld (AW) splits and MCP-Universe domains of Section 5.1, abbreviated in the row labels by their first word. CA = vanilla CodeAct and OD = ODFuse under the wording used throughout the paper, both the runs of Table 3; OD1, OD2, OD3 = the three rewrites, in increasing order of departure from that wording. Metrics and pricing are as in Table 2; Steps is the mean model calls per task.

### 5.7 A One-Line Version of the Instruction

To see the effect of eager-ready fusion’s procedure, we give vanilla CodeAct only the criterion it follows, as a single instruction in place of its step policy: batch as many operations as possible into one code block; stop when deciding what to do next requires inspecting an intermediate result.
On AppWorld and Financial Analysis this One-line rule costs less than ODFuse on Gemma-4-31B but is less accurate: 76.2 and 57.3 against 84.5 and 68.8 TGC on the two AppWorld splits, and 70.8 against 79.9 AE, below even vanilla CodeAct (83.3, 62.8, and 79.9); on the other three domains the two are within 5.3 AE (Table 3).
The criterion alone keeps the saving, but without the procedure that carries it out, it loses the accuracy that vanilla CodeAct keeps.

## 6 Conclusion

Which operations a tool-use agent may commit together is decided by observation dependency: an operation is ready only once the model can determine how it uses the intermediate results it depends on.
ODFuse applies that criterion as a prompt-only step-construction rule, fusing what past observations already resolve and deferring the rest.
It takes fewer steps than vanilla CodeAct, which cuts per-task cost in most settings at a limited loss of accuracy, and commits fewer over-fusions than an agent that fuses regardless (Section 5).

## Ethics Statement

#### Benchmarks, licenses, and data.

We evaluate on AppWorld (Trivedi et al., 2024) and MCP-Universe (Luo et al., 2025), both released under the Apache License 2.0, and use them consistently with their intended research use; the code we release builds on both and is released under the same license.
All API calls were issued by the authors; no end-user data was collected or processed.

#### Potential risks.

Reducing inference cost for tool-use agents lowers the barrier to deploying autonomous agents that act on user accounts (e.g., email, calendars, payments).
ODFuse does not change the safety properties of the underlying model or scaffolding, and failure modes such as silent mis-execution after fusing past an unobserved result (Section 2) can cause side effects in stateful environments if deployed without appropriate guardrails such as dry-run previews, per-action confirmation for sensitive operations, and human-in-the-loop review for high-stakes tasks.

## Reproducibility Statement

All code, prompts, decoding settings, and analysis scripts used to produce the reported
results, including both parts of the fusion detector and its recorded verdicts, are in
our anonymized repository at https://anonymous.4open.science/r/odfuse-anon-B865/;
the de-anonymized link will be added to the camera-ready version.
Appendix C gives the model versions, decoding settings, and step
limits of every run, and every way our harness differs from the released benchmarks.

Two parts of MCP-Universe need care to reproduce. Location Navigation queries
live mapping and routing services, both through the agent’s tools and for the ground
truth of its elevation checks, so we score every method against the same recorded tool
responses. Each domain also reaches its service through a separate tool server that the
harness launches by name, without a version; our release pins a version for every such
server, though the runs reported here predate that pinning.

## AI Use Statement

We used generative AI tools for the following tasks for which ICLR requires disclosure:
developing conceptual frameworks, proposing and refining hypotheses, designing and
giving feedback on research methodology, implementing methods, cleaning and
reformatting experimental data, supporting qualitative analysis of agent trajectories,
and interpreting results. An LLM judge is also part of the fusion detector, deciding
the over-fusions and under-fusions its rules do not settle (Appendix B). We did
not use them to generate synthetic data, to formulate or prove mathematical claims, or
for translation.

We reviewed the AI-assisted work before relying on it: generated code was run against
the benchmarks’ own evaluators, and every reported number is regenerated from raw
per-call logs by the released analysis scripts. The fusion detector uses the judge’s
verdicts as recorded, and they are released with the code. We take full responsibility for all
content of this paper, including text, code, and figures produced with the aid of
generative AI.
