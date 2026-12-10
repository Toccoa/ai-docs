# 原文存档｜Mega-Prompt: Declarative Context Assembly

> 来源：arXiv 2612.08599　｜　日期：2026-12-05
> 原文链接：https://arxiv.org/abs/2612.08599
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起，参考文献已去），供与中文译文对照。

---

# Mega-Prompt: Declarative Context Assembly

## Abstract
Large language models (LLMs) can explain software repositories, generate documentation, implement features, and repair defects.
Coding agents let LLMs discover repository context through tool calls; each tool call and its result are appended to the next request, so the request size grows with every tool call.
However, for many tasks the relevant evidence is known in advance, and leaving the LLM to decide how to build the context may lead to spending extra tokens on parts unrelated to the task or, even worse, producing the wrong context.
We present Mega-Prompt, an open-source tool that assembles task-specific context from a declarative JSON configuration into an inspectable bundle.
The bundle can be submitted as a single request (Prompt Mode) or used as the starting context of an iterative tool-using loop (Agent Mode).
We compared both modes with two coding agents, OpenCode and pi, using four LLMs in nine open-source repositories for three common tasks: documenting a repository, adding a feature, and fixing a bug.
We recorded every request, tool call, and token count, and assessed each result with acceptance checks and LLM-assisted quality scores.
In Prompt Mode, Mega-Prompt used about three to fifteen times fewer transmitted tokens than the coding agents on documentation, and its documents were accepted in at least eight of nine runs with every LLM and rated about as well.
In Agent Mode, Mega-Prompt matched OpenCode and pi on the code tasks.
It made the fewest requests of the iterative arms with three of the four LLMs; where the endpoint cached repeated input, it processed about as many tokens anew as OpenCode and pi, except with DeepSeek, where it processed more.
Mega-Prompt in Prompt Mode is more suitable for tasks whose required context can be assembled in advance than for tasks like coding that require tool calls to apply and test the change.

## Index Terms

large language models, context engineering, prompt assembly, tool use, coding agents

## I Introduction

Coding agents, from commercial tools such as Claude Code11
1

https://www.anthropic.com/claude-code and Codex22
2

https://github.com/openai/codex to open-source ones such as OpenCode33
3

https://opencode.ai/; version 1.18.31 was used in this study. and pi,44
4

https://pi.dev/; version 0.87.1 was used in this study. let LLMs carry out repository-level tasks through iterative inspection, editing, and testing.
They discover context through tool calls: the agent executes each requested tool call and appends the tool call and its result to the next request, so the request size grows with every tool call.

However, for many tasks the relevant evidence is known in advance: a code review concerns the changed files, a design review the design documents, and repository documentation the code and documentation.
Our design grew from review tasks of this kind, for which generic agents repeatedly rediscovered the same material and spent tokens on parts unrelated to the task.
Relevant sources can instead be assembled before the first request, which we call preassembled context; this reduces discovery but requires an explicit decision about what to include.
An LLM could also review earlier runs of a task to help decide what to preassemble (Section VI).

Prior work supplies an LLM with context in three ways.
First, the context can be provided before the first request, either selected by a retriever, as in retrieval-augmented generation [1, 2] and, for code, RepoCoder [3], or given as a long input holding much of the repository, although LLMs do not reliably use evidence placed in long inputs [4, 5].
Second, the LLM can find the context itself through tool calls, as in SWE-agent, OpenHands, and AutoCodeRover [6, 7, 8]; Agentless shows that a fixed pipeline without such an open-ended loop can compete with these agents [9].
Third, the two can be combined, so that the LLM starts from provided context and uses tool calls to retrieve what that context lacks.

We introduce Mega-Prompt, an open-source tool (MIT License)55
5

https://github.com/maxamiri/mega-prompt that assembles the context for a task before the first request to the LLM.
A declarative JSON configuration specifies task instructions and sources such as files, globs, and command outputs, and Mega-Prompt gathers them into a single text file, the bundle.
We call this approach declarative context assembly.
It is a simple form of retrieval in which the sources, including the output of commands, are selected by the configuration rather than ranked by an embedding store or a learned retriever.

The bundle can be sent to the LLM as a single request without tools, which we call Prompt Mode; like retrieval-augmented generation, it provides all the context before the first request.
It can also be used as the starting context of an iterative loop in which the LLM can call read, write, and edit tools on files and a bash tool that runs shell commands, which we call Agent Mode; it combines provided context with tool calls, so the LLM starts from the bundle and uses tool calls to retrieve further context and to carry out the task, for example by editing code.

This paper makes two contributions:

- •

Mega-Prompt (Section III): software for declarative, inspectable context assembly with two execution modes over one bundle;

- •

Empirical study (Section IV and Section V): a comparison of both modes with OpenCode and pi.

The study compares four arms: Prompt Mode, Agent Mode, OpenCode, and pi; we call the last three, which work in a tool-using loop, the iterative arms.
Each arm is run with four LLMs on nine repositories, each with three tasks: documentation, writing a Markdown document about the repository; feature, implementing a specified behavioural addition; and bug, repairing a defect seeded into the code.
We call the feature and bug tasks code tasks, because their deliverable is a change to the source.
The study investigates two research questions:

- •

Task outcome (Section V-A): How well does each arm complete each task, measured by acceptance checks and LLM-assisted quality scores?

- •

Interaction cost (Section V-B): How do request counts and token usage differ, particularly between preassembled and tool-discovered context, and how does that difference change when the serving endpoint reuses input repeated from earlier requests?

## II Related Work

An LLM working on a repository needs the relevant evidence in its context.
Like repository-packing tools, Mega-Prompt provides the context before the first request, with the sources stated in a configuration; its Agent Mode combines this with tool calls.
The rest of this section reviews prior work and positions Mega-Prompt against it.

#### Retrieval-augmented generation

Retrieval augmentation began as a way to give language models knowledge that they do not store in their parameters.
REALM pretrains a language model together with a latent retriever over a document corpus [10], dense passage retrieval replaces sparse term matching with learned embeddings [11], and Fusion-in-Decoder shows that a generative reader improves as it receives more retrieved passages [12].
Retrieval-augmented generation combines a retriever with a generator for knowledge-intensive tasks [1], in-context retrieval augmentation places retrieved documents in the input of an unchanged LLM [2], and Self-RAG lets the model decide when to retrieve and critique what it retrieves [13].
In this line of work, the evidence for each query is unknown in advance and must be found in a large corpus, so selection is delegated to a retriever.

#### Repository-level context for code

Code generation adapted retrieval to repositories, where the evidence a change depends on is often spread across files.
CodeSearchNet established retrieval of code from natural-language queries as a benchmark task [14], and DocPrompting retrieves library documentation so that models can use functions they have not seen in training [15].
For completion within a project, CoCoMIC locates cross-file context and models it jointly with the current file [16], repository-level prompt generation learns which repository sources to place in the prompt [17], and RepoCoder alternates retrieval with generation so that each draft informs the next query [3].
Later systems exploit more of the repository’s structure: RepoFusion trains models to incorporate repository context [18], RepoHyper retrieves over a repository-level semantic graph [19], and CatCoder adds type dependencies extracted by static analysis [20].
RepoBench and CrossCodeEval evaluate this kind of cross-file retrieval and completion [21, 22].

#### Selecting the right context

Unlike the open-domain question answering results above, a recurring finding for code is that more retrieved context is not automatically better.
Repoformer observes that a large proportion of retrieved contexts are unhelpful or even harmful, and learns to retrieve only when retrieval is likely to help [23].
An empirical study of retrieval-augmented code generation finds that in-context code and API information improve results, whereas retrieved similar code often adds noise and can degrade them by up to 15% [24].
RepoExec comes closest to our premise: it evaluates a controlled setting in which developers specify the code dependencies a function needs, and measures how well models use them [25].
These studies select or evaluate context for completion and function-level generation within a model pipeline.
Mega-Prompt instead leaves selection to the user, keeps it as an inspectable artefact, and applies it to tasks beyond completion, such as the documentation, feature, and bug tasks studied here.

#### Packing and specifying context

A simpler practice is to pack source files into one prompt.
Repository-packing tools such as Repomix,66
6

https://github.com/yamadashy/repomix files-to-prompt,77
7

https://github.com/simonw/files-to-prompt and code2prompt88
8

https://github.com/mufeedvh/code2prompt concatenate source files, and Aider starts generation from a ranked, token-budgeted repository map.99
9

https://aider.chat/docs/repomap.html
Mega-Prompt combines packing with task instructions, command outputs, and submission to an LLM in one configuration from which the bundle can be rebuilt (Section III).
Structured Prompt Language covers declarative retrieval, budgeting, optimisation, and orchestration [26], and repository instruction files steer agents at project level [27]; our configurations instead specify the context for an individual task.

#### Tool use and coding agents

Agents take the opposite approach: rather than receiving the evidence, the LLM acts to obtain it.
ReAct interleaves reasoning with actions [28], Toolformer and Gorilla teach models to call APIs [29, 30], and Self-Refine improves outputs through self-generated feedback [31].
In software engineering, SWE-agent shows that the interface through which an agent navigates, edits, and tests code affects its performance [6], OpenHands provides a platform for general software-development actions [7], and AutoCodeRover combines code search with test-based localisation [8].
Such agents need no advance knowledge of the relevant files, but they must find them through tool calls; Agent Mode instead starts the loop from the sources named in the configuration, so that less has to be discovered while editing and testing remain available.

#### Long context and evaluation

Longer context windows might seem to make selection unnecessary, but models evaluated on LongBench still struggled with longer contexts [4], and performance can drop when the relevant information sits in the middle of the input rather than at its beginning or end [5].
Prompt compression methods such as LLMLingua shorten long inputs by removing redundant tokens [32].
Evaluation of repository-level work ranges from the completion benchmarks above to SWE-bench, which tests the resolution of real GitHub issues [33].
Our study uses fixed tasks on fixed repository versions, hidden acceptance checks, and per-request token measurement, rather than issues sampled from real projects, so that arms can be compared on identical inputs.

## III Mega-Prompt

### III-A Configuration and assembly

Mega-Prompt makes context selection explicit, saves an inspectable bundle before submission, and can assemble it again from the configuration on any run.
A configuration specifies the task instructions and an ordered list of sources: single files, filtered directories, recursive globs, or shell-command output.
It can also convert documents to text before inclusion, add known context (background facts stated as given), limit file length, describe each source’s role, and remove sensitive text with regular expressions.
The bundle begins with task instructions and a preamble that explains its layout, followed by sources enclosed in section delimiters, with each file in its own delimiters.
The bundle is a plain text file saved before submission, so it can be reviewed and reused across runs without being assembled again.
In Prompt Mode, one bundle can be sent to several LLMs at the same time, with each reply saved to its own file.

### III-B Two execution modes over one bundle

Figure 1 shows the shared assembly stage and the two execution paths.
Both modes are built on the Mastra agent framework1010
10

Mastra, https://mastra.ai/ and share the same selected sources; the bundle’s opening instructions state which execution mode applies, and each mode receives its own system instructions.

[图注] Fig. 1: Shared assembly stage followed by the two Mega-Prompt execution modes.

In Prompt Mode, no tools are available and the LLM receives the bundle and returns one completion.
In Agent Mode, the LLM can use read, write, edit, and bash tools for up to a set number of steps, and the bundle is the starting context of the loop; this study enabled all four tools.

Regarding security, the execution of tools is unrestricted: Mega-Prompt applies no path containment or command allowlist, and shell commands inherit the caller’s environment.
Its only safeguard is an interactive approval step before each write, edit, or bash tool call.
Mega-Prompt also supports execution in a Docker container,1111
11

https://www.docker.com/ which limits its tools to what the container exposes; the isolation therefore depends on how the container is configured.

## IV Study Design

### IV-A Arms and LLMs

Each of the four arms was run with four generation LLMs: DeepSeek V4 Flash (0731) [34], GLM 5.3 Flash [35], Nemotron 3.5 Lightning [36], and gpt-oss-20b [37].
The “0731” suffix identifies the DeepSeek model snapshot.
The four LLMs span a range of capability and of prompt caching.
On the Artificial Analysis Intelligence Index [38], GLM 5.3 Flash scores highest of the four, DeepSeek V4 Flash follows as a capable general-purpose model, and Nemotron 3.5 Lightning and gpt-oss-20b are smaller models with lower scores (Table I).
The endpoints serving the first three reported prompt caching and the one serving gpt-oss-20b did not, so the study also compares iterative arms with and without caching.
The largest request in the study, 104,362 tokens, fits within every LLM’s context window.

[图注] TABLE I: The four generation LLMs

LLM |
Index |

Parameters
(total/active)

Context
window

Caching
reported

GLM 5.3 Flash |
42 |
320B / 18B |
1M |
yes |

DeepSeek V4 Flash (0731) |
34 |
284B / 13B |
1M |
yes |

Nemotron 3.5 Lightning |
13 |
31.6B / 3.6B |
1M |
yes |

gpt-oss-20b |
9 |
21B / 3.6B |
131k |
no |

Index scores, parameters, and context windows as reported by Artificial Analysis (Intelligence Index v4.3.2) for each model’s highest reasoning setting; this study used medium reasoning effort.

The four LLMs are treated alike, and every result is reported separately for each LLM and task.
Every combination of LLM, arm, repository, and task was run once.
Repositories rather than repeated runs provide the replication: each combination of LLM, task, and arm is evaluated on nine repositories.
Every request used medium reasoning effort and the same maximum output length, and each LLM was served in the same way for all four arms; we did not tune other inference parameters.

All arms received the same task text.
Prompt Mode’s text ends with an instruction to return the document as Markdown or the change as a unified diff.
The three iterative arms received one identical instruction instead: to edit the repository directly, add the requested tests, run the repository’s tests when relevant, and, for documentation, write the document to a new DOCUMENT.md.
Agent Mode used a coding-agent system prompt; OpenCode and pi used their own and ran non-interactively without preassembled context.

For every task, each arm worked in its own copy of the repository, its worktree: a new repository whose only commit is the snapshot, including the seeded defect for bug tasks.
Every arm ran in the same container image, which could access only its worktree, the repository’s installed dependencies, and the client’s configuration and output files.
Mega-Prompt’s interactive approval step was disabled inside the container.

### IV-B Repositories and tasks

The benchmark uses nine open-source repositories: ansi-styles, clsx, escape-string-regexp, is-number, minimist, p-limit, p-map, validate-npm-package-name, and yocto-queue.
The repositories were selected at random from small, well-known open-source projects.
Each repository snapshot is pinned by commit and tree hash (Appendix A).
Snapshots contain 13 to 33 tracked files (median 16).
Each Mega-Prompt configuration selected the repository’s code and documentation rather than a task-specific subset: all Markdown, JavaScript, TypeScript, and package.json files; the selected files were the same for the three tasks of a repository.
Each repository has the three tasks introduced in Section I:

- •

Documentation: write a repository-grounded Markdown document without modifying existing tracked files.

- •

Feature: implement a specified behavioural addition, with focused tests and type definitions where applicable.

- •

Bug: diagnose and repair a seeded defect and add a regression test.

Feature and bug tasks are repository-specific; Appendix A lists all of them.
For example, the p-limit feature task asks for live activeCount and pendingCount properties on the function returned by limitFunction, and its bug task mutates activeCount-- to activeCount -= 2.
Each task is fixed in advance in a manifest, which gives its prompt, selected sources, acceptance check, and, for bug tasks, the seeded defect: a deterministic mutation applied to the snapshot before the LLM is invoked.

### IV-C Cells and runs

A cell is one combination of LLM, arm, repository, and task.
An attempt is one process execution for a cell; a provider failure may lead to a further attempt, whereas any other outcome is final.
The cell’s run is its latest usable attempt, or its latest attempt if none was usable.
A cell is usable when its run received at least one successful, token-bearing LLM response and the client process exited cleanly; a usable run may still fail its task.

Each LLM–arm combination has 27 planned cells, 432 in total; 431 were usable, and the remaining Nemotron pi run did not complete.

### IV-D Task outcome

We measure task outcome in two ways:

#### Objective acceptance

Acceptance is evaluated on the resulting deliverable.
A usable run is accepted only if its deliverable exists in the required form and, for code tasks, passes both acceptance checks.
A Prompt Mode documentation run was accepted if the process exited cleanly, the returned document was non-empty, and the worktree was unchanged; an iterative documentation run was accepted if the process exited cleanly and a non-empty DOCUMENT.md was the only change.
The content of a document is therefore assessed only by the quality review.
For Prompt Mode feature and bug tasks, we extracted the first fenced unified diff (or, failing that, the text from the first diff --git line), checked it with git apply --check, and applied it to the worktree; a diff that did not apply was not accepted.
Each code task has two acceptance checks, run in the same container image after the client exited: a single inline Node.js check of the requested behaviour or of the repaired defect, not shown to any arm, and the repository’s own unit tests, without its lint and type checks.
Acceptance is reported over all planned cells.

#### Quality review

Deliverables were anonymised under randomly assigned candidate labels and grouped into review cases, one per LLM, repository, and task, each holding the available deliverables from the four arms.
We used GPT-6 Luna [39] to score each available deliverable from 1 to 5 on correctness, completeness, repository grounding, and maintainability, and to give an overall score.
Every code deliverable was shown as a patch against the task’s snapshot and every document as its text.
The evaluator saw the task prompt, a task-level acceptance description that does not mention the output form, and, for bug tasks, the seeded defect; it was not shown acceptance results or the arm.
We report the overall score with the number of scored deliverables, separately by task and LLM.

The two measures complement each other: acceptance is objective but checks a narrow requirement, whereas the quality score grades the whole deliverable but comes from an LLM evaluator.
Acceptance is therefore the primary outcome, and quality separates deliverables that all pass, notably documents.

### IV-E Interaction cost

All four arms sent LLM traffic through a per-attempt recording proxy built on mitmproxy.1212
12

https://mitmproxy.org/; version 12.2.3 was used in this study.
The proxy recorded each HTTP transaction, the provider-reported input, output, and cached input tokens, and the tool calls issued by the LLM, independently of what the client reported.
Only successful, token-bearing responses from the generation LLM count towards request and token totals.
Transmitted tokens are the sum of input and output tokens over all requests of a run, with reasoning tokens counted as output; tokens per request is total tokens divided by successful requests.

Some serving endpoints keep the processed start of recent requests and reuse it when a later request begins with the same tokens; we call this prompt caching, and the provider reports the reused tokens as cached input tokens.
An iterative run re-sends its earlier context with every request, so most of each request can repeat the previous one.
Uncached tokens are transmitted tokens minus cached input tokens: the tokens the LLM processed anew.
Cached input percentage is total cached input tokens divided by total input tokens across usable runs for each LLM and arm.
The endpoints serving DeepSeek, GLM, and Nemotron reported cached input tokens, and we call these three the LLMs with prompt caching; the gpt-oss-20b endpoint reported zero cached tokens on every request, so its uncached and transmitted tokens are equal.
We report both measures: transmitted tokens show the load without caching, and uncached tokens show the load with the caching that the endpoint provided.

### IV-F Cost model

For a single request with system instructions S and bundle P , input tokens are

I_prompt=S+P. |
(1) |

For an agent that makes n requests, where request i carries system instructions S_i , any preassembled context B , and accumulated history H_i ,

I_agent=Σ_i=1_n≤ft(S_i+B+H_i). |
(2) |

Starting an agent from a bundle adds B to every request; such an agent uses fewer input tokens overall only if the other terms shrink by more than nB , through fewer requests, shorter histories, or both.

These equations count transmitted input.
With prompt caching, if C_i input tokens of request i are served from the cache, the uncached input is

U_agent=Σ_i=1_n≤ft(S_i+B+H_i-C_i). |
(3) |

Suppose each request repeats the whole of the previous one ( S_i=S , and H_i extends H_i-1 ) and the cache holds it, so that C_1=0 and C_i=S+B+H_i-1 for i>1 .
The sum then telescopes to

U_agent=S+B+H_n, |
(4) |

so the bundle and the system instructions are processed once and each request adds only its new history.
Without caching, B and the history are processed again with every request, and if each request adds a similar amount of history, total input grows with the square of the number of requests; with full caching, it grows linearly.
Prompt Mode’s single request has no earlier request of its own to reuse, so caching changes little for it, whereas it can remove most of the repeated input of an iterative run.
Output tokens are not cached.

## V Results

[图注] TABLE II: Tokens, quality, and acceptance by LLM, task, and arm

Prompt |
Agent |
OpenCode |
pi |

LLM |
Task |
Tok. |
Quality |
Pass |
Tok. |
Unc. |
Quality |
Pass |
Tok. |
Unc. |
Quality |
Pass |
Tok. |
Unc. |
Quality |
Pass |

DeepSeek V4 Flash |
Doc. |
11.3 |
3.78 (9) |
9/9 |
61.0 |
15.9 |
4.00 (9) |
9/9 |
90.0 |
17.8 |
4.22 (9) |
9/9 |
48.7 |
13.0 |
3.44 (9) |
9/9 |

Feature |
11.6 |
3.22 (9) |
0/9 |
278.5 |
28.6 |
4.67 (9) |
6/9 |
212.0 |
18.2 |
4.67 (9) |
8/9 |
182.8 |
19.1 |
4.44 (9) |
8/9 |

Bug |
12.5 |
3.78 (9) |
0/9 |
197.2 |
26.1 |
4.67 (9) |
8/9 |
189.5 |
17.3 |
4.00 (9) |
9/9 |
95.5 |
17.4 |
4.78 (9) |
8/9 |

GLM 5.3 Flash |
Doc. |
9.8 |
3.89 (9) |
9/9 |
40.3 |
21.1 |
4.44 (9) |
9/9 |
62.2 |
32.5 |
4.11 (9) |
9/9 |
26.8 |
23.3 |
4.11 (9) |
9/9 |

Feature |
10.0 |
3.11 (9) |
0/9 |
162.1 |
56.1 |
4.56 (9) |
9/9 |
187.4 |
70.7 |
4.00 (9) |
9/9 |
98.7 |
62.2 |
4.56 (9) |
9/9 |

Bug |
11.3 |
4.44 (9) |
1/9 |
98.0 |
41.8 |
4.22 (9) |
9/9 |
185.0 |
54.4 |
4.44 (9) |
9/9 |
41.7 |
35.2 |
4.33 (9) |
9/9 |

Nemotron 3.5 Lightning |
Doc. |
13.1 |
3.62 (8) |
8/9 |
40.6 |
21.3 |
3.22 (9) |
9/9 |
195.5 |
40.2 |
3.50 (8) |
8/9 |
68.8 |
22.5 |
3.44 (9) |
9/9 |

Feature |
24.2 |
2.89 (9) |
0/9 |
1,127.5 |
105.1 |
3.38 (8) |
7/9 |
596.0 |
97.1 |
3.25 (8) |
6/9 |
2,877.9 |
116.0 |
3.12 (8) |
6/9 |

Bug |
21.5 |
2.33 (9) |
0/9 |
646.9 |
98.2 |
4.22 (9) |
8/9 |
397.3 |
68.0 |
3.71 (7) |
5/9 |
1,837.6 |
112.5 |
3.67 (9) |
8/9 |

gpt-oss-20b |
Doc. |
10.2 |
3.33 (9) |
9/9 |
52.2 |
52.2 |
3.11 (9) |
9/9 |
142.9 |
142.9 |
3.38 (8) |
8/9 |
58.4 |
58.4 |
3.12 (8) |
8/9 |

Feature |
11.4 |
2.44 (9) |
0/9 |
295.3 |
295.3 |
3.25 (8) |
8/9 |
664.4 |
664.4 |
3.78 (9) |
8/9 |
480.0 |
480.0 |
3.62 (8) |
5/9 |

Bug |
12.9 |
2.33 (9) |
0/9 |
219.0 |
219.0 |
4.44 (9) |
9/9 |
188.3 |
188.3 |
3.78 (9) |
7/9 |
163.9 |
163.9 |
3.50 (8) |
7/9 |

Tok.: mean transmitted tokens per usable run in thousands. Unc.: mean uncached tokens per usable run in thousands; Prompt Mode’s uncached tokens equal its transmitted tokens, as do every arm’s with gpt-oss-20b. Quality: mean overall score (1–5) with the number of scored deliverables; runs without a deliverable are not scored. Pass: accepted runs over planned runs. Bold Tok. and Unc. values mark the fewest among the three iterative arms; Prompt Mode used the fewest transmitted and uncached tokens in every row. Bold quality marks the highest score in each row.

[图注] TABLE III: Mean interaction per usable run

LLM |
Arm |

Usable
runs

Requests

Tool
calls

Transmitted
tokens

Transmitted
per request

Cached
input (%)

Uncached
tokens

Uncached
per request

DeepSeek V4 Flash |
Prompt |
27 |
1.0 |
0.0 |
11,802 |
11,802 |
0.0 |
11,802 |
11,802 |

Agent |
27 |
10.2 |
9.6 |
178,882 |
17,562 |
88.7 |
23,556 |
2,312 |

OpenCode |
27 |
11.0 |
13.4 |
163,843 |
14,844 |
90.4 |
17,791 |
1,611 |

pi |
27 |
12.7 |
13.7 |
109,008 |
8,555 |
87.9 |
16,497 |
1,294 |

GLM 5.3 Flash |
Prompt |
27 |
1.0 |
0.0 |
10,349 |
10,349 |
0.0 |
10,349 |
10,349 |

Agent |
27 |
7.0 |
6.6 |
100,138 |
14,381 |
61.3 |
39,698 |
5,701 |

OpenCode |
27 |
11.0 |
11.3 |
144,851 |
13,168 |
64.3 |
52,525 |
4,775 |

pi |
27 |
11.2 |
11.6 |
55,728 |
4,982 |
28.6 |
40,235 |
3,597 |

Nemotron 3.5 Lightning |
Prompt |
27 |
1.0 |
0.0 |
19,634 |
19,634 |
0.0 |
19,634 |
19,634 |

Agent |
27 |
21.0 |
20.1 |
604,976 |
28,808 |
89.1 |
74,869 |
3,565 |

OpenCode |
27 |
19.0 |
24.6 |
396,245 |
20,895 |
84.2 |
68,424 |
3,608 |

pi |
26 |
51.8 |
55.5 |
1,545,403 |
29,829 |
95.5 |
82,426 |
1,591 |

gpt-oss-20b |
Prompt |
27 |
1.0 |
0.0 |
11,482 |
11,482 |
0.0 |
11,482 |
11,482 |

Agent |
27 |
12.4 |
11.5 |
188,822 |
15,173 |
0.0 |
188,822 |
15,173 |

OpenCode |
27 |
22.2 |
21.2 |
331,869 |
14,959 |
0.0 |
331,869 |
14,959 |

pi |
27 |
21.9 |
21.0 |
234,070 |
10,711 |
0.0 |
234,070 |
10,711 |

0 25 50 75 100 10_4 10_5 10_6 0 25 50 75 100 10_4 10_5 10_6 0 25 50 75 100 10_4 10_5 10_6 0 25 50 75 100 10_4 10_5 10_6

[图注] Fig. 2: Acceptance and transmitted token usage by LLM, task, and arm; Table II gives uncached tokens. Markers with the same pass rate and similar token use can overlap, for example Agent Mode and OpenCode on feature addition with GLM 5.3 Flash.

### V-A Task outcome results

Table II reports acceptance over planned runs, together with mean tokens and quality for each LLM, task, and arm; every entry covers nine planned runs.

#### Documentation

Prompt Mode passed every documentation run with DeepSeek, GLM, and gpt-oss-20b, and 8/9 with Nemotron, where one reply was empty.
Agent Mode passed every documentation run with every LLM; OpenCode and pi passed every run with DeepSeek and GLM and at least 8/9 with Nemotron and gpt-oss-20b, where the failing runs wrote no document.
Prompt Mode’s single-request documents were rated about as well as those of the iterative arms, never more than about half a point below the best arm on the five-point scale.

#### Code tasks

With every LLM and on both feature and bug tasks, each of the three iterative arms passed more runs than Prompt Mode, but used from about four to over a hundred times as many transmitted tokens per run (Table II); in uncached tokens, they used up to about seven times as many with the LLMs with prompt caching and from about thirteen to nearly sixty times as many with gpt-oss-20b.
Prompt Mode passed no feature run with any LLM and one bug run, with GLM; every other diff it returned failed to apply.
Of the 71 failed diffs, 16 applied once their hunk line counts were recomputed (git apply --recount), all from DeepSeek and GLM, and 14 of them passed both acceptance checks.
On feature addition, Agent Mode passed at least two-thirds of its runs with every LLM: it trailed OpenCode and pi with DeepSeek, matched both with GLM, led both with Nemotron, and matched OpenCode and led pi with gpt-oss-20b.
On bug repair, it passed at least eight of nine runs with every LLM: it trailed OpenCode and matched pi with DeepSeek, matched both with GLM, led OpenCode and matched pi with Nemotron, and led both with gpt-oss-20b.
Over both code tasks and all LLMs, Agent Mode passed 64 of 72 runs, OpenCode 61, and pi 60.
The repository’s unit tests rejected some iterative runs whose behavioural check passed: seven with DeepSeek, six with Nemotron, five with gpt-oss-20b, and none with GLM.
On quality, Agent Mode scored higher than Prompt Mode on feature and bug tasks with every LLM except on bug repair with GLM, where it scored slightly lower.

#### Quality among iterative arms

Among the iterative arms, Agent Mode and OpenCode each scored highest in 6 of the 12 LLM–task combinations and pi in 2, counting ties.
Quality scores were available for 420 of the 431 usable runs; the other 11 produced no deliverable, most of them OpenCode or pi runs with Nemotron or gpt-oss-20b that ended without writing anything.

### V-B Interaction cost results

Table III gives per-run means for each LLM and arm, and Table II breaks token use down by task; both give transmitted and uncached tokens.
Figure 2 plots acceptance over planned runs against mean transmitted tokens over usable runs on a logarithmic axis.
Colours denote arms and shapes denote tasks.

#### Prompt Mode used the fewest tokens per run with every LLM

Prompt Mode made one request per run and used about 10,000 to 20,000 transmitted tokens per run on average.
Agent Mode, starting from the same bundle, used about ten to thirty times as many transmitted tokens per run.
The gap was smallest for documentation, at three to five times, and larger for bug repair, at about nine to thirty times, and feature addition, at about sixteen to nearly fifty times.
Prompt Mode also used the fewest uncached tokens per run with every LLM and task, but with prompt caching the gap was much smaller: Agent Mode used two to four times Prompt Mode’s uncached tokens per run, from about one and a half to just over twice as many on documentation to at most about five and a half times on the code tasks.
With gpt-oss-20b, whose endpoint reported no caching, the ratios are those of transmitted tokens.

#### Requests and per-request cost

Among the iterative arms, pi used the fewest transmitted tokens per run with DeepSeek and GLM, OpenCode with Nemotron, and Agent Mode with gpt-oss-20b.
In uncached tokens the only change was with GLM, where Agent Mode used slightly fewer than pi.

Agent Mode had the highest tokens per request of the iterative arms with DeepSeek, GLM, and gpt-oss-20b, and with Nemotron the second highest, just below pi.
This pattern is consistent with re-sending the bundle with each request.
In uncached tokens per request, Agent Mode remained highest with DeepSeek, GLM, and gpt-oss-20b, and with Nemotron was just below OpenCode.
Agent Mode also made the fewest requests of the iterative arms with DeepSeek, GLM, and gpt-oss-20b; with Nemotron, OpenCode made about two fewer per run.
With gpt-oss-20b, fewer requests outweighed larger ones, and Agent Mode used a little over half of OpenCode’s tokens per run and about four-fifths of pi’s.
With DeepSeek and GLM they did not: Agent Mode used about two-thirds more transmitted tokens per run than pi with DeepSeek and about four-fifths more with GLM, although with GLM it used fewer than OpenCode; in uncached tokens, it used about 40% more than pi with DeepSeek and about as many with GLM.
With Nemotron, pi made far more requests than any other arm, more than twice as many per run as Agent Mode or OpenCode.

#### Re-sent context and prompt caching

In every iterative arm with every LLM, input tokens made up more than 96% of transmitted tokens.
The transmitted cost of an iterative run is therefore driven mainly by how much context is re-sent per request and how many requests are made, not by how much the LLM writes.
With the LLMs with prompt caching, the endpoints reported much of that re-sent context as served from their caches: between three-fifths and nine-tenths of Agent Mode’s and OpenCode’s input tokens, and between under a third and nearly all of pi’s, against none of Prompt Mode’s (Table III).
With these LLMs, extra requests added few uncached tokens: Nemotron’s pi runs, which made the most requests, transmitted nearly eighty times Prompt Mode’s tokens but processed only about four times as many anew.
With gpt-oss-20b, every re-sent token was processed again, and the iterative arms used from five to nearly sixty times Prompt Mode’s tokens on every task.

Per task, the ranking among iterative arms varies (Table II).
For example, pi used the fewest transmitted tokens among iterative arms on every task with DeepSeek and GLM, OpenCode on feature addition and bug repair with Nemotron, and Agent Mode on documentation with Nemotron and gpt-oss-20b and on feature addition with gpt-oss-20b.
In uncached tokens, OpenCode instead used the fewest on feature addition and bug repair with DeepSeek, and Agent Mode on documentation and feature addition with GLM.
No iterative arm used the fewest tokens with every LLM and task under either measure.

## VI Conclusion

We presented Mega-Prompt, which assembles the context for a task from a JSON configuration into an inspectable bundle, and compared its Prompt and Agent Modes with OpenCode and pi using four LLMs.

#### A single request for documentation

Prompt Mode produced an accepted document in at least eight of nine documentation runs with every LLM and used the fewest tokens of any arm.
Prompt Mode’s single-request documents were rated about as well as those of Agent Mode, OpenCode, and pi, which took several requests and many more tokens.
This supports sending an assembled bundle as a single request for tasks whose required context can be assembled in advance and whose deliverable is text rather than a tested change, such as documenting a project.
Targeted code changes need only part of the repository and would call for a small, task-specific bundle.
A bundle also records exactly what the LLM was given at the start; what an iterative arm read later appears only in its request log.

#### Code changes in a single reply

On feature and bug tasks, each iterative arm passed most runs with every LLM, whereas almost none of Prompt Mode’s runs passed.
In a single reply, the LLM had to write a unified diff for files it could not edit or test, and almost every diff failed to apply.
With DeepSeek and GLM, 14 of the 16 diffs that applied after recounting passed both checks, so much of the failure lay in producing a patch that applies rather than in the change it proposed.
The iterative arms instead edited the files directly and could run the tests and revise their changes.

#### Agent Mode compared with OpenCode and pi

Agent Mode matched OpenCode and pi in acceptance and quality and made the fewest requests with three of the four LLMs.
With gpt-oss-20b, its fewer requests outweighed their larger size; with prompt caching, it processed about as many tokens anew as OpenCode and pi, except with DeepSeek.

#### Bundle size for code tasks

Every bundle in this study held the repository’s code and documentation, to test whether supplying all the context in advance would reduce the overall token use of an iterative run.
For code tasks it often did not. Re-sending Agent Mode’s starting context made up between about a third and over four-fifths of its transmitted input tokens, and with DeepSeek, GLM, and Nemotron, OpenCode or pi, which started without a bundle, used fewer transmitted tokens than Agent Mode on both code tasks.
Studies of retrieval for code report that context the task does not need can reduce accuracy as well as efficiency [23, 24].
A bundle of the repository’s code and documentation is, however, the simplest configuration rather than the best one; a bundle limited to the files a change concerns could avoid much of this cost, and such bundles were not evaluated here.

#### Prompt caching

Where the serving endpoint cached repeated input, the iterative arms processed up to about seven times Prompt Mode’s tokens anew on each task; with gpt-oss-20b, whose endpoint reported no caching, they processed from five to nearly sixty times as many.
The cost model accounts for the difference. Without caching, every request processes the bundle and the history again, whereas with full caching each request adds only its new history.
The repeated cost of a large bundle therefore falls mainly on endpoints without caching.

#### Future work

Several extensions could follow from this study.
An Agent Mode run with an empty bundle would separate the effect of the bundle from the other differences between the iterative arms, and bundles limited to the files a change concerns would test task-specific context on code tasks.
The quality review could also give the evaluator the repository snapshot with each deliverable.
Each cell could be repeated many times to give stronger numbers.
A repair pass over Prompt Mode’s diff would test whether code changes can be made in a single request at lower cost than the iterative arms.
The study could also include more LLMs and vary reasoning effort and other settings.
It could also extend beyond nine repositories and three task classes to many more repositories and task types.
Mega-Prompt could be evaluated in two stages, in which a cheaper LLM turns a prompt, or the logs of earlier runs, into a bundle and a stronger LLM processes it, extending the separation of localisation and repair in Agentless [9]; whether the tokens saved by a smaller bundle outweigh those spent on building it remains open.
Compaction of the history carried in each request, which grows with every tool call in all iterative arms, could reduce the cost of every iterative arm.

#### Recommendation

Mega-Prompt is best suited to tasks whose required context can be assembled in advance and whose deliverable is text rather than a tested change, such as documentation, sent as a single request: it used several times fewer tokens than the coding agents, and its documents were accepted and rated about as well.
For code changes, Agent Mode matches current coding agents.
