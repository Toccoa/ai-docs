# 原文存档｜The Cost of Incomplete Schemas: Write-Time Reconciliation in LLM-Agent Memory Systems

> 来源：arXiv 2612.46553（Independent Researcher / Technical University of Munich）　｜　日期：2026-12-29　｜　作者：Abhishek Chauhan, Jawid Baktash
> 原文链接：https://arxiv.org/abs/2612.46553
> 说明：本文件由 arXiv LaTeXML HTML 清洗生成：正文、表题、图注与表格文字保留，全部数字按原文保留；不含参考文献列表；公式以上下文 LaTeX 文本保留；图注中由 LaTeXML 宏占位符生成的不可读内容已省略。

---

## Abstract

Abstract Memory systems for LLM agents increasingly delegate to code—rather than to the model itself—the decision of which existing item new information should replace, thereby maintaining a single current value per key. The suitability of this rule depends entirely on the quality of the defined keys. We analyze what a declared schema must provide to make this rule safe, using Vayl, an open-source memory layer whose rule and schema can be configured independently. With a scripted extractor, the rule removes all obsolete values left by unlinked updates (200 of 200 cases); however, when names drift, it erroneously removes valid items from undeclared lists (600 of 800 cases). Using three real extractors (Claude Haiku 5.5, Claude Sonnet 5.6, and Qwen3.5-9B; 22,266 calls; protocol defined before execution), we observe that, for lists, declaring slots by name alone is worse than making no declaration at all: the rate of lost valid items rises from 6.1% to 16.7%, from 0.6% to 38.3%, and from 31.7% to 82.2%, respectively. Adding aliases and explicitly indicating which slots are lists reduces these losses to 0%, 0%, and 1.7%. On 200 real changing facts from StaleBench, the results are mixed. Naming slots loses more current values for two models but slightly fewer for the third; this is primarily because the Claude models retain unresolved contradictions for review. Declaring every slot a list keeps nearly all ended (obsolete) values active for the two models that respect the declared names, while the effect on the third model remains minimal. Adopting a rule that gives priority to the most recent declaration—a rule derived from these facts and then tested on 200 new cases—reduces missed current values from 47% to 3% where a current value exists (Haiku, nothing declared). Consequently, a schema must explicitly specify multiplicity—not just slot names—and the extractor must be designed to conform to that schema. An initial comparison with Mem0 and Graphiti is provided in the appendix.

## 1 Introduction

Recent studies on large language models (LLMs) describe applications such as personal assistants and question-answering systems [1]. Persistent memory enables LLM-based agents to retain information across different sessions, thereby extending the retrieval-augmented generation (RAG) paradigm [2] to encompass evolving interaction histories [3, 4, 5]. Furthermore, this persistence introduces challenges regarding the information lifecycle. Consider an agent that notes a team uses Zustand for state management, only to later discover that the same team has migrated to Redux Toolkit. Both statements relate to state management, yet only one is current. If both remain stored at the same level, the mechanisms for similarity ranking and information synthesis must be capable of reconstructing the history of updates; otherwise, the agent might—with complete confidence—propose a decision that has, in fact, already been superseded (Figure 1a).

Poikarayil et al. demonstrate that interference from obsolete data also manifests during the reading phase: an outdated, competing piece of information can impair response selection, even when the most recent information is retrieved. Furthermore, such data can be more detrimental than unrelated information that consumes an equivalent amount of evidence-related resources [7]. Filtering during the reading process and employing more robust reading models address how a response model manages evidence of varying degrees of currency. We pose a complementary question: could the writing phase determine the lifecycle of each assertion before it is made available, such that obsolete versions never become part of the current set of beliefs?

Position. Enforcing one current value per key at write time is not new. Concurrent systems do so with a functional-key invariant over inferred keys [8] or by deterministic supersession on subject–relation keys [9]. Both name the same bottleneck: whether the key was assigned correctly. We study that dependency. Vayl can take its keys, aliases and multiplicities from a declared schema, and we ask what such a schema must contain before the rule is safe, and what an incomplete or wrong one costs. The answer is not the obvious one: with three real extractors, a schema that only names its slots loses more valid list items than no schema at all.

What is new. Not the rule, nor the use of code to apply it. New, as far as we could find, are (a) a controlled comparison that holds the rule fixed and varies only what the schema declares (names, aliases, multiplicity); (b) the finding that names without multiplicity can do more harm than no declaration; and (c) the observation that a declaration has no effect unless the extractor adopts it, which can be measured. The system is the instrument for these tests, not the claim.

Thesis. A language model is necessary for interpreting the meaning of an utterance, but it need not be solely responsible for managing the state of memory. Invariants definable over facts—such as allowing only one active value per unique-value field, or removing an element without replacing it—should be part of the application code. Vayl [22] implements this separation: the model proposes facts and operations, while a deterministic engine validates and applies them.

These invariants do not serve as a substitute for the quality of the extraction process. They operate on the subjects, domains, and operations provided by the model; consequently, if a subject is incorrectly identified, a single attribute might end up split across two different fields. Their utility is more specific and verifiable: once it is established that two assertions compete for the same field, the outcome no longer depends on whether or not the model “thought” to link them to one another. Our contributions are:

- 1. a fact model oriented around “slots” and a vocabulary of operations that distinguishes between replacement, deletion, coexistence, history, and unresolved proposals;
- 2. an implementation that enforces these distinctions at the code level;
- 3. an ablation—independent of the specific model—of the core “same-slot” rule, with and without a declared schema, which shows the failures it removes, those it cannot reach, and those it causes; and
- 4. an experiment with three real extractors, on conversations we wrote and on public data, that measures what each part of a schema changes. Its predictions were committed before the runs, and two of the four did not hold for every model. It also exposed two weaknesses in our system, whose repair we test on new facts.

Points 1 and 2 describe the system under study. Point 3 tests the mechanism: how the code behaves in response to a given proposed operation. Point 4 is empirical. It concerns the stored state of one system, not a ranking of memory systems. Our work builds on established concepts: temporal storage, event sourcing, graph-based memory, and the concurrent write-time systems discussed next.

## 1 Related Work

Agent memory. MemGPT manages the context window as a resource backed by a hierarchical memory system [3]. Mem0 extracts and retrieves conversational memories and employs an LLM-based update resolution mechanism, which selects from add, update, delete, and noop operations—including a graph-based variant [4]. Consequently, it is not a system intrinsically limited to an “append-only” mode; our observations of “append-like” behavior (Appendix B) apply only to the specific configuration and workload we ran. Zep is built upon Graphiti, a temporal knowledge graph that preserves historical relationships [5]. While graphs are well-suited for queries that require traversing structures, they rely on the ability to express information through “entity–relation–entity” edges. Our approach differs in its emphasis: the unit of reconciliation is an “attribute slot,” whereas graph edges serve as an optional projection.

Conflict resolution during writing. This approach is the closest to the work presented here, representing a largely competing methodology. MoM [8] maintains versions within a provenance graph and enforces a functional key invariant, ensuring that no key is associated with two valid values simultaneously; furthermore, the system rolls back erroneous updates when a subsequent message invalidates them. In scenarios involving long revision chains, its validation mechanism—applied at the time of writing—proves more efficient than an approach based on validation during retrieval. However, when tested on real-world historical data, its performance is lower, as some updates evade the extractor, leaving obsolete values associated with variant keys. When two reports conflict and there is insufficient information to determine which is more recent, the system may keep both active until a later message provides the means to distinguish between them. The system derives keys from vector representations (embeddings) and merges those that exhibit a certain degree of similarity—defined as a cosine similarity of at least 0.72—with this operation validated by a model that analyzes only the two entities in question. Yadav [9] proposes a deterministic resolution method based on normalized “subject-relation” keys, demonstrating that embedding-based similarity is insufficient to distinguish between a contradiction and a reformulation. Their extractor focuses on statements containing a single modifiable value; while this key-based approach covers nearly 97% of such patterns, the figure drops to 44% for natural language text, where sentences may contain multiple values. The study identifies the extraction phase, rather than the resolution rule, as the primary limiting factor. TOKI [10] approaches the resolution of contradictions as a form of concurrency control during write operations, applied to “subject-predicate” keys and utilizing typed operators alongside defined isolation levels. In this model, two facts are considered contradictory if they share the same subject and predicate but differ in their object; consequently, each predicate retains only a single valid value. For instance, in its use case, the system processes two medication records for the same patient by consolidating them into a single, current value. LatticeMind [11] merges assertions regarding the state of a software system—provided they share the same entity, slot, branch, and environment—resorting to a model only when conflicts cannot be resolved otherwise. MemTX [12] validates beliefs transactionally and corrects the effects stemming from any belief that is subsequently retracted. CRT [13] arbitrates between writes performed by different agents without relying on a model, while retaining both assertions when it is impossible to distinguish between them. We operate on the principle that the code—rather than a model—should manage the transition, without establishing any fixed priority. Our approach is distinguished by how the key is defined: one can declare a “slot,” complete with its aliases and multiplicity, while any undeclared elements fall under the “open-world” assumption. We isolate the specific effects associated with such a declaration. These systems inherently postulate the existence of a single value for every key. Two of these studies touch upon the cost incurred by this approach: when MoM interprets each repetition of a subject as an update, the precision of queries requiring multiple values drops from 29.3% to 15.2%; similarly, when Yadav merges nearly identical facts, recall decreases with respect to static knowledge. We have not found any prior controlled studies specifying which elements a schema should include to avoid this cost, although this is a very rapidly evolving field.

## 2 Vayl Reconciliation Model

### 2.1 Facts, Locations, and Invariants

We define a memory statement as follows:

| | f=(i,s,v,c,k,\tau,q,p,m), | |

where i is the identifier, s the subject, v the value, c the scope, k\in\{\text{state},\text{event}\} the type, \tau the temporal interpretation, q the source statement, p the provenance, and m the metadata. This n -tuple is conceptual in nature; different implementations do not necessarily populate every field in the same way.

A location (or slot) is defined by the pair (s,c). The scope allows for the distinction between facts that can coexist—for example, different plans within two separate applications. Three cases with distinct semantics are identified:

- • Single-value state: within a given location, only one statement can be ACTIVE; any replacement invalidates the previous statement and establishes a link to it.
- • Multi-value state (e.g., allergies or affiliations): multiple elements can coexist; removing one affects only that specific element.
- • Events: occurrences accumulate without replacing one another, except in locations defined as single-value.

By default, subjects are governed by an "open-world" assumption. An optional schema allows for the association of declared names and aliases with canonical locations, while simultaneously defining multiplicity, category, the storage mode for literals, the confirmation policy, and constraints across different locations. The normalization process accounts for variations in spelling and punctuation, without assuming that predicates with different names are equivalent. There is also an optional mechanism—disabled by default—for fragment resolution, which merges only those "state"-type facts that share the same scope and value, and whose subjects have nearly identical representations.

### 2.2 Operations and Validity Period

For each extracted assertion, the system proposes an operation derived from this vocabulary and then verifies it:

| add | Introduces a new persistent fact. |
| dedup | Identifies a reformulation. |
| refine | Adds specific details to an existing fact. |
| supersede | Replaces a current value, while maintaining a link to it. |
| coexist | Retains both elements under different scopes or meanings. |
| flag | Marks a change that is unresolved or subject to conditions. |
| skip | Ignores elements that do not constitute assertions (e.g., questions, hypotheses). |
| archive | Records a fact that was valid in the past as a historical element. |
| retract | Terminates a fact without replacing it. |

Persisted statements can be classified as ACTIVE, FLAGGED_CONFLICT, SUPERSEDED, or HISTORICAL. A retraction marks the target element as SUPERSEDED and records an associated HISTORICAL trace, without leaving any active value in effect. This differs from supersession, which establishes a new active value. A "valid-time gate," applied during a write operation, makes it possible to distinguish between the time when a fact was true and the time when it was asserted. A description referring to a past point in time (for example, "we used to use X") is archived and cannot overwrite the current state. An intention directed toward the future does not automatically become an active truth; instead, it is flagged or subjected to a predefined confirmation policy. Explicit deletion constitutes an exception to the rule regarding the past: an assertion such as "the service no longer exists" may result in the deactivation of the currently active element.

### 2.3 Deterministic Engine

This section describes commit 8d1acba (November 12, 2026). The experiments in Section 3.3 used later revisions with the same rule (Appendix A); the pilot in Appendix B used an earlier, more limited one (59f217b, July 26, 2026).

For each write operation, the extraction model receives the statement, available context regarding the owner and the source, and a bounded set of relevant active facts. The model returns candidate facts, which include their scope, type, temporal reference, confidence level, proposed operation, and target item. The core process—comprising LLMMemory.add followed by its application phase—normalizes these candidates, resolves declared slots, and applies rules concerning temporality, events, reformulations, retractions, confirmations, and slot management, all before modifying the state. Known action synonyms are mapped to their equivalents, while unknown actions are marked using flags.

The deterministic slot-management mechanism (same-slot enforcement) examines the entire set of active elements, even when the model has only had access to a limited subset during response generation. Consequently, if an extractor classifies an update as an “addition” or omits the identifier of the target element, this does not, by itself, result in two active values coexisting in a slot that only supports a single value. The uncertainty threshold is more restrictive than the invariant: explicit labels (flag) are retained (Section 3.7 later narrows this), as are proposals of the type supersede, refine, or coexist that have a confidence level below 0.7. Nevertheless, a low-confidence add operation that conflicts within a single-value slot will replace the current value, unless a source-specific policy or a confirmation policy prevents this. We consider this a weakness rather than a feature. The rule was written for extractors that mislabel clear updates, but a low score is also the only sign that an update may be misread, and supersede at the same confidence would be held. Holding low-confidence adds that collide is the consistent choice. In our experiments it would have changed nothing: no such write occurred (Section 3.6).

Worked example. Let the slot (state library, web app) hold an active value, Zustand. “We moved to Redux Toolkit” yields a present-tense replacement: Redux Toolkit becomes active and Zustand becomes superseded, with a link between them. “We used to use MobX” is past-valid, so it is archived and Redux Toolkit remains current. “We might switch next quarter” is a future intention and does not become current. “We dropped Redux Toolkit” names no successor, so the value is retired, a tombstone is recorded and the slot is left empty. The same words in another scope, such as a mobile app, address a different slot. These are the intended semantics when extraction identifies subject, scope and time correctly.

Other rules deduplicate restatements and stop events in free-form or list slots from overwriting one another. For a colliding add, however, recency decides; Section 3.1 measures the consequences.

### 2.4 Controls, restrictions, and verification

The following functionalities are configurable; their activation in performance benchmarks is not guaranteed. Origin policies may grant trust to authorized structured inputs, or alternatively, specify that content—whether pasted, retrieved, or generated via tools—should be treated merely as a proposal for specific slots. The confirmation process may encompass all changes, only those involving uncertainty (e.g., nuanced or negated statements, future-oriented claims, or low-confidence entries), or focus specifically on deletions and modifications, while allowing the addition of new items to a list to proceed directly. A reviewer confirms or rejects the held items; thus, the review burden is a design trade-off: stricter policies protect the current state but result in a higher number of pending updates.

Restrictions affecting multiple slots are evaluated against the state that would result from applying the changes. If an action violates any restriction, the associated changes are grouped into a single, linked proposal, which must be approved or rejected in its entirety and is subject to re-verification at the time of approval.

With a declared schema, a second pass of the model can issue verdicts based on verified citations: an operation is permitted only if the supporting citation appears verbatim (after normalizing case and whitespace) within the message and is subsequently processed by the same engine. An independent escalation mechanism analyzes the message and current values without having access to the proposal; where it is enabled, automatic application requires its reading to agree. These passes involve additional calls to the model. They were off in every experiment here, and their accuracy is not evaluated in this document.

### 2.5 Storage, Retrieval, and Graph Projection

SQLite or PostgreSQL store the statements along with their status, substitution bindings, original text, source, and timestamps. Write operations affecting multiple rows are transactional; write access to the same memory space is serialized via an internal process-level lock (in SQLite) or a transaction-level advisory lock (in PostgreSQL). The storage system inserts and updates modified rows without altering the history; it also supports tenant-specific namespaces and encryption of data at rest. The hot path loads only active or flagged rows; historical data is retrieved only when necessary. Smaller working datasets can be transferred in their entirety to the model responsible for generating the response. For larger datasets, reciprocal-rank fusion is used to combine semantic and lexical rankings, allowing for the definition of critical categories that are exempt from top-k truncation. Optionally, a projection in Neo4j stores entity–relation–entity edges, which are marked invalid when a statement is replaced or retracted; this system also enables the retrieval of an entity’s neighborhood. This projection serves as a complement to—not a replacement for—the statement store.

## 3 Evaluation

We first test the rule and the schema with a scripted extractor, where the outcome follows from the code. We then repeat the schema comparison with real models, on conversations we wrote and on public data. An earlier pilot comparison with other systems is in Appendix B.

### 3.1 Ablation of the same-slot rule

We replaced the extraction model with scripted operations on 200 tracks, each one attribute of a simulated user that is stated and then revised three times (800 writes; the workload of Appendix B), and ran the real engine with its deterministic same-slot search on or off. No model or retrieval is involved. Each condition fixes what the extractor “says” (Table 1).

| Scripted revision | Rule on | Rule off |
| Tracks left with a stale active value (of 200) |
| supersede with correct target | 0 | 0 |
| add, no target | 0 | 200 |
| add, no target, confidence 0.4 | 0 | 200 |
| add, subject name changes each time | 200 | 200 |
| Valid items lost (of 800) |
| add to an undeclared list | 600 | 0 |

> Table 1: Same-slot rule ablation (deterministic; scripted extractor).

Results were identical at the two engine revisions of Section 2.3. They follow from the code by design, and that is the point: they verify what the rule guarantees. It removes dependence on the model linking an update. It gives no protection against subject fragmentation. It overwrites legitimate multiple values unless the slot is declared multi-valued, and it applies even a low-confidence add. They do not show how often a real extractor produces each case.

### 3.2 What a declared schema changes

Both failures we described above—names that drift and list items that disappear—come from the key, not from the rule itself. To isolate that, we reran the unlinked, drift, and list conditions with the rule enabled and changed only the declared schema (Table 2).

| | Unlinked | Name drift | List |
| Declared schema | (stale) | (stale) | (lost) |
| None | 0 | 200 | 600 |
| Name only | 0 | 200 | 600 |
| Name, 1 of 3 aliases | 0 | 200 | 600 |
| Name, all 3 aliases | 0 | 0 | 600 |
| As a list, all aliases | 200 | 200 | 0 |

> Table 2: Rule on, varying the declared schema (deterministic; scripted extractor). Stale: tracks of 200. Lost: valid items of 800.

Aliases fix drift only when they cover every name the extractor actually uses. In our setup, missing even one name leaves a stale value in every track, since each track draws on all four names. Declaring multiplicity simply swaps one failure for another: a slot marked as a list keeps all 800 items, but if the attribute is really single-valued, every unlinked update leaves the old value active. So the rule shifts the burden: instead of linking every update, you declare each slot correctly once. As before, these outcomes follow directly from the code. The next question is how often a real extractor lands in each case, which we measure next.

### 3.3 Real extractors: design

Question. Does declaring slots help or harm when a model, not a script, names the subjects? The plan, including the predictions and the condition under which we would drop our claim, was committed before the runs, and its later changes are dated in the same file (Appendix A).

A. Constructed conversations. Each simulated user states four single-valued attributes (database, cloud provider, team lead, error monitoring), each revised three times, and two lists (SDK languages, offices) that gain four items and lose one, about 27 messages in random interleaving. One message is a plan that must change nothing. The change lines avoid repeating an attribute’s name. Every schema receives the same messages: none; names (name and one-line description); partial (the full declaration for half of the attributes, rotating by run); and full (names, descriptions, aliases and which slots are lists). In Vayl a declared slot holds one value unless it is marked as a list, so names declares both list attributes as single-valued by omission. There are ten users per run and three runs.

B. StaleBench. StaleBench [17] renders dated Wikidata facts as sentences. We drew 100 subjects whose attribute has several current values, such as a footballer’s club and national team, and 100 with one. Each subject has its own memory and receives its sentences in time order. The conditions are none, names, and lists (the same names, all declared as lists). There is no full schema because no per-slot declaration is right for everyone: the same relation holds one value for some subjects and several for others. We excluded facts whose values cannot be told apart by name, and facts where one value may have replaced the other within the final year.

Scoring. We score the stored state, not a written answer, so retrieval and an answering model play no part. A value counts as held if an active fact names it and does not say it is over. Lost is the share of current values that are not held; stale is an ended value that still is. Each reply is logged, and all scores are recomputed from the log by replaying it through the engine. Intervals are 95% bootstraps over whole memories, paired across schemas. The optional verification passes are off.

### 3.4 Results on constructed conversations

| | | None | Names | Partial | Full |
| Haiku 5.5 | Lost (%) | 6.1 | 16.7 | 1.7 | 0.0 |
| | Stale (%) | 11.7 | 0.0 | 7.2 | 1.1 |
| | Names | 2.49 | 1.30 | 1.83 | 1.25 |
| Sonnet 5.6 | Lost (%) | 0.6 | 38.3 | 0.6 | 0.0 |
| | Stale (%) | 4.4 | 0.0 | 1.1 | 0.0 |
| | Names | 2.10 | 1.00 | 1.50 | 1.01 |
| Qwen3.5-9B | Lost (%) | 31.7 | 82.2 | 32.2 | 1.7 |
| | Stale (%) | 11.7 | 0.6 | 8.3 | 4.4 |
| | Names | 1.49 | 1.04 | 1.28 | 1.01 |

> Table 3: Test A: three runs of ten users per cell. Lost: valid list items not held (of 180). Stale: attributes with an ended value still active (of 180). Names: subjects used per attribute (1 = no drift).

Names alone are worse than nothing for lists (Table 3). Declaring names raises the loss of list items by 10.6 points for Haiku (95% interval 4.4 to 17.2), 37.8 for Sonnet (27.2 to 48.9) and 50.6 for Qwen (41.7 to 59.4). This was our main prediction, and it holds for all three models. The names do what they are meant to do: the extractor stops inventing subjects, and stale attributes fall to between 0 and 0.6%. That is also why items are lost. Without a schema, a model often gives each item its own subject, such as lisbon_office, and separate subjects cannot overwrite each other. The Claude models split 58 of 60 lists this way, Qwen 16 of 60, which fits Qwen losing the most items with nothing declared. Once every office is filed under office, a slot not declared as a list keeps one of them.

Multiplicity repairs it. The full schema loses 16.7, 38.3 and 80.6 points fewer items than names alone, with every interval clear of zero, and keeps the reduction in stale values. In the partial condition, 29 of the 30 stale attributes are in the undeclared half (Haiku 13 of 13, Sonnet 2 of 2, Qwen 14 of 15): the benefit reaches only what is declared.

### 3.5 Results on StaleBench

| | | Several current | One current | |
| Model | Schema | Lost | Ended | Lost | Ended | Used |
| Haiku 5.5 | None | 39.5 | 41.4 | 57.0 | 64.6 | – |
| | Names | 55.4 | 19.5 | 72.0 | 50.0 | 98.4 |
| | Lists | 3.0 | 99.4 | 5.0 | 97.6 | 99.3 |
| Sonnet 5.6 | None | 49.8 | 34.9 | 77.0 | 57.3 | – |
| | Names | 45.9 | 26.6 | 67.0 | 50.6 | 99.9 |
| | Lists | 3.4 | 98.8 | 2.0 | 98.8 | 100.0 |
| Qwen3.5-9B | None | 49.4 | 13.0 | 13.0 | 14.6 | – |
| | Names | 59.7 | 1.2 | 9.0 | 6.7 | 1.1 |
| | Lists | 53.2 | 2.4 | 8.0 | 8.5 | 4.2 |

> Table 4: Test B: StaleBench facts, one pass. Lost: current values not held. Ended: values that ended but are still active. Used: writes filed under a declared name. All in %.

Names against nothing: mixed. On facts with several current values, names alone lose more of them for Haiku (+15.9 points, 8.7 to 23.3) and Qwen (+10.3, 4.8 to 16.0), as predicted. For Sonnet they lose slightly fewer ( -3.9, -7.2 to -0.8 ), so the prediction fails there (Table 4). On facts with one current value, which we made no prediction about, names raise the loss for Haiku (+15.0, 6.0 to 24.0), lower it for Sonnet ( -10.0, -18.0 to -3.0 ) and leave it unclear for Qwen ( -4.0, -9.0 to 0.0).

Declaring everything a list keeps ended values active for Haiku (+79.9 points over names, 73.9 to 85.3) and Sonnet (+72.2, 64.4 to 79.8), as predicted. It has no clear effect for Qwen (+1.2, 0.0 to 3.3), so this prediction fails too.

Two explanations, found after the runs. Both come from the logged replies, and we treat them as exploratory. (i) A declaration works only if the extractor adopts it. Told to use sports_team, Qwen wrote subjects such as mohamed_salah_sports_team: 1.1 to 4.2% of its writes reached a declared slot, against at least 98.4% for the Claude models. In Test A, where no person is named as the owner of the record, Qwen used the declared names in 99% of writes. (ii) The Claude models lose values by waiting, not by deleting. StaleBench’s sentences state a value without saying that anything changed, and we passed them without dates. Vayl’s prompt asks the extractor to flag such a contradiction rather than guess. Of the values with one current answer, Haiku and Sonnet left 54 to 73% held for review under none and names, and none was replaced or removed. Qwen never flagged; it replaced, which served single values well (8 to 13% lost) and several values badly.

### 3.6 The same replies under other write rules

| Schema | Write rule | Haiku | Sonnet | Qwen |
| None | Same-slot | 6.1 / 11.7 | 0.6 / 4.4 | 31.7 / 11.7 |
| | Model’s links only | 6.1 / 11.7 | 0.6 / 4.4 | 9.4 / 94.4 |
| | Keep everything | 6.1 / 96.7 | 0.6 / 100 | 5.0 / 98.3 |
| | Merge names ( \geq 0.95) | 6.1 / 11.7 | 0.6 / 4.4 | 31.7 / 11.1 |
| | Merge names ( \geq 0.80) | 23.9 / 10.6 | 12.2 / 3.9 | 51.7 / 7.2 |
| Names | Same-slot | 16.7 / 0.0 | 38.3 / 0.0 | 82.2 / 0.6 |
| | Model’s links only | 0.0 / 3.3 | 0.0 / 2.8 | 3.9 / 90.0 |
| Full | Same-slot | 0.0 / 1.1 | 0.0 / 0.0 | 1.7 / 4.4 |
| | Model’s links only | 0.0 / 1.1 | 0.0 / 0.0 | 1.7 / 70.6 |

> Table 5: Test A replies replayed under other write rules: lost list items / stale attributes, in %.

Because every reply is logged, we can apply the same replies under other rules (Table 5). The replies were produced while the real rule was on, so this approximates what each rule would have led to.

How much the rule matters depends on the extractor. Of the replacements the engine applied, the extractor had linked 97% itself for Haiku and 95% for Sonnet, but 17% for Qwen. Without the rule and with nothing declared, 94.4% of Qwen’s attributes keep a stale value; with it, 11.7%. For the Claude models the rule prevents stale values in at most 3.3% of attributes, and with names alone it causes all of the lost list items. A stronger extractor therefore reduces the rule’s benefit but not the cost of an incomplete schema.

Keeping everything loses only what was never extracted (at most 6.1%) and leaves nearly every attribute with a stale value, which is the problem the rule exists for.

Merging similar names is no substitute for a schema. MoM [8] registers each key and merges a new one with its most similar predecessor above a cosine of 0.72, if a model confirms the match. We reproduce the embedding step (with a smaller embedder, Qwen3-Embedding-0.6B) but not the confirming call, so this is not a test of MoM. MoM reports the same trade-off on its own data: a looser threshold lowered stale answers and also accuracy. On the pilots, the best threshold was the strictest we allowed, 0.95, where almost nothing merges and results barely change. A looser 0.80 shows why: it lowers stale attributes by 0.5 to 4.5 points and raises lost items by 11.6 to 20.0. Bringing names together has the same side effect whether a schema or a similarity score does it.

Holding low-confidence collisions changes nothing: in 22,266 replies no add below the confidence threshold met an occupied single-valued slot. Self-reported confidence gave no usable warning here.

### 3.7 A repair, tested on new facts

| | Schema | | One current | Several current |
| Haiku | None | Lost | 47.0 \to 3.0 | 36.2 \to 22.0 |
| | | Ended | 64.1 \to 40.2 | 35.6 \to 22.2 |
| | Names | Lost | 69.0 \to 4.0 | 57.8 \to 45.4 |
| | | Ended | 40.8 \to 3.8 | 23.7 \to 5.9 |
| Qwen | Names | Lost | 9.0 \to 10.0 | 57.3 \to 56.4 |
| | | Ended | 8.7 \to 9.8 | 1.5 \to 1.5 |
| | Lists | Lost | 9.0 \to 9.0 | 57.8 \to 17.9 |
| | | Ended | 12.0 \to 78.3 | 3.0 \to 80.7 |

> Table 6: Before and after the repair, on 200 new StaleBench facts, in %. Lost: current values not held. Ended: ended values still active. Bold: the 95% interval of the change excludes 0.

Test B exposed two weaknesses in Vayl itself, and we changed both. (i) When the model flags a plain contradiction, the newer statement now wins and the old value moves to history. Hedged, second-hand, low-confidence and pasted statements still wait, as do slots marked critical or gated. (ii) A declared slot name with the record owner’s own name in front now counts as that slot. We chose these rules on the 200 facts of Table 4, then committed predictions and ran the old and new engine side by side on 200 further facts that share no fact and no subject with them (Table 6).

The predictions held. For Haiku, the share of single current values that are missed falls by 44.0 points with nothing declared (34.0 to 53.0) and by 65.0 with names (56.0 to 74.0). For Qwen, the list declaration now takes effect: it loses fewer current values and, as a list must, keeps ended ones. As a check for harm, Haiku also ran on 10 new users of Test A in each of two runs. With the full schema neither engine made an error; with nothing declared, lost items stayed at 7.5% and stale attributes went from 9.2 to 11.7%, a change whose interval includes zero ( -2.5 to +7.5 points).

The repair does not remove the need for a schema. With nothing declared, 40.2% of ended values stay active even when there is one current value, and with names alone 45.4% of several current values are still lost, now because a newer value replaces one that also holds. All other results in this paper were obtained before the change.

## 4 Discussion and Validity

### 4.1 What Is Established and What Is Not

Removal via script reveals an underlying mechanism: when an unlinked update occurs at an already occupied location (slot), the code discards the previous value. Experiments conducted with actual extractors demonstrate that a schema based solely on names turns this mechanism against lists; this is observed across three models with varying capabilities. These results do not indicate the frequency of this phenomenon in production systems, as that depends on the number of attributes structured as lists and how those attributes are defined.

What a schema must specify. The results reveal three conditions. Multiplicity: assigning a name to a location concentrates writes under a single key; therefore, the schema must also indicate whether that key holds a single value or multiple values. Adoption: the extractor must actually record writes under the declared name; this aspect should be measured rather than simply assumed. Adequacy: when a given relationship has a single value for one entity but takes the form of a list for another, neither declaration is correct; Table 4 illustrates the cost associated with each choice. In the case of lists, if an operator cannot satisfy the first condition, it is preferable to make no declaration at all.

Naming still has a benefit. In Test A it reduced stale attributes for every model, and only lists were harmed. On StaleBench it left fewer ended values active for every model, but Haiku then also missed more single current values, because it held more of them for review. The useful choice is therefore not between a schema and none, but between a complete declaration and a partial one.

The fundamental trade-off lies in shifting conflict resolution from the time of reading to the time of writing. This prevents the reader from accessing discarded values, but it also means that if an erroneous write occurs, it persists. Two errors are being exchanged. An append-only store errs by keeping too much: the current value is present, and a reader may still find it. A same-slot rule errs by removing too much: a valid item leaves the active set, and nothing at read time signals that it is missing. Which is worse depends on the domain. A lost allergy is not comparable to a stale editor preference. Tables 1 to 3 show that the rule alone does not settle this; the slot’s declared multiplicity does. Holding a change for review is a third option, and it has a cost of its own: on StaleBench, without a list declaration, the Claude models held back 33 to 73% of the values that were in fact current. A store without a reviewer would keep serving the old ones, so Vayl now lets the newer plain statement win outside gated and critical slots (Section 3.7). MoM [8] instead keeps both reports open until a later message settles them, which is safer when such a message comes.

Structural, not semantic. The engine guarantees properties of the stored state, such as one active value per single-valued slot. It does not guarantee that the subject, scope or value was extracted correctly. A misread statement is applied as deterministically as a correct one. Maintaining a history facilitates diagnosis, but it does not guarantee that a transition was correct.

### 4.2 Threats to validity

Outcome measured. We score which facts are stored as current, not the answers an agent gives from them. A lost item cannot be retrieved from the active set, but we did not measure how often a lost or stale value changes an answer, nor whether a stronger reader would compensate. The other write rules in Table 5 are our own replays, not other systems.

Construction. The conversations in Test A are templates written by the system’s authors, and so is the scorer. They are clear and short; real dialogue is not. StaleBench is independent data, but its sentences are also templates, and we gave them without dates, which makes updates harder to recognize than in a system that sees timestamps.

Counting. A value is considered “stored” when an active fact mentions it. As a preliminary check, one of the authors—unaware of the answers generated by the script—evaluated 23 out of 50 randomly selected facts to determine whether the memory presented the value as currently valid; the result matched the script’s output in 19 cases (Cohen’s \kappa=0.65 ). In the four cases of disagreement, the stored facts contained the value where the script had counted it (twice), and did not contain it where the script had not counted it (twice); consequently, the evaluation criterion remained unchanged. Relying on a single evaluator and a sample of 23 items provides only limited evidence; further assessment by independent evaluators would be necessary.

Models. Two of the three models come from the same provider. They were executed via a command-line client that adds approximately 630 extra tokens to each prompt and does not allow for the adjustment of the “temperature” parameter. The Qwen model was used in a quantized version, with its reasoning mode disabled. All three models processed the same prompt (the one by Vayl); using a different prompt might alter the frequency with which a model labels, associates, or adopts a name.

Default Multiplicity. The risk associated with the use of names stems from a default configuration: a field that is not explicitly defined as a list accepts only a single value. If the system used lists by default, it would retain previous values (as can be observed in the lists condition). In our experiment, we evaluated a specific system; other systems might request this information from the user or infer the multiplicity automatically.

Repetition. Test A consists of three runs, each involving ten users, while Test B consists of a single run covering 200 facts. These scopes encompass users and facts, but do not include other models, prompts, or schemas.

Changes to the plan. Two Gemini models that were initially planned were replaced after the free quota was exhausted—before the results were even consulted—and the partially generated data were not included in the evaluation. The StaleBench sample was re-selected following a pilot test involving four facts, which revealed that certain items—labeled as having multiple valid values—actually corresponded to a chronological sequence of events occurring over the course of a year. The breakdown of missing values and the adoption rate were added after the initial results were obtained.

Pilot. The comparisons in Appendix B are single, untuned runs with unequal retrieval and incomplete records.

### 4.3 Non-claims

We do not claim statistically calibrated confidence, bitemporal as-of query correctness, clinical safety, efficacy of the optional verification passes, production scalability or superiority over other memory systems.

Artifact availability. Code and benchmark files are at https://github.com/ac12644/vayl (Apache-2.0); see Appendix C. The ablation script, every model reply, and the plan accompany this paper’s source.

Competing interests and use of AI tools. A. Chauhan designed and built Vayl, the system studied here. The authors set the goals of the study, approved the experiment plan before the runs, carried out the human check, and decided what to report. Claude (Anthropic) was used as an assistant, through Claude Code, for writing and running experiment code, analyzing logs, and drafting and editing text. Two of the three extractors tested are also Claude models. The authors take full responsibility for the content.

## 5 Conclusion and Future Work

Storing a new assertion is not the same as deciding what it does to earlier ones. A code-level same-slot rule makes one part of that decision independent of the extractor, and moves the burden to the keys. We asked what a declared schema must supply for the rule to be safe. Naming the slots is not enough. With three real extractors it lost more valid list items than declaring nothing, while names, aliases and multiplicity together lost at most 1.7%. On public data the effect of names was mixed, and a declaration that the extractor ignored did nothing. In practice: declare which slots are lists before declaring anything else, and measure whether the extractor uses the names it is given.

Several questions remain open: whether the pattern holds with other prompts and with natural dialogue; whether multiplicity can be inferred per subject, as StaleBench’s facts would require; whether passing dates lets extractors order statements that the repaired rule now orders by arrival; and how the stored state affects answers under matched retrieval, on public benchmarks [17, 14] and against other systems.

> Figure 1: (a) The failure studied: an obsolete value stays active and may be served. (b) Simplified write-time lifecycle: a model proposes, application rules apply. (c) Main result: declaring slots by name only loses more valid list items than declaring nothing; a full schema loses almost none (Section 3.4).
