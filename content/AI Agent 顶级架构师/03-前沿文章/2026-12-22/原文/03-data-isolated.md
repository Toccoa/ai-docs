# 原文存档｜A Data-Isolated Agent Harness for Analytical Workflows

> 来源：arXiv 2611.39978　｜　日期：2026-11-29
> 原文链接：https://arxiv.org/abs/2611.39978
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Externally hosted language models can help develop analyses even when the data and results must remain local. We present an agent harness that separates the construction of an analytical procedure from its execution on private data. One model role specifies the task in dialogue with the user, while another explores tool calls against an empty database created from an approved schema. The host freezes the operations required to produce the selected outputs into a parameterized pipeline. Execution on private data, including reporting and export, requires no model calls. A third model role, without tool access, supports minor revisions to the pipeline. The fixed sequence of operations can be inspected and reused, while SQL and the tools handle data-dependent computation.

We demonstrate the generic harness in a chess case study by supplying a chess database, domain-specific tools exposed through the Model Context Protocol (MCP) and Skills, without modifying the harness itself. Chess was chosen for its analytical complexity, the availability of large public game collections, and its comparatively low privacy risks. Two applications use the author’s own games: an analysis of game outcomes stratified by the evaluation of the first pawn-ending position, and the preparation of a dataset for subsequent analysis. The resulting pipelines illustrate how the same construction and replay mechanism supports both statistical analysis and research data preparation.

### 1 Introduction

Sensitive records and analytical results may need to remain within an organization’s own computing environment even when large language models (LLMs) help develop the analysis. Sending those records or results to an external model service discloses them to that service. Hosting models locally avoids this transmission, but requires operating the inference infrastructure and limits the choice to models available for local deployment. We investigate how externally hosted models can help construct analyses without receiving the private data.

The agent harness described here separates construction of a procedure from execution on its data. The host creates an empty database from approved schema definitions. Through dialogue with the user, LLM1 specifies a canonical task and candidate inputs. LLM2 then explores operations provided through the Model Context Protocol (MCP), using the empty database and a separate workspace. It can correct unsuccessful calls and try alternative sequences. Of the private database, the models see only the disclosed structure; they also receive the task, its inputs, and the tool descriptions and instructions needed for construction.

When LLM2 selects the outputs to deliver, the host retains their producing operations and dependencies. This freezing procedure also identifies the inputs used by the retained steps. The resulting pipeline contains the canonical task and the executable procedure. It can run on the real database with different parameter values, including all reporting and export, without calling a model. LLM3 supports minor changes to defaults or presentation without repeating discovery.

The contribution is a general harness for constructing and reusing analyses under this data separation. We test the generic harness in the chess domain because it combines analytical complexity and substantial game collections with comparatively low privacy stakes. Public collections such as the Lichess Open Database illustrate the availability of data [1]; the applications in this article use the author’s own games. Position selection, player perspectives, and joins between games and positions provide demanding tasks whose calculations can be inspected in detail.

Generating analyses from API descriptions or metadata while keeping records outside model processing has close precedents [2, 3, 4]. Our focus is the construction mechanism: tool exploration against an empty database, freezing from selected outputs, and subsequent replay and revision. We first describe the harness, then its chess implementation and two applications, before comparing related work and discussing the evidence and scope of the design.

### 2 The agent harness

Figure 1 separates pipeline development from routine replay. The local host is the software that coordinates model requests, tool calls, and pipelines. LLM1, LLM2, and LLM3 denote roles that may use the same underlying model. Construction uses an empty database and a temporary workspace for intermediate products. Private execution uses the real database and a separate workspace. The tools read their respective databases and can read and write workspace artifacts.

Development also includes private execution of a newly constructed pipeline. The user can inspect its results, refine the task, or repeat discovery. These development-time runs and the host’s acceptance checks are omitted from the figure for clarity.

Figure 1: Pipeline development (above the dashed line) and routine replay (below). Rounded boxes denote activities, with colour identifying the actor; document and cylinder shapes denote information artifacts and databases. The MCP tools read the database and read and write the workspace in each context. The pipeline includes the canonical task and the executable procedure. Development-time replay and host acceptance of revisions are omitted for clarity.

#### 2.1 The construction environment

The analyst determines which schema definitions, task details, and parameter values may be disclosed to the models. We use public for information approved for this purpose; it need not be available to the general public. The host creates the construction database from the approved definitions without copying private rows. Tools invoked during discovery cannot access the real database or its workspace.

MCP provides the interfaces for calling tools and inspecting their descriptions [5]. The host selects the database and workspace available to each call. This separation gives LLM2 feedback about operations in the construction environment without returning private records or results. The same tool interfaces are used later in the private execution context.

#### 2.2 From dialogue to a canonical task

LLM1 turns the user’s request into a self-contained canonical task: an analytical instruction and named, typed candidate inputs with initial values. The instruction specifies the population, unit of observation, calculation, and requested outputs. A date interval or player identifier can be represented by an input whose value may change on a later run. Candidate inputs become replay parameters only when the retained procedure uses them.

A Skill is a set of written instructions supplied to a model role. The domain Skill helps LLM1 interpret terminology and apply conventions relevant to the application. LLM1 specifies the intended analysis; LLM2 chooses the queries and tool sequence. The user can inspect the canonical task, labelled Canonical prompt in the figure, and revise it through further dialogue before discovery. The task description remains part of the completed pipeline.

#### 2.3 Tool discovery on an empty database

LLM2 receives the canonical task, its candidate inputs, and an execution Skill describing how to compose the available operations. It can inspect the approved interfaces and invoke tools one call at a time. An operation can refer symbolically to the result of an earlier operation. The host resolves the reference when making the call, so the model does not need to copy intermediate table contents into tool arguments.

An invalid argument or missing reference can lead LLM2 to correct a call. It can abandon an unsuitable sequence and try another, reusing earlier operations where appropriate. The host records the attempted operations and their outcomes in the discovery history. A call may succeed without contributing to the eventual answer, for example when it prepares a preview that is later replaced.

Operations can propose displays or files for delivery to the user. These proposed deliverables are called staged outputs; intermediate artifacts used only by other operations are distinct from them. To complete a solution, LLM2 selects the staged outputs that answer the canonical task. Discovery can also end without a usable solution.

A valid query against the construction database will often return no rows. Its result can still carry column names and types needed by subsequent operations. This allows LLM2 to connect operations and check their interfaces. Data-dependent behaviour is exercised when the pipeline runs on populated input.

#### 2.4 Freezing the selected procedure

The host extracts a pipeline from the discovery history and the selected staged outputs. Each operation record contains its tool name, arguments and symbolic references, completion status, and any staged outputs. Let RR be the set of operations producing the selected deliverables. Draw a dependency edge j→ij i when an argument of operation ii refers to a product of operation jj. The required operations are

| K=R∪ancestors⁡(R).K=R\ \ {ancestors}(R). |
The operation producing an intermediate table is retained when a selected output depends on it, even if the table is not itself a deliverable. This selection assumes that all dependencies between operations needed for replay are represented in the recorded references.

The host checks that each required operation succeeded, that its references agree with the recorded dependencies, and that its tool is available to the replay executor. It orders the retained operations so that each operation follows its dependencies, then renumbers the steps and rewrites the references. Only candidate inputs used by the retained operations become replay parameters. Failed attempts and unused operations outside KK disappear. The selection preserves the dependencies of the discovered solution; another implementation might use fewer operations.

The pipeline can be represented as

| A=(C,Θ,P,O),P=(s1,…,sn).A=(C,,P,O), P=(s\_{1},,s\_{n}). |
Here CC is the canonical task, Θ declares the used parameters and their defaults, PP is the ordered sequence of tool calls, and OO identifies the selected outputs and their producing steps. Step arguments consist of literals, parameter references, and references to earlier results. These components can be saved together in a YAML document. The executable hash covers the retained steps, parameter declarations, and output declarations.

### 3 Private execution and reuse

#### 3.1 Executing a fixed sequence

The host executes the pipeline by binding its parameters and calling the prescribed tools through MCP. References to earlier steps are resolved against fresh results from the current run. For example,

| ${parameters.player} |
| the player supplied for this run |
| ${steps.step_1.artifact_id} |
| the artifact produced by step 1 of this run |
The artifact may have contained an empty table during construction. During private replay it can contain records that another tool consumes without showing them to a model.

Replay makes no model calls. No model selects the next operation, interprets intermediate values, writes the final report, or repairs a private failure. Reporting and export are prescribed tool operations. The host delivers the selected outputs locally after successful execution. If a private call fails, the error is returned locally and is not sent to LLM2 for another attempt.

The orchestration is a finite, straight-line sequence with no pipeline-level conditional branches, loops, recursion, or generation of additional steps at run time. SQL and the tools perform the data-dependent computation. A query can aggregate a variable number of groups, and a tool argument can depend on an earlier result, while the next tool call remains fixed. Section 4.2.2 shows how a parameter can change the number of exported columns without changing the sequence of calls.

We call a pipeline accepted when it has passed structural validation and private replay, including delivery of its selected outputs. The user can inspect the results and save the pipeline. Acceptance records successful execution on those inputs; the analytical method still requires assessment.

#### 3.2 Repeating an analysis

An exact replay uses the accepted procedure with the same parameter values. A parameterized replay supplies different values for named parameters for one run. For example, a different date interval changes the selected population while retaining the counting rule, calculation, and report layout. Overrides apply through parameter references and leave the stored defaults unchanged. Neither form of replay calls a model or reconstructs the procedure.

Numerical reproducibility also depends on the data snapshot, tool implementations, ordering where it matters, and relevant computational settings. The pipeline records the prescribed procedure; the data and execution environment determine the results of a particular run.

#### 3.3 Minor revision and renewed discovery

Changing a stored default or rearranging a report changes the pipeline itself. Repeating discovery for such a request gives LLM2 latitude to select another query or alter presentation choices elsewhere. During development, incidental changes of this kind motivated a separate editing role.

LLM3 receives the existing pipeline and the edit request, with no tool access or private execution results. It proposes a complete revised pipeline, including the canonical task, or indicates that it cannot make the edit. Its instructions call for the smallest change that satisfies the request. If a default changes, the corresponding canonical input and replay parameter must remain consistent in type and value.

The host validates the candidate’s structure and references and replays it privately. Successful execution and delivery of the selected outputs allow the revision to become the current accepted pipeline; failure leaves the previous pipeline available. The user can inspect the changes and results before saving. For a presentation change, comparing numerical outputs and inspecting changes to the calculation helps assess whether the edit preserved the intended analysis.

The user can also revise the canonical task in a completed pipeline and request fresh LLM2 discovery. Repeating discovery with the same task is another way to seek an alternative implementation. These are explicit returns to development, separate from routine replay.

### 4 Chess implementation and applications

#### 4.1 Data, tools, and domain instructions

Chess Agent combines the general harness with a SQLite database of games and positions, analytical tools exposed through MCP, and chess-specific Skills. The harness manages model roles, operation histories, freezing, references, and replay. The domain components provide the schema, analytical operations, and conventions. The examples used OpenAI’s gpt-6.2-sol model for the LLM roles.

The database contains game metadata, moves, position features, and stored engine evaluations. Tools support read-only queries, Chess Query Language (CQL) position searches, Stockfish evaluation, calculations on intermediate tables, and presentation or export. The domain Skill helps LLM1 resolve choices such as whose perspective determines a score and whether to count positions or games. The execution Skill guides LLM2 in implementing those choices with the available tools.

Some tools invoke external programs. On empty input, a batch tool can return a typed empty result without starting CQL or Stockfish, allowing subsequent operations to be constructed. Its behaviour on populated input is exercised during private execution. The two applications below use SQL over existing database fields, including stored evaluations; neither retained pipeline invokes CQL or performs a new engine evaluation.

#### 4.2 Application examples

Both applications use the author’s game collection. The first produces aggregate outcome statistics; the second exports a dataset for further analysis. The player identifier is shown as my_name in the prompts and pipeline listings. The appendices reproduce the canonical tasks, parameters, retained steps, and output declarations. For the second application, Appendix B also includes the discovery trace, showing how the pipeline was constructed and which operations were eliminated during freezing.

#### 4.2.1 Outcome statistics for pawn endings

The first application asks for results conditional on reaching a pawn ending. The input to LLM1 was:

Find first occurrence of pawn endings in my_name’s games. give the outcome statistics for these games. stratify the games by evaluation of the first qualifying position, labelled as worse (eval <= -1 pawn unit), equal (eval between -1 and +1 pawn) and better (eval >= 1 pawn unit). Show the statistics as a table with one row per stratum, on the screen.

LLM1 expanded the request into a canonical task that specifies which position to select, how to orient evaluations and outcomes, and how to handle missing values. Appendix A contains this task and the three retained calls: resolve the player identifier, query the database into a workspace table, and display that table. The query performs the selection and statistical calculations; no separate chess-search or engine call is needed.

For each game, the query selects the smallest ply at which no queens, rooks, bishops, or knights of either colour remain. Pawn counts are unrestricted. A game contributes at most once, however long the ending lasts. The stored evaluation at that position is converted from White’s perspective to the selected player’s perspective, reversing its sign when the player is Black. Games lacking a centipawn evaluation at the first qualifying position are excluded rather than represented by a later position. Unrecognized or missing game results are also excluded from the outcome statistics.

With evaluation ee in pawn units, the default strata are e≤−1e≤-1 (worse), −1<e<1-1<e<1 (equal), and e≥1e≥ 1 (better). This makes the boundary values unambiguous. Wins, draws, and losses are scored as 1,12,01,{1}{2},0 from the selected player’s perspective. For nn games in a stratum, the pipeline reports the mean score Y¯{Y} and the conventional standard error s/ns/{n}, using the sample standard deviation ss. These standard errors do not adjust for dependence between games.

| Stratum |
| Wins |
| Draws |
| Losses |
| Mean game score |
| Standard error |
| worse |
| 7 |
| 9 |
| 86 |
| 0.113 |
| 0.02779 |
| equal |
| 56 |
| 335 |
| 28 |
| 0.533 |
| 0.01083 |
| better |
| 215 |
| 5 |
| 4 |
| 0.971 |
| 0.01007 |
Table 1: Reported outcomes stratified by the stored evaluation of the first qualifying pawn-ending position, using the pipeline’s default parameters. Each game contributes once.

The run contains 745 games across the three strata (Table 1). Mean score rises from 0.113 in the worse stratum to 0.971 in the better stratum. These are descriptive results conditional on the selected position and available evaluation. The strata do not supply calibrated expected game scores, so the table alone does not establish overperformance relative to the engine assessment.

Freezing retains all three calls: the displayed result depends on the query, which depends on player resolution. The player identifier and evaluation thresholds remain parameters, so their values can change on replay without changing the procedure.

#### 4.2.2 Preparing a dataset for further analysis

The second application prepares a local dataset for subsequent statistical or
machine-learning work. The request to LLM1 was:

Find the blitz games where my_name plays black that are at least N=10 ply long, played between 1. jan 2024 and 31. dec 2025. Create a dataset with one row for each game and rows in the following order: outcome (1, 0.5 or 0), Time, one row for each of the N firs plies in SAN notation, stored eval of the position after N ply, opponent name, opponent rating. Sort the rows with oldest first. Write the table to research_table.csv. On the screen report the number of rows and display the top 5 rows. Anonymize the opponents names to opponent_001, opponent_002 etc.

The canonical task resolves the requested fields into columns and specifies
player perspective, missing values, and chronological ordering. With the default
parameters, it selects the author’s blitz games as Black from 1 January 2024
through 31 December 2025, with at least N=10N=10 plies (half-moves). Each row contains
the outcome, recorded date and available time, the first NN plies in standard
algebraic notation (SAN), the stored evaluation immediately after ply NN, and
the opponent’s alias and rating. Outcomes and evaluations use the selected
player’s perspective. Missing outcomes, evaluations, and ratings are left blank.
No new engine evaluation is requested.

Opponent names are replaced by pseudonyms assigned in order of first appearance
in the sorted dataset. The same opponent receives the same alias within a run;
the aliases are recomputed for each selected population. Game identifiers break
ties between identical timestamps. Neither the original opponent names nor the
alias mapping is included in the delivered outputs.

#### Discovery and freezing.

LLM2 attempted 14 tool calls against the empty construction database and its
workspace. Two attempts to construct a query with NN move columns failed because
the workspace SQL tool rejected their common-table-expression names. LLM2 then
used the database SQL tool to construct the query text from NN and a fixed
template. This computation requires no game records. A later preview attempt
failed because it referred to a rowid column absent from the workspace
table. LLM2 recovered by constructing a preview query from the successful dataset
query.

The discovery history contains three failed calls and one successful but unused
call. The latter constructed a preview query with a literal row limit; the chosen
alternative used a bound parameter. Freezing removes these four calls and retains
the ten operations required for the CSV file, row count, and preview. Thus both
unsuccessful attempts and a successful alternative disappear from the executable
procedure. Appendix B reproduces the discovery
trace and the final pipeline, with a mapping between their step identifiers.

#### Private execution and minor revision.

The initial private run produced 3,064 rows and 15 columns in
research_table.csv, together with a row count and a five-row preview. The displayed SAN
values contained unwanted surrounding quotation marks, for example
"Nc3". The author therefore asked LLM3:

display the moves without surrounding "s.

The final pipeline contains one localized executable change: a trim
expression removes surrounding double quotes from each extracted SAN value.
The canonical task is updated accordingly. Comparing the final artifact with
the retained discovery calls, after accounting for renamed input references and
renumbered steps, shows that the other nine calls are unchanged. Both the full
dataset and its preview use the revised query construction. Private execution
after the edit again reported 3,064 rows; the other values in the five displayed
rows were unchanged. Table 2 shows this revised preview.

| Row |
| Outcome |
| Time |
| Eval. (cp) |
| Opponent |
| Rating |
| 1 |
| 1.0 |
| 2024-01-01 13:22:48 |
| -89 |
| opponent_001 |
| 2340 |
| 2 |
| 0.5 |
| 2024-01-01 13:32:32 |
| -35 |
| opponent_002 |
| 2417 |
| 3 |
| 0.5 |
| 2024-01-01 15:27:27 |
| -45 |
| opponent_003 |
| 2473 |
| 4 |
| 1.0 |
| 2024-01-01 15:55:39 |
| 36 |
| opponent_004 |
| 2443 |
| 5 |
| 1.0 |
| 2024-01-01 18:28:26 |
| -55 |
| opponent_005 |
| 2357 |
| Row |
| Ply_1 |
| Ply_2 |
| Ply_3 |
| Ply_4 |
| Ply_5 |
| Ply_6 |
| Ply_7 |
| Ply_8 |
| Ply_9 |
| Ply_10 |
| 1 |
| Nc3 |
| Nf6 |
| e4 |
| d6 |
| d4 |
| g6 |
| f4 |
| Bg7 |
| Nf3 |
| c5 |
| 2 |
| c4 |
| e6 |
| e4 |
| d5 |
| cxd5 |
| exd5 |
| exd5 |
| Qxd5 |
| Nc3 |
| Qd8 |
| 3 |
| d4 |
| Nf6 |
| Nf3 |
| g6 |
| c4 |
| Bg7 |
| g3 |
| O-O |
| Bg2 |
| d6 |
| 4 |
| Nf3 |
| d5 |
| g3 |
| c5 |
| Bg2 |
| Nc6 |
| O-O |
| e5 |
| d3 |
| Be7 |
| 5 |
| Nf3 |
| Nf6 |
| c4 |
| g6 |
| Nc3 |
| Bg7 |
| e4 |
| d6 |
| d4 |
| O-O |
Table 2: The five-row preview after the LLM3 revision, split into two panels.
The row index is added for presentation. In the CSV, the move columns follow
Time, followed by Evaluation_cp, Opponent, and
Opponent_rating.

#### Parameterized replay.

The revised pipeline was subsequently run with
start_date="1. jan 2025" and ply_count=4, leaving the other
parameters unchanged. This run produced 1,158 rows and nine columns
(Table 3). The stored defaults remained at the original
2024–2025 period and N=10N=10; the new values applied to this run only.

| Run |
| Period |
| NN |
| Rows |
| Columns |
| Initial pipeline |
| 2024–2025 |
| 10 |
| 3,064 |
| 15 |
| After LLM3 revision |
| 2024–2025 |
| 10 |
| 3,064 |
| 15 |
| Parameterized replay |
| 2025 |
| 4 |
| 1,158 |
| 9 |
Table 3: Observed outputs during development and reuse. Periods cover complete
calendar years. The final run changes both the start date and the ply count;
its end date remains 31 December 2025.

The parameter NN determines the minimum game length, the number of move columns,
and the position from which the stored evaluation is taken. Changing it therefore
changes the output schema as well as part of the selection rule. SQL performs
this computation within the same ten-call pipeline; parameterized replay requires
no further model invocation. The exported dataset can then be used for feature
encoding, model fitting, or other analysis in separate local software. These
subsequent methods are outside the example. All populated tables, counts, and
exports are produced locally without being passed to the models by the execution
path.

### 5 Related work

The closest precedents combine language-model construction with restricted data access or a reusable executable artifact. Scientific workflow systems provide the longer history of recording how analyses are constructed and revised.

#### Constructing analyses without exposing records.

FlowMind generates financial workflows from domain and API descriptions while keeping proprietary records and implementations outside direct LLM access. Users can inspect the workflow and request revisions [2]. Data-Copilot separates intent analysis from interface composition and connects data acquisition, processing, and visualization through explicit dependencies [6]. Metadata-Driven AI generates a reusable program from metadata and executes it beside the data, avoiding a new model invocation on each run [3]. These are close precedents for the motivation and separation of construction from execution.

In their SQL-agent case study, Beurer-Kellner et al. describe generated code processing database contents without passing those contents through an LLM [4]. The TRACE technical proposal similarly separates model-assisted development using approved descriptions and sanitized feedback from stand-in data from execution on protected records [7]. CaMeL and tacit address related security questions through interpreted programs and capabilities that govern information flows and effects [8, 9]. In our harness, the host and trusted tools enforce the construction and execution boundary.

#### Retaining executable procedures.

VisTrails records changes to scientific workflows, Galaxy can extract workflows from exploratory histories, and Snakemake makes computational procedures explicit and reusable [10, 11, 12]. Dunn et al. discuss reproducibility in model-assisted science in terms of whether models remain on the data path when an analysis is rerun [13]. AgentRR explores recording and replaying agent experience, including separation of untrusted exploration from trusted execution [14]. TraceForge reconstructs workflow graphs from observed runs and uses a human gate to freeze a version [15].

Compiled AI produces executable artifacts during a model-assisted compilation phase and runs them without further model invocation [16]. ReTrace distils tool-use traces into planner-free programs [17]. These systems differ in how they obtain the retained program and whether execution can still invoke models. Our harness exercises tools against an empty database, retains the dependencies of selected outputs, and requires model-free replay through reporting, export, and failure handling.

Scientific tool composition through MCP also has precedents. MPDAS translates tool chains into Snakemake workflows for single-cell analyses and uses models to interpret outputs [18]. Paper2Agent builds and tests MCP tools from scientific papers and their code so that agents can apply the methods [19]. Here MCP supplies the interface for both construction and replay; the host determines the data available to each call.

#### Revising an established analysis.

Flowco supports node-scoped synthesis, dependency-aware updates, and locks on nodes that a model cannot change [20]. Data Interpreter preserves successful upstream work when revising a plan, and Data Formulator 2 represents branching histories of visual analyses [21, 22]. TabClean synthesizes reusable cleaning programs and supports incremental repair and rollback [23]. Our editing role supports minor requests such as changing a default or rearranging a report. It receives the existing pipeline, has no tools, and is instructed to minimize the change. Flowco’s locks offer a stronger mechanical constraint on which components may be altered.

### 6 Discussion

#### 6.1 Data isolation and its scope

The harness keeps private records, intermediate products, analytical results, and execution errors outside model processing. Its construction environment contains the approved structure without private rows, and its private execution path makes no model calls. This removes the need to provide a redacted or anonymized copy of the records to an external model service.

The analyst determines what may be disclosed in schema definitions, task descriptions, parameter values, and subsequent requests. Information conveyed through those inputs is outside the confidentiality objective of the private execution path. The host, tools, and local environment are trusted to enforce the separation and control tool effects, including output destinations.

This boundary does not establish formal noninterference across the
whole interactive lifecycle [24].
The user has access to private data and may therefore disclose
information to the LLMs.
This may happen explicitly, if the user, possibly inadvertently,
includes private information in a prompt.
It may also happen indirectly, if the user defines a follow-up
pipeline or modifies an existing one in response to the results
of a previous analysis.
Such interactions could in principle enable the external model
provider to infer private information.

#### 6.2 Robust execution and analytical scope

A fixed sequence makes the orchestration available for inspection before private execution and avoids further model decisions during a run. Reuse preserves the chosen procedure, and revisions are explicit changes to a stored artifact. Conditional computation and iteration occur inside SQL and trusted tools, whose behaviour can be tested independently.

The dataset application illustrates this distinction: SQL constructs the requested move columns within a fixed sequence of ten calls. The parameterized replay demonstrates that both the population and the structure of the resulting dataset can change without altering this sequence. The restriction concerns orchestration, not the size of the data or the computation within a tool.

The model constructs a procedure; the analyst interprets its private results and decides what to investigate next. A local export also allows the work to continue in software whose methods are not provided by the harness. The dataset example prepares inputs for that work without attempting to fit or validate a machine-learning model.

An empty construction database cannot expose every analytical error. A join that returns an empty, well-typed table can multiply observations on populated data. Small public test cases with known answers and checks against independent calculations can assess these behaviours. For stored engine evaluations, reproducing and interpreting results also requires knowledge of how the evaluations were produced, including relevant engine versions and search settings.

#### 6.3 What the applications establish

Chess provides a comparatively low-risk setting for studying a harness motivated by sensitive-data applications. Its analytical complexity remains substantial: an analysis must connect games to positions, define the observation counted, orient scores to a player, and handle missing values. The examples make these choices visible in the canonical tasks and retained queries.

The pawn-ending pipeline produces a report from three calls. In the dataset application, freezing reduces a discovery history of 14 calls to a pipeline of ten calls, eliminating three failed attempts and one successful but unused operation. A minor revision through LLM3 corrects the formatting of the moves without changing the other retained operations. Subsequent replay with different parameters produces a dataset with a different number of rows and columns, without further model involvement. These examples illustrate construction, freezing, revision, and replay; they do not estimate success rates or editing reliability across a task population, or performance at larger scales.

A direct comparison would give another model the same approved schema, tool descriptions, task, and permitted feedback and ask it to write a reusable script for local execution. Such a script also allows model-free reruns. Relevant outcomes include successful execution, independently checked analytical results, the effort needed to obtain the procedure, and preservation of quantities that an edit should leave unchanged. Repeated construction and editing trials would be needed for that comparison.

The current evidence comes from one domain. Applying the harness elsewhere requires suitable schemas, tools, Skills, and validation cases. The chess examples examine construction and reuse without requiring sensitive institutional records. They do not by themselves validate deployment under another domain’s privacy or operational requirements.

### 7 Conclusion

The harness uses externally hosted models to construct analyses while keeping private execution local and model-free. Exploration against an empty database produces an operation history; freezing retains the dependencies of selected outputs as a reusable pipeline. The canonical task, parameters, and prescribed calls remain available for inspection, replay, and minor revision. The chess applications demonstrate both an aggregate analysis and preparation of a research dataset. They provide concrete examples of a general construction mechanism whose domain-specific requirements are supplied through schemas, tools, and instructions.

### Software availability

A public GitHub release of the general harness and the chess-specific components is planned.

### Declaration of AI assistance

Under the author’s direction, ChatGPT and Codex assisted with implementation, debugging, testing, and software documentation. They also assisted with literature research, drafting, language revision, and manuscript preparation. The author is responsible for the implementation claims, citations, methods, results, and conclusions.
