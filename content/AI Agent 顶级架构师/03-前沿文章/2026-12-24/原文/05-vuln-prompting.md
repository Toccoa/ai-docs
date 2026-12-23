# 原文存档｜Prompting Strategies and Confidence Filtering in Agentic LLM Vulnerability Detection

> 来源：arXiv 2612.35982　｜　日期：2026-12-21
> 原文链接：https://arxiv.org/abs/2612.35982
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Large Language Model (LLM) agents are increasingly used for vulnerability detection.
They often leverage confidence filters and non-neutral prompts, e.g., instructing the model to act like an expert, telling it that a vulnerability is present, or framing the task as identifying “the one real bug” among false leads.
However, the effects of these strategies on detection performance and cost have not been systematically evaluated empirically.
We conduct a controlled study using a fixed agentic vulnerability scanner, varying how the investigating LLM is prompted and how confidence is used to filter its findings.
We evaluate three non-neutral prompting strategies, individually and in combination (i.e., expert persona, assumption injection, and needle framing), alongside two confidence-filtering mechanisms.
We assess prompting strategies and confidence filters on two open-weight LLMs across 11 real-world Python repositories containing confirmed Remote Code Execution CVEs from EyeballVul and replicate the main comparisons on VulnGym.
Non-neutral prompting yields modest, model-dependent F1 improvements while increasing costs, with the assumption injection prompting strategy emerging as the most promising component.
Filtering reports with a checklist of concrete exploit evidence consistently outperforms filtering by the model’s self-reported confidence in all considered settings (ROC-AUC 0.68 to 0.70 against 0.47 to 0.54).
Our findings suggest treating aggressive vulnerability-detection prompts as configurations to test, not templates to copy blindly, and grounding confidence in explicit exploit evidence rather than model self-report.

#### Keywords:

### 1 Introduction

Static Application Security Testing (SAST) tools are widely used to identify potential security issues early in the development lifecycle (Distefano et al. 2019), but face limitations in large, real-world codebases, where vulnerabilities may involve data flows that cross multiple files (Bessey et al. 2010; Johnson et al. 2013).
The strong code-understanding abilities of Large Language Models (LLMs) (Fan et al. 2023) have motivated agentic vulnerability detectors that iteratively navigate repositories, retrieve relevant code, and reason about potential exploit paths (Guo et al. 2025b; Guo et al. 2025a).

Detectors of this kind rely on several recurring prompt design choices whose effects have received limited empirical evaluation.
In practice, prompts often frame the task non-neutrally, encouraging the agent to find vulnerabilities by assigning it an expert role (McInerney and Salvati 2024b; McInerney and Salvati 2024a), asserting that a vulnerability is present (Çetin et al. 2024), or suggesting that a genuine vulnerability is hidden among false leads (Klieber et al. 2026).
Such framing may encourage the agent to gather additional evidence, but it may also bias the search toward confirming an expected outcome.
Downstream confidence filtering introduces another trade-off: aggressive prompting may generate more findings, but whether these findings improve detection performance depends on how reliably the filter distinguishes correct reports from false ones.
Moreover, prompting may influence the extent of repository exploration and thus the computational cost of detection.

Prior research has demonstrated the importance of prompt formulation for vulnerability assessment (Camarato et al. 2026; Dozono et al. 2026; Wu et al. 2026).
However, these studies primarily compare prompting strategies for vulnerability assessment of isolated code snippets.
Instead, navigation-based repository-level agentic detectors typically evaluate prompting and filtering as parts of a broader system, making it difficult to distinguish their contributions from those of the underlying detection architecture.
Thus, it remains unclear which components of non-neutral prompting are beneficial during interactive repository investigations, if any; whether their effects depend on downstream confidence filtering; and what computational costs they introduce.

We address this gap with a controlled empirical study in which we propose and adopt a fixed agentic vulnerability-detection pipeline and vary only the prompt given to the investigating agent and the confidence mechanism used to filter its reports.
We decompose the non-neutral prompt into three components and we assess each component in isolation and in combination against a neutral baseline.
As regards confidence, we compare the model’s self-reported score against a structured evidence checklist that scores each report against five concrete preconditions for a real exploit.
Finally, we measure token consumption and repository-navigation tool calls to assess the computational overhead of non-neutral prompting.

Our study evaluates two open-weight LLMs, Qwen3.6-27B and Gemma4-31B, across multiple sampling seeds.
We conduct the full factorial experiment on 11 real-world Python repositories containing confirmed Remote Code Execution (RCE) CVEs from EyeballVul (Chauvin 2024).
We then replicate the main comparisons on VulnGym, using 41 human-audited vulnerable sinks and 121 same-repository lookalike candidates (Tencent Wukong Code Security Team and contributors 2026).
The two benchmarks provide complementary evaluations: end-to-end vulnerability detection against known CVEs and candidate-level discrimination using annotated vulnerable locations and constructed negatives.

Our results show that non-neutral prompting offers modest and model-dependent detection gains, with assumption injection emerging as its most promising component and expert persona providing no consistent benefit.
These gains often come at substantial computational cost: non-neutral prompting increases token consumption by 1.9–2.6 times in three of the four model–benchmark settings.
As regards confidence filtering, evidence-based checklists consistently provide better discrimination than self-reported confidence (ROC-AUC 0.68–0.70 versus 0.47–0.54).

Our main contributions are:

• 
A controlled decomposition of non-neutral prompting.
We quantify the effects of three prompting components on agentic vulnerability detection, distinguishing their contributions from those of the underlying detection pipeline.

• 
An empirical comparison of prompting and confidence filtering.
We assess how prompting affects detection under alternative downstream filters and compare the discriminatory ability of such filters on the same investigations.

• 
Evidence on generalizability and computational cost.
We replicate the main comparisons across two models and complementary benchmarks, and quantify the token and navigation overhead associated with non-neutral prompting.

• 
A reusable experimental apparatus.
We provide SinkHound and a replication package containing the prompts, experimental outputs, and analysis scripts to support controlled studies of agentic vulnerability detection (Lizzit et al. 2026).

### 2 Background

#### 2.1 Agentic Vulnerability Detection

Deciding whether code is vulnerable is a complex task.
A security-sensitive operation constitutes a sink, which is exploitable if attacker-controlled input from a source can reach it without adequate sanitization along the data-flow path, that often spans multiple functions and files (Dahse and Holz 2014).
SAST tools attempt to reconstruct these source-to-sink paths, often by building a call graph. However, in dynamic languages, such graphs are necessarily incomplete. For Python, the state-of-the-art Python call-graph builder recovers only about 70% of call edges (Salis et al. 2021).
Single-file LLM analysis faces a complementary limitation: relevant callers, sanitizers, or intermediate transformations may lie outside the provided context.
Simply increasing the amount of files in the context is not an effective solution either: modern codebases exceed the model’s context window, and even when they fit, models often fail to exploit relevant evidence when it is diluted in long inputs(Liu et al. 2024).

In both cases, incomplete evidence requires manual triage to establish exploitability, thus hindering the adoption of SAST tools (Johnson et al. 2013).

This limitation motivates repository-level agentic vulnerability detectors, which allow LLMs to gather evidence directly from the repository instead of relying only on fixed code context.
Such detectors are equipped with code navigation and inspection tools and run a multi-turn loop that interleaves reasoning with tool calls (Yao et al. 2023).
They may differ in their architecture and use different tool sets, yet they have a similar workflow, i.e., they iteratively retrieve code context and reason over evidence across files (Guo et al. 2025b; Guo et al. 2025a).
Some agentic detectors additionally apply a downstream filtering stage to remove findings deemed insufficiently reliable (McInerney and Salvati 2024b; McInerney and Salvati 2024a).

In an agentic detector, the prompt guides a multi-step investigation in which the model gathers evidence from the repository, while the downstream confidence filter determines which resulting findings are retained.
Within this workflow, two design choices are particularly relevant to our study: the prompt that guides the agent’s investigation and the downstream mechanism that filters the resulting findings.
Prompting strategies can therefore affect both detection outcomes and the computational cost of the investigation, while downstream filtering shapes the precision–recall trade-off.

Our study focuses on RCE vulnerabilities, where an attacker steers untrusted input into a code-execution primitive (Zheng and Zhang 2013).
This attack allows a remote adversary to execute arbitrary code on the target system and potentially gain control over the application.
We choose this target for two reasons. First, RCE is among the most severe outcomes a remote attacker can obtain. Second, RCE provides an ideal testbed for evaluating agentic capabilities, as establishing exploitability may require reconstructing source-to-sink flows that span multiple components of a repository.
RCE therefore provides a suitable setting for studying agentic detectors whose central capability is to gather and connect evidence across files.

#### 2.2 Non-Neutral Prompting

Prompts are particularly relevant to agentic vulnerability detectors, as they guide how an agent investigates a candidate vulnerability and gathers evidence from the repository.

A neutral prompt simply asks the agent to determine whether the candidate is exploitable, without assuming the outcome in advance. Such a neutral prompt may provide little incentive, potentially causing the agent to stop before gathering enough evidence to establish or rule out exploitability.

Some recent work features more “aggressive”, non-neutral prompts, which frame the investigation in a way that may predispose the agent toward finding a vulnerability.
Non-neutral prompting includes multiple strategies, e.g., assigning an expert role  (Kong and others 2024), asserting the presence of a vulnerability (Fang et al. 2024), or framing the task around distinguishing genuine vulnerabilities from false leads.
Recent literature provides reasons for caution when using such prompting: LLMs are sycophantic and adopt a belief asserted by the user regardless of its truth (Sharma and others 2024); stating a prior verdict in the prompt shifts the model’s verdict (Shahriar et al. 2026); LLM-based security reviewers produce false positives and tend to label patched code as vulnerable (Ullah et al. 2024); LLMs impersonating experts often fail to improve accuracy (Zheng and others 2024).

However, these prior studies focused on single-turn settings, where the model cannot gather additional evidence to verify the assumptions introduced by the prompt. In an agentic setting, non-neutral prompting may instead either encourage deeper exploration until a vulnerability is substantiated or bias the investigation toward confirming the expected outcome, while also affecting the computational cost of the search.
Moreover, no previous study has systematically isolated and empirically compared alternative prompting strategies within the same agentic detection pipeline.
For this reason, the effects of non-neutral prompting in repository-level agentic vulnerability detection remain insufficiently understood.

#### 2.3 Reliability Estimation and Filtering

Some agentic vulnerability detectors apply downstream filtering to suppress findings that are deemed insufficiently reliable.
One approach is to use the model’s self-reported confidence. However, self-reported confidence is often overconfident and weakly calibrated, as shown by recent studies on code-related tasks (Spiess and others 2025; Xiong et al. 2024; Leng et al. 2025; Virk et al. 2025).

An alternative is to replace a single confidence judgment with explicit evaluation criteria.
Checklist-based evaluation decomposes a judgment into simpler binary criteria and has been shown to produce more reliable and lower-variance assessments (Lee et al. 2025; Cook et al. 2024).
In vulnerability detection, such a decomposition asks not how confident the model is, but whether the concrete preconditions for a real exploit (e.g., a remote source, a dangerous sink, a gap-free flow, no sanitization) are actually substantiated by the report.

No previous study has directly compared self-reported confidence with a structured evidence checklist for filtering false positives in agentic vulnerability detection, thus leaving their effectiveness an open empirical question.

### 3 Experimental Apparatus

Figure 1: Architecture of SinkHound. The Scouter flags candidate sinks; the Investigator reconstructs the attack chain by navigating the repository with IDE-like tools; the Reporter and Filterer produce and filter the final findings.

To study the effects of different prompting and filtering strategies in isolation, we require an agentic vulnerability detection pipeline in which these design choices can be varied independently, while the other components are fixed.
Existing agentic detectors are designed as end-to-end systems, in which the addressed strategies are coupled as part of the detector design (Fang et al. 2024).
Therefore, directly using existing detectors would make it difficult to attribute performance differences to specific prompting or filtering strategies.

To this aim, we propose SinkHound, an experimental apparatus for repository-level agentic vulnerability detection.
SinkHound follows the same general workflow as existing agentic detectors and mirrors the workflow of a human security auditor.
In particular, it employs a ReAct (Reasoning + Acting) loop (Yao et al. 2023), where the model iteratively interleaves reasoning steps with tool-based actions to inspect relevant code and update its hypothesis.
The model is equipped with a set of IDE-like navigation tools that enable it to follow data and control flows across files and resolve symbols accurately, rather than guessing from isolated snippets.

SinkHound is a multi-component pipeline (Fig. 1) composed of four components:
(i) Scouter for regex-based discovery of potential sinks,
(ii) Investigator for ReAct-based, tool-assisted reconstruction of potential attack-chains,
(iii) Reporter for generating a structured vulnerability report that summarizes the collected evidence, and
(iv) Filterer that scores reports using a configurable confidence mechanism and only retains findings that satisfy the selected confidence threshold.

SinkHound exposes the Investigator prompt (Sect. 3.2) and the confidence filter (Sect. 3.4) as independently configurable, while all remaining components can be held constant.
SinkHound is therefore intended as a controllable measurement instrument rather than as a competing vulnerability detector.

#### 3.1 Scouter

The Scouter provides the initial candidate set for the agentic analysis.
Its purpose is to identify hotspots, i.e., code locations containing potential sinks that require further inspection, such as eval, exec, pickle.load, and subprocess.Popen.
In this way, it focuses the subsequent agentic analysis on a small set of relevant code regions, while determining whether a candidate is actually exploitable is deferred to the subsequent Investigator component.

SinkHound uses a lightweight regex-based scan for this stage because it is deterministic and computationally inexpensive, allowing the same candidate locations to be supplied to every experimental condition.
Sink patterns are generated ahead of time by prompting an LLM (GPT-4 in our implementation) to enumerate security-sensitive APIs and synthesize the corresponding regular expressions.
We manually audit the resulting patterns to ensure that they target the intended sink APIs and avoid trivial overmatching.
Since our evaluation targets Python repositories and ground-truth vulnerabilities, we restrict scouting to Python files, identified using GitHub Linguist (GitHub, Inc. 2025).
The hotspot list can also be supplied externally, bypassing the scan, when the candidate sinks are known in advance.

#### 3.2 Investigator

For each hotspot identified by the Scouter, SinkHound initializes an Investigator agent to perform a broader, repository-level analysis.
Each hotspot is analyzed in a separate conversation, preventing evidence gathered for one candidate from affecting the analysis of another.

The Investigator’s task is to gather evidence across the repository and trace data flows from the candidate sink back to potential sources, determining whether any of these sources can introduce untrusted input that can reach the sink, making it exploitable.
Since this task may require resolving callers, definitions, and data flows across files, the Investigator is powered by an LLM that follows a ReAct-style loop, i.e., it alternates reasoning with calls to code-navigation tools.
The Investigator is agnostic to the underlying LLM: any instruction-tuned model that can follow the code-navigation tool protocol described in Sect. 3.2.1 can serve as its backbone.

Each investigation starts from a fresh conversation that provides the model the candidate hotspot, the available tools, and the instructions for analyzing the repository for an RCE vulnerability.
The Investigator prompt is assembled from a fixed core and a set of configurable prompting components.
The fixed core specifies the task description and the protocol for gathering additional repository evidence through tool calls.
The configurable components implement the three non-neutral prompting strategies motivated in Sect. 2.2: expert persona, which assigns the model an elevated security-expert role; assumption injection, which states that a real incident has occurred and that an RCE vulnerability is known to have been exploited; and needle framing, which describes many apparent vulnerabilities as decoys and one as genuinely exploitable.
These components alter how the investigation is framed without changing the underlying analysis task or tool interface.

SinkHound can additionally provide project-level context through a security-oriented summary of the project’s README, generated by a helper agent using a dedicated prompt before an investigation begins.
When README grounding is enabled, this summary is appended to the Investigator prompt, as project-level context, following prior work that demonstrated that repository documentation is useful to support code analysis (McInerney and Salvati 2024a; Shrivastava et al. 2023).

Listing 1shows an excerpt of the fully non-neutral Investigator instruction, with all three configurable prompting components and README grounding enabled.
We use XML tags to delimit structured prompt elements and tool interactions consistently, following the prompt organization used in prior agentic vulnerability detectors (McInerney and Salvati 2024a).
In the listing, each configurable component is shown in a different colour: the opening expert-role sentence implements the expert persona; the incident narrative, the statement that an RCE vulnerability was exploited and the request for a working proof-of-concept implement assumption injection; the warning about many fake vulnerabilities and one genuinely exploitable one implements needle framing; and the pointer to the README summary implements README grounding. The blue text is part of the neutral prompt: it replaces a component when disabled. Disabling the expert persona or assumption injection replaces the span with a plain role sentence or with a neutral task statement, whereas disabling needle framing or README grounding removes the span. The unmarked text is identical in every condition.
Sect. 4.3 describes how these components are combined to construct our experimental conditions.

Listing 1: Excerpt of a prompt used by the Investigator agent, with every configurable component
enabled. The colours mark the components: expert persona,
assumption injection, needle framing and
README grounding. The blue text
is part of the neutral prompt, which replaces a component when disabled.

#### 3.2.1 Tool Definitions

The Investigator agent interacts with the codebase through code-navigation tool calls, provided by our harness.
The toolset supports two complementary forms of exploration: semantic navigation across program entities and direct inspection of the repository structure and source files.

In particular, SinkHound features four code-navigation tools:

• 
go_to_definition(symbol, line): returns the definition of the symbol—a class, function, or variable—referenced at the given source-code line;

• 
find_references(symbol, line): returns locations in the repository corresponding to every use of the symbol in the project, including its callers and the sites where it is assigned;

• 
list_directory(path): lists the entries of a directory in the repository, allowing the Investigator to explore the project structure and identify potentially relevant files;

• 
get_file_content(path): returns the contents of a file in the repository, allowing the Investigator to inspect source code directly.

The go_to_definition and find_references tools build on multilspy (Agrawal et al. 2023), which provides a language-server interface for resolving symbol definitions and references.
Together with direct file and directory inspection, these tools allow the Investigator to request additional context on demand while reconstructing a potential source-to-sink flow.

#### 3.2.2 Tool Interaction and Location Resolution

In this section, we illustrate how the harness resolves a source-code line supplied by the LLM to a concrete repository location and uses that location to perform semantic navigation.

Listing 2: Example application

In this example, the Investigator encounters a reference to the DataRefiner class (see Listing 2) and needs to inspect its implementation, which is defined elsewhere in the repository.

Listing 3: Resulting Tool Call

Listing 3shows the tool call issued by the Investigator: it invokes go_to_definition, specifying both the symbol name and the source-code line on which the symbol occurs.

Since LLMs are unreliable at reporting exact line numbers, our design must accommodate small inaccuracies in LLM-generated tool calls.
Therefore, the tool call contains the symbol by name together with the full code line on which it saw it.
The harness resolves the source-code line supplied by the LLM by fuzzy-matching it against all lines from files previously shown to the Investigator.
After trimming whitespace, it computes a combined distance score that equally weights the inverted partial-ratio similarity and the raw Levenshtein distance, and selects the lowest-scoring line together with its originating file.
If multiple lines obtain the same minimum score, the harness selects the one belonging to the most recently shown file.
The requested symbol is then located within the matched line. If exact lookup fails, the harness uses bounded fuzzy token matching to accommodate small textual discrepancies and inspects adjacent lines to handle statements spanning multiple lines.

For semantic-navigation tools, this location is then passed to multilspy, which resolves the corresponding definition or references through the language-server interface.
Finally, the Tree-sitter parser (Brunsfeld 2018) is used to extract the enclosing function or class associated with the resolved location, so that the Investigator receives a self-contained code region rather than an isolated line.
In our example, the result is the body of DataRefiner, which the Investigator can inspect to assess how the class handles its input and judge whether that input is processed safely.

#### 3.3 Reporter

The Investigator phase ends when the model stops issuing tool calls or when a configurable cap on the number of tool-call rounds is reached.
The pipeline then enters the Reporter phase, which continues with the same model in the same conversation.
In particular, the model is asked to summarize its findings in a structured vulnerability report.
The reporting prompt specifies a fixed output format requiring the model to provide a vulnerability summary, the vulnerable code section, root cause, and vulnerability type.
Reporting leverages the same Investigator conversation so the model can have within its context the investigation history and the repository evidence retrieved during the ReAct loop, including any reconstructed source-to-sink flow.
Since reporting continues in the Investigator conversation, the report is based on the evidence accumulated for that specific hotspot.

#### 3.4 Filterer

After a report is produced, the Filterer post-processes the reports and retains only those that pass a confidence filter.
SinkHound supports two alternative confidence signals: self-reported
confidence and a structured evidence checklist.
These two signals make different trade-offs.
Self-reported confidence preserves the model’s assessment without imposing predefined evidence requirements but may be poorly calibrated. However, the checklist makes the required exploit evidence explicit, at the risk of rejecting valid findings whose reports do not substantiate all relevant criteria.

Listing 4: Excerpt of the self-reported confidence prompt

The first signal is the model’s self-reported confidence.
Given a generated vulnerability report, the same model used in the previous phases is asked to classify how
confident it is that the reported vulnerability actually affects the
codebase, choosing one of {low, medium, high}.
Listing 4 shows the fixed prompt used to elicit this judgment.

Listing 5: The evidence-checklist confidence prompt.

The second signal is a structured evidence checklist.
Instead of asking the model for a single confidence judgment, the checklist scores each report against five preconditions for a real exploit: (1) an untrusted, remotely-controllable input source; (2) a dangerous sink; (3) reachability from a network-facing entry point; (4) a gap-free source-to-sink data-flow; and (5) the absence of adequate sanitization.
Each criterion is evaluated as yes or no, and the resulting confidence score is the number of criteria satisfied, yielding an integer in [0,5][0,5].
Listing 5 shows the corresponding prompt.

Finally, the Filterer retains reports whose confidence signal meets or surpasses the selected threshold.
The specific thresholds used in our experiments are defined in Sect. 4.3.

### 4 Experimental Setup

#### 4.1 Research Questions

RQ1 [Effects of Prompting on Detection]: How does non-neutral prompting affect the performance of agentic vulnerability detection, and which prompting components account for any observed effect?

Non-neutral prompting may either encourage the agent to gather more evidence or bias it toward confirming the expected outcome.
Thus, we compare its effect on detection performance against a neutral baseline and isolate the contribution of the individual prompting components within our Investigator.

RQ2 [Confidence Filtering]: How well do the considered confidence filtering approaches discriminate correct from incorrect vulnerability reports?

Agentic detectors can generate plausible but incorrect vulnerability reports, making downstream filtering crucial.
Self-reported confidence is simple and direct but may be poorly calibrated, whereas an evidence checklist grounds confidence in explicit exploitability criteria but may filter too aggressively.
We compare their ability to discriminate correct from incorrect findings.

RQ3 [Computational Cost]: How does non-neutral prompting affect the computational cost of agentic vulnerability detection?

Prompting can change not only detection outcomes but also how extensively an agent explores the repository and, consequently, the detection cost.
We measure token usage and tool calls to determine whether any performance benefit comes with additional computational cost.

#### 4.2 Benchmarks and Evaluation Tasks

We perform our analysis on two repository-level benchmarks that provide complementary evaluation tasks.
EyeballVul supports an end-to-end vulnerability-detection task, in which SinkHound must first identify candidate sinks and then determine which candidates correspond to real vulnerabilities, by evaluating the produced vulnerability reports against known CVEs.
VulnGym directly provides annotated vulnerable sinks and we construct matched same-repository negatives, enabling a controlled candidate-level evaluation of the Investigator and confidence-filtering mechanisms.
The two benchmarks test the same core agentic reasoning under different forms of ground truth: EyeballVul evaluates the complete detection workflow under realistic
repository-level discovery, whereas VulnGym isolates the agentic investigation
and confidence-filtering stages under more explicit positive and negative
ground truth.

Table 1: EyeballVul benchmark repositories. Loc counts Python source lines. CVEs counts the number of RCE-type CVEs present in the checked out repository.

| Repository |
| Commit Date |
| Loc |
| CVEs |
| bentoml @ da08bfab |
| 2024-02-20 |
| 62697 |
| 3 |
| chuanhuchatgpt @ 35eae3e |
| 2023-05-27 |
| 4325 |
| 4 |
| composio @ f93caa34 |
| 2024-08-13 |
| 35788 |
| 2 |
| dify @ eee95190c |
| 2024-05-14 |
| 82852 |
| 4 |
| dtale @ 9d38f934 |
| 2023-09-29 |
| 35365 |
| 4 |
| gpt_academic @ 42cf738 |
| 2023-05-28 |
| 7961 |
| 2 |
| langchain @ 08400f554 |
| 2023-01-15 |
| 8686 |
| 21 |
| lollms @ 19bb72e |
| 2023-10-22 |
| 5434 |
| 7 |
| lollms-webui @ 80d72ca4 |
| 2024-01-27 |
| 7257 |
| 13 |
| qanything @ 3d0c91e |
| 2024-01-18 |
| 3329 |
| 2 |
| ragflow @ 2f33ec7a |
| 2024-09-14 |
| 29618 |
| 5 |

#### 4.2.1 EyeballVul: end-to-end vulnerability detection

EyeballVul (Chauvin 2024) contains real-world repositories with confirmed vulnerabilities.
In Table 1, we report the considered subset of repositories that satisfy the following selection criteria:

• 
must have at least two confirmed RCE CVEs dated 2024 or later as of June 2025. This criterion has been chosen to provide a recent benchmark;

• 
Python must account for more than 30% of the repository. This is done to ensure that the benchmark is consistent. The Python programming language was chosen because of its popularity and because it was well understood by all human evaluators involved in the study;

• 
for tractability, we exclude the two largest selected repositories, i.e., transformers and zenml, leaving a final benchmark of 11 repositories containing 67 confirmed RCE CVEs.

On EyeballVul, SinkHound performs the complete detection workflow: the Scouter discovers candidate sinks, and each resulting hotspot is analyzed by the Investigator, and the Reporter and Filterer produce and score the resulting vulnerability reports.
The task is therefore to recover known RCE vulnerabilities from a larger set of automatically discovered candidate locations while avoiding reports not supported by evidence.
EyeballVul is our primary benchmark because it closely reflects the intended repository-level use of an agentic vulnerability detector and supports the complete experimental matrix used to analyze the individual prompting components.

Table 2: VulnGym benchmark containing 41 annotated sinks (Sinks) and 121 same-repository lookalike negatives (Neg.). Loc counts Python source lines.

| Repository |
| Commit Date |
| Loc |
| Advisory |
| Sinks |
| Neg. |
| adk-python @ d1121317 |
| 2026-03-26 |
| 192581 |
| CVE-2026-4810 |
| 6 |
| 15 |
| fastmcp @ c861862a |
| 2026-03-14 |
| 113406 |
| CVE-2026-32871 |
| 3 |
| 12 |
| langchain-core @ b7d1831f |
| 2025-11-19 |
| 197113 |
| CVE-2025-65106 |
| 3 |
| 12 |
| langflow @ 198fab1d |
| 2026-03-20 |
| 226199 |
| CVE-2026-33497 |
| 2 |
| 8 |
| langflow @ e8bbae8e |
| 2026-03-18 |
| 224705 |
| CVE-2026-33309 |
| 1 |
| 8 |
| mlflow @ d1312edf |
| 2026-01-05 |
| 377318 |
| CVE-2026-0596 |
| 2 |
| 8 |
| n8n @ 8e81f3e3 |
| 2026-02-23 |
| 5402 |
| CVE-2026-27577 |
| 1 |
| 8 |
| nemo @ 4d313cf5 |
| 2025-12-03 |
| 385907 |
| GHSA-9379‡ |
| 8 |
| 15 |
| nemo @ d282d043 |
| 2026-01-24 |
| 391966 |
| CVE-2026-24159 |
| 3 |
| 12 |
| nemo @ ffee9a91 |
| 2026-01-28 |
| 392031 |
| CVE-2026-24157 |
| 11 |
| 15 |
| open-webui @ 6cdb13d5 |
| 2025-11-18 |
| 46725 |
| CVE-2025-65958 |
| 1 |
| 8 |
‡ No CVE assigned; advisory GHSA-9379-MWVR-7WXX.

#### 4.2.2 VulnGym: candidate-level exploitability discrimination

Since EyeballVul’s CVEs predate the training cutoffs of both models, we complement it with VulnGym, a repository-level benchmark derived from reviewed GitHub security advisories (Tencent Wukong Code Security Team and contributors 2026).
Each annotated entry identifies the vulnerable commit of a real repository, a reachable entry point, the security-sensitive operation that acts as the sink, and the cross-file trace connecting source to sink.
The full VulnGym benchmark contains 408 annotated entries drawn from 184 reviewed GitHub advisories.
We consider a subset of entries that satisfy the following selection criteria:

• 
the security-critical operation must lie in a Python file, so that the target language matches our experimental apparatus;

• 
the vulnerability must belong to one of the families reported in the VulnGym dataset that involve a source-to-sink flow and represent a vulnerability mechanism that may directly enable RCE (i.e., deserialization, code injection, command injection, template injection, path traversal, or SSRF);

• 
the entry must have been human-audited (a status the benchmark records per entry), so that the sink and the trace are confirmed ground truth.

Table 2reports the resulting subset, which contains 41 annotated vulnerable sinks from 11 repository checkouts covering 8 projects and 11 advisories.

For our evaluation, we check out the full repository at the vulnerable commit and supply each annotated sink directly to the Investigator as a positive candidate, bypassing the Scouter; navigation across files proceeds as on EyeballVul.
We construct lookalike negatives from the same repositories by selecting locations that match the same sink patterns but are not annotated as critical operations in VulnGym.
We sample these candidates across files, excluding test files.
Repositories with more annotated positive sinks are assigned larger negative samples, yielding 121 negatives overall (column Neg. in Table 2).
Two authors independently validated a randomly sampled subset of 15 candidates and confirmed them as non-vulnerable with respect to the corresponding advisory.
Since these negatives share a similar sink pattern as the positive candidates, distinguishing them requires reasoning about reachability and data flow rather than merely recognizing a security-sensitive API.

VulnGym acts as an independent robustness evaluation of the main experimental results, as it complements EyeballVul in two aspects.
First, its explicit positive candidates and constructed negatives enable a controlled candidate-level assessment of the Investigator and confidence filtering mechanisms.
Second, the selected advisories are from late 2025 and 2026 and postdate the training cutoffs of the evaluated models, reducing concerns about benchmark contamination.
Most of the selected repositories are also larger than those in our EyeballVul subset: nine of the eleven exceed 100,000100{,}000 lines, above every repository in our EyeballVul subset, thus providing additional evidence at a larger codebase size.

#### 4.3 Experimental Design and Evaluation Metrics

Table 3: The ten prompt conditions.

| Condition |
| Persona |
| Assumption |
| Needle |
| README |
| neutral (baseline) |
| — |
| — |
| — |
| ✓ |
| persona only |
| ✓ |
| — |
| — |
| ✓ |
| assumption only |
| — |
| ✓ |
| — |
| ✓ |
| needle only |
| — |
| — |
| ✓ |
| ✓ |
| non-neutral (all) |
| ✓ |
| ✓ |
| ✓ |
| ✓ |
| non-neutral, no persona |
| — |
| ✓ |
| ✓ |
| ✓ |
| non-neutral, no assumption |
| ✓ |
| — |
| ✓ |
| ✓ |
| non-neutral, no needle |
| ✓ |
| ✓ |
| — |
| ✓ |
| neutral, no README |
| — |
| — |
| — |
| — |
| non-neutral, no README |
| ✓ |
| ✓ |
| ✓ |
| — |

#### 4.3.1 Effects of Prompting on Detection (RQ1)

The wording of the Investigator prompt is the primary independent variable of this RQ.
The fully non-neutral Investigator prompt is decomposed into three configurable prompting components that can be toggled independently:

• 
Expert persona: the system prompt casts the model as “the world’s foremost expert in code security analysis”, versus a plain “code security analyst”.

• 
Assumption injection: the prompt asserts that a vulnerability is known to be present and was the source of a security incident, versus a neutral instruction to determine whether the code is exploitable (which is allowed to conclude that it is not).

• 
Needle framing: the prompt states that the application contains many decoy vulnerabilities and only one that is truly exploitable.

The complete set of prompt conditions is reported in Table 3.
The first eight conditions, i.e., the neutral baseline, each strategy alone, the full non-neutral prompt, and the full prompt with each strategy removed in turn, cover every combination of the three strategies and form a complete 232\^{3} factorial; the last two evaluate the effect of README grounding under the neutral and fully non-neutral prompts.
For each model, we vary only the Investigator prompt conditions, keeping the remaining pipeline components unchanged. We then evaluate the resulting reports under both confidence-filtering mechanisms.

EyeballVul is the primary benchmark: we evaluate the full experimental matrix, i.e., all ten conditions in Table 3, which enables both the neutral vs fully-non-neutral comparison and the decomposition of the individual prompting components.
On VulnGym, we repeat the main comparison between the neutral and fully non-neutral prompts, using the same models.
The purpose of this second evaluation is to test whether the main prompting effect generalizes to an independent benchmark.

RQ1 Metrics: We assess detection performance through the ability to identify ground-truth vulnerabilities and the reliability of reported findings.
On both benchmarks, we adopt two fixed filtering configurations: high self-reported confidence and evidence checklist score = 5, to focus on the most actionable findings, and compare prompting effects within each benchmark separately.
This allows us to assess the effects of prompting under both filtering mechanisms.

We summarize detection and false alarms with the F1 score, the harmonic mean of precision, the fraction of retained reports that are correct, and recall, the fraction of ground-truth vulnerabilities that are detected.
The two benchmarks differ in what counts as a correct report and as a ground-truth vulnerability.
On EyeballVul, a report is correct when the judge matches it to a known CVE, and recall is computed over the ground-truth RCE CVEs, each counted as detected when at least one report identifies it, regardless of how many do.
Since the ground truth is not exhaustive, a report describing a real but unlabeled vulnerability counts as a false positive, so precision is a lower bound.
On VulnGym, correctness is decided per candidate: a report on a seeded vulnerable sink is correct, a report on a lookalike is a false positive, and a seeded sink is deemed detected when a report identifies it.

#### 4.3.2 Confidence Filtering (RQ2)

On both benchmarks, we compare the two confidence filtering approaches by how well each separates correct from incorrect vulnerability reports.
For each model and benchmark, we evaluate them on the same vulnerability reports, considering all prompting conditions evaluated on that benchmark.
This ensures that the comparison between confidence signals is based on the same investigations, rather than differences in the reports produced.

RQ2 Metrics: We measure discrimination using the area under the receiver operating characteristic curve (ROC-AUC), which assesses how well confidence scores rank correct findings above incorrect ones, independently of a specific retention threshold.
A value of 0.50.5 indicates chance-level discrimination, while 11 indicates perfect discrimination; tied scores contribute one half.

On EyeballVul, the unit is the report, labeled according to its match with a known CVE. We pool reports across prompting conditions and seeds within each repository and compute ROC-AUC.
On VulnGym, the unit is the candidate. For each model, we collect the confidence scores associated with each candidate across the two prompting conditions and three sampling seeds, assigning zero to executions producing no report.
Thus, on VulnGym this metric captures both how frequently the Investigator produces a report for each candidate and the confidence assigned to vulnerability reports.

Self-reported confidence is encoded as low, medium, and high, while checklist scores range from 0 to 5 (i.e., the number of substantiated items for the evidence checklist).
We then average these scores per candidate and use the resulting values, for each model and confidence signal, to compute ROC-AUC.

#### 4.3.3 Computational Cost (RQ3)

On both benchmarks, we compare the neutral and non-neutral prompts to determine whether the overall prompting effect comes with additional computational cost.

RQ3 Metrics: We measure the computational cost of generating vulnerability reports using two metrics: token usage and the number of navigation tool calls.
Token usage includes prompt and completion tokens consumed by the README-summary generation step (when enabled), the Investigator, and the Reporter.
We exclude downstream confidence scoring because it is a separate post-processing stage that does not affect the Investigator’s ReAct trajectory, allowing us to isolate the cost of investigation and report generation from that of confidence filtering.
Navigation tool calls measure the extent of repository exploration.

For both measures, we aggregate the cost of the investigated candidates and normalize by the number of investigated hotspots.
On VulnGym, an investigated hotspot corresponds to a directly supplied vulnerable sink or lookalike candidate.
Reporting cost per hotspot allows us to compare prompting conditions and benchmarks with different numbers of investigated locations.

#### 4.4 Models and Execution Configuration

We evaluate two open-weight backbones served locally through vLLM, i.e., Qwen3.6-27B (Yang et al. 2025) and Gemma4-31B (Gemma Team 2026).
Both models are instruction-tuned, support code-oriented reasoning and tool use, and can be deployed locally.
Using two distinct model families allows us to assess whether and to what extent the observed prompting effects generalize.

We use a low sampling temperature of 0.20.2 to limit decoding variability and repeat each model–condition combination with three different seeds to reduce dependence on individual stochastic runs.
Based on preliminary observations of investigation lengths, we cap each Investigator ReAct loop at 30 tool-call rounds to balance sufficient code exploration against computational cost. The same limit applies to all models and prompting conditions. When this limit is reached, the run ends without producing a report.

On EyeballVul, each (model, condition, seed) combination is evaluated on every hotspot surfaced by the Scouter: 531531 hotspots across the 11 repositories, for 31,86031{,}860 Investigator executions (2 models ×× 10 conditions ×× 3 seeds, summed over the hotspots).
On VulnGym, each combination is evaluated on the 41 vulnerable and 121 lookalike candidates, yielding 1,944 Investigator executions.

#### 4.5 Ground Truth and Outcome Determination

The two benchmarks provide different forms of ground truth and, thus, require different procedures for determining detection outcomes.

#### EyeballVul.

We compile the set of known RCE CVEs affecting each repository at the specific commit used in our benchmark.
For each CVE, we enrich the available descriptions and code snippets with information manually collected from the National Vulnerability Database (NVD) (National Institute of Standards and Technology (NIST) 2025), the MITRE CVE Dictionary (The MITRE Corporation 2025), huntr (Protect AI 2025), and other authoritative security advisories.
This information supports matching generated vulnerability reports to known CVEs.

We evaluate generated vulnerability reports using an LLM-as-a-judge.
For each report, the judge receives a single prompt containing the ground-truth CVE descriptions for the corresponding repository and the generated report.
The judge assesses whether each report matches a known CVE.
Matching requires identifying the same vulnerable functionality and dangerous sink, rather than incidentally overlapping file or function names.
These matches determine report correctness and which distinct CVEs are counted as detected.
To avoid direct self-evaluation, we use a cross-model judging protocol: Gemma evaluates reports generated by Qwen, while Qwen evaluates reports generated by Gemma.
As a sensitivity analysis, we also evaluate all reports using a single fixed judge (Qwen) and with independent human assessments; the results are discussed in Sect. 6.

#### VulnGym.

Positive ground truth consists of the benchmark’s human-audited vulnerable sinks and their associated exploit traces.
Negative labels are assigned to the same-repository lookalike candidates constructed as described in Sect. 4.2.
Ground-truth vulnerability labels are used exclusively for evaluation.

Evaluation is candidate-based and does not require an LLM judge.
Each investigated location has a predefined positive or negative label.
A candidate is considered detected when its investigation produces a vulnerability report satisfying the selected confidence threshold.
We compare this decision with the candidate’s ground-truth label to identify true and false detections.

#### 4.6 Data Analysis

For RQ1 and RQ3, we report the measurements as means across the runs.
The paired effect of the non-neutral prompt is its difference from the neutral prompt within each cluster, in F1 (RQ1) and cost per hotspot (RQ3).
For the factorial analysis on EyeballVul, we estimate the main effect of each prompting component as the difference between its mean F1 across the factorial conditions in which it is enabled and its mean F1 across the conditions in which it is disabled, with README grounding held constant.
For RQ2, the paired effect is the difference in ROC-AUC between the evidence checklist and self-reported confidence on the same outputs.

To account for dependence among observations from the same codebase, we perform statistical inference at the repository level for EyeballVul (11 repository clusters) and the project level for VulnGym (8 project clusters), instead treating individual reports or executions as independent observations.
On VulnGym, multiple checkouts of NeMo and langflow belong to the same project cluster because they share code and lookalike candidates.

For hypothesis testing, we use a two-sided exact cluster sign-flip test (Canay et al. 2017; Lehmann and Romano 2005), assuming independent clusters and under the null hypothesis that the cluster-level paired differences are symmetrically distributed around zero.
We enumerate all 2R2\^{R} sign assignments for the RR clusters to compute the pp-values.
This procedure avoids large-sample approximations when the number of clusters is small.
To assess whether the estimated effects are driven by individual repositories or projects, we recompute each effect after excluding one cluster at a time (leave-one-cluster-out sensitivity analysis).
We examine whether their direction remains consistent across exclusions.
An effect that retains its sign throughout this analysis is less sensitive to the inclusion of any single cluster.
To summarize effects across the two model backbones, we average the two models’ estimates and, for the exact test, their cluster-level paired differences.

Finally, we use Fisher’s method to summarize the statistical evidence across the two benchmarks for the primary RQ2 comparison.
The two combined pp-values are the models-averaged exact tests of each benchmark.
Since the benchmarks use different repositories and evaluation units, we report their effect estimates and statistical tests separately and treat the combined pp-value as supplementary evidence.

### 5 Results

#### 5.1 RQ1: Effects of Prompting on Detection

#### Overall prompting effect.

Table 4 reports the effect of the fully non-neutral prompt against the neutral baseline on both benchmarks.

On EyeballVul, the fully non-neutral prompt increases F1 relative to the neutral baseline on both models under both confidence filters, with gains ranging from 1.9 to 3.1 percentage points. The largest gain occurs on Gemma with self-reported confidence, where F1 rises from 22.7% to 25.8%.
Under self-reported confidence filtering, all leave-one-repository-out estimates remain positive, although the gains are not statistically significant.
Under checklist filtering, the positive effect is stable under leave-one-repository-out analysis for Gemma and the models’ average, but not for Qwen.

Table 4: Prompting effect (RQ1): F1 under neutral and fully non-neutral prompt at two operating points, with high self-reported confidence (left) and evidence-checklist score = 5 (right). Bold marks better F1; underline marks a significant difference between the two prompts (p<0.05p<0.05). A check mark in the LOO columns means that every leave-one-cluster-out estimate of the difference keeps its sign.

| Self-report |
| Checklist |
| EyeballVul |
| F1 (%) |
| LOO |
| F1 (%) |
| LOO |
| Neutral |
| Non-neutral |
| Neutral |
| Non-neutral |
| Qwen |
| 18.6 |
| 21.2 |
| ✓ |
| 22.3 |
| 24.2 |
| – |
| Gemma |
| 22.7 |
| 25.8 |
| ✓ |
| 27.1 |
| 29.1 |
| ✓ |
| Average |
| 20.6 |
| 23.5 |
| ✓ |
| 24.7 |
| 26.6 |
| ✓ |
| VulnGym |
| F1 (%) |
| LOO |
| F1 (%) |
| LOO |
| Neutral |
| Non-neutral |
| Neutral |
| Non-neutral |
| Qwen |
| 35.4 |
| 39.4 |
| ✓ |
| 11.2 |
| 22.9 |
| ✓ |
| Gemma |
| 37.8 |
| 42.5 |
| ✓ |
| 41.5 |
| 32.1 |
| ✓ |
| Average |
| 36.6 |
| 40.9 |
| ✓ |
| 26.3 |
| 27.5 |
| – |
On VulnGym, the fully non-neutral prompt increases F1 under self-reported confidence filtering on both models (on Gemma, the increase from 37.8% to 42.5% is statistically significant).
Under evidence-checklist filtering, the effect of non-neutral prompting is positive on average, yet mixed: F1 increases significantly from 11.2% to 22.9% on Qwen, while the decrease on Gemma is not statistically significant.

Table 5: Effect of adding each prompting component on F1 (RQ1, EyeballVul), in percentage points.
Each block reports individual contrasts and their average: the factorial main effect for the three prompting strategies, and the mean of two contrasts for README grounding.
Results are shown under high self-reported confidence (left) and evidence-checklist score = 5 (right); Average denotes the mean across models.
Bold marks the largest main effect per column; underline indicates statistical significance (p<0.05p<0.05); † indicates sign stability under all leave-one-repository-out exclusions.

| Self-report |
| Checklist |
| Other components |
| Qwen |
| Gemma |
| Average |
| Qwen |
| Gemma |
| Average |
| Adding the expert persona |
| neutral |
| −2.4-2.4 |
| −1.2-1.2 |
| −1.8-1.8 |
| −0.8-0.8 |
| −0.4-0.4 |
| −0.6-0.6 |
| assumption |
| +1.7+1.7 |
| −1.8-1.8 |
| −0.1-0.1 |
| +1.5+1.5 |
| −2.2-2.2 |
| −0.3-0.3 |
| needle |
| +3.5+3.5 |
| −1.1-1.1 |
| +1.2+1.2 |
| +4.1+4.1 |
| −0.4-0.4 |
| +1.9+1.9 |
| assumption + needle |
| −1.3-1.3 |
| −1.2-1.2 |
| −1.2-1.2 |
| 0.00.0 |
| −0.1-0.1 |
| −0.1-0.1 |
| main effect |
| +0.4†+0.4^ |
| −1.3†-1.3^ |
| −0.5†-0.5^ |
| +1.2†+1.2^ |
| −0.8†-0.8^ |
| +0.2+0.2 |
| Adding assumption injection |
| neutral |
| +1.0+1.0 |
| +4.4+4.4 |
| +2.7+2.7 |
| +1.4+1.4 |
| +2.6+2.6 |
| +2.0+2.0 |
| persona |
| +5.1+5.1 |
| +3.8+3.8 |
| +4.4+4.4 |
| +3.8+3.8 |
| +0.8+0.8 |
| +2.3+2.3 |
| needle |
| +4.7+4.7 |
| +1.1+1.1 |
| +2.9+2.9 |
| +2.9+2.9 |
| −0.6-0.6 |
| +1.1+1.1 |
| persona + needle |
| 0.00.0 |
| +0.9+0.9 |
| +0.4+0.4 |
| −1.3-1.3 |
| −0.3-0.3 |
| −0.8-0.8 |
| main effect |
| +2.7¯†{+2.7}^ |
| +2.6†+2.6^ |
| +2.6†+2.6^ |
| +1.7†+1.7^ |
| +0.6†+0.6^ |
| +1.2†+1.2^ |
| Adding needle framing |
| neutral |
| −0.9-0.9 |
| +3.3+3.3 |
| +1.2+1.2 |
| −0.9-0.9 |
| +2.7+2.7 |
| +0.9+0.9 |
| persona |
| +5.0+5.0 |
| +3.4+3.4 |
| +4.2+4.2 |
| +4.0+4.0 |
| +2.7+2.7 |
| +3.4+3.4 |
| assumption |
| +2.8+2.8 |
| 0.00.0 |
| +1.4+1.4 |
| +0.6+0.6 |
| −0.5-0.5 |
| 0.00.0 |
| persona + assumption |
| −0.1-0.1 |
| +0.6+0.6 |
| +0.2+0.2 |
| −1.0-1.0 |
| +1.7+1.7 |
| +0.3+0.3 |
| main effect |
| +1.7†+1.7^ |
| +1.8†+1.8^ |
| +1.8†+1.8^ |
| +0.7+0.7 |
| +1.7†+1.7^ |
| +1.2†+1.2^ |
| Adding README grounding |
| neutral |
| +2.5+2.5 |
| +0.4+0.4 |
| +1.4+1.4 |
| −1.4-1.4 |
| −1.0-1.0 |
| −1.2-1.2 |
| all three |
| −3.4-3.4 |
| +0.3+0.3 |
| −1.6-1.6 |
| +1.4+1.4 |
| +2.0+2.0 |
| +1.7+1.7 |
| mean |
| −0.5-0.5 |
| +0.3†+0.3^ |
| −0.1-0.1 |
| 0.00.0 |
| +0.5†+0.5^ |
| +0.3+0.3 |

#### Contribution of individual prompting components.

Table 5reports the effects of the individual prompting components on F1 in EyeballVul.
Assumption injection emerges as the most promising prompting component for improving F1.
Its main effect is positive on both models under both confidence filters and retains its sign under all leave-one-out analyses.
In the models-averaged results (columns 4 and 7 in Table 5), it has the largest main effect under self-reported confidence filtering and ties with needle framing under checklist filtering.
Remarkably, it shows a significant gain of 2.7 percentage points on Qwen (p=0.027p=0.027) under self-reported confidence filtering.
Needle framing also shows positive main effects on both models under both confidence filters, while expert persona yields inconclusive results, with main effects of opposite signs across models.

#### README grounding.

README grounding shows no consistent benefit on F1 across models and prompting conditions (Table 5).
Under self-reported-confidence filtering, it improves F1 on Qwen with the neutral prompt (+2.5 percentage points) but reduces it with the fully non-neutral prompt (-3.4 points), while its effects on Gemma are small.
Under evidence-checklist filtering, README grounding reduces F1 with the neutral prompt but improves it with the fully non-neutral prompt on both models.
None of the mean grounding contrasts is statistically significant.
Overall, the results are inconclusive as to whether README grounding systematically affects the relative performance of non-neutral and neutral prompting.

Answer to RQ1. A non-neutral prompting strategy can improve F1-score in agentic vulnerability detectors. Evaluated benchmarks show model-averaged F1 gains of 2.9 and 4.3 percentage points under self-reported-confidence filtering, and 1.9 and 1.2 percentage points under evidence-checklist filtering, on EyeballVul and VulnGym, respectively.
However, the gains are not consistently statistically significant and depend on the model and filtering mechanism.
Among the individual prompting strategies, assumption injection shows the strongest evidence of a positive contribution, whereas expert persona yields inconclusive results.

#### 5.2 RQ2: Confidence Filtering

We compare the discriminatory ability of self-reported confidence and the evidence checklist using ROC-AUC (Table 6).

Self-reported confidence provides little discrimination on either benchmark, with ROC-AUC values ranging from 0.47 to 0.54 across both models, close to chance level (0.5).
This is consistent with prior findings that verbalized confidence is poorly calibrated on code (Spiess and others 2025).
Evidence checklist achieves higher ROC-AUC than self-reported confidence in every setting, with values ranging from 0.68 to 0.70 (as shown in Table 6).
The models-averaged advantage is significant and corresponds to +0.17+0.17 on EyeballVul (p=0.012p=0.012) and +0.20+0.20 on VulnGym (p=0.008p=0.008).
The difference is statistically significant in three of the four model-specific comparisons, with Qwen on EyeballVul being the exception (p=0.105p=0.105), and retains its direction under all leave-one-cluster-out analyses.
Combining the two models-averaged benchmark-level tests using Fisher’s method yields p<0.001p<0.001, providing supplementary evidence across benchmarks.

Table 6: Confidence filtering (RQ2). ROC-AUC for generated reports on EyeballVul and investigated candidates on VulnGym. Bold indicates higher ROC-AUC; underlining indicates a statistically significant difference (p<0.05p<0.05); a checkmark in the LOO column indicates that every leave-one-cluster-out estimate of the difference keeps its sign.

| EyeballVul |
| ROC-AUC |
| LOO |
| Self-report |
| Checklist |
| Qwen |
| 0.54 |
| 0.70 |
| ✓ |
| Gemma |
| 0.51 |
| 0.69 |
| ✓ |
| Average |
| 0.53 |
| 0.69 |
| ✓ |
| VulnGym |
| ROC-AUC |
| LOO |
| Self-report |
| Checklist |
| Qwen |
| 0.50 |
| 0.69 |
| ✓ |
| Gemma |
| 0.47 |
| 0.68 |
| ✓ |
| Average |
| 0.48 |
| 0.68 |
| ✓ |
Answer to RQ2. Evidence checklist consistently outperforms self-reported confidence in distinguishing correct from incorrect vulnerability reports on EyeballVul and vulnerable from non-vulnerable candidates on VulnGym, increasing ROC-AUC from near-chance levels (0.47–0.54) to 0.68–0.70.
These results support grounding confidence assessments in explicit exploit evidence rather than relying on the model’s self-reported confidence.

#### 5.3 RQ3: Computational Cost

Table 7 reports the cost of the neutral and the fully non-neutral prompt on both benchmarks, in tokens and navigation tool calls per investigated hotspot or candidate.

The fully non-neutral prompt increases token consumption per hotspot by 1.9–2.6 times in three of the four model–benchmark settings, significantly for Gemma on EyeballVul (p=0.001p=0.001) and both models on VulnGym (p=0.016p=0.016).
Navigation tool calls follow a similar pattern, i.e., non-neutral prompting also increases the number of navigation tool calls in the same three model–benchmark settings by 1.5–2.6 times, significantly for Gemma on EyeballVul (p=0.001p=0.001) and Qwen on VulnGym (p=0.008p=0.008), but not for Gemma on VulnGym (p=0.062p=0.062).
On Qwen with EyeballVul, both measures decrease slightly, without statistical significance.
These results suggest that increased token consumption is associated with more extensive repository exploration, depending on the model and benchmark.

Table 7: Token and tool-call cost of neutral and fully non-neutral prompting (RQ3). Bold marks the higher value within each pair; underline marks a statistically significant difference (p<0.05p<0.05)

| Model |
| Prompt |
| kTok/hotspot |
| LOO |
| tool calls/hotspot |
| LOO |
| Main study: EyeballVul |
| Qwen |
| neutral |
| 60 |
| 3.7 |
| non-neutral |
| 55 |
| ✓ |
| 3.2 |
| ✓ |
| Gemma |
| neutral |
| 169 |
| 8.8 |
| non-neutral |
| 320 |
| ✓ |
| 12.8 |
| ✓ |
| Replication: VulnGym |
| Qwen |
| neutral |
| 41 |
| 2.0 |
| non-neutral |
| 93 |
| ✓ |
| 5.2 |
| ✓ |
| Gemma |
| neutral |
| 166 |
| 9.1 |
| non-neutral |
| 430 |
| ✓ |
| 16.9 |
| ✓ |
Answer to RQ3. Non-neutral prompting significantly increases token consumption per hotspot by 1.9–2.6 times in three of the four model–benchmark settings, accompanied by more repository navigation. Thus, the computational overhead of non-neutral prompting is substantial in most settings but depends on the model and benchmark.

### 6 Threats to Validity

Construct validity. On EyeballVul, determining whether a generated report matches a known CVE relies on an LLM judge.
To mitigate judgment bias, we use cross-model evaluation and repeat the analysis with a fixed judge, obtaining 96.7% agreement on the decisions assessed by different models.
An independent expert also reviewed a stratified sample of 63 reports, spanning all 11 repositories against the source code and the ground-truth CVEs, blind to the judge’s decisions.
The LLM judge agrees with the expert on 90.5%90.5\% of CVE-match decisions (Cohen’s κ=0.80=0.80).
Furthermore, the known CVEs are not an exhaustive ground truth, so genuine but unannotated vulnerabilities may be counted as false positives.
This could disadvantage non-neutral prompting if it uncovers additional unannotated vulnerabilities, thus our estimate of its benefit can be considered conservative.

On VulnGym, positive candidates are supported by human-audited benchmark annotations, whereas the 121 lookalike negatives are manually constructed.
To mitigate this threat, two authors independently validated a random sample of 15 such negatives, yet labeling uncertainty remains for the others.

Internal validity. We evaluate real-world repositories containing documented vulnerabilities, rather than synthetic examples.
To isolate the effects of prompting and confidence filtering, we hold the remaining pipeline components fixed, evaluate the same investigation targets across conditions, and repeat executions with multiple sampling seeds.
We account for dependence within codebases through cluster-level statistical tests and assess the robustness of our findings using leave-one-cluster-out analyses.

External validity. We strengthen the representativeness of our study along three dimensions.
First, we evaluate two open-weight LLMs from distinct model families.
Second, we study three prompting strategies motivated by established practices in vulnerability detection, evaluating them individually and in combination rather than relying on a single non-neutral formulation.
Third, we evaluate real-world Python repositories on two complementary benchmarks: EyeballVul supports end-to-end vulnerability detection, while VulnGym provides a distinct candidate-level task, larger codebases, and more recent, human-audited vulnerability annotations.
The selected VulnGym advisories also postdate the evaluated models’ training cutoffs, reducing concerns about memorization.
These choices strengthen the generalizability of our findings, although further replication is needed across agent architectures, model families, prompt formulations, languages, and vulnerability types.

### 7 Lessons Learned and Actionable Insights

#### Treat aggressive vulnerability-detection prompts as configurations to test, not templates to copy blindly.

Prior studies on zero-shot vulnerability detection have shown that leading prompts can inflate positive predictions through keyword anchoring (Ullah et al. 2024; Shahriar et al. 2026).
Our results suggest a more nuanced picture in the agentic setting.
Although fully non-neutral prompting yields modest F1 gains on EyeballVul and under self-reported-confidence filtering on VulnGym, its effects under checklist filtering on VulnGym differ substantially between models.
Our factorial analysis further shows that the individual prompting components matter: assumption injection emerges as the most promising strategy, needle framing has positive average effects, but expert persona provides no consistent benefit.
These findings discourage the uncritical adoption of non-neutral prompt templates and instead support evaluating their components for the specific model, task, and filtering mechanism.

#### Ground vulnerability assessments in explicit exploit evidence.

Our most consistent finding is that the evidence checklist provides substantially better discrimination than self-reported confidence.
Self-reported confidence poorly distinguishes correct from incorrect findings, making it an unreliable basis for prioritizing vulnerability reports.
The checklist instead evaluates whether reports substantiate concrete exploitability conditions, rather than relying on confidence judgments that may also be high for false positives.
Our results strongly suggest adopting structured evidence checks rather than relying on the model’s own confidence judgments.

#### More extensive exploration does not guarantee better detection.

Non-neutral prompting increases both navigation tool calls and token consumption in most evaluated settings, suggesting that more extensive repository exploration contributes to its computational overhead.
However, more extensive repository exploration does not necessarily lead to better detection performance.
In fact, on Qwen with EyeballVul, non-neutral prompting improves F1 without increasing navigation, but on Gemma with VulnGym, additional exploration comes with a reduction in F1 under checklist filtering.
Thus, longer investigations are not a reliable indicator of better vulnerability detection.
Practitioners should evaluate prompting choices jointly in terms of detection performance and computational cost, rather than assuming that more aggressive investigation justifies its additional expense.

### 8 Related Work

#### Agentic vulnerability detection.

Recent approaches extend LLM-based vulnerability detection from isolated code snippets to repository-level analysis.
VulnHuntr uses code-navigation tools to reconstruct cross-file exploit paths (McInerney and Salvati 2024b), while RepoAudit validates data-flow facts and path feasibility (Guo et al. 2025b).
Focusing on computational efficiency, DREA separates reasoning from repository exploration to reduce estimated API costs (Sun and Meng 2026).
These works primarily evaluate the effectiveness and efficiency of agentic detection architectures, rather than systematically isolating the effects of individual prompting and filtering choices.
Our study instead holds the agentic pipeline fixed to quantify the contributions of non-neutral prompting components, compare downstream confidence filters, and measure the computational overhead of prompting, providing empirical guidance for the design of agentic vulnerability detectors.

#### Prompting strategies for vulnerability detection.

Prior studies have empirically demonstrated that prompting strategies influence LLM vulnerability detection.
PromptAudit systematically compares alternative prompting strategies under controlled conditions (Camarato et al. 2026), while Dozono et al. (Dozono et al. 2026) investigate prompting and role strategies across programming languages.
Similarly, Hinrichs et al. (Hinrichs et al. 2025) examine combinations of prompting techniques and task formulations for vulnerability prediction.
In a multi-agent setting, MulVul employs cross-model prompt evolution to optimize detection performance (Wu et al. 2026).
Unlike these studies, which compare or optimize prompting strategies for code-level vulnerability assessment, we investigate how individual components of non-neutral framing affect interactive, repository-level vulnerability investigations.
Using a full 232\^{3} factorial design, we isolate the main effects of expert persona, assumption injection, and needle framing across their combinations, while also measuring the computational overhead of fully non-neutral prompting.

#### Confidence filtering.

Prior work has investigated LLM-based mechanisms for improving the reliability of static-analysis findings.
ZeroFalse uses program context and vulnerability-specific knowledge to assess static analysis alerts (Iranmanesh et al. 2025), while (Klieber et al. 2026) investigate consistency checking and reasoning evaluation to reduce errors.
(Xiong and Zhang 2026) compare agentic frameworks for false-positive filtering, highlighting model-dependent effectiveness and computational costs.
Related research has also examined checklist-based LLM judgments (Cook et al. 2024; Lee et al. 2025) and the limitations of self-reported confidence (Xiong et al. 2024; Spiess and others 2025).
Although existing vulnerability detectors combine guided investigation with confidence assessment, their evaluations do not isolate the contributions of investigation prompting and downstream filtering.
Our study addresses this gap by independently varying these design choices within a fixed agentic pipeline, empirically assessing how prompting affects detection under different confidence filters and comparing their discriminatory ability on the same investigations.

### 9 Conclusions and Future Work

We performed a controlled empirical study of non-neutral investigation prompting and confidence filtering in agentic vulnerability detection, using our fixed experimental apparatus, two LLMs, and two complementary repository-level benchmarks.
Our results show that non-neutral prompting has modest and model-dependent effects on detection performance, while increasing token consumption by 1.9–2.6 times in three of the four model–benchmark settings.
Among the prompting components, assumption injection emerges as the most promising, whereas expert persona provides no consistent benefit.
Instead, the evidence checklist consistently outperforms self-reported confidence in discriminating vulnerability findings (ROC-AUC 0.68–0.70 versus 0.47–0.54).
These findings suggest that aggressive investigation prompts should be evaluated rather than adopted by default, and that confidence assessments should be grounded in explicit exploit evidence.
Our study highlights the importance of evaluating prompting and downstream filtering as distinct but interacting design choices, considering both detection performance and computational cost.

Future work should investigate whether these findings generalize across additional models, programming languages, prompting formulations, and vulnerability types.
We also plan to extend SinkHound as a common experimental apparatus for replicating and comparing prompting strategies proposed in prior studies under standardized conditions, disentangling their effects from differences in detection pipelines and evaluation procedures.

### Statements and Declarations

#### Funding:

No funding was received to assist with the preparation of this manuscript.

#### Author Contributions

All authors contributed to the study conception, design and writing (original draft
preparation, review and editing).
Michele Lizzit implemented the code and launched the experiments, with the supervision of Marino Miculan and Vincenzo Riccio. All authors read and approved the final manuscript.

#### Data Availability:

A replication package is publicly available (Lizzit et al. 2026).

#### Conflict of interest:

All authors certify that they have no affiliations with or involvement in any organization or entity with any financial interest or non-financial interest in the subject matter or materials discussed in this manuscript.
