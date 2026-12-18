# 原文存档｜CertMem: Towards Reliable Long-Term Memory for LLM Agents via Certain Answers

> 来源：arXiv 2612.24625　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.24625
> 说明：本文件为原文存档（arXiv HTML 清洗），供与中文译文对照；已截去参考文献。

---

*Figure 1. (a) CertMem is the most accurate method, or tied, in seven of nine settings and within 1.7 points in the other two (sector-wise truncated scales). (b) It is the only method under 15% wrong answers in all 18 settings of Table 1. (c) On FC-PO its wrong-answer rate stays below 3% up to 262K tokens, 3.5–22\times below every baseline.*

### Abstract

Long-term memory has emerged as a critical component of LLM agents that work with users and with each other over weeks of interaction. However, existing agent memories rely on an implicit assumption that every conflict among remembered facts has a single winner: they let the model pick one version, overwrite older entries with newer ones, or resolve conflicts at read time into one value. We show that this assumption breaks whenever the evidence only partially orders the versions (a fact recorded late, an unverified report, an undated statement) or when a fact depends on another that has since changed; the memory then returns a confident but unsupported answer. To address this issue, we propose CertMem, a memory that answers with certain answers, a notion from the theory of inconsistent databases. Specifically, CertMem stores what an LLM extracts from each session as versions under key constraints, dependency rules and deletions, orders them by a partial priority derived from source and valid time, and returns a value only if it holds in every preferred repair of the memory; otherwise it reports that the answer is not determined and why. Certain answers over this memory are sound, independent of the order in which facts are written, and computable in polynomial time for rooted path queries. Extensive experiments on three benchmarks, two agent harnesses and three LLM backbones show that CertMem cuts wrong answers by a wide margin under dependency changes, deletions and partially ordered evidence, matches the strongest baselines on standard conflicts, and reads several times fewer tokens per question than full-context reading. Code and data are available at https://github.com/EonHao/CertMem.

## 1. Introduction

The rapid evolution of large language models (LLMs) has catalyzed a shift from single-turn assistants to agents that act on a user’s behalf over weeks of interaction. Unlike a stateless chatbot, such an agent is distinguished by a long-term memory: it records what it learns about the user, the user’s projects and the world (e.g., the medication a user takes, the release process of a team, where a colleague now lives), and it consults this memory before it acts. Memory files and memory tools now ship with widely used coding agents and personal assistants, and multi-agent systems increasingly share one memory among several agents (Packer et al., 2023; Chhikara et al., 2025; Rasmussen et al., 2025; Zhang et al., 2025). These properties allow agents to personalize, to resume long tasks, and to coordinate, which makes the correctness of what memory returns a first-class concern: agents act on what their memory returns.

However, a long-lived memory inevitably holds conflicting versions of the same fact, and the evidence that orders them is often incomplete. ❶ Temporal databases have long separated the time at which a fact holds, its valid time, from the time at which it is recorded (Snodgrass and Ahn, 1985). In agent memory the two routinely diverge: a forwarded e-mail arrives today but reports an address that held last year, a report comes from a source less reliable than the user’s own statements (Dong et al., 2009), and a statement carries no date at all, so the evidence orders the versions only partially. ❷ Facts also depend on each other. Truth maintenance systems (Doyle, 1979) and belief revision (Alchourrón et al., 1985) hold that a belief must be withdrawn once the reasons that support it are gone: a user’s medication is determined by a health condition, so once the condition changes, the old medication is no longer supported, even though nothing has explicitly replaced it. In both cases the evidence does not single out one version, and the correct behavior is to say so. This is exactly the setting studied by the theory of inconsistent databases, where a database violates its integrity constraints and a query is answered by consistent query answering: an answer is returned only if it holds in every repair, i.e., every consistent database that the evidence permits (Arenas et al., 1999; Bertossi, 2011; Staworko et al., 2012).

Existing agent memories mainly handle conflicts in three ways. (1) Reading the raw text: the whole history is placed in the agent’s context, or passages are retrieved with a search tool or BM25 (Hu et al., 2026; Robertson and Zaragoza, 2009), and the LLM resolves conflicts while it reads. The resolution is implicit and unstable, since LLMs weigh conflicting passages inconsistently (Xu et al., 2024) and overlook evidence in the middle of long contexts (Liu et al., 2024). (2) Write-time consolidation: when a fact arrives, the memory decides at once how it relates to the stored ones. Mem0 lets an LLM add, update or delete an entry (Chhikara et al., 2025), MemGPT lets the agent edit its own memory (Packer et al., 2023), A-Mem rewrites related notes (Xu et al., 2025), and Zep invalidates an edge of its temporal knowledge graph once a newer one contradicts it (Rasmussen et al., 2025). Each decision commits to one version before later evidence arrives, and discarded versions are never weighed again. (3) Read-time resolution: the memory keeps every version and resolves conflicts when a question comes. Structured post-retrieval assembly keeps the newest version of each retrieved fact (Reddy and Challaram, 2026), and CoMMA groups provenance-aware claims into conflict clusters and resolves each by heuristics or an LLM, which may also qualify, clarify or abstain (Wang et al., 2026). Despite their effectiveness on standard benchmarks, these approaches share a fundamental weakness: they implicitly assume that every conflict has a single winner under a total order (by arrival, by valid time, or by the model’s judgment), and those that may abstain leave that decision to the same judgment rather than derive it from the evidence, although LLMs are known to answer confidently when they should abstain (Kadavath et al., 2022; Wen et al., 2025). This setting is idealized: in real memories, versions are only partially ordered and facts depend on each other. When the assumption fails, they return one version as if it were established, and the error is silent: the agent acts on it confidently.

We argue that this failure is fundamental rather than a matter of better prompts or larger models: a method that must output one value cannot express that the evidence does not determine it. Consistent query answering offers the missing principle, since it separates what the evidence entails from what it merely permits, and decades of work have charted when this separation can be computed efficiently (Koutris et al., 2021; Koutris et al., 2024). Since existing memories lack this separation, a critical question arises: can an agent’s memory return only what its evidence determines, and say so when it does not?

The answer is positive. In this paper, we propose CertMem, a memory for LLM agents that answers with certain answers. Our key insight is that the LLM is needed only at the boundary with natural language, to turn sessions into facts and questions into queries, whereas the decision of what the memory knows is a database problem with a precise answer. Specifically, CertMem operates in three stages. It first reads each session with an LLM and records facts, dependency rules and deletion requests, taking valid time and source from the session itself. It then stores them as versions under key constraints, ordered by a partial priority (a more trusted source wins; at equal trust, a later valid time wins; undated versions stay incomparable), with each dependency rule deriving a new version of its dependent fact when its source changes. Finally, it answers a question by evaluating the query in every preferred repair (Staworko et al., 2012) and returning a value only if all repairs agree; otherwise it reports that the answer is not determined, with the reason. We show that these answers are sound, that they do not depend on the order in which facts are written (so agents sharing one memory reach the same answers), and that they are computable in polynomial time for the rooted path queries that agents ask. CertMem is exposed as a tool, so any agent harness can use it.

We conduct an extensive evaluation covering three LLM backbones (GPT-6 Luna (OpenAI, 2026), GLM-5.3 Flash (Z.ai, 2026) and DeepSeek V4.1 Flash (DeepSeek-AI, 2026)), two agent harnesses (the widely used opencode and the minimal mini-swe-agent), three benchmarks (MEME (Jung et al., 2026), FactConsolidation (Hu et al., 2026), and its partially ordered variant FC-PO that we construct), and seven baselines that cover all three categories above. CertMem is the only method that answers over 80% of the questions correctly with under 15% wrong answers in all 18 settings (overview in Figure 1). On MEME, CertMem answers 84.3–94.7% of the questions correctly with 4.1–6.8% wrong answers, whereas the baselines give wrong answers on 19.0–51.3% of the questions, mostly repeating values that a dependency change or a deletion invalidated. On standard conflicts, CertMem is on par with the strongest baselines, and reads 2–46\times fewer tokens per question than full-context reading. On FC-PO with GPT-6 Luna, CertMem stays below 3% wrong answers from 32K to 262K tokens, while full-context reading climbs from 32% to 63%.

Our main contributions are four-fold: ❶ We reveal that existing agent memories rest on a single-winner assumption and show that it fails silently under partially ordered evidence, dependency changes and deletions. ❷ We formulate agent memory as consistent query answering over prioritized repairs with keys, dependency rules and deletions, and show that certain answers are sound, order-independent and tractable for rooted path queries. ❸ We propose CertMem, a simple yet effective memory that confines the LLM to extraction and query translation and plugs into agent harnesses as a tool. ❹ We release FC-PO and conduct extensive experiments across benchmarks, harnesses and backbones, which verify that CertMem gives far fewer wrong answers at a fraction of the reading cost.

*Figure 2. Three versions of the user’s city; the undated one (amber) could fall anywhere on the time line. Single-winner memories pick one version and state it as fact. Certain answers keep every version that no other version outranks; since the two preferred repairs disagree, the answer is reported as not determined. Photos: CC0 and public domain.*

## 2. Background and Related Work

### 2.1. Long-Term Memory for LLM Agents

Memory lets an agent carry information across sessions beyond its context window. Existing designs can be broadly categorized into raw-text memories and structured memories. Raw-text memories keep the history and retrieve from it: MemGPT pages text between a working context and an archive (Packer et al., 2023), generative agents score memories by recency, importance and relevance (Park et al., 2023), and retrieval-augmented generation (Lewis et al., 2020) with BM25 or graph indexes (Gutiérrez et al., 2024) serves as a strong default; coding agents keep memory files and search them. Structured memories extract facts and maintain them: Mem0 decides for each new fact whether to add, update or delete an existing one (Chhikara et al., 2025), A-MEM links notes into an evolving network (Xu et al., 2025), and Zep stores a temporal knowledge graph in which a new edge invalidates the edges it contradicts (Rasmussen et al., 2025). Benchmarks probe recall over long conversations (Maharana et al., 2024), knowledge updates and abstention (Wu et al., 2025), conflict resolution (Hu et al., 2026), and dependencies and deletion (Jung et al., 2026). Yet existing memories return a single value and resolve every conflict by recency or by the model’s judgment; neither can state that the evidence leaves the answer open, let alone explain why.

### 2.2. Conflicts and Uncertainty in Agent Memory

Knowledge conflicts between a model’s parameters and its context, and among context passages, are well documented (Xu et al., 2024), and LLMs are known to answer confidently when they should abstain (Kadavath et al., 2022; Wen et al., 2025). For memory, FactConsolidation turns counterfactual edits from MQuAKE (Zhong et al., 2023) into numbered fact streams in which the newer fact holds (Hu et al., 2026); all methods evaluated there stay below 28% on its multi-hop questions. Two recent methods target this setting directly: structured post-retrieval assembly (PRA) keeps the newest version of each fact and resolves multi-hop questions hop by hop (Reddy and Challaram, 2026), and CoMMA extracts provenance-aware claims and resolves each conflict cluster by heuristics or an LLM, choosing among direct, qualified, clarifying and abstaining answers (Wang et al., 2026). Outside agent memory, data fusion resolves conflicts among sources by estimating how accurate each source is and keeping the most probable value (Dong et al., 2009), and truth maintenance systems record why each belief is held and retract it once its justification is gone (Doyle, 1979), as belief revision prescribes (Alchourrón et al., 1985); neither, however, reports when the evidence leaves a value open. What these methods share is that conflicts are resolved toward a single winner under a total order. Two limitations follow. First, when two versions cannot be ordered, the method still chooses, and the choice is reported as fact. Second, and more fundamentally, abstention is left to the model’s judgment rather than derived from the evidence, so it is not guaranteed when needed, and an abstention that does occur does not state which versions conflict or which dependency has changed.

### 2.3. Inconsistent Databases and Certain Answers

A database that violates its integrity constraints can be queried through its repairs, the maximal consistent subsets of the data; an answer is consistent (or certain) if it holds in every repair (Arenas et al., 1999; Bertossi, 2011), an idea that goes back to certain answers over incomplete information (Imieliński and Lipski, 1984; Libkin, 2014). Under primary keys, the complexity of consistent query answering has been charted for self-join-free conjunctive queries (Fuxman and Miller, 2007; Koutris and Wijsen, 2017) and for path queries (Koutris et al., 2021). When some facts are preferred to others, prioritized repairs keep only the repairs that cannot be improved under the priority (Staworko et al., 2012), whose complexity and ambiguity have been studied in depth (Fagin et al., 2015; Kimelfeld et al., 2017). These works assume a database whose facts are given. In contrast, agent memory is written by an LLM from free text, its priority comes from time and source rather than from a given relation, and its questions arrive in natural language. CertMem brings prioritized consistent query answering to this setting and adds the dependency rules and deletions that agent memory needs, served to agents as one tool.

## 3. Problem Formulation

Memory. An agent’s memory is written from a stream of sessions. Each session contributes facts f=(s,a,v), stating that subject s (the user, a person, a project) has value \mathrm{val}(f)=v for attribute a. Every fact carries metadata from the channel it arrived through, not from the model: a valid time \tau(f)\in\mathbb{T}\cup\{\bot\} (\bot when undated), a source trust level \rho(f)\in\mathbb{N}, and an arrival position \pi(f). The versions relation \mathcal{M} is the set of all recorded facts. An attribute is either single-valued or multi-valued; for a single-valued attribute a, the pair (s,a) is a key, and its block \mathcal{B}\_{s,a}=\{f\in\mathcal{M}:f=(s,a,\cdot)\} may hold several conflicting versions from different sessions.

Priority. Versions in a block are ordered by a priority \succ:

```
(1) |  | \displaystyle f\succ g\iff{} | \displaystyle\rho(f)>\rho(g) | 
 | \displaystyle\lor{} | \displaystyle\big(\rho(f)=\rho(g)\land\tau(f),\tau(g)\neq\bot\land\tau(f)>\tau(g)\big). | 
```

In general, a more trusted source wins, and at equal trust a later valid time wins. Trust is a verification level set by the channel, so a newer unverified report does not revise a verified record. Section 4.5 holds for any strict partial order; where recency should compete with trust, a more trusted version can outrank only versions that are not newer, and a later, less trusted report then leaves the key undetermined. The relation is a strict partial order; two versions from equally trusted sources are incomparable when either is undated or their times tie. Arrival order \pi plays no role, which separates valid time from the time a fact was written.

Dependency rules and deletion. A rule r=(\mathcal{B}\_{s,a}\Leftarrow\mathcal{B}\_{s^{\prime},a^{\prime} };\,c,\,w) states that the value of key (s,a) is determined by key (s^{\prime},a^{\prime}): versions of (s,a) stated while (s^{\prime},a^{\prime}) had value c remain supported only while it keeps that value, and once it changes, (s,a) takes the replacement value w, or no known value when w is not given (e.g., “my medication is Quelmithin, determined by my lactose intolerance; if my health condition changes, I will switch to a multivitamin”). We require the rule graph over keys to be acyclic. A deletion request for (s,a) adds a tombstone version with value \dagger and the request’s valid time; it competes under \succ like any other version. Keys are the special case without rules and tombstones, as in classical consistent query answering.

Repairs and certain answers. A preferred repair R chooses, for every key, one version that no other version of the same block outranks, and keeps all versions of multi-valued attributes. Rules are applied in the topological order of the rule graph: if the version chosen for a source (s^{\prime},a^{\prime}) differs from the condition c of a rule (a source holding \bot\_{v} differs from every c), the rule adds a derived version of the dependent key, with value w (or the marker \bot\_{v} for an unknown value) and the source’s valid time, before the dependent block is repaired. A rule may also depend on a multi-valued attribute, which every repair keeps whole; it then fires in every repair once a value other than c is stated after the rule. Let \mathsf{Rep}(\mathcal{M}) be the set of all preferred repairs. Questions are translated into rooted path queries q=(s\_{0};a\_{1},\dots,a\_{k}), which start at a named subject and follow attributes, the value of each step being the subject of the next; q(R) is the value it reaches in R, or \mathsf{none}.

### Definition 3.1 (Certain answer).

A value v is the certain answer to q over \mathcal{M} if q(R)=v for every R\in\mathsf{Rep}(\mathcal{M}); if no such value exists, the answer is undetermined. A memory policy P that returns an answer P(q,\mathcal{M}) or abstains is sound if every value it returns is the certain answer, and maximal if it returns a value whenever a certain answer exists, i.e., it never abstains needlessly.

Soundness is the property that an agent needs: a sound memory never asserts a value that some history consistent with the evidence refutes. Every single-winner policy, such as newest-by-arrival, newest-by-valid-time or an LLM’s choice, picks one repair and answers from it, and is therefore unsound as soon as \mathsf{Rep}(\mathcal{M}) contains two repairs that disagree (Figure 2). The task is thus to build a memory that is sound and maximal, from facts that an LLM extracts from free text, at a cost that scales gracefully.

## 4. Method

*Figure 3. The components of CertMem on a running example. ❶ An LLM records facts, a dependency rule and a deletion; valid time and trust come from the channel. ❷ The store keeps one block of versions per key, ordered by the partial priority (higher versions above; a thick border marks a possible value): the rule adds a derived version, the deletion is a tombstone, and an undated version is incomparable. ❸ A question becomes a rooted path query; preferred repairs choose one possible value per block, and a value is returned only if every repair agrees. The result is served to both agent harnesses through one tool.*

### 4.1. Overview of CertMem

As shown in Figure 3, CertMem places the LLM only where natural language enters or leaves the memory and decides everything else with a deterministic engine. CertMem turns every session into facts, rules and deletions (Stage 1), keeps them as a versions relation under keys and a partial priority (Stage 2), and answers each question with its certain answer through an agent tool (Stage 3).

### 4.2. Stage 1: Writing Facts, Rules and Deletions

CertMem reads one session per LLM call. The prompt contains the session with numbered user turns, the current attribute catalog, the known subjects, and the latest stored value of every key. The model returns (1) facts (s,a,v) that the user states as currently true, (2) dependency rules with their condition and, if stated, their replacement value, and (3) deletion requests; it may add attributes to the catalog, each marked single- or multi-valued. Two choices make this step reliable. First, valid time and trust come from the input, never from the model. Stage 1 records only what the user states as currently true, so the time of the stating turn is a time at which the fact holds, and the latest statement wins even when a change is reported weeks late; dated records (tool outputs, forwarded messages, reports of other agents) keep their own date and source label. Second, showing the current memory lets the model file an update under the attribute it updates (e.g., a new diagnosis under health\_condition rather than under a new attribute), which is what keys and rules need in order to see a conflict.

### 4.3. Stage 2: The Certain-Answer Engine

Possible values. For a block \mathcal{B}, the possible values \mathsf{poss}(\mathcal{B}) are the values that some preferred repair keeps. Under keys and \succ, a value is possible exactly when some version asserting it is not outranked by a version asserting a different value (Proposition 4.1); for multi-valued attributes, all values are kept. CertMem computes \mathsf{poss} in one pass over the block, without enumerating any repair.

Rules and deletions. Blocks with rules are evaluated in the topological order of the rule graph. For each version x that some repair chooses for a rule’s source, the engine adds the derived version that x implies (none if x matches the condition; the replacement value or \bot\_{v} otherwise). Each such branch is repaired on its own, and the dependent block’s possible values are the union over the branches; the priority is never applied across branches, and a branch in which the block has no version leaves the block without a value in some repair. A tombstone that survives makes the key report that the user removed the value; \bot\_{v} makes it report that a dependency changed without a declared replacement. Query evaluation. A rooted path query is evaluated by a set-valued walk: from the start subject, each step replaces the current set of values with the possible values of the next attribute for each of them, keeping one choice per key along a walk so that a path that revisits a key stays consistent. The answer is certain iff the walk ends in exactly one value and no branch dies (finds no stored value); otherwise it is undetermined. Algorithm 1 in Appendix A gives the engine; a rule whose source is multi-valued contributes a single option, since every repair keeps that source whole. For a multi-valued attribute, the answer is the set of values that every repair keeps.

Topic questions. A question about a topic (“tell me everything about our on-call setup”) asks for every certain fact about its subject. CertMem returns the certain values of the attributes that the translator selected, followed by every other key of the same subject with a certain value, so that an attribute the translator missed is still reported. When a selected attribute was deleted or is undetermined, that verdict alone is returned, so that no other fact is read as its replacement. Questions about the history of a key (“list all vehicles I have had”) return its versions in valid-time order, which is certain whenever that order is total among the versions.

Robust translation. Because the question is translated by an LLM, CertMem makes the translation robust in two ways. A step may list several synonymous attributes from the catalog, which are pooled into one block and repaired branch by branch like any block; pooling can only add conflicts. When a planned step finds no fact, the walk may insert one bridging attribute or substitute the planned one, once per step, and follows every admissible reading; the answer is returned only if all readings agree. Each device adds readings that must agree, withholds an answer, or lists values that are themselves certain, so the tool asserts a value only if it is certain under every admissible reading.

### 4.4. Stage 3: Certain Answers as an Agent Tool

CertMem serves one tool, memory\_query(question), which returns one of four outcomes: determined, with the value and its basis (the stating turn, or the rule that derived it); undetermined, with the reason (e.g., two versions cannot be ordered, or a dependency changed); not stored, when the user asked to delete the value; and not found, when the memory holds no value. An undetermined answer states the reason but not the candidate values, since a list of candidates invites the agent to pick one. The tool plugs into opencode through the Model Context Protocol (Anthropic, 2024) and into mini-swe-agent as a shell command, outside the agent’s sandbox (Appendix C). Because the agent reads a short answer instead of the history, the tokens per question do not grow with the memory.

### 4.5. Theoretical Analysis

We state the properties that make CertMem’s answers trustworthy for an agent; full proofs are in Appendix A.

### Proposition 4.1 (Possible values).

Under keys and the priority (1), preferred repairs choose, independently for every block, one version that no version of the block outranks. Hence v\in\mathsf{poss}(\mathcal{B}) iff some f\in\mathcal{B} with value v is outranked by no g\in\mathcal{B} of another value.

### Theorem 4.2 (Soundness and maximality).

For rooted path queries over keys and deletions, the engine of CertMem (without query relaxation) is sound and maximal. With acyclic dependency rules it is sound; it is also maximal when every key has at most one rule source and no two distinct blocks read by the path share an ancestor in the rule graph (a key counting as its own ancestor), which in particular covers all single-step questions.

Topic answers preserve both properties, since every value they list is itself the certain answer to the single-step query on its key, as shown in Appendix A; they never assert an uncertain value.

### Proposition 4.3 (Order independence).

Given the extracted facts and rules, the answer of CertMem to any query depends only on \mathcal{M} and \succ, not on the order in which the facts were written.

### Theorem 4.4 (Tractability).

Under keys, deletions and rules in which every key has at most one source, the certain answer to a fixed rooted path query is computable in time polynomial in |\mathcal{M}|.

In particular, Proposition 4.3 matters when several agents write to one memory: given the facts they extract, whoever writes first, every agent obtains the same answers, which no overwrite policy can guarantee. The engine walks possible values key by key, which is exact under the condition of Theorem 4.2; the proof of Theorem 4.4 decides the remaining cases exactly by checking which walks a repair realizes. A randomized check against an explicit enumeration of preferred repairs confirms both (Appendix A). Theorem 4.4 matters because consistent query answering under primary keys can be coNP-complete both for path queries without a fixed start (Koutris et al., 2021) and for rooted tree queries (Koutris et al., 2024); agent questions are rooted paths, for which every repair determines a single walk from the named subject, and this keeps the problem tractable.

## 5. Experiments

### 5.1. Experimental Setup

Benchmarks. We use three benchmarks: one of conversations and two of synthetic fact streams. (1) MEME (Jung et al., 2026) (v1.1, filler32k, 100 episodes, 1,168 questions) tests recall, aggregation and tracking together with three evolving tasks: cascade (a dependency rule implies a new value), absence (a dependency changed and no new value was declared, so the answer is uncertain) and deletion; each episode is queried before and after a change event, and cascade, absence and deletion count only if the matching before-change question is also answered correctly, as in the official protocol. (2) FactConsolidation (Hu et al., 2026) (FC) at 32K, 64K and 262K tokens, with 100 single-hop and 100 multi-hop questions per size; conflicts are totally ordered by serial number. (3) FC-PO, which we construct from the same contexts: in each block of the stream, 15% of the conflicts become a late restatement of an old value, 15% an unverified newer report, and 15% a newest fact without a date; each line prints its valid time and source, which every method reads, and the generator labels a question undetermined when the evidence does not determine it (586 questions over the three sizes; Appendix B).

Agents and models. Every memory is used by an agent inside two harnesses: opencode (Anomaly, 2026), a widely used open-source coding agent, and mini-swe-agent (SWE-agent, 2025), a minimal bash-only agent. Both harnesses are capped at 30 agent steps and 15 minutes per session, and every session is sandboxed. We use three backbones, GPT-6 Luna (OpenAI, 2026), GLM-5.3 Flash (Z.ai, 2026) and DeepSeek V4.1 Flash (DeepSeek-AI, 2026), with the decoding settings of their model cards; every component of a method (the agent, extraction, query translation, and the internal model of Mem0, PRA and CoMMA) uses the same backbone.

Baselines. We compare CertMem with seven memories: (1) two harness-native memories: the full history in the agent’s context, following the long-context protocol of MemoryAgentBench (Hu et al., 2026), and a memory file searched with the harness’s own tools; (2) raw-text retrieval with BM25 (Robertson and Zaragoza, 2009); (3) two write-time consolidations: Mem0 (Chhikara et al., 2025) and valid-time overwrite, the invalidation rule of Zep (Rasmussen et al., 2025) implemented on CertMem’s own extracted facts so that only the semantics differ; and (4) two read-time resolutions: structured post-retrieval assembly (PRA) (Reddy and Challaram, 2026), run with the authors’ prompts and code (their “CAR v2”), and CoMMA (Wang et al., 2026) reproduced from the prompts in its appendix. Every memory is given to the agent as one tool with the same instructions.

Evaluation metrics. Accuracy counts a question as correct when the agent gives the right value, or abstains on a question whose answer the evidence does not determine. The wrong-answer rate counts answers that assert a wrong value, including a value given where the gold answer is undetermined; it measures reliability directly. A run that ends without an answer counts as incorrect and never as an abstention. FC uses SubEM against the original labels; MEME uses its official judging prompts with Claude Haiku 5.5 as the judge, which is not among the evaluated backbones and agrees with 140 of the 144 human labels that MEME releases (Appendix D). We also report tokens per question and, to weigh cost against effect, tokens per correct answer, which charges a method for every question it gets wrong or leaves unanswered. More details are provided in Appendix C.

### 5.2. Main Results

*Table 1. Main results. CertMem has the best average accuracy, wrong-answer rate and cost per correct answer with every backbone, and it is the only method with over 80% correct and under 15% wrong answers in every setting. Acc: correct answers, an abstention counting as correct exactly when the evidence does not determine the answer (%; SubEM on FactConsolidation). Wr.: answers that assert a wrong value (%), in red from 20%. T/C: thousands of tokens the backbone processes per question (Appendix C) divided by Acc, which charges a method for every question it misses. Avg.: mean of the six columns. Bold: best per column and backbone; underlined: second best.*

```
 | MEME (1,168 questions) | FactConsolidation (600) | FC-PO (586) |  | Avg.
 | opencode | mini-swe-agent | opencode | mini-swe-agent | opencode | mini-swe-agent |  | all six
Method | Acc\uparrow | Wr.\downarrow | T/C\downarrow | Acc\uparrow | Wr.\downarrow | T/C\downarrow | Acc\uparrow | Wr.\downarrow | T/C\downarrow | Acc\uparrow | Wr.\downarrow | T/C\downarrow | Acc\uparrow | Wr.\downarrow | T/C\downarrow | Acc\uparrow | Wr.\downarrow | T/C\downarrow |  | Acc\uparrow | Wr.\downarrow | T/C\downarrow
GPT-6 Luna | 
Full context | 70.6 | 27.7 | 56.8 | 67.6 | 30.0 | 79.1 | 63.8 | 35.2 | 217.5 | 48.3 | 51.3 | 289.4 | 50.5 | 45.2 | 481.6 | 49.5 | 45.6 | 516.9 |  | 58.4 | 39.2 | 273.5
File + grep | 49.1 | 29.1 | 149.4 | 60.4 | 35.5 | 24.5 | 42.3 | 57.2 | 654.7 | 77.7 | 21.7 | 15.1 | 31.4 | 25.6 | 436.9 | 83.1 | 11.1 | 18.5 |  | 57.3 | 30.0 | 216.5
BM25 | 57.0 | 37.5 | 27.2 | 56.4 | 34.5 | 22.3 | 71.2 | 27.3 | 27.5 | 78.3 | 21.3 | 5.8 | 67.1 | 15.7 | 24.7 | 83.8 | 10.2 | 6.6 |  | 69.0 | 24.4 | 19.0
Mem0 | 58.9 | 37.8 | 26.0 | 62.1 | 34.0 | 10.4 | 46.0 | 53.7 | 53.9 | 44.2 | 55.8 | 20.7 | 44.0 | 32.9 | 45.9 | 50.9 | 28.0 | 20.5 |  | 51.0 | 40.4 | 29.6
Valid-time overwrite | 66.6 | 25.9 | 20.9 | 66.4 | 27.1 | 10.7 | 80.5 | 11.2 | 20.4 | 82.5 | 16.7 | 7.8 | 57.0 | 30.9 | 27.0 | 57.0 | 31.9 | 11.6 |  | 68.3 | 23.9 | 16.4
PRA | 39.3 | 47.9 | 46.6 | 34.0 | 47.7 | 34.7 | 64.7 | 24.7 | 31.0 | 69.7 | 28.7 | 14.7 | 51.4 | 24.4 | 34.9 | 51.7 | 29.2 | 19.5 |  | 51.8 | 33.8 | 30.3
CoMMA | 42.6 | 48.2 | 41.3 | 44.3 | 51.3 | 24.8 | 53.2 | 27.8 | 34.4 | 57.3 | 31.5 | 11.1 | 55.3 | 23.5 | 30.5 | 57.5 | 30.0 | 11.5 |  | 51.7 | 35.4 | 25.6
CertMem (ours) | 84.3 | 6.8 | 16.4 | 86.1 | 6.2 | 8.2 | 81.7 | 11.5 | 20.5 | 82.3 | 10.8 | 7.4 | 92.8 | 1.5 | 16.9 | 94.0 | 1.2 | 5.9 |  | 86.9 | 6.3 | 12.5
GLM-5.3 Flash | 
Full context | 69.3 | 27.9 | 61.1 | 70.4 | 27.1 | 63.2 | 53.3 | 12.5 | 283.8 | 55.0 | 10.7 | 721.1 | 52.4 | 11.8 | 480.6 | 52.7 | 11.3 | 1250.3 |  | 58.8 | 16.9 | 476.7
File + grep | 69.2 | 29.3 | 158.8 | 73.9 | 23.8 | 57.0 | 84.2 | 14.8 | 330.6 | 82.5 | 14.7 | 57.3 | 91.0 | 5.1 | 279.8 | 88.4 | 4.9 | 83.9 |  | 81.5 | 15.4 | 161.2
BM25 | 64.2 | 31.5 | 38.0 | 72.1 | 24.7 | 124.5 | 80.7 | 18.0 | 44.2 | 82.2 | 14.5 | 61.0 | 89.6 | 5.8 | 30.5 | 90.3 | 6.5 | 44.6 |  | 79.8 | 16.8 | 57.1
Mem0 | 63.1 | 30.9 | 28.8 | 68.2 | 25.9 | 37.0 | 47.3 | 48.8 | 191.3 | 47.2 | 31.0 | 699.1 | 48.6 | 13.3 | 67.7 | 46.4 | 16.2 | 240.6 |  | 53.5 | 27.7 | 210.7
Valid-time overwrite | 70.9 | 26.0 | 25.0 | 72.6 | 24.5 | 18.4 | 83.0 | 15.3 | 39.1 | 79.7 | 10.2 | 118.6 | 55.5 | 32.4 | 44.2 | 47.4 | 33.4 | 353.1 |  | 68.2 | 23.6 | 99.7
PRA | 44.3 | 30.0 | 75.6 | 44.5 | 30.4 | 189.6 | 77.2 | 20.3 | 49.5 | 63.2 | 6.2 | 168.4 | 50.2 | 33.6 | 75.6 | 26.5 | 14.2 | 613.0 |  | 51.0 | 22.4 | 195.3
CoMMA | 47.3 | 36.9 | 47.2 | 53.6 | 34.2 | 109.4 | 62.5 | 22.3 | 39.6 | 73.2 | 13.7 | 87.5 | 59.4 | 21.7 | 40.3 | 56.3 | 13.1 | 182.6 |  | 58.7 | 23.6 | 84.4
CertMem (ours) | 90.2 | 5.7 | 19.8 | 90.2 | 6.3 | 18.3 | 83.0 | 12.2 | 31.2 | 80.3 | 10.0 | 92.1 | 94.2 | 1.2 | 24.1 | 86.0 | 3.8 | 110.1 |  | 87.3 | 6.5 | 49.3
DeepSeek V4.1 Flash | 
Full context | 72.7 | 25.6 | 59.3 | 78.8 | 19.0 | 62.1 | 60.3 | 6.0 | 249.0 | 60.2 | 4.3 | 690.5 | 47.6 | 17.7 | 522.6 | 59.6 | 6.3 | 1134.3 |  | 63.2 | 13.2 | 453.0
File + grep | 74.0 | 25.3 | 101.1 | 75.9 | 23.1 | 56.3 | 86.0 | 13.3 | 127.5 | 87.7 | 10.7 | 39.2 | 92.7 | 4.8 | 108.9 | 96.2 | 1.9 | 35.0 |  | 85.4 | 13.2 | 78.0
BM25 | 69.3 | 28.5 | 63.8 | 71.2 | 25.2 | 161.1 | 85.3 | 14.2 | 63.5 | 87.0 | 9.2 | 44.3 | 91.0 | 6.7 | 57.0 | 94.5 | 2.7 | 39.7 |  | 83.1 | 14.4 | 71.5
Mem0 | 64.0 | 33.6 | 55.2 | 64.4 | 31.8 | 93.7 | 66.5 | 32.5 | 913.6 | 20.7 | 9.2 | 2434.9 | 76.6 | 10.9 | 93.9 | 75.9 | 7.5 | 102.4 |  | 61.4 | 20.9 | 615.6
Valid-time overwrite | 72.5 | 26.1 | 25.4 | 72.2 | 26.5 | 11.2 | 85.3 | 14.3 | 97.1 | 85.0 | 7.7 | 57.3 | 56.5 | 34.8 | 222.6 | 51.5 | 34.1 | 137.7 |  | 70.5 | 23.9 | 91.9
PRA | 43.3 | 45.3 | 171.8 | 42.8 | 41.4 | 133.5 | 84.0 | 14.7 | 153.6 | 81.2 | 8.7 | 72.4 | 53.1 | 32.3 | 493.2 | 45.4 | 26.3 | 205.2 |  | 58.3 | 28.1 | 204.9
CoMMA | 47.9 | 44.7 | 60.4 | 50.0 | 39.2 | 80.4 | 73.2 | 21.2 | 86.6 | 71.2 | 19.2 | 66.1 | 59.4 | 24.7 | 78.0 | 59.0 | 23.7 | 64.7 |  | 60.1 | 28.8 | 72.7
CertMem (ours) | 93.1 | 5.1 | 20.9 | 94.7 | 4.1 | 10.0 | 85.5 | 14.0 | 84.6 | 85.3 | 8.3 | 53.3 | 96.2 | 1.4 | 56.7 | 92.7 | 1.0 | 39.9 |  | 91.2 | 5.7 | 44.2
```

CertMem achieves the best overall performance. As shown in Table 1, CertMem has the highest average accuracy, the lowest average wrong-answer rate and the fewest tokens per correct answer with every backbone; with GLM-5.3 Flash, for example, it answers 87.3% of the questions correctly with 6.5% wrong answers, against 81.5% and 15.4% for File + grep, the strongest baseline. In particular, CertMem is the only method that answers over 80% of the questions correctly with under 15% wrong answers in all 18 settings, whereas no baseline meets either bound in more than half of them. This is because its answers depend on the semantics of the memory rather than on how well the backbone reads conflicting text, so it stays reliable with every backbone.

CertMem gives the fewest wrong answers when facts evolve. As shown in Table 1, on MEME CertMem achieves the highest accuracy and the lowest wrong-answer rate with every backbone in both harnesses, at 4.1–6.8% wrong answers compared with 19.0–51.3% for the baselines. In particular, the baselines succeed on static recall but fail on the evolving tasks: after a dependency changes, they repeat the old value (absence: at most 34% for the best baseline versus 79–91% for CertMem), and after a deletion most of them still reveal the deleted value. This is because none of them represents that a value holds only while its source does: a newer statement replaces an older one, but nothing replaces a value whose support has silently gone. CertMem encodes the dependency as a rule, so a change of the source yields a derived version that outranks the stale one.

CertMem matches the best resolution under a total order and stays reliable under a partial order. On FactConsolidation, where every conflict has a winner, CertMem is on par with the strongest baselines, within 2.4 points of the most accurate one with every backbone and harness; on FC-PO, its wrong-answer rate is the lowest with every backbone and harness (1.0–3.8%), whereas valid-time overwrite and the read-time resolutions give wrong answers on 13.1–34.8% of the questions. This is because a single-winner policy must order versions that the evidence leaves unordered, and every such choice is a guess that is reported as fact. Notably, CertMem reads 2–46\times fewer tokens per question than full-context reading (Table 3), and on MEME and FC-PO it needs the fewest tokens per correct answer in ten of the twelve settings, since the agent reads a short answer instead of the history. These results verify that answering only what every repair supports turns the most common silent errors of agent memory into explicit, explained abstentions that an agent can act on.

*Table 2. Results on FactConsolidation (total order; SubEM against the original labels) and FC-PO (partial order; accuracy and wrong-answer rate) by memory size, with GPT-6 Luna averaged over the two harnesses. The best result in each column is in bold and the second best is underlined.*

```
 | FactConsolidation: SubEM\uparrow | FC-PO: Acc\uparrow | FC-PO: Wr.\downarrow
Method | 32K | 64K | 262K | 32K | 64K | 262K | 32K | 64K | 262K
Full context | 69.0 | 61.5 | 37.8 | 64.9 | 52.0 | 32.8 | 32.3 | 41.0 | 63.3
File + grep | 65.2 | 59.2 | 55.5 | 56.9 | 57.0 | 57.8 | 24.1 | 20.6 | 10.2
BM25 | 78.5 | 76.0 | 69.8 | 77.2 | 74.9 | 74.2 | 12.6 | 12.8 | 13.5
Mem0 | 44.8 | 47.8 | 42.8 | 45.4 | 53.0 | 43.8 | 34.4 | 23.4 | 33.9
Valid-time overwrite | 84.2 | 86.8 | 73.5 | 58.2 | 56.5 | 56.2 | 30.8 | 32.9 | 30.5
PRA | 69.2 | 69.2 | 63.0 | 53.8 | 48.5 | 52.3 | 26.9 | 27.6 | 25.8
CoMMA | 55.8 | 57.2 | 52.8 | 56.2 | 55.3 | 57.8 | 25.9 | 29.1 | 25.3
CertMem (ours) | 84.8 | 87.2 | 74.0 | 95.6 | 94.2 | 90.4 | 1.0 | 0.3 | 2.9
```

*Table 3. Thousands of tokens the backbone processes per question in Table 1 (the agent’s prompts, fresh and cached, outputs and reasoning, and the memory’s own model calls while answering). oc: opencode; mini: mini-swe-agent.*

```
 | MEME | FC | FC-PO
Method | oc | mini | oc | mini | oc | mini
GPT-6 Luna
Full context | 40.1 | 53.5 | 138.8 | 139.9 | 243.2 | 255.8
File + grep | 73.3 | 14.8 | 277.2 | 11.8 | 137.2 | 15.4
BM25 | 15.5 | 12.6 | 19.6 | 4.5 | 16.5 | 5.6
Mem0 | 15.3 | 6.5 | 24.8 | 9.2 | 20.2 | 10.4
Valid-time overwrite | 13.9 | 7.1 | 16.4 | 6.4 | 15.4 | 6.6
PRA | 18.3 | 11.8 | 20.0 | 10.3 | 17.9 | 10.1
CoMMA | 17.6 | 11.0 | 18.3 | 6.4 | 16.9 | 6.6
CertMem (ours) | 13.8 | 7.1 | 16.7 | 6.1 | 15.7 | 5.6
GLM-5.3 Flash
Full context | 42.3 | 44.5 | 151.3 | 396.6 | 251.8 | 659.3
File + grep | 109.8 | 42.1 | 278.3 | 47.2 | 254.5 | 74.2
BM25 | 24.4 | 89.7 | 35.6 | 50.1 | 27.3 | 40.2
Mem0 | 18.2 | 25.2 | 90.5 | 329.7 | 32.9 | 111.7
Valid-time overwrite | 17.7 | 13.3 | 32.4 | 94.5 | 24.5 | 167.5
PRA | 33.5 | 84.4 | 38.2 | 106.4 | 37.9 | 162.1
CoMMA | 22.3 | 58.6 | 24.7 | 64.0 | 23.9 | 102.8
CertMem (ours) | 17.9 | 16.5 | 25.9 | 74.0 | 22.7 | 94.7
DeepSeek V4.1 Flash
Full context | 43.1 | 48.9 | 150.2 | 415.5 | 248.8 | 675.5
File + grep | 74.8 | 42.8 | 109.6 | 34.4 | 100.9 | 33.7
BM25 | 44.2 | 114.7 | 54.2 | 38.6 | 51.8 | 37.5
Mem0 | 35.4 | 60.3 | 607.5 | 503.2 | 71.9 | 77.8
Valid-time overwrite | 18.5 | 8.1 | 82.9 | 48.7 | 125.8 | 71.0
PRA | 74.4 | 57.1 | 129.0 | 58.7 | 261.8 | 93.1
CoMMA | 29.0 | 40.2 | 63.4 | 47.0 | 46.3 | 38.2
CertMem (ours) | 19.4 | 9.4 | 72.3 | 45.5 | 54.6 | 37.0
```

*Table 4. Ablations of CertMem with GPT-6 Luna in opencode (Acc / Wr., %). Semantics variants share the same extracted facts; total priority keeps certain answers but orders every pair of versions (an undated version takes the latest valid time written before it); –: not exercised.*

```
 | MEME | FC-PO 64K
Variant | Acc\uparrow | Wr.\downarrow | Acc\uparrow | Wr.\downarrow
CertMem (full) | 84.3 | 6.8 | 93.5 | 0.5
newest by arrival | 65.5 | 25.2 | 42.2 | 46.7
newest by valid time, no rules | 66.6 | 25.9 | 56.3 | 33.2
total priority | 84.3 | 6.8 | 79.4 | 14.6
without dependency rules | 65.9 | 25.0 | – | –
without complete topics | 83.8 | 7.6 | – | –
without query relaxation | – | – | 88.9 | 0.0
agent chains single lookups | 83.9 | 6.9 | 88.4 | 0.5
```

### 5.3. Memory Size and Conflict Density

*Figure 4. FC-PO with GPT-6 Luna. (a) Wrong-answer rate at 64K in opencode against the share of conflicts perturbed in each of the three ways (15% in FC-PO). (b) Tokens per question against memory size (log scale), mean of the two harnesses; Figure 1(c) gives wrong answers against size.*

The gap widens as the memory grows and as conflicts become more frequent. As shown in Table 2, full-context reading loses 31.3 points of SubEM on FactConsolidation from 32K to 262K, whereas CertMem loses 10.8. As shown in Figure 1(c), on FC-PO the wrong-answer rate of full-context reading rises from 32.3% at 32K to 63.3% at 262K, while CertMem stays below 3%. As shown in Figure 4(a), the single-winner rules fail exactly where the evidence is partial: without perturbation every conflict has one winner, and valid-time overwrite and PRA err on 0.0% and 5.0% of the questions, but as the perturbed share grows to 30% their wrong-answer rates climb to 50.3% and 47.2%. The other baselines err on 12.1–46.7% of the questions even without perturbation, whereas CertMem stays at or below 1.5% at every share. As shown in Figure 4(b), the tokens that CertMem reads per question stay flat at about 11K, whereas full-context reading grows linearly, to 551K at 262K, since the agent reads the tool’s short answer instead of the entire stored history, which full context re-reads.

### 5.4. Ablation Study

Impact of the semantics. To validate that the gains come from certain answers rather than from extraction, we keep CertMem’s extracted facts and replace only the semantics with newest-by-arrival or newest-by-valid-time, which, as single-winner policies, also leave rules unused. As shown in Table 4, the wrong-answer rate on MEME rises from 6.8% to 25.2% and 25.9%, and on FC-PO from 0.5% to 46.7% and 33.2%, which isolates the semantics as the source of reliability. Keeping certain answers, rules and deletions but forcing a total priority raises the FC-PO wrong-answer rate from 0.5% to 14.6%: the partial order itself is what keeps the answers sound when the evidence leaves versions unordered.

Impact of dependency rules. Removing rules raises the wrong-answer rate on MEME from 6.8% to 25.0%, and one-hop cascade and absence accuracy falls from 68% and 79% to 0% and 4%. This is because a dependent value that nobody restates keeps its old version, which no newer statement outranks.

Impact of the query layer. Returning every certain fact about a topic raises MEME’s aggregation accuracy from 62% to 70% and lowers its wrong-answer rate from 7.6% to 6.8%, because the translator often selects only some of the attributes that a topic covers. Relaxation adds 4.6 points of accuracy on FC-PO at 64K while the wrong-answer rate stays below 1%, as all readings must agree.

Impact of the tool interface. When the tool answers one step at a time and the agent must chain the steps itself, accuracy on FC-PO drops by 5.1 points while the wrong-answer rate stays at 0.5%. This is because the agent often fails to split the question into the steps the memory stores, whereas the engine follows every admissible reading of the whole path. On MEME, whose questions mostly take one step, accuracy changes by only 0.4 points and the wrong-answer rate by 0.1. The path therefore belongs inside the engine, not in the agent, which commits to one split.

### 5.5. Mechanism Analysis

Order independence in practice. Re-inserting the extracted FC-PO facts in three random write orders and replaying the agents’ memory calls leaves every answer of CertMem unchanged, as Proposition 4.3 predicts, whereas newest-by-arrival changes 47.1% of its answers. Where the remaining errors come from. On FactConsolidation and FC-PO with GPT-6 Luna, 44.0% of the errors of CertMem are questions whose label the context does not support; the rest come from extraction (32.4%), query translation (17.4%) and the agent departing from the tool’s answer (6.1%), and none from entity linking or the engine (Appendix F).

## 6. Conclusion

We revealed that existing agent memories assume every conflict has a single winner, and showed that this assumption fails silently under partially ordered evidence, dependency changes and deletions. We proposed CertMem, which confines the LLM to extraction and query translation and answers with the certain answers of a prioritized repair semantics with keys, dependency rules and deletions. Experiments on three benchmarks, two harnesses and three backbones showed that CertMem gives far fewer wrong answers at a fraction of the reading cost, revealing that the reliability of agent memory is best decided by database semantics rather than by the judgment of the LLM that reads the memory.
