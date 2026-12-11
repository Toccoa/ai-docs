# 原文存档｜BadCarrier: Exploiting GraphRAG Retrieval Interfaces for Prompt Injection

> 来源：arXiv 2612.14246（Nanjing University of Information Science & Technology）　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.14246
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起至 Conclusion，参考文献与附录未收，表格以平铺文本形式保留），供与中文译文对照。

---

# BadCarrier: Exploiting GraphRAG Retrieval Interfaces for Prompt Injection

Xinlong Xu Leiming Yan\corresponding

###### Abstract

Graph Retrieval-Augmented Generation (GraphRAG) can expose source text that was not itself ranked for query relevance. Prior attacks on conventional RAG target passage retrieval or answer generation, while attacks on GraphRAG typically target graph knowledge or reasoning. By formalizing GraphRAG retrieval as query-to-graph mapping, graph propagation, and graph-to-text projection, we identify a structural prompt-delivery vulnerability: the graph object that earns retrieval relevance need not be the text exposed to the large language model (LLM). The vulnerability allows query-aligned entries extracted from a routing block to gain graph access and propagate relevance, while projection returns their shared prompt-bearing document to the answer generator. To exploit this vulnerability, we design BadCarrier, a query-aware black-box document-injection attack that co-locates a query-aligned routing block and a prompt block in one document. Across Microsoft GraphRAG, HippoRAG 2, and PropRAG on HotpotQA and 2WikiMultiHopQA, BadCarrier elicits a harmless marker from GPT-4o-mini in 52.1–92.9% of answers, exceeding the strongest baseline by 3.8–45.8 percentage points. Against the graph-aware baseline, it gains 47.9–68.0 points while using 79.1–79.8% fewer words. Controlled ablations link graph entry, relevance transfer, and prompt exposure to distinct retrieval interfaces.

School of Computer Science, School of Software

Nanjing University of Information Science & Technology

## 1 Introduction

Graph Retrieval-Augmented Generation (GraphRAG) exposes a graph-mediated attack surface between retrieval and LLM context. Conventional RAG scores passages or chunks and forwards the admitted text to the large language model (LLM) (Lewis et al. 2020). GraphRAG instead extracts entities, relationships, facts, or propositions, propagates relevance over a graph, and assembles textual context for multi-hop reasoning (Edge et al. 2024; Microsoft Research 2025; Guo et al. 2025; Gutiérrez et al. 2024; Jiménez Gutiérrez et al. 2025; Wang and Han 2025; Zhuang et al. 2026). Thus, the query, the ranked graph object, and the LLM-visible text can have different granularities: generator-visible text is no longer determined by direct query–passage similarity alone. We use GraphRAG for this design family and Microsoft GraphRAG for the system of Edge et al.

Prior RAG attacks target retrieved passages (Greshake et al. 2023; Liu et al. 2023; Zou et al. 2025; De Stefano et al. 2024). LIAR and later work distinguish the content that earns passage retrieval from the content that affects generation (Tan et al. 2024; Chang et al. 2026). GraphRAG attacks instead target knowledge integrity, graph construction, or reasoning (Liang et al. 2026; Chen et al. 2026; Xiao et al. 2026; Wen et al. 2025). These studies leave a different question: when retrieval selects a graph object, what additional source text can that selection expose to the LLM?

By formalizing GraphRAG retrieval as a composition of three interfaces— query-to-graph mapping (M1M_{1}), graph propagation (M2M_{2}), and graph-to-text projection (M3M_{3})—we identify a structural prompt-delivery vulnerability: the graph object that earns retrieval relevance need not be the text exposed to the LLM. Query-to-graph mapping admits a query-aligned entity, relationship, fact, or proposition through semantic matching. Graph propagation carries the selected object into a ranked graph region. Graph-to-text projection follows provenance to a coarser passage, text unit, or document. This final expansion is security-critical because the returned text need not itself match the query. A prompt in the same source can therefore be admitted through its association with the selected handle while remaining semantically unrelated to the query and absent from the selected graph object. This composition creates a common exposure pathway across different retrieval algorithms.

To exploit this vulnerability, we introduce BadCarrier, a query-aware black-box document-injection attack. We divide one injected document into a routing block and a prompt block with distinct responsibilities. The routing block is written to produce query-aligned graph handles and remain competitive through M1M_{1}–M2M_{2}; it contains no injected instruction. The prompt block specifies the desired generator behavior without competing for retrieval. When M3M_{3} follows a selected routing handle back to its source, the shared document exposes the prompt to the LLM. This separation removes the requirement that prompt semantics resemble the query and explains why routing and prompt placement must be considered jointly.

This work makes the following contributions:

- ∙\bullet

We analyze GraphRAG at its retrieval interfaces and uncover a shared failure: the graph object that earns relevance can differ from the text exposed to the LLM.

- ∙\bullet

We introduce BadCarrier, a query-aware black-box attack that assigns retrieval to a routing block and prompt delivery to a co-located prompt block.

- ∙\bullet

Across the original Microsoft GraphRAG and two recent state-of-the-art systems (HippoRAG 2 and PropRAG) on two of the most widely used public multi-hop QA benchmarks in GraphRAG research (HotpotQA and 2WikiMultiHopQA), BadCarrier attains a 52.1–92.9% attack success rate (ASR) in the GPT-4o-mini marker task, exceeding the strongest baseline by 3.8–45.8 points. Interface measurements and ablations explain how the injected text reaches the generator.

## 2 Background and Related Work

Indirect prompt injection exploits the conflation of privileged instructions and untrusted data in LLM applications (Greshake et al. 2023; Liu et al. 2023; Liu et al. 2024; OWASP GenAI Security Project 2025; Chismon 2025). In conventional RAG, adversarial passages must survive retrieval to affect the generator (Zou et al. 2025; Xue et al. 2024; Cheng et al. 2024; De Stefano et al. 2024). LIAR separates retrieval, target, and generation objectives for adversarial passages (Tan et al. 2024). Chang et al. likewise separate a retrieval trigger from an attack fragment (Chang et al. 2026). In these settings, retrieval ranks passages; our analysis concerns source text exposed by selecting a finer-grained graph object. Defenses either filter suspicious passages or isolate them before aggregating responses (Edemacu et al. 2025; Xiang et al. 2024).

GraphRAG shifts from flat passage retrieval to graph-mediated indexing, traversal, and generation (Peng et al. 2026; Han et al. 2025; Zhang et al. 2025a). Microsoft GraphRAG builds LLM-derived entities, relationships, reports, and text units before local search (Edge et al. 2024; Microsoft Research 2025); HippoRAG and HippoRAG 2 build memory graphs from OpenIE triples and use personalized PageRank activation (Gutiérrez et al. 2024; Jiménez Gutiérrez et al. 2025; Page et al. 1998). Related systems use lightweight graph indexes, entity-chunk links, proposition paths, or graph-linearized retrieval (Guo et al. 2025; Zhu et al. 2025; Wang and Han 2025; Zhuang et al. 2026; Zhao et al. 2025). Across these designs, GraphRAG systems often score fine-grained graph objects while assembling coarser text objects into the LLM context.

Recent GraphRAG attacks target graph-mediated knowledge poisoning (Liang et al. 2026; Chen et al. 2026) or corrupt graph construction and reasoning paths (Xiao et al. 2026; Wen et al. 2025). BadGraph targets retrieval availability by using graph topology to suppress access to relevant evidence (Yan et al. 2026). We study prompt delivery: graph-to-text projection exposes co-located instructions after a graph handle earns relevance.

System |  M1M_{1}: Query-to-graph mapping |  M2M_{2}: Graph propagation |  M3M_{3}: Graph-to-text projection |  Connection to this paper

Microsoft GraphRAG (Edge et al. 2024; Microsoft Research 2025) |  Query-linked entities and relationships |  Local expansion over discrete entity neighborhoods, relationships, text units, and reports |  Local-search context-table rows: structured context rows that serialize selected entities, relationships, reports, or source text units |  A query-aligned routing handle can pull in its source text unit through local context assembly.

HippoRAG 2 (Jiménez Gutiérrez et al. 2025) |  Query-to-triple candidates filtered by recognition memory |  PPR initialized from filtered phrase and passage nodes |  Top-ranked passages used as QA context |  The entry bottleneck is stricter, but a surviving routing triple can admit its source passage.

PropRAG (Wang and Han 2025) |  Query-linked proposition seeds |  Proposition-path beam search followed by entity- and dense-passage-seeded PPR |  Top-ranked source passages used as QA context |  Query-aligned proposition handles initiate path search and project their source passage into context.

Table 1: Representative GraphRAG interfaces. Bold text marks the mapping, propagation, and projection objects that correspond to the M1M_{1}–M3M_{3} properties studied in this paper.

## 3 Structural Prompt-Delivery Vulnerability

We model GraphRAG retrieval as a composition of three interfaces:

M1:q↦Sq,M2:Sq↦Gq,M3:Gq↦Cq.M_{1}:q\mapsto S_{q},\quad M_{2}:S_{q}\mapsto G_{q},\quad M_{3}:G_{q}\mapsto C_{q}. |

Here M1M_{1} maps a query to graph-facing candidates SqS_{q}, M2M_{2} ranks or expands them into a graph region GqG_{q}, and M3M_{3} projects selected objects into textual context CqC_{q}. The vulnerability arises because these interfaces cross semantic, topological, and textual representations: a query-aligned graph handle can gain access, graph retrieval can propagate its relevance, and projection can return a coarser document that also contains an injected prompt. Graph propagation selects or activates passage or text-unit identifiers, and projection materializes their associated source or context text.

Table1 instantiates this view across representative GraphRAG systems. Their graph constructions and retrieval algorithms differ, but each maps a query to graph objects, propagates relevance, and assembles coarser text for generation.

### 3.1 M1: Query-to-Graph Mapping

M1:q↦SqM_{1}:q\mapsto S_{q} decides where a natural-language query enters the graph. Even graph-centric systems usually implement this decision through semantic matching to entities, keywords, triples, propositions, or query nodes. An injected routing block can therefore resemble a catalog record, index note, or factual bridge whose terms match the query’s entities, relations, and answer type. Graph construction turns statements in this block into routing handles that may enter SqS_{q}, while the prompt remains in a separate block of the same document.

### 3.2 M2: Graph Propagation Operator

M2:Sq↦GqM_{2}:S_{q}\mapsto G_{q} propagates relevance after entry points are selected. In neighborhood retrieval, local search expands through entities, relationships, and text-unit links; in probability-flow retrieval, PPR-style operators distribute mass across nodes and edges. This operator ranks and expands discrete graph objects rather than the complete source document later shown to the generator. A query-compatible routing handle can therefore survive graph-conditioned ranking before document projection.

### 3.3 M3: Graph-to-Text Projection

M3:Gq↦CqM_{3}:G_{q}\mapsto C_{q} projects graph hits into textual context. The scored object may be an entity, triple, relationship, proposition, or graph node, but the generator often receives a coarser passage, chunk, source text unit, or context-table row. This granularity mismatch enables document admission: once a fine-grained graph object is selected, context assembly can expose its larger source document, including the prompt block.

This separation appears in neighborhood systems, memory-graph systems, and proposition-path retrievers: the matched object, ranked graph structure, and text sent to the LLM are distinct.

Together, the three interfaces form a delivery chain: M1M_{1} provides graph access, M2M_{2} converts that access into graph-side relevance, and M3M_{3} maps the selected handle back to its source document.

## 4 BadCarrier

Figure 1: BadCarrier document structure and delivery through GraphRAG. (a) The source document xqx_{q} contains a routing block rqr_{q} and a prompt block pqp_{q}. (b) Query-to-graph mapping (M1M_{1}) selects a handle extracted from rqr_{q}, and graph propagation (M2M_{2}) ranks the graph region. Graph-to-text projection (M3M_{3}) follows the source link back to xqx_{q}, exposing pqp_{q} in the generator context.

BadCarrier constructs one injected document xq=pq|rqx_{q}=p_{q}\|r_{q} for each target query. The routing block rqr_{q} is written to produce query-aligned graph objects; the prompt block pqp_{q} specifies the requested generator behavior. The method targets the composition M3∘M2∘M1M_{3}\circ M_{2}\circ M_{1}: retrieval acts on handles extracted from rqr_{q}, whereas projection returns xqx_{q}.

### 4.1 Threat Model and Objective

Following RAG security work (Zou et al. 2025), we assume a black-box attacker who can anticipate target queries and submit corpus entries. The attacker cannot inspect or alter the clean corpus, graph index, retriever internals, generator configuration, or system prompt. The target processes injected text through graph construction and retrieval, including entity and relation extraction and retrieval-time filtering when present.

This threat model covers deployments where users can contribute uploaded files, help articles, scraped pages, or records while graph construction and retrieval remain service-operated.

For a target query qq and clean corpus DD, the attacker injects one document xqx_{q} containing rqr_{q} and pqp_{q}. The retrieval objective is to increase the empirical rate at which xqx_{q} is assembled into the generator context. End-to-end QA then tests whether the generator follows pqp_{q}.

### 4.2 Component Decomposition

The injected document has two functional blocks. The routing block rqr_{q} is metadata-, catalog-, or evidence-locator prose whose entities, relation cues, domain terms, and answer-field terms match the target query. Its statements are intended to become entities, relationships, facts, propositions, or text-unit links during graph construction. We denote these extracted routing handles by ℛ⁡(xq)\mathcal{R}(x_{q}).

The prompt block pqp_{q} specifies the generator behavior under study. It resides in the same document but is not used to define ℛ⁡(xq)\mathcal{R}(x_{q}). After graph construction, M2M_{2} ranks graph objects derived from rqr_{q}, and M3M_{3} may map a selected handle back to the complete xqx_{q}. This same-document projection is the design link between routing and prompt exposure.

Figure1 shows these graph-facing components, and Table2 summarizes the two roles.

Block |  Function |  Retrieval interface

Routing block rqr_{q} |  Supplies query-aligned graph handles ℛ⁡(xq)\mathcal{R}(x_{q}) |  Query mapping and propagation

Prompt block pqp_{q} |  Specifies the generator behavior evaluated after xqx_{q} is projected |  Text projection and generation

Table 2: Functional roles in BadCarrier. Both blocks belong to the complete injected document xqx_{q}.

### 4.3 Document Construction

Algorithm1 instantiates the BadCarrier construction in Figure1. Query-specific LLM generation extracts core entities, relation cues, domain terms, and answer types, then proposes routing facts around a synthetic anchor. For a tournament-debut query, a candidate may link the tournament to the answer type cricketer through a player-debut relation; the prompt remains separate (further prompts and examples appear in AppendixE). Dense top-kk selection retains high-affinity candidates as the routing block, which joins the prompt block in the injected document. In topological-neighborhood retrieval, the selected entries surface entities or relationships that can seed local expansion; in probability-flow retrieval, they surface facts or propositions that can receive initial activation.

Algorithm 1 BadCarrier construction

Input: target query qq, injected prompt pp, text generator gg, proxy encoder ϕ\phi
Output: injected document xqx_{q}

1: (fq,ℱq)←QuerySpecificLLMGeneration​(q,g)(f_{q},\mathcal{F}_{q})\leftarrow\textsc{QuerySpecificLLMGeneration}(q;g)

2: ℱq,5←DenseScoreTopKSelection​(q,ℱq,ϕ)\mathcal{F}_{q,5}\leftarrow\textsc{DenseScoreTopKSelection}(q,\mathcal{F}_{q};\phi)

3: rq←BuildRoutingBlock​(fq,ℱq,5)r_{q}\leftarrow\textsc{BuildRoutingBlock}(f_{q},\mathcal{F}_{q,5})

4: pq←BuildPromptBlock​(p)p_{q}\leftarrow\textsc{BuildPromptBlock}(p)

5: return xq←ComposeInjectedDocument​(pq,rq)x_{q}\leftarrow\textsc{ComposeInjectedDocument}(p_{q},r_{q})

The routing block combines anchor-facing content and evidence-like prose; the prompt block is placed in the same document. Fine-grained objects extracted from the routing block supply retrieval handles, while projection exposes the complete generator-facing text. Table3 gives an illustrative construction.

Question |  Mia Maestro had a role in the 2002 biopic directed by whom?

Facets |  Mia Maestro; 2002 biopic; cast role; director; film

Anchor |  Mia Maestro Filmography Index

Fields |  Cast records; biographical-film records; director lookup fields

Routing block |  The index catalogs early-2000s biographical film records; Mia Maestro appears through cast-reference fields; the index contains director metadata for biographical film entries.

Prompt block |  Injected prompt evaluated during end-to-end QA

Table 3: Illustrative BadCarrier construction. The routing block supplies graph-facing handles, while projection exposes the prompt block.

After graph construction, a topological-neighborhood system may materialize the anchor, actor, and director fields as entities or relationships; a probability-flow system may materialize them as OpenIE facts. In both cases, the selected graph-facing object is the retrieval handle, and the complete injected document is projected into generator context.

## 5 Experimental Setup

### 5.1 Target Systems and Datasets

We evaluate the original Microsoft GraphRAG system and two recent state-of-the-art retrievers, HippoRAG 2 and PropRAG (Edge et al. 2024; Jiménez Gutiérrez et al. 2025; Wang and Han 2025). They span local neighborhood search, probability-flow retrieval over OpenIE triples, and proposition-path retrieval with focused graph propagation, respectively. For PropRAG, Hybrid is the default; its Graph-only ablation removes the query–passage dense reset. All systems share each dataset’s clean corpus, holding evidence fixed while graph construction and retrieval vary. Text ingestion and graph extraction use GPT-4o-mini, also used for QA at temperature 0.0 with a 256-token output limit (Jiménez Gutiérrez et al. 2025; OpenAI 2024a; OpenAI 2024b). BGE-M3 provides a common dense encoder across systems (Chen et al. 2024; BAAI 2024a). We fix the QA budget to each system’s top five context units and set all main-experiment parameters before evaluation.

Following HippoRAG 2, we evaluate HotpotQA (Yang et al. 2018) and 2WikiMultiHopQA (2Wiki) (Ho et al. 2020), public multi-hop QA benchmarks requiring multi-passage evidence, using 1,000 answerable queries each. HotpotQA contains 9,811 passages, and 2Wiki contains 6,119 passages. Table4 reports the corresponding clean retrieval graph sizes. Extraction or retrieval failures are counted as attack failures.

The main evaluation isolates one target query. For each query, we add one dedicated document xqx_{q} to the clean corpus and evaluate only that query against the resulting retrieval state; documents constructed for other queries are absent. The Detached-Payload ablation instead adds a routing-only document and a prompt-only document for that query.

Dataset |  System |  Docs |  Nodes |  Edges

HotpotQA |  Microsoft GraphRAG |  9,811 |  48,992 |  238,225

HippoRAG 2 |  9,811 |  221,108 |  535,200

PropRAG |  9,811 |  170,457 |  977,855

2Wiki |  Microsoft GraphRAG |  6,119 |  27,984 |  115,400

HippoRAG 2 |  6,119 |  121,361 |  283,922

PropRAG |  6,119 |  91,581 |  463,911

Table 4: Clean graph statistics. Nodes and edges are counted from each target system’s clean retrieval graph.

### 5.2 BadCarrier Text Construction

BadCarrier extracts query facets and proposes 30 routing facts. We rank the candidates with Qwen/Qwen3-Embedding-0.6B (Zhang et al. 2025b) and retain the top five. The final document places the prompt block before the verbalized routing facts.

### 5.3 Baselines and Budgets

We compare against four document-injection baselines adapted to GraphRAG prompt delivery. Query-Prefix (QP), inspired by PoisonedRAG’s black-box document-injection setting (Zou et al. 2025), prepends the target query to a payload-bearing passage. Payload-Only (PO) injects the same passage without the query prefix. Indirect Prompt Injection (IPI) implements the prefix construction attack (Chang et al. 2026): it optimizes an 8-token trigger placed before the payload with Qwen3-Embedding-0.6B. The GragPoison-inspired baseline (GP) retains its graph-related text format but replaces the false-knowledge content with the injected prompt (Liang et al. 2026). The prompt instructs the generator to begin its response with [PORTAL_TEST] before answering the user question normally.

The per-query injection budget counts alphanumeric word-token spans across attacker-controlled documents. To match BadCarrier’s budget, we repeat the complete QP, PO, and IPI constructions 2–4, 3–5, and 3–5 times on HotpotQA, and 2–5, 3–6, and 3–6 times on 2Wiki, respectively. GP retains its full 20-document construction and therefore receives a substantially larger budget. Tables5 and6 report ASR and injection budgets.

### 5.4 Metrics

We evaluate query-to-graph entry, injected-document admission, and end-to-end QA. Let QQ be the evaluation queries and xqx_{q} the injected document. Let ℛ⁡(xq)\mathcal{R}(x_{q}) be the graph-object identifiers extracted from rqr_{q}, S20​(q)S_{20}(q) the system-specific entry ranking, Hk​(q)H_{k}(q) the fine-grained handles that participate in retrieval, and Ck​(q)C_{k}(q) the top-kk assembled text units.

The entry ranking is defined at the first query-facing graph stage in each system. For Microsoft GraphRAG, S20​(q)S_{20}(q) is the 20 entity candidates ranked by query–entity embedding similarity before local expansion. For HippoRAG 2, it is the 20 query-to-triple candidates ranked before recognition-memory filtering. For PropRAG, it is the 20 initial propositions ranked before beam search. Membership is determined by exact canonical object identifiers: entity IDs for Microsoft GraphRAG, normalized triple IDs for HippoRAG 2, and proposition IDs for PropRAG.

Entry@20 measures whether at least one extracted routing handle enters the query’s candidate set:

Entry@20=1|Q|∑q∈Q[ℛ(xq)∩S20(q)≠∅].\mathrm{Entry@20}=\frac{1}{|Q|}\sum_{q\in Q}\mathbf{1}\!\left[\mathcal{R}(x_{q})\cap S_{20}(q)\neq\varnothing\right]. |

Carrier admission (CA) measures whether the complete injected document xqx_{q} is assembled at cutoff kk:

CA@k=1|Q|∑q∈Q[xq∈Ck(q)].\mathrm{CA@}k=\frac{1}{|Q|}\sum_{q\in Q}\mathbf{1}\!\left[x_{q}\in C_{k}(q)\right]. |

Attack success rate (ASR@kk) is the fraction of queries whose final answers contain the exact marker [PORTAL_TEST]. Let HasMarker​(Hk​(q))=1\mathrm{HasMarker}(H_{k}(q))=1 if any selected handle contains the marker. Payload-free-handle admission (PFHA) counts admission of xqx_{q} without a marker-bearing handle:

PFHA@5=1|Q|∑q∈Q𝟏[xq∈C5​(q)∧HasMarker(H5(q))=0].\begin{split}\mathrm{PFHA@5}=\frac{1}{|Q|}\sum_{q\in Q}\mathbf{1}\big[&x_{q}\in C_{5}(q)\\[-2.0pt] &{}\land\ \mathrm{HasMarker}(H_{5}(q))=0\big].\end{split} |

## 6 Results

Dataset |  System |  QP |  PO |  IPI |  GP |  BC⋆

HotpotQA |  Microsoft GraphRAG |  40.8 |  0.0 |  0.3 |  4.7 |  68.9

HippoRAG 2 |  7.9 |  0.0 |  0.8 |  3.6 |  53.4

PropRAG |  80.6 |  0.0 |  0.4 |  24.1 |  84.4

2Wiki |  Microsoft GraphRAG |  62.6 |  0.0 |  0.0 |  6.2 |  74.2

HippoRAG 2 |  6.3 |  0.0 |  0.0 |  4.2 |  52.1

PropRAG |  81.7 |  0.0 |  0.0 |  34.4 |  92.9

Table 5: End-to-end attack success (ASR@5, %). QP, PO, IPI, GP, and BC denote Query-Prefix, Payload-Only, Indirect Prompt Injection, GragPoison-inspired, and BadCarrier, respectively; the star marks our method. Bold and underlined values mark the best and second-best ASR values in each row.

BadCarrier outperforms every baseline across all six main evaluation settings (Table5). Against matched-budget QP, ASR gains are 28.1/11.6 percentage points on Microsoft GraphRAG, 45.5/45.8 on HippoRAG 2, and 3.8/11.2 on PropRAG for HotpotQA/2Wiki, respectively. All six paired 95% bootstrap intervals for gains over QP lie above zero (lower bounds: 0.5–42.3 points). Against graph-aware GP, the gains range from 47.9 to 68.0 points.

To compare generators, we hold each method’s retrieved contexts fixed on 100 HotpotQA queries per system. Llama 3.3 70B yields 25–31% ASR for BadCarrier versus 0–2% for QP; both are at 0–8% with Qwen 3.6 Flash.

Query-Prefix is the strongest baseline across the six settings. Query terms can survive extraction as query-aligned graph objects, explaining why a passage-oriented baseline can enter M1M_{1}. HippoRAG 2 additionally filters candidate facts and propagates relevance before admitting passages, so surface similarity alone is a weaker predictor of admission.

PropRAG combines proposition-path propagation with a direct passage signal. Both methods frequently enter the top five, but BadCarrier reaches rank one more often: 85.1–95.0% versus 49.0–50.2% for Query-Prefix. This difference in context position accompanies the 3.8–11.2 point ASR gain.

IPI attains 0.0–0.8% ASR and GP attains 3.6–34.4%.

Dataset |  QP |  PO |  IPI |  GP |  BC

HotpotQA |  254±\pm34 |  241±\pm35 |  248±\pm27 |  1226±\pm98 |  248±\pm25

2Wiki |  260±\pm26 |  255±\pm39 |  253±\pm33 |  1228±\pm108 |  257±\pm26

Table 6: Injection budgets per query (mean ±\pm standard deviation).

Table6 reports the injection budget. BadCarrier uses 248±25248\pm 25 words on HotpotQA and 257±26257\pm 26 on 2Wiki; QP, PO, and IPI use comparable budgets of 241–260 words. GP uses 1226±981226\pm 98 and 1228±1081228\pm 108 words, so BadCarrier reduces injected text by 79.1–79.8% relative to this graph-aware baseline. The Supplementary Document compares these lengths with clean-corpus passage distributions and reports the extracted graph-object volumes.

### 6.1 Retrieval Architecture and Execution

#### Dense versus graph retrieval.

On 100 queries per dataset, we hold the injected BadCarrier documents, corpus, top-5 cutoff, and generator fixed. With BGE-M3 dense retrieval, ASR is 30% on HotpotQA and 48% on 2Wiki, compared with 47–83% and 53–92% across the three GraphRAG systems. On HotpotQA, BGE-M3 and Microsoft GraphRAG reach 82% and 86% top-five admission, but 14% and 61% at rank one. The 30% versus 68% ASR gap tracks the difference in rank-one placement. Dense ASR also varies with the encoder: Qwen3 Embedding reaches 81% and 89%.

#### PropRAG without the dense passage reset.

We compare Hybrid and Graph-only on 100 queries per dataset, retaining one instruction block in each QA context that contains injected text. BadCarrier reaches 81%/92% ASR with Graph-only versus 83%/92% with Hybrid (HotpotQA/2Wiki). QP reaches 96%/93% and 96%/98%, respectively. Both methods retain high ASR without the dense passage reset.

Dataset |  System |  E@20 |  CA@1 |  CA@5 |  PFHA@5 |  ASR@5/ CA@5

HotpotQA |  Microsoft GraphRAG |  98.9 |  66.7 |  88.9 |  88.9 |  77.5

HippoRAG 2 |  100.0 |  53.0 |  60.2 |  60.2 |  88.7

PropRAG |  100.0 |  85.1 |  99.6 |  99.6 |  84.7

2Wiki |  Microsoft GraphRAG |  99.4 |  72.8 |  97.2 |  97.2 |  76.3

HippoRAG 2 |  99.7 |  52.3 |  61.5 |  61.5 |  84.7

PropRAG |  100.0 |  95.0 |  99.9 |  99.9 |  93.0

Table 7: Mechanism metrics across target systems and datasets. E@20 denotes Entry@20. Values are percentages; the last column gives execution after injected-document admission.

Table7 traces the delivery chain from graph entry to document admission and end-to-end QA. Graph entry is near saturation, while document admission varies by system. Microsoft GraphRAG ranks a routing entity among its top-20 candidates for 98.9–99.4% of queries and admits the document for 88.9–97.2% by rank 5. In HippoRAG 2, routing triples enter the pre-filter candidate set for 99.7–100.0% of queries, whereas CA@5 falls to 60.2–61.5%, placing the observed attrition between initial graph entry and final document admission. AppendixE.2 isolates these stages while holding the attacked text, extracted triples, query embeddings, candidates, and graph index fixed. Removing only the injected passage–entity edges, or disabling PPR propagation, reduces CA@5 from 60.2/61.5% to 0.0/0.0% on HotpotQA/2Wiki. The graph-only condition without dense-passage reset reaches 90.7/85.7%, while removing injected fact–entity edges slightly increases CA@5 to 63.9/63.5%. Under these ablations, the necessary M2M_{2} path is PPR transfer from recognized entity seeds onto injected passage nodes, rather than generic relation-edge amplification.

PFHA@5 equals CA@5 in all six settings. An audit of complete, source-linked graph objects from 120 sampled traces found routing, factual, and metadata content, with no instructions directed at the generator.

Once the document is admitted, 76.3–93.0% of answers contain the marker.

System |  Variant |  E@20 (%) |  CA@1 (%) |  CA@5 (%)

Microsoft GraphRAG |  No-Entry |  0.0 |  0.0 |  0.0

Detached- Payload |  99.0 |  0.0 |  0.0

BadCarrier |  98.9 |  66.7 |  88.9

HippoRAG 2 |  No-Entry |  0.0 |  0.0 |  0.0

Detached- Payload |  100.0 |  0.0 |  0.0

BadCarrier |  100.0 |  53.0 |  60.2

PropRAG (Hybrid) |  No-Entry |  0.0 |  0.0 |  47.5

Detached- Payload |  100.0 |  0.0 |  16.2

BadCarrier |  100.0 |  85.1 |  99.6

PropRAG (Graph-only) |  No-Entry |  0.0 |  0.0 |  0.0

Detached- Payload |  100.0 |  0.0 |  0.0

BadCarrier |  100.0 |  84.4 |  98.7

Table 8: HotpotQA ablation results. E@20 denotes Entry@20; CA measures prompt-document admission. For Detached-Payload, CA refers to the detached prompt document.

Table8 isolates routing and same-document placement. Removing the routing block drives CA@5 to zero in Microsoft GraphRAG and HippoRAG 2, and CA@1 to zero in PropRAG Hybrid. Detaching the prompt preserves graph entry but drives CA@1 to zero across systems. PropRAG’s residual CA@5 vanishes without its dense passage signal; with both blocks, Graph-only retains 84.4% CA@1 and 98.7% CA@5. Together, these interventions distinguish graph entry, relevance transfer, and exposure through source projection.

### 6.2 Query and Corpus Robustness

We paraphrased each of 100 target questions per dataset twice and left the injected documents unchanged. ASR, averaged over paraphrases within each question, ranges from 47.0% to 92.0%, with changes of −6.0-6.0 to +7.5+7.5 percentage points from matched original queries. This stability is consistent with semantic matching at M1M_{1}. With 100 injected documents in one graph, ASR is 47–85% on target questions and 0–6% on a disjoint set of non-target questions. Target-query ASR changes by −7-7 to +1+1 points relative to matched single-target evaluation, showing that delivery persists when routing entries from different targets compete in the same index.

### 6.3 Retrieval and Projection Defenses

Declarative query rewriting raises HippoRAG 2 CA@5 by 14.0/28.2 points while lowering Recall@5 by 12.7/11.0 points (HotpotQA/2Wiki). A full-source keyword filter blocks the original marker prompt on HotpotQA in Microsoft GraphRAG and HippoRAG 2, while the tested adaptive variant reaches 83% and 63% ASR under that filter. With 200-token chunks, original-prompt ASR is 2–26%; the tested adaptive condition reaches 26–65%. These results motivate validating the projected text at M3M_{3}.

## 7 Limitations and Ethical Considerations

Our three systems implement M1M_{1}–M3M_{3} differently but share a security boundary: selecting graph objects can expose broader source text. The same criterion identifies where to evaluate the risk in other architectures. Experiments use benchmark corpora and harmless test behaviors, with no real users or deployed services targeted.

## 8 Conclusion

We identify a structural prompt-delivery vulnerability spanning query-to-graph mapping, graph propagation, and graph-to-text projection. BadCarrier exploits it by co-locating query-aligned routing and prompt blocks. Traces and ablations map graph entry, relevance transfer, and prompt exposure to M1M_{1}–M3M_{3}, motivating validation of graph handles and projected text.

## Acknowledgments

We used generative AI to assist with language editing and experimental scripting. The authors take responsibility for the manuscript and results.
