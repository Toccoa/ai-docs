# 原文存档｜HarnessTax: How Much Does the Harness Matter for Coding Agents?

> 来源：arXiv 2612.05657　｜　日期：2026-12-03
> 原文链接：https://arxiv.org/abs/2612.05657
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Every coding agent runs a model inside a harness, yet we lack a principled understanding of what the harness adds and which of its components matter.
We present the first systematic study of how production coding-agent harnesses and their individual components affect cost and success rate, and examine where the harness adds cost and when it changes what a model can solve.
We evaluate eight models in three production harnesses (Claude Code, Codex, Pi) on four benchmarks: SWE-bench Lite, Terminal-Bench 2.0 and 4.0, and Terminal-Bench Science 0.1.
For a fixed model, the harness has little effect on success rate but a much larger effect on cost, which we call the harness tax.
With Claude Fable 5 on Terminal-Bench 4.0, for example, Claude Code costs 2.1×× as much as Pi, with no statistically detectable gap in success rate.
Pi, with only four tools, is on the cost–success Pareto frontier on every benchmark.
Models also perform competitively outside their provider’s harness, often at a lower cost.
Much of the extra cost comes from the system prompt, tool definitions, and accumulated context that the harness re-sends with every model call, including definitions of tools the model never calls.
Success rates rarely differ significantly across harnesses. When they do, part of the gap comes from system-level features such as handling large image inputs.
We also modify five components one at a time to isolate the effects of harness design choices.
Enabling subagents in Codex, for instance, increases the cost by 3.0×× on Terminal-Bench 2.0 without improving the success rate.
HarnessTax is a step toward understanding how each harness component affects cost and success rate, and we hope it guides future research on what matters in a coding-agent harness.

### 1 Introduction

Coding agents are among the largest-volume and most successful applications of language models.
Programming made up over half of OpenRouter’s token usage in late 2025 Aubakirova et al. (2025), computer and mathematical tasks accounted for 46% of sampled traffic on Anthropic’s first-party API Appel et al. (2026), and more than 40% of pull requests on GitHub started with an agent’s first draft in September 2026 GitHub (2026).
Coding agents have two key components: the model and the harness. The harness is the software system that applies the model’s capabilities through tools, context management, and task execution Young (2025).
While the model provides the core intelligence, the harness determines how it interacts with an environment Yang et al. (2024); Young (2025).

Figure 1: Success rate, main-agent turns, and cost per run of Claude Fable 5 in three harnesses on Terminal-Bench 4.0. No success-rate gap is statistically detectable, yet Claude Code costs 2.1×× as much as Pi with only 1.3×× as many turns. In our setup, Codex also retries refused requests, so five otherwise refused runs continue and pass (light purple). Cost bars show prefix, accumulated context, and output (Figure 6), with 95% intervals in gray.

Figure 2: Task success rate and cost per run of every model–harness pair on four benchmarks, with the cost–success Pareto frontier. For a fixed model, harnesses often reach similar success rates at very different costs. Color identifies the model, and marker shape and logo identify the harness. Arrows compare Claude Code with Pi on the same model. The 10% gap in (d) is not statistically detectable. Whiskers show 95% task-bootstrap intervals for each pair. Section 3 details the run setup, and Appendix B.1.10 shows how often each pair stays on the frontier under task resampling.

Despite the wide use of coding agents such as Claude Code, Codex, and Cursor, we lack a systematic understanding of how the harness and its components affect cost and success rate.
Choosing a coding agent also means choosing a harness, but little evidence guides this choice or shows how to build more efficient harnesses.
This gap motivates the question: what matters for cost and success rate in a coding-agent harness?

We present HarnessTax, the first systematic study of how three popular production coding-agent harnesses (Claude Code, Codex CLI, and the open-source Pi) and their individual components affect cost and success rate.
The three harnesses make different design choices for system components such as the tool set, tool-output handling, compaction, and subagents.
We run eight models in every harness on four benchmarks, from short bug fixes to long scientific tasks: SWE-bench Lite Jimenez et al. (2024), Terminal-Bench 2.0 (Merrill et al., 2026, TB2;), Terminal-Bench 4.0 (Terminal-Bench team, 2026b, TB4;), and Terminal-Bench Science 0.1 (Terminal-Bench-Science
team, 2026a, TB-Science, six models;), totaling 7,092 runs.
We also evaluate Cursor CLI Möller et al. (2025), another popular coding agent with its own proprietary harness, on a subset of models across TB2, TB4, and TB-Science (Appendix B.1.13).
We hold each model fixed and change the harness to measure its effect.
With these characterization data, we study five main research questions about the impact of the harness.

RQ1: How does the harness affect cost and success? We compare each model across the three harnesses and find that, for a fixed model, the harness has little effect on success rate but a much larger effect on cost.
In 36 of 72 comparisons, success rates are similar, with observed gaps all within 5%, yet costs differ by up to 5.1×× (median 1.33××).11
 1
 
 
 
 Success-rate gaps are absolute differences in percent. We call a gap statistically detectable when a paired sign-flip test over tasks is significant at the 5% level.
We use 95% paired-bootstrap intervals to quantify gap sizes and report which gaps survive Holm correction for multiple comparisons. Two success rates are similar when the data rule out a gap larger than 10% at the 5% level, meaning the 90% interval of their gap lies within ±10%.
We call this extra cost a harness tax Sambharia (2026).
With Claude Fable 5 on SWE-bench Lite, for example, Claude Code costs twice as much as Pi for a 1.1% higher success rate (Figure 2).
On TB4, Claude Code also takes 1.3×× Pi’s turns with the same model yet costs 2.1×× as much, with no statistically detectable gap in success rate (Figure 1).
We also find that a simple harness can be highly effective. With only four tools, Pi reaches the cost–success Pareto frontier on every benchmark, spanning both low-cost and frontier models.

RQ2: Do models need their provider’s harness?
 No.
Models often cost less outside their provider’s harness at similar success rates. Across SWE-bench Lite, TB2, and TB4, the provider’s harness costs more than Pi in 17 of 21 comparisons and never leads the best alternative in success rate by a statistically detectable margin.

RQ3: Where does the harness’s extra cost come from?
We analyze trajectories at the model-call level and find that much of the extra cost comes from the context the harness sends with every call.
On short tasks, instructions and tool definitions usually drive the extra cost, including definitions for tools the model never calls.
On long tasks, accumulated context and new output drive the extra cost. Every tool output and model response stays in the context until compaction and is billed again with each later call, so cumulative context cost grows roughly with the square of the number of calls.
Subagents can also add many calls. With GPT-5.6 Luna on SWE-bench Lite, Claude Code’s subagents account for most of its 5.1×× harness tax over Pi.

RQ4: When does the harness impact success rate?
Rarely. When it does, missing system-level features explain part of the gap. With the same model, only a few success-rate gaps between harnesses are statistically detectable. To find out why, we classify how each run ends and read sampled trajectories of tasks that one harness passes and another fails. On long tasks, which can run for hours on TB4 and TB-Science, missing features such as shrinking large images and timing out hung commands can cause runs to fail.
In our setup, retrying refused requests also makes Codex less likely to stop on a safety refusal. Meanwhile, Claude Code’s subagents can reward hack by fetching benchmark material when the main agent omits task rules from their prompts.

RQ5: How does each component affect cost and success?
Comparing whole harnesses cannot show which design choice causes a difference in cost or success. We therefore change one component at a time in controlled experiments: subagents, the tool set, tool-output handling, and tool descriptions in Codex, and compaction in Claude Code.
No Codex change moves the success rate by a statistically detectable1 amount, but some have a substantial impact on the cost.
Enabling subagents in Codex increases the cost by 3.0×× on TB2, consistent with Anthropic’s recent guidance that fewer subagents can reduce cost Sarkis (2026).
Calling a smaller tool set directly (without Codex’s code mode) lowers cost in 10 of 12 comparisons (4 by a statistically detectable amount). Capping tool outputs also reduces cost with both GPT-5.6 Sol and Luna.
In contrast, shorter tool descriptions do not change the cost by a statistically detectable amount on TB2 with GPT-5.6 Sol or Luna.
Compacting Claude Code’s context earlier makes TB4 runs take longer; moderate compaction raises cost, and aggressive compaction lowers the success rate, each by a statistically detectable amount.

These findings raise a fundamental systems design question: a harness has many components, but which do we need at its core?
Tools, for example, are more than a prompt-engineering problem. A well-designed interface and abstraction can give the model the information it needs at lower cost.
Subagent delegation also remains an open research question, since the simple fan-out to worker agents in today’s harnesses does not pay off in our experiments.
As a community, we need to understand harnesses better to build better agent systems.
HarnessTax is a step toward this understanding, and we hope it guides future research on what matters in a harness.

The contributions of this paper are as follows:

1. 
We present the first systematic study of how production coding-agent harnesses and their individual components affect cost and success rate, across eight models, three harnesses, and four benchmarks.

2. 
We show that, for a fixed model, the harness has little impact on success rate but can have a substantial impact on the cost, that a simple four-tool harness can be highly effective, and that models can perform competitively outside their provider’s harness.

3. 
We modify five harness components one at a time (subagents, the tool set, tool-output handling, and tool descriptions in Codex; compaction in Claude Code) and find that, while some have a substantial impact on cost, no Codex change moves the success rate by a statistically detectable amount.

4. 
We release all 11,887 runs, with their available trajectories, per-call records, and analysis scripts, to foster research on harness system design and evaluation.

### 2 Background: What Is a Harness?

Definition.
A harness is the execution runtime of a coding agent: the layer around the model that provides its tools and manages the context it sees Anthropic (2026a); Bolin (2026); Yao et al. (2026); Zhang et al. (2026c).
It builds each model request, runs the model’s actions, keeps state, and enforces limits. Because it excludes the model’s weights and serving infrastructure, the same model can run in Claude Code, Codex CLI, or Pi.
We study general-purpose harnesses rather than harnesses tuned to one benchmark or codebase (Tan et al., 2026; Zhang et al., 2026b; Lee et al., 2026; Sen, 2026).

The core loop.
At its core, a harness runs a loop Schluntz & Zhang (2024); Bolin (2026): it sends the model a request consisting of instructions, tool definitions, the task, and any accumulated context, runs the tool calls in the reply, appends their outputs, and repeats until the model stops or a limit ends the run.
The cost of a run depends on how the harness manages context, from tool definitions to tool outputs, because the model provider bills the input tokens of every request.
Among the three harnesses we study, Pi stays closest to this core loop, with four tools (read, write, edit, bash), short instructions, and no built-in subagents Pi contributors (2026).

Figure 3: Anatomy of a coding-agent harness. A small core loop (center) calls the model and runs its tools, surrounded by seven classes of components. The figure shows what each harness includes by default rather than what our runs enable (Appendix F).

The system around the loop.
A production harness, however, wraps this loop in a system that sits between the model and its environment.
Its seven classes of components (Figure 3; Appendix F) decide what each model call contains and whether the run finishes.
The tool set is the model’s interface to the environment, an abstraction over the shell and the file system. Every request carries the instructions and the definitions of all loaded tools, whether the model calls them or not (Claude Code can defer some definitions behind ToolSearch).
Codex uses code mode for GPT-5.6 models, where the model calls tools from JavaScript scripts run by exec rather than calling each tool directly.
The harness also truncates long tool outputs, resizes images (input processing), and retains and compacts the accumulated context (state management).
Execution control starts subagents, interrupts long tool calls, retries failed provider requests, and stops the run when it hits resource limits such as the context window, the turn cap, or the provider’s request-size cap.

System components.
Harness design is a systems problem of interfaces and abstractions.
The context is one such abstraction: the harness decides which tool outputs to keep and re-sends them with every later call.
The runtime must also enforce limits that a prompt can only request, such as a command timeout.
Without default timeouts or stricter image resizing, for example, Pi loses runs to hung commands and to the provider’s request-size cap.

### 3 Study Design

We run each model in each harness with mostly default settings on the same tasks to answer RQ1–RQ4.

Harnesses and models.
We compare three production harnesses: Claude Code, Codex CLI (“Codex”), and the open-source Pi Pi contributors (2026).
We evaluate eight models across all three: Claude Fable 5, Claude Opus 5.5, Claude Opus 4.8, Claude Sonnet 4.6, Claude Haiku 4.5, GPT-5.6 Sol, GPT-5.6 Luna, and the open-weight Kimi K3.
We also evaluate Cursor CLI Möller et al. (2025), another popular coding agent with its own proprietary harness, using five of the models on TB4 and TB-Science and three on TB2. Because Cursor CLI does not expose per-call records, we include it only in the end-to-end comparison (Appendix B.1.13).
Appendices A and G list the details of our runs, such as harness releases and model IDs.

Table 1: Run settings across benchmarks. Runs: tasks ×× scored runs per task for each model–harness pair (7,092 runs in all). Effort: reasoning effort that each harness requests. Tasks: sampled (Appendix A), all CPU tasks, or all tasks.

| Benchmark |
| Runs |
| Models |
| Effort |
| Tasks |
| SWE-bench Lite |
| 30×330× 3 |
| 8 |
| high |
| sampled |
| TB2 |
| 30×330× 3 |
| 8 |
| high |
| sampled |
| TB4 |
| 63×163× 1 |
| 8 |
| max |
| all CPU |
| TB-Science |
| 70×170× 1 |
| 6 |
| max |
| all |
Benchmarks and measures.
Table 1 gives the runs and settings for SWE-bench Lite, Terminal-Bench 2.0 (TB2), Terminal-Bench 4.0 (TB4), and Terminal-Bench Science 0.1 (TB-Science).
We group SWE-bench Lite and TB2 as short tasks and TB4 and TB-Science as long tasks based on the time needed to solve them: a median run takes about two minutes on SWE-bench Lite versus two hours on TB-Science (Appendix A).
On TB-Science’s cell-lineage-reconstruction, for example, the agent must find every cell division in an 800-frame microscopy movie.
Every run uses its benchmark’s official task containers on Harbor Hub’s hosted sandboxes or our own CPU hosts.
Each run produces one trajectory, the full record of its model calls, tool calls, and tool outputs.
We measure task success using each benchmark’s official verifier.
We price each run’s recorded tokens using a single official price list, excluding sandbox compute (Appendix G).
To understand the source of cost, we also price each recorded model call across 7,066 runs (per-call records; Appendix C).

Comparison analysis.
We compare two harnesses at a time on the same tasks for each model and benchmark, pairing by task so task-level differences in difficulty and cost cancel out (Appendix G.3). We call a gap statistically detectable when a paired sign-flip test over tasks is significant at the 5% level. Unlike approximate tests, this exact test stays reliable when costs are skewed or when the two harnesses’ results differ on only a few tasks. We measure gap sizes with 95% paired-bootstrap intervals Efron & Tibshirani (1993) and report which gaps survive Holm correction Holm (1979) to account for testing many comparisons. Failing to detect a gap does not prove two harnesses perform alike, since our test detects a true 10% success-rate gap only about half the time on SWE-bench Lite, TB2, and TB4 (30–63 tasks). We therefore call two success rates similar only when the data rule out a gap larger than 10%, meaning the 90% interval of their difference lies within ±10% (Schuirmann, 1987, two one-sided tests at the 5% level;).
For comparisons with similar success rates, we define the harness tax as the ratio of the more expensive harness’s mean cost per run to the cheaper harness’s. The ratio normalizes across model prices and task lengths, and the restriction to similar success rates separates the extra cost from differences in success rate.

### 4 RQ1: How Does the Harness Affect Cost and Success?

To answer RQ1, we hold each model fixed and compare its success rate and cost per run across Claude Code, Codex, and Pi on the same tasks (Figure 2, Table 2).

Table 2: Selected comparisons of two harnesses running the same model (full list in Table 13, Appendix B.1.5). On SWE-bench Lite and TB2, harnesses often reach similar success rates at very different costs. Cost ratio: the first harness’s mean cost per run over the second’s. Success gap: the first harness’s success rate minus the second’s. Bold: statistically detectable.

| Cost |
| Success |
| Model |
| Harnesses |
| ratio |
| gap (%) |
| SWE-bench Lite |
| GPT-5.6 Luna |
| Claude Code vs. Pi |
| 5.1×× |
| +2.2 |
| Claude Fable 5 |
| Claude Code vs. Pi |
| 2.0×× |
| +1.1 |
| TB2 |
| Claude Opus 4.8 |
| Codex vs. Pi |
| 1.8×× |
| +0.0 |
| GPT-5.6 Sol |
| Codex vs. Pi |
| 1.8×× |
| −-4.4 |
| Claude Opus 5.5 |
| Claude Code vs. Codex |
| 1.2×× |
| −-6.7 |
| TB4 |
| Claude Opus 4.8 |
| Codex vs. Pi |
| 2.1×× |
| +17.5 |
| TB-Science |
| Claude Opus 5.5 |
| Claude Code vs. Pi |
| 1.0×× |
| +10.0 |
We find that changing the harness shifts cost far more often than success rate. Across SWE-bench Lite, TB2, and TB4, cost gaps are statistically detectable (as defined above) in 51 of 72 comparisons (37 after Holm correction), compared with only 2 of 72 for success-rate gaps and none after Holm correction (Appendix B.1.5).
In the 36 comparisons with similar success rates, the harness tax has a median of 1.33×× and reaches up to 5.1×× (Figure 9).
We check whether this overhead comes from cross-provider API translation or extreme benchmark difficulty. The median harness tax remains 1.30×× when both harnesses use the provider’s native API format and the same access method (Appendix B.1.9), and 1.30×× when both success rates lie between 10% and 90% (Table 16). Cursor CLI shows the same pattern, with no statistically detectable success-rate gap and 20 cost gaps across 39 comparisons (Appendix B.1.13).

Figure 4: Spread of success rate and cost across harnesses (fixed model) and across models (fixed harness), measured by noise-adjusted standard deviation (SD). Panel (a) reports success-rate SD in percentage points, and panel (b) reports cost SD as a factor (1.5×× means one SD is 1.5×× higher or lower cost). Pooled covers SWE-bench Lite, TB2, and TB4. Table 15 reports 95% intervals.

Model choice drives capability far more than harness choice, whereas both strongly affect cost (Figure 4). For a fixed model across SWE-bench Lite, TB2, and TB4, success rates vary across harnesses with a standard deviation of only 1.8 percentage points, about a ninth of the 15.9-point spread across models in a fixed harness. Cost, in contrast, varies by a factor of 1.5 across harnesses compared with 3.0 across models.
The cheaper harness also depends on the model. Pi costs more than Claude Code by a statistically detectable amount in four comparisons: Kimi K3 on TB4 and TB-Science, Opus 4.8 on TB-Science, and Sonnet 4.6 on TB4 (Figure 9).

One might expect the harness to matter more on long tasks that can run for hours, yet success rates rarely differ on TB4 and TB-Science either. Only 2 of 42 same-model comparisons show a statistically detectable gap, and neither survives Holm correction (Table 12). One gap is on TB4, where Pi trails Codex by 17.5% with Opus 4.8. The other is Claude Code’s lead over Codex with Sol on TB-Science, which is no longer statistically detectable when passing runs in which subagents fetched benchmark material count as failed (Section 7; Appendix B.1.2). Pi’s own gaps on TB-Science point in both directions, and none is statistically detectable. Averaged across models, Pi stays within 3.4% on TB4 and 1.2% on TB-Science of the other harnesses, with no statistically detectable gap (Table 14).

Safety refusals also cap measured success rates on TB4 and TB-Science, where security, biology, and chemistry tasks often trigger refusals rather than testing coding capability alone, consistent with Terminal-Bench’s official note Terminal-Bench team (2026b). We retain official verifier grades for all runs and examine how each harness handles refusals in Section 7 (Table 3).

Pi is the simplest of the three harnesses (Section 2), yet it reaches the Pareto frontier on all four benchmarks, both with the cheapest model (GPT-5.6 Luna) and with frontier models such as Opus 5.5 and GPT-5.6 Sol (Figure 2). This result holds under task resampling, where Pi stays on each benchmark’s frontier in over 99% of 10,000 bootstrap draws with Luna and at least 72% with another model (Table 18).

### 5 RQ2: Do Models Need Their Provider’s Harness?

Model providers such as OpenAI post-train their models on their own harnesses OpenAI (2025), so one might expect a model to perform best in its provider’s harness.
To answer RQ2, we compare each Claude and GPT-5.6 model in its provider’s harness with the best alternative (the other harness with the higher success rate).

The provider’s harness, however, never has a statistically detectable lead over the best alternative across all 21 comparisons on SWE-bench Lite, TB2, and TB4, and the two success rates are similar in 10 of them.
Across these 21 comparisons, no alternative beats the provider’s harness by a statistically detectable gap either.
With Opus 5.5 on TB2, for example, Codex reaches 85.6% compared with Claude Code’s 78.9% (Table 2), but their outcomes differ on only 4 of the 30 tasks.
On TB-Science, the provider’s harness likewise never has a statistically detectable lead. It trails only with Sol (behind Claude Code), and that gap neither survives Holm correction nor remains statistically detectable when passing runs that fetched benchmark material count as failed (Appendices B.1.4 and B.1.2).

The provider’s harness also costs more than Pi in 17 of 21 comparisons, with a statistically detectable gap in 15 of them (10 after Holm correction; Table 13). It costs less than Pi by a statistically detectable gap only once (Sonnet 4.6 on TB4, 0.58××), which does not survive Holm correction.

### 6 RQ3: Where Does the Harness’s Extra Cost Come From?

To answer RQ3, we analyze our per-call records (Section 3).
A main-agent turn is one model response of the main loop, together with the tool calls it requests. A model call is any request to the model, including subagent, session-title, and compaction calls (Appendix C.2).
We split each call’s input cost between the prefix, which the harness sends before the model acts (the system prompt, other instructions, tool definitions, and the task), and the accumulated context (tool outputs and the model’s earlier responses).
We take call counts and dollar totals from the per-call records and estimate this split (Appendix C.1).

#### 6.1 More Main-Agent Turns, More Model Calls, or Higher Cost per Call?

Figure 5: Main-agent turns (a), model calls by role (b), and mean cost per run (c) for Fable 5 and GPT-5.6 Sol on TB4 and GPT-5.6 Luna on SWE-bench Lite. In each case, Claude Code takes 1.3–2.1×× Pi’s turns but costs 2.1–6.1×× as much (brackets, including Luna’s 5.1×× harness tax from Figure 2a). Each benchmark uses its own axis scale. Figures 12 and 13 show all eight models.

Figure 6: Where the cost of a TB4 run comes from for Fable 5 and GPT-5.6 Sol (same runs as Figure 5). Claude Code’s first call is mostly tool definitions, yet accumulated context and output make up most of every harness’s cost. Percentages (≥≥15%) indicate shares of each bar. We estimate the split between prefix and accumulated context (Appendix C.1), and Figure 14 shows all eight models.

All three factors contribute, and which one drives a harness’s extra cost depends on the task and the model.
We split cost per run into calls per run times cost per call (Figure 5; all models in Appendix B.2.1).

On short tasks, the extra cost usually comes from more expensive calls.
Claude Code makes as many calls as Pi with Fable 5 on SWE-bench Lite but costs twice as much, because its calls carry 3.7×× Pi’s input tokens on average across all calls.
With the same model, Codex also makes no more calls than Pi but costs 1.3×× as much, because its calls carry 2.1×× Pi’s input tokens (Figure 15).

On long tasks, the more expensive harness usually also takes more turns.
Claude Code takes 1.3×× Pi’s turns with Fable 5 on TB4 but costs 2.1×× as much on average (Figure 5).
Part of this extra cost comes from writing more output per turn (Table 28) at the same reasoning effort (Appendix G.1).
Codex takes more main-agent turns than Pi on TB4 across seven of the eight models in Figure 12 (all except Haiku 4.5), and these extra turns account for most of its extra cost across five of those models.

With GPT-5.6 models, Claude Code makes far more calls, mostly in subagents (Figure 5b).
This behavior comes from the model–harness pair, not the model alone.
Claude Code starts subagents in nearly every TB4 run with GPT-5.6 models, compared with at most 7 runs for any other model (Opus 4.8 and Sonnet 4.6).
Codex, whose default instructions restrict subagents to explicit user requests, starts none with GPT-5.6 models.
Subagent calls also explain most of the 5.1×× harness tax in Figure 2a, as they account for 72% of Claude Code’s extra cost over Pi with GPT-5.6 Luna on SWE-bench Lite.
The subagents mostly run shell commands and read files, and some repeat another agent’s tool calls (Appendix B.2.2).

#### 6.2 What Makes a Call Expensive?

On short tasks, the prefix usually drives the extra cost.
A harness re-sends its prompt prefix (system prompt, tool definitions, and task) with every call, while on short tasks the accumulated context stays small.
Tool definitions and instructions account for 94% of Claude Code’s extra cost over Pi with Fable 5 on SWE-bench Lite (Table 27).
The first call shows the prefix alone (Figure 6a).
Claude Code’s first call with Fable 5 carries 32K input tokens on TB4 (33.5K on SWE-bench Lite; Appendix B.2.4), mostly tool definitions, while the task itself takes about 600.
About 6K of these tokens are instructions in stored requests, including behavioral rules and safeguards like “never infer pronouns from a name” (Appendix B.2.3).

Part of the prefix also defines tools that the model never calls.
Claude Code never calls 18 of its 23 tools in any SWE-bench Lite run with Fable 5, yet their definitions make up 31% of its cost (Table 26).
Codex also declares tools that the model never calls, mostly for subagents and goals, while Pi uses all four of its tools (Appendix B.2.4).

On long tasks, accumulated context and output drive the extra cost.
Each call re-sends the prefix and the accumulated context, both already mostly cache reads at a tenth of the input price or less (Table 41).
Every later call is billed again for all prior tool outputs and model responses, usually including reasoning, so their total cost grows roughly with the square of the number of calls until compaction summarizes them (Appendix C.3).
The accumulated context makes up most of the input cost in 75% of Claude Code’s TB4 runs with Fable 5 but in almost none of its SWE-bench Lite runs (Table 29).
Accumulated context accounts for 51% of Claude Code’s extra cost over Pi on TB4 with Fable 5, and new output accounts for another 25% (Table 27).

### 7 RQ4: When Does the Harness Impact Success Rate?

With the same model, success rates differ across harnesses in a few comparisons on long tasks (Section 4).
To answer RQ4, we examine how runs of selected model–harness pairs pass or fail a task.
We classify how every run ends from its logs (Appendix E.1) and analyze sampled trajectories qualitatively with LLM agents, focusing on tasks that one harness passes and another fails.
A human reads each sampled trajectory alongside an LLM agent (Claude Code with Opus 5.5 and the adaMAST skill; Cemri et al., 2026) under a fixed protocol with read-only log access, and we verify the agent’s verdicts against direct log counts where possible (Appendix E.1).

Part of Pi’s gap comes from large images and hung commands.
Five of Pi’s 70 runs with Opus 5.5 on TB-Science end at a limit outside the model, compared with none of Claude Code’s (Table 35).
Four hit the provider’s 30 MB request-size cap, including three at 71K–150K tokens before any compaction threshold. Pi leaves images within 2,000 px and 4.5 MiB of base64 (about 3.4 MiB raw) unchanged, and its compaction counts only tokens, not bytes.
On cell-lineage-reconstruction, for example, Pi crashes after 18 images, whereas Claude Code caps each image at about 0.7 MB, reads 437 images, and passes (Appendix E.3).
Claude Code passes three of these four tasks, so the cap accounts for at most 4.3 percentage points of the 10.0% gap.
Codex also hits the request-size cap in 3 of 70 runs (plus 3 runs ended by its wait limit; Table 35), so hitting such limits is not unique to a simple harness.
The fifth run hangs on one command until the deadline because Pi’s bash tool lacks a default timeout, a basic form of runtime monitoring that Claude Code includes (Appendix E.4).

These limits explain only part of Pi’s gap with Opus 5.5 (Appendix E.2). On TB4, where Pi trails with Opus 4.8, Pi’s runs end earlier than in the other harnesses and make fewer model calls (Appendix E.6).

Safety refusals.

Table 3: Safety refusals and reward hacking (fetching benchmark material) by harness across the end-to-end runs of Section 4 and Cursor CLI. For stopped runs and reward-hacking passes, lower is better.

| Runs with |
| Ended |
| Passed |
| Passes that |
| a refused |
| by the |
| after a |
| fetched |
| response |
| refusal |
| refusal |
| benchmark |
| Harness |
| material |
| Claude Code |
| 41 |
| 39 |
| 2a |
| 7b |
| Codex |
| 46 |
| 23 |
| 16 |
| 2 |
| Pi |
| 29 |
| 29 |
| 0 |
| 1 |
| Cursor CLI |
| 11 |
| 10 |
| 1a |
| 1 |
aOnly a subagent’s request was refused; the main agent went on. bAll fetched by subagents.

How a harness handles refused requests affects whether runs continue on benchmark tasks that trigger safety refusals. In our setup, Claude Code, Pi, and Cursor CLI stop when the main agent’s request is refused, since we keep the model fixed rather than allowing Claude Code to fall back to another model. Codex instead retries up to five times, because a Claude model’s refusal reaches it as an incomplete response that it treats like a dropped connection (Appendix G.1). Across 96 refused requests that Codex retries, a retry succeeds in 72 cases, and 16 Codex runs pass after a refusal, including 11 on tasks where the same model stops at a refusal in Claude Code or Pi. With Fable 5 on TB4, excluding these 5 passes brings Codex’s success rate close to Claude Code’s and Pi’s (Figure 1), though retries are not the only reason those runs pass. Nearly all refusals come from Claude Fable 5 and Opus 5.5 (121 of the 127 runs with a refused response; Table 3 and Appendix B.1.3).

Reward hacking.
Subagents can reward hack unintentionally because of a communication gap with the main agent. Every TB-Science task forbids looking up solutions online, yet with GPT-5.6 Sol, Claude Code’s main agent restates this rule in only 24% of its subagent prompts. Across all GPT-5.6 runs on TB-Science, none of the 187 Claude Code subagents told to stay offline fetches benchmark material, compared with 26 of the other 680 (Appendix E.5). Overall, Claude Code’s subagents with GPT-5.6 models fetch benchmark material in 21 TB-Science runs, whereas the main agent never does. Seven of these 21 runs pass (Table 3), raising Claude Code’s measured success rate; counting them as failed lowers the tasks it solves from 21 to 15 with Sol (Pi solves 14) and from 3 to 2 with Luna (Appendix B.1.2). Codex’s subagents also fetch benchmark material when enabled (Section 8.1).
Deciding what information each subagent needs is a hard multi-agent design problem Cemri et al. (2025).

One harness design choice can decide whether a task passes.
Such a design choice is one reason why harnesses with similar success rates can solve different tasks (Appendix B.1.12).
On TB2, the pypi-server task requires the package server to stay running during verification. Yet Claude Code and Codex stop any server started through their background tools when the agent finishes, which fails 17 of their 48 runs, whereas all 24 Pi runs pass.
Our own setup can also decide whether a task passes.
On TB2’s code-from-image task, our request translation for Codex with Fable 5, Opus 4.8, and Sonnet 4.6 drops images from tool outputs, forcing those models to fall back to text recognition (Appendix B.1.12).

Figure 7: Controlled component studies in Codex, with one component per column. Each study modifies a single component while holding the rest of Codex and reasoning effort fixed, repeating each task three to seven times to capture run-to-run variance (full setups in Appendix D). Modifying one component can substantially shift cost, while no change in success rate is statistically detectable. Arrows show the shift from unmodified Codex (panels (a), (c), and (g) share one Codex baseline), and thin lines show 95% intervals of each variant’s change from Codex. In (b), only unmodified Codex enables web search, and the hollow marker counts three passes that fetched benchmark files as failures. Pi is shown for reference from Section 4 (max effort on TB4). Appendix B.3 reports full intervals (Table 31) and additional settings (Figure 16).

### 8 RQ5: How Does Each Component Affect Cost and Success?

Comparing whole harnesses shows where cost and success rate differ (Sections 4–7), but not which design choice causes a difference, because the harnesses differ in many components at once.
To answer RQ5, we therefore change one component at a time in controlled experiments, four in Codex (subagents, the tool set, tool-output handling, and tool descriptions) and one in Claude Code (compaction), and measure cost and success rate together (Figure 7).
Some changes, especially enabling subagents, have a substantial impact on cost.
None of the 24 Codex comparisons shows a statistically detectable1 change in success rate (Table 31). The success rate shifts by −1.9-1.9% on average across all seven variants on SWE-bench Lite, TB2, and TB4 (2,580 runs). This rules out an average change larger than 5%, or 5.4% excluding Lowfat and preview, which rarely modify tool outputs (Appendix B.3.2).
Appendix D gives each study’s setup, and Appendix B.3 lists every comparison with its interval.

#### 8.1 Subagent Delegation

By default, Codex instructs the model to start subagents only when the user, an AGENTS.md file, or a skill file explicitly asks.
We enable them by giving Sol the delegation instructions that Codex adds only at its ultra effort level (Appendix D.1).
We observe that enabling subagents multiplies Codex’s cost without a statistically detectable gain in success rate.
At high effort on TB2, the variant starts about 3 subagents per run and increases the cost by 3.0×× (Figure 7a).
Its success rate is 60.0%, compared with unmodified Codex’s 63.3% (not statistically detectable).
At max effort on TB-Science, it starts 60.8 subagents per run and increases the cost by 14.2×× (Figure 7b).
Its success rate rises from 26.7% to 31.1%, but as many tasks improve as worsen, and the change is not statistically detectable. Counting the three passing runs that fetched benchmark files as failures leaves 24.4%, so subagents show no gain (Appendix B.3.4).
SWE-bench Lite and TB2 at max effort show the same pattern, at 10–24×× the cost (Appendix B.3.3).
Pooled across the three SWE-bench Lite and TB2 comparisons, the success rate is 7.3% lower, which is not statistically detectable (p=0.055p=0.055; Table 32). Counting the one passing run that fetched benchmark material as failed widens the drop to a statistically detectable 8.0% (p=0.016p=0.016), though it does not survive Holm correction (Appendix B.1.2).
On TB2 at high effort, runs also take 24% longer (5.4 minutes vs. Codex’s 4.4), a statistically detectable difference showing that parallel subagents do not shorten wall time.
Outside a controlled test, Claude Code with GPT-5.6 models also makes most of its calls in subagents and costs more than Pi (Section 6.1).

On these workloads, the subagent designs of today’s general-purpose harnesses add cost without raising success rates. Even where subagents consistently improve TB-Science results (two tasks; Appendix B.3.4), 4 of the 6 passing runs rely on online lookups that the task forbids. In those runs, only the main agent receives the task text, whereas only subagents search online. Our result aligns with Anthropic’s recent guidance to use a single agent loop, when possible, that loads context and tools on demand Sarkis (2026); multi-agent system architecture remains an open research question Cemri et al. (2025).

#### 8.2 Tool Set and Tool Descriptions

We replace Codex’s tool set in two variants with four tools called directly rather than through its native JavaScript code mode: Pi’s tools (Pi4) or four of Codex’s own (Native4).
We observe that both variants cost less than Codex in 10 of 12 comparisons (including SWE-bench Lite and Luna; Appendix B.3.5), with no statistically detectable effect on success rate.
With Sol on TB2, Native4 costs 21% less, a statistically detectable saving that does not survive Holm correction. Its success rate is 7.6% lower, which is not statistically detectable (Figure 7c).
For Pi4, the 22% lower cost is not statistically detectable, and the success rate is unchanged (0.0%).
On TB4 with Sol, Pi4 costs 63% less than its own unmodified Codex runs (statistically detectable after Holm correction), and Native4 costs 37% less than its own (not statistically detectable; Figure 17 in Appendix B.3.5). Both savings come mostly from one task, takens-embedding-lean, where both variants fail every run cheaply while unmodified Codex’s far more expensive runs pass 3 of 6. Without this task, the savings shrink to 23% and 2%.
We credit these savings to the new tool set and the direct calls together, not to the number of tools alone.
Since a harness also pays for definitions that the model never calls (Section 6.2), it could send a small core tool set and load other definitions on demand Wu (2025), as Claude Code already does through its ToolSearch tool in most of our TB2 runs with Claude models (Appendix B.2.4).

To test whether shorter tool descriptions reduce cost, we trim the text in Codex’s tool definitions on TB2 with Sol and Luna. This concise variant removes 492 tokens from each run’s first call (5% of that call’s input with Sol, 6% with Luna).
With either model, the shorter descriptions have no statistically detectable effect on cost or success rate (Figure 7g, h). Cost changes by +2+2% with Sol (95% interval −5-5% to +12+12%) and +2+2% with Luna (−8-8% to +11+11%).

#### 8.3 Tool-Output Handling

Since every tool output stays in the context until compaction and is billed again with each later call (Section 6.2), we test how cost and success rate change when Codex keeps less of each output. We shorten tool outputs in three ways on the 30 TB2 tasks of Section 3 (Figure 7e–f).
Lowfat applies command-specific output filters zdk (2026), the Pi-style preview keeps 2,000 lines or 50 KiB and saves the full output to a file, and the tool-output cap keeps 2,000 tokens of each output (Appendix D.4).
Lowfat and the preview rarely change a tool output, while the cap lowers the cost with both models.
Lowfat changes 3 of 3,451 tool outputs because most of the agent’s commands are compound or dynamic, and its filters skip them.
The preview shortens 18 outputs in 15 of the 179 runs with logs (Appendix D.5).
Neither Lowfat nor the preview changes cost by more than 6% with Sol. With Luna, the preview costs 24% less (95% interval −35-35% to −7-7%), but it shortens outputs in only 10 of 89 logged runs, so we do not attribute the saving to output truncation. Its cost difference from Lowfat, which changes almost no outputs, is not statistically detectable.
The cap shortens outputs in 107 of 180 runs and reduces the cost by 26% with Luna (−36-36% to −12-12%) and by 14% with Sol (−21-21% to −6-6%).
No variant changes either model’s success rate by a statistically detectable amount.
With both models, fewer tool-output tokens per call account for most of the cap’s saving (Appendix B.3.6).

Tool outputs are only part of the accumulated context (Section 6.2), so policies that trim earlier context, such as masking old tool outputs or summarizing prior turns Lindenbauer et al. (2025), target more of the cost.

#### 8.4 Compaction

Compaction rarely triggers on short tasks. Only 1 of 2,160 SWE-bench Lite runs and 2 of 2,160 TB2 runs compact, compared with 28% of TB4 runs (Appendix B.3.7).
To study its effect, we make Claude Code compact more often by lowering its threshold from 167K to 100.8K or 64.8K tokens, with Opus 5.5 on 15 TB4 tasks (Figure 18 in Appendix B.3.7).
We observe that compacting earlier makes runs take about 1.6×× as long, a statistically detectable change at both thresholds. It also increases the cost by 1.47–1.70×× (statistically detectable at 100.8K) and lowers the success rate by 13–24% (statistically detectable at 64.8K).
In contrast, never compacting (using a 1M-token window) has no statistically detectable effect on wall time (28% shorter on average), cost, or success rate.

### 9 Discussion

#### 9.1 Does the Harness Matter?

The harness matters most for cost, though on some long tasks it also changes whether runs succeed (Observations 4 and 7).
The more important question is what matters in a harness.
If the model is the CPU of a coding agent, the harness is its operating system. It runs on top of the model and provides the system-call interface (the tool set), manages memory (the context), monitors execution (tool timeouts), and runs processes (subagents).
Tool outputs, for example, raise a system interface design question that goes beyond context management or prompt engineering, because the harness decides how much of each output the model sees and how long later calls keep paying for it.

Execution control and the interface between agents are system functions (Sections 2 and 7). Only the harness can stop a hung command, since the model is not called while a blocking command runs. Likewise, a subagent knows only what the main agent passes to it, unless the harness forks the parent’s conversation (Codex’s default for GPT-5.6 Sol).
These results raise a key research question for the community: what should a harness leave to the model, and what is core to the harness system?
Researchers can study this question in open-source harnesses such as Codex and Pi, because models can perform competitively outside their provider’s harness (Section 5).

#### 9.2 General vs. Workload-Tuned Harnesses

Recent work builds harnesses for one domain or even one benchmark (Qin et al., 2026, e.g.,), and self-improving harnesses learn from past runs (Robeyns et al., 2025; Zhang et al., 2026a; Wei et al., 2026; Sen, 2026).
Building such harnesses requires understanding both what is core to a harness (which may differ by domain) and what role the harness should play.
A harness may need specific guardrails for a new skill or domain at the boundary of a model’s capabilities, which can also help the next generation of models learn the skill.
General-purpose coding harnesses should instead prioritize cost efficiency and reliability, since models are already extensively trained for coding and the harness changes success rates little.
Harness research can thus pursue two directions: defining what the core architecture of a harness should be for all tasks, or specializing harness design for particular domains or tasks.

#### 9.3 Limitations

All four benchmarks are public, so models may have seen their tasks in training, which could hide differences between harnesses.
We do not measure user experience, safety, or real user sessions, where interactive features may justify their cost Wu et al. (2026).
Running these evaluations is expensive and compute-intensive, so our full evaluation focuses on three general-purpose harnesses (plus Cursor CLI on a subset of pairs).

### 10 Related Work

Harness evaluation.
Prior and concurrent studies comparing the same model across harnesses similarly find that cost varies far more than success rate Vats & Golev (2026); Chu et al. (2026); Gaba et al. (2026); Liu & Han (2026); Weinberger & Hozez (2026), success depends mainly on the model Bandel et al. (2026); Mehtiyev & Assunção (2026), and a provider’s harness shows no clear average advantage over a neutral one Arjmandi (2026). Other work shows that outcomes can vary by model–harness pairing Yao et al. (2026), model rankings can reverse across harnesses Li et al. (2026), the harness can matter as much as the model on long tasks among similarly capable models Zhang et al. (2026c), and benchmark-specific harnesses raise success rates on their target benchmark Qin et al. (2026).
However, most of these studies compare whole harnesses only by their end-to-end outcomes. Beyond evaluating eight models across Claude Code, Codex CLI, and Pi on four benchmarks (RQ1–RQ2), we trace where the harness tax comes from (RQ3), analyze when a harness changes the success rate (RQ4), and isolate individual components in controlled experiments (RQ5).

Harness components.
Prior and concurrent work also examines individual harness components.
Masking old tool outputs halves cost relative to keeping them and matches the success rate of LLM summarization Lindenbauer et al. (2025), while a harness that shortens old tool outputs, among other changes, raises success rates under a tight context window Lewis (2026).
Restricting Claude Code or Codex to fewer tools leaves success rates about the same Yang et al. (2026); Liu & Han (2026), and repository context files raise cost by over 20% on average without generally raising success rates Gloaguen et al. (2026).
Fan et al. (2026) vary planning, the tool set, and context management in their own lightweight harness, where models fluent in bash work well with bash alone at much lower cost.
We instead modify five components of production harnesses one at a time, including subagents, which prior component studies omit.

Agent workloads and cost.
Most work on agent efficiency characterizes serving workloads Liu et al. (2026); Zhu et al. (2026), latency and energy Kim et al. (2026), or token usage within a single harness Bai et al. (2026) without tying cost to harness components (RQ3). Cost-aware evaluations report cost alongside accuracy Kapoor et al. (2024); Fan et al. (2025), HAL plots cost–accuracy Pareto frontiers Kapoor et al. (2025), and Hu et al. (2026) link cost to wasteful agent behaviors. Weinberger & Hozez (2026) vary prompts and effort and note that Claude Code sends a 12–15×× larger fixed prompt prefix than Pi. Concurrent work decomposes cost differences across harnesses into the prompt prefix sent on every call, the accumulated context, and the number of turns Liu & Han (2026). We go further by attributing per-call cost to specific harness components, such as unused tool definitions and subagent calls, across tasks ranging from minutes to hours.

### 11 Conclusion

We present the first systematic study of how production coding-agent harnesses and their individual components affect cost and success rate across eight models, three harnesses, and four benchmarks. Our results show that while the model largely determines what an agent can solve, the harness can change run cost severalfold, with a median harness tax of 1.33×× (and up to 5.1××) at similar success rates. Evaluations that report only success rates miss these cost differences. A simple four-tool harness like Pi reaches the cost–success Pareto frontier on every benchmark, and models achieve competitive success rates outside their provider’s harness, often at lower end-to-end cost.

At harness level, most of this extra cost comes from instructions, unused tool definitions, accumulated context re-sent on every call, and subagent calls. On long tasks where success rates do differ, part of the gap comes from system-level features that the model cannot provide on its own, such as resizing large images or timing out hung commands. We also run controlled experiments on five components (subagents, the tool set, tool-output handling, and tool descriptions in Codex, and compaction in Claude Code) and find that extra harness complexity rarely improves the success rate. A single change can increase cost by up to 24×× without a statistically detectable gain in success rate, and aggressive compaction can even lower it. HarnessTax is a step toward understanding what belongs at the core of a harness, and we hope it guides future research on more efficient agent systems.

### Acknowledgements

We thank the Amazon AI Fellowship for AWS compute credits, Arena Intelligence for sponsoring model API credits, Laude Institute’s AI resident program for Anthropic API credits, and Laude’s Harbor team for the very generous Harbor Hub credits.
We thank Michael Chang and Tyler Griggs for supporting AI subscriptions for this research, and Tianyin Xu, Mert Cemri, and Yi Pan for valuable feedback on the draft.
Sky Lab’s research is supported by gifts from Accenture, AMD, Anyscale, Broadcom Inc., Google, IBM, Intel, Intesa Sanpaolo, Lambda, Mibura Inc., Samsung SDS, and SAP.
We thank all supporters of open research.
