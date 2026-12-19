# 原文存档｜SWELSP: Symbol-Indexed Navigation for Efficient Coding Agents

> 来源：arXiv 2612.29124（Tsinghua University / East China Normal University）　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.29124
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

### Abstract

Coding agents spend substantial token budgets exploring repositories
through text searches and code reads. These operations return
line-based fragments, often prompting additional queries to identify
complete definitions and follow relationships between symbols.
Existing approaches reduce this overhead through context pruning
or structured navigation, but may introduce additional dependencies,
such as auxiliary models or dedicated analysis pipelines.
Moreover, providing navigation tools alone does not ensure their
effective use within existing agent workflows.
We present SWElsp, a symbol-indexed navigation interface that
connects Language Server Protocol to agents’ established workflows.
It augments bash outputs with symbol identifiers that agents can directly use to
retrieve definitions and references.
Our evaluation shows that
SWElsp can reduce API cost by 10.1–21.3% on SWE-bench Multilingual, and 19.8–29.6% on SWE-QA
while maintaining task performance on both benchmarks by reducing intermediate searches and windowed code reads of text-based exploration.
It also achieves the lowest cost per resolved task against popular open-source tools such as Serena and AiderMap in openhands.

## 1 Introduction

Coding agents are increasingly used in software development, making their execution efficiency an important concern (Robbes et al., 2026; Murphy-Hill et al., 2026). These agents inspect repositories, modify code, and execute tests to iteratively resolve engineering tasks (Yang et al., 2024). Such interactions incur substantial token consumption, with input tokens accounting for much of the cost (Bai et al., 2026). When the interaction history retains retrieved code, it is included again in subsequent model inputs, extending its token cost beyond the initial retrieval.
Reducing this overhead while preserving task success is therefore a practical objective for coding agents (Kapoor et al., 2024).

Problem.
Traditional agent’s
repository exploration introduces unnecessary context because line-based access does not directly expose program structure. Figure 1 illustrates this problem as the agent tries to fix an issue involving accepting multiple IP addresses in the default_bind option. The agent first searches for the option, then inspects its handler and follows the address-parsing logic across files. At each step, the agent locates candidate lines but leaves the agent to determine which surrounding code to read. The resulting windows can include unrelated code snippets or truncate the target definition, requiring further searches and reads. As a result, the agent repeatedly processes code retrieved merely to establish the boundaries and context of its actual targets.

Existing approaches tried to reduce this overhead by making
code access more selective.
Model-based pruning filters retrieved content using relevance
estimates (Wang et al., 2026; Shi et al., 2025),
while structured access exposes definitions and relationships
through repository graphs (Chen et al., 2025; Ouyang et al., 2025),
language-server-backed symbol operations (Oraios, 2026), or compact repository maps (Aider-AI, 2026).
However, selective retrieval can require an auxiliary model or language-specific analysis. Even when precise navigation tools are available, agents may continue using familiar shell commands, adding tool calls without replacing existing searches and reads.

Challenges.
Reducing code exploration cost in practice requires addressing two challenges.
First, obtaining focused context introduces additional model or analysis dependencies. SWE-Pruner requires an auxiliary trained model, while the LocAgent and RepoGraph pipelines primarily target Python and require adaptation for other languages. The challenge is to decrease token cost without training an auxiliary model or developing a separate analysis pipeline for each language.
Second, more precise retrieval does not necessarily yield more efficient agent behavior. Agents autonomously select tools, so a new navigation interface may remain unused or introduce redundant queries alongside familiar shell commands (Yang et al., 2024; Xu, 2026). The challenge is to make symbol-based retrieval directly usable within existing exploration steps so that retrieval precision translates into fewer unnecessary interactions.

Figure 1: SWElsp reduces exploration tokens by replacing repeated text searches with direct symbol-indexed retrieval.

Approach.
We introduce SWElsp, a symbol-indexed navigation interface for AI agents that
reuses existing language analysis and connects precise code retrieval
to agents’ established exploration workflows.
To address the first challenge, SWElsp obtains symbol outlines,
definitions, and references through the Language Server Protocol (LSP), avoiding a separate analysis
pipeline for each language (Microsoft, 2022).
To address the second, SWElsp integrates two mechanisms:
Symbol-based output enrichment and symbol-indexed navigation.
Symbol-based output enrichment associates code locations in grep results
and traceback outputs with symbol identifiers, providing retrieval guidance.
Symbol-indexed navigation lets agents use these identifiers to
retrieve definitions and references, while file outlines expose
additional symbols for selective inspection.
Together, these mechanisms connect discovery steps to targeted code retrieval, reducing intermediate searches and windowed reads.
As shown in Figure 1, this workflow can reduce exploration tokens.

We evaluate SWElsp on SWE-bench Multilingual (Jimenez et al., 2024) and SWE-QA (Peng et al., 2026) with three backbone models, DeepSeek-V4-Flash, DeepSeek-V4-Pro, and GPT-5.5.
We compare against SWE-Pruner on both benchmarks and additionally against LocAgent on SWE-QA.
We also compare against Serena and AiderMap using Openhands on SWE-bench Multilingual.
In the Mini-SWE-Agent experiments, SWElsp reduces API cost by 10.1–21.3% while preserving or improving Pass@1 across all three models.
On SWE-QA, it reduces API cost by 19.8–29.6% across the models, with answer-quality scores above the vanilla agent.
Further analysis shows that Search/read output falls by 17–41% across these two settings, and SWElsp also achieves the lowest cost per resolved instance compared to renowned open-source symbolic tools in Openhands such as Serena and AiderMap across all three models.
Our contributions are as follows:

- •

We present SWElsp, which integrates symbol-indexed navigation into the agent’s established workflow.
Our source code is available at https://github.com/THU-WingTecher/swelsp.

- •

We demonstrate consistent cost savings across two agent
frameworks, three backbone models, and both issue-resolution
and code-QA tasks. Further comparison shows that
SWElsp still achieves a lower cost per resolved task than prominent symbol-based open-source tools with Openhands.

## 2 Background

Repository exploration.
Coding agents solve software engineering tasks through iterative
tool use and environment
feedback (Yao et al., 2023; Yang et al., 2024; Wang et al., 2025).
Repository exploration supplies task-relevant context that may
be distributed across files (Zhang et al., 2023).
To accommodate diverse tasks, agent frameworks such as OpenHands
provide general-purpose navigation interfaces, including line-based read and shell access (Wang et al., 2025).
For repository exploration, these interfaces enable agents to use
utilities such as find to locate files and grep
to search their contents.
Operating on file paths and text patterns without requiring
language-specific parsing, these utilities can be applied across diverse
programming languages and to non-code text such as configuration
files and documentation.
Commercial coding agents, including Claude Code and Cursor,
also provide shell execution alongside dedicated file-search
and reading tools (Anthropic, 2026; Anysphere, 2026).

Symbol-based retrieval.
Symbol-based retrieval organizes code access around named program
entities, such as functions and
classes (Zhang et al., 2024).
Existing approaches use program structure and dependency relations
to guide code retrieval and
navigation (Cheng et al., 2024; Ouyang et al., 2025; Chen et al., 2025).
The Language Server Protocol (LSP) provides standardized interfaces
for querying document symbols, definitions, and
references (Microsoft, 2022).
These interfaces expose symbol locations and source ranges that
tools can use to retrieve code according to definition boundaries.
We next analyze how window-based and symbol-based retrieval
differ in cumulative input token cost when reading the complete
source of the same target function.

## 3 Token Cost of Context Retrieval

Setup.
We compare text-based and symbol-based retrieval for retrieving the complete
source of a target function whose starting position is already known.
Let L>0 denote the target’s length in code tokens and p>0 the initial
context length. We model text-based retrieval as consecutive, non-overlapping
reads of a fixed window of w>0 code tokens, beginning at the target’s
start. Each read returns a full window, and retrieval stops once the
target is fully covered. Each retrieval round consists of one model
invocation followed by one tool response. To isolate the effect of
windowing, both methods share the same p and add a>0 retained non-code
tokens per round, including tool-call messages and response metadata.
We assume that all messages are retained without truncation or compression.
We measure cumulative input tokens through the model invocation that consumes the final retrieval result. Thus, k retrieval rounds require k+1 model invocations.

Text-based retrieval.
Retrieving the complete function requires k=\lceil L/w\rceil rounds.
Each round adds a+w tokens to the history. Thus, the input length
after t rounds is

| | P_{0}=p,\qquad P_{t}=P_{t-1}+a+w=p+t(a+w). | | (1) |

Summing over the k+1 model invocations gives

| | \displaystyle I_{\mathrm{text}} | \displaystyle=\sum_{t=0}^{k}P_{t}=\sum_{t=0}^{k}\bigl[p+t(a+w)\bigr]=(k+1)p+\frac{k(k+1)}{2}(a+w). | | (2) |

The first term accounts for repeated input of the initial context.
The second accounts for the growing history: messages from earlier
retrieval rounds are included in subsequent model invocations.

Symbol-indexed retrieval.
Symbol-based retrieval uses program structure to identify the target’s source
range. We consider an operation that, given correct boundary information,
extracts exactly the complete target source in one round. This assumes
that the target fits within the operation’s output limit. Its two model
invocations receive p and p+a+L input tokens, respectively, yielding

| | I_{\mathrm{sym}}=p+(p+a+L). | | (3) |

Cost comparison.
Subtracting Eq. equation 3 from
Eq. equation 2, the excess cumulative input cost of
text-based retrieval is

| | \displaystyle\Delta I | \displaystyle=I_{\mathrm{text}}-I_{\mathrm{sym}}=\underbrace{kw-L}_{\text{excess code}}+\underbrace{(k-1)(p+a)}_{\text{extra rounds}}+\underbrace{\frac{k(k-1)}{2}(a+w)}_{\text{repeated history}}. | | (4) |

The first term, kw-L, measures code returned outside the target.
Without knowing the target’s endpoint, the text-based agent reads a
fixed window; when Lw, retrieving the complete function
requires k>1 rounds. The second term accounts for the additional
repetitions of the initial context and the non-code overhead introduced
by these extra rounds. The third term captures repeated processing of
previously returned code and non-code messages as the history grows.
Thus, under the stated assumptions, text-based retrieval incurs strictly greater input cost whenever L\neq w,
with equality only when the target exactly fills one window (L=w).
By returning the complete target in one operation, symbol-based retrieval avoids excess code and the repeated processing caused by additional rounds.

## 4 Method

Figure 2: Overview of SWElsp.

The main goal of SWElsp is to integrate symbol-indexed code navigation into coding agents’ existing workflows.
As shown in Figure 2, symbol-based output
enrichment exposes symbols associated with search results and
execution failures, providing inputs for subsequent navigation.
Symbol-indexed navigation uses these symbols to retrieve
definitions and references, while file outlines provide an
additional entry point for discovering candidates.
A language-server bridge resolves the symbols and source
locations used by both components.

### 4.1 Symbol Analysis Backend

The symbol-analysis backend provides the symbol information used by output enrichment and navigation. It
obtains symbol hierarchies and source locations from language servers, then uses a bridge to organize them
into symbol names, source ranges, and enclosing relationships. These representations allow the output hooks
and navigation tools to refer to the same program entities.
During workspace initialization, SWElsp starts the language server for the workspace project and initializes its repository analysis.
The same language-server session is reused throughout agent
execution.
When source files change, the bridge synchronizes the affected
files with the language server and refreshes their symbol
information before subsequent navigation queries.
This keeps symbol ranges aligned with the updated source
without restarting the language server.

Language server responses.
SWElsp obtains symbol hierarchies, definition targets, and
reference locations from three categories of LSP queries.
Given a file f, textDocument/documentSymbol can return a hierarchy of DocumentSymbol records or a flat list of SymbolInformation records.
We describe symbol resolution using the hierarchical form below.
We represent each symbol as
s=\bigl(f,n,\kappa,\mathrm{loc}_{\mathrm{start}},\mathrm{loc}_{\mathrm{end}},\mathcal{S}\bigr)
where n is the scoped name path, \kappa its kind,
\mathcal{S} its child symbols, and
(\mathrm{loc}_{\mathrm{start}},\mathrm{loc}_{\mathrm{end}}) its complete source
extent.
The name path includes enclosing symbols, such as ClassName/method1, so that methods with the same name in different classes can be distinguished.
Together, the file path f and name path n form the symbol address used by the navigation tools.
A DocumentSymbol record also provides a selection range, typically identifying the symbol’s name. We retain this range to obtain an identifier position for subsequent LSP queries.

The other two queries take a source position as input.
Given a file–position pair
(f_{\mathrm{in}},\mathrm{loc}_{\mathrm{in}}),
textDocument/definition returns the corresponding definition locations.
These locations identify navigation targets but need not delimit their complete source bodies, requiring post-processing.
Given the same form of input,
textDocument/references returns the locations that the language server resolves as references to the same program entity.
The bridge uses these locations to recover the surrounding symbol context.
When a query finds no target, it returns no locations.

Bridge.
The bridge interprets these raw responses through two
operations: (1) hierarchy traversal and (2) location-to-symbol mapping.
Together, these operations connect the location-centered
responses produced for IDE navigation to the symbol-level context
consumed by the agent.

Hierarchy traversal.
Given the root symbols returned for a file f, the bridge
recursively traverses each child
s^{\prime}\in\mathcal{S}(s) and retains the resulting parent–child
relationships.
Traversal continues until
\mathcal{S}(s)=\varnothing.
The resulting tree preserves symbol names, kinds, source extents,
and nesting relationships, and can therefore be presented as a
file outline without including implementation bodies.

Location-to-symbol mapping.
Given a source location \ell in file f, the bridge obtains
the array of symbols under f through
textDocument/documentSymbol.
It selects a top-level symbol s whose source extent
[\mathrm{loc}_{\mathrm{start}}(s),\mathrm{loc}_{\mathrm{end}}(s)\bigr)
contains \ell.
The bridge then recursively descends into a child
s^{\prime}\in\mathcal{S}(s)
whose source ranges contain \ell
It returns the enclosing symbol reached
by this.

### 4.2 Symbol-based Output Enrichment

Symbol-based output enrichment turns locations reported in shell
output into entry points for symbol-indexed navigation.
Implemented as post-execution hooks in the agent harness, it
augments text-search results and tracebacks with symbol information
before they are returned to the agent.
This exposes symbol-based navigation targets where the agent would
otherwise perform additional searches.

Hook design.
After each Bash action, the harness evaluates the activation
conditions of the available enrichment hooks.
The search-result hook is activated when the command invokes a
supported text-search utility, such as grep or
rg.
The traceback hook is activated when the command output matches
a supported traceback format.
Both hooks proceed only when the output is nonempty and contains
at least one parseable file-and-line location
(f,\mathrm{loc}) pointing to a supported source file.

Search result hook.
The search-result hook turns text matches into entry points for
symbol-indexed navigation.
Before a search result is returned to the agent, the hook
extracts the file and line number from each matched line,
resolves its smallest enclosing symbol s, and appends the
name n(s) to the original location.
For example, it transforms
src/foo.py:42 into
src/foo.py:42::method1.
The enriched result preserves the original result while
exposing the symbol address (f,n(s)), which can be passed
directly to the symbol-indexed navigation tools.

Traceback hook.
The traceback hook shortens the transition from an execution
failure to its relevant source context.
It parses file-and-line locations from the traceback and applies
the same location-to-symbol mapping used by the search-result
hook.
Each resolved frame is annotated with the name of its smallest
enclosing symbol.
In addition to annotation, the hook retrieves the complete
definitions of symbols containing a reported failure location, including
the failing test and the method containing the reported failure
location.
The resulting output combines frame locations with symbol addresses and available source context, allowing the agent to inspect the failure and continue navigation from those addresses.
These additions let the agent inspect the immediate failure
context and reuse the exposed symbol names for subsequent
navigation without translating traceback lines into separate
search and source-reading actions.

### 4.3 Symbol-indexed Navigation

Symbol-indexed navigation exposes the backend’s interpreted
structures through three agent-invoked tools.
These tools map source files and symbol names to file outlines,
complete definitions, and reference locations.
Because the tools and output hooks use the same file paths f
and symbol names n, a symbol exposed by one component can be
used directly as input to another.

File outline.
get_code_overview maps a source file f to its symbol
tree.
Using the hierarchy traversal, it returns symbol names, source extents,
and nesting relationships without returning implementation bodies.
The outline lets the agent discover candidate symbols and select
one by name before retrieving its definition or references,
avoiding an initial read of the entire file.

Definition.
read_def retrieves source definitions for a symbol name path n.
Given n and an optional file constraint f, the bridge resolves matching symbols and their source ranges.
For each matching symbol s, the runtime reads the source range
[\mathrm{loc}_{\mathrm{start}}(s),\mathrm{loc}_{\mathrm{end}}(s))
from its local source file and returns the definition with its location.
The name path may come from a file outline, an enriched shell result, or another navigation result.
Combining symbol lookup and source reading in one tool call avoids repeated adjustment of line-based reading windows.
For a single resolved target whose body fits the output budget, this operation corresponds to the one-call retrieval of L code tokens assumed in Eq. equation 3.

Reference.
find_refs maps a symbol name n to its semantic
reference locations.
Given n and an optional file constraint f, the tool resolves
the target symbol and uses a position on its identifier token to
query textDocument/references.
Unlike text search, these results represent occurrences resolved
by the language server as references to the same program entity.
The bridge applies this location-to-symbol mapping to each reference location and groups the results by file and enclosing symbol.
Each result retains the original usage location together with the
name of the code entity containing that usage.
These names provide targets for subsequent definition retrieval,
allowing the agent to inspect callers without
independently searching for the code surrounding every reference.

The navigation tools do not impose a fixed exploration sequence.
The agent determines which symbol to investigate and whether to
inspect its definition, references, or surrounding file structure.
Appendix B presents representative agent
trajectories showing how file outlines, enriched shell outputs,
definition retrieval, and reference lookup compose during
repository exploration.

## 5 Experiments

Our experiments show that SWElsp reduces task cost and
the context returned during code exploration.
We examine these benefits through task performance,
estimated API cost, and search/read tool output.
We further compare SWElsp with widely used open-source
symbol-based tools to assess whether its efficiency gains
extend beyond research baselines.
Finally, we investigate the relative contributions of
its individual components to the overall efficiency gains.
We study three questions:
(RQ1) Does SWElsp reduce task cost while preserving task performance?
(RQ2) Does SWElsp reduce the context returned by search/read tools during code exploration?
(RQ3) Does SWElsp offer efficiency gains over widely used open-source symbol-based tools such as Serena and AiderMap?
(RQ4) What are the relative contributions of the two hooks and navigation tools to SWElsp’s efficiency gains?
Additional analyses of cases studies and runtime overhead are provided in Appendices B and C.

Benchmarks.
We evaluate SWElsp on two repository-level tasks: SWE-bench Multilingual (Jimenez et al., 2024) for
issue fixing and SWE-QA (Peng et al., 2026) for code question answering.
For SWE-bench Multilingual, we use all 300 instances.
Following the benchmark selection of
SWE-Pruner (Wang et al., 2026), we use 144 questions
from three Python repositories: Streamlink, Reflex, and
Conan. For evaluation of SWE-QA, we strictly follow the benchmark’s official instructions.

Agents and research baselines.
We compare SWElsp with the vanilla agents and SWE-Pruner, which conduct code pruning with a lightweight model,
using Mini-SWE-Agent (Yang et al., 2024) on SWE-bench Multilingual and OpenHands (Wang et al., 2025) on SWE-QA.
On SWE-QA, we also compare with LocAgent (Chen et al., 2025), which uses code graph for localization.

Comparison with open-source tools.
To assess whether SWElsp offers efficiency benefits beyond
existing structured code access, we compare it with Serena (Oraios, 2026)
and Aider’s repository-map component (AiderMap) (Aider-AI, 2026).
This comparison uses OpenHands on the same 300 SWE-bench Multilingual instances, with vanilla OpenHands included as a baseline. We follow the official installation instructions for Serena
and AiderMap and retain their default tool configurations,
without task- or model-specific tuning.

Models and prompting.
We evaluate three backbone models,
DeepSeek-V4-Flash (version 0731), DeepSeek-V4-Pro (version 0813), and GPT-5.5,
referred to as V4-Flash, V4-Pro, and GPT-5.5 in tables and figures.
For issue-resolution tasks, we add an instruction prohibiting agents from retrieving existing upstream solutions through GitHub or external APIs, addressing one route to benchmark leakage (Skalse et al., 2022; Adams et al., 2026).
Appendix E presents the instance template and this restriction.
We retain the default settings for temperature, reasoning effort, and all other parameters.

Evaluation metrics.
For SWE-bench, we report Pass@1, the percentage of instances
resolved in one attempt.
For SWE-QA, we retain the benchmark’s default LLM judge,
DeepSeek-V3 (0324), which evaluates answers against references
on correctness, completeness, clarity, relevance, and reasoning
(1–10 each). We report the mean across criteria and judged answers.
All methods use the same evaluation configuration.
Efficiency metrics include interaction rounds, total and
cache-miss tokens, estimated API cost ($), and cost per
resolved instance ($).
Table annotations report relative percentage changes for
efficiency metrics, percentage-point differences for Pass@1,
and absolute differences for judge scores, using vanilla as
the reference unless otherwise specified.
Arrows indicate change direction; green and red denote
improvement and degradation.
Arrows(\downarrow\uparrow ) indicate change direction compared to vanilla agent.

### 5.1 Comparison of Cost Saving (RQ1)

Across two tasks, two agent harnesses, and three backbone models,
SWElsp consistently lowers API cost by 10.1–29.6% without degrading
task performance.

Table 1:
Efficiency comparison on SWE-bench Multilingual.

| Agent | Rounds | Pass@1 | Tokens | Cache-miss | Cost ($) | Cost/Resolved ($) |

| Mini-SWE-Agent ( V4-Flash ) | 78.7 | 70.7 | 10.609 M | 0.158 M | 0.093 | 0.131 |

| + SWE-Pruner | 75.4 | 74.0 \uparrow 3.3 | 9.088 M \downarrow 14.3% | 0.153 M \downarrow 2.8% | 0.080 \downarrow 13.3% | 0.109 \downarrow 17.2% |

| + SWElsp | 59.3 | 71.0 \uparrow 0.3 | 8.329 M \downarrow 21.5% | 0.128 M \downarrow 18.7% | 0.073 \downarrow 21.3% | 0.103 \downarrow 21.6% |

| Mini-SWE-Agent ( V4-Pro ) | 45.9 | 73.3 | 3.272 M | 0.101 M | 0.152 | 0.207 |

| + SWE-Pruner | 43.0 | 70.0 \downarrow 3.3 | 2.531 M \downarrow 22.7% | 0.087 M \downarrow 14.2% | 0.125 \downarrow 17.4% | 0.179 \downarrow 13.5% |

| + SWElsp | 45.1 | 75.0 \uparrow 1.7 | 2.676 M \downarrow 18.2% | 0.083 M \downarrow 17.9% | 0.123 \downarrow 18.7% | 0.164 \downarrow 20.6% |

| Mini-SWE-Agent ( GPT-5.5 ) | 18.9 | 71.7 | 0.417 M | 0.029 M | 0.525 | 0.733 |

| + SWE-Pruner | 20.9 | 71.7 - 0.0 | 0.394 M \downarrow 5.4% | 0.026 M \downarrow 11.0% | 0.521 \downarrow 0.9% | 0.727 \downarrow 0.9% |

| + SWElsp | 19.8 | 72.7 \uparrow 1.0 | 0.393 M \downarrow 5.7% | 0.027 M \downarrow 8.3% | 0.472 \downarrow 10.1% | 0.650 \downarrow 11.4% |

As shown in Table 1, SWElsp reduces API cost by
10.1–21.3% while preserving Pass@1 on all three models,
and achieves the lowest cost per resolved instance in every setting.
By resolving search hits directly to targeted definitions and references,
SWElsp cuts the code agents retrieve and carry forward, reducing tokens
by 5.7–21.5% (and rounds from 78.7 to 59.3 with V4-Flash).
Its savings are also more stable than SWE-Pruner’s, which drop to 0.9%
on GPT-5.5. Although SWE-Pruner attains higher Pass@1 with V4-Flash,
SWElsp remains cheaper per resolved instance.

Table 2: Efficiency comparison on SWE-QA.

| Agent | Rounds | Judge | Tokens | Cache-miss | Cost ($) |

| Openhands ( V4-Flash ) | 25.1 | 8.93 | 0.349 M | 0.017 M | 0.0035 |

| + SWE-Pruner | 23.5 | 8.72 \downarrow 0.2 | 0.406 M \uparrow 16.4% | 0.022 M \uparrow 28.5% | 0.0041 \uparrow 18.2% |

| + LocAgent | 22.7 | 8.99 \uparrow 0.1 | 0.813 M \uparrow 133.2% | 0.044 M \uparrow 157.4% | 0.0081 \uparrow 132.3% |

| + SWElsp | 17.5 | 9.17 \uparrow 0.2 | 0.235 M \downarrow 32.5% | 0.014 M \downarrow 16.0% | 0.0024 \downarrow 29.6% |

| Openhands ( V4-Pro ) | 15.9 | 8.76 | 0.251 M | 0.018 M | 0.017 |

| + SWE-Pruner | 18.4 | 9.27 \uparrow 0.5 | 0.334 M \uparrow 32.9% | 0.024 M \uparrow 29.1% | 0.022 \uparrow 29.2% |

| + LocAgent | 14.8 | 9.38 \uparrow 0.6 | 0.420 M \uparrow 67.1% | 0.033 M \uparrow 82.4% | 0.029 \uparrow 68.7% |

| + SWElsp | 12.4 | 9.37 \uparrow 0.6 | 0.167 M \downarrow 33.4% | 0.015 M \downarrow 17.5% | 0.014 \downarrow 20.2% |

| Openhands ( GPT-5.5 ) | 8.3 | 9.04 | 0.145 M | 0.024 M | 0.220 |

| + SWE-Pruner | 11.9 | 9.30 \uparrow 0.3 | 0.192 M \uparrow 31.8% | 0.023 M \downarrow 4.4% | 0.251 \uparrow 13.7% |

| + LocAgent | 10.4 | 9.26 \uparrow 0.2 | 0.229 M \uparrow 57.5% | 0.034 M \uparrow 43.6% | 0.299 \uparrow 35.6% |

| + SWElsp | 10.2 | 9.23 \uparrow 0.2 | 0.144 M \downarrow 0.8% | 0.017 M \downarrow 28.9% | 0.177 \downarrow 19.8% |

On SWE-QA (Table 2), SWElsp is the only configuration
that lowers cost, reducing it by 19.8–29.6% while improving judge
scores over vanilla. In contrast, SWE-Pruner and LocAgent increase cost by
up to 29.2% and 132.3%, respectively.
The case of GPT-5.5 illustrates that token savings need not require fewer
interaction rounds. SWElsp takes an average of 1.9 rounds more,
yet reduces total tokens by 0.8% and cache-miss tokens by 28.9%, resulting in 19.8% API cost savings.
This pattern is consistent with more selective code retrieval
reducing the context carried through the interaction history,
offsetting the overhead of additional rounds.
The savings exceed those in issue resolution for every model, likely
because QA centers on retrieving code rather than
editing and testing, making search and read a larger share of the workflow.
For complete five crietrion scores, refer Table 5.

### 5.2 Comparison of Code Exploration Cost (RQ2)

Beyond end-to-end cost, we examine where the savings originate.
SWElsp reduces the context returned during code exploration, and
this reduction grows with repository size.

(a) SWE-Multilingual

(b) SWE-QA

Figure 3:
Output token breakdown of search/read tools.
Gray segments represent outputs from shell-based search/read commands, while blue segments represent outputs
from SWElsp. It includes output added by the enrichment hooks,
including source code injected by the traceback hook.

Search/read tool output.
Figure 3 breaks down search/read tool
output in agent trajectories. SWElsp takes over much of shell-based
retrieval, cutting shell output by 33–51% on SWE-bench and
78–80% on SWE-QA; after counting SWElsp’s own output, the net
reduction remains 17–40% and 30–41%, respectively.
This matches Eq. equation 4: returning only
the target symbol avoids code outside it, and because less code
enters the history, every later turn also reprocesses fewer tokens.
Figure 13 includes LocAgent in the
SWE-QA comparison.

Savings grow with repository size.
Figure 4 shows that search/read savings
tend to increase with repository size.
In larger repositories, a text-based code search matches more near-miss
candidates, so conventional agents need more retrieval rounds, whose
cost grows as described at equation 2.
Meanwhile, symbol-based navigation resolves a definition or its references
in a single call regardless of repository size, so its advantage widens
as the search space grows.
This trend is descriptive, since repository size also varies with
language and task difficulty.

Figure 4: Savings vs. repository size.

Figure 5: Comparison with widely used tools, showing (a) overall result and (b) search/read output.
V, S,
Se, and A denote vanilla,
SWElsp, Serena, and AiderMap.

### 5.3 Comparison with Widely Used Symbol-based Tools (RQ3)

We next ask whether SWElsp retains its advantage over widely used
open-source symbol-based tools for agents.
Serena (Oraios, 2026) exposes LSP-based code operations, and
Aider (Aider-AI, 2026) builds repository maps from code structure,
with about 29.6k and 49.1k GitHub stars, respectively.
We integrate Serena and Aider’s repository-map component (AiderMap)
into OpenHands and evaluate them on SWE-bench Multilingual.
We use OpenHands instead of Mini-SWE-Agent because integrating these tools
into Mini-SWE-Agent would require modifying its source code.

As shown in Figure 5(a), SWElsp
achieves the lowest token usage, API cost, and cost per resolved
instance for every model, reducing cost per resolved instance by
12.6–25.5% relative to vanilla while keeping Pass@1 changes range from –1.3 to +4.7 percentage points relative to vanilla.
Serena and AiderMap instead increase tokens and API
cost in all three settings, although they attain higher Pass@1
with V4-Flash.
Figure 5(b) explains this gap.
Serena and AiderMap add symbol-level context on top of shell search
and reads rather than replacing them, so their total search/read
output matches or exceeds vanilla. SWElsp instead replaces much of
the shell output while keeping its own output small, cutting combined
search/read output by 20–27%. Its search-result annotations expose
symbol addresses that let agents fetch targeted definitions and
references directly, skipping later text searches and windowed reads.
The advantage thus comes not from providing program structure alone,
but from letting symbol retrieval substitute for text exploration
instead of adding to it.

## 6 Ablation Study (RQ4)

We examine the contributions of two output-enrichment mechanisms
on SWE-bench Multilingual with Mini-SWE-Agent.
We select V4-Flash and GPT-5.5 because their vanilla token usage
differs by about 25\times (10.61 M vs. 0.417 M tokens per instance).
We compare four configurations:

- •

Vanilla: Mini-SWE-Agent with shell-based code navigation.

- •

Nav-only: SWElsp navigation tools without output enrichment.

- •

Nav+Grep: Nav-only with symbol addresses annotated in grep outputs.

- •

Full SWElsp: Nav+Grep with automatic function-body attachment after failures.

Table 3: Component-level ablation on SWE-bench Multilingual with Mini-SWE-Agent.

| Model | Configuration | Pass@1 \uparrow | Tokens/task \downarrow | Cost/resolved \downarrow |

| V4-Flash | Vanilla | 70.7% | 10.610M | $0.131 |

| Nav-only | 65.7% | 12.464M | $0.166 |

| Nav+Grep | 67.7% | 10.005M | $0.135 |

| Full SWElsp | 71.0% | 8.329M | $0.103 |

| GPT-5.5 | Vanilla | 71.7% | 0.417M | $0.733 |

| Nav-only | 67.0% | 0.393M | $0.710 |

| Nav+Grep | 68.3% | 0.360M | $0.677 |

| Full SWElsp | 72.7% | 0.393M | $0.650 |

Results.
As shown in Table 3, output enrichment
improves task performance and reduces cost per resolved task
across both models.

Navigation tools alone do not guarantee better performance.
Compared with Vanilla, Nav-only reduces Pass@1 by
5.0 and 4.7 percentage points for V4-Flash and GPT-5.5,
respectively.
It also increases token usage by 17.5% for V4-Flash,
while reducing it by 5.5% for GPT-5.5.
These results suggest that symbolic navigation tools alone
do not ensure effective code exploration.

Both grep annotations and adding function bodies improve agent’s efficiency.
Adding grep annotations reduces token usage by
19.7% and 8.4% for V4-Flash and GPT-5.5, respectively,
while improving Pass@1 by 2.0 and 1.3 percentage points
over Nav-only.
By exposing symbol addresses in grep outputs,
the agent can use symbolic navigation within its
existing search workflow, reducing retrieval overhead.
Automatically attaching function bodies after failures
further improves Pass@1 by 3.3 and 4.4 percentage points.
For V4-Flash, token usage also decreases by 16.8%.
For GPT-5.5, token usage increases from 0.360M to 0.393M,
but cost per resolved task decreases from $0.677 to $0.650.
Our trajectory analysis suggests that the additional context
supports further code exploration, partly offsetting
the token savings from more targeted retrieval.

Overall, Full SWElsp achieves the highest Pass@1
and lowest cost per resolved task for both models,
reducing cost per resolved task by 38.0% and 8.4%
relative to Nav-only, respectively.
These results show that grep annotations improve retrieval
efficiency, while automatic failure-context delivery
provides additional gains in task resolution.

## 7 Related Work

Prior work lowers the cost of repository exploration by trimming
retrieved text, locating code through program structure, or exposing
structure through additional agent tools.

Reducing exploration context.
SWE agents gather context through iterative search and reading (Yang et al., 2024; Wang et al., 2025; Xia et al., 2025), and retrieved text is re-sent with every later model call (Bai et al., 2026; Salim et al., 2026).
Prior work reduces this cost after retrieval by pruning or compressing tool output (Wang et al., 2026; Shi et al., 2025) or by masking, summarizing, or learning to manage the interaction history (Lindenbauer et al., 2025; Liu et al., 2026; Gao et al., 2026).
These methods select from text already fetched, so the extra rounds needed to reach it remain.
SWElsp instead changes what is fetched, returning definitions and references at symbol boundaries.

Structured retrieval and localization.
Another line of work uses program structure to find code precisely, including cross-file retrieval for completion (Zhang et al., 2023; Ding et al., 2024; Wu et al., 2024; Liu et al., 2024) and localization over code graphs, or dense indexes for issue resolution (Zhang et al., 2024; Ouyang et al., 2025; Chen et al., 2025; Liu et al., 2025; Jiang et al., 2025; Yu et al., 2025).
These approaches build and maintain their own representation behind a separate query interface, often for a single language.
Language servers have also been used as a static-analysis backend, but mainly to guide specific purposes of task completion such as unit test generation (Agrawal et al., 2023; Go et al., 2026; Go et al., 2025).
Serena and Aider’s repository map expose program structure through additional tools (Oraios, 2026; Aider-AI, 2026), yet agents may keep relying on lexical search when such tools are available (Xu, 2026), and both tools increase cost in our evaluation (Section 5.3).
SWElsp reuses these language server, but with symbol-based output enrichment making symbol-indexed retrieval the default exploration step rather than an optional tool.

## 8 Conclusion

We presented SWElsp, a symbol-indexed navigation interface that reuses existing language servers.
It connects code locations in search results and tracebacks to symbols that agents can use to retrieve definitions and references, reducing the need for intermediate searches and window adjustments.
Under a fixed-window retrieval model, our analysis identifies input-token overhead from excess code, additional retrieval rounds, and repeated processing of retained history.
On SWE-bench Multilingual, SWElsp reduces estimated API cost by 10.1–21.3% while preserving or improving Pass@1 across all three models.
On SWE-QA, it reduces cost by 19.8–29.6% with answer-quality scores above vanilla.
Compared with the widely adopted Serena and AiderMap, which increase cost, SWElsp achieves the lowest cost per resolved instance.
These results suggest that efficient agents need symbol-based retrieval to replace text exploration rather than add to it.

### AI use statement

In this work, we used generative AI tools to polish the manuscript and assist
with developing and checking the theoretical derivations, and drafting sections of the paper.
We did not use generative AI tools to generate synthetic datasets, for research ideation, or to find related work.
The authors reviewed all AI-assisted content, including the
theoretical derivations and manuscript text, and take full
responsibility for the final paper, including any text, claims,
and artifacts produced with the assistance of generative AI.

### Reproducibility statement

We provide the complete source code for the implementations
described in this paper, instructions and procedures for reproducing
the experiments, and the raw data underlying all reported
experimental results.
Further, we explicitly explain every detail of the experiment, such as the environment,
specific templates in Appendix E.
Together, these materials support independent reproduction
and verification of our results.
We also report the API cost calculation protocol for the LLM version that we have used.
It can contribute to more reproducible and reliable results in our paper.
