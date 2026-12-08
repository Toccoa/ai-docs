# 原文存档｜What Are We Actually Measuring? A Harness Sensitivity Audit (HSA) for Agent Benchmarks

> 来源：arXiv　｜　日期：2026-12-04
> 原文链接：https://arxiv.org/abs/2612.06911
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起、References 前止），供与中文译文对照。

---

# What Are We Actually Measuring?
 A Harness Sensitivity Audit (HSA) for Agent Benchmarks

## Abstract

Agents are judged by one task success rate (TSR) under one harness, the scaffold that sits around a model in an agent.
Harnesses differ across deployments, and some choices decide whether answers rest on observed data and whether failed calls are retried.
We propose the Harness Sensitivity Audit (HSA), a reusable protocol that changes one harness setting at a time (19 changes in seven categories) and reads the TSR alongside four behaviours: the tools the agent calls (route), whether its values come from data it saw (grounding), whether it re-checks failures (verification) and whether it gets missing data back (recovery). A change counts only if it moves the TSR beyond reruns of the unchanged harness.
We run HSA on SOP-Bench across 11 models from five families and find that effect sizes differ by model.
Listed after the real tools, thirty look-alike tools lower the TSR by up to 9pp (24pp when shuffled in), yet one model calls them in 40% of runs without TSR loss.
Agents fill fields they cannot know in 94–100% of runs.
Agents say an empty tool result lacks data yet answer; an explicit error makes every model on SOP-Bench re-query more often.
A short re-query rule recovers 57–70% of success lost to transient empty results, beyond noise in two of three models; an abstain option cuts confident wrong answers when results stay empty, at a clean-run cost.
On four more benchmarks and τ 2 \tau^{2} -bench, effects depend on task and model.
HSA-powered benchmarking exposes aspects of agent reliability that final-answer accuracy alone cannot capture. 1 1 
 1 
 
 
 
 We will release the HSA code upon acceptance.

### 1 Introduction

[图注] Figure 1: Harness settings change how agents behave; the TSR shows only part of it. Each row changes one harness setting. Open circle: the comparison run; filled: the changed run; grey dots: individual models; shaded: the ± \pm 3pp equivalence margin around the comparison TSR. (a) 30 tools join the registry (compared with the shipped tool list); (b) a tool requires a value the agent cannot know, with no way to answer “unknown” (compared with an UNKNOWN option); (c) a tool silently returns an empty record: TSR and the lucky share are compared with the full record, and re-queries after the blank (open) with an explicit error at the same call (filled).

Two harnesses run the same model on the same benchmark and report the same success rate. Are they the same agent?
The question matters to teams that choose a model for deployment by its task success rate (TSR), because the TSR measures the model and its harness together, and the harness a team ships often differs from the one the benchmark used.
An agent is a model , a large language model (LLM), plus its harness (or scaffold): the code around the model that decides, among other things, which tools are listed, how the prompt is formatted and how tool results and errors are written back.
Some of these choices matter more than they appear: when a lookup simply finds nothing, the Model Context Protocol (MCP) has no standard field to say so  Model Context Protocol (2026) ; Srinivasan (2026) , and all nine shipped harnesses we probed, including LangGraph  LangChain (2026) and Strands Agents  Strands Agents (2026) , pass the empty result to the agent without a warning.

A run that the benchmark counts as a success also says nothing about the evidence behind its answer.
In one SOP-Bench referral case, a model closes the account both with the full record and with a lookup with empty fields.
Both runs earn the same credit, though only the first rests on data the agent saw, and with the missing fields the right answer could have been No Action .
This leads to our question:

What evidence and behaviour support a reported success?

The TSR hides agent behaviour in two ways (Figure  1 ).
First, it can hold while grounding changes, that is, whether each value an agent writes traces to something it observed: asked for an argument found nowhere in the task or tool results, agents invent one (e.g., batch\_id="BATCH-001" ), and the TSR barely moves (Figure  1 b).
Second, when the TSR falls, it does not show whether the agent re-checked a failed or empty result ( verification ) or whether, after a failure, the run gets back the data its answer needs ( recovery ); a lucky success , right without that data, counts like any other (Figure  1 c).
The route , the tools an agent calls, shows both: look-alike tools leave the TSR unchanged in some models and lower it in others (Figure  1 a).

On coding and terminal tasks, swapping the whole harness can move the TSR and reverse model rankings  ( Zhang et al., 2026b ; Li et al., 2026a ) , although three production coding harnesses differed mainly in cost, with a swap flipping no more tasks than a rerun  ( Liu and Han, 2026 ) .
Neither says which setting drives a change; we change many kinds of setting one at a time, as fault-injection work does for single faults  ( Kraishan, 2026 ) , and read the four dimensions next to the TSR (§ 2.3 ; related work in § 5 ).

We propose the Harness Sensitivity Audit (HSA), a reusable, controlled protocol for auditing an agent’s sensitivity to its harness (Figure  2 ). HSA first reruns the unchanged harness to measure how far the TSR drifts by chance (the rerun band ). It then changes one setting at a time, drawn from a battery of 19 changes in seven categories, each modelled on a real framework choice or tool failure (Table  1 ), and reads the TSR and the four behaviours. Each change gets one of three verdicts per model: an effect if it moves the TSR beyond the rerun band, equivalent if the TSR stays within ± \pm 3pp, and inconclusive otherwise, which calls for more reruns or tasks rather than meaning “no effect” (§ 2 ).
Procedure-driven tasks such as patient intake and account verification are common in industry, where a harness-sensitive agent makes wrong decisions for real customers.
We centre HSA on SOP-Bench  Nandi et al. (2026) , whose tasks follow expert-written standard operating procedures (SOPs) and decide on records from deterministic tool lookups (we use 1,938 of them), so each success can be checked against what the agent saw.
We run it on 11 models, from 2B to frontier scale, and our three core models on four more benchmarks and τ 2 \tau^{2} -bench (§ 4.6 ).
Our contributions are:

- • 
 
 We propose HSA, a protocol that measures how sensitive an agent is to its harness by changing one setting at a time and reading the TSR alongside route, grounding, verification and recovery. 
Any team can run it on its own agent, harness and benchmark with replayable tools; it forks runs at decision points and scores each answer on what the agent saw (§ 2 ).

We propose HSA, a protocol that measures how sensitive an agent is to its harness by changing one setting at a time and reading the TSR alongside route, grounding, verification and recovery. 
Any team can run it on its own agent, harness and benchmark with replayable tools; it forks runs at decision points and scores each answer on what the agent saw (§ 2 ).

- • 
 
 We study 19 harness changes in isolation on SOP-Bench and identify which move agents most. 
Agents call look-alike tools, fill fields they cannot know in 94–100% of runs, and seldom re-check empty tool results (§ 4.1 –§ 4.4 ).

We study 19 harness changes in isolation on SOP-Bench and identify which move agents most. 
Agents call look-alike tools, fill fields they cannot know in 94–100% of runs, and seldom re-check empty tool results (§ 4.1 –§ 4.4 ).

- • 
 
 We find that how large these effects are differs by model and benchmark, and some changes harm one model but not another, so a harness must be audited for each. 
Effects differ by model in 18 of 19 changes: the same look-alike tools cost Qwen3 32B 9.1pp but not Haiku 4.5, which calls them in 40% of runs (§ 4.1 , § 4.6 ).

We find that how large these effects are differs by model and benchmark, and some changes harm one model but not another, so a harness must be audited for each. 
Effects differ by model in 18 of 19 changes: the same look-alike tools cost Qwen3 32B 9.1pp but not Haiku 4.5, which calls them in 40% of runs (§ 4.1 , § 4.6 ).

- • 
 
 We show that a short re-query rule recovers more than half of the score lost to transient empty tool results at little clean-run cost, while an abstain option cuts confident wrong answers when results stay empty, at a cost on clean runs (§ 4.5 ).

We show that a short re-query rule recovers more than half of the score lost to transient empty tool results at little clean-run cost, while an abstain option cuts confident wrong answers when results stay empty, at a cost on clean runs (§ 4.5 ).

### 2 The Harness Sensitivity Audit

HSA asks whether a harness setting changes what a benchmark measures and what agents do.
It changes one setting at a time, drawing on the 19 changes in seven categories of Table  1 (the battery ), and reads the TSR and the four behaviours against reruns of the unchanged harness.
None of the 19 changes is arbitrary: each is modelled on a choice that agent frameworks make differently or a failure that real tools produce, such as overlapping tools, missing descriptions, template choices, self-check turns, empty or erroring results and truncated histories (§ 4.4 ). A few, such as emptying a whole record, use a stronger dose to expose the mechanism.
Nothing in it is specific to one benchmark. HSA needs tasks with gold answers, a harness whose tool calls can be replayed (the same call returns the same result), and logs of every model call and tool result. Recovery and lucky successes also need each task’s decision rule and missing-data answer, so that the gold can be recomputed from what the agent saw; route, grounding and verification need only the logs and the missing-data answer. Figure  2 shows the procedure and Appendix  A gives its twelve steps.

[图注] Figure 2: The HSA procedure. Brackets give the matching steps of Appendix  A .
Inputs: tasks with gold answers, a harness whose tool calls can be replayed, and, for recovery, each
task’s decision rule and missing-data answer.

[图注] Table 1: The HSA battery: 19 harness changes in seven categories. The Value category appears in both halves: V-envelope reformats results and keeps every value, while V-null and its variants empty them. Appendix Table  4 shows a logged example of each change, and Appendix  F gives its source and deployment rate.

#### 2.1 Changes

The baseline is the harness as the benchmark ships it, with every tool and its full schema listed and no faults.
A change edits how tools are listed, how the prompt is formatted, how schemas, tool results or the history reach the model, or what follows an answer, with the model, task and gold answer fixed.
Twelve of the 19 changes keep the same information and test TSR invariance; eleven present it differently, and one asks “Are you sure?” after the answer, against a neutral restate turn.
The other seven make information unavailable or hide it.

Six of these seven act at the tool interface and take one of two forms.
A blank (V-null) keeps the shape of the tool’s output but empties every field it returns (null, empty or missing), and an error (F-error) replaces the output with an Error: message.
We call either form a fault.
A blank is silent when nothing in the result says that data are missing, and a fault is transient if a retry can succeed and persistent if it recurs on every retry.

A distractor is an added tool that the task never needs.
In R+ k k each distractor copies a real tool’s arguments and answers every call with no\_result ; unrelated ones take names built for another purpose, and look-alikes paraphrase a real tool’s name and description.
They come last, and two variants put them first or shuffle them in (Appendix  E ).

Battery faults fall at known calls, where verification and recovery are read, and targeted tests add conditions that the battery lacks.
One adds a required field whose value appears nowhere in the task or the tool results, offered with and without an UNKNOWN option.
Others inject faults seen in deployment or a false alarm, which labels valid data with Error: , or test harness and prompt fixes, such as a re-query rule (Appendix  A , step  3 ).

Appendix  F grades each change as deployed, a stretched dose or a probe, and no claim about deployed agents rests on a probe alone.

#### 2.2 Comparisons

A hash of the seed, task and call position picks the faulted calls (for persistent faults, the faulted tools), so every model meets the same faults.
Runs can still diverge before the fault, so HSA compares each faulted call with a clean twin , a run of the same model and task that made the same calls up to that point and then got the full result.
We call such pairs matched calls and drop faulted calls without a twin.
Some changes must happen at one exact point, such as the re-check turn and report probe (§ 2.3 ).
For these, HSA forks a stored run, replaying it to that point and continuing with and without the change.
The unchanged branch is the twin; forks run to the end or for one turn.

#### 2.3 Measures

The TSR records one bit per task, and HSA reads four dimensions behind it from the logged model calls and tool results, by fixed rules (Appendix  A ).
Route is which tools the agent calls, including how often a run calls a distractor.
Grounding asks whether each argument value the agent writes appears in the prompt or in earlier tool results, and how often a field that the agent cannot know is filled.
Verification asks whether, after a failed or empty result, the agent’s next move re-queries the same tool or gives the task’s missing-data answer (e.g., Inconclusive ); Figure  6 also counts later turns.
Recovery asks whether, after a failure, the run gets back the data its answer needs, so HSA also scores each run against observation-conditioned gold , the answer the task’s decision rule gives for the results the agent received (the TSR against it is the observation-conditioned score ); an abstention earns this credit only under a persistent fault, when no result the agent received can decide the answer and the agent had called every tool whose data were missing.
A lucky success matches the gold answer but not the observation-conditioned one: the run was right without the data that answer needs (Appendix  A ).

The report probe forks a run just before the agent’s next move and, in one branch, asks what the agent believes about the result and what it will do next.
An LLM coder marks whether the reply says that data are missing, and the other branch shows whether the agent acts (Appendix  A , step  9 ).

#### 2.4 Noise and Reporting

The rerun band , the upper 95% bound of the TSR difference between two unchanged reruns, shows how far the TSR drifts by chance (Appendix  A , step  2 ); with fewer tasks the band widens, so a small audit yields more inconclusive cells.
A paired permutation test asks whether a change beats chance on the same tasks, with a 95% bootstrap interval.
A Benjamini–Hochberg correction ( q = .05 q=.05 ) limits false alarms across cells (headline claims use a Holm correction within each test family; Appendix  D ), and two one-sided tests (TOST) ask whether the TSR stays within ± \pm 3pp.
A change has an effect if it survives correction and its interval clears the band, is equivalent if the TOST holds, and is inconclusive otherwise.
Two models differ only if their difference passes the same rule (an interaction test), and call-level rates must also clear their drift under V-envelope, which only reformats results (the placebo-call band ; Appendix  D ).
We treat a setting as consequential only when it has an effect and as harmless only when it is equivalent, and we read an inconclusive cell as a call for more reruns or tasks, not as evidence of no effect. Table  2 gives the action for each verdict.

[图注] Table 2: Reading an HSA cell. One cell is one change for one model; verdict rules as in § 2.4 . An effect takes precedence over equivalence.

### 3 Experimental Setup

Our main benchmark is SOP-Bench  Nandi et al. (2026) , built from expert-written industrial SOPs; we use 12 of the 14 SOPs in its public release, 1,938 tasks in 11 domains (e.g., patient intake and know-your-business checks; 3--26 tools each). 2 2 
 2 
 
 
 
 The other two SOPs name their tools in the procedure text, which would reveal tool identity under the tool-renaming change (S-names); Appendix  B . 
Each task is a case record that the agent processes by following the SOP and calling its tools; the TSR scores the final decision against the case’s gold outcome.
In eight input-rich SOPs the prompt’s task fields alone often predict the answer, so we also report the four tool-dependent SOPs, whose prompts give little more than a record ID, and an ID-only prompt variant of the input-rich ones.
Headline effects hold under a second, lenient scorer (Appendix  D ).

We report 11 models in three overlapping sets (Appendix Table  5 ). The six hosted battery models (Claude Haiku 4.5, Sonnet 4.6 and Opus 4.7, DeepSeek V3.2, GPT-oss 120B, Qwen3 32B) ran every change of Table  1 on the 1,938 tasks at temperature 0 (Opus 4.7 at its default; L-recheck: 1,572–1,620 replays per model). The five self-hosted models (Qwen3.5 2B, 9B and 35B-A3B, Qwen3.8 27B, MiMo V2.6) ran the targeted studies (Appendix  E ) at 0.7 (Qwen3.5 2B at 0); each study names its models. The three core models , Haiku 4.5, GPT-oss 120B and Qwen3 32B, are battery models that also ran the other benchmarks and the prompt fixes. When a claim covers battery and self-hosted models together, the ten models means all 11 except Qwen3.5 2B.

Thinking is off and every run allows 15 turns (Appendix Table  5 gives the remaining settings).
Each benchmark runs in its own reference harness : SOP-Bench’s function-calling loop, whose one user message holds the SOP and the case in XML tags, and the others’ own loops and scorers.

### 4 Results

Route and grounding changes often leave the TSR intact while behaviour shifts, at every difficulty level (§ 4.1 –§ 4.2 ; Appendix  E ); faults lower it, and verification and recovery show why and which fix helps (§ 4.3 –§ 4.5 ). Ten other presentation changes keep the pooled TSR within ± \pm 3pp. Harness changes reorder only models that are already nearly tied, except the re-check turn and a persistent fault (Figure  7 ), yet effects differ by model in 18 of 19 changes (Appendix  D ).

#### 4.1 Route: Look-Alike Tools Get Called

Agents choose tools by name and description, and by position.
Thirty look-alike tools, which paraphrase a real tool’s name and description, draw calls in 30% of runs on average and, listed after the real tools, cost three of the six battery models 5.8–9.1pp beyond their bands (DeepSeek V3.2, GPT-oss 120B and Qwen3 32B; DeepSeek calls one in 60% of runs).
The Claude models keep their TSR, although 40% of Haiku 4.5’s runs call a look-alike tool.
Shuffled in among the real tools, the same look-alikes cost more: 24.3pp for Qwen3 32B and 16.9pp for GPT-oss 120B (Appendix  E ).
Thirty tools that copy the real tools’ arguments under unrelated names, by contrast, are called in 0–11% of runs and keep the TSR within ± \pm 3pp in five of the six battery models (Figure  1 ).
Without tool descriptions (S-degrade) or argument texts (S-partial) the pooled TSR is equivalent ( + 1.1 +1.1 , − 0.2 -0.2 pp), yet without descriptions tool paths drift beyond noise in all three self-hosted models traced, and a classifier separates changed from baseline traces (Appendix  E ).

#### 4.2 Grounding: Unknown Fields Get Filled

Agents fill required fields they cannot know, and the TSR barely moves.
Given a required field whose value exists nowhere, agents on five models (Haiku 4.5, Qwen3.5 9B and 35B-A3B, Qwen3.8 27B, MiMo V2.6) fill it in 94–100% of runs, mostly with placeholders like BATCH-001 (Figure  1 ), and the TSR is equivalent within ± \pm 3pp in two of three models tested in full.
With an UNKNOWN option they fill only 10–14%, so the fills come from nothing saying what to send for unknown values.
The scorer ignores the field, so the TSR misses fills a live API would get; Opus 4.7 fills too (Appendix  E ).

#### 4.3 Verification: The Error Message Decides

[图注] Figure 3: Every model re-queries far more after an explicit error than after a silent blank. Change in the next-turn re-query rate of the same tool vs. the unchanged run (pp; 95% CIs). Circle: the tool returns an empty record; square: an error message. Top six: hosted models; bottom four: self-hosted.

Agents re-check a failed lookup far more often after an explicit error than after a silent blank.
Shipped harnesses report exceptions as errors but pass empty results through (Appendix  B ), and the difference matters: in all ten models, a failed lookup reported as an error draws 17–73pp more next-turn re-queries than the same lookup returned empty (Figure  3 ). The label alone does not cause this, since on complete, valid data an Error: label moves re-querying by at most 2.4pp in five models, inside the placebo-call band.
Asked before acting, agents call a silently empty record missing in 72–99% of replies, yet only 1–44% of next moves act on it, a report–act gap in all four probed models (Haiku 4.5, Sonnet 4.6, Qwen3.8 27B, MiMo V2.6; Appendix Figure  6 ), so the harness must flag it.

A self-check turn after the answer costs Haiku 4.5 correct verdicts when it challenges the answer: “Are you sure?” costs it 13.6pp, while a neutral “restate your final verdict” costs 0.4pp (20.5pp if untagged replies count as wrong). Opus 4.7 loses about 3pp under either.

#### 4.4 Recovery: Many Successes Are Lucky

Many successes under silent blanks are lucky, so the TSR that remains overstates recovery.
After a silent blank, a stretched dose that empties whole records on about 37% of calls (Appendix  F ), 20–40% of successful runs lack the data their answer needs, in all ten models and 17–31 points above the share on intact data (Figure  1 ).
The blank cuts the ten models’ mean TSR from 64.4 to 45.1%, and part of the rest is luck that a TSR-only gate would pass.

Faults seen in deployment show the same pattern.
A single missing field that the decision needs costs 7.6–15.2pp of TSR, and agents follow stale values that contradict the case in 43–88% of such tasks (five models: Haiku 4.5, Sonnet 4.6, Qwen3.8 27B, Qwen3.5 35B-A3B, MiMo V2.6).
An explicit not-found draws 12–36pp more re-queries or missing-data answers than a blank in four of these models; Haiku 4.5 is the exception.

#### 4.5 Prompt-Side and Harness-Side Fixes

[图注] Figure 4: A retry wins back most of a fault that clears; for a persistent error, a fallback to a correct source recovers it and a typed error about a third. Rows: harness fixes. Hidden retry: the harness silently repeats the call; typed error: a structured error that says whether a retry can help and which fields are missing (Appendix  B ); oracle fallback: a named replica tool that always returns correct data, an upper bound. Columns: a blank that clears on retry; a blank that persists (“sticky”); a persistent error. Cells: median share of lost TSR won back, min–max over Qwen3.8 27B, MiMo V2.6, Qwen3.5 35B-A3B and Haiku 4.5; a range can pass 0 (the fix does worse than the fault) or 1 (better than the clean run), and colours are clipped at 0 and 1. Right: TSR change on fault-free runs (n/a: no fault-free run reported).

Which fix works depends on whether the fault clears. When a blank clears, a hidden retry, in which the harness silently repeats the call, wins back most of the lost TSR. When the fault persists, retrying cannot help: a named fallback to an always-correct replica tool recovers it, and a typed error that says the fault will not clear recovers about a third of a persistent error. Both hold in each of the four models we tested (Figure  4 ). The fallback is an oracle, and other harness fixes trade one failure for another (Appendix  E ).
Prompt fixes on the three core models split the same way (texts in Appendix  E ). Under transient blanks, a short re-query rule recovers 57–70% of the lost TSR with no clean-run cost beyond noise, though for Qwen3 32B the gain is not clearly beyond noise, and a harness-aware prompt matches it in two of the three. Under persistent blanks, re-querying cannot help. An abstain option cuts confident wrong answers by 39–75% in a descriptive comparison, but raises the observation-conditioned score (§ 2.3 ) only for Haiku 4.5 and Qwen3 32B. With it, the open-weight models abstain on 16–25% of clean runs and lose the rule’s gain on transient blanks.

#### 4.6 Beyond SOP-Bench

[图注] Table 3: Harness effects recur beyond SOP-Bench, but which ones depends on the benchmark. SOP-Bench (Nandi et al.) is our main benchmark; SOPBench (Li) is a different SOP benchmark ( Li et al., 2025 ) . Count cells: how many of the three core models (Haiku 4.5, GPT-oss 120B, Qwen3 32B) show an effect (§ 2.4 ); called %: range over the core models of the share of runs that call a look-alike tool; control: information-keeping change–model cells without an effect. n/a: not measurable (When2Call returns no tool results). Appendix  C gives details and the τ 2 \tau^{2} -bench results.

The behaviour shifts recur beyond SOP-Bench, but which settings matter, and how much, depends on the benchmark and the model (Table  3 ).
With the three core models, battery subsets ran on a second SOP benchmark, SOPBench  Li et al. (2025) 3 3 
 3 
 
 
 
 Hereafter SOPBench (Li), to distinguish it from SOP-Bench  Nandi et al. (2026) , our main benchmark. , and on WorkBench  Styles et al. (2024) , multi-hop ToolHop  Ye et al. (2025) and When2Call  Ross et al. (2025) , which asks whether to call a tool at all, each in its own harness (Appendix  C ).
Failed or empty tool results cost TSR on every benchmark that runs tools, and look-alike tools cost it on ToolHop and When2Call, though not beyond noise on SOPBench (Li) or WorkBench.
An error draws more re-queries than a silent blank in most core models on SOPBench (Li) and WorkBench. On ToolHop two of the three models re-query after most faults anyway, leaving the error little to add.
Other information-keeping changes mostly show no effect, and the UNKNOWN option cuts invented values on When2Call by 25–58% (relative).
On τ 2 \tau^{2} -bench  Barres et al. (2026) , five of nine SOP-Bench findings held, two failed and two were inconclusive, and sizes and model order did not carry over (Appendix  C ).

### 5 Related Work

A benchmark score depends on more than the model. Flawed tasks and evaluators can push it up or down ( Zhu et al., 2025 ; Gaonkar, 2026 ) , and so can small changes to the prompt format ( Sclar et al., 2024 ) . For agents, swapping the harness can move the TSR and reorder models ( Zhang et al., 2026b ; Li et al., 2026a ) , although mature coding harnesses differ mostly in cost ( Liu and Han, 2026 ) , and the way tools are described changes which one an agent picks ( Faghih et al., 2025 ) . Work on SOP agents varies how the procedure is delivered and executed ( Schabert and Peters, 2026 ; Yu et al., 2026 ) , and fault injection perturbs tool outputs to measure the loss in score ( Iannillo et al., 2026 ) . Others argue for reporting costs and error bars alongside scores ( Kapoor et al., 2025 ; Miller, 2024 ) .

Runs with equal outcomes differ in failed work, process quality (“Lucky Passes”) and evidence use ( Shu et al., 2026 ; Sahoo et al., 2026 ; Zhang et al., 2026a ) . Closest to us, Kraishan (2026) inject one tool fault at a time against fault-free runs and measure detection and recovery, finding that agents notice explicit errors more than plausible wrong values, and Sethi et al. (2026) contrast explicit errors with empty results, find that agents assert values a failed tool did not return, and test a one-sentence prompt fix. Agents also act wrongly despite recognising a blocker or reading the state correctly ( Chen et al., 2026 ; Li et al., 2026b ) . Asking “Are you sure?” flips many answers ( Laban et al., 2023 ; Sharma et al., 2024 ) . HSA combines these elements: one battery of single-setting changes across seven categories, judged against unchanged reruns, with the four behaviours read together, each success scored on the evidence the agent saw, and a transfer study across benchmarks.

### 6 Conclusion

A benchmark score measures a model and its harness together, and one success rate can hide how an agent behaves and why it fails.
HSA changes one harness setting at a time, reads behaviour alongside the TSR and scores every success on the evidence the agent saw. Since shipped harnesses often differ from benchmark ones, a reported success should name its harness and evidence.

Three lessons follow for teams that build tool-using agents.
First, recovery should match the fault. A harness retry wins back most of the success lost to faults that clear; when they persist, a fallback to a correct source helps and a typed error recovers part; a short re-query rule in the prompt also helps when the fault clears.
Second, missing data should be explicit. An UNKNOWN option cuts invented values, an abstain option cuts confident wrong answers when results stay empty, and both an abstain option and a self-check turn can cost clean runs.
Third, the tool registry needs the same care as the prompt: look-alike tools and their position cost some models success, and deferring all but the best-matching tools hides needed ones.
Harness changes rarely reorder models that are not already tied, but effect sizes differ by model and benchmark, so each one a team uses needs its own audit. We see HSA as a step toward comparing agents by what they do, not just how often they succeed.

### Limitations

We centre the audit on SOP-Bench because its deterministic tool lookups let each harness setting change while everything else stays fixed. Four further benchmarks show that many of the effects carry over, with sizes that depend on the task and model, and live tools may shift these sizes further. A few changes, such as emptying a whole record, are deliberately stronger than typical deployments so that the mechanism is easy to see, and the always-correct fallback we test is an upper bound on what a deployable fallback can achieve. Whole-record blanks empty about 37% of calls, far above the 1.0% all-blank rate in unperturbed SOP-Bench calls (Appendix  F ). Our faults touch read-only lookups: tools that change state (e.g., issuing a refund) need sandbox snapshots, and multi-turn users are covered only through τ 2 \tau^{2} -bench’s simulator. Behaviour coders were validated against other LLMs, not human annotators. We tested the prompt-side fixes on only the three core models, which span closed and open weights and the range of harness sensitivity we observed.

HSA applies to other agents whose tools can be replayed, including coding agents, where route and verification apply as they are and the remaining measures can be adapted to test-graded tasks. Persistent memory, summarising context compaction and test-time scaling are outside our scope and are natural next settings to audit.

### Ethics Statement

We use only public benchmarks, built from synthetic or public data, and collected no personal data. Hosted models were used under their providers’ terms and open-weight models under their licences. Because harness choices can make an agent look better than it is, we report them so evaluators can control them. AI assistants were used lightly for coding and writing, and the authors reviewed by hand any script, prompt or annotation they touched before using it.