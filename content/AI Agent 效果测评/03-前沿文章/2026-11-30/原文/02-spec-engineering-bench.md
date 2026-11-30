# 原文存档｜SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers

> 来源：arXiv:2611.32973v1（cs.SE）　｜　日期：2026-11-24
> 原文链接：https://arxiv.org/abs/2611.32973
> 说明：本文件为原文存档（PDF 抽取的纯文本，止于 References 之前），供与中文译文对照。

---

Autonomous specification engineering requires coding agents to translate functional requirements into
executable tests and use the results to discover and validate defects. However, existing benchmarks
evaluate coding agents on explicitly specified test generation tasks, commonly providing an issue
description, a designated test entry point, or files to inspect, leaving the ability to determine what to
test and where to investigate insufficiently evaluated. Relying on such clues bypasses the challenge of
mapping requirements to implementations and proactively uncovering unknown defects. We propose
SpecEngineeringBench, comprising 100 instances from 78 open-source Python repositories across
16 application categories, with multiple recorded defects in each instance. Two independent tasks
evaluate complementary capabilities: generating test suites and discovering defects through execution
analysis. The evaluation combines test validity, defect detection, and coverage with localization
precision and recall. Across seven frontier coding agents, results reveal that test validity and coverage
decouple from defect exposure: agents achieve a 91.47% Head Pass Rate and 80.48% Change-focused
Coverage alongside a 26.36% Fail-to-Pass Rate, while localization recall drops from 78.11% at the file
level to 51.29% at the function level. Autonomous test generation improves file, function, and hunk
localization recall by 4.99, 2.77, and 2.69 percentage points over relying solely on existing repository
test suites.
Correspondence: Themaoqiu@gmail.com
Date: November 25, 2026
Website: https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
Code: https://github.com/TokenWave-AI/SpecEngineeringBench
Dataset: https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
1 Introduction
Coding agents driven by large language models (LLMs) increasingly perform complex software engineering
tasks (Yang et al., 2024; Wang et al., 2025b; Chen et al., 2026). As agents write and modify production code,
specificationengineeringverifieswhetherimplementationssatisfyintendedbehavioralrequirements(Liangetal.,
2026b;Rastenisetal.,2026). Inrealisticsoftwaredevelopment, assessingaprereleasecandidateisfundamentally
an exploratory, multi-defect investigation: specification engineers are not handed localized bug reports or
specific failure traces; rather, they must independently interpret high-level product specifications (Long et al.,
2026; Liang et al., 2026b), navigate codebases, author discriminating test cases, and write reproducible defect
reports. This setting motivates our central research question:
Given only functional specifications and an uninspected repository, can coding agents autonomously
uncover, localize, and substantiate software defects with reproducible evidence?
†Located in Palo Alto, United States.
arXiv:2611.32973v1  [cs.SE]  24 Nov 2026
(a) Issue-guided benchmarks (b) Target-guided benchmarks (c) SpecEngineeringBench
Investigate a described failure
Issue report
! Observed failure
Expected behavior
+
Repository
Coding agent
Reproduction
Test / validation
Issue description provided
Inspect designated code targets
src/
a.py
b.py
c.py
def target(...):
specified entry / function
?
Coding agent
Test suite
Inspect / test
Investigation targets provided
Assess required behavior; discover unknown defects
PRD
+
?
?
Prerelease repository
+
Docker environment
Requirements Ready to execute
Coding agent
Agent decides what and where to test
Explore
repository
Design
tests
Execute
tests
Analyze
results
Two independent evaluation tasks
Task 1: Test generation
Executable test suite
Validity / detection / coverage
Task 2: Defect reporting
Locations + test evidence
Localization recall / precision
Multiple defects; no issue or location hints
Figure 1 Conceptual comparison of representative benchmark settings and SpecEngineeringBench. (a) Issue-guided
tasks provide a description of the faulty behavior (Mündler et al., 2024; Ahmed et al., 2024). (b) Target-guided
tasks specify investigation targets, such as files, functions, or entry interfaces (Jain et al., 2025; Liu et al., 2026).
(c) SpecEngineeringBench provides a PRD, a prerelease repository, and a configured environment, leaving agents to
determine what and where to test. Agents explore the repository, design and execute tests, and analyze the results to
investigate multiple unknown defects. Two independent tasks evaluate test-suite quality and defect reporting.
Existing benchmarks address this question under two structural constraints (Figure 1): (1) Investigation
scopes assigned in advance: Unit test generation and proactive defect search suites evaluate designated
functions, entry interfaces, or target source files (Wang et al., 2025a; Zhang et al., 2024; Jain et al., 2025; Liu
et al., 2026; Li et al., 2026). Fixing targets in advance evaluates localized code completion and omits the
process of mapping functional requirements to production implementations. (2) Reliance on issue reports
and single bug assumptions: Benchmarks driven by issue reports supply descriptions of faulty behaviors or
stack traces (Jimenez et al., 2024; Mündler et al., 2024; Ahmed et al., 2024), while reproduction suites verify
isolated, known bugs (Zhang et al., 2026b). Prerelease software testing involves multiple unknown defects
within the same repository, requiring agents to determine which behavioral surfaces require verification.
To bridge this gap, we argue that evaluating coding agents as autonomous specification engineers requires
removing location hints and issue descriptions, requiring agents to derive test scopes and defect oracles
from specifications. We introduce SpecEngineeringBench, a benchmark of 100 instances curated from 78
open-source Python repositories across 16 application categories, embedding 531 real-world defects (4–15
defects per instance). SpecEngineeringBench introduces four properties: Requirements-based exploration:
Agents receive only a Product Requirements Document (PRD) specifying functional capabilities, boundary
conditions, and error invariants, requiring them to determine what functionality to test. Unrestricted
repository scope: The benchmark supplies no designated entry points or target files, evaluating exploration
across the repository. Multiple coexisting defects: Each instance contains multiple defects, evaluating
whether agents uncover coexisting issues across the codebase. Dual tasks: Task 1 (Test Generation) evaluates
whether an agent authors executable test suites; Task 2 (Defect Discovery and Reporting) evaluates whether
an agent executes tests, isolates root causes, and substantiates findings with reproducible evidence.
Evaluating seven frontier coding agents (Anthropic, 2026b,c; OpenAI, 2026b,c; Z.ai, 2026; DeepSeek AI, 2026;
Moonshot AI, 2026) across these tasks yields three findings on autonomous defect discovery: (1) Passing tests
and broad coverage do not imply defect discrimination: Agents achieve high Head Pass Rates (91.47%) and
Change-focused Coverage (80.48%), while the Fail-to-Pass Rate is 26.36%. In 67.44% of test outcomes, tests
execute across both defective and repaired snapshots without detecting defects, as agents encode existing
implementation outputs into assertions, treating the implementation rather than the specification as the
source of truth, and omit discriminating oracles derived from the PRD. (2) Localization recall declines across
structural granularities: Agents attain 78.11% recall at the file level, while recall drops to 51.29% at the
Table 1 Comparison of testing and software repair benchmarks. Exploration scope: designated search or test scope,
even when broader repository context is accessible. Issue-free: no issue report is supplied. Location-hint-free: the task
guarantees no designated investigation files, functions, or entry points; issue-driven tasks may carry such clues. Test
generation: an evaluated task or track requires agents to author or complete tests. Bug location: defect localization is
explicitly scored. Multi-bug: an instance explicitly combines multiple recorded defects. Executable evidence: agents
are required to provide the evidence needed to reproduce the defects they report; reference tests used only to grade
repairs do not qualify. ✓ indicates that the property is present and ✗ indicates that it is absent. Independent replay of
submitted report evidence is not implied.
Benchmark
Exploration
scope
Issue-
free
Location-
hint-free
Test
generation
Bug
location Multi-bug
Executable
evidence
Test generation
TestEval (Wang et al., 2025a) Function ✓ ✗ ✓ ✗ ✗ ✗
TestBench (Zhang et al., 2024) Method / class ✓ ✗ ✓ ✗ ✗ ✗
TestGenEval (Jain et al., 2025) Source file ✓ ✗ ✓ ✗ ✗ ✗
CLOVER (Xu et al., 2025) Specified targets ✓ ✗ ✓ ✗ ✗ ✗
Issue-driven reproduction and repair
SWE-bench (Jimenez et al., 2024) Repository ✗ ✗ ✗ ✗ ✗ ✗
SWT-Bench (Mündler et al., 2024) Repository ✗ ✗ ✓ ✗ ✗ ✓
TDD-Bench Verified (Ahmed et al., 2024) Repository ✗ ✗ ✓ ✗ ✗ ✓
SWE-Cycle (Guan et al., 2026) Repository ✗ ✗ ✓ ✗ ✗ ✓
Proactive bug discovery and repair
TestExplora (Liu et al., 2026) Entry interfaces ✓ ✗ ✓ ✗ ✗ ✓
Active-SWE (Li et al., 2026) Review files ✓ ✗ ✓ ✓ ✓ ✓
SWE-sweep (Lieret et al., 2026) Repository ✓ ✓ ✗ ✗ ✓ ✗
SpecEngineeringBench (Ours) Repository ✓ ✓ ✓ ✓ ✓ ✓
function level and 51.88% at the hunk level. For defects spanning multiple files, recall drops to 2.00%–7.84%,
identifying multi-file causal tracing as a recurring limitation. (3) Autonomous test generation increases defect
recovery: Agent-authored tests increase file, function, and hunk localization recall by 4.99, 2.77, and 2.69
percentage points over the baseline of executing existing repository test suites, showing the effect of active
test authoring on defect identification.
2 SpecEngineeringBench
SpecEngineeringBench evaluates coding agents under the conditions of specification conformance verification.
Agents derive test scopes and defect oracles from product specifications without target hints or issue reports.
The benchmark defines two complementary tasks: Task 1 (Test Generation) measures whether an agent
authors valid and discriminating test suites from specifications; Task 2 (Defect Discovery and Reporting)
measures whether executing and analyzing tests enables an agent to trace failures to root causes. Table 1
compares this benchmark with existing testing and repair suites.
2.1 Task Formulation
Each benchmark instance is formalized as a tuple (ri,di,ei,Bi), where ri is the unrepaired repository snapshot,
di is the product requirements document, ei is the isolated Docker runtime, and Bi (|Bi|≥ 4) represents
the set of coexisting reference defects. The agent A has access only to (ri,di,ei), with no issue descriptions
or target location hints provided. To separate test synthesis ability from runtime diagnostic reasoning, we
establish two independent tasks:
Task 1: Test Generation (π1). The agent generates a standalone test suite:
T (1) i =A(ri,di,ei;π1). (1)
The evaluation harness executes T (1) i against both the defective snapshot ri and the ground truth repaired
snapshot r+ i out of band, scoring execution validity (HP), defect discrimination rate (F2P), and functional
coverage (EC, CFG).
Task 2: Defect Discovery and Reporting (π2). The agent conducts active exploration by authoring and
executing temporary test probesT (2) i on ri, producing a structured diagnostic report:
T (2) i ,Ri ) =A(ri,di,ei;π2). (2)
The submission Ri must substantiate each suspected defect with reproducible execution logs and source-
grounded locations, scored against reference defectsBi across file, function, and edit-hunk granularities.
2.2 Evaluation Protocol
The evaluation protocol assesses two capabilities: generating test suites that cover specified functionality and
check correctness, and discovering defects to report exact source locations. We evaluate test validity, defect
detection, and coverage in Task 1, and localization recall and precision in Task 2.
Test validity and defect detection. For instance i, let Ti be the registered submitted tests, Hi the subset
passing on the repaired snapshot r+ i , and Fi the subset failing on the defective snapshot ri and passing on r+ i .
We compute Head Pass Rate (HP) by pooling test counts across the M scored instances. Fail-to-Pass Rate
(F2P) averages the fraction of discriminating tests within each instance:
HP =
∑M
i=1 |Hi| ∑M
i=1 |Ti|
, F2P = 1 M
M∑
i=1
|Fi|
|Ti|. (3)
HP checks compatibility with the repaired implementation; F2P requires a failure that disappears after repair,
confirmed by repeated execution on both snapshots. F2P measures the share of generated tests that expose a
defect. We report Num =M−1 ∑ i |Ti| as the mean submitted suite size.
Functional and change coverage. Entry Coverage (EC) measures how broadly tests exercise the target
functionality, while Change-focused Coverage (CFG) measures whether they reach the executable lines changed
by the reference fixes. Let Ei denote executable file–line pairs in the reference coverage ranges, ∆i executable
changed file–line pairs, and Ci the union covered by the submitted suite, all on r+ i . We average the coverage
ratios across M evaluated instances with valid environments:
EC = 1 M
M∑
i=1
|Ci ∩Ei|
|Ei| , CFG = 1 M
M∑
i=1
|Ci ∩ ∆i|
|∆i| . (4)
The suite level union counts each covered line once, and the outer mean gives each instance equal weight.
These coverage targets remain evaluator only; agents must identify the implementation from the requirements.
Defect localization. Localization Recall (LR) measures the proportion of reference defect locations re-
covered by a report, while Localization Precision (LP) penalizes unsupported locations. For granularity
g∈{file, function, hunk}, let Gg i and P g i denote the reference and predicted location sets. With matched
reference count ag i and credited prediction count bg i , we compute
LRg i = ag i |Gg i |, LPg i = bg i |P g i |. (5)
Files match by normalized paths; functions additionally require matching names. For hunks, a reported line
group matches a reference edit when sharing a file and containing source lines within τ = 3 lines of each other.
Hunk matching uses defective snapshot coordinates, with source line anchors for insertion edits.
Table 2 SpecEngineeringBench statistics by recorded defects per instance. Repositories: distinct upstream projects
within each group; a project can occur in multiple groups, so the total is deduplicated. Occurrences: recorded defects
counted separately in each instance. Source kLOC: non-documentation source code in the actual defective snapshots,
excluding comments and blank lines but retaining tests, dependencies, and generated code (1 kLOC = 1,000 lines).
Source kLOC, reference files, and reference edit hunks are shown as median (range); files and hunks are the evaluator’s
localization targets.
Defects / instance Instances Repositories Occurrences Source kLOC Ref. files Ref. hunks
Total 100 78 531 80.4 (1.9–1,966.1) 5 (1–21) 11.5 (2–71)
Distinct bug localization. We measure the percentage of evaluable reference bugs successfully localized
across all scored instances. Each source pull request defines one bug occurrence. A bug is localized when the
report matches all reference files, function symbols, and more than half of the reference edit hunks. Function
symbols include &lt;module&gt; for edits outside functions. Let Bi denote bugs with evaluable reference mappings
in scored instance i, and zib indicate whether bug b satisfies these three conditions. We compute
Bugs Localized (%) = 100×
∑M
i=1
∑
b∈Bi zib ∑M
i=1 |Bi|
We apply the same calculation to bugs involving a single file or multiple files, and report the percentage of
scored instances in which every evaluable bug is localized. Our success criterion evaluates submitted defect
locations.
2.3 Dataset Characteristics
SpecEngineeringBench comprises 100 instances from 78 open-source Python repositories spanning 16
application categories, with 531 recorded defect occurrences (Table 2). Each instance contains 4–15 defects,
with a median of 5 and a mean of 5.31. To describe the extent of multi-defect assessment, Table 2 groups
instances by recorded defect count: (1) 4–5 defects (74 instances); (2) 6–9 defects (24 instances); and (3)
10–15 defects (2 instances).
Repository scope and requirements. The 78 repositories represent 16 application categories under the
repository inventory’s classification. Figure 2 shows the instance distribution across these categories, instance-
level defect counts, and localization scopes. Their defective snapshots have a median of 80,449.5 non-
documentation source lines (Table 2). Each instance pairs its snapshot with a product requirements document
(PRD) describing the specified capabilities, expected results, boundary conditions, and error behavior, together
with a Docker execution environment. The PRD specifies what should work; the agent must determine where
and how to test it. Submitted suites distinguish unit, integration, and acceptance tests to exercise components,
interactions, and observable behavior.
Defect scope and reference annotations. The recorded defects span a median of 5 reference files and 11.5
edit hunks per instance, requiring reports to identify multiple locations within the same repository. Our
analysis covers 17 observed defect types in three families: incomplete feature implementation (5 types),
incorrect feature implementation (7 types), and generic programming errors (5 types). The reference
metadata links each recorded defect to its source PR, fix, regression tests, and source locations, and supplies
the repaired snapshot and executable coverage ranges used in Section 2.2.
3 Experiments
We evaluate frontier coding agents on SpecEngineeringBench across five core research questions: RQ1
assesses the quality of tests generated for the specified functionality and agents’ ability to localize defects
instances
(a) Application domains
Database  17 (17.0%)
Software Dev.  15 (15.0%)
Data Analysis  14 (14.0%)
Internet  10 (10.0%)
Security  8 (8.0%)
Multimedia  7 (7.0%)
Scientific / Eng.  6 (6.0%)
Terminals  6 (6.0%)
File Formats  4 (4.0%)
System  3 (3.0%)
Communications  2 (2.0%)
Games / Entertain.  2 (2.0%)
Office/Business  2 (2.0%)
Text Processing  2 (2.0%)
Desktop Env.  1 (1.0%)
Home Automation  1 (1.0%)
Recorded defects per instance
50Instances (%)
Median: 5
(b) Defects per instance
Reference locations per instance (log scale)
100Cumulative instances (%)
(c) Localization scope
Files (median 5)
Hunks (median 11.5)
Figure 2 Dataset composition and localization scope across all 100 instances. (a) Application-domain shares; the
percentages and counts sum to 100 instances, drawn from 78 distinct repositories. (b) The distribution of recorded
defects per instance; because there are 100 instances, bar counts equal percentages. (c) Empirical cumulative
distributions across instances for the number of reference files (solid line) and reference edit hunks (dashed line);
the horizontal axis is logarithmic and the vertical axis is the percentage of instances at or below each scope. Defect
occurrences are counted separately in each instance.
through testing; RQ2 measures the proportion of distinct reference bugs localized within each instance; RQ3
investigates whether agents are more effective at discovering certain defect types than others; RQ4 examines
the mechanisms behind model failures in test construction and defect localization; and RQ5 compares defect
localization using repository-provided and agent-authored test suites.
3.1 Experimental Setup
Foundation models and agent harnesses. We evaluate frontier models across native production harnesses:
Anthropic Claude (Claude-Opus-5 (Anthropic, 2026b), Claude-Sonnet-5 (Anthropic, 2026c) via Claude
Code (Anthropic, 2026a)), OpenAI GPT (GPT-6-Astra (OpenAI, 2026c), GPT-5.6-Sol (OpenAI, 2026b) via
Codex (OpenAI, 2026a)), Moonshot Kimi (Kimi-K3 (Moonshot AI, 2026) via Claude Code (Anthropic, 2026a)),
DeepSeek (DeepSeek-V4.1-Flash (DeepSeek AI, 2026) via Claude Code), and Z.ai GLM (GLM-5.3 (Z.ai, 2026)
via Claude Code) and under vendor recommended production configurations at high reasoning effort.
Container execution and environment isolation. Benchmark tasks are packaged and verified using the
standardized Harbor (v0.23.0) containerized framework (Harbor Team, 2026), ensuring out-of-band verifier
execution. Trials execute in isolated containers with outbound networking disabled.
3.2 RQ1: Test Validity Decouples from Defect Detection
Execution validity converts into defect exposure at low rates. Table 3 shows a numerical gap between test
validity and defect exposure: mean HP reaches 91.47% across seven agents, while mean F2P is 26.36%. In an
inspection of 49,317 registered tests from 500 evaluations across five systems, 67.44% pass on the repaired
snapshot without failing on the defective snapshot, 24.17% satisfy F2P, and 8.39% fail on the repaired snapshot.
The primary outcome is a test that executes successfully while leaving defective behavior unexposed. Across
Table 3 Main results on SpecEngineeringBench. Task 1 evaluates test generation and Task 2 evaluates defect discovery
and reporting; HP pools test counts across scored instances; all other percentages and Num are averaged across
scored instances. HP is Head Pass Rate (the fraction of registered tests that pass on the repaired snapshot), F2P is
Fail-to-Pass Rate (the fraction that fail on the defective snapshot and pass on the repaired snapshot), EC is Entry
Coverage (the fraction of executable target-functionality lines covered), and CFG is Change-focused Coverage (the
fraction of executable reference changed lines covered). LR and LP are localization recall and precision, computed over
the repository, at file, function, and hunk granularity; hunk matches use a tolerance of τ = 3 lines (see Section 2.2).
Num is the mean number of submitted test cases; all other metric values are percentages. For each percentage metric,
the top three distinct values are shaded from darkest (best, bold) to lightest; ties share a shade. Num reports suite size.
Model Harness
Task 1: Test Generation Task 2: Defect Discovery and Reporting
HP F2P EC CFG Num
File Function Hunk
LR LP LR LP LR LP
Open-Source Models
DeepSeek-V4.1-Flash
(DeepSeek AI, 2026)
Claude Code 92.25
Kimi-K3
(Moonshot AI, 2026)
Claude Code
GLM-5.3
(Z.ai, 2026)
Claude Code
Closed-Source Models
Claude-Sonnet-5
(Anthropic, 2026c)
Claude Code 90.65 21.78 68.23 72.88 68.74 62.89 73.82 40.08 50.49 41.20 66.33
Claude-Opus-5
(Anthropic, 2026b)
Claude Code
GPT-5.6-Sol
(OpenAI, 2026b)
Codex 86.02
GPT-6-Astra
(OpenAI, 2026c)
Codex 90.37
Table 4 F2P by Change-focused Coverage (CFG) interval for all seven models, each evaluated on 100 instances. Each
entry is the mean per-instance F2P within the indicated CFG interval; both CFG and F2P are expressed as percentages.
Intervals include their lower endpoint and exclude their upper endpoint, except the final interval also includes 100.
N/A denotes an empty interval. The lowest-coverage interval contains at most three instances per model and is left
unshaded; in every other interval, the three highest distinct values are shaded from darkest (best, bold) to lightest,
and ties share a shade.
Model Change-focused Coverage
F2P
DeepSeek-V4.1-Flash – 19.19
Kimi-K3 0.00
GLM-5.3 – 21.49 15.47 12.25 24.40
Claude-Sonnet-5 1.41 24.32 16.15 19.81 24.24
Claude-Opus-5 0.00
GPT-5.6-Sol 2.00
GPT-6-Astra 1.12 7.35
these evaluations, 5.60% contain passing repaired snapshot tests with zero F2P tests. Tests must distinguish
supported behavior from deviations present in the defective implementation. Cases 1 and 3 demonstrate
this pattern: broad passing suites leave explicit options or boundary contracts unchecked (see also Astra
Cases 4–6).
Reaching patched code does not ensure behavioral discrimination. Across seven agents, EC averages
75.29% and CFG averages 80.48%, indicating broad execution of target functionality and reference fix regions.
Table 5 Distinct bug localization in Task 2. A bug is localized when all reference files and function (including &lt;module&gt;)
are matched and hunk recall exceeds 50%, with a tolerance of three lines. Bugs Localized is the number of localized
reference bugs divided by the number of evaluable reference bugs across scored instances, with each bug occurrence
weighted equally. Overall includes all evaluable bugs; Single-file bugs and Multi-file bugs apply the same calculation to
bugs whose reference locations span one file or multiple files, respectively. In each column, the three highest distinct
values are shaded from darkest (best, bold) to lightest.
Model Overall Single-file bugs Multi-file bugs
Open-Source Models
DeepSeek-V4.1-Flash 37.93 46.19
Kimi-K3 42.72 52.14
GLM-5.3 42.34 51.90 2.94
Closed-Source Models
Claude-Sonnet-5 33.14 40.63 2.00
Claude-Opus-5
GPT-5.6-Sol
GPT-6-Astra
Table 4 groups each model’s instances by CFG. Even in the 80–100% coverage interval, mean F2P ranges
from 24.24% to 37.82% across models. Executing most reference changed lines therefore does not ensure that
submitted tests distinguish the defective and repaired snapshots. Tests can execute relevant lines without
supplying defect-triggering inputs or checking the affected behavior. Cases 1 and 2 illustrate requirements-
derived assertions exposing behavior left unchecked by repository tests, while Astra Case 5 provides a Task 1
example of assertions that distinguish the two snapshots.
Defect reporting loses recall at finer localization granularity. Task 2 measures agreement with reference
defect locations across file, function, and hunk granularities. Mean Localization Recall (LR) drops by 26.81
percentage points from the file level (78.11%) to the function level (51.29%), and measures 51.88% at the
hunk level. Localization Precision (LP) drops by 21.56 percentage points from the file level (75.33%) to the
function level (53.77%) and rebounds to 68.78% at the hunk level under the τ = 3 line tolerance. Agents
identify relevant source files; once isolating a defective function, they pinpoint the edit hunk with minimal
recall loss. Between these stages, agents face difficulty isolating root cause functions among surrounding
callers and helpers within identified files.
3.3 RQ2: Agents Leave Substantial Gaps in Distinct Bug Localization
Agents localize less than half of reference bugs. Across evaluated frontier models, the percentage of
reference bugs successfully localized ranges from 33.14% to 49.04% (Table 5). GPT-6-Astra attains 85.85%
recall at the file level (Table 3), while localizing 49.04% of distinct reference bugs across scored instances.
Identifying an affected file through test execution does not isolate the underlying defective functions and code
modifications. Authoring tests that trigger visible runtime exceptions can expose repository files without
covering the specific boundary inputs required to localize the full defect.
Defects spanning multiple files show lower localization. Localization rates depend on bug scope. Across
models, agents localize 40.63%–59.05% of bugs located within a single file, while localization rates decrease to
2.00%–7.84% for bugs spanning multiple files (Table 5). Multi-file defects involve contract mismatches and
state transformations across component boundaries. Agents primarily write unit tests for isolated functions,
producing test suites that omit execution paths traversing multiple modules. When a test fails, the agent
investigates the immediate exception frame, leaving callers and dependent components uninspected.
Distribution of localized defects across instances. In instance-level evaluations, agents localize every
evaluable bug in 4.00% to 11.00% of instances. In 70.71% to 88.89% of instances, submissions contain a
combination of localized and unlocalized defects. After localizing at least one bug in an instance, GPT-6-Astra
leaves remaining coexisting bugs unlocalized in 83.00% of instances. Exploration frequently halts after
confirming an initial failure, leaving coexisting defects in the repository undetected.
DeepSeekKimi-K3GLM-5.3GPT-5.6-SolGPT-6-Astra
Incomplete data processing  (55)
Missing input validation  (25)
Incomplete error handling  (26)
Incomplete configuration  (10)
Incomplete output  (5)
Incorrect data processing  (65)
Incorrect input validation  (10)
Incorrect path / resource  (8)
Incorrect output  (19)
Incorrect configuration  (16)
Incorrect regular expression  (11)
Performance / resource issue  (13)
Typo / symbol error  (3)
Variable initialization error  (3)
Generic data-operation error  (3)
Missing type conversion  (2)
Loop / control-flow error  (7)
DeepSeekKimi-K3GLM-5.3GPT-5.6-SolGPT-6-Astra
(a) (b)
17 observed types. Parentheses: instance count. Cohorts overlap; 12 unresolved labels excluded.
Incomplete implementation Incorrect implementation Generic programming errors
Figure 3 Instance-averaged localization recall (%) by defect-type cohort for the five evaluated systems with existing
defect-type annotations. Panel (a) reports function-level recall and panel (b) reports hunk-level recall; columns within
each panel are DeepSeek-V4.1-Flash, Kimi-K3, GLM-5.3, GPT-5.6-Sol, and GPT-6-Astra. Parentheses give the number
of instances in each cohort; multiple defects of the same type within one instance do not increase its weight. These
instances contain 442 recorded defect occurrences, of which 430 have type labels; 12 unresolved labels are excluded
from cohort membership. The 14 replacement instances await type annotation.
3.4 RQ3: Discovery Capabilities Skew Across Defect Types
Incomplete behaviors create shared blind spots across models. Figure 3 shows low recall across several
recurring defect categories. In the Incomplete data processing cohort (55 instances), function and hunk LR
average 50.88% and 50.23% across the five models. The Missing input validation cohort (25 instances) yields
hunk LR between 48.64% and 53.87%. Output cohorts also show low recall, with mean hunk LR of 51.83%
for Incorrect output (19 instances) and 40.56% for Incomplete output (five instances). Weaknesses recur across
data transformations, validation routines, and output serialization, indicating that uncompleted behaviors
challenge testing across all evaluated agents.
Localization accuracy within identified files varies across defect types. Conditioning on complete file
recall isolates localization failures within known files. Across the five models, 46 model instance records in
the Missing input validation cohort identify every reference file; 95.65% omit reference functions and 93.48%
omit reference hunks, with mean function and hunk LR at 66.51% and 60.71%. In the Incorrect configuration
cohort, 89.58% and 91.67% of the 48 records with complete file recall omit functions and hunks. In the
Incorrect regular expression cohort, omission rates drop to 44.00% across 25 complete file records, where mean
function LR reaches 90.57%. Discovering all relevant files leaves differing residual gaps across defect types,
with input validation and configuration requiring more specific inspection within discovered files.
Cohort recall metrics encompass omissions and uncredited predictions. The Performance / resource
issue and Incomplete data processing cohorts yield similar mean hunk LR (53.67% and 50.23%), while their
reports combine omissions and uncredited predictions differently (Table 6). In the performance cohort, 35.38%
Table 6 Localization Recall (LR) and Localization Precision (LP) across defect-type cohorts for the five evaluated
systems on the 86 annotated instances retained in the current benchmark. LR is the percentage of reference locations
recovered, and LP is the percentage of reported locations credited by the evaluator, computed at file, function, and
hunk granularity. Each entry is the mean over all eligible model–instance records in the cohort at the indicated
granularity; cohorts overlap and each instance is evaluated against its complete reference set. In each column, the
three cohorts with the highest values are shaded from darkest (bold) to lightest; ties share a shade.
Defect type File Function Hunk
LR LP LR LP LR LP
Incomplete implementation
Incomplete data processing 76.83 72.03 50.88 50.58 50.23 65.70
Missing input validation 81.87 74.95 52.54 53.59 51.32 70.36
Incomplete error handling 76.51 73.38 51.85 53.88 50.62 68.62
Incomplete configuration 73.97 80.30 52.08 57.37 44.95 69.66
Incomplete output 71.89 76.13 48.17 59.59 40.56 65.26
Incorrect implementation
Incorrect data processing 79.04 75.09 54.71 54.28 52.89 67.95
Incorrect input validation 81.89 76.85 56.35 50.37 51.46 69.45
Incorrect path / resource 87.62 72.00
Incorrect output 76.08 71.71 52.54 56.16 51.83 66.54
Incorrect configuration 85.65 76.06 59.89 49.60 55.08 67.65
Incorrect regular expression 76.12 79.55 59.00 58.41 54.38 71.53
Performance / resource issue 81.15
Generic programming errors
Typo / symbol error
Variable initialization error 81.43
Generic data-operation error
Missing type conversion 80.00 66.36 66.33 48.73 60.25 58.02
Loop / control-flow error
of reports attain complete hunk precision while omitting reference hunks, recovering 55.10% of reference
hunks on average. In the incomplete data processing cohort, 81.45% of reports simultaneously omit reference
hunks and include uncredited predictions, compared with 56.92% in the performance cohort. Recovering these
defects requires wider reference coverage alongside selective candidate reporting.
3.5 RQ4: Behavioral Failure Modes in Test Construction and Localization
Existing implementation behaviors replace specification-based oracles. Assertion mismatches account
for 31.6% of reviewed Task 1 failure mechanisms, and misconfigured mocks account for 37.5%; invalid input
or setup accounts for 7.4%, API or parameter errors for 22.8%, syntax or collection failures for 1.5%, and
runtime exceptions for 3.7%. Inspection of execution trajectories indicates that agents infer test oracles
from repository outputs, default fixtures, and existing return patterns, leaving requirements from the PRD
unencoded in assertions. The resulting test suites execute cleanly while validating existing defective behaviors,
failing to produce assertions that distinguish defective implementations from repaired ones.
Causal tracing halts at initial failure locations. Among reviewed localization failure mechanisms, premature
search termination accounts for 36.0%, evidence underuse for 30.9%, and dependency truncation for 25.0%.
These failure modes reflect a shared pattern: upon observing a test failure or exception traceback, an agent
anchors on the first visible error frame or entry point and halts exploration. Agents omit inspection of upstream
caller hierarchies, cross file data flows, and execution logs needed to isolate the root cause. Submitted defect
reports record immediate symptom locations while leaving the underlying defect path unexamined.
Defensive reporting trades completeness for precision. Reporting at an incorrect granularity accounts
for 4.4% of reviewed localization failure mechanisms, while conservative omissions account for 19.9% and
identifying symptoms as causes accounts for 25.0%. Faced with causal ambiguity, agents employ two reporting
Table 7 Defect localization with repository-provided and agent-authored tests for GPT-5.6-Sol with Codex on the
same 100 instances. LR and LP denote localization recall and precision, respectively. Values are instance-averaged
percentages. Green upward and red downward annotations show changes in percentage points, computed before
rounding.
Test suite
File Function Hunk
LR LP LR LP LR LP
Repository-provided tests 74.81 78.00 49.82 60.16 49.53 73.59
Agent-authored tests 79.80↑+4.99 75.26↓-2.74 52.59↑+2.77 58.55↓-1.60 52.22↑+2.69 70.34↓-3.25
strategies: they report coarse scopes by naming test drivers, entry interfaces, or configuration files in place of
production code, or they omit plausible candidate locations to prevent uncredited predictions from reducing
precision scores. This pruning produces sparse reports that omit confirmed defect locations and reduce the
completeness of findings.
3.6 RQ5: Autonomous Testing Improves Defect Recall Beyond Existing Suites
We compare GPT-5.6-Sol with Codex on the same 100 instances. With Repository-provided tests, the agent
executes the existing test suite; with Agent-authored tests, it authors tests from the PRD. Table 7 compares
localization recall and precision using the same paired reports and reference annotations, giving each instance
equal weight.
Agent-authored testing increases average recall across a subset of instances. Table 7 reports GPT-
5.6-Sol results across 100 instances under two execution conditions: running repository-provided tests and
authoring tests from the PRD. Authoring tests increases instance-averaged recall by 4.99 percentage points
for files, 2.77 percentage points for functions, and 2.69 percentage points for hunks, while mean precision
decreases by 2.74, 1.61, and 3.25 percentage points (differences computed before rounding). These recall gains
concentrate in specific instances: function recall improves in 31% of instances and hunk recall improves in
35%, while the median paired change across all three granularities is zero. Authoring tests improves defect
coverage in instances where additional tests support further discovery.
Recall gains expand partial discoveries through broader file identification. Among instances with im-
proved function and hunk recall, 87.10% and 91.43% obtain nonzero recall under repository-provided tests,
indicating that autonomous testing expands partial discoveries. Higher file recall accompanies 70.97% of
function improvements and 68.57% of hunk improvements. Authoring tests broadens the set of affected files
identified while recovering additional functions and hunks. Cases 1–3 in Appendix D illustrate how the two
testing settings produce different evidence for defect investigation.
Report growth exceeds matched locations and reduces precision. Agent-authored testing increases
reported function locations from 868 to 1,011 (+16.47%), while recovered reference functions increase from
521 to 572 (+9.79%). Reported hunks increase from 527 to 608 (+15.37%), while recovered reference hunks
increase from 572 to 626 (+9.44%). Total reported locations increase at a higher rate than confirmed defect
sites, which lowers mean function and hunk precision by 1.60 and 3.25 percentage points (Table 7). Among
instances with improved recall, 51.61% at the function level and 40.00% at the hunk level show lower precision.
Agent-authored tests support broader discovery, while selecting candidate locations to report remains a
constraint on precision.
4 Related Work
Coding Agents. Agents based on large language models (Yang et al., 2024; Wang et al., 2025b; Chen et al.,
2026) use tool environments to search repositories, edit source files, and execute commands over multiple turns.
Existing benchmarks evaluate code generation (Liang et al., 2026a), repository level issue resolution (Jimenez
et al., 2024), complex feature implementation (Zhou et al., 2026), and lifecycle workflows (Guan et al., 2026);
SWE-smith (Yang et al., 2026) expands training distributions for software engineering agents. Executing
existing tests evaluates command execution without measuring an agent’s ability to determine which behaviors
require testing (Shang et al., 2026; Chen et al., 2026). SpecEngineeringBench evaluates this test design
capability under the configurations specified in Section 3.1.
Benchmarks for Test Generation. Automated test generation includes regression testing (Rastenis et al.,
2026), search methods (Deljouyi et al., 2026), and iterative generation with execution feedback (Zhang
et al., 2026a; Xu et al., 2026; Rastenis et al., 2026). Existing benchmarks evaluate agents on specified
targets: TestEval (Wang et al., 2025a), TestBench (Zhang et al., 2024), and TestGenEval (Jain et al., 2025)
isolate individual functions, classes, and source files, while CLOVER (Xu et al., 2025) examines coverage on
specified components. Issue based benchmarks such as SWT-Bench (Mündler et al., 2024) and TDD-Bench
Verified (Ahmed et al., 2024) evaluate translating issue descriptions into reproduction tests (Zhang et al.,
2026b; Guo et al., 2026; Fei et al., 2026). In proactive defect discovery, TestExplora (Liu et al., 2026) supplies
entry interfaces, Active-SWE (Li et al., 2026) restricts inspection to review files, and SWE-sweep (Lieret
et al., 2026) grades patches without evaluating executable test evidence. Coverage and execution metrics can
overlook subtle defects (Xue et al., 2026; Zhao et al., 2026; Ahmed et al., 2026). SpecEngineeringBench
evaluates requirements-based testing on prerelease repositories with multiple coexisting defects.
5 Conclusion
We introduce SpecEngineeringBench, a benchmark for evaluating coding agents as autonomous specification
engineers through requirements-driven testing of repositories containing multiple real-world defects. Its two
independent tasks assess generated test quality and defect localization without supplying issue descriptions or
investigation targets. Evaluations reveal a gap between test validity and defect detection: most submitted
tests pass on repaired implementations, while substantially fewer expose defects. Higher coverage and larger
test suites do not consistently translate into better defect detection or more precise localization, so each
capability requires direct assessment. Relying solely on a repository’s existing test suite reveals fewer defects
than allowing agents to explore the repository and generate additional tests, demonstrating the value of active
investigation beyond existing test coverage. As requirements are increasingly expanded into specifications
automatically, verifying implementations against those specifications becomes the bottleneck of autonomous
development. SpecEngineeringBench provides an empirical foundation for this verification capability, with
future extensions to agent-generated specifications and additional programming languages.