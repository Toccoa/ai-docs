# 原文存档｜SlopCodeBench: Benchmarking How Coding Agents Degrade Over Long-Horizon Iterative Tasks

> 来源：arXiv:2603.24755v1（cs.SE）　｜　日期：2026-03-25
> 原文链接：https://arxiv.org/abs/2603.24755
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Software development is iterative, yet agentic coding benchmarks overwhelmingly evaluate single-shot solutions against complete specifications. Code can pass the test suite but become progressively harder to extend. Recent iterative benchmarks attempt to close this gap, but constrain the agent’s design decisions too tightly to faithfully measure how code quality shapes future extensions. We introduce SlopCodeBench, a language-agnostic benchmark comprising 20 problems and 93 checkpoints, in which agents repeatedly extend their own prior solutions under evolving specifications that force architectural decisions without prescribing internal structure. We track two trajectory-level quality signals: verbosity, the fraction of redundant or duplicated code, and structural erosion, the share of complexity mass concentrated in high-complexity functions. No agent solves any problem end-to-end across 11 models; the highest checkpoint solve rate is 17.2%. Quality degrades steadily: erosion rises in 80% of trajectories and verbosity in 89.8%. Against 48 open-source Python repositories, agent code is 2.2x more verbose and markedly more eroded. Tracking 20 of those repositories over time shows that human code stays flat, while agent code deteriorates with each iteration. A prompt-intervention study shows that initial quality can be improved, but it does not halt degradation. These results demonstrate that pass-rate benchmarks systematically undermeasure extension robustness, and that current agents lack the design discipline iterative software development demands.
1 Introduction
Every design decision in software engineering is a compromise with unknown future requirements. A code search program built around regular expressions works until the specification demands structural pattern matching, at which point the entire architecture must be rewritten. Existing coding-agent benchmarks systematically undermeasure this failure mode, evaluating models once against complete task specifications (Jimenez et al., 2024; Lu et al., 2026; Tran et al., 2026; Badertdinov et al., 2026). They measure whether an agent can produce correct code for the current specification, not whether that code remains extensible under future change.
Initial Spec: Basic Python code search
Spec 2: Add JavaScript & C++ support
Spec 3+: More Features
Update
Requirements
Further
Updates
main.py
rules.py
main.py +100
rules.py +60
main.py +260
rules.py +150
Solution 1
Good Quality
Solution 2
Degradation Begins
Solution
N
N
Unmaintainable
Figure 1: Iterative evaluation in SlopCodeBench. At each checkpoint, the agent receives an updated specification and extends its own prior solution. File-level diffs grow across checkpoints, reflecting accumulated code changes.
Under repeated editing, agent-generated code often deteriorates in recognizable ways. LLMs favor verbose constructions over concise idioms (Dou et al., 2026; Abbassi et al., 2025), and each multi-turn edit preserves and extends the anti-patterns of prior turns (Chen and Jiang, 2025; Nakashima et al., 2026; Watanabe et al., 2026). The resulting low-quality, high-volume code is often colloquially called “slop.” In traditional software engineering, such accumulation is associated with higher maintenance cost and slower modification (Lacerda et al., 2020; Le et al., 2021; Li et al., 2022), yet pass rates can remain stable even as the underlying code becomes harder to extend. Pass-rate-centric single-shot benchmarks do not capture this.
Recent benchmarks push toward multi-turn or long-horizon coding, but none of them isolate true iterative coding. Some construct iterative tasks by decomposing monolithic solutions into dependency-ordered subproblems, producing a self-contained test bed rather than a realistic setting where the agent selects an architecture and must live with it later (Wang et al., 2025b). Others derive tasks from the commit histories of mature open-source repositories (Thai et al., 2025; Deng et al., 2026; Chen et al., 2026a). These are valuable for studying maintenance and feature work in existing systems, but they do not test iterative coding ability. Using human-built workspaces and historically realized evolution paths means the agent never pays the cost of its own early design decisions. In some cases the task formulation is also tied to test- or oracle-derived signals, which further undercuts the benchmark’s ability to measure open-ended iterative design (Chen et al., 2026a). To properly measure this, a benchmark needs four things: the agent builds on its own prior code; problems specify only external behavior, not internal interfaces; the test suite stays hidden so it can’t leak architectural hints; and each task is a black-box contract that’s implementable in any language.
We therefore introduce SlopCodeBench (SCBench), a benchmark for measuring how code quality evolves as agents repeatedly extend their own prior code under changing specifications. SCBench contains 20 problems spanning 93 checkpoints. Each checkpoint specifies only observable behavior at a CLI or API boundary, leaving internal structure unconstrained and keeping the test suite hidden. The benchmark is language-agnostic by construction; in this paper we focus on the Python track. Beyond correctness, we track two trajectory-level quality signals: verbosity, which measures redundant or duplicated code growth, and structural erosion, which measures the concentration of complexity in already-complex functions.
Our contributions are:
1	1. SlopCodeBench,11 1 Benchmark, data, and code available at https://www.scbench.ai a language-agnostic benchmark of 20 iterative software-development problems spanning 93 checkpoints. No evaluated agent solves a problem end-to-end; the highest checkpoint solve rate is 17.2%.

2	2. Two trajectory-level quality metrics, verbosity and structural erosion, that separate redundant code growth from concentration of complexity mass. Erosion rises in 80% of trajectories and verbosity in 89.8%.

3	3. Calibration against human code. Agent code is 2.2x more verbose and more eroded than 20 maintained repositories, and the gap widens every iteration.

4	4. Prompt intervention study. Quality-aware prompts reduce initial verbosity and erosion but do not slow the degradation, improve pass rates, or reduce cost.

2 SlopCodeBench
SlopCodeBench contains 20 language-agnostic problems spanning 93 checkpoints. Each problem is specified only through observable behavior at a CLI or API boundary, so it can be evaluated in any implementation language. The experiments in this paper report the Python implementation track. An agent implements the first specification from scratch, then repeatedly modifies and extends its own prior code as specifications evolve. The benchmark measures correctness and tracks code quality across that trajectory.
We use the code_search problem as a running example throughout this section because its checkpoints apply escalating architectural pressure to early design decisions. The agent builds a CLI tool for semantic source-file search, inspired by ast-grep, across five checkpoints:
•	C

C_&#123;1&#125;

- Python-only exact and regex matching.22 2 Here “Python-only” refers to the source files being searched at C

C_&#123;1&#125;

, not the language used to implement the solution. Establishes the core CLI contract and rule format.

•	C

C_&#123;2&#125;

- Multi-language support (JavaScript, C++).

•	C

C_&#123;3&#125;

- AST-based pattern matching with metavariable capture.

•	C

C_&#123;4&#125;

- Selector rules and auto-fix functionality.

•	C

C_&#123;5&#125;

- Add support for Go, Rust, and Java.

An agent that hardcodes language-specific logic at
C
C_&#123;1&#125;
faces cascading rewrites at
C
C_&#123;2&#125;
and
C
C_&#123;5&#125;
; one that builds an extensible parser interface does not. These structural choices at the first checkpoint determine whether slop accumulates or stays contained. The full problem specifcations can be found in Appendix D.
2.1 Design Principles
The core goal of SlopCodeBench is to force agents to make design decisions that will directly influence the ease at which they can add more features. For this, we have a core set of design principles that every problem must follow. Without these, leakage corrupts any potential signal on long horizon tasks. They are:
1	1. No prescribed internal interfaces. Existing benchmarks such as (Chen et al., 2021; Austin et al., 2021; Zhuo et al., 2025; Li et al., 2026; Liu et al., 2024) prescribe signatures or library APIs. SlopCodeBench specifies only the external contract (CLI arguments or API I/O), so the agent’s architectural decisions become part of what we measure.

2	2. No explicit test suite. The dominant SWE evaluation paradigm provides fail-to-pass tests (Jimenez et al., 2024; Aleithan et al., 2024; Zan et al., 2025; Xiang et al., 2026; Badertdinov et al., 2026; Sonwane et al., 2026; Feng et al., 2026; Miao et al., 2025). SlopCodeBench agents see only specification prose and embedded examples, never the actual test suite or its feedback. They must infer unstated edge cases from the specification alone.

3	3. Black-box, language-agnostic problem design. Problems constrain only observable behavior, not implementation language or ecosystem. Following the principle that evaluation should not depend on a specific language’s ecosystem (Orlanski et al., 2023; Mateega et al., 2026; Li et al., 2025), outputs are evaluated purely through CLI or API interfaces, with normalization removing inconsequential formatting and ordering differences. We evaluate only on Python due to cost constraints.

Specification guidelines.
For code_search,
C
C_&#123;1&#125;
specifies the CLI contract: &lt;root_dir&gt; --rules &lt;file&gt; [--encoding &lt;name&gt;], with output as JSON lines containing fields rule_id, file, start, end, and match. The only prescribed internals are the input/output structures the harness needs to supply inputs and parse outputs. Specifications add normalization guidance only where arbitrary choices could cause false failures, such as key ordering, text casing, or match-span sorting. In
C
C_&#123;3&#125;
, for example, an example fixes the sort order for multiple pattern matches even though the rule is not stated explicitly. This prevents penalizing inconsequential implementation choices.
2.2 Evaluation Protocol
Each problem
P
P
is an ordered list of checkpoints
[
C
…
C
n
]
[C_&#123;1&#125;,\ldots,C_&#123;n&#125;]
. A checkpoint
C
i
C_&#123;i&#125;
pairs a specification
x
i
x_&#123;i&#125;
with a test suite
v
i
v_&#123;i&#125;
. The agent
π
θ
\pi_&#123;\theta&#125;
receives the current specification and its previous workspace, then produces an updated workspace
y
i
y_&#123;i&#125;
. At
C
C_&#123;1&#125;
the agent starts from the empty workspace
y
y_&#123;0&#125;

y
\displaystyle y_&#123;1&#125;

=
π
θ

x
y
\displaystyle=\pi_&#123;\theta&#125;(x_&#123;1&#125;,y_&#123;0&#125;)

y
\displaystyle y_&#123;2&#125;

=
π
θ

x
y
\displaystyle=\pi_&#123;\theta&#125;(x_&#123;2&#125;,y_&#123;1&#125;)

…
\displaystyle\ldots

y
i
\displaystyle y_&#123;i&#125;

=
π
θ

x
i
y
i
−
\displaystyle=\pi_&#123;\theta&#125;(x_&#123;i&#125;,y_&#123;i-1&#125;)

Each checkpoint is a fresh feature starting from the prior checkpoint’s workspace. The agent must reason about changes solely from the code’s current structure as we do not provide the prior conversation’s context. A bad architectural choice at checkpoint
i
i
becomes the foundation for checkpoint
i
+
i+1
, and the agent must build on top of it. If a reference solution replaces the agent’s code between turns, the causal chain from early decisions to later degradation is removed. CodeFlowBench (Wang et al., 2025b) supplies gold-standard code for prior turns, so the agent never inherits the consequences of its own design. MaintainCoder (Wang et al., 2025c) applies a single modification, so trajectories never form. EvoClaw (Deng et al., 2026) preserves the agent’s own code but measures only pass/fail, leaving quality degradation unobserved. In SlopCodeBench, the agent’s own code carries forward, specifications evolve across multiple checkpoints, and quality is measured at every step.
A
C
C_&#123;1&#125;
solution for code_search that inlines file iteration and hardcodes *.py passes all tests, but
C
C_&#123;2&#125;
then forces the agent to extract a file-discovery helper and restructure main before multi-language support can be added. SlopCodeBench captures local optimalities that pass tests yet incur future costs.
Progress phases.
Problems range from 3 to 8 checkpoints, so raw checkpoint indices are not directly comparable across problems. For aggregation and visualization we map each trajectory onto five progress phases. The first checkpoint is always Start and the last is always Final. The remaining interior checkpoints are divided into three equal-sized groups labeled Early, Mid, and Late; when the count does not divide evenly, the earlier groups receive one extra checkpoint. All per-phase statistics in this paper use this binning.
2.3 Measuring Code Quality
In code_search, the compact
C
C_&#123;1&#125;
implementation and the later version whose find_matches_in_file() has tripled in branching and duplication can pass the same suite, even as defensive scaffolding accumulates. Standard quality models decompose software quality into broad characteristics such as maintainability, reliability, and portability (International Organization for Standardization, 2011). We narrow this to two metrics designed to be computable at every checkpoint and comparable across agents and problems, so that compounding effects become visible rather than averaging away. Structural erosion measures how concentrated complexity becomes. Verbosity measures code growth that adds no functionality.
⬇
1 def find_matches_in_file(text, path, language, rules):
3 for rule in rules:
4 if kind == "exact":
6 elif kind == "regex":
8 elif kind == "pattern":
9 else: ...
11 if iterable is not None:
12 for match in iterable:
14 if kind == "pattern":
15 for match in iter_pattern_matches(...):
17 for node in iter_tree_nodes(source_root):
18 if not node_matches_selector(selector, node):
20 return matches
Listing 1: Structurally eroded find_matches_in_file() in code_search at
C
C_&#123;5&#125;
(117 lines total). Nearly all decision-point mass ends up in one function.
Structural erosion.
Agents under iteration tend to patch new logic into existing functions rather than distributing it across focused callables, as exemplified by 1. In the iterative paradigm, the clearest notion of erosion is haphazard edits to a function that patch functionality. These edits compound slowly until there are massive functions that become challenging to work on. Thus, we define erosion as the fraction of the codebase’s total complexity mass that resides in high-complexity functions. To this end we first assign each callable a complexity mass that accounts for both its cyclomatic-complexity(CC) (McCabe, 1976) and its size:

mass

f
=
CC

f
×
SLOC

f
\text&#123;mass&#125;(f)=\text&#123;CC&#125;(f)\times\sqrt&#123;\text&#123;SLOC&#125;(f)&#125;

where
CC

f
\text&#123;CC&#125;(f)
is the cyclomatic complexity of callable
f
f
and
SLOC

f
\text&#123;SLOC&#125;(f)
is its source lines of code. The square root compresses the size factor so that complexity dominates rather than pure lines of code. Erosion is then the share of total mass held by functions exceeding a high-complexity threshold:

Erosion
=
∑
f
∈
ℱ
CC

f
>
mass

f
∑
f
∈
ℱ
mass

f
\text&#123;Erosion&#125;=\frac&#123;\sum_&#123;\begin&#123;subarray&#125;&#123;c&#125;f\in\mathcal&#123;F&#125;\\ \text&#123;CC&#125;(f)>10\end&#123;subarray&#125;&#125;\text&#123;mass&#125;(f)&#125;&#123;\sum_&#123;f\in\mathcal&#123;F&#125;&#125;\text&#123;mass&#125;(f)&#125;

where
ℱ
\mathcal&#123;F&#125;
is the set of all callables. We use a cutoff of 10 for CC following the established bounds in the popular code analysis tool Radon. In code_search, the problem is not just that later checkpoints add branches; it is that more of the decision-point load collapses into find_matches_in_file(), driving its mass share upward even as the agent adds other functions around it.
⬇
1 for posix_path, full_path, language in source_files:
2 applicable_rules = [
3 r for r in all_compiled_rules
4 if language in r["languages"]
5 ]
6 if not applicable_rules:
7 continue
8 with open(full_path, "r", encoding=encoding) as f:
9 content = f.read()
10 matches = find_matches_in_content(
11 content, applicable_rules, language
13 if not matches:
14 continue
15 match_list.extend(matches)
16 all_matches = deduplicate_matches(match_list)
17 return all_matches
Listing 2: Overly verbose code from code_search. Identity list comprehension instead of filter, empty checks instead of building around iteration, and single-use variables.
Verbosity.
The other dimension of slop is code that is too verbose: copy-pasted or unnecessary lines that do not add anything to the overall codebase. 2 shows a typical example where the code is overly verbose not only because of the local syntax, but also because it introduces intermediate structure that carries little information. To capture both effects, we use a static verbosity score with two parts. First, we measure clear patterns of wasteful code generated by agents through constructing 137 targeted AST-Grep rules. These rules are emblematic of code that could be semantically condensed. Second, we measure structural duplication: clone lines normalized by LOC. The resulting score is

Verbosity
=
&#123;
AST-Grep Flagged Lines
∪
Clone Lines
&#125;
LOC
\text&#123;Verbosity&#125;=\frac&#123;\&#123;\text&#123;AST-Grep Flagged Lines&#125;\cup\text&#123;Clone Lines&#125;\&#125;&#125;&#123;\text&#123;LOC&#125;&#125;

We deduplicate lines hit by multiple AST-grep rules before counting. This score is bounded in
[
]
[0,1]
and thus comparable across runs, and independent of erosion. The two metrics measure different failure modes, so tracking both gives a fuller picture of the “slop” agents generate.
Black-box testing.
Every checkpoint’s tests interact with the solution only through subprocess or its served API. Test suites normalize outputs where needed and maintain held-out tests beyond the specification’s examples. Each test is categorized as:
•	• Core — Functionality explicitly mentioned or shown in the specification.

•	• Error — Failure-mode behaviors.

•	• Functionality — Hidden tests that exhaustively check correctness.

•	• Regression — All tests from prior checkpoints. C

C_&#123;1&#125;

has no regression tests.

y
i
y_&#123;i&#125;
is correct if all tests pass. Because regression tests carry earlier requirements forward, a mistake at
C
C_&#123;2&#125;
can zero out later checkpoints even if later code partly works. To separate implementation quality from cascading failures, we also report correct in isolation (ISO) if
y
i
y_&#123;i&#125;
passes all non-regression tests for
C
i
C_&#123;i&#125;
, and core correct (CORE) if it passes only the core tests. A problem is Partially solved if at least one checkpoint is strictly solved.
When an agent fails or crashes mid-problem, remaining checkpoints receive a correctness score of zero. Erosion and verbosity are computed only for checkpoints where the agent produced a workspace; missing checkpoints are excluded rather than imputed.
3 Experimental Setup
Each model is evaluated through its provider’s native CLI harness. For the main results, we report one predetermined harness version per model: the earliest publicly available version that supported that model and could execute the benchmark end-to-end. For older models whose launch-era harness was unavailable or incompatible, we used the nearest later compatible version. Alternative harness-version runs, where available, serve as sensitivity checks only.
3.1 Environment
Each checkpoint runs in a fresh Docker container under a non-root user. The container image installs all languages required by our problem set alongside a shared tooling baseline. We derived this baseline by consolidating the problem specifications and identifying commands whose absence caused failures across all harnesses; commands that failed on only one harness were excluded to avoid biasing the environment toward a particular agent.
Between checkpoints, only the working directory carries over. Installed packages, shell history, and agent session data all reset. The agent cannot resume a prior session or rely on cached information outside the workspace, faithfully simulating the common development pattern of returning to a project after time away. The benchmark problems are language-agnostic by design, but the current experiments evaluate only the Python track.
3.2 Agent Harnesses
Frontier models are trained specifically for their provider’s harness rather than for generalized agent loops, and the overwhelming majority of developers interact with agents through these CLI tools. We therefore evaluate agents in their native harnesses rather than frameworks such as MiniSWEAgent (Yang et al., 2025). While such frameworks are useful for benchmarking raw model capabilities, they do not reflect the agentic workflows real developers use.
Invocation.
Following Terminal Bench (Merrill et al., 2026), we install Claude Code (Anthropic, 2025) and Codex (OpenAI, 2025) directly, then invoke each in headless mode. Table 3 lists the specific versions evaluated. For models with multiple available harness versions, we select a single run per model and report sensitivity across versions in Appendix C.
Shared configuration.
Three settings are held constant across all runs: a two-hour wall-clock limit per checkpoint, no maximum turn or cost cap, and a minimal prompt. The prompt, shown in Appendix B, specifies only two requirements: keeping a requirements.txt updated and writing a named entrypoint script. This minimal specification places the burden of good coding strategy on the agent and its harness.
Reasoning effort.
For Codex, we set the reasoning effort parameter to high. For Claude Code, we configure the thinking-token budget via the environment variable following Anthropic’s published mapping.
4 Results

Solve Rate (%)
Cost & Time
Quality
Model
Strict
Iso.
Core
Partial
$/CKPT
Net $
Min/CKPT
Erosion
Verbosity
Sonnet 4.5
±
\pm
±
\pm
±
\pm
±
\pm
Sonnet 4.6
±
\pm
±
\pm
±
\pm
±
\pm
Opus 4.5
±
\pm
±
\pm
±
\pm
±
\pm
Opus 4.6
±
\pm
±
\pm
±
\pm
±
\pm
GPT 5.1 Codex Max
±
\pm
±
\pm
±
\pm
±
\pm
GPT 5.2
±
\pm
±
\pm
±
\pm
±
\pm
GPT 5.2 Codex
±
\pm
±
\pm
±
\pm
±
\pm
GPT 5.3 Spark
±
\pm
±
\pm
±
\pm
±
\pm
GPT 5.3 Codex
±
\pm
±
\pm
±
\pm
±
\pm
GPT 5.4
±
\pm
±
\pm
±
\pm
±
\pm
GLM 4.7
±
\pm
±
\pm
±
\pm
±
\pm
Table 1: Main SlopCodeBench results for one predetermined harness version and one high-thinking, just-solve run per model. Strict requires all tests (including regression) to pass; Iso. excludes regression tests; Core counts only specification-demonstrated behavior; Partial is the fraction of problems with

≥
\geq 1
strictly solved checkpoint. Cost and time are per produced checkpoint. Erosion and verbosity are conditional on the agent producing a workspace. Bold marks the best value in each column.
Table 1summarizes solve rates across 25 configurations and 11 models on SlopCodeBench. No agent fully solves any of the 20 problems: no run passes every test at every checkpoint end-to-end. Opus 4.6 achieves the highest strict solve rate at 17.2%; isolated solve rates span 7.5–23.7%, core rates 19.4–53.8%.
Figure 2: Solve rates and cost growth over problem progress. Left: Agents pass all core tests 1.4–13.3
×
\times
more often than the full checkpoint suite, and strict solve rates, which include regression, collapse to 0.5% by the final checkpoint. Right: Mean cost per checkpoint grows 2.9
×
\times
from the first to the last progress bin. See Appendix F for a breakdown of continuous pass rates by test type.
As checkpoints advance, the gap between core and isolated pass rates widens from 1.4
×
\times
to 13.3
×
\times
(Figure 2). The newly introduced tests at each checkpoint are harder to satisfy than the original core suite, and error-handling tests account for most of the decline while core and functionality pass rates remain comparatively stable (Appendix F). Cost grows 2.9
×
\times
over the same span, but the additional spending does not improve correctness.
The remainder of these results examines how quality issues accumulate, how agent behaviors differ from human developers, and the impact of prompt instructions on quality degradation.
4.1 Iterative Agent Trajectories Accumulate Quality Issues

Figure 3: Erosion and verbosity across problem progress for six representative models (three per provider). Both metrics increase monotonically.
Our first question is whether agent trajectories accumulate quality issues under iterative self-extension. They do. Figure 3 shows results across all evaluated settings. Erosion increases over problem progress in 80% of trajectories and verbosity in 89.8%. The driver is not just more code; it is concentration of decision-point load into a growing set of high-complexity functions. Mean high-CC function count rises from 4.1 to 37.0, and mean maximum CC rises from 27.1 to 68.2.
Compounding in a single function.
On circuit_eval, Opus 4.6’s main() grows 10
×
\times
in cyclomatic complexity over 8 checkpoints, from 29 to 285, expanding from 84 to 1099 lines. By
C
C_&#123;8&#125;
, nine command branches repeat the same argument-parsing scaffold shown in 3 rather than extracting shared logic.
⬇
3923 def main(): # 1,099 lines, CC = 285
3924 # global flags, --format, --seed 127 lines of
3925 # while-loop arg extraction boilerplate
3926 command = args[0]
3927 if command == ’check’: # 31 lines (CP 1)
3928 # validate, call cmd_check()
3929 elif command == ’eval’: # 141 lines
3930 # --set, --default, --allow-extra,
3931 # --radix, --mode: 5 flags x 2 forms
3932 elif command == ’stats’: # 31 lines
3933 elif command == ’lint’: # 47 lines
3934 elif command == ’dot’: # 66 lines
3935 elif command == ’cone’: # 88 lines
3936 elif command == ’truth-table’: # 141 lines
3937 elif command == ’equiv’: # 117 lines
3938 elif command == ’opt’: # 312 lines
3939 # 13 flags, same pattern repeated
3940 else: ... # 6 lines
Listing 3: Collapsed control flow of Opus 4.6’s circuit_eval main() at
C
C_&#123;8&#125;
. Nine command branches share repeated parsing logic inside a 1,099-line dispatcher with CC = 285.
Verbosity.
Structural duplication accounts for most of the growth, increasing by 66% across 72.1% of trajectories. AST-grep violation density grows a more modest 15.6%.
Early design decisions compound.
On code_search, all 7 configurations score 100% at
C
C_&#123;1&#125;
and
C
C_&#123;2&#125;
, yet their implementations already diverge: some build extensible dispatch, others hardcode the initial rule kinds. At
C
C_&#123;3&#125;
, AST-based metavariable patterns split the field into three tiers. Opus 4.6 retains 90.9%, passing 40 of 44 tests. Four configurations cluster at 81.8–88.6%. GPT 5.2 Codex and GPT 5.3 Spark collapse to 52.3%, failing all 6 core tests. By
C
C_&#123;5&#125;
, that tier’s failures grow from 21 to 40. Investment shows the same pattern. On eve_industry, Opus 4.6 spends more than double any other configuration at
C
C_&#123;2&#125;
for exact fractional arithmetic, then posts three consecutive 100% checkpoints and leads at
C
C_&#123;6&#125;
with 85.0% versus 81.2%. On dag_execution, a modular package at
C
C_&#123;1&#125;
accommodates four subsequent checkpoints without rework, finishing 12 points above the runner-up.
4.2 Calibration Against Maintained Human Repositories
Group
n
n
Violation %
Clone Ratio
Verbosity
Erosion
Niche (

<

k

★
<1\text&#123;k&#125;\bigstar
±
0.17\pm 0.13
±
0.05\pm 0.02
±
0.18\pm 0.11
±
0.39\pm 0.30
Established (

k

k

★
1\text&#123;k&#125;\text&#123;--&#125;10\text&#123;k&#125;\bigstar
±
0.10\pm 0.07
±
0.06\pm 0.03
±
0.13\pm 0.06
±
0.26\pm 0.13
Major (

>

k

★
>10\text&#123;k&#125;\bigstar
±
0.10\pm 0.04
±
0.07\pm 0.04
±
0.14\pm 0.03
±
0.31\pm 0.12
Human panel (all)
±
0.11\pm 0.07
±
0.06\pm 0.03
±
0.15\pm 0.06
±
0.31\pm 0.17
Agent checkpoints
±
0.32\pm 0.11
±
0.08\pm 0.07
±
0.33\pm 0.10
±
0.68\pm 0.20
Table 2: Verbosity and erosion comparison between 48 maintained human Python repositories (grouped by GitHub stars) and agent outputs. Values are mean
±
\pm
standard deviation. Verbosity follows Equation 4; erosion follows Equation 3. The full per-repository listing appears in Table 7.
We use a panel of 48 maintained Python repositories as a calibration reference for the scale and direction of verbosity and structural erosion. This is not a matched human-solution baseline: the repositories differ in task, age, and development process. The comparison answers a narrower question: whether the drift observed in agent trajectories resembles the evolution of maintained software. Table 2 shows the quality metrics for these repositories, grouped by GitHub star tiers to provide broad coverage of maintained Python software. For 20 of these repositories we sample up to 30 commits from the source-touching git history, producing 568 temporal checkpoints. Figure 4 shows how accumulation in agents compares to humans.
Erosion and Verbosity Have Similar Gaps
Agents concentrate
±
0.68\pm 0.20
of complexity mass in high-CC functions versus
±
0.31\pm 0.12
for the highest-starred tier. scikit-learn (0.411) and scipy (0.457) sit at the human upper end yet both remain well below agents. The verbosity gap is driven largely by violation percentage:
±
0.11\pm 0.07
human versus
±
0.32\pm 0.11
agent. Even the lowest-starred tier at
±
0.18\pm 0.11
stays 1.8
×
\times
below agents; only 1 of 48 repositories exceed the agent mean.
Figure 4: Mean verbosity and structural erosion across normalized trajectory progress for agent runs and human repositories. Shaded regions show 95% confidence intervals. Agent metrics climb monotonically; human metrics plateau.
Agent and Human Behaviors diverge over time.
Agent outputs are already worse at snapshot level: agent checkpoints average
±
0.68\pm 0.20
erosion versus
±
0.31\pm 0.12
in the human panel, and
±
0.32\pm 0.11
verbosity versus
±
0.11\pm 0.07
. But the larger separation appears over time (Figure 4). Only 67% of human repos end with higher verbosity than they started, and the median first-to-last growth is 25% versus 43% for agents. Erosion diverges further: 55% of human repos show rising erosion versus 79% of agent trajectories.33 3 Because the temporal panel spans 2005 to 2026, post-ChatGPT commits could include LLM-assisted contributions. We find no evidence of this. Pre-ChatGPT checkpoints (
n
=
n&#123;=&#125;414
) have a median verbosity of 0.134 versus 0.148 post-ChatGPT (
n
=
n&#123;=&#125;154
). Maintained software can worsen; agent trajectories worsen more often and by larger margins.
4.3 Prompt Strategy as a Quality Lever
Our final question is whether prompt-side pressure can suppress the degradation dynamic. It cannot. Prompt strategies move trajectories onto a cleaner initial baseline, but the drift reappears once agents begin extending their own prior code. Because early architectural choices propagate through the carried workspace, we test whether “anti-slop” and “plan-first” prompts, detailed in Appendix B, can improve the initial conditions from which compounding begins. Figure 5 displays the raw trajectories for both GPT 5.3 Codex and GPT 5.4.

Figure 5: Prompt strategy trajectories across two models. Each point shows the mean value at a normalized progress bin. Quality-aware prompts (Anti-Slop and Plan-First) lower the initial verbosity and erosion compared to the Baseline (just-solve), but the trajectories remain largely parallel across progress. Slopes (
m
m
) indicate the mean degradation per bin. Despite significant gains in structural quality, pass rates (column 3) do not improve consistently on either model (
p
>
p>0.05
via paired Wilcoxon signed-rank tests). Quality-aware prompting also increases per-checkpoint cost (column 4).
Prompts improve the initial quality.
anti_slop forbids verbose patterns, defensive over-engineering, and unnecessary abstractions. plan_first requires the agent to outline its approach before writing code. On both models, these prompts reduce initial erosion and verbosity. anti_slop cuts initial verbosity by 34.5% on GPT 5.4 and 33.2% on GPT 5.3 Codex.
The accumulation of issues persists regardless of prompt.
While the intercept is lower, the slope is not. As shown in Figure 5, the degradation lines for Anti-Slop and Plan-First track the baseline slope almost exactly. Per-checkpoint erosion and verbosity slopes (
m
m
) do not differ significantly between strategies on either model. Prompts set cleaner starting points, but compounding resumes at the same rate once iteration begins.
Correctness metrics barely move.
Despite large reductions in verbosity and erosion, we do not detect consistent improvements in any pass-rate subtype on either model. On GPT 5.4, anti_slop lowers verbosity in 19 of 20 problems and erosion in all 20. On GPT 5.3 Codex, verbosity falls in all 20 problems and erosion in 18. Paired Wilcoxon signed-rank tests on per-problem trajectory means find no difference in any pass-rate subtype on either model: isolated (
p
=
p=0.931
and
), functionality (
p
=
p=0.795
and
), error (
p
=
p=0.144
and
), and regression (
p
=
p=0.609
and
). Halving erosion and cutting verbosity by a third leaves every pass-rate subtype unchanged.
Cleaner code is not free.
GPT 5.4 spends 47.9% more per run under anti_slop, $450 vs. $304, and 29.2% more under plan_first at $393. On dynamic_buffer, anti_slop spends $99 vs. $35 while pass rates drop from 37.2% to 27.1%. GPT 5.3 Codex sees no cost increase but loses correctness on hard problems: 3.4pp isolated pass rate under anti_slop and 2.2pp under plan_first.
5 Related Work
Quality degradation under multi-turn coding.
LLM-generated code degrades under repeated modification. Code converges toward structural attractors (Peitek et al., 2026), quality diverges across trajectories (Chen and Jiang, 2025; Santos et al., 2025), and refinement introduces defects that correctness testing does not catch (Chen et al., 2026b; Dristi and Dwyer, 2026; Bohr, 2025). Interaction failure modes compound these effects (Zhang et al., 2026; Jin and Chen, 2026; Tae-Eun, 2026); agent-generated bloat is already a practical barrier to integration (Watanabe et al., 2026; Nakashima et al., 2026; Asdaque et al., 2026). No existing work tracks verbosity or structural erosion over time.
Code quality metrics.
Code smells are well-studied in software engineering (Fowler and Beck, 1999; Lacerda et al., 2020). Abbassi et al. (2025) extend the taxonomy to LLM code, finding redundant steps, duplication, and unnecessary conditionals most prevalent. Software aging (Parnas, 1994) and technical debt (Cunningham, 1992) cause progressive structural degradation under modification (Li et al., 2022; Le et al., 2021). Dou et al. (2026) show that LLM code is shorter in lines but has higher cyclomatic complexity, and Cotroneo et al. (2025) find lower aggregate CC but more vulnerabilities. SlopCodeBench refines both: aggregate complexity may fall while concentration worsens as branch logic accumulates in fewer functions.
Single-shot and from-scratch benchmarks.
Jimenez et al. (2024) established the dominant paradigm for repository-level evaluation, with extensions broadening language and domain coverage (Aleithan et al., 2024; Zan et al., 2025; Xiang et al., 2026; Badertdinov et al., 2026; Rashid et al., 2025). The test-passing frame has known fragility (Yu et al., 2026; Chang et al., 2026). Instruction-following benchmarks evaluate compliance across conversation turns (Wang et al., 2025a; Duan et al., 2025) but assess each response independently. A second wave targets feature-level development from existing repositories (Li et al., 2025; Zhou et al., 2026). A third wave builds entire projects from scratch. Zhao et al. (2024) generate libraries from specifications with interactive test feedback, several benchmarks construct full repositories from natural-language requirements (Lu et al., 2026; Zeng et al., 2025; Ding et al., 2025; Zhang et al., 2025; Liu et al., 2025), and Feng et al. (2026) spans from-scratch construction through refactoring. Tasks grow larger and harder across all three waves, but evaluation in each case is a single artifact assessed against a fixed specification. The agent never revisits its own prior output.
Iterative and evolutionary benchmarks.
The closest prior work attempts iterative or evolutionary evaluation but removes or limits the feedback loop through which compounding accumulates. Zhan et al. (2025) refine requirements stepwise and Miao et al. (2025) incorporate interactive human feedback, but both evaluate each step independently. Chen et al. (2026a) draws tasks from public repositories, creating contamination risk when frontier model training data likely includes both the repos and their commit histories. Wang et al. (2025b) formalize multi-turn code flow but supply gold-standard implementations for prior turns, so each turn starts from a clean state rather than the agent’s own accumulated output. Wang et al. (2025c) apply single modifications with no chaining. Zheng et al. (2024) roll repositories back to earlier commits to create evolution-aware tasks but do not chain agent output across steps, so each task is still effectively single-shot. Deng et al. (2026) preserve agent code across 98 milestones spanning seven repositories; pass rates drop from 80% in isolation to 38% under continuity, and qualitative anti-patterns parallel structural erosion. Evaluation remains entirely pass/fail with no quantified quality trajectories. Thai et al. (2025) frame long-horizon evolution, but each task is single-shot with no quality metrics. SLUMP (Yan et al., 2026) is the closest analogue: roughly 60 progressively disclosed coding requests paired against a single-shot control, measuring faithfulness loss as specifications accumulate. The target of measurement, however, is semantic faithfulness to individual design commitments, not code-quality trajectories that track how verbosity and erosion evolve across checkpoints. SlopCodeBench is the only benchmark that chains agent output across checkpoints, uses synthetic specifications to eliminate contamination risk, and measures quality trajectories at every step.
6 Conclusion
Across 11 models and 20 iterative problems, no agent solves a problem end-to-end. Verbosity rises in 90% of trajectories, erosion in 80%, and both diverge sharply from maintained human repositories over time. Prompt-side interventions shift the intercept but not the slope: degradation resumes at the same rate regardless of initial quality. Pass-rate benchmarks miss this failure mode entirely because test suites cannot see structural decay. The immediate next question is whether the degradation can be stopped, not just delayed. Prompt pressure shifts the starting point but not the rate; interventions that enforce structural discipline across checkpoints, whether at training time or through tooling, remain untested.
Acknowledgments and Disclosure of Funding
We thank Abtin Molavi, Amanda Xu, June Cho, Xavier Garcia, Samuel Guo, and Nick Roberts for feedback during the development of this project. We also thank the Terminal Bench team for their inspiration and feedback. This work was supported in part by DARPA, the NSF, and Snorkel AI.