# 原文存档｜RepeatMem: Scope-Aware Retrieval for Scope-Complete Queries in Long-Horizon Agent Memory

> 来源：arXiv 2612.34253（KAIST）　｜　日期：2026-12-21　｜　作者：Seonho An、Min-Soo Kim
> 原文链接：https://arxiv.org/abs/2612.34253
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；已截止于参考文献之前），供与中文译文对照。

---

## Abstract

Long-horizon LLM agents increasingly rely on external memory, yet scope-complete queries remain challenging because omitting evidence within a query-defined scope can change the valid answer.
Existing approaches face a coverage–cost trade-off: full-scan retrieval avoids candidate omission but must repeatedly scan the entire interaction history, whereas cascading retrieval reduces cost but risks irreversibly excluding relevant evidence. Iterative retrieval also cannot reliably detect omissions when the retrieved context provides no indication that relevant evidence is missing.
We introduce RepeatMem, an attachable retrieval module that materializes reusable, query-independent key-to-session access paths as sessions arrive.
At inference time, RepeatMem generates a Boolean selection program based on the given query, derives scope conditions, expands candidates from constituent posting lists, and ranks them using logical distance and key specificity.
The resulting scope-aware ranking is fused with the native agent-memory retrieval result.
Experiments on three long-term memory benchmarks with three agent memory systems show that RepeatMem consistently improves retrieval accuracy and evidence coverage, as well as downstream answer quality, while remaining far more efficient than full-scan retrieval.
Our code is available at this link: [github.com/asmath472/RepeatMem](https://github.com/asmath472/RepeatMem).

## 1 Introduction

As LLM-based agents become increasingly sophisticated, they are widely adopted for complex long-horizon tasks, such as business decision-making Lee et al. (2024); Drouin et al. (2024); Boisvert et al. (2024) or scientific research Lu et al. (2026); Asai et al. (2026).
However, such tasks fundamentally require reasoning over long contexts, which current agents still struggle to handle due to context length limits Wu et al. (2025); Tavakoli et al. (2026).
To address this, several studies have suggested an external agent memory layer (AML) that allows agents to continuously remember and use past information beyond context length limits 
Hu et al. (2025); Xu et al. (2025); Chhikara et al. (2025); Fang et al. (2026); Liu et al. (2026).

Despite recent advances in agent memory, answering what we call scope-complete queries (SCQs) remains an open challenge.
SCQs are queries that require complete recall of all relevant information within a query-defined scope, as commonly encountered in aggregation and knowledge updates.
In long-horizon agent settings, where new observations continuously arrive in sessions, the evidence required by a query can be scattered across many sessions.
Resolving them thus demands complete session-level recall.

However, achieving such completeness creates two fundamental challenges for memory retrieval: (C1) omitting even a single relevant piece of information can lead to an incorrect answer, and (C2) the retrieved content alone cannot logically reveal whether additional relevant information has been omitted.
Figure 1 illustrates both challenges: retrieving sessions s_{1} and s_{2} while missing s_{4} yields an incorrect answer (i.e., C1), yet s_{1},s_{2} provide no evidence that session s_{4} was omitted (i.e., C2).

Figure 1:
An SCQ under three memory retrieval approaches.
s_{i} denotes a session.
Orange-shaded s_{i} are relevant to q , and unshaded s_{i} are irrelevant.
Exp, PA and PB mean Experiments, Project Atlas and Project Borealis, respectively.

Existing retrieval methods broadly fall into two categories.
The first is full-scan search, where a heavyweight retriever examines every observed session Chan et al. (2025).
This avoids candidate omission but incurs prohibitive cost by repeatedly scanning the entire sessions for every query.

The second is cascading search Nogueira and Cho (2019); Pradeep et al. (2021), where an AML stores or transforms observed sessions into memory, a lightweight retriever selects candidates, and a more expensive retriever processes only this subset.
This substantially reduces cost, but any session omitted from the initial candidate set becomes inaccessible to subsequent stages.
For example, if the lightweight retriever in Figure 1 (b) retrieves only s_{1} through s_{3} , the session s_{4} can never be recovered by the heavy retrieval.
Recent work tries to improve recall through iterative or agentic retrieval, where the system conducts additional searches based on the intermediate results Yao et al. (2023); Trivedi et al. (2023); Ji et al. (2026).
However, iteration does not resolve C2: if omitted evidence leaves no trace in the retrieved documents, the system cannot know that another search is necessary.

This motivates a third design point: materializing reusable access paths for scope resolution before the query arrives.
Instead of repeatedly scanning the full interaction history at query time, the system can analyze incoming sessions once and construct reusable access paths over recurring scope anchors, such as entities.
At query time, the query-defined scope can then be resolved over these materialized access paths, providing an explicit scope signal without revisiting all sessions.

Based on this idea, we propose RepeatMem, an attachable module for cost-efficient SCQ retrieval.
RepeatMem maintains a materialized scope index \mathcal{I}_{t} and operates in two stages: (1) memory update, which constructs \mathcal{I}_{t} , and (2) memory retrieval, which resolves the query-defined scope over \mathcal{I}_{t} .
Here, \mathcal{I}_{t} maps scope anchors as keys to their corresponding sessions.
During memory update, RepeatMem extracts keys from each observed session s_{i} and stores key–session relationships in \mathcal{I}_{t} .
For example, in Figure 1 (c), RepeatMem extracts the keys \{\texttt{Exp},\texttt{PB}\} from s_{5} and adds s_{5} to both entries.

During memory retrieval, an LLM first compiles the natural language query into Python-like code expressing the target scope constraints. RepeatMem then parses this code via an abstract syntax tree (AST) into a Boolean selection program Schütze et al. (2008) and evaluates it over \mathcal{I}_{t} to rank candidate sessions by how closely they satisfy the program.
For example, in Figure 1, because the natural language query requires sessions matching both Exp and PA but not PB, the LLM compiles the query into key(Exp) and key(PA) and not key(PB), and RepeatMem ranks s_{1} , s_{4} , and s_{2} from the index \mathcal{I}_{t} .
Finally, RepeatMem uses this scope-aware ranking to denoise the existing agent memory method’s scope-independent results.

We evaluate the retrieval process of RepeatMem across three agent memory benchmarks, LongMemEval, BEAM and MemBench Wu et al. (2025); Tavakoli et al. (2026); Tan et al. (2025) using three state-of-the-art agent memory systems, Mem0, A-Mem and LightMem Chhikara et al. (2025); Xu et al. (2025); Fang et al. (2026).
Across all nine benchmark–baseline combinations, augmenting the native system with RepeatMem consistently improves both Recall@10 and nDCG@10.
More importantly, the proportion of queries for which all evidence sessions required to answer the query are retrieved increases by 2.0 – 62.2 points in eight of the nine settings.
These results show that RepeatMem can effectively recover missing evidence in challenging settings where explicit information distributed across multiple sessions must be collectively retrieved and reconciled.

## 2 Background

### 2.1 Scope-complete Query

Given observed sessions S_{t}=\{s_{1},\cdots,s_{t}\} and a query q , let (q,S_{t})\vdash a denote that a is the unique valid answer to q over S_{t} .
Let S_{q}\subseteq S_{t} denote the set of oracle sessions for a given q .
We define a scope-complete query as follows:

###### Definition 1 (Scope-Complete Query)

A query q is a scope-complete query on S_{t}
iff there exists a proper subset
S_{\mathrm{sub} }\subsetneq S_{q} such that

|  | (q,S_{q})\vdash a,\quad(q,S_{\mathrm{sub} })\vdash b,\quad a\neq b |

That is, omitting sessions within the query-defined scope can result in a different valid answer.
Typical examples of SCQs include aggregation queries, such as the query in Figure 1, and knowledge-update queries Maharana et al. (2024); Wu et al. (2025); Tavakoli et al. (2026); Tan et al. (2025).
To distinguish retrieved sessions from oracle sessions, let \hat{S}_{q} denote an AML’s estimate (i.e., the retrieved session set) of S_{q} for a given query q .
Our goal is to cost-efficiently retrieve \hat{S}_{q} as close as possible to S_{q} , thereby supporting reliable answers to SCQs.

We exclude the case S_{q}=\emptyset , meaning that the observed sessions contain no evidence sufficient to answer the query  Maharana et al. (2024); Wu et al. (2025).
Although retrieved results alone cannot establish the absence of relevant sessions, such cases do not satisfy Definition 1 and therefore fall outside the scope of this work.

### 2.2 Agent Memory Layer

As illustrated in Figure 2, an agent continuously interacts with its environment and observes a sequence of sessions [s_{1},\cdots,s_{t}] .
An agent memory layer, or an AML for short, supports at least two basic operations: U for memory update and R for memory retrieval Hu et al. (2025); Du (2026).

Figure 2: Overview of the agent memory layer for SCQs and its update and retrieval operators.

Given a newly observed session s_{t} , the update operator U updates the memory state as M_{t}=\mathrm{Update}(M_{t-1},s_{t}) , where M_{t}=\{(m_{i},P_{i})\} denotes the set of memory entries after processing s_{t} . Here, m_{i} represents the constructed memory content, and P_{i}\subseteq S_{t} denotes its source sessions.
Given a query q , the retrieval operator R accesses the memory M_{t} and retrieves a subset of memory entries, \hat{M}_{q}\subseteq M_{t} .

##### AML in SCQs

An AML may construct a memory state M_{t} from S_{t} so that evidence distributed across S_{q} is consolidated into fewer memory entries, potentially reducing evidence omission during retrieval for SCQs.
Thus, appropriately constructing M_{t} can itself improve agent-memory performance.
However, such a consolidation process may itself lose information from S_{t} , and therefore cannot guarantee preservation of all evidence required by C1.
Accordingly, in this work, AML retrieval is evaluated at the session level.
When an AML retrieves \hat{M}_{q} , we map it back to the corresponding source sessions for evaluation.
Such source-memory connection is also maintained in many agent memory systems to connect derived memories or semantic artifacts back to their original interactions Wu et al. (2025); Rasmussen et al. (2025).
Thus, the retrieval operator \mathrm{Retrieve}(\cdot) is defined as: \hat{S}_{q}=\mathrm{Retrieve}(q,M_{t})=\cup_{(m_{i},P_{i})\in\hat{M}_{q} }P_{i}

### 2.3 Related Work

Agent memory enables LLM agents to reuse information from past interactions s_{i} beyond their context windows.
Existing methods construct memory content m_{i} from each session s_{t} and mainly differ in how they integrate it into M_{t-1} :
(1) Mem0 compares m_{i} with existing memories \{m_{j}\} to decide whether to add, update, or delete them Chhikara et al. (2025);
(2) A-Mem links m_{i} to related memories \{m_{j}\}  Xu et al. (2025); and
(3) LightMem uses an LLM to update semantically similar memories \{m_{j}\}  Fang et al. (2026).

These methods support temporal reasoning and knowledge updates by constructing and revising M_{t} .
However, as discussed in Section 2.2, \hat{M}_{q} alone cannot reveal whether evidence has been omitted even in such construction, leaving SCQs challenging.

## 3 Methods

RepeatMem aims to retrieve complete evidence for SCQs without scanning S_{t} at query time.
To this end, RepeatMem shifts scope resolution from query time to write time: it analyzes each session once as it arrives and materializes access paths, over which query-defined scopes are resolved.
RepeatMem attaches to an existing AML without modifying M_{t} , through two operations:
(1) Memory Update (§3.1), which builds a materialized scope index \mathcal{I}_{t} , and (2) Memory Retrieval (§3.2), which resolves the scope of q over \mathcal{I}_{t} and fuses it with \hat{S}_{q} .

### 3.1 Memory Update

RepeatMem builds \mathcal{I}_{t} by mapping each key e to its posting list L(e) ,
the sessions containing e .
Each posting list serves as an access path: during retrieval, the query-defined scope is expressed as a composition of set operations over posting lists (§3.2).
Thus, a session is reachable by any query referencing one of its keys, regardless of its similarity rank.

Specifically, given a newly observed session s_{t} and the previous index \mathcal{I}_{t-1} , a key generator G(s_{t}) extracts short phrases that may serve as retrieval anchors, including named entities, projects, objects, actions, preferences, dates, and technical concepts.
RepeatMem then updates the corresponding session lists with s_{t} to produce \mathcal{I}_{t} .
Algorithm 1 summarizes this process.

Algorithm 1 RepeatMem Memory Update

1: Newly observed session s\_{t} , index \mathcal{I}\_{t-1} 2: Key generator G(\cdot)
3: Updated index \mathcal{I}\_{t}
4: \mathcal{I}\_{t}\leftarrow\mathcal{I}\_{t-1} ;
5: for e\in G(s\_{t}) do \triangleright Extract retrieval keys
6: if e occurs in s\_{t} then
7: if e\notin\mathcal{I}\_{t} then
8: L(e)\leftarrow\emptyset ;
9: L(e)\leftarrow L(e)\cup\{s\_{t}\} ;
10: return \mathcal{I}\_{t}=\left\{(e,L(e))\;\middle|\;L(e)\neq\emptyset\right\} ;

RepeatMem processes each session once on arrival, so constructing \mathcal{I}_{t} grows linearly with the number of sessions.
Because it depends only on s_{t} and \mathcal{I}_{t-1} , it runs in parallel with the AML update.

### 3.2 Memory Retrieval

Given a query q , the native retrieval result \hat{S}_{q} , and the index \mathcal{I}_{t} , RepeatMem returns a refined session ranking \hat{S}_{q} through three steps: (1) query compilation; (2) posting inference; and (3) denoising.
We detail this in Algorithm 2.

#### 3.2.1 Query Compilation

In this step, RepeatMem represents the scope of q as a Boolean selection program \pi_{q} : a Boolean formula over index keys whose value is a set of sessions, computed by set operations over posting lists.
Thus, every indexed session within the scope is reachable, including sessions that a cascading method might miss (e.g., s_{4} in Figure 1 (c)).
\mathrm{LLMCompile}(q,\mathcal{I}_{t}) generates \pi_{q} by examining all keys in \mathcal{I}_{t} .
The abstract grammar of \pi_{q} is defined as follows:

|  | \displaystyle\pi:={} | \displaystyle\mathrm{key}(e)\mid\pi\wedge\pi\mid\pi\vee\pi\mid\neg\pi\mid\emptyset |  | (1) |

The operators \wedge , \vee , and \neg represent conjunction, disjunction, and negation, respectively.
For example, \pi_{q}=\mathrm{key}(\texttt{PA})\vee\mathrm{key}(\texttt{PB}) selects sessions that contain at least one of the keys PA and PB.

##### Query Compilation and AST Parsing

To facilitate code generation by the LLM and ensure conformance to the grammar in Eq. 1, \mathrm{LLMCompile}(q,\mathcal{I}_{t}) first generates a Python-like expression using a restricted surface syntax.
As \mathrm{LLMCompile} takes only the indexed keys,
resolving the scope does not require revisiting S_{t} at query time.
RepeatMem then parses the expression into an AST and maps only predefined AST patterns to the corresponding constructs in Equation 1.
Expressions outside this restricted language are rejected, and the LLM is prompted once to repair invalid expressions.
We provide the complete parsing and validation rules in Appendix A.2.

For example, consider the natural language query in Figure 1:
How many experiments did the agent process for Project Atlas but not for Project Borealis?
From the index \mathcal{I}_{t} , \mathrm{LLMCompile}(q,\mathcal{I}_{t}) identifies the relevant keys Exp, PA, and PB, and formulates the target scope constraints as the following Python-like expression:

⬇

key("Exp") and key("PA") and not key("PB")

The AST parser
deterministically maps the AST nodes to the formal selection program:
\pi_{q}=\mathrm{key}(\texttt{Exp})\wedge\mathrm{key}(\texttt{PA})\wedge\neg\mathrm{key}(\texttt{PB}) .

#### 3.2.2 Posting Inference

In this step, RepeatMem uses the Boolean selection program \pi_{q} to retrieve \hat{S}_{\text{rep} } , sessions relevant to the query-defined scope.
Specifically, posting inference consists of two stages.
First, Solving \pi_{q} identifies the conditions under which \pi_{q} is satisfied and retrieves candidate sessions through the corresponding posting lists.
Second, Logic Ranking ranks these candidates by their logical distance to the nearest satisfying condition, retaining partial matches since the evidence required by a query may be distributed across multiple sessions.

##### Solving \pi_{q}

The grammar in Eq. 1 defines a finite propositional formula over indexed keys.
Thus, the satisfiability of a compiled program \pi_{q} is decidable Cook (1971).
RepeatMem represents such satisfying conditions of \pi_{q} as a set of truth cubes \mathcal{T}_{q} .
Each truth cube \tau_{j}=(A_{j},F_{j}) consists of a set of required keys A_{j} and a set of forbidden keys F_{j} .
For example, the query in Figure 1 yields the truth cube
(\{\texttt{Exp,PA}\},\{\texttt{PB}\}) ,
indicating that Experiment and Project Atlas must be present while Project Borealis must be absent.

##### Logic Ranking

Let E_{q} denote the keys in \pi_{q} , and
K_{q}(s)=\{e\in E_{q}\mid s\in L(e)\} the keys observed in session s .
Given \mathcal{T}_{q} , we define the logical distance as minimum Hamming distance Dalal (1988) from s to any satisfying assignment
of \pi_{q} :

|  | \displaystyle d(s,q)\!=\!\min_{(A_{j},F_{j})\in\mathcal{T}_{q} }\!\!\left(\|A_{j}\setminus K_{q}(s)\|\!+\!\|F_{j}\cap K_{q}(s)\|\right) |

The distance d(s,q) measures the minimum number of required or forbidden key conditions violated by a session.
Ties are resolved by the IDF sum of matched required keys:

|  | \displaystyle h(s,q)=\sum_{e\in E_{q}^{+}\cap K_{q}(s)}\left(\log\frac{\|S_{t}\|+1}{\|L(e)\|+1}+1\right) |

where E_{q}^{+}=\bigcup_{(A_{j},F_{j})\in\mathcal{T}_{q} }A_{j} .
The score h(s,q) calculates the IDF score over required keys.
For example, in Figure 1 (c), s_{1} and s_{4} are ranked first because they satisfy the truth cube and thus have d(s_{i},q)=0 , followed by s_{2} , which lacks the key Exp and therefore has d(s_{2},q)=1 .

Algorithm 2 RepeatMem Memory Retrieval

1: Query q , retrieved sessions \hat{S}\_{q} , index \mathcal{I}\_{t} .
2: Retrieved sessions \hat{S}\_{q}
3: \pi\_{q}\leftarrow\textsc{LLMCompile}(q,\mathcal{I}\_{t}) ; \triangleright Query comp.
4: \mathcal{T}\_{q}\leftarrow\textsc{TruthCubes}(\pi\_{q}) ; \triangleright SAT solving
5: C\leftarrow\emptyset ; S\leftarrow\bigcup\_{e\in\mathcal{I}\_{t} }L(e) \triangleright Indexed sessions
6: for (A\_{j},F\_{j})\in\mathcal{T}\_{q} do
7: if A\_{j}\neq\emptyset then
8: C\leftarrow C\cup\bigcup\_{e\in A\_{j} }L(e) ;
9: else
10: C\leftarrow C\cup\left(S\setminus\bigcup\_{e\in F\_{j} }L(e)\right) ;
11: \hat{S}\_{\mathrm{rep} }\leftarrow[\,] ;
12: for s\in C do
13: compute d(s,q) and h(s,q) ;
14: Append( \hat{S}\_{\mathrm{rep} },s );
15: Sort \hat{S}\_{\mathrm{rep} } by (d,-h) ; \triangleright Sort by Hamming dist., tie-break by IDF
16: \hat{S}\_{q}\leftarrow\mathrm{Denoise}(\hat{S}\_{q},\hat{S}\_{\mathrm{rep} }) \triangleright Denoising
17: return \hat{S}\_{\mathrm{q} } ;

#### 3.2.3 Denoising

The native AML ranking can be noisy with respect to the query-defined scope: semantically similar
sessions may rank highly without contributing to scope coverage.
RepeatMem therefore fuses its scope-aware ranking \hat{S}_{\mathrm{rep} } with the given native ranking \hat{S}_{q} via rank fusion.
Because fusion operates over the union of both rankings, it promotes in-scope sessions and introduces
sessions absent from the native result, reducing scope-level noise while retaining the native relevance signal.
For example, s_{4} , missing from the native result [s_{1},s_{2}] in Figure 1 (b–c),
enters the final result through \hat{S}_{\mathrm{rep} } .

## 4 Experimental Evaluation

### 4.1 Baselines

We evaluate RepeatMem on three AMLs:
LightMem Fang et al. (2026), A-Mem Xu et al. (2025), and Mem0 Chhikara et al. (2025) using the MemoryData framework Zhou et al. (2026); and full-scan retrieval method.
For each memory, we compare its native retrieval against the same AML augmented with RepeatMem.
We use each method’s native memory construction and retrieval pipeline, and map \hat{M}_{q} back to their source sessions P_{i} before evaluation, as we discussed in Section 2.2.
For RepeatMem and full-scan, we only use user messages as observed sessions, and the native AMLs follow their input protocols.
The compiled query program is cached and reused across AMLs to ensure identical RepeatMem retrieval signals.
For downstream generation, we use the top five retrieved sessions.

##### Models

RepeatMem uses gpt-5-mini for both key generation G(s_{t}) and query compilation \textsc{LLMCompile}(q,\mathcal{I}_{t}) ; full-scan uses gpt-5-mini; AMLs use gpt-5-nano as the LLM with minimal reasoning effort.
Unless otherwise specified, we use text-embedding-3-small as the embedding model.
Prompts for RepeatMem and full-scan are detailed in Appendix A.6.
We also discuss the impact of different backbone models on RepeatMem in Appendix A.3.
For the computation time analysis in Section 5.2, we use Qwen2.5-3B-Instruct with two NVIDIA A100 80GB GPUs as the LLM, and bge-m3 with a single NVIDIA A100 80GB GPU as the embedding model, respectively.
For the downstream generation experiments, we use gpt-5-nano as a generative LLM and the specific prompt detailed in Appendix A.7.
RepeatMem candidates are fused with native retrieval using RRF Cormack et al. (2009).
We discuss alternative fusion methods in Appendix A.1.

### 4.2 Datasets

We evaluate RepeatMem on three long-term memory benchmarks, summarized in Table 1.
For LongMemEval Wu et al. (2025), we use all 500 questions from the cleaned LongMemEval-S split, treating each original session as a retrieval document; each query has one to six oracle documents.
For BEAM Tavakoli et al. (2026), we use the 100K-scale benchmark containing 20 conversations and 400 questions, where each adjacent user–assistant turn pair forms a retrieval document; 45 queries without predefined oracle sessions are excluded from retrieval evaluation.
For further evaluation on SCQs, we use the aggregative slice of the FirstAgent view in MemBench Tan et al. (2025), covering the roles and events branches (yielding 1,000 questions).
Each memory step is treated as a retrieval document, and target steps are mapped to their source documents.
For computation time experiments, we conduct open-model experiments on the LongMemEval dataset.

Table 1: Statistics of the retrieval evaluation datasets.

| Statistics | LongMemEval | BEAM | MemBench |
| # of Corpora \mathcal{S} | 500 | 20 | 1,000 |
| # of Queries | 500 | 355 | 1,000 |
| Avg. # of oracle s_{t} | 1.9 | 2.4 | 9.0 |
| # of total s_{t} | 23,854 | 2,866 | 136,596 |

### 4.3 Evaluation Metrics

We evaluate retrieval using Recall@10 and nDCG@10.
We additionally report full coverage, which measures whether all oracle documents are retrieved:
\mathrm{FC@k}(q)=\mathbbm{1}[S_{q}\subseteq\mathrm{Topk}(\hat{S}_{q})] .

To avoid giving RepeatMem additional output slots when a native retriever returns fewer than ten sessions, the final budget for query q is determined as B_{q}\!=\!\min(10,\!|\hat{S}_{q}^{\mathrm{native} }|) .
To distinguish each method’s output, we denote \hat{S}_{q}^{X} as the sessions retrieved for q by method X .

For the generation experiment, we employ LLM-as-a-Judge using OpenAI’s gpt-5-mini model. The detailed evaluation prompt is in Appendix A.7.
To eliminate positional bias, we run the baseline and the RepeatMem-attached baseline twice by swapping their positions, and report the results.

## 5 Results and Discussions

### 5.1 Scope-Complete Retrieval Effectiveness

Table 2 reports retrieval performance when RepeatMem is attached to three agent memory systems across three benchmarks.
We additionally report full-scan retrieval as a reference that removes candidate omission by examining the entire sessions.

Table 2: Retrieval performance (%) on three agent memory datasets. Bold indicates improvements over the corresponding baseline. R@k denotes Recall@k.

| Method | LongMemEval | BEAM | MemBench |
| R@10 | nDCG@10 | FC@10 | R@10 | nDCG@10 | FC@10 | R@10 | nDCG@10 | FC@10 |
| Full-scan |
| Full-Scan | 96.3 | 91.8 | 93.0 | 61.9 | 45.7 | 50.1 | 51.0 | 57.5 | 6.7 |
| Cascading |
| Mem0 Chhikara et al. (2025) | 31.6 | 27.4 | 17.8 | 15.4 | 13.8 | 6.8 | 8.3 | 11.0 | 0.0 |
| + RepeatMem (ours) | 90.3 | 71.6 | 80.0 | 45.6 | 32.3 | 28.7 | 31.6 | 34.1 | 0.0 |
| A-Mem Xu et al. (2025) | 87.7 | 78.2 | 80.2 | 55.4 | 45.1 | 40.6 | 45.2 | 48.8 | 5.4 |
| + RepeatMem (ours) | 95.8 | 92.8 | 91.6 | 60.6 | 49.9 | 47.9 | 56.1 | 60.5 | 12.4 |
| LightMem Fang et al. (2026) | 96.4 | 91.0 | 93.4 | 62.7 | 50.9 | 50.1 | 62.0 | 65.0 | 21.7 |
| + RepeatMem (ours) | 98.4 | 95.6 | 96.8 | 63.7 | 51.5 | 52.1 | 66.9 | 70.9 | 27.1 |

We first evaluate FC@10, which measures whether all evidence required by a scope-complete query is retrieved.
RepeatMem improves FC@10 in eight of the nine benchmark–baseline combinations.
Specifically, it improves FC@10 across LongMemEval, BEAM, and MemBench by an average of 13.4 percentage points.
These results show that RepeatMem more frequently recovers the complete evidence set required by SCQs across different native AMLs.
Notably, in terms of nDCG@10, RepeatMem-augmented A-Mem and LightMem outperform full-scan on all three benchmarks, showing that exhaustive access alone does not ensure accurate ranking.

RepeatMem also improves conventional retrieval metrics.
Recall@10 and nDCG@10 increase in all nine benchmark–baseline combinations, with average gains of 16.0 and 14.2 percentage points, respectively.
These results show that improving scope completeness does not trade off conventional ranking quality; the scope-aware signal consistently complements native AMLs.

### 5.2 Cost Analysis

To evaluate the computational efficiency of our approach, we conduct two cost analyses: (1) computation time and (2) storage overhead.

##### Computation Time

Table 3 reports the construction and inference time of RepeatMem and the four baselines.
Cascading methods are fastest at 0.02 – 0.12 seconds per query, but they operate over a restricted candidate set: once an in-scope memory is omitted, later stages cannot recover it, leaving many SCQs with incomplete evidence (Table 2).
Full-scan removes this bottleneck by scanning all of S_{t} , but incurs a prohibitive time of 13.1 seconds per query.

Table 3:
Efficiency comparison. Construction time is per corpus; inference time is per query.
For measuring inference time, we exclude failed runs.

| Method | Construction Time | Inference Time |
| Full-Scan | 0.0 sec | 13.1 sec |
| Mem0 | 309.7 sec | 0.12 sec |
| A-Mem | 155.7 sec | 0.02 sec |
| LightMem | 4.4 sec | 0.07 sec |
| RepeatMem (ours) | 8.0 sec | 1.2 sec |

RepeatMem reduces this cost to 1.2 seconds per query, providing a 10.9 \times speedup over full-scan.
It achieves this by paying a one-time construction cost of 8.0 seconds per corpus to materialize reusable scope-access paths, instead of repeatedly performing semantic full scans for each query.

Notably, A-Mem and Mem0 incur heavy write-time costs ( 155.7 and 309.7 seconds per corpus, 19.5 and 38.7 \times higher than RepeatMem) by agentically reorganizing M_{t} during construction.
Yet, despite this overhead, their native retrieval still fails to reliably recover complete SCQ evidence (Table 2).
This empirically supports the two design directions in Section 2.2: sophisticated construction of M_{t} alone cannot resolve SCQs, whereas directly resolving S_{q} at retrieval time achieves higher coverage at lower cost.

##### Storage

Next, we evaluate the storage overhead across memory approaches.
Table 4 shows the average per-corpus storage, measuring \mathcal{I}_{t} for RepeatMem and M_{t} for the baselines.
RepeatMem maintains a remarkably compact storage ( 0.26 – 0.46  MB per corpus), achieving the lowest average storage across three benchmarks.
This shows that materializing key-to-session access paths yields substantial completeness gains without incurring prohibitive index storage overhead.

Table 4: Average memory index storage (MB) per corpus across three benchmarks.
Bold and underline denote best and second-best results.

| Method | LongMemEval | BEAM | MemBench | Avg. |
| Mem0 | 3.01 | 2.16 | 1.23 | 2.13 |
| A-Mem | 0.58 | 0.86 | 0.25 | 0.56 |
| LightMem | 0.85 | 2.84 | 2.26 | 1.98 |
| RepeatMem (ours) | 0.43 | 0.46 | 0.26 | 0.38 |

### 5.3 Downstream Answering Performance

Table 5 reports the downstream generation win rate when RepeatMem is attached to existing memory systems.
Across all evaluated settings, RepeatMem consistently outperforms the native baselines, achieving win rate greater than 50% with an average of 54.8%.
This demonstrates that our scope-complete retrieval improvements translate into more reliable downstream answering, confirming that accurate scope resolution strengthens overall agent memory capability.

Table 5: Win rate of RepeatMem attached to baselines across three benchmarks.

| Methods | LongMemEval | BEAM | MemBench |
| Mem0 | 65.7% | 56.5% | 51.2% |
| A-Mem | 57.0% | 56.9% | 50.5% |
| LightMem | 53.7% | 51.3% | 50.4% |

### 5.4 Analysis of Retrieval Improvements

##### Effectiveness of the Materialized Scope Index

To examine the contributions of the materialized scope index and LLM-based key selection separately, we evaluate an additional baseline, Index-only.
This baseline uses the same index as RepeatMem but selects the same number of keys using an embedding model and ranks sessions by IDF.
Table 6 shows that Index-only improves native retrieval in eight of the nine settings, although its gains remain smaller than those of RepeatMem.
These results suggest that the materialized scope index improves retrieval on its own, while RepeatMem’s query processing provides further gains.

Table 6: The nDCG@10 (%) of AMLs with Index-only across three benchmarks.
Underline indicates gains over native baseline, but below RepeatMem.

| Methods | LongMemEval | BEAM | MemBench |
| Mem0 | 68.3 | 30.7 | 32.9 |
| A-Mem | 90.0 | 47.5 | 59.1 |
| LightMem | 93.9 | 49.2 | 68.0 |

##### Effectiveness of Hamming Distance

We next examine how the compiled query should be executed to retrieve evidence distributed across sessions.
Strict execution retrieves only sessions satisfying a truth cube, while Hamming-based execution also considers partial matches.
As shown in Table 7, Hamming increases nDCG@10 from 51.1% to 58.6% and FC@10 from 28.1% to 35.4%, even without IDF.
Adding IDF further improves nDCG@10 to 61.4%.
These results suggest that preserving partial matches helps recover evidence distributed across sessions, which strict execution may exclude.

Table 7:
Ablation of compiled-query execution.
We report RepeatMem alone, averaged over queries and then over the three benchmarks.

| Policies | Recall@10 | nDCG@10 | FC@10 |
| Strict w/o IDF | 50.0 | 51.1 | 28.1 |
| Strict w/ IDF | 51.4 | 53.9 | 28.2 |
| Hamming w/o IDF | 58.2 | 58.6 | 35.4 |
| Hamming w/ IDF (ours) | 59.4 | 61.4 | 35.4 |

##### RepeatMem versus Lexical Search

Having examined these components, we further investigate whether similar improvements can be achieved using conventional lexical retrieval.
We compare RepeatMem with BM25 Robertson and Zaragoza (2009) and fuse BM25 results with native memory retrievers using the same RRF method.
Table 8 shows that BM25 is competitive with RepeatMem on BEAM, but RepeatMem achieves higher nDCG@10 on LongMemEval and substantially higher performance on MemBench.
Moreover, combining BM25 with RepeatMem further improves performance on BEAM and LongMemEval, suggesting that their retrieval signals are complementary.

Table 8: The average nDCG@10 (%) values across three benchmarks. +BM25 denotes RRF fusion with BM25.

| Methods | LongMemEval | BEAM | MemBench |
| BM25 | 84.3 | 47.1 | 31.2 |
| RepeatMem | 86.2 | 39.5 | 58.5 |
| Mem0+BM25 | 50.1 | 30.4 | 23.3 |
| A-Mem+BM25 | 86.6 | 49.6 | 48.8 |
| LightMem+BM25 | 92.1 | 51.1 | 57.2 |
| RepeatMem+BM25 | 94.0 | 49.5 | 55.5 |

To examine how effectively each method recovers missing evidence, we measure the new-gold ratio r for each query q , defined as follows:

|  | r(q):=\frac{\|(\hat{S}_{\text{q} }^{\text{RepeatMem} }\setminus\hat{S}_{q}^{\text{native} })\cap S_{q}\|}{\|(\hat{S}_{\text{q} }^{\text{RepeatMem} }\setminus\hat{S}_{q}^{\text{native} })\|} |

As shown in Table 9, RepeatMem achieves a 2.6–29.5 \times higher new-gold ratio than BM25 across all nine settings.
Lexical retrieval may introduce sessions sharing surface terms with the query without satisfying its scope.
RepeatMem instead derives candidates from the query-defined composition of indexed keys, recovering previously missed evidence more selectively.
These results indicate that RepeatMem’s improvements cannot be explained solely by adding lexical retrieval.

Table 9: The new-gold ratio (%) of BM25 and RepeatMem (R.M.) across three benchmarks.

| Methods | LongMemEval | BEAM | MemBench |
| BM25 | R.M. | BM25 | R.M. | BM25 | R.M. |
| Mem0 | 5.6 | 72.5 | 4.4 | 11.3 | 25.4 | 67.0 |
| A-Mem | 0.4 | 11.8 | 1.4 | 4.0 | 15.7 | 58.0 |
| LightMem | 0.1 | 1.2 | 1.3 | 3.6 | 10.6 | 41.8 |

## 6 Conclusion

We presented RepeatMem, an attachable retrieval module for scope-complete queries in long-horizon agent memory.
To solve scope-complete queries, RepeatMem maintains predefined materialized access paths over sessions, programs the scope using these paths, and then uses the retrieved scope results to denoise the native session ranking.
Across three benchmarks and three memory systems, RepeatMem improves Recall@10 and nDCG@10 in all nine evaluated settings, yielding average gains of 16.0 and 14.2 percentage points, respectively.
RepeatMem also improves FC@10 in eight of nine settings, with gains of up to 62.2 percentage points.
Moreover, our retrieval improvements are effective for downstream answering, demonstrating win rates of 50.4% to 65.7% in LLM-as-a-Judge evaluations.
These results suggest that resolving scope at write time is a practical path toward complete evidence retrieval in long-horizon agent memory.

## Limitations

RepeatMem currently compiles queries into Boolean combinations of indexed keys.
This representation captures many entity-, attribute-, and exclusion-based scopes, but does not directly express richer predicates such as ordering, numerical comparison, or relational constraints.
Extending the scope language could be a future work.

## Ethical Considerations

RepeatMem is designed to improve retrieval from long-term agent contexts, which may contain personal or sensitive information in real-world deployments.
Because RepeatMem materializes key-to-session associations and connects information distributed across multiple sessions, it may make sensitive information easier to identify or infer by linking otherwise fragmented memory contents.
This increased accessibility could amplify privacy risks if the underlying memory is not properly protected.
Therefore, RepeatMem should inherit the access-control, retention, and deletion policies of the host memory system.
We checked the licenses of artifacts used in this work.
In particular, to ensure compliance with the licensing terms of the MemoryData framework, our released code specifies MemoryData as an external dependency to be installed separately.
Additionally, parts of the codebase were implemented with assistance from generative AI and checked by the authors.
