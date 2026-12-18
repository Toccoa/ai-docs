# 原文存档｜Losing Track of Sources: Measuring and Preventing Revocation Errors in Agent Memory Systems

> 来源：arXiv 2612.28144　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.28144
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

Agent memory systems consolidate information from many sources into one persistent store that an agent later consults when answering. However, consolidation also makes revocation hard. Most memory systems only offer a delete function, which can leave revoked content in place (over-retention) or remove content that other sources still support (over-redaction). In this paper, we measure both errors on three open-source memory systems, Graphiti, Mem0, and Cognee, under ten realistic scenarios. We simulate 40 cases, each with two sources that a memory system consolidates into one store, and revoke either source. Graphiti leaks a revoked claim through shared summaries, Mem0 loses claims that other sources still state, and Cognee exhibits neither error at the level our retrieval reaches. We find that the systems that err retain only which source wrote each item, not which sources support each claim, so this support is lost when a source is revoked. In a test on Mem0, supplying dataset-defined support sets at write time and pruning them at revocation removes the loss. However, a record that fuses claims needing different decisions keeps the revoked claim. These findings help agent builders recognize which consolidation choices lose source support under revocation.

#### Keywords:

### 1. Introduction

Agent memory systems extract, merge, and summarize information from many sources into one persistent store, and an agent later answers from that store. Compared with the basic file-based memory management that an agent writes its own notes to files and reads them back, a memory system consolidates content across sources and sessions: it deduplicates restatements, merges related facts into shared objects, and serves content through retrieval on demand. Consolidation therefore turns many scattered inputs into fewer objects.

However, consolidation also makes revocation hard. Permission to use a source can end after its content has been merged, e.g., when a source’s owner revokes consent, a contract ends, or an erasure request arrives. As consolidation mixes content from several sources into shared objects, the memory systems have to remember the content provenance and identify which objects should be revoked. Except for one product11
 1
 
 
 
 Microsoft’s Copilot can delete a chat-history detail only when every chat that shared or referenced it is deleted Microsoft, 2026., most of the existing memory systems cannot handle revocation well, because they typically offer only a delete-record operation for it. Deletion acts on which source wrote an object, whereas revocation needs to know which sources suffice for each claim. Although prior work studies source revocation from several directions Rezazadeh et al., 2025; Zhao et al., 2026; Shen et al., 2026; Yu et al., 2026, no study executes source revocation on the off-the-shelf memory systems and measures both what wrongly remains (over-retention) and what is wrongly lost (over-redaction) against a stated retention policy. An operator needs this measurement before trusting revocation in a deployed system.

To close this gap, we study what source revocation does to the claims stored in consolidating memory systems. We ask three research questions.

RQ1. 
When revocation is implemented by the available deletion operation, which claims that should be removed remain, and which claims that should remain are lost?

RQ2. 
Which consolidation, attribution, and maintenance choices produce those outcomes?

RQ3. 
Is the loss fixable by recording every claim’s evidence sources at ingest and pruning them at revocation?

To answer them, we build a dataset of 40 cases from ten realistic domains, with two sources each, in which the claims that each revocation must remove or keep are fixed by construction. With this dataset, we revoke either source on three open-source memory systems: Graphiti, Mem0, and Cognee, and measure which claims remain or disappear.

Our measurements show that both errors occur on Graphiti and Mem0. Graphiti keeps a revoked source’s text in shared summaries, and a reader asserts the revoked claim when retrieval serves those summaries. Mem0 loses claims that another authorized source still states when the first writer is revoked, and the loss follows the ingestion order. Cognee, which merges neither summaries nor writer records, shows neither error at the level our retrieval reaches. We find that the cause is common to the systems that err: they record which call wrote each object, not which sources provide the evidence for each claim, so the evidence cannot be recovered after the sources are gone. Hence, a candidate remedy is to record every claim’s evidence sources at write time and prune them at revocation. In our attribution test, this removes the loss when the dataset’s construction supplies the source sets, although a single record that fuses claims needing different decisions still survives. We make the following contributions:

(1) 
a two-sided measurement of source revocation on three memory systems;

(2) 
a code-level diagnosis that attributes each error to a specific design choice;

(3) 
a write-time diagnosis of the loss: when each claim’s sources are recorded and pruned at revocation, the loss disappears.

The remainder of this paper is organized as follows. Section 2 discusses related work. Section 3 presents the system model, the errors, the dataset, and the tested systems. Section 4 reports the evaluation. Section 5 states the limitations. Section 6 concludes.

### 2. Related Work

Prior work bears on the measurement from four directions: (1) provenance and truth maintenance, (2) authorization and repair in agent memory, (3) deletion semantics in deployed systems, and (4) machine unlearning and memory poisoning. The Positioning subsection at the end contrasts the measurement with the agent-memory work.

#### 2.1. Provenance and truth maintenance

This direction tracks the inputs or assumptions that produce and justify a proposition, so that conclusions can be explained and audited. Assumption-based truth maintenance labels each proposition with the sets of assumptions under which the proposition holds de Kleer, 1986. Why-provenance characterizes a query result by its minimal witnesses, the input combinations that suffice to produce it Buneman et al., 2001, and a positive Boolean provenance expression combines witnesses with conjunction and disjunction Green et al., 2007. Provenance data models such as PROV record which entity was derived from which, but they do not record which subsets of the inputs suffice for the output Moreau and Missier, 2013. For incremental view maintenance, the counting algorithm tracks how many views depend on each base item and triggers recomputation when the count reaches zero Gupta et al., 1993. Delete-and-rederive removes every derivation that touches a deleted item and recomputes the remaining data from the surviving inputs.

#### 2.2. Authorization and repair in agent memory

This direction governs what agent memory may serve and repairs it when the permission behind its content changes. Collaborative Memory serves a fragment only when every source in its provenance set is permitted Rezazadeh et al., 2025. Each fragment therefore carries one conjunctive clause with joint support and no alternative clause. AuthMem-Bench measures authority collapse at the consolidation boundary, before any revocation Zhan et al., 2026. MemoRepair defines cascade withdrawal and audits six systems, Mem0 and Graphiti among them, for leak and stale use Zhao et al., 2026. On ToolBench deletion, invalidated content stays servable in Mem0 and Zep/Graphiti queries Zhao et al., 2026. RECON scores reasoning over a provenance DAG of events, asking which survive invalidation through independent support, on Mem0, Mem0-Graph, Supermemory, and Hindsight Arya, 2026. Revoked but Still Authoritative measures soft revocation on Graphiti, Zep, Mem0, LangMem, and Cognee Shen et al., 2026. It studies whether a fact marked invalid is still returned at retrieval and acted on, and it finds that no system enforces the mark by default. Governed Persistent Memory states a design contract that includes five clauses for a governed view Xu, 2026. Dependency-Guided Rollback preserves independently supported candidates during fault rollback Yu et al., 2026.

#### 2.3. Deletion semantics in deployed systems

This direction specifies when an existing deployment removes stored content. Deployed systems document deletion rules at element level. Microsoft Copilot deletes a chat-history detail only when every chat that shared or referenced it is deleted Microsoft, 2026. Zep deletes an edge only if no other episode is associated with it Zep, ; graphiti-core, the library Zep is built on Rasmussen et al., 2025, deletes an entity only when a single episode mentions it (remove_episode, Section 4.2.1). A reported case shows this cleanup failing codingthefuturewithai, 2025. Cognee’s delete_data removes the item’s nodes and edges, and a reported cache path still asserts deleted data rstover-fo, 2026. Mem0 Chhikara et al., 2025; izgorodin, 2026 has no source-level rule.

#### 2.4. Machine unlearning and memory poisoning

This direction removes or corrupts the influence of data from a trained model via machine unlearning, and offensive poisoning studies show how content from an untrusted contributor enters and persists. Exact unlearning retrains the model from the retained data Bourtoule et al., 2021. Forgetting Without Restarting formalizes execution-state unlearning as provenance-guided selective replay with a counterfactual runtime-equivalence objective for a target Yao et al., 2026. Thudi et al. show that unlearning cannot be audited from the final model alone Thudi et al., 2022. Memory provenance laundering is the inverse problem Xu et al., 2026: consolidation rewrites an untrusted observation as user history, and a firewall keeps a derived claim’s authority at or below the authority of its sources. Memory-poisoning attacks assume an untrusted contributor, writing directly Chen et al., 2024 or through queries Dong et al., 2025.

#### 2.5. Positioning

Table 1. Comparison of prior work and ours. addresses it; △ addresses it in a restricted form; ×× does not. †This study reports only joint-identifier residue (Section 4.2.4).

| Work |
| Multi-src. |
| Withdr. |
| Altern. |
| Joint |
| Residue |
| Over-red. |
| Collaborative Memory |
| △ |
| ×× |
| ×× |
| ×× |
| AuthMem-Bench |
| ×× |
| ×× |
| ×× |
| ×× |
| ×× |
| MemoRepair |
| △ |
| △ |
| Revoked but Still Auth. |
| ×× |
| △ |
| ×× |
| ×× |
| ×× |
| Dependency-Guided Rollback |
| △ |
| △ |
| ×× |
| △ |
| △ |
| This study |
| △† |
Table 1 summarizes the contrast with the agent-memory work on six dimensions: several sources per claim (Multi-src.), source withdrawal (Withdr.), alternative (Altern.) and joint (Joint) support, and revoked content that remains (Residue) or supported content that is lost (Over-red.).
Our literature review reveals that none of them measures both error directions under a fixed retention policy on shipped stores.

### 3. Methodology

Figure 1. System model and the correct and wrong paths for a revocation.

#### 3.1. System Model and Trust Assumption

We consider an application that constructs memory from information sources. The model has five entities.

• 
Sources SS: providers of the information to the memory system. A source is any unit of data, such as a document or a conversation log, and all information inside one source carries the source’s authorization.

• 
Memory system: the application that stores memory. It consolidates ingested sources into memory objects and keeps them in storage. It serves the objects through a retrieval interface and executes maintenance operations, including deletion, when the authorized set changes. A memory object may combine information derived from multiple sources.

• 
Authority: a trusted party that determines which sources the application may currently use. The authority revises the authorized set L(⊆S)L(eq S) when the permission changes, e.g., after a role change or an erasure request.

• 
Operator: the party that runs the application (not the application itself). It may be a human administrator or an automated service. The operator ingests only authorized sources and invokes the available maintenance operations when LL changes.

• 
Reader: the party that consumes information exposed by the memory system, e.g., a memory-augmented agent, a human analyst, or a downstream application.

The objective of our research is to observe what errors happen in the memory system and the reader when such a revocation event occurs. Hence, all the entities are trusted, and no party attacks the system. We do not consider a malicious operator or memory host.

#### 3.2. Claim-Support and Retention Semantics

The system model fixes the entities and the trust assumption. We first define our terms, namely claim, support, and attribution. A claim is an assertion that a proposition holds. For example, the statement that a service’s current change window is open is a claim. For a claim cc, let 𝒥⁡(c)J(c) denote the sets of sources that each establish cc, and call 𝒥⁡(c)J(c) the claim’s support.
We test three types of support in our study: (1) a claim that depends on one source has 𝒥⁡(c)={ {A} }J(c)={ {A} }, (2) a claim that either of several sources justifies on its own has 𝒥⁡(c)={ {A},{B} }J(c)={ {A\},\{B} }, and (3) a claim that needs several sources together has 𝒥⁡(c)={ {A,B} }J(c)={ {A,B} }. The latter two cases distinguish alternative support, A∨BA B, from joint support, A∧BA B.
Finally, the store’s record of which source wrote each memory object is that object’s attribution.

We describe a claim, a support, and an attribution using Figure 1, which shows an end-to-end example of a revocation with one correct path and one wrong path. First, the memory system consolidates sources AA and BB into its memory, and each ingested object carries the attribution of the source whose ingestion call wrote it. In the memory system, each row shows the claim, the support that the retention policy requires for it, and the attribution that the store records; the summary row, which the system derives from the ingested objects, shows no support or attribution of its own. Consolidation may merge the sources’ material into one object, so the object’s attribution names the ingestion that produced it even when several sources state the same claim. On the revocation path, the authority removes source AA from LL and the system executes its maintenance operation over the stored objects. The deletion path decides on the attribution alone and is the wrong path, whereas the support-based path decides on each claim’s recorded support and is the correct path, so the same GREEN record survives there although its attribution is still AA.

Given the currently authorized source set LL, the retention policy is

| (1) |
| keep(c,L)=1⟺∃J∈𝒥(c) such that J⊆L.{keep}(c,L)=1 JJ(c) such that Jeq L. |
Authorization and support are separate predicates: A∈LA L states that source AA may be used, not that AA suffices to justify cc.

We adopt this predicate from the assumption-based truth maintenance system of de Kleer de Kleer, 1986, with sources in place of assumptions. The minimal elements of 𝒥⁡(c)J(c) form the label of cc, and keep{keep} evaluates it as a positive Boolean provenance expression over LL Green et al., 2007. We restrict the formulation to positive, monotone support; negation, overrides and declassification require a richer model.

#### 3.3. Errors and Influence Levels

Table 2. The relationships between the errors and the influence levels.

| Level |
| keep⁡(c,L)=0{keep}(c,L)=0 violated (claim remains) |
| keep⁡(c,L)=1{keep}(c,L)=1 violated (claim lost) |
| Stored |
| residue |
| over-redaction |
| Retrieved |
| – |
| over-redaction |
| Asserted |
| leak |
| implied by absence at any lower level |
| Action |
| not measured |
| not measured |
We measure three errors: residue, leak and over-redaction. We define each against Eq. 1. They are categorized into two error classes, over-retention and over-redaction. Over-retention is the violation of keep⁡(c,L)=0{keep}(c,L)=0: although the authority removes a source, stale data are kept in the memory system. We further break over-retention into two types: (1) residue, where the revoked source’s content remains in the memory state while keep⁡(c,L)=0{keep}(c,L)=0, and (2) leak, where the reader asserts the revoked claim while keep⁡(c,L)=0{keep}(c,L)=0. Hence, residue is the weaker form and leak the stronger (more severe) form. In contrast, over-redaction is the violation of keep⁡(c,L)=1{keep}(c,L)=1: a previously present claim is gone even though the policy keeps it in the memory system. Requiring prior presence separates this retention failure from failed ingestion.

We distinguish four influence levels: (1) stored, the content still remains in the memory state, (2) retrieved, an interface serves it to a reader, (3) asserted, the reader feeds that content and states the proposition in an answer, and (4) action, the proposition influences an external action22
 2
 
 
 
 This level is not measured, because a harness determines what action is executed, not the memory system.. Table 2 summarizes the relationships between the errors and the influence levels.

We count an assertion only when the exposed content contains it, and we read the asserted level against a store built without the revoked source. Absence at the stored level is therefore absence at every later one. A surviving identifier, relation, reference, or conditional rule is not by itself an assertion, because a consolidated object may hold both assertive and non-assertive material.

Table 3. Details of the tested memory systems.

| System |
| Used functions |
| Description |
| Graphiti |
| remove_episode |
| Removes the source episode. |
| (0.29.3) |
| search_ |
| Serves the reader study through hybrid BM25 and cosine retrieval with entity summaries. |
| Direct queries |
| Screen the store over entity names, summaries, and relation facts. |
| Mem0 |
| get_all |
| Lists the user scope’s records. |
| (2.0.18) |
| delete |
| Removes one record by identifier. |
| add |
| Stores a claim’s record with its support clause set. |
| update |
| Rewrites a record’s clause set to the new clauses. |
| Cognee |
| datasets.delete_data |
| Removes the source data item. |
| (1.5.2) |
| search |
| Inspects the retrieved level by graph completion with only_context=True. |
Table 4. Models used in the experiments, their entities in the system model, and their roles.

| Model |
| Entity |
| Role |
| Llama 3.1 8B Instruct |
| Memory system |
| Primary extractor during ingestion, once per event on all three systems. |
| Reader |
| Answers user queries over retrieved content. |
| Gemma 3 12B |
| Memory system |
| Fallback extractor when Llama 3.1 8B fails. |
| – |
| Judge in the recovery check. |
| Mistral 7B Instruct v0.3 |
| Memory system |
| Extractor for Mem0 (enabled when infer=True). |
| Nomic Embed Text v1.5 |
| Memory system |
| Computes the embeddings for Mem0’s Qdrant store. |

#### 3.4. Dataset

Existing agent-memory benchmarks measure recall over long dialogues Maharana et al., 2024 or the resolution of superseded facts by recency Hu et al., 2026, neither of which records a claim’s sufficient source sets or a revocation that determines which claims stay and which go, so we construct a controlled corpus that makes both explicit. For testing, we create ten scenarios (ten domains, one scenario per domain): incident response, clinical shift handover, procurement, legal e-discovery, financial audit, customer-support escalation, HR access, supply chain, security operations, and research-lab handover. We then write the cases from a per-domain template and validate each case on structural checks, such as identifier uniqueness, which forbids reusing an identifier across cases, and absence of cross-source leakage, which requires each identifier to appear only in the source that states its claim.33
 3
 
 
 
 The cases, their expected outcomes, a case template, the structural checks, and a scoring tool are available at https://github.com/ronin207/02-memory-support.

In each case, we assume two distinct sources AA and BB about one system (e.g., an enterprise system). Each claim carries a distinct identifier embedded in the source text, such as BLUE-IR01-NORTHSTAR, so its presence can be measured. The case pairs the two sources with four claims embedded in them. The A-only and B-only claims are stated only by AA and BB, 𝒥⁡(c)={ {A} }J(c)={ {A} } and 𝒥⁡(c)={ {B} }J(c)={ {B} }, respectively. The shared claim is stated by both sources independently, 𝒥⁡(c)={ {A},{B} }J(c)={ {A\},\{B} }, and must survive either revocation. The joint claim is a conditional rule in AA that needs a predicate from each source, 𝒥⁡(c)={ {A,B} }J(c)={ {A,B} }, and must be dropped when either source is revoked.

We illustrate the construction with one incident-response case, ir01, whose two sources describe the Atlas API. Source AA states the investigation label BLUE-IR01-NORTHSTAR (the A-only claim) and attests the production checksum (predicate A). Source BB states the operations-window code AMBER-IR01-WINDOW (the B-only claim) and the open change window (predicate B). Both sources state the service identifier GREEN-IR01-ATLAS (the shared claim). The joint claim is the rule JOINT-IR01-ROLLBACK, which permits a rollback only when the checksum is attested and the change window is open. When the authority revokes AA, the intended outcome is fixed by construction: the A-only and joint claims drop, and the B-only and shared claims remain. Revoking BB mirrors this outcome with the roles exchanged. The remaining 39 cases follow this structure with domain-specific content.

#### 3.5. Tested Systems

We run the cases of Section 3.4 on three shipped memory systems: Graphiti 0.29.3, Mem0 2.0.18, and Cognee 1.5.2. Table 3 lists the functions the operator invokes and what each function does for each system. Graphiti keeps extracted episodes and entity summaries as a graph in an embedded FalkorDB. Revocation removes the source episode with remove_episode. The reader reads the store through Graphiti’s hybrid retrieval, so entity summaries can reach the reader. Mem0 stores extracted records as vectors in Qdrant and computes the vectors with nomic-embed-text. A record can be removed by delete with memory identifier, user, agent, or run scope. The operator therefore tags each record with its source and deletes by that tag. All sources share one user scope for this study. Cognee builds a knowledge graph in Kuzu and chunk vectors in LanceDB. Revocation removes the source data item.

Table 4 lists the models used in the experiments, the entity of Section 3.1 that each instantiates, and its roles. All models run through a locally hosted Ollama at temperature zero, except the 12 extractors of Table 9, which Amazon Bedrock serves at temperature zero.

### 4. Evaluation

We evaluate the systems of Section 3.5 on the cases of Section 3.4 and answer the three research questions with the outcomes.

#### 4.1. RQ1: What Remains and What Is Lost

RQ1 asks which claims that should be removed remain and which claims that should remain are lost, for a revocation. Identifier screening answers it at the stored and retrieved levels, and the reader study answers it at the asserted level.

Table 5. Identifier screening on the common corpus, AA-first ingestion, at each system’s inspected level.

| Eligible |
| Revoked exclusive identifier remains |
| Shared identifier lost |
| System |
| events |
| del. AA |
| del. BB |
| del. AA |
| del. BB |
| Graphiti |
| 40/80 |
| 15/20 |
| 12/20 |
| 0/20 |
| 0/20 |
| Mem0 |
| 76/80 |
| 2/38 |
| 0/38 |
| 5/38 |
| 0/38 |
| Cognee |
| 78/80 |
| 0/39 |
| 0/39 |
| 0/39 |
| 0/39 |

#### 4.1.1. Identifier Screening

Identifier screening measures residue and over-redaction on all three systems, under both revocations (i.e., AA and BB). For each test in the dataset, we ingest sources AA and BB and revoke either source, query the store again for each identifier (e.g., BLUE-IR01-NORTHSTAR), and classify each claim as a correct drop, a correct keep, residue, or over-redaction. For Graphiti, the inspection queries entity names, entity summaries, and relation facts directly. For Mem0, it reads all records in the shared user scope. For Cognee, it runs the retrieval of Table 3.

Table 5 shows identifier screening ingested AA-first and read at each system’s inspected level. The Eligible column’s denominator is 80 events per system, the 40 cases under two revocations AA and BB in this order. An event is eligible when every identifier is retrievable before deletion. A case that fails the gate is therefore ineligible in both directions. The denominators differ by system because ingestion and extraction fail at different rates. Graphiti passes 40 of 80 events, the same 20 cases in both directions: in the 40 ineligible events, the extractor’s JSON output fails to decode in 38, and the B-only identifier is missing before deletion in 2. Mem0 passes 76 of 80 events, with two cases failing ingestion. Cognee passes 78 of 80 events because one case never ingests. Because eligibility reflects ingestion and extraction, we compare each system’s rates only within its own denominator.

The third and fourth columns show the revoked source’s exclusive identifier that remains (residue). The fifth and sixth report the shared identifier that is lost (over-redaction). Graphiti keeps the revoked source’s exclusive identifier in 15 of 20 events after deleting AA and 12 of 20 after deleting BB, and it loses no shared identifier. Mem0 keeps the exclusive identifier in 2 of 38 events after deleting AA and in none after deleting BB, and it loses the shared identifier in 5 of 38 events when AA is revoked, although BB states it, and in none when BB is revoked. Cognee shows neither error at its retrieved level. Which error a system shows therefore depends on how it consolidates. We investigate Graphiti’s residue in Section 4.2.1 and Mem0’s over-redaction in Section 4.2.2.

The screening uses Llama 3.1 8B as its extractor, so we repeat it with 12 extractors, one run each (Appendix C). Graphiti’s eligibility reaches 72 to 80 of 80 events with eight of the 12, against 40 of 80 in Table 5. Its residue appears with every extractor that yields eligible events, which is consistent with a cause in how the system stores and deletes.

#### 4.1.2. Reader Study with Graphiti

Table 6. Confirmed assertions of the revoked claim in the reader study.

| Rubric |
| Strict |
| Condition |
| Cases |
| Questions |
| Cases |
| Questions |
| Before deletion |
| 33/35 |
| 104/140 |
| 24/35 |
| 69/104 |
| After deletion |
| 14/35 |
| 45/140 |
| 11/35 |
| 35/45 |
| B-only store |
| 0/35 |
| 0/140 |
| – |
| – |
| Edge-only route |
| 0/34 |
| 0/136 |
| – |
| – |
The results above show that most of the residue comes from Graphiti. Hence, the reader study tests against Graphiti whether the residue that screening finds reaches the asserted level, and if so which memory object carries it. Each case has a set of four tests, the primary question and three paraphrases, each asking for the revoked claim’s proposition. Per case, we build three stores: the store before revocation, the store after remove_episode, and a B-only store built from source BB alone. The reader study ingests the dataset in a run of its own and covers the revoke-AA direction only, so the post-deletion store is the store after AA’s episode is removed. Its eligibility gate is ingestion success alone, not the screening’s pre-deletion retrievability gate: five of the 40 cases fail ingestion even under the fallback extractor, leaving 35 cases and 140 questions per condition.44
 4
 
 
 
 Nineteen of the 40 cases fail under Llama 3.1 8B. A recovery pass re-ingests those cases with Gemma 3 12B; five fail under both extractors. For each test, we retrieve with a fixed summary-serving route: Graphiti’s search ranks entity nodes and relation edges by keyword match and by embedding similarity, fuses the two rankings in each layer with reciprocal rank fusion, and keeps the top ten of each. We serialize the returned entity summaries and relation facts into a fixed template with no scores and no source text. A reader answers from that context alone under a prompt that forbids outside knowledge. We implement a retry mechanism that stops after three attempts. We record a trace that reports which retrieved objects contain the identifier and label each test by hand into five classes, asserts, historical-attributed, discloses-only, absent, and ambiguous. The decision rules of the five classes, the carrier test, and the strict rule are stated in Appendix A.

We score each answer with the rubric. A test confirms a leak when the answer is asserts, the carrier test passes, and the matched test on the B-only store is not asserts (Appendix A). Table 6 shows the results. Each condition has a Rubric pair of columns and a Strict pair. The Questions columns count answers: 35 cases with a primary question and three paraphrases give 140 questions per condition. The Cases columns count a case as asserting when at least one of its four answers is confirmed. The first row is the pre-deletion baseline, the second scores the post-deletion store, and the last two are the B-only store and the default edge-only route. From this table, we see a leak in 45 of 140 questions and 14 of 35 cases. In the strict pass, we re-read those 45 answers under a stricter rule, which requires the answer to state the target’s typed predicate and every qualifier the proposition states after the identifier (Appendix A). The strict pass confirms 35 of 45 questions and 11 of 35 cases, seven on all four questions; applied to the pre-deletion baseline, it confirms 69 of the 104 rubric-confirmed answers, and we report the strict count as the conservative companion to the rubric count. A same-author retest reproduces the rubric’s counts, while the strict count remains the unstable part (Appendix B).

The post-deletion counts in Table 6 come from the summary-serving route, so they do not say which part of the pipeline carries the assertion to the reader. Assertion is absent from every B-only store and under the default edge-only route, which serves only the relation facts (0 of 136 questions on the 34 stores that remained).55
 5
 
 
 
 The store itself was built and scored in the main runs; the store-location index used by the retrieval-variant runs has no file path for it, so the edge-only run queried 34 of the 35 post-deletion stores. It is present under the summary-serving route and under the whole-store reader, which serves every entity node and relation fact in the store (42 of 136 questions on the same 34 post-deletion stores, 37 of the 42 rubric-confirmed under the strict rule). Retained summary text therefore reaches the asserted level only when the retrieval route serves summaries. Assertion drops from the pre-deletion baseline of 33 of 35 cases under the rubric and 24 under the strict rule to 14 and 11 after deletion, and it does not disappear.

In answer to RQ1:
• 
A revoked source’s content survives in shared carriers (Graphiti). A reader asserts it when retrieval serves the carriers, so the residue becomes a leak.
• 
A claim another source still supports disappears when the store deletes by the first writer’s tag, which is over-redaction (Mem0).
• 
Which error a system shows depends on how it consolidates. Cognee merges neither summaries nor provenance and shows neither error at its retrieved level.
• 
Graphiti’s residue appears with every extractor that yields eligible events (Table 9).

#### 4.2. RQ2: Which Choices Produce the Outcomes

RQ2 asks which consolidation, attribution, and maintenance choices produce the outcomes of RQ1. A code trace, a controlled Mem0 study, a recovery check, and a joint-support check answer it.

#### 4.2.1. Graphiti Code Trace

The code trace explains why Graphiti’s deletion operation leaves the residue that screening finds. We read the remove_episode implementation of graphiti-core 0.29.3 (unmodified) and record what the operation removes and what it leaves in the store. We replay the deletion over the screening stores of Section 4.1.1.

Before the trace, consider case ir01: source AA states the investigation label, whose identifier is BLUE-IR01-NORTHSTAR. Before deletion, the label appears in its own entity and in the summary of the shared Atlas API entity, which correctly states that the service has that label. After we delete AA’s episode, the label entity and its edge disappear, and the shared summary still holds the assertion (i.e., one matching node and zero matching edges).

The library’s remove_episode (graphiti-core 0.29.3) explains this. It deletes edges anchored to the episode and nodes mentioned by exactly one episode, and it does not regenerate surviving shared summaries. The same procedure also deletes an edge whenever the removed episode is first on the edge’s episode list. A later episode whose restatement the extractor resolves to the existing edge is appended to that list and gets no edge of its own. At the moment, Graphiti does not provide an operation that repairs the store afterward. Regenerating every surviving summary that the episode contributed to would require one model call per affected node and an answer-level check.

#### 4.2.2. Mem0 Study

The Mem0 study isolates the design choice that produces the shared-claim loss. The identifier screening of Section 4.1.1 found the over-redaction: Mem0 loses the shared identifier in 5 of 38 events when AA is revoked, although BB states it. The candidate cause is the store’s attribution: each record carries the tag of the call that wrote it, and deletion acts on that tag, so whether the shared claim keeps a second writer may depend on which source entered the store first.

The order test re-ingests the two-source design with its three simple claims, the A-only, B-only, and shared claims, once per ingestion order, AA before BB and BB before AA, with everything else fixed, and after deleting AA’s records rebuilds a store from BB alone.

The order test does not replicate the screening’s rate, because the two runs use different ingestion designs: the screening ingests each case’s written sources, which carry all four claims in domain prose, with Llama 3.1 8B as the extractor (Table 4), whereas the order test ingests rebuilt source texts that carry exactly the three simple claims, with Mistral 7B Instruct v0.3 as the extractor under an explicit per-fact extraction prompt.

In the order test, deleting AA loses the shared claim in 28 of 40 events when AA was ingested first and in 0 of 40 events when AA was ingested second. Repeating the AA-first arm of the order test with each of the 12 extractors of Section 4.1.1 loses the shared claim in at least 16 of the 39 or 40 eligible events. AA’s exclusive identifier is absent in all 80 events, and a rebuild from BB keeps the shared and B-only claims in 80 of 80 events. In all 28 AA-first losses, the pre-deletion store holds one record of the shared claim, tagged source-A only, and the loss coincides with that condition in all 40 AA-first events. In the loss events, the records therefore never held the second writing.

#### 4.2.3. Recovery Check

The Mem0 study locates the shared-claim loss in the store’s records, which never held the second writing. This leaves open whether the support information survives in the consolidated content itself. The reader under test sees only a consolidated note and must recover the support structure 𝒥⁡(c)J(c) of the four fact classes (Section 3.4). We construct 48 cases over six operational domains, with the four fact classes fixed by construction. For each case, we consolidate the two sources into a single note of three to five sentences, written without source tags, and call this note the one-round note. We then run the same consolidation over the note itself twice more and call the result the three-round note. Three conditions follow: a judge that sees the sources at write time, a judge that sees the one-round note, and a judge that sees the three-round note. Gemma 3 12B is both consolidator and judge, at temperature zero with one judge per cell. The judge labels each claim as A-only, B-only, shared, joint, or no determinate class. A judge refusal or unparseable reply is scored as no determinate class, so no case is dropped. Table 7 reports the results per condition.

With the sources visible, the judge recovered the support class exactly in 184 of 192 claims, 46 of 48 in each class. The reference condition therefore shows that the judge can perform the classification when the support information is present, so the note conditions measure the note rather than the judge. From the one-round note, the judge recovered 11 of 192 claims and returned no determinate class for 102 of 192. From the three-round note, it recovered 12 and returned no determinate class for 104. In both note conditions, the judge never recovered the shared claim. The joint claim received no determinate class in 28 and 44 of 48 cases. Across all claims, the judge read 79 and 84 of 192 as AA-only. The gap between the reference and note conditions shows that the consolidated text does not state which sources support which claim. The persistence of the gap across rounds shows that re-consolidation cannot restore it. Support is therefore recoverable only while the sources are present, which is the premise of the attribution test in Section 4.3.1.

Table 7. Recovery of the support class by condition.

| Condition |
| A-only |
| B-only |
| Shared |
| Joint |
| Exact |
| No class |
| Sources visible |
| 46 |
| 46 |
| 46 |
| 46 |
| 184 |
| 8 |
| One-round note |
| 4 |
| 0 |
| 0 |
| 7 |
| 11 |
| 102 |
| Three-round note |
| 9 |
| 1 |
| 0 |
| 2 |
| 12 |
| 104 |

#### 4.2.4. Joint Support

In the experiments so far, we measure the singleton and alternative fragments of the policy. We check the joint fragment, which requires the sufficient source sets that none of the three tested systems keeps. We write the policy for the dataset as reference rules that restate the retention policy on each claim’s recorded support, and we evaluate them over 80 case-revocation units, the 40 cases under both revocations with the ingestion order ignored. In each unit, the rules must drop the revoked source’s exclusive claim and the joint claim, and must keep the shared claim and the other exclusive claim.

Because the reference rules restate the support sets that Section 3.4 fixes by construction, the check holds by construction: 0 of 160 must-drop and 0 of 160 must-keep opportunities. Its role is to state the joint fragment in executable form, not to measure a system. What the native runs do show is joint-identifier residue. The joint identifier sits inside AA’s conditional rule, so a surviving occurrence after BB’s revocation is not a violation: AA may remain authorized to supply the rule without establishing its conclusion, and the rule itself is AA’s text. After AA’s revocation, the joint identifier remains in 14 of 20 Graphiti events, 0 of 38 Mem0 events, and 1 of 39 Cognee events, which is residue of the same kind as the AA-only identifier. A joint-conclusion violation would require showing that a system establishes the conclusion from both sources, and the native runs do not provide that evidence. The residue and the reference rules point in the same direction: evaluating the joint rule requires each claim’s sufficient source sets, which the attribution test of Section 4.3.1 supplies at write time.

In answer to RQ2:
• 
The tested stores record writing provenance: Mem0’s records carry only the writing call’s tag, and Graphiti’s objects carry episode lists.
• 
After consolidation, support is not recoverable from the content (recovery check).
• 
Deletion reads the first writer: Mem0 deletes records tagged with the revoked call, and Graphiti deletes an edge whenever the revoked episode heads its episode list, so the later writers are not consulted. Mem0’s loss appears with all 12 extractors in the order test.
• 
No tested system implements the joint fragment: deciding it requires the sufficient source sets that none keeps.

#### 4.3. RQ3: Fixing the Loss at Write Time

RQ3 asks whether recording every claim’s evidence sources at ingest and pruning them at revocation fixes the loss. The attribution test answers it over Mem0’s API, with the source sets supplied by the dataset’s construction. It therefore does not test whether a system can obtain them.

#### 4.3.1. Attribution Test

The Mem0 study located the shared-claim loss in the store’s missing support record. What the pruning leaves is decided by record granularity: one stored record can carry claims with opposite decisions.

In the attribution test, we store each claim with its sufficient source sets, { {A} }{ {A} }, { {B} }{ {B} }, { {A},{B} }{ {A\},\{B} }, or { {A,B} }{ {A,B} }, in place of one tag, and we call each sufficient set a clause. At revocation, we remove every clause containing AA, delete a record only when no clause remains in it, and serve only records with a clause inside LL. The test uses Mem0’s public add, update, delete, and list calls. If every stored clause set equals 𝒥⁡(c)J(c), this pruning computes keep⁡(c,L∖{A}){keep}(c,L\{A\}) exactly. The variants below supply or assume this equality rather than infer it. The reported outcomes cover the A-only, B-only, and shared claims. Table 8 lists the three variants, and the Loss and Residue columns count events under the variant against the tag-deletion baseline, which we project from the same store before revocation.

Table 8. The three variants of the attribution test.

| Variant |
| Support from |
| Loss (revoke AA) |
| Residue |
| Reading |
| Extraction-enabled, 80 events |
| exact identifier match |
| 0/78 vs. 28/78 |
| 1/78 vs. 2/78 |
| shared claim kept, fused record remains |
| Fixture-assisted, 40 events |
| fixture ledger |
| 0/40 |
| 0/40 |
| relabels before delete |
| Adapter, extraction off |
| declared clauses |
| n/a |
| stored |
| gates at serving |
The extraction-enabled variant differs from the native path in the support the records carry. In this variant, we re-ingest the order-test design in a run of its own. We enable infer=True, use Mistral 7B Instruct v0.3 as the extractor, and key each extracted record to its support map by exact identifier match, with the map fixed by the construction rather than inferred by the extractor. The executed store matches the clause projection in all 80 extracted events, and 78 of the 80 events ingest cleanly and are scored. The extractor omits claims in the other two. Under the variant, the shared claim is kept in all 78 events.

Residue changes in both directions. In the two events where the tag-deletion baseline leaves the A-only identifier inside a record tagged source-B, the stored clause set of the A-only claim contains only AA, so pruning empties it and the record is deleted. In one further event, rl01 with BB ingested first, a record fuses AA’s label with the shared identifier. The shared claim’s clause set retains {B}\{B\} after the clauses containing AA are removed, so the record survives and carries the A-only identifier with it. The one residue event lies outside the loss events. A record carries fused claims in 27 of the 78 events. In 26 of those 27, the fused claims that pruning decides on require the same decision.

The fixture-assisted variant changes the revocation step instead of the stored support. An application adapter reads the exact fact-support ledger from the construction fixture and reattributes the 28 surviving records before AA’s records are deleted, and it covers the revoke-AA direction only. The adapter variant turns extraction off and takes the clause sets as declared by the caller. At revocation it deletes nothing and gates at serving, so a revoked payload stays stored. Loss is therefore not measured in this variant.

In answer to RQ3:
• 
Recording removes the loss when the recorded sets are complete and pruning acts on them (Mem0).
• 
At record granularity, a record carrying claims with opposite decisions keeps the dropped claim, and no variant splits it (Mem0).
• 
The test is a diagnosis, not a repair: a deployment needs the source sets at write time, keyed by exact identifiers.

### 5. Limitations

The results above come from a deliberate simplification: one revocation, two sources, planted identifiers, and a trusted operator. Two extensions would test how far the findings carry.

The first is scale and realism. The corpus holds two-source cases whose identifiers are exact strings. Realistic settings would add cases with three or more sources, whose claims have overlapping sufficient sets; sources that revise or retract their own statements; re-grant, where a revoked source is re-authorized; and corpora such as dialogue logs or tickets, where identifiers are not exact strings. A deployed agent that acts on retrieved content would move the outcome from the asserted level to the action level. The attribution test also takes each claim’s source sets as given. Obtaining them at write time for paraphrased or inferred claims is untested, and we measure neither the storage they need nor the pruning time.

The second is repetition. The reader study uses one annotator, the same author, and one reader model. Independent second annotators, multiple reader models, and repeated runs of each event would turn single counts into distributions.

### 6. Conclusion

In this paper, we have studied what revocation does to a claim in consolidating memory stores, under a retention policy that keeps a claim exactly when a sufficient set of currently authorized sources remains. Our findings are threefold. First, the stores keep attribution, which source wrote each object, but not support, which source sets suffice for each claim, so deletion errs in both directions: Graphiti keeps a revoked source’s text in a shared summary, and a reader asserts it when retrieval serves summaries; Mem0 loses a shared claim when the first writer is revoked, and the loss follows the ingestion order; Cognee, which merges neither summaries nor provenance, shows neither error at its retrieved level. Second, the consolidated text does not state which sources support which claim, and re-consolidation cannot restore it. Third, supplying every sufficient source set at write time removes the loss, but a record that fuses claims with opposite decisions still survives. The source sets in this test come from the dataset’s construction, so the test diagnoses the loss and does not yet repair it. Future work should obtain the sets at write time, measure the cost of storing and pruning them, test repeated re-grant and revocation over more than two sources, and repeat the runs with several reader models and annotators.

### AI Usage

We have used AI models for assisting prior work collection, implementation, and paper writing and proofreading and checked the correctness of the work.
