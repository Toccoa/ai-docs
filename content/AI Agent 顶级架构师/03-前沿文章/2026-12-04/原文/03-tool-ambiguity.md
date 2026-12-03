# 原文存档｜On Tool Use and Selection Under Ambiguity

> 来源：arXiv 2612.03203　｜　日期：2026-12-02
> 原文链接：https://arxiv.org/abs/2612.03203
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Large Language Models (LLMs) saturate tool-use benchmarks, and everyday use is now commonplace.
However, some practical frustrations remain: For tools with sparse documentation or undocumented tacit knowledge, performance lags.
We hypothesize that models fully leverage the provided tool documentation, and that gaps in performance, even in difficult environments, correspond exactly to the missing information. Using simple data-retrieval settings, we introduce tool calling tasks where critical information is removed from the tool documentation, allowing us to form expected ceilings of model performance and to quantify when automatic documentation exploration methods successfully recover this information.
Supporting our hypothesis, (1) frontier LLMs perform near this ceiling at different levels of ambiguity.
Against it, (2) more complex functions impair performance even when documented, and models sometimes ignore documented parameter constraints.
The exploration result is mixed: (3) frontier models can recover missing documentation, but only with high reasoning effort.

### 1 Introduction

Language models now ubiquitously use tools like web APIs, document retrieval, or code execution.
Frontier models perform well on function calling and tool use centered benchmarks: GLM-5.2 (max) scores 99.1% on τ2^{2} bench, Opus-4.5 scores a 77.47% on BFCLv4.11
 1
 
 
 
 
 
 
 
 See
§ E for experiments and discussion on the performance ceiling in BFCL.
However, recent work questions whether the assumptions in these benchmarks apply to real world scenarios, and study methods for refining poorly documented tools (Qu et al., 2025; Ye et al., 2024; Hallinan et al., 2026; Li et al., 2026).
Our work argues that models
are highly capable at tool-calling and we hypothesize that LLM tool-selection performance is largely bounded by the quality of the documentation:

Figure 1: 
LLM performance (gpt-5.6-luna) on ambiguous toolsets, paired with improvements due to document exploration and refinement.
The orange lines are the heuristic ceiling at each level, given the ambiguous documentation.
Solid bars are zero-shot accuracy; the hatched blocks stack the gain from the REPL agent’s documentation refinement (light), and further gain from exploration with high reasoning (dark).33
 3
 
 
 
 
 
 
 
 This figure reports tool selection accuracy from several runs, so it is not directly comparable to any one table.

This hypothesis drives our experimental design, which tests LLMs in controlled settings where proper tool use is necessary for task success.
It is a strong claim, but it largely holds in our experiments, with the exceptions stemming from models’ default behaviors rather than a lack of capability.

#### Contributions

We introduce a framework for generating tools, databases, and queries to evaluate language model capabilities on tool use, tool selection, and tool documentation refinement under controlled levels of ambiguity.
In support of our hypothesis, (1) models make informed decisions under ambiguous tool documentation, performing up to a heuristic ceiling (§ 4.1).
Against it, (2) complex parameter constraints make tools harder to call even when documented, and LLMs sometimes ignore documented constraints (§ 4.2).
The exploration result is mixed: (3) with tools that reveal their underlying data, high reasoning effort, and code execution, frontier models recover missing documentation, but under lower reasoning settings even the best models struggle (§ 5).

### 2 Related Work

#### Tool Ambiguity.

RoTBench (Ye et al., 2024) also injects noise into tool APIs, testing tool calling under low-level noise at the character and word-level.
Li et al. (2026) find that ambiguous tool descriptions and instructions lead to tool mis-selection and invocation.
They improve tool-calling by, in tandem, iteratively improving instructions and per-tool schema descriptions.
Our work, comparatively, focuses on how models perform when necessary semantic information is missing from documentation.
Section 5, in particular, investigates the extent to which basic strategies can address these issues.

#### Tool Refinement Methods.

Previous refinement strategies either do not explore the tools, i.e. EasyTool (Yuan et al., 2025), or are very structured in the exploration and refinement process.
DRAFT (Qu et al., 2025) iteratively passes through stages of exploration, analysis, and rewriting for one tool at a time.
Play2Prompt (Fang et al., 2025) first runs an exploration phase, and then generates rewrite candidates, which it scores using tool-call data collected in the exploration phase.
ToolObserver (Hallinan et al., 2026) likewise refines documentation in phases either in offline or online settings with training data, where the trace of a ReAcT agent along with the correctness label are used together by an Editor agent to improve the documentation. In our refinement experiments, we assume that training data is scarce; if, for example, proper tool use is already documented, then the task of uncovering that use from exploration is simple.
Kumar (2026) reports that using few-shot prompting is effective for both open-source and proprietary models, whereas documentation has a real but lesser impact.
Our results are similar, but focus on documentation and refinement as it is often the case that useful few-shot examples are not available.

### 3 Datasets

We generate the tool-use environments synthetically, allowing control over their difficulty and complexity.
Each dataset pairs a database with data-retrieval tools built from its schema, each accessing a different part of it.
Because the tools are generated, models cannot know from training which tool holds the answer and must rely on the tools’ documentation or exploration.
We evaluate models on tool selection: finding the correct tool for a query, and tool calling: calling it correctly.

#### Definition

A dataset includes a tool-set 𝒯T with n=8n=8 tools and test queries 𝒬Q with a complete annotation for tool selection and tool use.
The toolsets simulate a setup where a RAG-agent pre-selects groups of similar tools.
The annotation for each query qj∈𝒬q_{j}Q comprises the correct tool tj∈𝒯t_{j}T, its correct (typed) parameters XjX_{j}, and the final correct answer tj​(Xj)t_{j}(X_{j}).

| Query. I’m screening the high-frequency Census Bureau series and want to …. Looking only at not seasonally adjusted series reported in index units or percentage rates, and flagged as volatile, how many series are there? |
| Low
 
count_not_seasonally_adjusted_series(source_channel, variance_level, …)
 
"Count series limited to those with seasonal adjustment set to Not Seasonally Adjusted. Returns: series object" |
| High
 
count_unadjusted_index_and_pct_rate_series(source_channel, variance_level, …)
 
"Count series that are not seasonally adjusted and have a unit type of index or pct_rate. Returns: Returns the number of matching series records." |
Figure 2: Example question from the FRED dataset and its gold tool at Low and High disclosure. Each constraint in the query is highlighted in one colour, which marks the same constraint wherever the tool’s documentation states it; Low states one of the three constraints and High two. App. Figure 9 shows a Zoo example.

#### Databases

We use two simple databases.
First, Zoo: Synthetic data covering the animals and enclosures at a set of zoos (App. Figure 9).
Second, FRED: Downloaded subset of the financial timeseries dataset (Federal Reserve Economic Data, https://fred.stlouisfed.org/, Figure 2).
Each database is a set of records with values like location (for Zoo) and date (for FRED).
We partition each database with constraints over the database schema, emulating real-world scenarios where many similar tools each access different underlying datasets.

#### Tool Construction

We build a pipeline of algorithmic steps and language model calls that creates tool sets with controllably ambiguous documentation (details in § C).
Given a basic operation template (Primitives: count, aggregate, update, delete) or a more complex function interface (Interfaces), a language model generates a tool implementing it over a given database.
For each operation, we generate one tool per partition.
For each tool, a random subset of its partition’s constraints is hidden, and a second language model pass documents the rest.
Each constraint is independently disclosed with probability p=0.25p=0.25 at Low and p=0.55p=0.55 at High, so Low is harder.
Full discloses every constraint, is built from a fixed template, and serves as a reference.
We refer to this as the toolset’s disclosure level.
See App. Table 3 for dataset statistics.

Figure 3: Tool selection accuracy vs. the heuristic, models grouped into thirds by mean gap over disclosure levels. Marks report the grouped models’ mean score; ranges, 95% intervals; colors, share of the heuristic’s accuracy.

### 4 Tool Selection and Use

Here, we study how language models handle ambiguity due to poor documentation.
First, we compare model accuracy with an informed heuristic which selects the tool that best matches the query description.
Second, we study how tool interface complexity impacts performance under ambiguity.

#### 4.1 Tool Selection

#### 4.1.1 Experiment

#### Setup

For an expected performance ceiling, we use a heuristic: randomly choose among tools with the most matching constraints between the query and documentation, excluding tools that contradict the query. (§ C.2 proves when this is optimal.) In Figure 3, the gray band holds 95% of the heuristic’s scores; the dashed line is the expectation.

Each problem presents the available tools, problem and domain context, and the task query.
The model’s task is to select the correct tool (selection accuracy) and call it correctly (answer accuracy).
To diversify the data, each question comes from its own seeded tool set.
We use three fixed disclosure levels: Low, High, and Full, which shows complete documentation, each asking the same 800 questions (100 per domain and operation).
To test the heuristic beyond these fixed levels, we also draw ten disclosure levels, one uniformly in each tenth of 0.05–0.95, with 200 questions per level, registering the levels, questions, and the heuristic’s predicted score before any LLM call.

Our default testing strategy is ZeroShot (across all models). On a subset of the models, to balance costs, we additionally sweep using FewShot examples and reasoning effort levels.

#### Results

First, we look broadly at how close language models come to the heuristic ceiling.
In Figure 3, the top third’s mean score reaches at least 95% of the heuristic’s accuracy at 9 of 13 disclosure levels and never falls below 90%; weaker models fall further below the heuristic line.
At Low and High, testing the paired per-question difference Miller (2024) from the heuristic (App. Table 6), 10 of 15 models are statistically tied with the heuristic at Low, but none are at High, where the closest, gpt-6-astra, is 2.8 points below (95% CI −5.0-5.0 to −0.6-0.6).
Our best explanation is that departing from the heuristic costs more at High than at Low.
At both levels, models deviate from the heuristic at similar rates (about 12%12\% of predictions fall outside the top-matching group; App. Figures 13 and 12).
However, at High that group is usually a single (often correct) tool.
When they deviate, mostly in FRED at Low, models pass over general-looking tools for ones that look specific but restrict the relevant field to the wrong value.
Across all disclosure levels, the top models are near or at the heuristic ceiling, supporting our hypothesis.

#### 4.1.2 Analysis

This analysis uses the Low and High disclosure levels and reports two followup analyses.

#### Reasoning effort

Reasoning effort largely does not change frontier model performance. The exceptions are in answer accuracy. gpt-6-astra scores about 5 points lower with high effort than with low. gpt-5.4 and gpt-5.6-luna score higher with high effort than with none: about 6 points at Low disclosure and 10 at High, while their selection accuracy changes by at most 4 points (App. Figure 15, Table 7). Without reasoning, these two models pick the right tool about as often, but fill in its documented parameters wrongly more often.

#### Few-shot examples

Examples can provide information documentation left out, raising the performance ceiling.
As in Kumar (2026), adding examples helped every tested model: with an example for every tool, gpt-5.6-sol goes from 43.1% to 91.0% at Low and from 67.6% to 94.9% at High (App. Table 8, Table 9).
Only the top models improve when the correct tool had no example (App. Figure 16).
Also, if we generously assume that each example reveals every constraint of its gold tool, the raised bound is not tight: gpt-5.6-sol is 12.2 points below it with examples for half the tools and 9.0 points below with an example for every tool (App. Table 9). While this is effective, supporting our hypothesis, finding few-shot examples that cover the missing information is difficult in practice, leaving a practical performance gap.

#### 4.2 Tool Interface Complexity

This section asks how tool parameter complexity impacts tool use performance.

#### 4.2.1 Experiment

Here, we evaluate tool calling.
Each problem provides one tool with varying levels of documentation and context, and the model must call it correctly.

#### Dataset

We use a similar process as in § 3 for constructing the datasets here, Interfaces, but instead of basic operations, we leverage the scaffolding from functions used in real APIs.
Martin-Lopez et al. (2019); Martin-Lopez et al. (2022) formalize inter-parameter dependencies of online API functions. We map (§ C) their annotations onto functions that operate over our databases,
which allows us to test data retrieval tools with different parameter complexity levels.

| Query. Find series from the listed reporting source.
 
reporting_source: Treasury Department
 
+ first_obs_year: 1694 Auxiliary Fact: legal; same answer
 
+ series_span_years: 40.5 Mutual Excl. Pair: breaks the rule |
| Tool at Full
 
compute_series_metrics(reporting_source, series_span_years, …)
 
"Compute custom series metrics based on the bespoke logic defined for this tool. Returns: Returns the results of the bespoke series computation. Provide only one primary search mode: units, unit_type, volatility, reporting_source, series_span_years, or the combination of first_obs_year and last_updated. If freq_bucket is 'high_freq', then include either series_span_years or both first_obs_year and last_updated. Value domains: reporting_source ∈ {Treasury Department, Federal Reserve Board, …} …" |
Figure 4: Example question from Interfaces (§ 4.2), shown with its constraints (highlighted); the Constraints Hidden setting removes them.

#### Experimental Design

A risk in this experiment is that the query leaks which parameters to use, the crux of this task.
So the queries are generic: they state what is wanted (“Find series from the listed reporting source”) but never a parameter name or value.
The values are given separately, as an alphabetically sorted list of “facts”, each a parameter name and a value the model may send, such as “reporting_source: Treasury Department” in Figure 4.
The model must then answer the query while satisfying the tool’s parameter constraints stated in the documentation, which we partially hide.

Some tools have mutually exclusive parameters, which cannot be used together.
In Figure 4, the first highlighted rule (“Provide only one primary search mode”) makes reporting_source and series_span_years such a pair.
For each such pair, we create a counterfactual pair of tasks, one asking for each parameter.
The remaining cases (single signal) serve as a control.

We vary two conditions.
First, the tool’s documentation shows or hides its constraints (Figure 4).44
 4
 
 
 
 
 
 
 
 We evaluate more documentation levels in App. Figure 17.
Second, the facts the query lists: only the fact it needs (Original); that fact plus one the tool accepts, which changes the answer for some questions (Auxiliary Fact); or that fact plus the other parameter of the mutually exclusive pair, which breaks the rule if both are sent (Mutual Excl. Facts).
We test ZeroShot agents using gpt-5.4.

| Constraints
shown |
| Constraints
hidden |
| Accuracy (%), gpt-5.4 |
| with a mutually exclusive pair |
| Original |
| 100 |
| ± 0 |
| 93 |
| ± 3 |
| Auxiliary Fact |
| 87 |
| ± 5 |
| 79 |
| ± 6 |
| Mutual Excl. Facts |
| 60 |
| ± 6 |
| 1 |
| ± 1 |
| without one (single signal) |
| Original |
| 92 |
| ± 4 |
| 90 |
| ± 4 |
| Auxiliary Fact |
| 64 |
| ± 10 |
| 56 |
| ± 10 |
| Change in accuracy (points), gpt-5.4 |
| Constraints, per doubling |
| holding the design |
| −-3.1 |
| (0.026) |
| −-4.3 |
| (0.019) |
| + mutual excl. |
| −-3.0 |
| (0.025) |
| −-4.4 |
| (0.013) |
| Tree depth, per extra level |
| holding the design |
| −-5.6 |
| (0.002) |
| −-5.7 |
| (0.006) |
| + mutual excl. |
| −-5.8 |
| (0.003) |
| −-7.1 |
| (<<0.001) |
Table 1: Tool calling on Interfaces. Top: accuracy with the constraints shown or hidden, by the fact the query adds (± its standard error). Bottom: accuracy change per unit of each complexity measure (pp in brackets; bold: p<0.05p<0.05 after Holm correction; App. § D.2.1).

#### Complexity measures

We describe each function by the count and tree structure of the parameter constraints.
Counts range from 1 to 19.
Tree structure is the depth of the function’s most deeply nested constraint. See count distributions of each measure across our datasets in App. Figure 19.
Because complexity varies only between functions, not between questions, we test each measure with a permutation test, asking how often chance matches the real link to accuracy (§ D.2.1).

#### Results

Hiding the constraints matters little unless the query offers both sides of a mutually exclusive pair (60% vs. 1%; Table 1; App. Tables 11 and 10). Models over-supply arguments during tool calling consistently, leading to errors with mutually exclusive constraints. With a privileged prompt that states some parameters cannot be used together, accuracy rises from 60% to 95% with constraints shown and from 1% to 91% with them hidden (App. § D.3); as in exploration (§ 5), knowing what issue is present helps recover most of the gap.

Functions with deeper constraint trees are answered correctly less often whether or not the constraints are shown; functions with more constraints lose accuracy too, but after the Holm correction, this is only significant when the constraints are hidden (Table 1).55
 5
 
 
 
 
 
 
 
 Further results, analysis and tests in § D.2.1.
This result complicates the overall picture, running counter to our hypothesis: models’ ability to use tools is impaired by tool complexity, suggesting that both increased model capability and better tool design remain important.

### 5 Tool Documentation Refinement

Next, we investigate the task of refining documentation (refinement), which can overcome the information limits imposed by poor documentation.
Given access to a tool API, a tool-calling LLM can perform this task with little human intervention by first exploring the API, and then refining documentation based on the findings of that exploration, as shown in Figure 5.
We evaluate refinement offline, caching refined documentation and rerunning the zero-shot benchmark, as a deployed system would.
An online system could do this all in one step, replacing the zero-shot system with a ReAct loop Yao et al. (2022) that explores the tools for each task before committing to a final call.

| 1. Disclosed tool
 
def count_animal_records(gender: str, source_kind: str, state: str, …) -> dict:
 
"""Counts animal records in the system. Use this operation to get the number of animal entries.""" |
| 2. Explore
 
count_animal_records() # →arrow 10 matched
 
{sex: Female, status: Healthy, origin: Captive Born}
 
{sex: Unknown, status: Pregnant, origin: Captive Born}, 
 
…
 
count_animal_records(state=‘‘Captive Born’’) # →arrow 10 matched |
| 3. Refined tool
 
def count_female_unknown_captive_born_animals(sex: str, status: str, origin_type: str, …) -> dict:
 
"""Counts female or unknown sex animal records in Healthy, or Pregnant status when origin_type is Captive Born. Returns the matched count.""" |
Figure 5: Exploration Given a disclosed tool with hidden constraints, the agent calls the tool, infers missing constraints, and updates the documentation to express them. Example is from the low zoo dataset.

#### Refinement requires evidence.

refinement can only account for what information is revealed by tool responses.
E.g., for the tool count_male_animals, the returned integer count is
unlikely to be sufficient to infer if the tool functions under undocumented constraints. As we do not already know how many Male records are in the database, these integers provide little evidence.
Only minor refinements are then feasible, like documenting errors, or refining parameter names.
We present results showing that refinement fails in this setting in § D.4.
This is in conflict with prior work that suggests refinement improves tool-calling results (Qu et al., 2025; Hallinan et al., 2026; Wu et al., 2026, inter alia), and which thus likely contained tools that leak more information than those that we have implemented.

To leak information about the underlying data retrieval, we return the records in addition to the result of a tool’s operation.
If LLMs had access to the underlying database, this task would be much easier, but this is often unrealistic: database access is restricted behind an API for security reasons.
Instead, tools in this experiment return both the normal response (e.g. the count) and a field containing the records over which that response was computed.
This lets agents call tools strategically to accumulate evidence from the database, and observe systematic constraints in a tool’s behavior.

The main goal then is to reveal the underlying behavior of a tool (constrained by which partition of a database it can access), and surface that behavior in the documentation.
We identify three major challenges that a refinement system must overcome in our benchmark: (I)
Clean and fully-disclosed documentation updates require cross-tool reasoning (II)
Revealing hidden partition constraints requires observing many responses, which may bloat LLM context windows (and increase costs) (III)
Better quality documentation is broad: LLMs must first identify that tools are missing information, and then infer what that is and document it (i.e. you don’t know what you don’t know).

#### 5.1 Documentation refinement agents

First, we implement LLM-based documentation refinement baselines from the literature: DRAFT Qu et al. (2025), and ToolObserver Hallinan et al. (2026).
We implement each to be faithful to the original work – see § 2 for a brief summary of each system.
For all systems we compare here, we set a tool-call budget: the total number of tool-calls the agent can make to our API.
Then, we implement two agents that differ from prior work.
Each exploration run is over a single toolset.

#### Free

The free agent receives all tools in-context and explores by batching multiple tool-calls over potentially many turns, with every tool call and response kept in context.
This differs from the DRAFT system that only accesses one tool at a time, and resets context between tool refinements.
Our agent should ideally address challenge (I).
This also removes the structure, allowing an LLM to flexibly choose which tool to call when, and when to finish exploring.
To bound context on large responses, we truncate each response to tt records—a hyperparameter that we set, which addresses the practical challenge (II), but may introduce new challenges by constraining the evidence available to the agent.
The agent is given an update_documentation tool, allowing it to make documentation refinements iteratively as it explores, which further removes structure.
This means the agent can continue making exploratory tool-calls using the updated documentation.

#### REPL agents

Crucially, we expect long contexts to be difficult, and we observe that reasoning across responses simplifies after response data is aggregated.
Code-as-action agents Wang et al. (2024) and recursive language models (Zhang et al., 2025, RLM), which interact with a python REPL, are well-suited for this exploration task.
We thus implement REPL agents, simplified RLMs, that interact with tools via a python REPL.
For consistency, we still provide all tools in-context, but here we instruct the LLM to interact with the python environment where tool responses are stored in structured objects accessible with code.
REPL agents have no truncation by default and can access the full responses from every call since responses are not input into their context unless they choose to print them.
REPL otherwise acts like the free agent, with the ability to incrementally explore and update.66
 6
 
 
 
 
 
 
 
 In § D.4 we compare against a finalization version in which agents refine documentation only after exploration.

Figure 6: Exploration results Each column sweeps one hyperparameter with the other two fixed.
Each point is one exploration per tool set. Error bars are 95% confidence intervals predicted from the variance in a subset of repeated experiments. DRAFT and ToolObserver variance is unmeasured, and we end some sweeps early as a cost-saving measure when performance appears unaffected. ToolObserver is plotted over reasoning only.

Figure 7: Answer accuracy across reasoning effort at record truncation of 5 (dashed) vs. 50 (solid). The gray dotted line represents REPL with no truncation.

#### 5.2 Results

We run all refinement agents with GPT-5.4 on each tool set, and then re-evaluate the downstream benchmark with a fixed seed in a zero-shot setup with GPT-5.6-luna, using the refined documentation.
In Figure 6 we sweep the three main hyperparameters: reasoning effort, truncation, and tool-call budget.
For one sweep, we fix the other two hyperparameters to values that have relatively low cost:
reasoning is set to None, truncation to 50 records, and tool-call budget to 40 (5 calls per tool for DRAFT).
We present answer accuracy, to capture refinements relevant both to parameter descriptions and the tool’s data ownership.
All results are averaged over both datasets and all tool sets.

#### Variance

Error bars in Figure 6 are 95% confidence intervals around mean accuracy.
These are estimated from variance over five exploration runs for a subset of experiments in Table 15.
We do not estimate variance for DRAFT or ToolObserver, which varied little over hyperparameters, but were costly.

#### Overall

DRAFT severely underperforms the other agents and the zero-shot baseline.
First, DRAFT accesses only one tool at a time (challenge I).
Second, it overparameterizes its tool-calls.
Following the original work, DRAFT writes a query with specific parameter values and extracts the call from it; in our datasets such calls return filtered responses with few records, and so little evidence about the constraints (challenge II).
Free and REPL agents, prompted to call tools loosely to learn how parameters work (among other goals), avoid this issue.
ToolObserver, which works differently and so is ablated only over reasoning, also misses the hidden constraints, staying at or below zero-shot.
§ D.5 describes ToolObserver and further experiments, including on its paper’s benchmark.
Below, we focus on REPL and free agents.
REPL is strongest in most settings.
At high reasoning it reaches 92.6% and 90.5% accuracy at high and low disclosure,
and with a large tool-call budget and no reasoning it reaches 74.7% at low, 47.2 points above zero-shot.
Part of this edge is more data: responses stay out of its context unless printed, so REPL is untruncated by default and sees far more records than the free agent.
At matched truncation the agents are closer (Figure 7), so the python environment helps by making many records cheap to hold and aggregate.
It also encourages counting across calls, a natural way to infer a hidden constraint.
The free agent, keeping every record in context, falls behind REPL at low with more reasoning or budget.

#### Reasoning

Although zero-shot evaluation is largely unaffected by reasoning effort, refinement greatly benefits from it.
Indeed the REPL agent at high reasoning is our strongest system, nearly solving the benchmark with the default tool-call budget.
Free has a similarly large boost in performance, but at low disclosure clearly falls below REPL when reasoning is turned on.

We additionally benchmark a privileged version of these agents, where the prompt explicitly tells the agent that each tool has explicit filters constraining the records it returns, which may be hidden in the documentation, and that the goal is to document them (App. Figure 25).
This addresses challenge (III).
The results of this experiment (presented in § D.4) show an increase in the performance of the model almost to the level of high reasoning.
This suggests that one of the main benefits of high reasoning is inferring what the refinement task actually calls for, more so than a stronger ability to translate the evidence into documentation.

#### Truncation

Frontier models have a token context limit well beyond what we consume in our experiments, but the default truncation to 50 records helps control for experimental costs.
Two competing effects might impact performance under truncation: more data records (i.e. a higher truncation threshold) should intuitively expose more of each tool’s partition, revealing more evidence; but, too many records could degrade reasoning capability as context gets flooded Liu et al. (2024); Paulsen (2025).
Agents seem largely unaffected by the truncation level: differences seem to be within noise according to our variance estimate.
The one exception is that at low disclosure, both agents seem to improve by increasing the truncation level from 5 to 50 (Figure 7). At high reasoning, truncation seems to have less effect, suggesting that with high reasoning agents can extrapolate successfully from little evidence. This unresponsiveness to truncation supports our initial hypothesis: models seem to leverage information for successful tool usage.

Figure 8: Dashed lines (evidence): the evidence score on the true hidden rule, given the records the agent observed. Solid lines (documented): share of the hidden rules the agent documented (LLM judge). The vertical distance between an agent’s two lines is evidence we estimate it had, but did not write down.

#### Tool-call budget

The tool-call budget controls how many calls to the API an agent can make per experiment.
For our experimental APIs, any tool-call is essentially free, however this is not true of many deployed APIs.
Further, as we increase the number of tool calls, we also increase the LLM token cost.
Both of these motivate limiting the number of tool calls an agent can make.
We verbalize the tool-call budget and current usage in each turn of the prompt, which may incentivize LLMs to continue making tool-calls up to the budget, though they may also choose to end tool-calling early.

The tool-call budget typically has a positive impact on REPL, reaching 84.3% accuracy at high, and 74.7% accuracy at low disclosure.
This is comparable to free agent performance when it is run with high reasoning.
We discuss the effective tool-calls that each agent uses under a given budget in § D.4.
We end the ablation early for both DRAFT and free agents based on that analysis, showing that free agents stop using the full tool budget after a budget of 24, and do not use any tool budget beyond 40.
DRAFT also does not use its full budget, and we know from previous results that these knobs generally do not impact its performance.

#### Summary

Existing refinement systems help little in our setting:
DRAFT falls below the zero-shot baseline, and ToolObserver does no better.
When tool responses expose the underlying records, unstructured agents improve documentation, and the REPL agent is the strongest, nearly solving the benchmark at high reasoning.
Reasoning matters most, followed by tool-call budget.
This partially supports our hypothesis.
Given evidence, LLMs can raise the documentation bound through exploration.
However, the next section shows this is not tight with respect to the estimated evidence.

### 6 Analysis

#### Do refinement agents collect enough evidence?

Refinement requires three things of an agent for our datasets: (a) recognize that the documentation is missing hidden constraints, (b) gather enough evidence through tool calls to identify a constraint, and (c) document it.
Answer accuracy conflates all three.
We separate (b) from (c): for each hidden constraint, we ask whether the observed records sufficed to identify it, and whether the refined documentation states it.
This lets us attribute a missed constraint to exploration (the evidence was never gathered) or refinement (the evidence was never written).
The evidence measure takes (a) as given: it asks whether the evidence would suffice for an agent looking for hidden constraints.

#### Quantifying evidence

Every hidden constraint in our tools limits a categorical field to a subset of its values, e.g. a tool that only returns animals whose sex is Female or Unknown.
The records an agent observes are evidence about which constraints (if any) exist.
Any value a given tool returns must not be constrained, while a value that never appears is either constrained or missing by chance.
Missing a common value across many records is strong evidence of a constraint,
but missing a rare value across a few records is weak evidence.
We formalize this in Appendix § F with a simple probabilistic model over all possible candidate value subsets,
and define the evidence score as the posterior probability of the true constraint given the records the agent saw.
A high score means the observed records were sufficient to identify the constraint.

#### Was it documented?

We measure which constraints each agent documented.
An LLM judge reads each tool’s refined description alongside its true constraints, and decides for each hidden constraint whether the refinement contains it (§ F).

#### Results

In Figure 8 we present mean evidence scores as dashed lines, and mean percentage of revealed hidden constraints solid lines.
The REPL agent generally gathers sufficient evidence to score true constraints with roughly 85% probability, on average, according to our model.
This score falls dramatically with less than 24 tool-calls or truncation less than 50.
However, REPL only documents this evidence when reasoning is set to high, where it tends to maximize the evidence potential.
The free agent pattern is similar, but evidence is lower due to truncation and less effective use of the tool-call budget.
Reasoning seems not to impact the evidence scores for any model, but it is required for models to actually use that evidence.

#### Discussion

These results locate the bottleneck in refinement.
Under most settings, agents collect enough evidence to identify the hidden constraints, but fail to recognize that there is something to look for (a), or to write it down (c).
The refined bound is only tight with respect to our evidence estimate at high reasoning.
The privileged prompt points to (a) as the main obstacle:
simply telling the agent that tools may be constrained by field recovers much of the gain from high reasoning (§ D.4).
It does not recover all of it, however, and the REPL agent with high reasoning still does better.
This remaining gap may come from more targeted hypothesis testing during exploration, or from a better ability to reason over large sets of accumulated records.
Separating these is left to future work.
In practice, this suggests a cheap alternative to high reasoning effort: telling an exploration agent what kind of undocumented behavior to expect.

### 7 Conclusion

This paper tests the hypothesis that LLM tool use is limited by documentation, not model capability.
Using simple data-retrieval tasks that each need one tool call, we find a more complicated picture:
The top models use given information to perform within range of the ceiling that information sets: from documentation, at most disclosure levels; from exploration, only at high reasoning.
Shortfalls mostly look like default behaviors, not missing capabilities: choosing specific-looking tools in selection, sending too many facts as arguments in calling (which breaks mutually exclusive parameters even when documented), and not looking for hidden constraints in exploration.
Deeper parameter constraints are the exception, costing accuracy even when documented.
In practice, complete documentation, or an environment where LLMs can refine it, lets LLMs use most tools well.

### Limitations

#### Information without evidence.

Not all information is reasonably deduced from interaction. Consider some of the financial-based tools we include in our datasets. The main difference between different tools in our dataset is data ownership. Another common difference, which we don’t model, is different variations of the same quantity. For instance, undocumented difference between nominal gdp and real gdp.

#### Threat Model (And why tools?)

The setting this work assumes: a presented set of tools is necessary to access critical data or values for a set of questions. The underlying implementations and data are otherwise inaccessible. We find that this setting is currently common in practice. Nonetheless, we want to raise a few counterpoints to our setting. There are some good reasons to think that tools may become unnecessary. First, there is field’s re-framing from tools to skills. However, while skills certainly help manage scope and context size, the underlying questions of ambiguity and hidden information remain unchanged for our purposes. Second, the case can be made that models have no need to use pre-made tools, instead, agents can write custom code pro re nata and directly query databases themselves. We point to the tradeoffs: time, cost, and safety are all on the side of using tested tools. Over time, these tradeoffs may start to weight towards ad hoc generation for almost all use cases; for the time present, we study limitations on tool use and selection.

#### Limitations (And why the simplifications?)

We simplify the tasks and environment in our work. Our datasets are constructed synthetically and focus on single-step function calls. By distilling the tool-calling problem to a single-step environment, we can compute a heuristic ceiling, optimal among rules that count matching documented constraints (§ C.2); a model that uses the documented values or learns the task distribution could, in principle, exceed it. We also highlight systematic patterns in model behavior, offering a crisp (and hopefully useful) lens to the community.
