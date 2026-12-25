# 原文存档｜Evaluating Enterprise Agents From the Traces They Leave

> 来源：arXiv 2612.05459　｜　日期：2026-12-03
> 原文链接：https://arxiv.org/abs/2612.05459
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

The adoption of AI agents in enterprise environments is hindered by unreliability, motivating researchers to benchmark the behavior of agents and test their capabilities.
Amid a fast-growing body of evaluation frameworks, enterprise practitioners face two gaps. On the one hand, they lack a structured view on the available evaluation frameworks that match their practical constraints; on the other, enterprise agents may be poorly served by general-purpose frameworks, which often rely on invasive instrumentation, may not extract business-focused metrics out of the box, and may not provide deep auditability.
In this paper, we address both gaps. First, we organize 9393 publicly available evaluation frameworks into a taxonomy around three levels of questions that directly reflect adoption requirements. The result is a map that connects the main constraints of the evaluators with the appropriate corresponding tools.
Second, we introduce Syllo-Eval, a novel post hoc evaluation framework that collects agent traces from the existing observability platform without additional instrumentation; offers both traditional and business-oriented metrics; and provides fine-grained auditability via metadata associated to each computed score.
We use Syllo-Eval on 4 open-source agents across 3 public benchmarks, finding that it agrees with human judgments; that it matches reference labels on document relevance more closely than the best established frameworks; and that, on retrieved contexts of 800k tokens, it recovers more gold documents than the strongest baseline (counting its unscored lists as zero).

#### Keywords:

### 1. Introduction

As the capabilities of large language models (LLMs) advance, AI Agents are taking on increasingly complex tasks, ranging from Retrieval-Augmented Generation (RAG) (Lewis et al., 2020) and tool use (Yao et al., 2023) to deep research (OpenAI, 2025; Huang et al., 2025a), software engineering (Jimenez et al., 2024), and multi-step enterprise workflows (Drouin et al., 2024; Huang et al., 2025b; Xu et al., 2025).

Capability, however, does not necessarily imply reliability, especially in the inherent ambiguity of real-world scenarios. For example, on EnterpriseOps-Gym, a benchmark spanning 1,117 tasks across multiple enterprise domains, the highest-scoring agent completed only 51.1% of task attempts successfully, even when given the tools required for each task (Malay et al., 2026). Practitioners name reliability as their top challenge in development, and 74% of production agents are still evaluated primarily manually (Pan et al., 2026). Unreliability heavily affects the adoption of agentic AI in enterprise, with Gartner predicting the cancellation of more than 40% of agentic projects by 2027 (Gartner, Inc., 2025), and MIT finding that only 5% of custom AI tools reach production (Challapally et al., 2025).

The study of why agents fail and how to catch such failures has therefore become an increasingly active research field, with the urgency of the problem leading to quick and at times fragmented growth.
Researchers have systematized agentic issues into several comprehensive failure taxonomies, such as MAST (Cemri et al., 2025) and TRAIL (Deshpande et al., 2025), finding that failures often originate in intermediate steps that the final output does not reveal (Zhu et al., 2025a).
At the same time, a flurry of novel agent evaluation frameworks has been released, assessing the reliability of agents by iterating over the available examples and computing aggregated metrics in a way that is reusable across agents and datasets (Yehudai et al., 2026b; Mohammadi et al., 2025).
Despite such growth, practitioners who evaluate agents, especially in enterprise environments, still face two large gaps: a conceptual one, and a practical one.

#### The conceptual gap.

The publicly available frameworks differ immensely w.r.t. the needs they tackle and the requirements they enforce: different frameworks may require very different types of agent outputs, levels of instrumentation, and pre-existing tooling. In this complex landscape a structured guide is sorely needed to direct the study and selection of the most suitable evaluation framework for the practitioner’s use case.

To address this gap, we propose a holistic question-driven taxonomy of publicly available evaluation frameworks for AI Agents. The taxonomy and its questions are structured around three practical levels, and guide the reader to the best options for their scenario. Unlike pre-existing surveys organized by capability, domain, or evaluation process (Yehudai et al., 2026b; Mohammadi et al., 2025; Guan et al., 2026; Zhu et al., 2025b), our taxonomy exclusively and comprehensively focuses on evaluation frameworks. This makes it a valuable tool to identify which frameworks a team can use, given its settings and constraints.

#### The practical gap.

When dealing with enterprise environments specifically, an evaluation framework should meet three key requirements:

• 
It should be non-intrusive: agents are often built by separate teams or assembled on low-code platforms (Microsoft Copilot Studio (Microsoft, 2026e), Gemini Enterprise Agent Platform (Google, 2026c), etc.), and only their traces from the organization’s observability stack may be accessible to evaluators.

• 
It should be enterprise-oriented: business agents usually have specific behavioral requirements, and evaluators should measure how well they comply. Complex business cases generally require exploring the whole agent trajectory (Cemri et al., 2025; Deshpande et al., 2025); frameworks should offer pre-defined business-oriented metrics for recurring constraints, and they should support customization via rubrics or user-defined metric implementations.

• 
It should be safe: enterprise environments often have strict privacy and safety requirements. The framework should support working with self-hosted models, it should include PII management (e.g., masking, redaction), and it should offer full auditability for each processed sample and obtained score.

We argue that the available evaluation frameworks do not fully meet such requirements. Many frameworks score outputs rather than executions, typically through a single LLM judgment (Liu et al., 2023; Zheng et al., 2023) that ignores intermediate steps and degrades as inputs grow (Liu et al., 2024; Deshpande et al., 2025; Madvil et al., 2026); popular frameworks such as RAGAS (Es et al., 2024) and ARES (Saad-Falcon et al., 2024) were designed specifically for RAG pipelines; and even frameworks that evaluate full trajectories, such as LangChain’s AgentEvals (LangChain, 2026a), often require instrumenting the agent or routing its telemetry to the framework’s own platform, while the evaluators bundled with observability platforms (LangChain, 2026d; Langfuse, 2026; Arize AI, 2026b; MLflow Project, 2026) only see the traces stored in their own backend.

To address this gap we introduce Syllo-Eval, a novel post hoc evaluation framework built around the three aforementioned requirements.
Syllo-Eval is non-intrusive: it connects directly to the company’s observability platform without any need for custom instrumentation.
It is enterprise-oriented: it collects and analyzes full traces; offers an extensive set of both traditional and business-oriented metrics; and can be easily customized with rubrics or extended with entirely new metrics.
It is auditable: it records, for each scored sample, the used model, any ground truths, prompts or rubrics, and even the spans of interest from the input trace. Evaluators can thus inspect an individual verdict or rescore the same executions under a revised rubric without calling the agent again.

Syllo-Eval is publicly available in our GitHub repository11
 1
 
 
 
 https://github.com/SylloTips/syllo-eval.

Our contribution is three-fold:

• 
A comprehensive taxonomy on agentic evaluation: a categorization of 9393 works organized around three levels of questions an evaluator needs to ask to decide whether a framework suits their use case or not.

• 
Syllo-Eval, a novel enterprise-oriented agentic evaluation framework: it is natively compatible with standard OpenTelemetry trace formats (OpenTelemetry Authors, 2026; Arize AI, 2026a); collects traces directly from third-party observability stacks, requiring no additional instrumentation; offers both traditional metrics (planning, retrieval, answer) and business-oriented metrics, as well as extension points for new metrics; and provides safety and full auditability.

• 
An extensive evaluation on 4 open-source agents against 3 public benchmarks in multiple settings: we show that Syllo-Eval agrees with human answer grades; matches reference labels on document relevance more closely than the best established frameworks; has plan scores that predict task success better than theirs; and is better at recovering gold documents in document-intensive scenarios with long contexts.

The paper is organized as follows: Section 2 discusses related works; Section 3 discusses our taxonomy in detail; Section 4 presents our Syllo-Eval framework; Section 5 reports our experimental results and observations; and Section 6 provides concluding remarks.

### 2. Related Works

Two lines of work are closest to ours: (i) surveys and taxonomies that cover agent evaluation frameworks; and (ii) the frameworks themselves, which provide ways to run AI agents over datasets, collect their outcomes, and compute aggregated metrics.

#### 2.1. Agent Evaluation Taxonomies

As mentioned in Section 1, several agents evaluation surveys have already been published, organizing the field by capabilities and benchmarks (Yehudai et al., 2026b), by evaluation objectives and process (Mohammadi et al., 2025), by what and how to evaluate (Guan et al., 2026), or by environments and capabilities (Zhu et al., 2025b). In these surveys, however, evaluation frameworks are a somewhat secondary topic. To the best of our knowledge, only two of them analyze evaluation frameworks, and they only take into account a fraction of the available works: Yehudai et al. (Yehudai et al., 2026b) compare eight frameworks by six supported capabilities (e.g., stepwise and trajectory assessment), while Mohammadi et al. (Mohammadi et al., 2025) name nine tools and platforms in one paragraph on evaluation tooling.

Other studies focus on tools, but with a different scope. Zhao et al. (Zhao et al., 2026) analyze the operational issues of 57 evaluation harnesses across machine learning, and Dong et al. (Dong et al., 2024) map existing observability tools to derive what should be traced in an agent. Zhang et al. (Zhang et al., 2026) compare three frameworks on enterprise analytics agents, finding that the information available to a framework determines the quality of its evaluation.

None of these works carries out a comprehensive categorization of agent evaluation frameworks by what a team must provide to adopt them. Our taxonomy does so for 9393 publicly available frameworks, organizing them by the inputs they score and by how they obtain them (e.g., whether the agent must be instrumented). To the best of our knowledge, it is the first taxonomy dedicated to agent evaluation frameworks.

#### 2.2. Agent Evaluation Frameworks

As outlined in Section 3, in the rich landscape of Agent evaluation tools Syllo-Eval belongs to the category of Independent Frameworks that collect trajectories directly from a pre-existing observability platform, without extra instrumentation in the agent’s runtime. This makes such frameworks applicable even to third-party or low-code agents that cannot be instrumented directly; their main requirement, i.e., the presence of an observability stack, is already standard practice in enterprises (LangChain, 2025).

We carry out in Table 1 a complete, structured comparison with all the frameworks within this category. The closest to ours are probably Promptfoo (Promptfoo, 2026) and Strands Evals (Strands Agents, 2026): they both score trajectories of both pre-existing runs and runs they triggered themselves, offer both ground-truth-based and reference-free metrics, and provide a variety of enterprise-oriented features. However, Promptfoo is primarily a safety and red-teaming tool, so its evaluation suite offers no enterprise-oriented evaluation metrics; instead, Strands Evals does not include any retrieval metrics, and offers limited auditability.
Inspect Scout (Meridian Labs, 2026) is also relatively close to Syllo-Eval in how it judges each agent span separately and stores every result with the model and prompt that produced it. However, it offers no out-of-the-box metrics, and cannot trigger new executions of the agents it evaluates.

### 3. Agent Evaluation Frameworks Categorization

As mentioned in Section 1, we set out to provide a comprehensive categorization of agent evaluation frameworks. We propose a taxonomy organizing 9393 publicly available evaluation frameworks, including our Syllo-Eval, based on questions that directly relate to their requirements. This results in an actionable guide to which frameworks are suitable for adoption in the reader’s scenario. Furthermore, for the frameworks directly comparable to our proposed Syllo-Eval, we offer a structured comparison of how well they support business scenarios based on a set of curated enterprise-oriented features.

Figure 1. Our taxonomy of agent evaluation frameworks: 9393 publicly available works are organized into two groups based on the type of input they accept. Each is divided into families and, where needed, into finer categories.Our taxonomy of agent evaluation frameworks: $93$ publicly available works are organized into two groups based on the type of input they accept. Each is divided into families and, where needed, into finer categories.

| Syllo-Eval
`[-0.5pt](ours)` |
| Agentic CLEAR |
| AgentPex |
| ASSERT |
| Eval Protocol |
| Inspect Scout |
| Kitaru |
| Potato |
| Promptfoo |
| Solo.io Agentevals |
| Strands Evals |
| 
3-1  
Input data acquisition |
| Pre-existing runs |
| New runs it triggers |
| Multi-turn conversations |
| 
6-1  
Supported metrics |
| Information retrieval |
| Planning |
| Tool use |
| Enterprise-oriented metrics |
| Custom rubrics |
| User-defined metrics |
| 
4-1  
Execution |
| Resource consumption tracking |
| Judge model selection |
| Prompt caching |
| Repetitions for stability |
| 
4-1  
Safety and auditability |
| Sample-level tracking |
| Versioning |
| PII masking |
| Self-hosted models |
| |
Table 1. Enterprise-oriented features of the independent frameworks (cited in Figure 1), rated from their code and documentation by October 31st 2026, and for Syllo-Eval from the release that accompanies this paper:  full,  partial,  no support.

#### 3.1. Taxonomy Structure

The taxonomy follows a tree-based structure induced by three levels of questions. We first identify two main groups based on the type of input that the frameworks require; we then split the groups into families based on how they collect such inputs; and finally into family-specific categories based on further constraints, e.g., on required platforms, protocols, or instrumentation. These three layers determine what a team must provide before the framework can run: a set of samples, an endpoint, an agent built on a given framework, instrumentation in the agent’s code, or only the trajectories that the organization’s observability stack already records. Figure 1 shows the complete result.

In the rare case that a framework includes multiple modules that offer multiple ways to obtain their score, we categorize it by its main intended usage. For example, RAGAS (Es et al., 2024), which computes RAG metrics based on the agent’s outputs, is categorized in the output-grounded group, despite having secondary LangSmith adapters that can extract said outputs from LangSmith traces for a limited subset of metrics.

In the following, we describe each taxonomy level, discussing its driving questions and its identified categories in more detail.

#### Q1: What inputs does the framework score?

We classify a framework as output-grounded if its metrics read answers, messages, tool calls, or task outcomes; it is trajectory-grounded if, instead, it accesses trajectories, i.e., records of agentic executions as sequences of spans, each describing one timed operation: e.g., a model call, a tool call, a retrieval, etc.

In practice, we accept a framework as trajectory-grounded when its metrics read full trajectories, as defined above: OpenTelemetry spans, items from an observability platform, or records in a proprietary format, whether the framework pulls them from a store, receives them, imports them, or captures them directly from the agent during its execution. A list of messages alone is a transcript, not a trajectory, even when a framework calls it one. LangChain AgentEvals, for example, reads the checkpoints that LangGraph saves at each step of a run, and compares the sequence of nodes the agent ran (LangChain, 2026a).

#### Q2: How does the framework obtain its inputs?

In the output-grounded group, the family depends on where the outputs come from:

• 
Sample scorers receive agent outputs produced elsewhere;

• 
Interactive testers drive a conversation loop themselves, simulating a user that interacts with the agent to evaluate.

• 
Benchmark harnesses run the agent on packaged benchmark tasks, or on cases written before the run. This includes cases where the benchmark (not the framework) simulates a user.

In the trajectory-grounded group, the family depends on where the trajectories are collected from:

• 
Evaluator-captured frameworks trigger the runs to evaluate and capture their trajectories themselves.

• 
Instrumentation-captured frameworks obtain the trajectories directly from an instrumented agent runtime. The frameworks may or may not trigger the runs themselves.

• 
Observability-captured frameworks collect traces from a pre-existing observability platform whose tracing records the execution. As before, the frameworks may or may not trigger the runs themselves.

#### Q3: Family-specific criteria.

For each family, we identify further categories based on its specific options and constraints:

• 
Sample Scorers are split by the kind of sample they score: RAG samples (e.g., RAGAS (Es et al., 2024), ARES (Saad-Falcon et al., 2024)), agent transcripts (e.g., AgentRx (Barke et al., 2026)) or the generated artifacts that an agent leaves behind, such as documents (e.g., MetaAuto Agent-as-a-Judge (Zhuge et al., 2025)).

• 
Interactive Testers are not split into further categories.

• 
Benchmark Harnesses are split by how the framework connects to the agent: protocol-based works (e.g., Exgentic (Bandel et al., 2026)) go through a shared benchmark interface that both sides implement; adapter-based works (e.g., AgentDojo (Debenedetti et al., 2024)) go through an adapter that loads the agent into the task environment; task-and-scorer works (e.g., Inspect AI (UK AI Security Institute, 2026)) go as a target that the runner simply calls.

• 
Evaluator-captured frameworks are split by whether standard OpenTelemetry records suffice for their metrics (e.g., DataMLLab A2E (Wang et al., 2026)) or the agent needs a tool-specific call (TruLens (TruEra, 2026)).

• 
Framework-captured frameworks belong to either a code-first agent framework (e.g., ADK evaluation (Google, 2026a), CrewAI evaluation (CrewAI, 2026)) or to a full-fledged managed platform (watsonx Orchestrate ADK evaluation (IBM, 2026)), so they see all execution steps but only for agents built on their own runtime.

• 
Observability-captured frameworks either belong to specific observability platforms, thus only evaluating trajectories stored in the platform (e.g., Langfuse (Langfuse, 2026), Arize Phoenix (Arize AI, 2026b), MLflow GenAI evaluation (MLflow Project, 2026)); or they can be independent frameworks that work in a standalone way, with the potential to collect traces from multiple platforms (Inspect Scout (Meridian Labs, 2026), Promptfoo (Promptfoo, 2026), Syllo-Eval).

#### 3.2. Where Syllo-Eval Sits

Within our taxonomy, Syllo-Eval belongs to the category of independent frameworks, part of the observability-captured family of the trajectory-grounded group.

This is the most flexible category for third-party and low-code agents, because it needs nothing from the agent beyond the trajectories that the organization already collects, without being tied to any specific platform. A team can therefore walk the tree as a decision procedure: if they need to measure intermediate steps, they visit the trajectory branch; if they cannot modify the agent, they move to the observability-captured family; and if the observability platform they use does not provide satisfactory evaluation, they search in the independent frameworks category, for which Table 1 provides a comparison.

Syllo-Eval’s closest relatives are independent frameworks that score both runs they did not start and runs they trigger, e.g., Strands Evals (Strands Agents, 2026) and Promptfoo (Promptfoo, 2026).

#### 3.3. Enterprise-oriented Features

For the 1111 independent frameworks, including ours, we further analyze how well they support enterprise use cases over 1717 enterprise-oriented features (Table 1).

#### Enterprise-oriented features

We derive a set of enterprise-oriented features from the three requirements of Section 1, and group them in 4 main categories. Input data acquisition features tell which inputs the framework supports, and which trajectories it can collect from the observability stack. Supported metrics define the aspects of agent behavior that the framework can measure: retrieval, planning, tool use, and business requirements, and whether a team can add its own rubrics and metrics. Execution features cover the cost and reliability of the evaluation itself, from resource tracking and judge selection to prompt caching and repeated runs. Safety and auditability features support enterprise safety requirements: they cover the masking of personal data and the use of self-hosted models to keep sensitive data inside the organization, as well as the tracking of scores, agents, datasets, and rubric versions at sample level.

Written criteria separate full, partial, and missing support; e.g., a retrieval metric gives full support only if it reads the retrieved items from the trajectory, and partial support if it reads them from the test case.

#### Feature support

Most frameworks cover the basic needs of an evaluation: 9 of the 11 ship planning metrics, 9 fully support custom rubrics, and 8 fully score the trajectories of runs they did not start. Fewer frameworks cover the needs that are specific to enterprises. One framework scores the retrieved items found in the trajectory, and two ship enterprise-oriented metrics. Three fully support both pre-existing and new runs, and only one masks personal data both before storing it and before sending it to a judge. Few frameworks also reuse cached judge prompts (2) or report the stability of repeated evaluations (4). No framework supports every feature: Syllo-Eval, for instance, does not evaluate whole conversations, and it assesses tool calls only within its plan metrics. A team should therefore weigh the rows that matter for its use case, e.g., starting from PII masking and self-hosted models if personal data must stay inside the organization.

### 4. The Syllo-Eval Framework

The Syllo-Eval framework can be used to evaluate an agent on a dataset through the trace of each execution, i.e., the record of every step the agent performed. Each metric in the framework is defined over the portion of the trace that it assesses: a single span, a group of spans, or the entire trace. Retrieval, planning and replanning decisions, tool calls, and the final answer are thus each evaluated at their own level of granularity.

The trace is obtained post hoc from the organization’s observability platform (e.g., LangSmith (LangChain, 2026d) or Arize Phoenix (Arize AI, 2026b)), without instrumenting the agent. This design follows the non-intrusive requirement of Section 1, and derives directly from a constraint often found in enterprise scenarios: since agents are frequently developed and evaluated by different teams, deployed as a closed internal service, or supplied by third-party companies, evaluators are rarely allowed to directly instrument the agents under test. The only artifact that is consistently available is the execution trace, typically collected and stored in an observability platform. Syllo-Eval relies on that trace alone and follows the OpenTelemetry standard (OpenTelemetry Authors, 2026; Arize AI, 2026a) to support as many providers as possible out of the box. Unlike the answers and messages that output-grounded frameworks read (Section 3.1), spans also retain execution metadata, such as latency, token usage, cost, and the parallel execution of steps, making them a rich source of information for evaluation.

#### 4.1. Evaluation Runs and Pipelines

Figure 2. The Syllo-Eval pipeline. For each sample, the agent is invoked (1), its trace is fetched from the observability platform and normalized into typed spans (2), and the evaluation is decomposed into plan items, each pairing a metric with its target (3), which are computed concurrently (4). The resulting computations are aggregated into a JSON report (5).The {Syllo-Eval} pipeline. For each sample, the agent is invoked (1), its trace is fetched from the observability platform and normalized into typed spans (2), and the evaluation is decomposed into plan items, each pairing a metric with its target (3), which are computed concurrently (4). The resulting computations are aggregated into a JSON report (5).

Evaluation datasets are imported from JSON files where each sample specifies a test case and, optionally, ground truths like the expected answer, the expected plan, and the IDs of the relevant documents and snippets that the agent should retrieve. Each ground truth is stored by kind, and each metric declares the kind it uses, if any.

To execute an evaluation run the evaluator selects a set of built-in or custom metrics, a version of an agent, and a dataset. Agents are identified by name and version tag, so that different versions of the same agent can be evaluated on the same samples. The evaluator can also provide an agent caller, i.e., a component that runs the agent on a specific test case so that a new trace can be collected; and a client for the observability platform, if not already supported. At creation, a run stores a snapshot of the samples to evaluate, the selected metrics, and its configuration (e.g., judge model, prompt version, rubrics, concurrency, timeouts).

The evaluation run executes an evaluation pipeline on each sample of the dataset through a configurable number of concurrent workers that share a single queue, so that a slow pipeline does not delay the other samples. Each sample has its own record, which links it to the corresponding trace and tracks its status. Any pipeline failure remains confined to its sample, and is recorded with the phase in which it occurred (agent call, trace collection, or metric computation). The run ends as completed, partially completed, or failed, depending on how many of its samples succeeded. A finished run can also be repeated: the new run iterates over the traces stored by the previous run and recomputes the same metrics or a new selection without repeating agent calls.

Figure 2 illustrates the pipeline divided into five sequential steps: dispatch, tracing, planning, execution, and reporting.

#### (1) Dispatch.

The AgentCallDispatcher routes each sample to the connected agent caller, if any; the caller invokes the agent as a black box and returns a request_id that uniquely identifies the execution.

#### (2) Tracing.

The TraceProcessor uses the request_id to collect the trace from the observability platform, and normalizes it through a TraceAdapter. The format of the raw spans depends on both the provider and the agent; the adapter maps them into a canonical representation that retains the span hierarchy and timing, and enriches each span with typed semantics, such as the final answer, the ranked lists of retrieved documents, the plan snapshots, the executed steps, and the token usage of LLM calls. The normalized trace is validated and stored, so that metrics never depend on the output format of a specific agent or provider. When neither an agent caller nor an observability platform is provided, the trace is read from a JSON file, which allows Syllo-Eval to evaluate previously collected traces, even from different platforms.

#### (3) Planning.

The MetricPlanner decomposes the evaluation of a sample into a sequence of MetricPlanItems, where each item represents the atomic computation of a specific metric on that sample. Note that, in its definition, a metric declares a target, i.e., the span types needed to compute it (which the metric can further filter and group during computation); and the ground truths it requires, if any. Therefore, a MetricPlanItem contains the metric; its target in the sample under analysis, i.e., a span or a group of spans; and the sample’s ground truths for that metric, if required. When the trace does not contain the spans targeted by a metric, or a required ground truth is missing, the planner emits a skipped item instead, together with the reason for skipping it. This way, Syllo-Eval never scores an incomplete observation, such as a truncated list of documents, which would bias the result.

#### (4) Execution.

The PlanExecutor computes the plan items concurrently. For each item, it records the result, a natural-language explanation, the IDs of the target spans and of the ground truths used, and metadata that include the judge model, the token usage and the latency of the computation, and it marks the computation as done, skipped, or failed. Since items are atomic, a failed computation is recorded with its error and does not affect the other items of the sample.

#### (5) Reporting.

The ReportAggregator collects the computations and, on request, generates a JSON report that aggregates the results per metric and per sample. For each metric, the report lists the failures and includes a coverage field with the number of plan items that were computed, skipped, or failed, together with the reasons, so that each aggregate score is reported with the share of items on which it is computed. The report also includes the number of samples that were not processed (e.g., when a run is interrupted) and the token usage, reported separately for the agent under test and for the judges. Since not every agent records its token usage, missing values are treated as unavailable rather than as zero, which would underestimate the cost of the run, and the report states how many sources provided them.

#### 4.2. Built-in Metrics

Table 2. Built-in metrics, with the ground truth they require and the number of model calls per sample (–: deterministic). nn is the number of retrieved items and CC the set of claims extracted from the expected answer. SC: single-call scoring mode.

| Metric |
| Ground truth |
| Calls |
| Plan Correctness |
| Expected plan |
| 11 |
| Plan Efficiency |
| Expected plan |
| – |
| Precision, Recall (set) |
| Relevance labels |
| – |
| NDCG@10 |
| Relevance labels |
| – |
| Contextual Precision |
| Expected answer |
| nn (SC: 11) |
| Contextual Recall |
| Expected answer |
| |C|+1|C|+1 (SC: 22) |
| claim-extractor variant |
| Expected answer |
| |C|+1|C|+1 (SC: 11) |
| Answer Correctness |
| Expected answer |
| 11 |
Syllo-Eval includes a set of built-in metrics that can be used as the starting point of the evaluation, covering three main aspects of an agent’s execution: the plan, the retrieved context, and the final answer (Table 2). They are meant as a starting point, to be complemented by task-specific metrics and rubrics (Section 4.3).

#### Plan metrics.

Syllo-Eval offers two planning metrics.
Plan Correctness uses an LLM-as-a-Judge to assess the quality of the agent’s plan against a ground-truth plan. A judge is used because, in most agentic executions, different plans can be equally correct, so a simple comparison with the ground truth would not be flexible enough. Since equally correct plans can still differ in efficiency, Plan Efficiency deterministically measures the ratio between the number of steps in the expected plan and the number of steps actually executed by the agent (including the failed ones).

#### Retrieval metrics.

Retrieval metrics measure the agent’s capability to identify the correct items from the available knowledge bases. Syllo-Eval offers these metrics in label-based and LLM-based variants. When binary relevance labels are available, Syllo-Eval can compute deterministic Precision, Recall, and NDCG@10, which also takes into account the order of the retrieved context. In enterprise scenarios, however, these annotations are often not available, hence we also provide Contextual Precision (CP) and Contextual Recall (CR), which require no relevance labels.

CP uses an LLM to judge whether each retrieved item is relevant for the generation of the expected answer, rewarding the contexts in which the relevant items are ranked first:

| (1) |
| CP=1∑k=1nrk​∑k=1nrk⋅P​@​k,P​@​k=1k​∑i=1kri,CP={1}{\_{k=1}\^{n}r\_{k} }\_{k=1}\^{n}r\_{k} P@k, P@k={1}{k}\_{i=1}\^{k}r\_{i}, |
where nn is the number of retrieved items and rk∈{0,1}r\_{k}\{0,1\} is the judged relevance of the item at rank kk (CP=0CP=0 if no item is relevant).

CR decomposes the expected answer into a set CC of atomic claims, and uses an LLM to judge whether each claim c∈Cc C is attributable to the retrieved context (ac=1a\_{c}=1) or not (ac=0a\_{c}=0):

| (2) |
| CR=1|C|​∑c∈Cac.CR={1}{|C|}\_{c C}a\_{c}. |
CP and CR can be computed in two scoring modes. In the per-item mode, the judge is called once for each retrieved item (CP) or for each claim (CR), with the latter occurring after a single decomposition step. In the single-call (SC) mode, all the items are judged with a single call, similar to DeepEval (Confident AI, 2026). A single judgment of a long input may be sensitive to the position of the relevant information (Liu et al., 2024), and DeepEval matches verdicts to documents based on the order in which they appear in the judge’s response. Our SC mode, on the other hand, asks the judge to return the rank of each document with its verdict. This makes it easy to validate the results and check for missing scores.

Per-item scoring requires more calls (Table 2), but each CP call reads a single document whatever the length of the list, the calls run in parallel, and a failed call loses one verdict rather than the whole list. Its cost is not proportionally higher (Table 7): our implementation relies on prefix caching for CR and on an explicit verdict store for CP, which reuses a verdict whenever the same document is judged again for the same question, e.g., across runs.

Additionally, we include a claim-extractor variant of CR, in which claim decomposition is performed by Principled Intelligence’s claim-extractor-pro-2605 model (Principled Intelligence, 2026). The claim extractor also labels the type of each claim (e.g., “Factoid”), allowing us to exclude the unverifiable claims from the score.

#### Answer metric.

End-to-end Answer Correctness uses an LLM judge to compare the final answer of the agent with the expected answer. The judge focuses on semantic correctness rather than exact wording, and penalizes hallucinations and material omissions.

#### 4.3. Customization and Deployment

New metrics, agent callers, and observability platform clients can be integrated without modifying the framework’s core. Each extension implements only its role in the pipeline: an agent caller invokes the agent on a test case; a platform client collects a trace identified by a request_id; and a metric declares its target and required ground truths (if any) and returns a score with an explanation and metadata. Built-in LLM-based metrics can also be customized with user-defined rubrics, allowing evaluators to encode domain-specific criteria.

Syllo-Eval can be deployed as a standalone command-line interface, as a Docker container, or as a Kubernetes pod. It can also be imported as a Python library, whose components can be used independently of one another.

### 5. Experimental Evaluation

We evaluate Syllo-Eval along three research questions:

• 
RQ1: does Syllo-Eval align with human evaluations?

• 
RQ2: does Syllo-Eval separate agents of different quality?

• 
RQ3: does Syllo-Eval remain accurate as retrieved contexts and traces grow?

To answer such questions, we run open-source agents on public benchmarks, collect their traces, and evaluate them with Syllo-Eval and other baselines. We extract judgments and metrics and we check if they match reference labels; assess if the agent rankings they derive align with reference rankings; and measure how their quality and cost change as inputs grow.

Table 3. Agreement with reference judgments (RQ1): Cohen’s κ for decisions, Spearman’s ρ for scores, AUROC against the rewards on τ2\^{2}-bench. Human: mean pairwise ρ between the annotators, in the Answer row. Ours: Syllo-Eval in its per-item and single-call (SC) modes. WT: Syllo-Eval-WT ablation. Retest: mean pairwise agreement among three runs of Syllo-Eval (κ or ρ). Bold/underlined: best/second best. ∗Significantly above the best external framework (Table 10). CP, CR: ρ with gold-label CP and set recall, paired on the same questions and excluding those without retrieval. †145 answers fitting the judge’s context, on which per-item reaches 0.79; not ranked.

| Syllo-Eval |
| Per-item |
| SC |
| WT |
| DeepEval |
| OpenEvals |
| AgentEvals |
| Retest |
| Relevance, ERB (κ) |
| 0.75∗ |
| 0.86∗ |
| – |
| 0.65 |
| 0.15 |
| – |
| 0.95 |
| Relevance, WixQA (κ) |
| 0.40 |
| 0.54∗ |
| – |
| 0.41 |
| 0.14 |
| – |
| 0.95 |
| Attribution, ERB (κ) |
| 0.95 |
| 0.95 |
| – |
| 0.94 |
| 0.82 |
| – |
| 0.99 |
| CP, ERB (ρ) |
| 0.95 |
| 0.98∗ |
| – |
| 0.95 |
| 0.43 |
| – |
| 0.99 |
| CP, WixQA (ρ) |
| 0.57 |
| 0.64∗ |
| – |
| 0.58 |
| 0.27 |
| – |
| 0.98 |
| CR, ERB (ρ) |
| 0.94 |
| 0.92 |
| – |
| 0.92 |
| 0.84 |
| – |
| 0.99 |
| Answer, ERB (ρ) [human = 0.84] |
| 0.77 |
| – |
| 0.76† |
| 0.73 |
| 0.70 |
| – |
| 0.98 |
| Plan, τ2\^{2} (AUROC) |
| 0.94∗ |
| – |
| 0.93 |
| – |
| 0.56 |
| 0.92 |
| 0.98 |
Table 4. Scores per configuration (RQ2). Deep Agents: LangChain’s Deep Agents library; ff: share of search results replaced by random documents; Ans.: Answer Correctness; CPgold\_{gold}: CP with the gold labels in place of the judge’s verdicts; R: set recall; Hum.: human answer grades on the annotated questions. Bottom: Kendall’s τ with the reference order (Hum. for Ans., both on the annotated questions; CPgold\_{gold} for CP; R for CR) and with the known order of the degraded configurations; discriminative power, i.e., share of the 15 pairs of configurations that differ significantly. CP and CR: per-item mode. Bold/underlined: best/second best.

| EnterpriseRAG-Bench |
| WixQA |
| Configuration |
| Ans. |
| Hum. |
| CP |
| CPgold\_{gold} |
| CR |
| R |
| NDCG@10 |
| Ans. |
| CP |
| CPgold\_{gold} |
| CR |
| R |
| NDCG@10 |
| ReAct / GPT |
| 0.590 |
| 0.667 |
| 0.466 |
| 0.456 |
| 0.597 |
| 0.592 |
| 0.473 |
| 0.520 |
| 0.361 |
| 0.286 |
| 0.396 |
| 0.449 |
| 0.317 |
| ReAct / DeepSeek |
| 0.735 |
| 0.800 |
| 0.615 |
| 0.604 |
| 0.771 |
| 0.794 |
| 0.617 |
| 0.795 |
| 0.609 |
| 0.504 |
| 0.733 |
| 0.837 |
| 0.560 |
| smolagents / GPT |
| 0.875 |
| 0.933 |
| 0.636 |
| 0.630 |
| 0.875 |
| 0.898 |
| 0.644 |
| 0.643 |
| 0.551 |
| 0.436 |
| 0.684 |
| 0.793 |
| 0.490 |
| smolagents / DeepSeek |
| 0.802 |
| 0.867 |
| 0.610 |
| 0.595 |
| 0.853 |
| 0.878 |
| 0.608 |
| 0.798 |
| 0.526 |
| 0.429 |
| 0.767 |
| 0.883 |
| 0.480 |
| Deep Agents / GPT |
| 0.872 |
| 0.933 |
| 0.627 |
| 0.613 |
| 0.896 |
| 0.903 |
| 0.636 |
| 0.699 |
| 0.534 |
| 0.436 |
| 0.716 |
| 0.832 |
| 0.495 |
| Deep Agents / DeepSeek |
| 0.779 |
| 0.800 |
| 0.439 |
| 0.425 |
| 0.799 |
| 0.844 |
| 0.440 |
| 0.710 |
| 0.359 |
| 0.264 |
| 0.747 |
| 0.893 |
| 0.306 |
| ReAct / GPT, f=0.25f{=}0.25 |
| 0.543 |
| n/a |
| 0.388 |
| 0.382 |
| 0.528 |
| 0.541 |
| 0.386 |
| n/a |
| n/a |
| n/a |
| n/a |
| n/a |
| n/a |
| ReAct / GPT, f=0.5f{=}0.5 |
| 0.465 |
| n/a |
| 0.281 |
| 0.272 |
| 0.485 |
| 0.450 |
| 0.269 |
| n/a |
| n/a |
| n/a |
| n/a |
| n/a |
| n/a |
| Kendall’s τ, reference order |
| 0.92 |
| n/a |
| 1.00 |
| n/a |
| 1.00 |
| n/a |
| n/a |
| n/a |
| 1.00 |
| n/a |
| 0.87 |
| n/a |
| n/a |
| Kendall’s τ, known order (ff) |
| 1.00 |
| n/a |
| 1.00 |
| 1.00 |
| 1.00 |
| 1.00 |
| 1.00 |
| n/a |
| n/a |
| n/a |
| n/a |
| n/a |
| n/a |
| Discriminative power (%) |
| 87 |
| n/a |
| 53 |
| 60 |
| 73 |
| 80 |
| 67 |
| 87 |
| 73 |
| 73 |
| 67 |
| 73 |
| 73 |

#### 5.1. Experimental Setup

We employ three enterprise benchmarks:

• 
EnterpriseRAG-Bench (ERB) (Sun et al., 2026) provides a fictional company knowledge base (KB) of about 500,000 documents and 500 questions, with gold answers, atomic facts and gold documents.

• 
WixQA (Cohen et al., 2025) provides a KB of 6,221 articles from the Wix Help Center and 400 customer-support queries, with gold answers and gold documents.

• 
We use the 114 customer-service tasks in the retail domain of τ2\^{2}-bench (Barres et al., 2026), pinned to v1.0.1 (Sierra Research, 2026). The benchmark provides outcome rewards and reference tool calls, which we use as expected plans where available.

ERB and WixQA thus support the answer and retrieval metrics of Table 2, and τ2\^{2}-bench the plan metrics.

On ERB and WixQA, we evaluate three open agents with diverse architectures:

• 
ReAct (Yao et al., 2023) is a low-code ReAct agent in the open-source platform Dify (LangGenius, 2026), hence it cannot be instrumented directly;

• 
smolagents (Hugging Face, 2025) runs a CodeAgent, which acts by writing Python code (Wang et al., 2024) and revises an explicit plan every 3 steps;

• 
Deep Agents (LangChain, 2026b) runs the deep-research agent of LangChain’s Deep Agents library: an orchestrator plans with a to-do list, delegates the research to up to three parallel sub-agents, and writes the answer.

On τ2\^{2}-bench, we use the tool-calling agent distributed with the benchmark.

We run every agent with a proprietary and an open-weights model, GPT 6.1 Sol and DeepSeek-V4.1-Flash-0910. On ERB and WixQA this results in 6 configurations (3 agents ×× 2 models). On τ2\^{2}-bench we simulate the customer with GPT 6 Luna, and run 4 trials per task with each model, resulting in 912 trajectories.

We collect traces in Arize Phoenix (Arize AI, 2026b), through the built-in integration of Dify or through OpenInference instrumentation (Arize AI, 2026a) enabled at deployment. No agent code is modified.

We compare Syllo-Eval with three open-source frameworks: DeepEval (Confident AI, 2026), LangChain’s OpenEvals (LangChain, 2026c) and LangChain’s AgentEvals (LangChain, 2026a).
We also compare against an ablation that removes one key design choice of Section 4. All of them score the same traces, with the same top-10 documents and the same claims. More specifically:

• 
Syllo-Eval, with CP and CR in both scoring modes of Section 4.2, i.e., per-item and single-call (SC);

• 
DeepEval (Confident AI, 2026) (v4.2.6, test-case mode): assesses retrieval via its own one-call implementations of CP and CR; grades answers with G-Eval (Liu et al., 2023);

• 
OpenEvals (LangChain, 2026c) (v0.2.2): LangChain’s prebuilt LLM-as-a-Judge prompts, each returning one judgment per call. We use retrieval relevance per document for CP, groundedness per claim for CR, correctness for answers, and plan adherence for plans;

• 
AgentEvals (LangChain, 2026a) (v0.0.9): LangChain’s trajectory evaluators. We use its LLM-as-a-Judge trajectory accuracy against the reference trajectory;

• 
Syllo-Eval-WT: whole-trace ablation variant of Syllo-Eval that reads the whole trace instead of just the target spans.

All frameworks use Gemini 3.8 Flash as judge, chosen from a provider different from those of the agents to avoid self-preference (Zheng et al., 2023). The ablation also reuses the prompts and rubrics of Syllo-Eval, so that it isolates one design choice. We call a difference between two judges significant when a paired bootstrap (10,000 resamples of questions, tasks or traces), Holm-corrected within each group of related comparisons, gives p<0.05p<0.05; Table 10 reports, for each result, the comparison with the strongest baseline.

#### 5.2. RQ1: Agreement with Human Judgments

We estimate the alignment between the judges of each framework and humans by running the agents on the benchmarks; evaluating the resulting traces with every framework that supports the metric; and comparing each judge-based metric with its deterministic reference, whenever the benchmark provides it. More specifically:

• 
Contextual Precision. The judge decides whether each retrieved document is relevant to the expected answer. We compare these decisions with the gold documents of ERB and the expert labels of WixQA on all runs.

• 
Contextual Recall. The judge decides whether each claim of the expected answer is supported by the retrieved documents. Similarly to CP, we compare these decisions with the gold documents of ERB, on its Basic and Semantic questions, which have a single gold document.

• 
Answer Correctness. The judge grades the final answer against the expected one. Since no benchmark provides human grades of agent answers, we collect them on a subset of ERB and run the comparison only on that subset.

• 
Plan Correctness. The judge grades the agent’s plan against the expected one. Since τ2\^{2}-bench is the only benchmark including gold plans (i.e., the reference sequences of tool calls), we only run this comparison on τ2\^{2}-bench.

The gold labels are reliable for positives but not for negatives. A gold document is relevant, but a non-gold document may be relevant too. Likewise, for CR we use as claims the gold facts of ERB, which are drawn from the gold document by construction (Sun et al., 2026): a claim is supported when its gold document is retrieved, but it may also be stated in another document. For both metrics, we therefore report the share of known positives that each judge accepts, and the share of the other items that it accepts.

For Answer Correctness, four annotators (AI researchers), blind to configurations and judge outputs, grade the answers of all six configurations to 30 ERB questions, stratified by category (180 answers), as correct or incorrect, following the rubric of the judge. The reference grade is the majority one; a fifth human, who did not grade, settles the 66 items with a 2–2 split or flagged by an annotator. The annotators agree with Fleiss’ κ=0.84=0.84. We report Spearman’s ρ between the grades of each judge and the reference ones, and use the mean pairwise ρ between the annotators as a reference level.

For Plan Correctness, the reference is the outcome of each trajectory: we measure with AUROC how well its scores predict the outcome reward of τ2\^{2}-bench. We also compare it with the deterministic alternative rejected in Section 4.2, i.e., matching the executed tool calls against the reference ones. The comparison matters most on the 174 successful trajectories that deviate from the reference: since the reference is only one valid solution, a plan metric should accept them, whereas matching penalizes them by construction.

Finally, to separate disagreement from instability, we run each per-item Syllo-Eval evaluation three times on the same stored traces (Section 4.1) and report the mean pairwise agreement between runs (retest).

Syllo-Eval agrees with every reference on ERB and τ2\^{2}-bench, and less closely on WixQA (Table 3). On ERB, both modes accept about 95% of the gold documents, and SC less than half as many non-gold ones as per-item (1.1% against 2.4%), which gives it the highest κ; DeepEval accepts more of both, and OpenEvals, whose relevance prompt never sees the expected answer, a third of the non-gold ones (Table 9). On WixQA, per-item CP accepts about as many gold and non-gold documents as DeepEval, and SC fewer of both. Fact support is close to the ceiling: in the per-item mode, it accepts 99.5% of the supported claims and 6.2% of the claims whose gold document was not retrieved, and the CP and CR scores follow their label-based versions on ERB. On WixQA, every judge follows gold-label CP less closely, in line with the lower relevance κ. For answers, ρ is 0.77, against 0.84 between annotators and 0.73 for DeepEval; with 30 questions, no difference between the answer judges is significant. For plans, Plan Correctness predicts the reward with AUROC 0.94, against 0.66 for tool-call matching: on the 174 successful trajectories that deviate from the reference, it scores 0.94 on average, whereas matching gives 0.53 and AgentEvals 0.83. Retest agreement is 0.95–0.99: verdicts are consistent across repeated runs.

#### 5.3. RQ2: Separating Agents of Different Quality

To assess whether Syllo-Eval faithfully ranks which agents are better and which are worse, we fully evaluate the runs of all agents on the 480 answerable ERB questions and all WixQA queries. We compute the same rankings with the metrics of every framework, and with both modes of Syllo-Eval for CP, and for CR on ERB.

For each metric, we rank the six configurations by mean score and measure, with Kendall’s τ, the agreement with a reference ranking. For Answer Correctness, the reference is the ranking by human grades, and both rankings are computed on the annotated ERB questions. For the label-free CP and CR, the reference is the ranking by their label-based counterparts on the same questions, CPgold\_{gold} and set recall, respectively, on both benchmarks. On WixQA, which has no gold facts, CR judges the claims that the claim extractor of Section 4.2 draws from each expected answer. CPgold\_{gold} applies the CP formula to the gold labels instead of the judge’s verdicts, so that the two differ only in who decides relevance; we also report CP’s agreement with NDCG@10, a standard label-based ranking metric; this tests whether an evaluator without relevance labels would rank agents as one with labels would. Since a correct ranking is of little use if differences cannot be told apart from noise, we also report the discriminative power of each metric (Sakai, 2006), i.e., the share of the 15 configuration pairs that differ significantly (paired bootstrap over questions, Holm-corrected p<0.05p<0.05).

Both references are estimates: the human grades cover 30 questions, and the ERB gold documents may be incomplete (Sun et al., 2026). Following the mock systems of ARES (Saad-Falcon et al., 2024), we therefore also create configurations of known relative quality. For ReAct/GPT on ERB, the tool server replaces a fraction f∈{0.25,0.5}f\{0.25,0.5\} of the search results with random KB documents, so that f=0≻f=0.25≻f=0.5f{=}0 f{=}0.25 f{=}0.5 by construction. We measure Kendall’s τ with this order, using R and NDCG@10 to check that the degradation took effect. Since only retrieval is degraded, the drop should appear in the retrieval metrics, and in Answer Correctness only if the agent fails to compensate, e.g., by searching again. Comparing the two shows whether the evaluation locates the degradation at its source, which an answer-only evaluation cannot do.

Syllo-Eval ranks the configurations as the references do (Table 4). In both modes, CP reproduces the ranking of CPgold\_{gold} exactly on both benchmarks, and CR that of set recall on ERB (τ=1.00=1.00). CP also matches NDCG@10 on ERB, but swaps one pair on WixQA (τ=0.87=0.87): smolagents/GPT and Deep Agents/GPT, which both label-based metrics barely separate (by 0.005 in NDCG@10 and 0.001 in CPgold\_{gold}). On WixQA, per-item CR also swaps one pair relative to set recall (τ=0.87=0.87): smolagents/DeepSeek and Deep Agents/DeepSeek, which set recall separates by only 0.010, not significantly. On the annotated questions, Answer Correctness orders the configurations as the human grades do, with no discordant pair: τ is 0.92 because it gives 0.967 to smolagents/GPT, smolagents/DeepSeek and Deep Agents/GPT, which the annotators split into 0.933, 0.867 and 0.933. On the full benchmarks, it separates 13 of the 15 pairs significantly on both ERB and WixQA, whereas the label-free CP and CR separate at most as many pairs as their label-based counterparts (e.g., 53% against 60% for CP and CPgold\_{gold} on ERB). Every metric orders the degraded configurations correctly (τ=1.00=1.00; per-item mode for CP and CR), and the drop is largest in the precision metrics: from f=0f{=}0 to f=0.5f{=}0.5, CP falls by 40%, similarly to CPgold\_{gold} (40%) and close to NDCG@10 (43%), whereas Answer Correctness falls by 21%, about as much as the recall metrics CR (19%) and set recall (24%).

Among the frameworks (Table 6), only Syllo-Eval orders the configurations by CP exactly as CPgold\_{gold} does, in both modes: DeepEval swaps one pair on ERB and two on WixQA (τ=0.87=0.87 and 0.730.73), and OpenEvals six on ERB and two on WixQA (τ=0.20=0.20 and 0.730.73); OpenEvals separates two of the six reversed ERB pairs significantly. All frameworks rank the configurations by CR as set recall does on ERB (τ=1.00=1.00), and separate as many pairs as Syllo-Eval on CP and CR, except OpenEvals, whose CP separates more. On answers, the three frameworks order the annotated configurations similarly (τ between 0.89 and 0.93), but on WixQA Syllo-Eval separates 13 of the 15 pairs, against 12 for DeepEval and 5 for OpenEvals.

Table 5. Robustness to input growth (RQ3). Header rows give input sizes. CP: gold recall (%) on 41 ERB questions, with lists of 80 and 320 documents; in parentheses, lists scored, as an unscored list counts as zero; last column, non-gold documents accepted at 800k. CR: fact-support κ on ERB by context length. Answers: ρ with human grades (ERB) and plans: AUROC of the reward (τ2\^{2}-bench), by tercile of trace length. SC: single-call mode. Bold: best; underline: second. ∗Significantly better than the best external framework (Table 10).

| CP, gold recall (%) |
| 200k tok |
| 800k tok |
| Non-gold, 800k |
| Syllo-Eval (per-item) |
| 88.7 (41/41) |
| 88.7∗ (41/41) |
| 3∗ |
| Syllo-Eval (SC) |
| 93.7 (41/41) |
| 94.5∗ (41/41) |
| 0∗ |
| DeepEval |
| 95.9 (40/41) |
| 49.4 (25/41) |
| 24 |
| CR, fact support (κ) |
| <<40k tok |
| 40–160k |
| >>160k |
| Syllo-Eval (per-item) |
| 0.916∗ |
| 0.924 |
| 0.961 |
| Syllo-Eval (SC) |
| 0.917∗ |
| 0.923 |
| 0.974 |
| DeepEval |
| 0.874 |
| 0.934 |
| 0.957 |
| OpenEvals |
| 0.744 |
| 0.766 |
| 0.768 |
| Answers, human grades (ρ) |
| ≤≤67k tok |
| 68–544k |
| ≥≥570k |
| Syllo-Eval |
| 0.840 |
| 0.735 |
| 0.704 |
| DeepEval |
| 0.812 |
| 0.632 |
| 0.710 |
| OpenEvals |
| 0.784 |
| 0.642 |
| 0.636 |
| Plans, reward (AUROC) |
| ≤≤54k tok |
| 54–84k |
| 84–458k |
| Syllo-Eval |
| 0.965∗ |
| 0.934 |
| 0.926 |
| AgentEvals |
| 0.928 |
| 0.920 |
| 0.907 |
| OpenEvals |
| 0.624 |
| 0.540 |
| 0.527 |

#### 5.4. RQ3: Robustness to Input Size

RQ3 tests whether each judge is as accurate on large inputs as on small ones, since a judge that reads the whole input may degrade as the input grows (Liu et al., 2024). We vary the size of retrieved contexts, then of traces, and measure the cost of each design.

#### Retrieved contexts

For CP, we take the 41 ERB questions with at least three gold documents each (203 gold documents in total), and build two nested lists per question, of 80 and 320 documents (about 200k and 800k tokens): the gold documents, at the same relative position in both lists, and distractors, i.e., highest-ranked retrieved documents to which a Decision Model, Jev (TypeSafe AI, 2026), gives a probability below 0.30.3 of supporting the expected answer, applying to the question, and helping answer it. As the filter removes the documents most likely to be relevant, the purpose of the experiment is to measure gold recall.
At 200k tokens, DeepEval has the highest observed gold recall, but collapses at 800k (Table 5): 16 of its 41 samples return the wrong number of judgments and cannot be scored. On the 24 questions scored at both lengths, its recall drops by 16.8 points, mostly near the end of the list; and its 24 accepted distractors are mostly attached to a document 1 to 4 slots away from the one their reason describes.
At 800k, counting its unscored lists as zero, both modes of Syllo-Eval recover significantly more gold documents than DeepEval and accept significantly fewer distractors. Neither mode’s observed recall drops as the list grows: per-item recall is unchanged because its judgments do not depend on the list, so the experiment reused them; SC’s rises by 0.7 points. At 320 documents, mean judge cost per question was $1.04 for per-item CP, $0.74 for SC and $0.69 for DeepEval, including failed calls and accounting for verdict reuse. Table 7 reports the judge cost of the retrieval metrics on the runs of RQ1.

For CR, we used the ERB traces of RQ1, with a claim counting as supported when its gold document is retrieved, and bin them by the context length. Unlike a CP call, each per-claim call reads the whole context. Both modes of Syllo-Eval reach κ≥0.916≥ 0.916 at every length, significantly above DeepEval below 40k tokens and with no significant difference beyond, while OpenEvals stays below 0.77.

#### Traces

We split the annotated ERB answers and the τ2\^{2}-bench trajectories into terciles of trace length. In each tercile, we measure how well the scores of each framework agree with human grades (ρ) and predict the task reward (AUROC). On plans, Syllo-Eval keeps an AUROC above 0.92 in every tercile and stays 0.01–0.04 above AgentEvals, significantly so in the shortest one, while OpenEvals stays close to chance. On answers, no difference between judges is significant in any tercile, each of which holds only 7–12 incorrect answers; Syllo-Eval has the highest ρ in the two shorter terciles and is 0.006 below DeepEval in the longest. Reading the whole trace, instead, hits the judge’s context limit: Syllo-Eval-WT fits only 25 of the 60 longest ERB traces, all of which Syllo-Eval scores.

### 6. Conclusion

We presented two tools for enterprise agent evaluators: a novel comprehensive taxonomy of agent evaluation frameworks, and the novel open-source framework Syllo-Eval.

Our taxonomy organizes 9393 frameworks based on questions that reflect adoption requirements: teams can follow the taxonomy from what they can provide to the frameworks they can select.

Syllo-Eval evaluates agents post hoc from the traces they leave in the organization’s observability platform. Since it requires no additional instrumentation, it also applies to third-party and low-code agents. Its metrics, including business-oriented and user-defined ones, read only the spans they target.
For auditability, every score is stored with the spans, ground truths, judge model, and prompt version that produced it, and each report states which samples went unscored and why.

We verify, via extensive experiments on established open-source agents and enterprise benchmarks, that Syllo-Eval’s verdicts agree with human references (ρ=0.77=0.77), that on retrieved contexts of 800k tokens it recovers more gold documents than the strongest baseline (counting its unscored lists as zero), and that, by reading only the spans it targets, it scores traces too long for a judge to read whole. Without relevance labels, its retrieval metrics also rank agents in close agreement with label-based ones. Future work will locate the step that caused each failure, so that domain experts can validate each fix before the agent is evaluated again.

### Acknowledgments

We heartily thank Stefan Bejgu, Gianvito Liturri, and Francesco Cirulli for their support on this work.

### Generative AI Disclosure

Generative AI tools were used to revise and polish the text of this manuscript and to assist with coding. The authors reviewed all generated content and take full responsibility for the content of the manuscript.
