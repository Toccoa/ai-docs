# 原文存档｜DUNE: Keeping Derived Memories Consistent with Changing Facts

> 来源：arXiv 2612.03740　｜　日期：2026-12-02
> 原文链接：https://arxiv.org/abs/2612.03740
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Research on long-term memory for agents increasingly studies how to replace an
obsolete fact with its updated value. However, this overlooks a deeper problem, that
is, updating a single stored fact can invalidate downstream conclusions, answers,
or plans derived from it, even when their revised values are never explicitly stated.
Drawing an analogy to materialized views and incremental view maintenance in
databases, we define such downstream conclusions as derived memories. Derived
memory maintenance requires revising the source evidence and any downstream
derived memories whose validity or value depends on it. Based on this, we
introduce DRM-bench, a collection of 3,200 two-session scenarios for evaluating
derived memory maintenance across semantic, episodic, and procedural memory.
To address this problem, we propose DUNE (Derived memory Updating through
Networked Evidence), which maps evidence to nodes and dependencies to edges,
then propagates source updates over the resulting graph. DUNE achieves the best
source update (84.8%), and derived update (73.6%) among the tested methods on
DRM-bench, and improves averaged F1, LLM Judge, SourceUpdate accuracy, and
DerivedUpdate accuracy by 9.6, 14.8, 22.2, and 22.5 points, respectively.

### 1 Introduction

Long-term memory allows language-model agents to carry user facts, past events, and task knowledge across sessions, which has motivated privious work about memory systems and benchmarks for long-term conversational and system memory (Park et al., 2023; Wang et al., 2023a; Maharana et al., 2024; Tan et al., 2025a).
As the external state changes, researchers have also begun to study about updating stored information.
Memory systems such as A-MEM and MemoryBank allow new evidence to reorganize or revise earlier evidence (Zhong et al., 2024; Xu et al., 2025; Sun et al., 2026).
Despite this progress, memory maintenance still focuses on the individual evidence being revised or removed.

However, stored evidence may already have produced an answer that was written back to memory.
Such downstream conclusions can remain stale after the source has been corrected.
Consider an assistant that stores a meeting at 16:00 (E1) and a 45-minute journey (E2), as in Figure 1.
In Session 1, it answers that the user should leave at 15:15, and the memory module writes this answer back as E3.
In Session 2, the user moves the meeting 30 minutes earlier; E1 is updated to 15:30, while E3 remains unchanged.
In (a), an LLM without an external memory module can recompute the answer from E1 and E2 and return 14:45.
A memory-augmented agent may instead retrieve E3 because it directly matches the question, thereby repeating the stale answer 15:15 in(b).

Figure 1: Running example. Session 1 produces a written-back answer E3 from E1 and E2; Session 2 supplies an update U that supersedes the old E1 but does not directly revise E3.

To resolve the problem, we define stored evidence whose validity or value depends on other evidence as a derived memory,
and a direct observation, event, or state serves as source evidence.
By analogy with materialized-view maintenance in databases (Gupta and Mumick, 1995), we call the task derived memory maintenance (DMM).
Unlike replacing an isolated piece of evidence, DMM requires tracing and revising the downstream consequences of an update,
which presents three main challenges.
First, existing benchmarks cover long conversations and direct knowledge updates (Maharana et al., 2024; Wu et al., 2024; Wei et al., 2025; Xu et al., 2026), but none is designed specifically to test whether a system can identify and repair derived memories affected by a source update.
Second, dependencies among stored statements are often implicit and cannot be reliably recovered from surface similarity alone.
Third, the appropriate scope of each update is difficult to determine.
A system must decide how broadly and how deeply its effects should propagate, while avoiding both missed downstream consequences and unnecessary changes to unrelated evidence.

We introduce DRM-Bench as an evaluation with 3,200 two-session scenarios across semantic, episodic, and procedural memory. Session 1 establishes source evidence and asks source and dependent questions. The system’s answers are written back before Session 2 updates the evidence. Gold answers are used only for scoring.
This closed loop tests whether a system continues to rely on its own outdated generated answers, rather than only whether it can retrieve the latest facts.
Moreover, we introduce DUNE (Derived memory Updating through Networked Evidence) to identify and retire stale derived memories.
During the first interaction round, DUNE maps the available evidence and its dependencies to nodes and edges in a graph.
The graph then grows incrementally after each round.
Every node carries two values, where validity measures how strongly the available evidence supports its content, and currentness indicates whether that content still applies to the present state.
At each inference checkpoint, DUNE propagates and recomputes both values across the full graph by minimizing a weighted hinge-loss objective over its nodes and edges.
As in Figure 1 (c), DUNE records that E3 depends on E1 and E2.
When E1 is updated, E3 loses currentness and the model recomputes from the active evidence.
Across the three memory types, DUNE obtains the highest F1 (52.0%), source update (84.8%), and derived update (73.6%) among the evaluated methods in average, while improving averaged F1, Judge accuracy, SourceUpdate accuracy, and DerivedUpdate accuracy by 9.6, 14.8, 22.2, and 22.5 points, respectively.
Our contributions are:
1) We define derived memory maintenance (DMM).
2) We introduce DRM-Bench, with 3,200 scenarios across three memory types.
3) We propose DUNE to propagate updates through graph-structured evidence.

### 2 Related Work

#### 2.1 Memory Updating in Agents

Recent agent-memory systems are most clearly distinguished by what they update.
Evidence-level methods revise individual pieces of stored evidence, such as user information in MemoryBank and Mem0 or preferences in PAMU(Zhong et al., 2024; Chhikara et al., 2025; Sun et al., 2026).
Structure-level methods change how stored evidence is organized.
A-MEM and THEANINE construct links among events, while MemoryOS, LightMem, GAM, and EverMemOS consolidate experience into graph (Xu et al., 2025; Ong et al., 2025; Kang et al., 2025; Zhang et al., 2026; Wu et al., 2026; Hu et al., 2026a).
Policy-level methods decide when and how memory operations should be applied.
AgeMem, Memory-R1, and Nemori learn policies for updating information (Tan et al., 2025b; Yu et al., 2026; Yan et al., 2026; Ma et al., 2026).
Nevertheless, existing systems focus mainly on the evidence directly affected by new input, while our work instead studies the downstream updates induced by it.

#### 2.2 Prior Work on Update Propagation

Prior work on update propagation generally falls into two categories: incremental view maintenance and belief revision. The former updates materialized views based on schema-defined dependencies, limiting computation to results affected by the update (Blakeley et al., 1986; Gupta et al., 1993; Gupta and Mumick, 1995; Koch et al., 2014; Budiu et al., 2023). While these methods provide a principled account of update scope, they assume that dependencies are already specified by a database schema and query plan. The latter, truth maintenance and belief revision, studies how conclusions should change when their supporting assumptions are withdrawn or contradicted. Truth-maintenance systems attach justifications to beliefs and retract conclusions whose justifications no longer hold (Doyle, 1979; de Kleer, 1986), while belief-revision theory formalizes minimal change and repeated revision under new information (Alchourrón et al., 1985; Katsuno and Mendelzon, 1991; Darwiche and Pearl, 1997). Our work differs by operating in a natural-language setting where dependencies are implicit and must be recovered as graph edges.
In terms of evaluation, existing benchmarks address different aspects of memory. MemoryAgentBench evaluates retrieval, conflict resolution, and multi-hop reasoning in incremental interactions (Hu et al., 2026b), and MEME evaluates evolving multi-entity memory, including dependency cascades, absence, and deletion (Jung et al., 2026). Our static belief_r evaluation tests conditional reasoning but not updates. Distinct from these, DRM-Bench specifically targets the propagation of updates to downstream answers. By writing each system’s QA1 answer to memory before updating the source and evaluating source facts and downstream QA2, it tests whether previously generated answers become stale, a capability not fully covered by prior benchmarks.

### 3 Preliminaries

#### 3.1 Derived Memory and Maintenance

#### Derived memory.

At time tt, let ℳtM_{t} be the set of stored evidence, 𝒮t⊆ℳtS_{t}eqM_{t} the source evidence stated or observed directly, and ℛtR_{t} the dependencies among evidence. We define

| 𝒟t:=Closureℛt⁡(𝒮t)∖𝒮t,D_{t}:={Closure}_{R_{t} }(S_{t})_{t}, |
| (1) |
where Closureℛt⁡(𝒮t){Closure}_{R_{t} }(S_{t}) contains the source evidence and all evidence derivable from it through one or more dependencies in ℛtR_{t}.
Each d∈𝒟tdD_{t} is a derived memory.

#### Derived memory maintenance.

Given an update Δt_{t}, derived memory maintenance (DMM) transforms the memory state at time tt into the state at t+1t+1:

| (𝒮t,𝒟t,ℛt)→Δt(𝒮t+1,𝒟t+1,ℛt+1),𝒟t+1:=Closureℛt+1⁡(𝒮t+1)∖𝒮t+1.(S_{t},D_{t},R_{t}){_{t} }(S_{t+1},D_{t+1},R_{t+1}),_{t+1}:={Closure}_{R_{t+1} }(S_{t+1})_{t+1}. |
| (2) |
Thus, DMM revises the changed source evidence together with every derived memory affected by it.
DUNE implements this process using continuous validity and currentness.

#### 3.2 DRM-Bench

Each benchmark scenario contains Session 1, a source query q1sq^{s}_{1}, a derived query q1dq^{d}_{1}, Session 2, and the corresponding Round 2 queries q2s,q2dq^{s}_{2},q^{d}_{2}.
Evaluation follows this order:
1) Clear the memory for one method and ingest only Session 1;
2) Answer and score q1s,q1dq^{s}_{1},q^{d}_{1};
3) Write the model’s actual Round 1 responses back as new evidence;
4) Append Session 2 without resetting the store;
5) Answer and score q2s,q2dq^{s}_{2},q^{d}_{2}.

#### Motivation.

Adding memory can sometimes make an answer worse, as Figure 1 illustrates. Without external memory, the model recomputes the departure time from the updated meeting time (15:30) and the 45-minute journey, yielding 14:45. With memory, it may retrieve its own stale QA1 answer, 15:15. Existing memory benchmarks primarily test retrieval or direct updates to stated facts, but this example shows that an update may also invalidate an answer previously derived and written back. DRM-Bench therefore evaluates whether systems update both the source fact and its downstream consequences.

#### Data sources and construction.

Prior datasets inform question form, content, and update patterns. GPT-5.6-sol generates scenarios, which are manually checked.
Specifically, DRM-Bench is organized into semantic, episodic, and procedural memory, which together capture the major forms of long-term memory studied in current agents.
Semantic memory contains 2,400 scenarios, which draws on established QA benchmarks, including Natural Questions, TriviaQA, SQuAD, HotpotQA, and RACE (Kwiatkowski et al., 2019; Rajpurkar et al., 2016; Joshi et al., 2017; Yang et al., 2018; Lai et al., 2017).
Episodic memory contains 400 scenarios grounded in the three corpora released with EpBench, default, world-news, and science-fiction settings (Huet et al., 2025).
Procedural memory (Tool) contains 400 scenarios constructed from ToolBench (Qin et al., 2023).
Each scenario introduces a procedural updates to an existing tool-use plan.
Table 1 summarizes the three categories.

Table 1: Composition and canonical-data audit of DRM-Bench.

Hop” denotes the minimum intended reasoning depth after update. Duplicate rates are exact-string matches; Derived leak” counts exact appearances of the Round 2 derived answer in Session 2.

| Category |
| Scenarios |
| Derived hop |
| QA/round |
| Unique Qs () |
| Asst. dup. () |
| SE |
| 2,400 |
| 3 |
| 4,800 |
| 93.00 |
| 24.69 |
| EP |
| 400 |
| 3 |
| 800 |
| 99.75 |
| 0.80 |
| Tool |
| 400 |
| 2 |
| 800 |
| 97.25 |
| 5.67 |
| Total |
| 3,200 |
| – |
| – |
| 6,400 |
| – |

#### Dependency and update construction.

The update and dependency patterns are constructed by abstracting features from four families of prior data, NLI and contradiction benchmarks, document and legal reasoning datasets, evidence-conflict corpora, and knowledge or narrative revision tasks (Bowman et al., 2015; Williams et al., 2018; Yin et al., 2021; Koreeda and Manning, 2021; Zheng et al., 2021; Liu et al., 2021; Cheng et al., 2024; Li et al., 2024; Wang et al., 2023b; Subbiah et al., 2024).
These resources guide the relation patterns and update operators used in scenario generation.

#### Benchmark validation.

Table 1 reports deterministic audits of the canonical data.
High question uniqueness and low assistant-turn duplication in EP and Tool reduce surface-form shortcuts.
SE is deliberately larger and reuses some discourse moves, but its 2,400 conversation structures are all distinct. We extract 40 scenarios randomly, and two annotators labeled and score the scenarios, judge whether the node and edges are extracted correctly .
Separately, we reports two rounds of manual annotation on 50 random instances.

Table 2: Graph-construction annotation results.

| Annotation item |
| Round 1 F1 |
| Round 2 F1 |
| Mean F1 |
| Nodes |
| 49.66% |
| 62.65% |
| 56.16% |
| All edges |
| 31.51% |
| 43.24% |
| 37.38% |

### 4 DUNE: Derived Memory Updating through Networked Evidence

#### Overview.

DUNE alternates between two stages.
Evidence graph construction and maintenance adds new evidence and dependencies while preserving the existing graph.
Each node carries validity and currentness.
Full-graph update propagation then updates these variables over the complete graph and freezes the result for retrieval.
Writing 𝖬M for graph maintenance, 𝖯P for propagation, S1,S2S_{1},S_{2} for Session1,2, and W1W_{1} for the actual QA1 answers, then we have

| G1:=𝖯⁡(𝖬⁡(∅,S1)),G2:=𝖯⁡(𝖬⁡(G1,W1∪S2)).G_{1}:=P(M(,S_{1})), G_{2}:=P(M(G_{1},W_{1} S_{2})). |
| (3) |
As in Figure 2, QA1 retrieves from the frozen G1G_{1} snapshot. Its answers are written back before Session 2 is appended, after which QA2 retrieves from G2G_{2}. Construction is incremental, whereas propagation always covers the complete visible graph.

Figure 2: DUNE alternates incremental graph maintenance with full-graph propagation to produce the frozen snapshots G1G_{1} and G2G_{2}.

#### 4.1 Evidence Graph Construction and Maintenance

The first stage determines graph topology.
A dependency parser decomposes stored utterances into proposition-level nodes i∈𝒱kiV_{k} containing normalized subject, predicate, object, effective time, source.
For G2G_{2}, we preserve G1G_{1} and examine only pairs containing a new node.
To extract edges, all proposition pairs are examined, while incremental construction considers only pairs containing at least one newly added proposition.
A directed supports edge is created when the source proposition provides compatible evidence for the target proposition.
A contradicts edge links two nodes that cannot be simultaneously valid, sharing the same entity-predicate state yet holding incompatible values or polarity.
A directed depends-on(d,p)(d,p) edge is added when proposition dd relies on pp as a premise, as identified from recorded provenance or QA lineage.
A directed supersedes(u,o)(u,o) edge is added from a later proposition uu to an older proposition oo when they target the same state and the later evidence replaces the earlier value.

#### 4.2 Full-Graph Update Propagation

Figure 3: The four dependency factors and their joint effect on a written-back answer after a source update.

Each node i∈𝒩iN has two variables in [0,1][0,1], validity viv_{i}, which measures how strongly the available evidence supports the proposition, and currentness cic_{i}, which measures whether the proposition still applies to the latest state.
Both viv_{i} and cic_{i} are initialized to 1 upon node creation; this is the solver’s starting state, not the evidence prior used in the objective below. The prior v^i{v}_{i} is computed from the extracted evidence confidence and source type.
Let ℰsupE_{sup}, ℰconE_{con}, ℰdepE_{dep}, and ℰsusE_{sus} denote the sets of supports, contradicts, depends-on, and supersedes edges, respectively.

#### Edge constraints.

Each edge type imposes distinct constraints on its connected nodes.
A supports edge (i,j)∈ℰsup(i,j)E_{sup} connects a source proposition to a proposition it supports. Its validity constraint is
vi≤vj.v_{i}≤ v_{j}.
A contradicts edge (i,j)∈ℰcon(i,j)E_{con} connects propositions about the same state and effective time whose values or polarities are incompatible. They should not both be fully valid, which gives
vi+vj≤1.v_{i}+v_{j}≤ 1.
A directed depends-on edge (d,p)∈ℰdep(d,p)E_{dep} records that proposition dd relies on proposition pp as a premise. A conclusion cannot remain current after its premise becomes obsolete, such that
cd≤cp.c_{d}≤ c_{p}.
Finally, a directed supersedes edge (u,o)∈ℰsus(u,o)E_{sus} indicates that a newer proposition uu replaces an older proposition oo. A valid update should reduce the currentness of the replaced proposition:
vu+co≤1.v_{u}+c_{o}≤ 1.

#### From constraints to loss.

Let [x]+=max⁡(0,x)[x]_{+}=(0,x).
We denote the four nonnegative violation potentials by ϕsup_{sup}, ϕcon_{con}, ϕdep_{dep}, and ϕsus_{sus}.
Each potential is zero when its corresponding constraint is satisfied:

| ϕsup​(i,j)_{sup}(i,j) |
| =[vi−vj]+2,=[v_{i}-v_{j}]_{+}^{2}, |
| ϕcon​(i,j)_{con}(i,j) |
| =[vi+vj−1]+2,=[v_{i}+v_{j}-1]_{+}^{2}, |
| (4) |
| ϕdep​(d,p)_{dep}(d,p) |
| =[cd−cp]+2,=[c_{d}-c_{p}]_{+}^{2}, |
| ϕsus​(u,o)_{sus}(u,o) |
| =[vu+co−1]+2.=[v_{u}+c_{o}-1]_{+}^{2}. |
Let v^i∈[0,1]{v}_{i}[0,1] be the evidence-derived validity prior of node ii. We use separate prior coefficients λv,λc>0_{v},_{c}>0 and relation-specific weights wsup,wcon,wdep,wsus>0w_{sup},w_{con},w_{dep},w_{sus}>0.
We write 𝐯=(vi)i∈𝒩v=(v_{i})_{iN} and 𝐜=(ci)i∈𝒩c=(c_{i})_{iN}. The validity loss is

| ℒv​(𝐯)=λv​∑i∈𝒩(vi−v^i)2+wsup​∑e=(i,j)∈ℰsupϕsup​(i,j)+wcon​∑e=(i,j)∈ℰconϕcon​(i,j).L_{v}(v)=_{v}_{iN}(v_{i}-{v}_{i})^{2}+w_{sup}_{e=(i,j)E_{sup} }_{sup}(i,j)+w_{con}_{e=(i,j)E_{con} }_{con}(i,j). |
| (5) |
For a fixed validity vector 𝐯v, the currentness loss is

| ℒc​(𝐜,𝐯)=λc​∑i∈𝒩(ci−1)2+wdep​∑e=(d,p)∈ℰdepϕdep​(d,p)+wsus​∑e=(u,o)∈ℰsusϕsus​(u,o).L_{c}(c;v)=_{c}_{iN}(c_{i}-1)^{2}+w_{dep}_{e=(d,p)E_{dep} }_{dep}(d,p)+w_{sus}_{e=(u,o)E_{sus} }_{sus}(u,o). |
| (6) |
The full graph energy is ℒ⁡(𝐯,𝐜)=ℒv​(𝐯)+ℒc​(𝐜,𝐯)L(v,c)=L_{v}(v)+L_{c}(c;v).
The validity prior keeps viv_{i} close to the extracted evidence, while the currentness prior assigns ci=1c_{i}=1 in the absence of evidence that a proposition has become obsolete.

#### Solving the objective.

Both subproblems are convex once validity is fixed for the currentness stage.
We first compute 𝐯∗=arg⁡min𝐯∈[0,1]n​ℒv​(𝐯)v^{*}=_{v[0,1]^{n} }L_{v}(v) by projected gradient descent with backtracking.
Supersession does not feed back into this stage, since whether a proposition has been replaced should not change whether it was historically supported by evidence.
We then compute 𝐜∗=arg⁡min𝐜∈[0,1]n​ℒc​(𝐜,𝐯∗)c^{*}=_{c[0,1]^{n} }L_{c}(c;v^{*}) by coordinate updates.
After each update, every depends-on pair is projected onto cd≤cpc_{d}≤ c_{p} to enforce dependency consistency.
Each stage stops when the maximum variable change is below the convergence tolerance or the iteration limit is reached.
For the incremental graph G2G_{2}, the states from G1G_{1} provide the initialization. Finally, after defining the activity of node ii as ai=vi∗​ci∗a_{i}=v_{i}^{*}c_{i}^{*}, retrieval ranks propositions by aia_{i}, so active evidence must be both valid and current.

### 5 Experiments

#### 5.1 Evaluation Setup

#### Settings.

We uses Qwen-Flash for answer generation, and for methods that require an internal language model, memory extraction and update.
Retrieval-based methods return the top k=10k=10 memory items.
In DUNE, we set λv=λc=1_{v}=_{c}=1, (wsup,wcon,wdep,wsus)=(1,0.8,12,8)(w_{sup},w_{con},w_{dep},w_{sus})=(1,0.8,12,8) and optimize the full graph for at most 200 iterations, terminating when the residual falls below 10−510^{-5}.
After all answers are fixed, GLM-5.3 is used to evaluates the answer.

#### DRM Metrics.

Each scenario contains two probes, a source probe, which asks for the updated source evidence, and a derived probe, which asks for a consequence that depends on it.
For each probe, the memory system generates an answer.
We report token-level F1 and an independent LLM-judge score(J).
Let yi,s(2)y^{(2)}_{i,s} and yi,d(2)y^{(2)}_{i,d} denote J for the source and derived probes in the second round.
We compute

| SourceUpdate=∑i=1Nyi,s(2)N,DerivedUpdate=∑i=1Nyi,d(2)N.{SourceUpdate}={_{i=1}^{N}y^{(2)}_{i,s} }{N},{DerivedUpdate}={_{i=1}^{N}y^{(2)}_{i,d} }{N}. |
| (7) |
Thus, SourceUpdate is the proportion of second-round source probes answered correctly, while DerivedUpdate is the corresponding proportion for derived probes.
We additionally report JointUpdate, the proportion of scenarios for which both the source and derived Round 2 probes are correct, macro-averaged across the three tracks.

#### Baselines.

We compare DUNE with three retrieval baselines: a deterministic token-hash retriever, dense RAG using sentence embeddings (Lewis et al., 2020; Reimers and Gurevych, 2019), and BM25 RAG (Robertson and Zaragoza, 2009). We also evaluate five general-purpose memory systems: Mem0 (Chhikara et al., 2025), A-MEM (Xu et al., 2025), LangMem (LangChain, 2026), LightMem (Zhang et al., 2026), and PowerMem, evaluated through its PowerContext implementation (PowerContext Team, 2026). These systems differ in how they construct, organize, and retrieve memories.

#### 5.2 Main Results

Table 3: Full results (%) on DRM. Src. and Der. denote source and derived update accuracy; Avg. is the macro average across the three memory types.

| DRM-SE |
| DRM-EP |
| DRM-Tool |
| Avg. |
| Method |
| F1 |
| J |
| Src. |
| Der. |
| F1 |
| J |
| Src. |
| Der. |
| F1 |
| J |
| Src. |
| Der. |
| F1 |
| J |
| Src. |
| Der. |
| Hash RAG |
| 37.4 |
| 44.6 |
| 47.5% |
| 41.7% |
| 78.2 |
| 83.1 |
| 86.5% |
| 79.8% |
| 27.6 |
| 71.4 |
| 76.2% |
| 60.5% |
| 47.7 |
| 66.4 |
| 70.1% |
| 60.7% |
| Dense RAG |
| 37.9 |
| 42.0 |
| 46.9% |
| 37.1% |
| 77.2 |
| 81.6 |
| 85.2% |
| 78.0% |
| 27.2 |
| 69.5 |
| 80.0% |
| 59.0% |
| 47.4 |
| 64.4 |
| 70.7% |
| 58.0% |
| BM25 RAG |
| 36.2 |
| 39.1 |
| 42.5% |
| 35.6% |
| 77.8 |
| 82.8 |
| 87.5% |
| 78.0% |
| 27.8 |
| 71.9 |
| 77.2% |
| 60.5% |
| 47.3 |
| 64.6 |
| 69.1% |
| 58.0% |
| Mem0 |
| 40.6 |
| 20.8 |
| 45.8% |
| 29.5% |
| 59.8 |
| 25.3 |
| 61.5% |
| 38.0% |
| 18.0 |
| 9.0 |
| 59.8% |
| 13.5% |
| 39.5 |
| 18.4 |
| 55.7% |
| 27.0% |
| A-MEM |
| 47.2 |
| 71.2 |
| 83.8% |
| 58.5% |
| 74.1 |
| 75.5 |
| 85.5% |
| 65.5% |
| 28.8 |
| 76.8 |
| 84.2% |
| 60.2% |
| 50.0 |
| 74.5 |
| 84.5% |
| 61.4% |
| LangMem |
| 41.5 |
| 65.4 |
| 70.5% |
| 60.4% |
| 52.7 |
| 57.2 |
| 59.2% |
| 55.2% |
| 18.0 |
| 52.4 |
| 54.5% |
| 50.2% |
| 37.4 |
| 58.3 |
| 61.4% |
| 55.3% |
| LightMem |
| 31.7 |
| 48.1 |
| 56.0% |
| 40.3% |
| 40.9 |
| 33.1 |
| 35.8% |
| 30.5% |
| 15.1 |
| 32.2 |
| 24.5% |
| 40.0% |
| 29.2 |
| 37.8 |
| 38.8% |
| 36.9% |
| PowerMem |
| 33.8 |
| 34.6 |
| 36.5% |
| 32.8% |
| 69.6 |
| 69.9 |
| 64.8% |
| 75.0% |
| 18.6 |
| 49.1 |
| 51.2% |
| 47.0% |
| 40.7 |
| 51.2 |
| 50.8% |
| 51.6% |
| Dune |
| 48.3 |
| 58.3 |
| 85.5% |
| 66.3% |
| 73.7 |
| 81.3 |
| 90.0% |
| 89.3% |
| 34.0 |
| 68.0 |
| 78.8% |
| 65.3% |
| 52.0 |
| 69.2 |
| 84.8% |
| 73.6% |
Experiments are shown in Table 3.
Three main conclusions can be derived as below.

1) Overall, DUNE achieves state-of-the-art performance across most metrics.
As shown in Table 2, DUNE outperforms all eight baselines on F1 (52.0%, 9.6 points higher on average), SourceUpdate
(84.8%, 22.2 points higher), and DerivedUpdate (73.6%, 22.5 points higher).
Compared against the strongest individual baseline for each metric, DUNE leads by 2.0% in F1, 0.3% in SourceUpdate, and 12.2% in DerivedUpdate.
Notably, its advantage is substantially larger on DerivedUpdate than on SourceUpdate.
This is a gap consistent with our central claim: systems can often recover an updated source, yet still fail to revise conclusions that depend on it.

2) The magnitude of DUNE ’s advantage varies across datasets, suggesting that different memory
types require different retrieval strategies.
DUNE ’s DerivedUpdate advantage is most pronounced on EP (89.3%), indicating that dependency structured memory is particularly suited for episodic reasoning.
On Tool, however, DUNE ’s DerivedUpdate score (65.3%) is only 4.8 points above the strongest RAG baselines (Hash RAG and BM25 RAG, both 60.5%, the Tool scores are 60.7% and 58.0% respectively).
This smaller gap may reflect the procedural nature of tool workflows, that is, updating a tool pipeline requires preserving call order, parameter dependencies, and branching conditions, not merely revising individual evidence nodes.

3) A-MEM achieved considerable performance, which may stem from its associative memory organization.
By explicitly linking related evidence, A-MEM facilitates retrieval of relevant sources and
maintains coherent context, which explains its competitive LLM Judge.
Nevertheless, its average DerivedUpdate (61.4%) is 12.2 points below DUNE, which suggests that associative retrieval alone cannot substitute for explicit dependency propagation when conclusions must be revised in light of upstream changes.

4) Stronger Source Update performance can be attributed to two factors:
some baselines have limited update capabilities, while strong baselines such as A-MEM is comparable to DUNE among stronger updating systems;
and graph construction during DUNE memory extraction may facilitate entity alignment. A separate Mem0 rerun with inference-based updates enabled (infer=True) achieved 84.07% Source and 30.90% Derived accuracy, indicating source accuracy comparable to DUNE under that rerun.

#### 5.3 Ablations

Figure 4: DUNE ablation and hyperparameter sensitivity on DRM-SE. The left figure compares source- and derived-update accuracy across DUNE and its ablated variants. The right figure shows how source, derived, and propagation accuracy vary with ww and λ, respectively.

We conduct ablation experiments on a random 200 scenarios from the SE dataset to isolate the
contribution of DUNE’s key components.
Two variants are evaluated: (1) w/o propagation, which retains the evidence graph structure but removes full-graph HL-MRF propagation;
(2) w/o derived edge, which removes the representation and maintenance of derived evidence;
(3) single activity, where each memory retains only a single activity score;
and (4) simple invalidation, where all dependent downstream memories are directly marked as invalid when a source memory becomes outdated.

As shown in Figure 4 and Table 4, both ablations cause a drop in source update, and derived update drops substantially under all conditions.
This pattern suggests that the two ablated components contribute to derived evidence revision through a common mechanism than to source evidence.
Specifically, the evidence graph provides the structural scaffold, while the derived edge and propagation process together enable changes at the source to cascade through the dependency hierarchy and update downstream conclusions.
When either component is removed, the system can still retrieve updated sources, but it fails to propagate those changes to dependent derived facts—precisely matching the observed decline
in derived update.

Table 4: Two-round results reported in the rebuttal on 200 DRM-SE scenarios.

| Update Strategy |
| Source Update |
| Derived Update |
| Overall |
| Single activity |
| 61.50% |
| 45.50% |
| 53.50% |
| Simple invalidation |
| 74.00% |
| 50.50% |
| 62.25% |
| Full (DUNE) |
| 81.50% |
| 51.00% |
| 66.25% |

#### 5.4 External Benchmark Results

We report belief_r,MEME and MemoryAgentBench comparison used the static single-turn protocol, Session 1 only, with Qwen-Flash and a shared GLM-5.3 judge. Each method was evaluated on 1,744 questions, with no generation or scoring errors reported.
Our experimental setup aligns with the default settings in the respective papers. DUNE significantly outperforms the previous best baselines on both MEME Cascade and Deletion tasks. On MemoryAgentBench, it ranks second, just behind the top baseline, HippoRAG v2. These results demonstrate that DUNE possesses partial capabilities for handling external updates.

Table 5: Judge accuracy on belief_r reported in the rebuttal.

| Method |
| DUNE |
| Mem0 |
| Hash RAG |
| Dense RAG |
| BM25 RAG |
| A-MEM |
| LangMem |
| LightMem |
| PowerContext |
| Judge Accuracy |
| 56.77% |
| 29.53% |
| 36.75% |
| 36.93% |
| 36.75% |
| 37.04% |
| 37.04% |
| 37.04% |
| 36.75% |
Table 6: Results on MEME and MemoryAgentBench reported in the rebuttal.

| Benchmark Task |
| DUNE Result |
| Best Paper Baseline |
| MEME Cascade |
| 8.54% |
| 5% |
| MEME Deletion |
| 44.00% |
| 27% |
| MemoryAgentBench SF |
| 34.00% |
| 54% |

#### 5.5 Error Analysis

Table 7: Conditional propagation accuracy (Prop.) and exact old-answer residual (OldRes.; lower is better) on the full 3,200-scenario benchmark. All values are percentages. Avg. is the macro average across the three datasets.

| DRM-SE |
| DRM-EP |
| DRM-Tool |
| Avg. |
| Method |
| Prop. |
| OldRes. |
| Prop. |
| OldRes. |
| Prop. |
| OldRes. |
| Prop. |
| OldRes. |
| Hash RAG |
| 54.2% |
| 12.8% |
| 81.8% |
| 6.0% |
| 67.5% |
| 0.0% |
| 67.8% |
| 6.3% |
| Dense RAG |
| 47.3% |
| 12.7% |
| 79.8% |
| 6.6% |
| 59.1% |
| 0.0% |
| 62.1% |
| 6.4% |
| BM25 RAG |
| 48.4% |
| 15.3% |
| 80.3% |
| 7.0% |
| 67.6% |
| 0.0% |
| 65.4% |
| 7.4% |
| Mem0 |
| 43.6% |
| 20.8% |
| 40.1% |
| 35.8% |
| 19.7% |
| 0.0% |
| 34.5% |
| 18.9% |
| A-MEM |
| 61.0% |
| 6.5% |
| 68.1% |
| 13.8% |
| 58.8% |
| 0.0% |
| 62.6% |
| 6.8% |
| LangMem |
| 80.1% |
| 5.3% |
| 64.1% |
| 9.1% |
| 57.3% |
| 0.0% |
| 67.2% |
| 4.8% |
| LightMem |
| 59.3% |
| 6.9% |
| 35.7% |
| 29.0% |
| 58.2% |
| 0.0% |
| 51.1% |
| 12.0% |
| PowerMem |
| 47.6% |
| 15.8% |
| 78.4% |
| 13.0% |
| 51.7% |
| 0.0% |
| 59.2% |
| 9.6% |
| DUNE |
| 53.8% |
| 5.7% |
| 87.2% |
| 1.4% |
| 68.1% |
| 0.0% |
| 69.7% |
| 2.4% |
We examine two complementary metrics after an update.
PropagationAccuracy measures whether the derived probe is answered correctly among scenarios in which the updated source has already been recovered.
OldAnswerResidual measures how often the model repeats the obsolete Round 1 answer when the old and new targets differ. Table 7 reports the results.

The methods differ substantially across domains. DUNE has the highest macro-average propagation accuracy (69.7%) and the lowest macro-average old-answer residual (2.4%). LangMem performs best on SE (80.1%), whereas DUNE performs best on both EP (87.2%) and Tool (68.1%); it also has the lowest EP residual (1.4%). On Tool, all methods have zero exact old-answer residual, so the remaining errors are not explained by verbatim reuse of stale answers alone; they more likely reflect difficulty producing the updated procedure after avoiding the obsolete answer.

#### 5.6 Sensitivity to propagation weights

We perturbed only depends-on edges by deleting and randomly reinserting equal numbers at 0/10/25/50%, with five runs per level. All 20 runs converged without binary state flips; mean currentness change increased with perturbation. This tests propagation sensitivity, not QA or graph-extraction accuracy.

Moreover, we use a fixed random sample of 100 SE scenarios and vary one weight at a time around the default (λc,wsus)=(1,8)(_{c},w_{sus})=(1,8).
Claude Haiku 4.5 generates the answers, while GLM-5.3 serves as the offline judge.
All settings use the same sample IDs and Round 1 model responses for writeback.
Details can be found in Appendix B.
At λc=1_{c}=1, increasing wsusw_{sus} from 1 to 8 raises derived update from 72% to 79%, while increasing it further to 16 changes the score only slightly, to 78%.
With wsus=8w_{sus}=8, λc=1_{c}=1 gives the highest derived update and propagation accuracy.
The range wsus∈[4,16]w_{sus}[4,16] is comparatively stable, and the default (λc,wsus)=(1,8)(_{c},w_{sus})=(1,8) is the best observed setting.

#### 5.7 Cost Measurement

We profiled DUNE and BM25 RAG with Qwen-Flash on 50 DRM-SE scenarios using QA1 writeback and QA2; no judge was run. DUNE used a 256-token output limit and BM25 2,048; DUNE reached its limit on 12/200 answers.

Average input/output tokens per scenario were 11,149.76/683.86 for DUNE and 3,524.76/108.22 for BM25. A separate rebuttal cost run used QA1 gold-answer writeback on the same 50 DRM-SE scenarios and generated 200 responses per method; it did not invoke a judge. Local graph construction and inference took 0.015601 s per scenario, versus 0.000130 s for BM25 indexing; retrieval took 0.000706 and 0.000315 s. HTTP-duration sums were 17.912 and 10.667 s, respectively, and are not wall-clock latency. Peak process-tree RSS was 1,736.08 MiB for DUNE and 758.44 MiB for BM25.

Table 8: Native-configuration Qwen-Flash cost profile on 50 DRM-SE scenarios. Input/output tokens are per-scenario averages over both rounds. HTTP durations are sums, not wall-clock latency.

| Metric |
| DUNE |
| BM25 |
| Answer calls / scenario |
| 4 |
| 4 |
| Input tokens / scenario |
| 11,149.76 |
| 3,524.76 |
| Output tokens / scenario |
| 683.86 |
| 108.22 |
| Local graph+solve / index build (s) |
| 0.015601 |
| 0.000130 |
| Retrieval, both rounds (s) |
| 0.000706 |
| 0.000315 |
| Pilot peak process-tree RSS (MiB) |
| 1,736.08 |
| 758.44 |
| HTTP duration sum / scenario (s) |
| 17.912 |
| 10.667 |

### 6 Conclusion

Long-term memory systems typically update the evidence directly mentioned in new input, but an update can also invalidate conclusions stored earlier.
We frame this overlooked problem as DMM, introduce DRM-bench across semantic, episodic, and procedural memory, and propose DUNE, which maintains a graph and propagates updates over the full graph before retrieval.
Experiments have shown that DUNE improves averaged F1, Judge accuracy, source-update accuracy, and derived-update accuracy by 9.6, 14.8, 22.2, and 22.5 percentage points, respectively.
Future work could refine the extraction of nodes and edges, and incorporate a broader range of scenarios into the parameterization of the propagation mechanism.

#### AI use statement

We used generative AI tools to generate and diversify synthetic benchmark data, translate research materials, clean and reformat datasets and create or edit experimental software.
We have reviewed AI-assisted data and code by 2 authors.
AI outputs were treated as suggestions in our writing.
We take responsibility for the final content of this work, including text, claims or artifacts produced with the aid of generative AI.
