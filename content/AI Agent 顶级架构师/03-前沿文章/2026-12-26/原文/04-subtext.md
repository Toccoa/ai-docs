# 原文存档｜Subtext: Condensing and Serving Knowledge for Data Agents at Tencent WeData

> 来源：arXiv 2612.21432　｜　日期：2026-12-14
> 原文链接：https://arxiv.org/abs/2612.21432
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

At Tencent, we deploy data agents that use large language models (LLMs) to interpret natural language queries, autonomously retrieve, analyze, and process data in the enterprise data warehouse, and directly generate business insights. However, enterprise data rarely makes explicit the business semantics and metric conventions required for an LLM to map an underspecified query to the appropriate tables, columns, and computation logics. We present Subtext, an AI-native knowledge base for data agents that organizes enterprise data knowledge into a progressive four-layer structure comprising table-level augmented metadata, column-level augmented metadata, profiling data, and lineage data. To construct the augmented metadata for tables and columns, Subtext synthesizes business semantics from ad hoc SQL queries through a Map-Reduce pipeline.
We construct profiling data by inferring semantic types and statistically characterizing column values, thereby enabling agents to formulate executable predicates and identify valid operations.
We extract lineage data from production SQL queries by combining abstract syntax tree analysis with LLM-based reasoning. We further distill three insights from industrial practice: knowledge should align with each stage of the workflow, retain only decision relevant content, and be represented as concise semantic text suitable for LLM reasoning.
To update knowledge efficiently at warehouse scale, Subtext adopts selective recomputation, which consolidates recurring evidence into classes and triggers record refreshes as these classes evolve.
Subtext improves execution accuracy for every evaluated agent, with average relative gains of 60.58% and 52.08% across three baselines on WeSQL and Spider 2.0 Lite. In production, Subtext has operated continuously for 18 months and enriched 8.7 million tables.

#### Keywords:

### 1. Introduction

Enterprise data warehouses underpin data-driven decision making in large organizations (Jiang et al., 2025). At Tencent, the WeData platform manages a data warehouse of 14.3 million tables and serves nearly ten thousand internal users, who collectively issue an average of 212 thousand ad hoc queries per day. Answering each query typically follows the same workflow. Users first locate the tables and columns relevant to the question, then write SQL to retrieve and process the data, and finally analyze the results to derive insights that inform business decisions (Castro Fernandez et al., 2018; Lei et al., 2025; Zhu et al., 2025). At this scale, data discovery and SQL development often consume the vast majority of human effort, leaving limited capacity for the result analysis and decision-making activities that ultimately create business value.

Figure 1. Empirical manifestations of three challenges of data agents on WeData. (a) Most tables and columns lack comments. (b) Field-level schema linking recall peaks after adding augmented metadata (+Meta) and drops as profiling (+Prof.), lineage (+Lin.), and all knowledge (All) are added. (c) Up to 28% of tables change their production SQL queries within a month.

To reduce this burden, we build a data agent on WeData leveraging LLMs to understand natural language questions and autonomously carry out this workflow, from data discovery and SQL generation to result analysis.
However, our deployment shows that, beyond the capability of the underlying LLM, enterprise knowledge plays an even more critical role.
Consider the question “What was the 7-day retention rate of new users acquired through the mini-program channel in June 2026?”
Although clear to users, answering this question requires domain knowledge absent from the text. First, the agent must identify the user registration table among hundreds of candidates with similar names, yet table comments are often missing or misleading. Second, it must understand value storage. While the query specifies June 2026, the partition column ds stores dates as strings like 20260601, causing standard date filters to execute successfully yet return no rows. Third, it must apply the business definitions of new users and retention rates, which remain undocumented and implicit in historical SQL queries.

Motivated by the importance of data knowledge, we build a knowledge base to guide our data agent. However, constructing, consuming, and maintaining such knowledge in practice poses three challenges, as illustrated on WeData in Figure 1.

• 
Latent business semantics. The business semantics required to answer user questions are rarely recorded explicitly in the warehouse. As shown in Figure 1(a), comments are missing for the majority of both tables and columns on WeData. Many of the remaining comments are automatically generated at table creation, typically derived from field names or DDL templates and thus carrying little business meaning, whereas manually annotated comments account for only a small minority. As a result, existing metadata alone is insufficient for an LLM to map user questions onto the relevant tables and columns, leaving a semantic gap between user questions and the warehouse.

• 
Complex knowledge context. Intuitively, providing more knowledge should help a data agent better understand the warehouse. However, we observe the opposite when the supplied context contains more information than is needed for the current decision. As shown in Figure 1(b), supplementing raw schemas with augmented metadata substantially improves recall in schema linking (i.e., mapping user queries to relevant tables and columns), whereas further additions of profiling and lineage data progressively diminish this improvement. Although accurate, these additional details are irrelevant to identifying the target tables and columns and distract the LLM from the user question.

• 
Frequent knowledge updates. Enterprise data warehouses evolve continuously, so the knowledge derived from them becomes outdated over time and requires frequent updates. As shown in Figure 1(c), thousands of tables in WeData undergo schema changes each week, and the production SQL associated with more than ten thousand tables is modified, with each change potentially invalidating the corresponding knowledge. Such stale knowledge is not merely unhelpful but can be harmful. Because the agent relies on the knowledge base, outdated semantics or metric definitions can lead it to generate SQL that executes successfully but returns incorrect answers.

These challenges hinder the practical deployment of data agents, which leads us to ask here:

How can we construct, consume, and maintain the knowledge that data agents need to understand enterprise data warehouses reliably?

To answer the question, we propose Subtext, an AI-native knowledge base for data agents. We introduce three dedicated techniques that address the corresponding challenges across knowledge construction, knowledge consumption, and knowledge maintenance:

❶ 
Knowledge construction. We bridge the semantic gap with four types of knowledge. Table and column augmented metadata captures business semantics for data retrieval and is synthesized from ad hoc SQL by a Map-Reduce pipeline, which extracts local semantics from individual queries and reconciles them across queries. Profiling data captures value formats and constraints for writing executable queries and is derived from sampled values through semantic type inference and type-specific statistics. Lineage data captures the transformation logic between upstream and downstream tables and is extracted from production SQL by an AST LLM architecture that constrains LLM reasoning to a verified abstract syntax tree.

❷ 
Knowledge consumption. We design a progressive knowledge disclosure strategy grounded in an empirical analysis of how each type of knowledge supports workflow stages of the data agent (i.e., schema linking, SQL generation and Python analysis). Our analysis shows that effective knowledge consumption requires routing knowledge according to the workflow stage, selecting decision relevant content for each stage, and converting the payload into compact semantic text for LLM reasoning.

❸ 
Knowledge maintenance. We observe that warehouse activity produces large volumes of recurring evidence, while knowledge construction requires recomputing a record from its supporting evidence. We propose selective recomputation, which organizes SQL workloads and profiled values into evidence classes and triggers record refreshes on class changes and schema events.

Figure 2. Overview of the Subtext framework featuring the progressive knowledge base and the LangData data agent.

We evaluate Subtext through paired comparisons between our data agent LangData and three baselines on our internally constructed WeSQL benchmark and Spider 2.0 Lite. Subtext outperforms all baselines, yielding average relative gains in execution accuracy of 60.58% and 52.08% across the baselines on the two benchmarks, respectively. Ablation studies show that Map Reduce metadata synthesis and AST LLM lineage extraction outperform direct synthesis, and that profiling data improves accuracy while cutting runtime tool calls and tokens. Error analysis shows that incorrect knowledge records account for only 4.96% of failures, with most remaining failures arising in agent-side reasoning. In production, Subtext materializes augmented metadata for 8.7 million tables on a platform containing 14.3 million tables and 130 million fields.

The primary contributions are as follows:

• 
We identify three challenges in constructing, consuming, and maintaining the knowledge that data agents need on enterprise data warehouses: latent business semantics, complex knowledge context, and frequent knowledge updates.

• 
To address these challenges, we propose Subtext, a knowledge base for data agents that constructs four types of knowledge: table augmented metadata, column augmented metadata, profiling data, and lineage data. Subtext supplies this knowledge to the agent through progressive disclosure, continuously monitors changes in its supporting evidence, and refreshes affected records through selective recomputation.

• 
We evaluate Subtext on the internal WeSQL dataset and the public Spider 2.0 Lite benchmark, where it improves retrieval recall and execution accuracy across all baselines. In production, Subtext has served the data agent on WeData for 18 months and enriched 8.7 million tables.

• 
We summarize three lessons from operating Subtext. Knowledge coverage should follow query demand rather than warehouse size. A stronger constructor model matters most for metadata and adds no online latency. Maintenance should follow shifts in supporting evidence rather than raw warehouse activity.

### 2. Preliminaries

In Tencent, WeData serves as the company-wide platform for big data development and governance. Over years of operation, it has accumulated a data warehouse comprising 14.3 million tables, supported by about 520 thousand production SQL queries scheduled daily. This warehouse serves nearly ten thousand internal users across business units, who collectively issue an average of 212 thousand ad hoc queries per day. As a result, much of their effort is spent locating data and writing SQL rather than analyzing results.

What these users ultimately need is the answer to an analytical question, which they naturally express in natural language. To relieve them of the intermediate data work, we design LangData, a data agent that takes such a question, autonomously retrieves and analyzes the relevant data, and returns the answer. Answering such a question correctly depends on knowledge about the tables, values, and business conventions behind the data.

Figure 3. The Map-Reduce pipeline for metadata synthesis.Map-Reduce metadata synthesis pipeline. Given ad hoc queries, table schema, and domain knowledge, the Map stage extracts per-query local descriptions capturing distinct column roles and intents, and the Reduce stage merges multi-roles and resolves conflicts to produce augmented table metadata, column metadata, and query examples.

Raw data sources.
The knowledge required to answer such questions accurately is not directly available. Instead, relevant evidence is distributed across the raw data sources accumulated by WeData during daily operations. We construct Subtext from the following three categories of raw data sources.

• 
Raw metadata. Each table has a schema that specifies the table name, column names, and column types. Some tables and columns include comments provided by data owners, whereas the comments for many others are missing or automatically generated. Raw metadata therefore provides structural evidence but offers only limited semantic information.

• 
Production SQL. Production SQL is executed periodically by the scheduling system to generate tables. In addition to the transformation logic, it is often accompanied by job descriptions and developer comments that explain the purpose of each processing step. Production SQL provides the primary evidence for data lineage and the semantics of derived columns.

• 
Ad hoc SQL. Ad hoc SQL consists of exploratory queries submitted by data analysts. Some of these queries include code comments that explain filtering criteria or metric definitions. These queries reveal observed usage patterns, such as associations between columns and join conditions, thereby providing behavioral evidence about business semantics.

Problem formulation.
To describe knowledge construction precisely, we formalize these raw data sources as follows. Let 𝒯={t1,t2,…,tN}T=\{t\_{1},t\_{2},,t\_{N}\} denote the set of tables on the platform. For each table tit\_{i}, let 𝒞iC\_{i} denote its columns and let sis\_{i} denote its schema context, comprising the table name, column names, data types, and raw comments. Each table is further associated with a set of production SQL queries 𝒫iP\_{i}, a set of ad hoc SQL queries 𝒬iQ\_{i}. Because a query that executes successfully may still produce a wrong result, we evaluate data agents by end-to-end execution accuracy, defined as the fraction of questions for which the final answer returned to the user is correct. Given these raw data sources, the goal of Subtext is to improve this execution accuracy by constructing and maintaining knowledge records as the underlying evidence evolves.

### 3. Subtext Overview

Figure 2 shows the architecture of overall system, which pairs our data agent LangData with Subtext as its knowledge foundation.

Data agent.
LangData includes the following three stages:

• 
Schema linking. For each request, the metadata search service of WeData returns a pool of a few hundred candidate tables, over which this module performs schema linking in two steps, namely coarse-grained recall and fine-grained pruning. The recall step retains the candidates that are potentially relevant to the query, and the pruning step identifies the minimal subset of tables sufficient to answer the query.

• 
SQL generation. After schema linking identifies the required tables, the agent generates SQL queries to retrieve the data needed to fulfill the request. Rather than encoding the entire analysis in SQL, the agent limits each query to a single retrieval step involving only simple predicates and aggregations.

• 
Python analysis. Finally, the agent writes Python code to perform the analysis and computation. The agent executes the code in a sandbox and iteratively refines it based on execution feedback until the task is complete, before validating the resulting outputs and synthesizing them into interpretable conclusions.

Knowledge base.
To support LangData across this workflow, we design Subtext as a knowledge base that turns the raw data sources above into reusable knowledge records, which are materialized offline and supplied to LangData at runtime. Subtext comprises four types of knowledge:

• 
Augmented table metadata. This metadata retains the original table_name and adds a recording_granularity field that specifies the unit of observation represented by each row, such as a day or an hour. The table_description field describes the content of the table, the business entity, and its typical use cases.

• 
Augmented column metadata. It preserves column_name and column_type from the source schema and adds a column_description field that specifies the business meaning and analytical role of each column, such as whether it serves as a dimension or measure. The related_keys field records the keys associated with the column and provides evidence for joins across tables.

• 
Profiling data. The profiling process first maps the physical type of each column to its semantic business type, which is recorded in semantic_type. For example, an int column containing values such as “20260809” is identified as a date. The distribution field then summarizes relevant value statistics, such as the minimum and maximum values or the set of valid categorical values, while the samples field provides representative values.

• 
Lineage data. At the table level, these data summarize how the target table is derived from its source tables. They record the data scope, including the row granularity, the filters built into the table, and the physical sources, as well as the join keys and the provenance of each dimension field. For each metric field, they record its final calculation logic, such as a SUM aggregation or a CASE expression, together with the granularity of its formation.

Subtext supports LangData by aligning these four knowledge types with the workflow. Augmented table and column metadata guide the table retrieval in schema linking, profiling data informs SQL generation, and lineage data supports Python analysis. Shallower layers cover more tables at lower cost whereas deeper layers are materialized on demand, so LangData receives the minimal knowledge needed at each stage. The next section details the techniques for constructing, providing, and maintaining this knowledge.

### 4. Key Techniques

#### 4.1. Knowledge Construction

#### 4.1.1. Table and Column Augmented Metadata

Raw metadata often lacks the business semantics required for schema linking, forcing an LLM to infer table relevance solely from ambiguous names and data types. Ad hoc SQL queries provide complementary behavioral evidence by revealing how analysts use tables in practice, including column associations and join conditions. We therefore infer table and column semantics from the ad hoc queries that reference them. However, this evidence is distributed across many queries, and synthesizing the entire collection directly in one LLM call often yields inaccurate or incomplete annotations for two reasons. First, a column may serve different roles across queries.
Aggregating these queries before interpretation can therefore obscure query-specific semantics.
Second, interpreting individual queries and reconciling evidence across queries require distinct reasoning operations. As shown in Figure 3, we thus adopt a Map-Reduce pipeline that first extracts local semantic evidence from each query and then reconciles it across all representative queries of the table.

Mapping individual queries.
For each table tit\_{i}, the Map stage applies an LLM to each associated ad hoc query qj∈𝒬iq\_{j}Q\_{i}, where 𝒬iQ\_{i} contains the representative queries retained by the similarity filter in Section 4.3. The input comprises three components: the query SQL text, the table schema metadata, and general knowledge covering business context and domain-specific term definitions. Prompting proceeds in two sequential steps. First, the LLM parses the SQL syntactic structure and identifies the analytical intent, referenced tables, and referenced columns. Second, from this structure, it infers business semantics to generate a summary description djtbld\_{j}\^{tbl} of the queried table and a specific description dj,ccold\_{j,c}\^{col} of each referenced column c∈𝒞jcC\_{j}. It also records the granularity at which the query accesses the table and the join keys involving the referenced columns. The collection of local descriptions generated for table tit\_{i} in the Map stage is defined as

| 𝒟i={(djtbl,{dj,ccol}c∈𝒞j)}j=1mi=LLMmap​(𝒬i,si,𝒦i).D\_{i}=\{(d\_{j}\^{tbl},\{d\_{j,c}\^{col}\}\_{cC\_{j} })\}\_{j=1}\^{m\_{i} }=LLM\_{map}(Q\_{i},s\_{i},K\_{i}). |
Reduce stage synthesis.
The Reduce stage synthesizes 𝒟iD\_{i} into the augmented metadata record ℳiM\_{i}, taking three inputs: database background knowledge 𝒦iK\_{i}, raw table schema metadata sis\_{i}, and the Map local descriptions 𝒟iD\_{i}. While preserving original schema fields, the prompt distinguishes complementary from conflicting descriptions across queries. When a column serves different roles, the LLM retains all of them; when queries suggest contradictory meanings, it checks them against 𝒦iK\_{i} and raw comments in sis\_{i}, falling back to the majority meaning in 𝒟iD\_{i} if raw comments are missing. The resulting table-level description d^itbl{d}\_{i}\^{tbl} summarizes the table content, represented business entity, and typical use, while the column-level description d^i,ccol{d}\_{i,c}\^{col} synthesizes recurring business semantics and observed analytical roles for each column c∈𝒞i=⋃j𝒞jcC\_{i}=\_{j}C\_{j}. Moreover, the Reduce stage aggregates the Map analytical intents into query examples phrased as natural language requests against the table. Appendix B gives the full Map and Reduce prompts (Figures 12 and 13). For tables without ad hoc SQL and thus lacking behavioral evidence, we infer business semantics directly from raw schemas via a dedicated schema-only prompt (Figure 14 in Appendix B). The Reduce process is formalized as

| ℳi=(d^itbl,{d^i,ccol}c∈𝒞i)=LLMreduce​(si,𝒟i,𝒦i).M\_{i}=({d}\_{i}\^{tbl},\{ {d}\_{i,c}\^{col}\}\_{cC\_{i} })=LLM\_{reduce}(s\_{i},D\_{i},K\_{i}). |

#### 4.1.2. Profiling Data

Once schema linking identifies relevant tables and columns, the agent generates SQL to retrieve data for analysis. However, queries may return incorrect results when predicates or operations mismatch underlying column value representations. Profiling data therefore provides the value context to construct executable predicates and select valid operations. For example, when filtering by date and price, it reveals whether dates use “20260601” or “2026-06-01” and whether prices are in cents or dollars. Column metadata explains what a column means to locate relevant data, whereas profiling data specifies how values are stored to query selected columns correctly.
Specifically, a profile maps physical column types to semantic types, summarizes values by semantic type, and records representative values and formats. Profile construction consequently requires interpreting physical representations, selecting appropriate statistics, and controlling computational cost.

Figure 4. The framework of profiling data construction.Diagram of the profiling pipeline. Physical types such as integer and string are mapped to semantic types including date, identifier, category, and text. Template matching, numeric analysis, and basic analysis then produce temporal, identifier, categorical, and numeric profiles with statistics selected for each type.

Semantic value profiling.
Physical storage types do not reliably capture column semantics for profiling. As shown in Figure 4, an INT or STR column may represent a date, an identifier, a category, or a numeric measure. We therefore retain the original physical type alongside an inferred semantic type, giving the agent both storage and semantic views. From the observed values of each column c∈𝒞icC\_{i} including missing entries, the profiler checks and summarizes four semantic types in order of specificity.

• 
Temporal profile. These columns encode time values. Template matching compares observed values against date and time formats such as %Y-%m-%d and %Y%m%d, classifying a column as temporal once matches form valid calendar values and recording its recognized format and time range.

• 
Identifier profile. These columns encode entity keys rather than magnitudes. Numeric analysis identifies an identifier such as customer_id when its observed values follow a nearly unique distribution, and summarizes the column by distinctness and missingness rather than numerical moments.

• 
Categorical profile. These columns draw values from a limited recurring domain. Cardinality analysis checks whether values repeat within a small set, such as a status field taking paid, cancelled, and refunded, and summarizes the column by its top recurring values, frequencies, and proportions.

• 
Numeric profile. The remaining quantitative columns represent numerical measures. General statistical analysis summarizes their distributions through the range, central tendency, dispersion, and quantiles, while applying logarithmic bins to broad positive distributions to retain the structure of the long tail.

Applying the matched analysis to every c∈𝒞icC\_{i} yields the table-level profile, and Figure 15 in Appendix B illustrates a profiling record for a trade order table.

Figure 5. The AST-LLM architecture for lineage extraction.Four-stage lineage extraction architecture from left to right: Production SQL and Schema Metadata inputs, AST Parsing with alias resolution, LLM Reasoning over the verified AST, SQL, and schema, and the resulting Lineage Record covering data scope, source tables, join keys, and metric logic.

Efficient profiling.
To bound the computational cost on large tables, the profiler enforces a fixed row budget per table. When a table does not exceed this budget, the profiler scans all rows. Otherwise, in storage scan order, it deterministically divides the budget into three equal contiguous slices drawn from the head, middle, and tail of the table, assigning any remainder rows to the tail slice. Because rows near the beginning of a table may not represent later records, spreading the fixed budget across distinct positions avoids the bias of scanning only a contiguous prefix.

#### 4.1.3. Lineage Data from Production SQL

After retrieving the relevant data, the agent must determine the definitions and calculation logic of the metrics requested in the query, including the data sources, filters, joins, and aggregations used to derive each value. The augmented metadata provide business semantics, while the profiling data provide value-level evidence; however, neither captures the underlying calculation logic. To obtain this missing evidence, we extract lineage data from production SQL queries. Specifically, lineage records trace each target table or field to its upstream sources and preserve the transformations applied during its derivation. Although scheduled production queries encode such information, their multilevel common table expressions, nested subqueries, and user-defined functions make reliable extraction challenging. Neither an LLM nor a rule-based parser is sufficient in isolation: an LLM may hallucinate invalid alias chains, whereas a rule-based parser cannot recover business semantics or resolve incomplete alias references.

AST LLM.
To address these challenges, as shown in Figure 5, we propose an AST (i.e., abstract syntax tree) LLM architecture that separates syntactic parsing from semantic reasoning. Given a production SQL query pj∈𝒫ip\_{j}P\_{i} and the metadata context sis\_{i} of the target and candidate source tables, the system first converts the query into an AST, a tree-based intermediate representation whose nodes correspond to syntactic constructs such as SELECT clauses, JOIN operations, and expressions.
The AST parser then deterministically resolves source dependencies across multilevel common table expressions, nested subqueries, and alias bindings to physical tables. Confined to this verified structure and sis\_{i} rather than reconstructing paths from raw SQL, the LLM annotates the semantic transformations that define the calculation logic while avoiding structural hallucination. Figure 16 in Appendix B gives the full prompt. Formally, let ASTParse⁡(pj,si){ASTParse}(p\_{j},s\_{i}) denote the verified structural skeleton derived from pjp\_{j} and sis\_{i}. Each table-level lineage collection ℒiL\_{i} contains one lineage record ℓi,jℓ\_{i,j} for every production query pj∈𝒫ip\_{j}P\_{i}, defined as

| ℓi,j=LLMlin​(pj,ASTParse⁡(pj,si),si),pj∈𝒫i.ℓ\_{i,j}=LLM\_{lin}(p\_{j},{ASTParse}(p\_{j},s\_{i}),s\_{i}), p\_{j}P\_{i}. |

#### 4.2. Knowledge Consumption

Our industrial practice shows that data agent performance depends not only on whether knowledge is available but also on how it is consumed. The same correct knowledge can help or hinder reasoning depending on the workflow stage at which it is accessed, the injected payload components, and its representation form. We therefore route knowledge according to decision stages, curate only the most decision relevant content, and represent knowledge for agents as semantic text.

Progressive Disclosure.
Supplying a data agent with all knowledge can hurt rather than help. In Figure 1(b), schema linking achieves its highest recall with augmented metadata alone, whereas adding profiling and lineage data increases token cost while degrading recall. Because schema linking relies on business descriptions to match candidate tables to a request, value distributions and derivation logic do not aid table selection, instead introducing tangential details that distract the LLM from decisive evidence. More generally, each stage of LangData addresses a distinct decision and requires matching evidence. Beyond augmented metadata for schema linking, SQL generation requires profiling data to determine valid literals and temporal formats, while Python analysis depends on lineage data to apply correct metric definitions and formulas.
We therefore adopt a progressive knowledge disclosure strategy where each stage builds on the knowledge of preceding stages, adding only the layer required for the current decision and only for tables retained so far. Accordingly, LangData consults profiling data before SQL generation and lineage data before Python analysis.

Payload Selection.
Progressive disclosure determines the knowledge type for each stage, yet each record contains multiple components, only some of which directly inform the current decision. For augmented metadata in schema linking, we drop fields such as aliases and usage notes from the full record while retaining the schema, business descriptions, and query examples. The retained components capture what a table means and what queries it answers, whereas the dropped ones concern how the table is used and can distract retrieval from the query terms. Thus, we observe this selected payload achieves higher recall than both the full record, which introduces noise, and sparser payloads that drop business descriptions or query examples, which lose key matching cues.

Similar patterns hold for other knowledge types. Profiling data retains the formats, categorical domains, and orders of magnitude required for predicate construction while omitting fine-grained distributions such as histograms. Lineage data omits explanations of intermediate nodes and raw SQL fragments, retaining only the final calculation logic for each metric, along with built-in filters and renamed fields. Therefore, a knowledge record is more useful when it retains only the components relevant to the decision it supports.

Expression Form.
Beyond selecting what to deliver, we also revisit how the delivered knowledge is expressed. In our initial design, knowledge records were supplied to the agent as JSON objects, whose fixed fields are convenient for storage and programmatic access. However, we observe that this structure is not well suited to how the agent consumes knowledge. JSON scatters related facts across repeated field keys, delimiters, and nested brackets. These tokens occupy context while carrying little business meaning themselves, and the agent must recover from the nesting how a format constraint relates to a column or how a filter relates to a metric.

We therefore express knowledge as compact semantic text, which states these relations explicitly. We observe that, given identical facts, semantic text outperforms JSON across all three stages. For augmented metadata and lineage data, the construction prompts instruct the LLM to generate each final record directly in textual form, allowing the record to be delivered to the agent without further conversion. In contrast, profiling statistics are computed programmatically rather than generated by an LLM, and we therefore render them using deterministic templates. The slots in each template are filled with the statistics retained during payload selection, such as the storage format and time range of a temporal column. Slots without values are omitted. This rendering requires no additional LLM calls and reproduces the computed statistics exactly.

#### 4.3. Knowledge Maintenance

Three parallel maintenance tracks for augmented metadata, lineage, and profiles. Ad hoc SQL passes through literal masking and Jaccard matching, production SQL passes through pre-variable template hashing, and table data passes through an on-access lazy constraint probe; matches reuse stored records, whereas new classes, hash shifts, or violations trigger Map-Reduce, AST-LLM, or resampling.

Figure 6. The workflow of selective recomputation.Three parallel maintenance tracks for augmented metadata, lineage, and profiles. Ad hoc SQL passes through literal masking and Jaccard matching, production SQL passes through pre-variable template hashing, and table data passes through an on-access lazy constraint probe; matches reuse stored records, whereas new classes, hash shifts, or violations trigger Map-Reduce, AST-LLM, or resampling.

Materialized knowledge must be maintained as the warehouse evolves. Otherwise, outdated semantics or metric definitions may cause the agent to generate SQL that executes successfully but produces plausible yet incorrect answers. However, maintenance is costly because each record is derived from all supporting evidence. An LLM-synthesized record cannot be incrementally updated by removing expired or incorporating new evidence, while the semantic type and statistics of a profile are inferred from the entire sample. Consequently, each update requires recomputing the record through additional LLM calls or table scans. Affordable maintenance at the scale of WeData therefore requires separating recurring evidence from evidence changes that warrant recomputation.

Table 1. Schema linking and end-to-end execution accuracy of LangData and academic baselines with Subtext on WeSQL and Spider 2.0 Lite. Results are percentages, and boldface marks the best result per metric column.

| Method |
| Variant |
| WeSQL |
| Spider 2.0 Lite |
| SRR |
| NSR |
| NSP |
| NSF |
| EX |
| SRR |
| NSR |
| NSP |
| NSF |
| EX |
| RSL-SQL |
| Vanilla |
| 63.61 |
| 78.29 |
| 21.98 |
| 34.32 |
| 22.94 |
| 55.03 |
| 77.85 |
| 17.62 |
| 28.74 |
| 23.03 |
| + Knowledge Base |
| 73.70 |
| 84.81 |
| 28.47 |
| 42.63 |
| 40.37 |
| 83.18 |
| 96.20 |
| 23.84 |
| 38.21 |
| 35.10 |
| APEX-SQL |
| Vanilla |
| 65.14 |
| 79.59 |
| 11.98 |
| 20.83 |
| 27.52 |
| 51.19 |
| 75.66 |
| 14.54 |
| 24.39 |
| 28.88 |
| + Knowledge Base |
| 71.25 |
| 84.46 |
| 20.41 |
| 32.88 |
| 44.04 |
| 81.90 |
| 95.07 |
| 46.02 |
| 62.02 |
| 44.42 |
| AV-SQL |
| Vanilla |
| 68.50 |
| 81.14 |
| 25.52 |
| 38.83 |
| 32.11 |
| 47.35 |
| 73.05 |
| 21.19 |
| 32.85 |
| 34.73 |
| + Knowledge Base |
| 74.31 |
| 89.65 |
| 31.72 |
| 46.86 |
| 46.79 |
| 80.99 |
| 93.36 |
| 21.38 |
| 34.79 |
| 52.10 |
| LangData |
| Vanilla |
| 70.64 |
| 83.84 |
| 34.21 |
| 48.59 |
| 32.42 |
| 56.12 |
| 84.43 |
| 19.04 |
| 31.07 |
| 30.16 |
| + Knowledge Base |
| 81.96 |
| 90.14 |
| 34.90 |
| 50.32 |
| 56.88 |
| 90.13 |
| 97.01 |
| 31.78 |
| 47.88 |
| 61.61 |
Selective Recomputation.
Warehouse activity produces substantial recurring evidence. For example, a dashboard query may be reissued daily with a different date while preserving the same analytical intent, and newly arrived values may continue to conform to an existing profile. Reprocessing such evidence repeatedly wastes computation without introducing new construction inputs. We therefore propose selective recomputation, which organizes supporting evidence into classes and triggers recomputation when the class set of a record changes. To preserve newly observed evidence patterns, class assignment follows a conservative policy that creates a new class whenever incoming evidence fails to match any existing representative. Figure 6 shows how we instantiate this mechanism across knowledge types by their supporting evidence.

For augmented metadata, since multiple ad hoc SQL statements often express the same query intent, we apply a similarity UDF (i.e., user-defined function) to group statements from the preceding 30 days into classes, each represented by one statement. Because query intent depends on the referenced columns and their combinations rather than varying literals such as dates, we represent each statement qjq\_{j} using two sets. The column set col⁡(qj)col(q\_{j}) contains the table columns appearing in qjq\_{j} after stripping table and alias prefixes, while the token set tok⁡(qj)tok(q\_{j}) tokenizes qjq\_{j} after masking numeric and date literals with placeholders and retaining categorical string literals. Statements with different column sets are placed into separate classes so newly referenced columns are always captured, whereas statements sharing the same column set are compared via the Jaccard coefficient of their token sets to abstract away variations in aliases, keywords, and clause ordering. Formally, the similarity between qjq\_{j} and qkq\_{k} is defined as

| sim⁡(qj,qk)={|tok⁡(qj)∩tok⁡(qk)||tok⁡(qj)∪tok⁡(qk)|,if ​col​(qj)=col⁡(qk),0,otherwise.sim(q\_{j},q\_{k})={cases}{|tok(q\_{j})(q\_{k})|}{|tok(q\_{j})(q\_{k})|},&if col(q\_{j})=col(q\_{k}),\\
0,&otherwise.{cases} |
Scanning statements from newest to oldest in a single pass, the UDF assigns a statement to an existing class unless its similarity to every stored representative falls below θ=0.8=0.8, in which case it forms a new class as the representative. During weekly maintenance of hot tables, any incoming ad hoc SQL statement that forms a new class extends the class set and triggers metadata recomputation.

For lineage data, since each production SQL statement pj∈𝒫ip\_{j}P\_{i} is the fixed text of a scheduled task, it forms a separate class identified by a template hash, and a hash change triggers regeneration of ℓi,jℓ\_{i,j}. Computing this hash before substituting scheduling variables such as ${bizdate} keeps it invariant across daily executions. Knowledge is also updated when WeData propagates a schema change, which triggers regeneration of the affected columns, table descriptions, or lineage records.

Profile maintenance combines schema events with lazy constraint probes, both of which rebuild the profile by resampling the table and repeating the procedure in Section 4.1. Whereas WeData propagates schema changes directly, value-constraint shifts require explicit detection. Because scanning all tables for newly arrived values would be costly, this check is performed only when a table is accessed. When a user query accesses a table with a profile that has not been refreshed for more than 30 days, a probe examines the latest 50,000 rows of the newest partition and checks each value against the constraints recorded for the corresponding column. These constraints include the format of temporal values, the set of categorical values, and the order of magnitude of numeric values. To ensure reliable detection from this small sample, the probe does not infer semantic types again, as doing so could misclassify a categorical column as an identifier. It also compares orders of magnitude rather than raw ranges to avoid treating the natural growth of numeric values as a constraint violation. If the probe detects a violating value, such as a change in a date column from “20260601” to “2026-06-01”, the profile is rebuilt using the same procedure. Otherwise, only the refresh time of the profile is updated. Appendix D provides further implementation details.

### 5. Experimental Evaluation

#### 5.1. Experiment Settings

Datasets.
We construct WeSQL as an internal benchmark for enterprise data analysis on the WeData platform. Specifically, WeSQL contains 327 natural-language requests over a candidate pool of 186 tables drawn from e-commerce, video, and WeChat services, matching the scale of the candidate pools that LangData processes in production. These tables are associated with both ad hoc and production SQL, allowing every knowledge type to be constructed and evaluated on the same requests. All requests and their gold SQL annotations are manually authored by data analysts and are verified to have no overlap with the ad hoc SQL used for metadata enhancement, ensuring that no test content leaks into the constructed knowledge. A single request may admit multiple valid analysis plans that rely on different sets of relevant tables. We therefore manually annotate multiple gold configurations when applicable and consider an output correct if it matches any of them.

We additionally evaluate on Spider 2.0 Lite (Lei et al., 2025), a public enterprise benchmark comprising 547 examples across BigQuery, Snowflake, and SQLite. It tests agents on large schemas and complex workflows requiring long-context understanding and multi-step reasoning, while its lack of historical SQL evaluates Subtext when metadata is inferred from schemas alone.

Baselines.
To assess the generalizability of the knowledge base beyond LangData, we evaluate three representative Text2SQL baselines. RSL-SQL (Cao et al., 2024) combines bidirectional schema pruning, contextual schema enhancement, and dual-mode selection to reduce schema-linking errors. APEX-SQL (Cao et al., 2026) grounds Text2SQL generation in agentic hypothesis verification based on observed data through exploration and profiling. AV-SQL (Pham et al., 2026) decomposes complex queries into CTE-based agentic views over schema chunks before planning, generating, and revising the final SQL query.

Metrics.
We evaluate schema linking using SRR (i.e., strict schema recall rate), NSR (i.e., normalized schema recall), NSP (i.e., normalized schema precision), and NSF (i.e., normalized schema F1). SRR measures the proportion of questions for which all gold tables are retrieved. NSR and NSP are computed by averaging the per-query recall and precision scores, respectively, over the candidate table sets, and NSF is the harmonic mean of NSR and NSP. We measure end-to-end correctness using execution accuracy (EX), which indicates whether the agent’s predicted result is equivalent to at least one reference result. Following the Spider 2.0 Lite evaluation protocol, both predicted and reference results are exported as CSV files, requiring the predicted result to contain the core information of the reference answer without enforcing column order or penalizing additional columns. Appendix A provides detailed definitions of all metrics.

Settings.
We use GLM-5.2 as the default backbone model and additionally evaluate DeepSeek-V4 Pro, Qwen3.8-27B, and Hy3 for comparison. Because WeSQL is built on internal user data, all models are deployed locally to keep the data within the company. To attribute performance differences to the evaluated knowledge configuration rather than decoding behavior, all runs use temperature 1.0, top-p 0.95, and top-k 40. At runtime, each agent receives the full schema of its candidate pool, comprising the 186 WeSQL tables or the target database of each Spider 2.0 Lite example, produces at most 16,384 tokens, and executes read-only SQL. Tool use is limited to 15 calls, including retries, within a 600s timeout.

Table 2. Backbone comparison of AV-SQL and LangData with DeepSeek-V4 Pro on WeSQL and Spider 2.0 Lite.

| Method |
| Variant |
| WeSQL |
| Spider 2.0 Lite |
| SRR |
| NSF |
| EX |
| SRR |
| NSF |
| EX |
| AV-SQL |
| Vanilla |
| 64.83 |
| 36.47 |
| 29.36 |
| 44.79 |
| 30.90 |
| 31.81 |
| + Knowledge Base |
| 70.64 |
| 44.26 |
| 43.12 |
| 76.97 |
| 33.02 |
| 47.90 |
| LangData |
| Vanilla |
| 66.67 |
| 45.73 |
| 30.28 |
| 53.02 |
| 29.35 |
| 27.97 |
| + Knowledge Base |
| 78.29 |
| 47.72 |
| 52.29 |
| 85.56 |
| 45.42 |
| 57.04 |
Figure 7. Ablation study of knowledge consumption strategies for LangData on WeSQL.

#### 5.2. Main Results

Across Agents.
To evaluate whether Subtext generalizes across data agents, Table 1 compares LangData with three baselines on WeSQL and Spider 2.0 Lite under paired settings. Vanilla retains the original schema context of each method, whereas + Knowledge Base preserves the search, planning, and execution workflow of each agent while injecting our constructed knowledge through its existing context interface. On Spider 2.0 Lite, where historical SQL is absent, Subtext supplies profiling data together with metadata inferred from schemas alone (Figure 14 in Appendix B).

Subtext improves execution accuracy for every agent on both benchmarks, lifting the three baselines by over 50% in relative terms on average. Since agent workflows remain unchanged and gains persist without historical SQL on Spider 2.0 Lite, these improvements stem directly from the supplied knowledge. Across schema linking metrics, Subtext consistently boosts recall. On Spider 2.0 Lite, LangData has lower NSP and NSF than APEX-SQL + Knowledge Base because its pruning prioritizes high recall to retain all required tables, leaving extra candidates for downstream filtering. Overall, LangData achieves the highest EX on both benchmarks, outperforming the strongest baseline because decoupling SQL retrieval from Python analysis lets each stage consume targeted knowledge. Although absolute EX remains moderate due to the high complexity of enterprise workloads in WeSQL and Spider 2.0 Lite, exceeding 90% normalized recall ensures that the agent still locates target tables and yields a usable starting query for refinement.

Across Backbones.
To test whether our findings depend on a specific foundation model, Table 2 replaces GLM-5.2 with DeepSeek-V4 Pro for LangData and AV-SQL, the strongest baseline in Table 1, while keeping the constructed knowledge base, prompts, and runtime settings unchanged. Incorporating Subtext improves schema linking and execution accuracy across both agents and benchmarks. Although switching to DeepSeek-V4 Pro slightly lowers absolute scores across variants, the gain from Subtext far outweighs this backbone shift, confirming that improvements stem from curated domain knowledge rather than model-specific capabilities. Moreover, consistent with GLM-5.2, LangData achieves larger gains from Subtext than AV-SQL and leads on every metric once knowledge is supplied, confirming that the benefits of Subtext hold consistently across model families.

#### 5.3. Ablation Study

Knowledge Consumption.
To evaluate how runtime knowledge delivery affects LangData, Figure 7 conducts four ablations on WeSQL under fixed tasks, model settings, and knowledge facts. Specifically, (a) Knowledge Overload preloads cumulative knowledge layers into schema linking, (b) Stage Alignment evaluates cumulative knowledge bundles across the three workflow stages, (c) Payload Selection cumulatively strips components from full augmented metadata in schema linking, and (d) Expression Form delivers identical facts as JSON or semantic text. Each stage receives the gold outputs of preceding stages and reports field-level recall for schema linking, isolating stage behavior from upstream errors.

Across all four ablations, aligning knowledge with the target decision outperforms supplying fuller context. In Figure 7(a) and (b), each stage peaks when given only the layer matching its decision, whereas preloading downstream layers inflates prompt tokens by up to an order of magnitude while diluting attention on decisive cues. Figure 7(c) likewise peaks once aliases, usage notes, and granularity are stripped, since removing auxiliary details cuts token cost and noise while further dropping examples or descriptions erases core matching semantics. Finally, in Figure 7(d), semantic text consistently beats JSON, especially in Python analysis, because stating metric and filter relations in prose spares the model from reconstructing them across nested brackets and keys.

Table 3. Ablation studies of augmented metadata quality.

| Method |
| Cosine Similarity |
| SRR |
| NSF |
| EX |
| Schema Inference |
| 45.90 |
| 72.58 |
| 33.93 |
| 45.16 |
| Historical SQL |
| – |
| 75.00 |
| 36.87 |
| 49.19 |
| Direct Synthesis |
| 65.49 |
| 79.03 |
| 43.10 |
| 54.03 |
| Map Reduce |
| 68.30 |
| 80.65 |
| 49.49 |
| 58.06 |
Metadata Quality.
To evaluate our metadata synthesis pipeline, Table 3 tests LangData on an analyst-written query set disjoint from WeSQL, masking manual business annotations during generation to serve as cosine similarity references, as detailed in Appendix A. Schema Inference uses schemas alone, Historical SQL supplies raw ad hoc queries without generating descriptions, Direct Synthesis summarizes all table queries in one call, and Map Reduce interprets queries individually before reconciliation. Map Reduce performs best across metrics. Distilling queries into metadata far outperforms Historical SQL, while Map Reduce further beats Direct Synthesis, especially on NSF and EX, by preserving distinct column roles across queries that a single call blurs.

Table 4. Lineage extraction quality under LLM-Only and AST-LLM configurations across field logic and source topology. Good, Fair, and Bad denote grades on which all three judges agree, and Manual Pass and Manual Fail denote the verdicts of human reviewers on the remaining records.

| Dimension |
| Method |
| Avg. |
| Score |
| Good |
| Fair |
| Bad |
| Manual |
| Pass |
| Manual |
| Fail |
| Field
Logic |
| LLM-Only |
| 65.87 |
| 17.65 |
| 51.47 |
| 10.78 |
| 7.35 |
| 12.75 |
| AST-LLM |
| 71.50 |
| 29.41 |
| 49.51 |
| 8.33 |
| 4.90 |
| 7.84 |
| Source
Topology |
| LLM-Only |
| 66.03 |
| 24.51 |
| 45.10 |
| 8.33 |
| 9.80 |
| 12.25 |
| AST-LLM |
| 77.69 |
| 54.90 |
| 29.41 |
| 1.47 |
| 8.33 |
| 5.88 |
Lineage Quality.
To verify that separating syntactic parsing from semantic reasoning improves lineage extraction, Table 4 compares AST-LLM against LLM-Only, which extracts lineage directly from raw SQL, across 204 internal tables and their production SQL. Three LLM judges score each record on Field Logic and Source Topology, with human reviewers adjudicating disagreements, as detailed in Appendix B. AST-LLM outperforms LLM-Only on both dimensions, raising average scores and unanimously Good rates while cutting Bad and Manual Fail rates. Gains are largest on Source Topology, where unanimously Good records more than double because deterministic parsing resolves multilevel CTEs, nested subqueries, and alias bindings that raw LLM prompting often hallucinates, while this verified skeleton also anchors formula interpretation in Field Logic. Downstream on WeSQL, EX rises from 51.68% without lineage to 54.13% with LLM-Only and 56.88% with AST-LLM, confirming that cleaner lineage translates into higher accuracy.

Table 5. Effect of profiling strategy on LangData execution accuracy and runtime exploration, where Tool Calls denotes the average number of tool call rounds and Token Usage denotes average token consumption during SQL generation.

| Strategy |
| EX |
| Tool Calls |
| Token Usage |
| No Profiling |
| 50.76 |
| 13.7 |
| 10.2K |
| Sampled Profiling |
| 56.88 |
| 4.4 |
| 3.8K |
| Full Profiling |
| 57.49 |
| 3.3 |
| 3.2K |
Profiling Utility.
To evaluate whether profiling data improves execution while reducing runtime exploration, we fix the agent, augmented metadata, lineage data, and runtime settings, and compare No Profiling, our deployed Sampled Profiling, and Full Profiling on WeSQL. Table 5 shows that profiling improves accuracy and efficiency simultaneously. Sampled Profiling raises EX by 6.12 points over No Profiling, while cutting tool calls by 67.88% and token usage by 62.75%. Without profiling, the agent averages 13.7 rounds against a limit of 15 calls, nearly exhausting its budget on repeated attempts to discover how values are stored. Exposing these constraints beforehand turns this trial-and-error loop into targeted SQL generation. Compared with Full Profiling as an upper reference, Sampled Profiling recovers nearly 99% of its EX with about one extra tool call per request while scanning at most a fixed row budget per table, since bounded samples already expose the formats, categorical domains, and orders of magnitude needed for predicate construction at warehouse scale.

Table 6. Execution accuracy (%) of LangData before and after evidence-driven knowledge refresh. Columns group requests by the evidence source associated with each refresh, and Overall aggregates all sources.

| EX |
| Schema |
| Ad hoc |
| SQL |
| Profiling |
| Production |
| SQL |
| Overall |
| Before |
| 50.00 |
| 53.13 |
| 38.46 |
| 41.18 |
| 46.60 |
| After |
| 57.14 |
| 62.50 |
| 57.69 |
| 52.94 |
| 58.25 |

#### 5.4. Micro Experiments

Bar chart of input and output tokens and a line chart of latency for metadata Map, metadata Reduce, and lineage construction stages.

Figure 8. Average token consumption and latency of offline knowledge generation.Bar chart of input and output tokens and a line chart of latency for metadata Map, metadata Reduce, and lineage construction stages.

Knowledge Generation Overhead.
To assess the operational cost of producing the knowledge base, we measure the input tokens, output tokens, and latency of the metadata Map stage, metadata Reduce stage, and lineage extraction over knowledge generation jobs. Figure 8 shows that cost reflects the nature of each stage. Map processes short ad hoc queries quickly, and Reduce incurs the largest input volume by aggregating local descriptions yet remains fast under parallel prefill, whereas lineage extraction dominates latency because tracing deeply nested CTEs, subqueries, and UDFs requires lengthy autoregressive output generation. All of these stages run asynchronously before any request arrives, so construction adds no latency to agent interaction, and each record is generated once and then reused by every subsequent query on its table until its evidence classes change.

Impact of Evidence-Driven Refresh.
To quantify the downstream impact of evidence-driven refresh, we collect 103 WeSQL requests whose tables experienced changes in schemas, ad hoc SQL, profiled values, or production SQL. We run LangData with the knowledge records before and after the corresponding refresh while keeping all other configurations fixed. As shown in Table 6, refreshed knowledge improves execution accuracy across all four evidence sources and raises overall accuracy from 46.60% to 58.25%. The largest gains arise from profiling and production SQL changes, where updated value constraints and calculation logic prevent executable but semantically incorrect results.

Figure 9. Execution accuracy across knowledge generation and LangData models.Grouped bar chart of execution accuracy for combinations of the model that constructs knowledge and the model used by .

Table 7. The NSR and EX results under hybrid knowledge construction, where augmented metadata and lineage data are generated by different models.

| Metadata Model |
| Lineage Model |
| NSR |
| EX |
| GLM-5.2 (base) |
| GLM-5.2 (base) |
| 90.14 |
| 56.88 |
| GLM-5.2 |
| DeepSeek-V4 Pro |
| 90.14 |
| 56.27 |
| DeepSeek-V4 Pro |
| Qwen3.8-27B |
| 87.84 |
| 54.74 |
| Hy3 |
| GLM-5.2 |
| 87.03 |
| 54.13 |
| Qwen3.8-27B |
| Hy3 |
| 86.29 |
| 53.52 |
Construction and Consumption.
To quantify how knowledge construction models and LangData models jointly affect downstream accuracy, we evaluate all sixteen combinations of GLM-5.2, DeepSeek-V4 Pro, Hy3, and Qwen3.8-27B on WeSQL. Figure 9 groups results by the LangData model, with the gray bar marking the Vanilla result and the colored bars marking knowledge constructed by each model. All sixteen Knowledge Base configurations exceed their Vanilla counterparts, so every constructor, including the 27B open model, yields knowledge that improves every consumer. For a fixed consumer, swapping the constructor moves execution accuracy by only 2.83 points on average, whereas swapping the consumer under a fixed constructor spans 5.20 to 7.34 points. Sensitivity to the constructor is thus well below the sensitivity to the consumer, which indicates that the pipeline itself, rather than the strength of its LLM, largely determines the quality of the resulting knowledge.

Hybrid Knowledge Construction.
To examine how individual knowledge layers differ in model sensitivity, Table 7 fixes LangData to GLM-5.2 on WeSQL and compares the homogeneous GLM-5.2 base against four hybrid knowledge bases that pair different models for augmented metadata and lineage. Both NSR and EX follow the strength of the metadata model. Replacing only the lineage model with DeepSeek-V4 Pro preserves NSR and lowers EX by just 0.61 points, whereas weakening the metadata model steadily widens the gap. Notably, pairing Hy3 metadata with GLM-5.2 lineage underperforms pairing DeepSeek-V4 Pro metadata with Qwen3.8-27B lineage, despite using the strongest model for lineage. Because metadata gates which tables enter the candidate set for all downstream stages, construction budgets should prioritize assigning the strongest model to metadata.

Figure 10. Distribution of primary errors across schema linking, SQL generation, and Python analysis.

#### 5.5. Error Analysis

To locate the remaining bottlenecks between knowledge quality and agent reasoning, Figure 10 analyzes the 141 WeSQL requests that LangData fails to answer with Subtext. We assign each failure to the earliest stage where it arises (left) and further separate errors in knowledge records from errors in agent reasoning (right). On the knowledge side, metadata semantic error misstates table semantics or conflates similar tables, profiling data error gives inaccurate formats, domains, or ranges, and lineage data error records an inconsistent metric convention. On the agent side, recall failure and rerank error miss or drop a required table during schema linking, SQL logic error writes faulty filters, joins, or aggregations, and Python analysis error implements flawed metric calculations.

Incorrect knowledge records account for only 4.96% of all failures, confirming that most errors occur even when the supplied evidence is accurate. Across every stage, knowledge errors remain negligible relative to agent errors. Moreover, failures concentrate in later stages, with Python analysis contributing nearly half and SQL generation nearly a third, while schema linking accounts for under a fifth. Thus, Subtext largely resolves data meaning and storage ambiguities, shifting the primary bottleneck to downstream reasoning when composing complex joins, aggregations, and calculations.

#### 5.6. Online Experiments

Deployment.
On WeData, the system operates over about 14.3 million tables and 130 million fields. It has materialized augmented metadata for 8.7 million tables, covering 99.6% of fields, and lineage for 99.8% of the roughly 0.4 million tables with production SQL. Profiling is built on demand whenever a user query reaches a table, so the 37,000 tables that users actually query all carry profiles, while intermediate production tables incur no scan cost. Over 18 months, the service has issued 17.7 million LLM invocations. Selective recomputation localized metadata regeneration to 0.64 million records, fewer than 8% of the 8.7 million enriched tables, together with 0.14 million lineage records, while processing continuous schema and SQL workload changes across WeData. Newly admitted tables obtain enhanced knowledge in 3.1 minutes on average.

Online Evaluation.
To assess whether LangData remains usable on real requests, we evaluate it on 7,447 production sessions collected over five consecutive working days. Production requests carry no reference answers, so GLM-5.2 serves as the judge and scores each session from its execution trace: it assesses each tool call, aggregates these assessments by analysis stage, and assigns an overall score on a 0 to 5 scale that reflects both the correctness of the answer and the soundness of the process. Appendix C details the protocol. To verify that these scores reflect actual answer quality, analysts manually inspect sessions across all score bands on one day of traffic, covering every session below 3.5 and 30 randomly sampled sessions in each higher band.

Figure 11 shows that judge scores closely track answer quality on real traffic. Scores concentrate at the upper end of the scale, with sessions rated 4.0 or above accounting for over 80% of traffic. Manual verification confirms this separation. Across the two sparse bands below 3.5, despite minor small-sample variance, pooled accuracy is only 25.0%, whereas accuracy climbs monotonically across the three higher bands and exceeds 93% in the top band. Weighting each band by its share of traffic yields an estimated online accuracy of 77.7%, which exceeds WeSQL accuracy because production sessions let users clarify their intent over multiple turns, whereas WeSQL poses more demanding analytical requests in a single turn.

Figure 11. Online evaluation of LangData on production traffic. Left: distribution of judge scores. Right: manual verification of sessions in each score band, labeled with the share of sessions confirmed correct.The left panel is a histogram of judge scores on a 0 to 5 scale, with most sessions scoring at least 4.0. The right panel shows stacked bars of failed and correct sessions confirmed by manual verification in five score bands, with correct rates rising from 33.3\% and 20.0\% below 3.5 to 76.7\%, 83.3\%, and 93.3\% in the higher bands.

#### 5.7. Lessons Learned and Future Work

Beyond the designs and evaluations above, we summarize three practical insights from operating Subtext on WeData.

Demand-Driven Provision.
Knowledge cost grows with layer depth, so coverage should follow demand rather than warehouse size. Metadata covers most tables, lineage only those written by production SQL, and profiling scans a table only once a query reaches it, touching a tiny fraction of the warehouse.

Model Selection.
Construction is robust to the choice of model, as every constructor in our study yields knowledge that improves every consumer, yet the layers differ in sensitivity. Metadata decides which tables enter the candidate set and benefits most from a stronger model, whereas lineage barely changes with it. Since construction runs offline and each record is reused across queries, assigning the strongest model to metadata adds no online latency.

Refresh on Evidence Shifts.
Warehouse activity produces far more repeated executions, queries, and rows than changes to the evidence for knowledge construction. Organizing this evidence into stable classes concentrates maintenance on changes to query patterns, value constraints, schemas, and production SQL. This evidence-driven policy keeps recomputation tractable across millions of tables while incorporating evolving evidence.

Future Work.
First, offline execution accuracy remains bounded partly because current benchmarks evaluate single-turn requests, whereas production users clarify ambiguous intents across multiple turns, motivating multi-turn benchmarks and proactive clarification. Second, Subtext currently mines SQL workloads and table values, leaving newly admitted tables without query logs reliant on schema inference and omitting conventions in external documents or general dataflow scripts, which we plan to incorporate as complementary evidence sources.

### 6. Related Work

Knowledge contexts.
Semantic data management and data discovery systems organize metadata, table relationships, and provenance to make large enterprise data collections usable (Rezig et al., 2019; Zhang and Ives, 2019; Esmailoghli et al., 2022; Zhu et al., 2019; Khatiwada et al., 2023; Buneman et al., 2001). Ontop uses manually specified ontologies and mappings to rewrite conceptual queries over relational data (Rodríguez-Muro et al., 2013). MASTRO provides a corresponding ontology based access system that combines such mappings with data sources (Calvanese et al., 2011). Moving from explicit semantic models to asset discovery, Aurum constructs an enterprise knowledge graph for relationship based source search (Castro Fernandez et al., 2018). At the behavioral level, Baeza-Yates and Tiberi extract semantic relations from query logs (Baeza-Yates and Tiberi, 2007). Most closely, Shkapenyuk et al. examine profiling, query log analysis, and SQL to text generation as automatic metadata sources for Text2SQL (Shkapenyuk et al., 2025), focusing on metadata extraction for single-stage SQL generation rather than multi-stage agent workflows or ongoing warehouse evolution. Overall, prior approaches either rely on manually maintained semantic models, focus on discovering assets, or study metadata sources in isolation. In contrast, Subtext jointly derives behavioral semantics, value evidence, and transformation logic from enterprise artifacts, then routes and maintains the resulting knowledge as a reusable context for data agents across evolving warehouses.

Data agents.
Text2SQL and data agent systems map natural language requests to executable queries through schema representation, constrained generation, prompting, and agent collaboration (Lin et al., 2020; Scholak et al., 2021; Rubin and Berant, 2021; Pourreza and Rafiei, 2023; Dong et al., 2023; Wang et al., 2025). RAT-SQL jointly encodes schema relations and schema linking with relation aware attention (Wang et al., 2020). RESDSQL then separates schema linking from SQL skeleton parsing to reduce interference between the two decisions (Li et al., 2023). RSL-SQL further strengthens online schema linking through bidirectional pruning and contextual augmentation (Cao et al., 2024). To resolve ambiguity not captured by static schema context, APEX-SQL uses agentic exploration to test hypotheses against observed data (Cao et al., 2026). For complex requests, AV-SQL decomposes query generation into agentic views before planning, generation, and revision (Pham et al., 2026). These methods primarily optimize an agent’s online workflow and obtain context during individual requests, whereas Subtext constructs, routes, and maintains source grounded knowledge offline so that it can be reused across diverse data agents.

### 7. Conclusion

We presented Subtext, a knowledge base that bridges the semantic gap between enterprise data warehouses and data agents by deriving augmented metadata from ad hoc SQL, profiling data from column values, and lineage data from production SQL. Rather than exposing all context indiscriminately, Subtext delivers concise semantic text tailored to each workflow stage and refreshes records via selective recomputation as underlying evidence shifts. Extensive benchmark evaluations and production deployment on WeData show that Subtext improves execution accuracy across diverse data agents while keeping maintenance tractable across evolving enterprise warehouses.
