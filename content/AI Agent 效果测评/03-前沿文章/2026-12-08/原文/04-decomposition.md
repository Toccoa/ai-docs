# 原文存档｜Rethinking Decomposition: A Controlled Pilot Study of Agentic Text-to-SQL

> 来源：arXiv:2611.38183v1（cs.CL）　｜　日期：2026-11-27
> 原文链接：https://arxiv.org/abs/2611.38183
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Agentic Text-to-SQL systems often decompose complex questions into intermediate sub-questions before SQL generation. However, the independent contribution of decomposition remains unclear, as existing approaches typically combine it with other architectural components. To address this gap, we propose a controlled experimental framework to isolate the effects of decomposition and conduct a controlled pilot study using this framework. The evaluation compares 100 human-crafted natural-language question–gold SQL pairs from a real-world database and 62 additional questions from selected BIRD benchmark databases. Specifically, we compare direct generation with Large Language Model (LLM)-based manager-orchestrated decomposition under selective and forced routing, while keeping databases, schema, prompts, verification mechanisms, and evaluation protocol fixed across multiple model families. The results show no statistically significant performance improvement from manager-orchestrated decomposition under the evaluated conditions. Direct generation achieves the highest execution accuracy (90% strict, 91% normalized, 92% LLM-judge-gated) while requiring substantially fewer inference calls. Although selective decomposition occasionally solves questions that direct generation fails, these improvements are offset by errors in other cases. Moreover, decomposition more than doubles end-to-end latency without improving accuracy. Human evaluation indicates that decomposition process generally produces valid intermediate sub-questions, suggesting that downstream SQL generation and composition remain key sources of error. These findings suggest that the decomposition should be applied selectively rather than assumed to provide consistent benefits, highlighting the need for more effective routing policies and SQL composition strategies to enhance the reliability and efficiency of agentic Text-to-SQL systems.
Index Terms:
Text-to-SQL, Large Language Models, Agentic AI, Query Decomposition, Multi-Agent Systems, SQL Generation, LLM Reasoning, Controlled Evaluation
I Introduction
Large Language Models (LLMs) have significantly advanced Text-to-SQL generation, enabling natural-language interfaces for databases [1, 2]. However, reliably translating complex user questions into executable SQL remains challenging, particularly for queries requiring multi-table reasoning, nested operations, and advanced SQL constructs. To address these challenges, recent agentic Text-to-SQL systems employ multi-stage workflows that incorporate decomposition, planning, refinement, and verification before generating final queries. These approaches build on the broader insight that decomposing complex tasks into structured intermediate steps can improve reasoning performance [3, 4, 5].
However, the independent contribution of decomposition in Text-to-SQL remains unclear. Existing agentic systems typically combine decomposition with other components, including schema linking, retrieval, candidate generation, and self-correction. As a result, reported improvements cannot be directly attributed to decomposition alone. Moreover, introducing additional reasoning stages may lead to coordination and composition errors while increasing inference cost and latency [3, 6]. This raises a fundamental question: When does decomposition improve Text-to-SQL generation over direct query generation?
To investigate this question, we propose a controlled experimental framework to isolate the effects of decomposition and conduct a pilot study within this framework. In this work, decomposition refers to workflows that introduce intermediate sub-question generation and SQL composition stages between the user question and final SQL generation. Specifically, we compare direct generation with LLM-based manager-orchestrated decomposition under selective and forced routing, while keeping the database interface, schema representation, prompts, verification mechanisms, and evaluation protocol consistent across configurations. This study aims to investigate whether decomposition provides measurable end-to-end improvements and whether such improvements justify the associated computational overhead.
Our framework is evaluated on realistic relational databases with multiple interconnected tables, including a database derived from the U.S. Federal Highway Administration (FHWA) National Bridge Inventory (NBI) containing approximately 1.2 million rows across six tables [7] and two BIRD databases for cross-domain generalization [8]. The evaluation includes 100 human-crafted natural-language question–gold SQL pairs for the NBI database and 62 additional questions from the BIRD databases. Multiple LLM families and model tiers are evaluated under three reasoning policies: direct generation, selective decomposition, and forced decomposition. The system measures execution accuracy, judge-based semantic equivalence, inference cost, and end-to-end latency.
Results show that manager-orchestrated decomposition does not consistently outperform direct generation under the evaluation conditions. Direct generation reaches above 90% execution accuracies with OpenAI GPT-4o [9] while requiring substantially fewer inference calls. In contrast, forced decomposition increases latency by approximately 2–3
×
\times
without reliable accuracy improvements. Human evaluation indicates that generated sub-questions are generally valid, suggesting that downstream SQL generation and composition remain important sources of error.
The main contributions are summarized as follows:
•	• A controlled experimental framework and pilot study that isolates decomposition as an independent design choice in agentic Text-to-SQL, separating its effect from other architectural components.

•	• A systematic comparison of direct generation, selective decomposition, and forced decomposition across multiple LLM families and relational databases under a unified evaluation protocol, assessing both accuracy and computational cost.

•	• Analyses of routing behavior, sub-question validity through human evaluation, and failure modes, highlighting downstream SQL generation and composition as key remaining challenges.

II Related Work
LLM-Based and Agentic Text-to-SQL. Large language models have advanced Text-to-SQL generation through improved prompting, schema grounding, retrieval, and staged generation. DIN-SQL decomposes Text-to-SQL into schema linking, difficulty classification, SQL synthesis, and self-correction [3]. For in-context learning, DAIL-SQL investigates demonstration retrieval and ACT-SQL explores automated reasoning [10, 11], whereas CodeS focuses on fine-tuning strategies for SQL generation [12]. More recent agentic systems incorporate specialized components for decomposition, refinement, verification, and candidate selection [4, 5]. However, these approaches typically combine decomposition with other architectural improvements, making its independent contribution to end-to-end performance difficult to establish.
Reasoning Through Decomposition. Decomposition has been widely explored as a strategy for improving LLM reasoning. Chain-of-Thought (CoT), least-to-most prompting, decomposed prompting, and plan-and-solve demonstrate the potential of structured intermediate reasoning for complex tasks [13, 14, 15]. However, additional reasoning stages can increase computational cost and introduce opportunities for error propagation. Recent analyses of multi-agent LLM systems further show that failures may arise from coordination and integration between components rather than from individual reasoning steps alone [6]. Most directly related to our work, [16] find that least-to-most styled question decomposition provides little benefit for Text-to-SQL parsing on Spider [17], with finer-grained reasoning potentially increasing error propagation within a single-parser prompting framework. In contrast, our study investigates decomposition within an agentic pipeline comprising separate decomposer, solver, and composer components. We quantify its additional inference cost and use human evaluation of intermediate sub-questions to examine downstream failure sources.
Evaluation of Agentic Systems. Evaluating LLM agents requires examining not only final accuracy but also intermediate behaviors, coordination efficiency, and computational cost. Benchmarks such as AgentBench  [18] and GAIA  [19] assess multi-step reasoning and tool-use capabilities, while recent studies highlight that coordination overhead and additional failure modes that can accompany multi-agent architectures [6]. These findings motivate controlled evaluations that isolate individual architectural choices rather than comparing complete systems with multiple confounding factors. Accordingly, we investigate decomposition as a reasoning policy under a controlled framework, fixing the database, schema representation, prompts, models, verification procedure, and evaluation protocol. Our work complements agentic frameworks developed using the same FHWA data [20] and protocol-mediated multi-agent architectures [21] by focusing on the independent contribution, computational overhead, and limitations of decomposition.
III Methodology
III-A Overview
This pilot study introduces a controlled experimental framework for investigating decomposition as a reasoning policy in agentic Text-to-SQL systems (Figure 1). Given a database and a natural-language question, the framework constructs question-specific schema context, generates SQL through direct generation or LLM-based manager-orchestrated decomposition, applies a shared verification procedure, and executes the resulting query.
The reasoning policy is the primary experimental variable. Direct generation serves as the baseline, while decomposition introduces additional stages for sub-question generation, solving, and SQL composition. To isolate the contribution of decomposition, all policies use the same database interface, schema representation, prompts, LLMs, verification procedure, and evaluation protocol.
Database
Dynamic Schema-Aware
Context

Manager
Router
Direct
SQL Generation
Decompose
Sub-Query
Solvers
SQL
Composer
SQL Verification
Execute
Final SQL
Benchmark Evaluation
direct
decompose
Fig. 1: Overview of the controlled framework. All reasoning policies share identical database context and schema construction. The LLM-based manager routes queries to direct generation or an orchestrated decomposition workflow involving sub-question generation, solving, and SQL composition. All final queries are evaluated under the same verification and benchmark metrics (strict, normalized, and LLM-judge execution accuracies).
III-B Schema Construction
This study employs dynamic schema-context construction to provide question-specific database information for SQL generation. For each natural-language question, the schema module retrieves relevant tables, columns, and relationships to construct a schema context shared across all reasoning policies. This design ensures that both direct generation and decomposition-based approaches receive identical schema information, allowing performance difference to be attributed to the reasoning policy rather than variations in schema grounding.
III-C Reasoning Policies
Direct generation is compared with manager-orchestrated decomposition under the same schema context, verification procedure, and execution pipeline. In this study, decomposition refers to the introduction of intermediate sub-question generation, sub-query solving, and SQL composition stages between the original question and the final SQL generation.
III-C1 Direct Generation
Direct generation serves as the baseline policy. A single agent maps the original question and its question-specific schema context directly to one SQL query without explicit intermediate decomposition. Schema interpretation, reasoning, and query synthesis are performed within a single generation step. The resulting query then passes through the shared verification and execution pipeline.
III-C2 Manager-Orchestrated Decomposition
The decomposition policy introduces an LLM-based manager that routes questions through a multi-stage workflow consisting of decomposition, solving, and composition. The decomposer generates intermediate sub-questions and their dependency relationships. Solver agents generate SQL queries for individual sub-questions, and a composer integrates these intermediate solutions into one final SQL query. The generated query then passes through the same verification and repair pipeline as direct generation. For composition retries, an optional stronger model is used. The initial composition attempt always uses the same model as the decomposer and solver agents. The stronger model is invoked only when composed query is rejected and requires recomposition.
Three routing conditions are evaluated: direct, where all questions are solved without decomposition; selective decomposition, where the manager decomposes questions requiring two or more distinct computational stages; and forced decomposition, where the manager is instructed to decompose by default, reserving single-step plans for trivial lookups. The selective and forced policies use identical prompts except for the routing policy instructions. Although forced routing increases decomposition frequency, the manager still makes the final routing decision and may produce single-step plans. In practice, the two policies differ substantially as forced routing decomposes 72–97 of the 100 questions, compared with 10–36 under selective routing (Table I).
III-D Verification and Execution
Generated SQL queries from all policies pass through the same SQL validation and repair procedure before execution. The validator checks SQL validity, executes the query, and provides execution feedback for up to two repair attempts. Decomposition-based policies additionally apply reference-free semantic checks to intermediate sub-questions and final query alignment. These checks do not access gold SQL or reference answers.
After validation and any necessary regeneration attempts, the final SQL query is executed against the database and evaluated using the shared benchmark protocol. Applying the same verification, repair, execution, and evaluation procedures across policies ensures that observed performance differences primarily reflect the reasoning strategy rather than variations in downstream processing.

Accuracy (%)
Policy
Base
Retry
Route
n
dec
n_{\text{dec}}
EX

strict
{}_{\text{strict}}
EX

norm
{}_{\text{norm}}
+Gated
+All Judge
Avg
D
gpt-4o
D
gpt-4.1
D
gpt-4.1-mini
D
gpt-4o-mini
M
gpt-4o
SD
M
gpt-4o
FD
M
gpt-4.1
gpt-4o
SD
M
gpt-4.1
gpt-4o
FD
M
gpt-4.1-mini
gpt-4o
SD
M
gpt-4.1-mini
gpt-4o
FD
M
gpt-4o-mini
gpt-4.1-mini
SD
M
gpt-4o-mini
gpt-4.1-mini
FD
TABLE I: Accuracy on the 100-question NBI benchmark under dynamic schema construction. Policy: D = direct generation, M = LLM-based manager-orchestrated decomposition. Route: SD = selective decomposition, FD = forced decomposition.
n
dec
n_{\text{dec}}
reports the number of questions routed through decomposition. EX

strict
{}_{\text{strict}}
is strict execution accuracy (1% numeric tolerance, columns matched by name); EX

norm
{}_{\text{norm}}
applies the same comparison with value-based column matching and a 5% tolerance to account for column aliasing and reordering. Both are deterministic comparators. +Gated only adds judge rescues that the row judge confirms or the semantic judge attributes to a mechanical mismatch, while +All Judge adds every accepted rescue and so upper-bounds the judge contribution. Avg is the mean of EX

strict
{}_{\text{strict}}
and +All Judge.
III-E Evaluation Protocol
The framework is evaluated using accuracy and efficiency metrics under a consistent scoring procedure across all reasoning policies. Gold SQL or reference answers are withheld from the generation and verification stages and only reserved for evaluation. The evaluation consists of execution-based correctness, judge-gated semantic recovery, and computational efficiency.
III-E1 Execution Accuracy
Execution accuracy is the primary evaluation metric, measuring the percentage of questions for which the generated SQL produces the same result as the gold SQL when executed on the database. Result comparison is permutation-invariant, which ignores row ordering, tolerates column aliasing and column ordering differences, and allows an
α
\alpha
% relative tolerance for numerical values. This pilot study reports two execution accuracy: i) Strict execution accuracy, EX

strict
{}_{\text{strict}}
, uses column-name matching with 1% relative tolerance for numerical values; and ii) Normalized execution accuracy, EX

norm
{}_{\text{norm}}
, applies the same comparison with value-based column matching with a 5% relative tolerance, accommodating difference in column aliases and ordering. Both metrics use deterministic result comparators. Questions with non-executable gold SQL are excluded from evaluation across all policies because no valid reference result can be obtained.
III-E2 Judge-Gated Accuracy
Judge-gated accuracy extends execution accuracy by recovering cases that fail strict comparison but may be semantically equivalent to the gold answer. It applies two LLM-based rescue checks [22]: i) a result level judge, which compares the generated and gold result sets in the context of the natural-language question; and ii) an SQL judge, which assesses the semantic equivalence of the generated and gold queries. A failed case is recovered only when the result-level judge confirms that the generated results correctly answer the question, or when the SQL judge confirms query equivalence and the remaining differences fall into predefined categories, such as column ordering, additional projected columns, alias naming, value formatting or row ordering. Judge-based recovery applies only to cases that fail strict execution comparison and never overrides an execution-correct prediction. Both measures are reported separately. To reduce self-agreement bias, the judge model is selected from a different model family than the SQL generator.
III-E3 Efficiency Measurement
Computational efficiency is evaluated using LLM call volume and end-to-end latency to quantify the computational overhead introduced by additional reasoning stages. Since verification, repair, execution, scoring, and cost accounting are consistent across all conditions, these metrics capture the computational trade-offs associated with each reasoning policy.
IV Experimental Results and Analysis
This section presents a pilot evaluation of decomposition under controlled reasoning policies. It compares direct generation with selective and forced decomposition, examining routing behavior, failure modes, computational cost, and preliminary cross-domain generalization.
Fig. 2: Strict execution accuracy, EX

strict
{}_{\text{strict}}
, (%) on NBI by SQL difficulty level (20 questions per level; L1 is the simplest and L5 the most complex), with one panel per reasoning policy.
IV-A Experimental Setup
IV-A1 Benchmarks
The primary evaluation uses a benchmark derived from the FHWA’s NBI. NBI provides a realistic testbed for analytical Text-to-SQL workloads, combining a large, normalized government database with domain-specific classification codes maintained in lookup tables, reflecting characteristics of enterprise databases. Furthermore, its specialized domain is relatively underrepresented in existing public Text-to-SQL benchmarks. The benchmark contains 100 hand-crafted natural-language questions with corresponding gold SQL queries over a six-table relational database, including bridges (569,864 records) and inspections (624,193 records). Questions were manually authored and verified by database experts, and the gold SQL queries and their execution results were checked for consistency. The questions are evenly distributed across five SQL difficulty levels, from single-table aggregation (L1) to window functions and common table expressions (L5). Appendix B provides detailed database statistics. Additional experiments on two BIRD databases, california_schools (30 questions) and financial (32 questions), provide cross-domain evaluation.
IV-A2 Models and Policies
The NBI experiments evaluate four OpenAI models: GPT-4o, GPT-4.1, GPT-4.1 mini, and GPT-4o-mini [9, 23], with Claude Sonnet 4.6 serving as the judge for judge-gated accuracy. For BIRD, the model-family roles are reversed: Claude models [24, 25] generate SQL and OpenAI models serve as judges. All models are evaluated under three reasoning policies: direct generation, selective decomposition, and forced decomposition. Direct generation produces SQL directly from the question and schema, while manager-orchestrated policies introduce decomposition, sub-query solving, and composition stages.
IV-A3 Evaluation Protocol
All policies use consistent databases, schema representations, prompts, and verification procedures. Performance is measured using execution accuracy and judge-gated accuracy, while efficiency is measured through LLM call volume and end-to-end latency. Statistical significance is evaluated using McNemar’s exact test on paired strict execution accuracy with 95% confidence intervals reported for paired accuracy differences.
IV-A4 Human Evaluation
Human evaluation examines the quality of sub-questions generated by forced decomposition. It covers 258 sub-questions from 82 decomposed queries, assessing their validity and relevance to the original questions. Detailed evaluation procedures and inter-annotator agreement statistics are provided in Appendix A.
Fig. 3: Decomposition routing by SQL difficulty level across models (20 questions per level). A question is counted as decomposed when its generated plan contains multiple sub-questions. (a) Selective routing. (b) Forced routing (decompose by default). Since routing remains model-driven, forced routing does not achieve full coverage, decomposing 72–97 of 100 questions depending on the model.
IV-B Overall Comparison of Reasoning Policies
Table I compares direct generation with manager-orchestrated decomposition under selective and forced routing. Direct generation achieves the strongest overall performance, with GPT-4o reaching 90% strict execution accuracy and 93% judge-gated accuracy.
IV-B1 Limited Gains from Decomposition
Neither selective nor forced decomposition yields a statistically significant improvement over direct generation. Selective decomposition underperforms the direct baseline across all models. For GPT-4o, for example, strict accuracy decreases from 90% with direct generation to 85% with selective decomposition. Forced decomposition increases decomposition coverage but does not improve accuracy, with the best configurations reaching 86% strict accuracy. These findings suggest that additional reasoning stages do not consistently translate into better SQL generation under the evaluated conditions.
IV-B2 Effects of Judge-Gated Evaluation
Judge-based evaluation recovers semantically equivalent outputs that fail strict comparison, increasing accuracy by 2-4 percentage points across configurations. However, these recoveries do not change the relative ranking of reasoning policies, with direct generation remaining the strongest approach.
IV-B3 Model Capability Versus Additional Reasoning
Performance improvements are more consistently associated with stronger base models than additional decomposition stages. Direct generation improves from 82% accuracy with GPT-4o-mini to 90% with GPT-4o, whereas selective decomposition improves from 79% to 85%. These results suggest that, under the evaluated configurations, increasing model capability provides more consistent performance gains than introducing additional coordination stages.
IV-C Routing Behavior and Effectiveness
IV-C1 Complexity-Aware Routing
Figure 3a shows that selective routing generally aligns with SQL difficulty. Stronger models concentrate decomposition on L4–L5 queries and rarely decompose simpler ones, whereas GPT-4o-mini applies decomposition more broadly. Decomposition is primarily assigned to structurally complex queries involving nested sub-queries, window functions, and common table expressions. However, overall coverage remains limited, with only 10–36 questions decomposed depending on the model (Table I).
IV-C2 Routing Effectiveness
Despite aligning decomposition strategies with query complexity, difficulty-aware routing does not consistently improve execution accuracy. Figure 2 shows relatively comparable performance across policies on L1–L3 (from 85% to 100%) but large differences emerge on more difficult queries (L4–L5). For GPT-4.1 mini, forced decomposition improves L5 accuracy from 60% to 65%, while selective decomposition reduces to 55%. However, overall accuracy remains slightly lower than direction generation (85% vs 86%). For GPT-4o, both decomposition strategies reduce L5 accuracy from 80% to 70% and overall accuracy from 90% to 85% and 86%, respectively. These results suggest that decomposition provides limited benefits on complex queries and does not consistently improve overall performance.
IV-C3 Limits of Complexity-Based Routing
Increasing decomposition coverage does not improve performance. Forced routing decomposes 72–97 questions depending on the model (Figure 3b; Table I), yet does not outperform direct generation. These results show that query complexity is insufficient to predict when decomposition will improve SQL generation. Effective routing must therefore consider the expected benefit of additional reasoning rather than relying only on complexity.
IV-D Reasoning Policy Complementarity
Table II compares direct generation and manager-orchestrated decomposition at the question level using strict execution accuracy, highlighting recovered questions and newly introduced errors.
IV-D1 Selective Decomposition
Selective decomposition shows strong agreement with direct generation. Both policies produce correct SQL for 84 questions and fail on the same 13 questions, agreeing on 97 of 100 questions. Decomposition recovers one additional question but introduces two new failures, providing limited complementary benefit.
IV-D2 Forced Decomposition
Forced decomposition increases disagreement without improving overall accuracy. It corrects five questions incorrectly answered by direct generation, but introduces six failures on questions where direct generation succeeds, leaving the manager correct on 85 questions despite substantially increasing decomposition usage.
IV-D3 Paired Question-Level Analysis
Since all policies are evaluated on the same questions, comparisons are paired at the question level. Most predictions are identical across policies (97% for selective routing and 89% for forced routing), with aggregate performance differences driven by the relatively few questions whose outcomes change. Overall, decomposition occasionally recovers failures from direct generation, but these gains are not consistently larger than the failures it introduces.
IV-D4 Statistical Significance
McNemar’s exact tests indicate no significant difference between direct generation and either policy. For GPT-4.1 mini, selective and forced decomposition both reduce accuracy by 1 percentage point with (95% confidence interval of
[
−
+
]
[-4.4,+2.4]
) and (
[
−
+
]
[-7.5,+5.5]
) relative to direct generation, respectively. These intervals show that decomposition does not produce a large improvement in accuracy.
Overall, decomposition provides limited complementary benefits, with recovered failures offset by newly introduced errors.
Selective routing: 10 decomposed, all at level 4
Questions (
n
=
n{=}100
Mgr correct
Mgr wrong
Total
Direct correct
Direct wrong
Total
Forced routing: 72 decomposed, GPT-4o composer retry
Questions (
n
=
n{=}100
Mgr correct
Mgr wrong
Total
Direct correct
Direct wrong
Total
TABLE II: Per-question agreement between direct generation and manager policies on 100 questions with GPT-4.1-mini under strict execution accuracy for selective and forced decomposition. For forced routing, GPT-4o, a more capable model, is used to recompose the output if the initial attempt fails.
IV-E Failure Analysis
This section examines whether decomposition failures originate from intermediate reasoning or downstream SQL generation and composition.
IV-E1 Intermediate Decomposition Quality
Human evaluation indicates that invalid decomposition is not the primary source of errors. Across 258 generated sub-questions from 82 forced-decomposition questions, 96.9% were judged valid, and only 92.7% of decomposed questions contained valid sub-questions (Table V). This indicates that the manager generally produces meaningful intermediate tasks, although valid decomposition does not guarantee correct final SQL. Errors may still arise during intermediate query generation, integration, or scoping.
IV-E2 Surface-Form Divergence
Some failures arise from output differences rather than semantic errors. The composition stage may introduce additional columns or alternative projections that fail the strict execution comparison. For example, a query asking “which states have an average bridge age older than the national average” returns an additional state_code column. Although semantically equivalent, this result fails strict comparison and is recovered through judge-gated evaluation.
IV-E3 Semantic Errors in Composition
Other failures involve incorrect global semantics that persist after judge evaluation. For example, a question requesting the top 15 states by bridge count together with rankings by average bridge age and total deck area requires rankings to be computed across all states before selecting. Instead, the manager computes rankings after filtering to the top 15 states, producing an incorrect result. Although the decomposition identifies the necessary sub-tasks, the composition stage fails to preserve global semantics.
Overall, these findings suggest that decomposition quality is not the primary bottleneck. The greater challenge lies in generating and composing intermediate SQL solutions while preserving global semantics.
IV-F Accuracy-Efficiency Trade-off
Table III compares inference cost across reasoning policies using GPT-4.1 mini. Direct generation requires one generation call per question with an average latency of 6.1 seconds. Selective and forced decomposition increase latency to 12.8 seconds (2.1
×
\times
) and 20.3 seconds (3.3
×
\times
), respectively, due to additional routing, sub-question generation, SQL generation, composition, and verification stages. However, the computational overhead does not yield consistent accuracy improvements, indicating an unfavorable accuracy-cost trade-off under the evaluated settings. These results suggest applying decomposition selectively rather than as a default Text-to-SQL pipeline.
Configuration
Latency
vs. direct
Gen. calls/ques.
Direct
6.1 s
×
\times
Manager (Selective)
12.8 s
×
\times
≥
\geq
2 (+ decomp.)
Manager (Forced)
20.3 s
×
\times
∼
\sim
N
+
N{+}2
TABLE III: Inference cost comparison on the NBI using GPT-4.1-mini.
IV-G Cross-Domain Generalization
To assess generalization, all three reasoning policies are evaluated on two BIRD databases, reversing the model-family roles by using Claude generators and an OpenAI judge. Table IV shows that NBI findings extend across additional database domains and model families. Direct generation with Claude Sonnet achieves the highest accuracy on both databases, while decomposition matches or underperforms its direct-generation baseline across all configurations. Model capability dominates routing policy: replacing Claude Haiku with Claude Sonnet under direct generation improves strict execution accuracy by 13.3 and 15.6 percentage points on the two databases, respectively, exceeding the gains associated with any routing change.
A stronger composer also improves decomposition performance: on california_schools, using a stronger model for composition raises Claude Haiku’s accuracy from 36.7% to 43.3%, although it remains below direct generation with Claude Sonnet. This suggests that additional model capability at the composition stage can partially mitigate decomposition errors, but does not eliminate the overall advantage of direct generation.

Execution accuracy (%)
Policy
Base
Retry
Route
n
dec
n_{\text{dec}}
EX

strict
{}_{\text{strict}}
EX

judge
{}_{\text{judge}}
+Gated
+All Judge
Avg
california_schools (30 questions)
D
sonnet
D
haiku
M
sonnet
SD
M
sonnet
FD
M
haiku
SD
M
haiku
FD
M
haiku
sonnet
SD
M
haiku
sonnet
FD
financial (32 questions)
D
sonnet
D
haiku
M
sonnet
SD
M
sonnet
FD
M
haiku
SD
M
haiku
FD
M
haiku
sonnet
SD
M
haiku
sonnet
FD
TABLE IV: Cross-Domain Evaluation on BIRD. Generalization evaluation on two databases from the BIRD benchmark using Claude-based generators and an OpenAI judge. Policy: D = direct generation, M = manager-orchestrated decomposition. Retry indicates the stronger model used for composer retry when enabled; “–” indicates no retry. Route: SD = selective decomposition, FD = forced decomposition.
n
dec
n_{\text{dec}}
reports the number of questions routed through decomposition. EX

strict
{}_{\text{strict}}
denotes strict execution accuracy; EX

judge
{}_{\text{judge}}
, +Gated, and +All Judge report accuracy under increasingly permissive judge-based equivalence criteria.
V Discussion
Decomposition and End-to-End Performance. Decomposition often produces valid sub-questions, but this does not guarantee correct intermediate SQL or final query composition. Additional reasoning stages introduce opportunities for errors that can offset the benefits. These findings highlight downstream SQL generation and composition as important challenges in agentic pipelines.
Conditional Benefits of Decomposition. The effectiveness of decomposition depends on model capability and query complexity. It may benefit weaker models on complex queries, while stronger models perform more consistently through direct generation. Cross-domain experiments also suggest that stronger composition capabilities can mitigate decomposition errors. However, decomposition offers no consistent advantage, as its effectiveness depends on the ability of models to solve and integrate intermediate tasks reliably.
Implications for Agentic Text-to-SQL Design. Decomposition should not be treated as a default component of agentic Text-to-SQL systems. Direct generation offers a more efficient approach when models can adequately handle queries, whereas decomposition may be useful when its expected benefits justify additional inference costs. Effective routing should consider not only query complexity but also the likelihood that additional reasoning improves the final result. Improving SQL composition and preserving global query semantics remain important directions for more reliable agentic systems.
VI Conclusion
This work proposes a controlled experimental framework for evaluating manager-orchestrated decomposition as a reasoning policy in agentic Text-to-SQL and conducts a pilot study using this framework. This framework isolates the decomposition effects by holding the database interface, schema representation, verification procedure, and evaluation protocol fixed. Under the evaluated settings, decomposition does not significantly outperform direct generation, which achieves the highest execution accuracy (90% strict, 91% normalized, and 92% LLM-judge-gated), compared with 85% for selective and 86% for forced decomposition under strict execution accuracy. Although decomposition occasionally corrects errors made by direct generation, these gains are offset by newly introduced failures. Moreover, decomposition increases inference cost, resulting in a
×
3\times
increase in end-to-end latency without consistent accuracy improvements. Human evaluation indicates that intermediate sub-questions are generally valid, suggesting that downstream SQL generation and composition remain key sources of error. Additional experiments on BIRD provide preliminary support for these findings across database domains and model families. Overall, decomposition should be applied only when its expected benefits justify the computational cost and potential failure risks, motivating more effective routing and SQL composition strategies.
Limitations
This pilot study provides a controlled analysis of reasoning policies for agentic Text-to-SQL, but several limitations define the scope of the conclusions.
Benchmark Scope. The primary evaluation uses 100 natural-language questions over a relational database derived from the FHWA’s NBI. Although the benchmark covers SQL patterns from simple aggregation to window functions and common table expressions, it does not represent the full diversity of enterprise-scale analytical workloads. Experiments on two BIRD databases provide additional cross-domain evidence, but broader evaluations are needed to establish generalizability.
Schema and Architecture Scope. The study maintains a consistent schema-context construction across reasoning policies to isolate the decomposition effect. However, larger databases may introduce additional challenges in schema retrieval, context selection, and grounding. It also evaluates only one manager-based framework, leaving alternative approaches, such as using decomposed questions as context for direct generation, unexplored.
Model Coverage. The experiments evaluate proprietary models from OpenAI (GPT-4o, GPT-4.1, and GPT-4.1 mini) and Anthropic (Claude Sonnet 4.6 and Claude Haiku 4.5). The findings may not generalize to open-weight models or Text-to-SQL-specialized systems, which may exhibit different capabilities and cost-performance characteristics.
Evaluation Limitations. Execution accuracy is the primary metric, supplemented by judge-gated evaluation for semantically equivalent outputs that fail strict comparison. However, execution against a single database instance cannot guarantee equivalence across all possible database states, and LLM-based judges may introduce additional evaluation uncertainty. Therefore, strict execution accuracy and judge-gated accuracy are reported separately.
Statistical Uncertainty. The benchmark contains 20 questions per SQL complexity category, with selective routing evaluated on smaller subsets. Despite paired evaluation on identical questions, the limited benchmark size reduces statistical power. The 95% confidence intervals for paired differences span approximately
±
\pm
3–7 percentage points, limiting the ability to detect small effects. Thus, differences between configurations should be interpreted cautiously.
Computational Transparency and Model Accessibility. Because the evaluated models are accessed through commercial API’s, their parameter counts and serving infrastructure are unavailable. We therefore report observable computational metrics, including API calls, latency, and model usage per pipeline stage.
Ethical Considerations
This work evaluates Text-to-SQL generation using publicly available datasets without personally identifiable information, including the FHWA’s National Bridge Inventory and BIRD benchmarks. Human evaluation was limited to model-generated decomposition outputs, with no access to private databases or sensitive data. Experiments used commercial LLMs via API without transmitting confidential information. As generated SQL may contain errors, practical deployment should incorporate appropriate validation, particularly for high-impact applications. This work aims to advance reliability and responsible use of agentic Text-to-SQL systems.
Acknowledgments
The authors acknowledge the Federal Highway Administration (FHWA) for providing public datasets that were essential to the testing and evaluation of this work.