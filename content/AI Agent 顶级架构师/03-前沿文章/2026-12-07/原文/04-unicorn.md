# 原文存档｜UniCoRn: A Benchmark for Unified Compression and Reranking

> 来源：arXiv 2611.35302　｜　日期：2026-11-25
> 原文链接：https://arxiv.org/abs/2611.35302
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Reranking and context compression are complementary strategies for identifying relevant document context in retrieval-augmented generation.
Despite recent methods that combine both, their joint evaluation remains limited. Existing benchmarks measure end-task accuracy in clean retrieval settings, revealing little about why methods fail or how compression interacts with reranking. We introduce UniCoRn, a three-tier benchmark for unified evaluation of compression and reranking. The first tier, unit testing, isolates compression failure modes under controlled, retrieval-free settings. The second-tier, integration testing, evaluates reranking and compression over a fixed retrieval pool spanning 17 datasets, 10 domains, and 5 languages. The final, system testing, measures robustness inside search agents with dynamic retrieval. Further, we introduce metrics for preservation of answer-critical evidence and reranking-pruning alignment. We evaluate 11 compression methods while training models for both hard and soft compression, enabling a direct comparison between the two regimes.

### 1 Introduction

Large language models (LLMs) offer context windows of hundreds of thousands of tokens, but often fail to exploit them effectively (Liu et al., 2024; Hong et al., 2025).
In Retrieval-Augmented Generation (RAG) (Lewis et al., 2020), reranking effectively reduces the number of documents, but not the size of each, so large spans of irrelevant text still reach the LLM, degrading answer quality and increasing cost.
Combining reranking with context compression has been proposed as a natural solution (Chirkova et al., 2025).

A wide range of context compression methods have been introduced (Wang et al. (2023); Jiang et al. (2024); Louis et al. (2026); inter alia).
Their evaluation, however, remains underdeveloped. Many are tested on classic RAG benchmarks built from standardized Wikipedia corpora (Petroni et al., 2021), whereas production documents are far more diverse: noisy, of varying length, drawn from specialized domains, and laden with tables and formatting artifacts. Evaluations also tend to be fragmented, reporting only end-task accuracy and rarely revealing why a method fails. Crucially, none of the benchmarks measures compression and reranking jointly: a compressor is scored on retrieval quality without inspecting which evidence it discards.

Figure 1: Three tiers for evaluating context compression. The compressor is held
fixed across tiers; only the retrieval regime changes, from absent, to computed
once and frozen, to produced live on every agent call.

We introduce UniCoRn, a benchmark that evaluates compression and reranking quality across three tiers and on domains relevant to real-world enterprise settings. The Unit Test probes a compressor in isolation on controlled, retrieval-free inputs, exposing failure modes over evidence position, distractors, length, and language. The Integration Test freezes a realistic pool shared across methods, measuring rerank-and-compress quality on diverse data. The System Test embeds the compressor in a live search agent, where the output of the former searches shapes later queries, stressing robustness under compounding, closed-loop errors. We further propose two diagnostic metrics beyond end-task accuracy: whether the evidence needed to answer survives compression, and whether a method’s reranking decisions and its compression rate agree on document relevance.

We evaluate a diverse set of publicly available hard and soft compression methods on our benchmark to obtain a comprehensive picture of their strengths and weaknesses. Because existing methods are trained with various base models and data, direct comparisons between the two compression regimes are difficult. We therefore train hard and soft baselines using matched base models and training data. With targeted improvements to the training setup, our hard compression model surpasses all prior baselines, and our soft model surpasses the prior soft baseline.

Our main contributions are as follows:

• 
We introduce UniCoRn11
 1
 
 
 
 https://huggingface.co/datasets/unicorn-rerank/unicorn-benchmark22
 2
 
 
 
 https://github.com/byunsj/unicorn-benchmark for evaluating ranking and compression quality over three tiers from unit testing to end-to-end system testing.

• 
We evaluate various compression methods on UniCoRn, isolating their strengths and weaknesses in realistic and noisy settings.

• 
We train and release directly comparable hard33
 3
 
 
 
 https://huggingface.co/unicorn-rerank/unicorn-comp-h and soft44
 4
 
 
 
 https://huggingface.co/unicorn-rerank/unicorn-comp-s compression baselines that define the current Pareto frontier on our benchmark.

### 2 Background and Related Work

#### Context Compression.

Context compression methods can be broadly categorized into two main regimes. Hard compression methods operate in the token space and reduce the number of tokens passed to the decoder model. Hard compression can be abstractive Xu et al. (2024); Yoon et al. (2024), where the compressor model generates a short summary of the document to compress, or extractive, where the compressor selects spans to pass to the decoder on a token-level (Pan et al., 2024; Jiang et al., 2024) or sequence-level (Hwang et al., 2024; Mohamed et al., 2026; Do et al., 2026; Xu et al., 2024). Soft compression methods operate in the latent space of the decoder (Cheng et al., 2024; Rau et al., 2025; Louis et al., 2025; Louis et al., 2026; Li et al., 2026; Pilchen et al., 2026) and aim to compress relevant context into vector representations.

In a RAG setting, context compression can either be query-aware, i.e., dependent on the search query, or query-agnostic. Query-aware compression naturally fits with the reranking stage in retrieval pipelines, which is often realized by cross-encoders (Nogueira et al., 2019; Lin et al., 2020).
Other work integrates reranking into the generator itself (Yu et al., 2024b), but still passes each selected document in full.
Recent work has started to leverage the synergy between reranking and compression (Déjean and Clinchant, 2026), and our benchmark sits exactly at this intersection.

#### RAG Benchmarks.

Retrieval benchmarks comprehensively evaluate systems across diverse domains and languages (Thakur et al., 2021; Zhang et al., 2023; Muennighoff et al., 2023).
More recent benchmarks focus on various aspects of RAG, such as challenging technical (Thakur et al., 2026) and enterprise (Loison et al., 2026) documents, multi-hop (Tang and Yang, 2024), reasoning (SU et al., 2025), and deep research (Chen et al., 2025). Diagnostic frameworks further analyze RAG beyond end-task accuracy, either with fine-grained metrics for the retriever and generator (Ru et al., 2024) or by studying how retriever, reranker, and reader configurations interact (Hsia et al., 2025), but none of them treats compression as a separate component.
Our benchmark complements these works by explicitly focusing on context compression as a new dimension to evaluate.

### 3 Evaluation Settings

| Setting |
| Retrieval |
| Context Control |
| Scale |
| What it evaluates |
| Unit Test |
| Free |
| Full; position, distractors, length, language are experimenter-set |
| 100 (10 Q types ×× 10) |
| Mechanistic failure modes of the compressor alone |
| Integration Test |
| Fixed |
| Realistic but frozen; identical pre-retrieved pool |
| 12,775 (10 domains, 5 languages) |
| Generalization across domain, language, document length |
| System Test |
| Dynamic |
| Live; the compressor’s output shapes the agent’s next query |
| 1,076 (2 domains, variable # calls) |
| End-to-end robustness under compounding, closed-loop errors |
Table 1: UniCoRn Tiers. Retrieval regime varies across tiers: a single document with no retrieval (Unit), a fixed pool retrieved once and shared across methods (Integration), or documents retrieved turn-by-turn by a live agent reacting to the compressor’s own output (System).

UniCoRn mirrors the
software-testing pyramid: Unit Test, Integration Test, and
System Test.
The one technical variable that changes across tiers is how the compressor’s input documents are obtained, so we tag each tier with its retrieval regime, retrieval-free, retrieval-fixed, or retrieval-dynamic. See Figure 1 and Table 1.

#### 3.1 Unit Test (Retrieval-Free)

This tier removes retrieval altogether. Context is manually assembled to target one specific failure mode, so any failure is
attributable to the compressor itself rather than to what was retrieved. We build 10 queries for each of 10 diagnostic query types, for a
total of 100 queries (Table 2), each isolating one
mechanism that a compressor could plausibly get wrong (e.g., evidence split across two widely separated positions, or a
same-topic adversarial distractor).
Refer to Appendix F.1 and
Table 17 for details on data construction.

| Query Type |
| Source |
| Multi-hop Long |
| HotpotQA (bridge) |
| Numerical Tables |
| FinQA, Wikipedia |
| Scattered Evidence |
| arXiv papers |
| Information Density |
| SQuAD v1.1, Wikipedia |
| Adversarial Distractor |
| HotpotQA |
| Contextualized |
| Quoref |
| Union |
| Wikipedia |
| Summarization |
| Wikipedia |
| Ugly Formatting |
| FinQA, Wikipedia |
| Cross-lingual |
| ViDoRe-FR, KorQuAD, JSQuAD |
Table 2: Unit Test: ten query types and source datasets.
Details and citations are in Table 17
(Appendix F).

#### 3.2 Integration Test (Retrieval-Fixed)

This tier plugs the compressor into the full
rerank → compress → generate → judge pipeline.
Tasks are selected to represent diverse domains with a focus on noisy, real-world and enterprise data (Table 3).
Retrieval is computed once per query and held
fixed. Cohere Embed-4 (Cohere, 2025a) returns the top-50 candidates, with any missing gold document manually inserted to ensure its inclusion. All methods rerank
and compress this same 50-document pool down to their own top-5. Relative to the Unit Test, this tier trades fine-grained failure
attribution for realism such as genuine document noise, different languages, and long documents.

| Dataset |
| Lang. |
| Domain |
| Query Type |
| #Q |
| Highlighted aspect |
| ViDoRe V3
(Loison et al., 2026) |
| En |
| Computer Science, Finance, HR, Industrial, Pharmaceuticals |
| Document-grounded (extractive, numerical, boolean, multi-hop) |
| 1,489 |
| Enterprise domains; PDF → Markdown |
| Fr |
| Energy, Finance, Physics |
| Document-grounded |
| 930 |
| Multilingual |
| Academic Papers (New)
(Alican Acar, 2024) |
| En |
| arXiv scientific papers |
| Numbers/metrics, Entities, Multi-hop logic |
| 372 |
| Long docs; synthetically generated from ArXiver |
| JSQuAD
(Kurihara et al., 2022) |
| Ja |
| Wikipedia |
| Extractive |
| 200 |
| Multilingual |
| KorQuAD
(Kim et al., 2020) |
| Ko |
| Wikipedia |
| Extractive |
| 100 |
| Multilingual; HTML → MD |
| KLUE-MRC
(Park et al., 2021) |
| Ko |
| News, Wikipedia |
| Extractive |
| 200 |
| Multilingual |
| LegalQuAD
(Hoppe et al., 2021) |
| De |
| Legal |
| Extractive |
| 200 |
| Multilingual, Legal |
| FinQA
(Chen et al., 2021) |
| En |
| Finance; earnings reports |
| Numerical reasoning |
| 1,138 |
| Tables (hard to compress) & Calculation |
| HotpotQA
(Yang et al., 2018) |
| En |
| Wikipedia |
| Multi-hop (2-hop) |
| 7,405 |
| Multi-hop reasoning |
| Enterprise RAG Bench
(Sun et al., 2026) |
| En |
| Simulated enterprise docs (Slack, Jira, Confluence) |
| Constrained, Semantic, Conflicting info, … |
| 470 |
| Realistic enterprise RAG |
| ConditionalQA
(Sun et al., 2022) |
| En |
| Public policy |
| Extractive, boolean, conditional, multi-hop |
| 271 |
| Scenario descriptions, conditional answers |
| Total |
| 10 domains, 5 languages |
| 12,775 |
Table 3: Integration Test datasets. All examples provide a pre-retrieved candidate pool (with the gold document guaranteed within the top-50 candidates) and gold-evidence span annotations. (Academic Paper is the sole exception that uses a fixed 10-document pool; Appendix B).

#### 3.3 System Test (Retrieval-Dynamic)

The System Test embeds the compressor inside a live search agent that issues its
own queries over multiple turns and decides, based on what the compression model returns,
whether to answer or search again.
Retrieval is no longer fixed, so any passage the compressor processes incorrectly can steer the agent toward a worse follow-up query, letting errors compound turn over turn in ways invisible to single-shot evaluation. This tier spans two complementary settings drawn from existing agentic
benchmarks: open-domain web browsing over a large, heterogeneous corpus
(BrowseComp-Plus (Chen et al., 2025)) and
structured, table- and number-heavy enterprise document QA
(OfficeQA (Databricks, 2025; Opsahl-Ong et al., 2026)), for a
combined 1,076 queries.

Following Chen et al. (2025), the baseline passes the top-5 retrieved documents to the agent without reranking or compression. We use Qwen3-Embedding-8B over the pre-built BrowseComp-Plus index for retrieval and gpt-oss-120B as the agent. OfficeQA follows the same protocol with Embed v4 as the retriever.
For all compressors we use the recommended thresholds, and conservative settings only when these compress too aggressively (Appendix H.1). For OfficeQA we mainly report exact and numeric-tolerance accuracy following Databricks (2025). LLM-judge results are in Appendix H.2.2.
More details in Appendix H.1.

### 4 Metrics

UniCoRn uses LLM judge scores as the main quality metric across tiers.
Evidence Recall and Ranking-Compression Alignment are introduced as additional diagnostic metrics.

#### LLM Judge.

Across all tiers, generated answers are
scored by an LLM judge (Qwen3.5-35B-A3B, Qwen Team (2026)) against reference answers. See Appendix E for
prompting details and robustness of judge selection.

#### Evidence Recall.

End-task accuracy alone cannot tell whether a compressor discarded the
information needed to answer. Evidence Recall measures the fraction of gold evidence that survives compression.
Three datasets (ConditionalQA, HotpotQA and LegalQuAD) provide native evidence annotations that are used directly.
For all remaining datasets, evidence spans are annotated by an ensemble of two LLMs:
a span selected by both models gets weight w=2w{=}2, a span selected by one gets w=1w{=}1, and the metric is
the weight of preserved spans divided by the weight of all gold spans. This
rewards consensus evidence more while still crediting single-model spans.
A human-annotated subset validates the LLM annotations
(Appendix C).

#### Ranking–Compression Alignment.

Ideally, ranking and compression should agree and the top-ranked document should not be emptied entirely. We report three diagnostics
(Table 11). M1, top-1 empty rate: the fraction of
queries for which compression completely removes the rank-1 document. M2, rank alignment: per query, the Spearman agreement
between the reranker order and the order induced by token retention
kept⁡(d)/orig⁡(d)kept(d)/orig(d), averaged over queries. M3,
downstream impact: the gap in mean judge accuracy between queries whose
rank-1 document stays nonempty and those whose rank-1 document is emptied (Appendix D.1).

| Model (threshold, comp %) |
| Multi-hop |
| Numeric |
| Scattered |
| Info-dens. |
| Adversar. |
| Context. |
| Union |
| Summariz. |
| Ugly-fmt |
| X-lingual |
| Avg. |
| Unpruned (Oracle) |
| 0.77 |
| 0.99 |
| 0.97 |
| 1.00 |
| 1.00 |
| 1.00 |
| 0.97 |
| 0.35 |
| 0.90 |
| 0.96 |
| 0.89 |
| Comp-H (ours) (τ0.4, 75%) |
| 0.52 |
| 0.72 |
| 0.45 |
| 0.87 |
| 0.71 |
| Comp-S (ours) (94%) |
| 0.03 |
| 0.71 |
| 0.15 |
| 0.81 |
| 0.60 |
| 0.76 |
| 0.23 |
| 0.80 |
| 0.24 |
| 0.51 |
| Semantic Highlight (τ0.1, 76%) |
| 0.65 |
| 0.74 |
| 0.41 |
| 0.88 |
| 0.51 |
| 0.89 |
| 0.79 |
| OpenProvence (τ0.2, 76%) |
| 0.71 |
| 0.88 |
| 0.71 |
| 0.71 |
| 0.88 |
| 0.36 |
| 0.89 |
| 0.71 |
| 0.78 |
| Provence (τ0.2, 74%) |
| 0.32 |
| 0.93 |
| 0.71 |
| 0.80 |
| 0.62 |
| 0.89 |
| 0.48 |
| 0.70 |
| 0.73 |
| DSLR-Zerank (τ0.3, 73%) |
| 0.51 |
| 0.62 |
| 0.90 |
| 0.33 |
| 0.78 |
| 0.48 |
| 0.89 |
| 0.78 |
| 0.73 |
| Sentinel (τ0.3, 72%) |
| 0.88 |
| 0.63 |
| 0.90 |
| 0.73 |
| 0.45 |
| 0.39 |
| 0.70 |
| 0.67 |
| 0.72 |
| RECOMP (τ0.5, 68%) |
| 0.41 |
| 0.90 |
| 0.52 |
| 0.90 |
| 0.81 |
| 0.61 |
| 0.23 |
| 0.33 |
| 0.60 |
| 0.03 |
| 0.53 |
| XProvence (τ0.3, 78%) |
| 0.03 |
| 0.42 |
| 0.06 |
| 0.91 |
| 0.70 |
| 0.64 |
| 0.70 |
| 0.60 |
| 0.71 |
| 0.51 |
| 0.53 |
| Oscar (94%) |
| 0.02 |
| 0.33 |
| 0.05 |
| 0.87 |
| 0.90 |
| 0.25 |
| 0.41 |
| 0.42 |
| 0.11 |
| 0.42 |
| LLMLingua-2 (τ0.2, 76%) |
| 0.17 |
| 0.32 |
| 0.09 |
| 0.47 |
| 0.12 |
| 0.41 |
| 0.20 |
| 0.51 |
| 0.43 |
| 0.31 |
| 0.30 |
| Keyword Snippet (86%) |
| 0.03 |
| 0.32 |
| 0.07 |
| 0.41 |
| 0.21 |
| 0.42 |
| 0.01 |
| 0.18 |
| 0.12 |
| 0.42 |
| 0.22 |
| LongLLMLingua (τ0.2, 65%) |
| 0.05 |
| 0.13 |
| 0.04 |
| 0.33 |
| 0.22 |
| 0.23 |
| 0.06 |
| 0.07 |
| 0.31 |
| 0.13 |
| 0.15 |
Table 4: Per-query-type judge accuracy on the Unit Test at matched compression ratio (each at the threshold closest to
75%). Comp-S, Oscar and Keyword Snippet expose no keep-threshold and therefore appear as
single points (compression ratio in parentheses); for the two soft compressors this is
the nominal rate-16 figure. Blue outline marks the best pruning model per column, ties included.

### 5 Compression Methods

This section first presents evaluated existing methods and then our own trained baselines.

#### 5.1 Existing Public Baselines

We compare different existing baselines including hard and soft compression. Provence (Chirkova et al., 2025), XProvence (Mohamed et al., 2026), OpenProvence (Tateno, 2025), Semantic Highlight (Zilliz, 2026), LLMLingua-2 (Pan et al., 2024), LongLLMLingua (Jiang et al., 2024), Sentinel (Zhang et al., 2026), RECOMP (Xu et al., 2024), DSLR (Hwang et al., 2024) 55
 5
 
 
 
 We use Zerank-2 as reranker for DSLR, following ZeroEntropy (2026)., and OSCAR (Louis et al., 2026).
We additionally include Keyword Snippet, a rule-based baseline that scores spans by
query-term overlap and applies no learned model. See Table 7 in Appendix A for details.

For Integration and System Tests, we keep the top-5 of the 50 retrieved
candidates by each method’s document-level score. Semantic Highlight,
LLMLingua-2, Sentinel, RECOMP, OSCAR, and Comp-S produce no ranking signal,
so we rerank their candidates with bge-reranker-v2-m3 (Chen et al., 2024) before
compression. For Unit and Integration Tests, all methods feed their retained text to a shared
generator, Qwen3.5-9B (Qwen Team, 2026), except OSCAR, which decodes with its own trained
model.

#### 5.2 Matched Hard and Soft Compression

Existing baselines use a wide variety of base models and training corpora.
To allow for a more direct comparison between the hard and soft compression regimes, we train our own hard (Comp-H) and soft (Comp-S) compressor baselines using identical base model, generator and training data.

#### Compressor.

Both compression regimes share the same pre-trained base. We select BidirLM-0.6B (Boizard et al., 2026), a Qwen decoder adapted to a bidirectional encoder by continued pre-training.
For Comp-H, we follow the setup of Chirkova et al. (2025) with a per-token relevance prediction head and a per-sequence reranking head.
For Comp-S, we follow Louis et al. (2026) in appending learnable memory tokens to the compressor input.

#### Training data.

The first pool of training data, shared with many public baselines, primarily contains queries and documents sourced from web search and Wikipedia, such as MSMarco (Bajaj et al., 2016) or Natural Questions (Kwiatkowski et al., 2019), extended by similar multilingual data.
We extend this data by a second pool that consists of publicly available corpora of parsed PDF documents, such as from ColPali (Faysse et al., 2025).
Each training sample consists of query, positive, and mined hard negative documents.
Details on the exact training datasets used can be found in Appendix I.1.

For Comp-H, we derive sequence level relevance annotations from an LLM teacher.
To support diverse and multilingual documents, all text is segmented with the model-based method proposed in Frohmann et al. (2024).
We add rule-based segmentation for splitting tables into rows.
All segmented documents are then annotated with Qwen3.5-27B (Qwen Team, 2026) with reasoning enabled.
For Comp-S, we augment all training samples with answers by the generator from the non-compressed documents.
For reranking, we obtain teacher scores by scoring all samples with Cohere Rerank 4 Pro (Cohere, 2025b).
As a last preparation step, we filter all training sets to remove samples with low consistency between the span relevance and the reranking teacher.
See Appendix I.2 for details on filtering and Appendix I.3 for training details.

### 6 Results & Analysis

2

Figure 2: Average answer accuracy (left), evidence recall (middle), and
reranking nDCG@5 (right) on the 17 Integration Test datasets. Open
circles mark each reranker’s no-pruning top-5 baseline, and the gold-oracle line is the
setting where full gold documents are given. Soft compressors produce no readable
text and thus no evidence recall, so they appear only on the left. Evidence recall counts a gold
evidence sentence that survives in the kept context.
Comp-H ranks evidence best in all three panels.

| EN Factoid / RAG |
| Multilingual |
| Vidore – EN |
| Vidore – FR |
| Model (config, ratio) |
| Acad. |
| ConQA |
| FinQA |
| Hotpot |
| Enter. |
| JSQ. |
| KorQ. |
| KLUE |
| Legal |
| CS |
| Fin. |
| HR |
| Ind. |
| Pharm. |
| Energy |
| Fin. |
| Phys. |
| Gold Oracle |
| .95 |
| .76 |
| .55 |
| .87 |
| .83 |
| .96 |
| .84 |
| .88 |
| .83 |
| .69 |
| .64 |
| .61 |
| .62 |
| .58 |
| .63 |
| .58 |
| .55 |
| Comp-H (τ0.2, 75%) |
| .66 |
| .46 |
| .92 |
| .75 |
| Comp-S (94%) |
| .16 |
| .48 |
| .07 |
| .42 |
| .33 |
| .61 |
| .18 |
| .25 |
| .33 |
| .62 |
| .37 |
| .37 |
| .39 |
| .33 |
| .42 |
| .34 |
| .50 |
| Oscar (94%) |
| .12 |
| .40 |
| .04 |
| .12 |
| .49 |
| .07 |
| .17 |
| .07 |
| .57 |
| .24 |
| .28 |
| .34 |
| .32 |
| .22 |
| .16 |
| .26 |
| DSLR-Zerank (τ0.5, 75%) |
| .72 |
| .66 |
| .27 |
| .23 |
| .41 |
| .58 |
| .49 |
| .57 |
| .51 |
| .44 |
| .45 |
| .39 |
| .46 |
| .53 |
| .43 |
| .53 |
| OpenProvence (τ0.2, 74%) |
| .84 |
| .29 |
| .44 |
| .50 |
| .92 |
| .61 |
| .61 |
| .70 |
| .62 |
| .45 |
| .52 |
| .46 |
| .45 |
| .51 |
| .43 |
| .45 |
| Semantic HL (τ0.1, 77%) |
| .80 |
| .63 |
| .26 |
| .42 |
| .55 |
| .92 |
| .72 |
| .62 |
| .59 |
| .47 |
| .51 |
| .44 |
| .50 |
| .55 |
| .49 |
| .53 |
| Provence (τ0.1, 74%) |
| .78 |
| .62 |
| .22 |
| .35 |
| .47 |
| .91 |
| .47 |
| .51 |
| .51 |
| .62 |
| .42 |
| .47 |
| .44 |
| .49 |
| .46 |
| .40 |
| .49 |
| Sentinel (τ0.1, 77%) |
| .75 |
| .54 |
| .22 |
| .47 |
| .35 |
| .83 |
| .39 |
| .52 |
| .61 |
| .38 |
| .38 |
| .36 |
| .32 |
| .44 |
| .42 |
| .39 |
| .46 |
| RECOMP (τ0.6, 70%) |
| .69 |
| .45 |
| .17 |
| .18 |
| .32 |
| .82 |
| .55 |
| .67 |
| .40 |
| .59 |
| .34 |
| .31 |
| .35 |
| .35 |
| .34 |
| .24 |
| .37 |
| XProvence (τ0.3, 77%) |
| .09 |
| .29 |
| .06 |
| .37 |
| .19 |
| .89 |
| .27 |
| .57 |
| .23 |
| .51 |
| .38 |
| .39 |
| .36 |
| .46 |
| .41 |
| .35 |
| .51 |
| LLMLingua-2 (τ0.2, 77%) |
| .38 |
| .48 |
| .05 |
| .15 |
| .17 |
| .14 |
| .32 |
| .21 |
| .32 |
| .41 |
| .24 |
| .24 |
| .21 |
| .15 |
| .29 |
| .27 |
| .18 |
| LongLLMLingua (τ0.1, 64%) |
| .15 |
| .24 |
| .05 |
| .42 |
| .13 |
| .47 |
| .05 |
| .06 |
| .10 |
| .20 |
| .16 |
| .15 |
| .18 |
| .24 |
| .15 |
| .15 |
| .25 |
| Keyword Snippet (80%) |
| .07 |
| .13 |
| .05 |
| .27 |
| .12 |
| .92 |
| .31 |
| .41 |
| .24 |
| .17 |
| .13 |
| .13 |
| .20 |
| .24 |
| .14 |
| .15 |
| .26 |
Table 5: Integration Test per-dataset judge accuracy at matched
compression (≈75% target); each model is shown at its configuration
closest to 75%. Comp-H outperforms other baselines in 13 out of 17 datasets. See Appendix G.

#### 6.1 Unit Test

#### Overview.

Table 4 reports judge accuracy on each of the ten unit-test query types at matched compression.
At the ≈75% compression point, margins among the top three are narrow.
Comp-H is best or tied-best on five of the ten types and leads with 0.80, followed by Semantic Highlight (0.79) and OpenProvence (0.78). Sentinel (0.72) and RECOMP (0.53) rank below Provence and DSLR-Zerank (0.73), and all sentence-level methods stay far above LLMLingua-2, LongLLMLingua, and Keyword Snippet. Semantic Highlight matches or surpasses Comp-H at higher compression (Figure 8 in Appendix F).

#### Compressor failure modes.

Unit Test controls the context construction process, so failures directly reflect limitations in compression rather than retrieval errors. Table 4 shows that compression difficulty is highly dependent on the structure of the required evidence. The types that are hard for every method break the same assumption: that the answer resides in the single most query-similar sentence, which is the signal most compressors rely on. In contextualized queries, the answer sentence often contains only a pronoun, while the referenced entity appears in an earlier sentence with low query similarity. Similarity-based compressors therefore discard the antecedent and break the coreference chain. scattered queries spread the required evidence over several spans that are all needed, so a compressor tuned to keep the top span returns a partial answer. multi-hop Long queries embed the two gold HotpotQA paragraphs inside a single 128128K-token document of distractor paragraphs, so removing either one breaks the reasoning chain. cross-lingual queries require relevance matching across languages, which is noisier and causes correct evidence to be discarded more often as compression increases. These failures are structural rather than model specific, which is why these categories remain challenging for most methods. On top of this, RECOMP drops to 0.03 on cross-lingual, likely because its encoder is trained only on English NQ.

#### Same average, different budgets.

The average compression ratio hides how methods spread compression across query types. At the matched setting, every other sentence-level pruner removes over 99.6% of the multi-hop Long document (fewer than 500 of 128K tokens kept), while Sentinel removes 68–74% of every type and keeps about 38K tokens. Its top multi-hop Long score (0.80, above the unpruned 0.77) thus comes from keeping more context, not from more precise selection. We still match on the average ratio, since in practice one threshold is used for all inputs and the compressor decides how much to keep per document. Adapting this budget is part of what the benchmark measures.

#### Where compression is beneficial.

On information density, adversarial distractor, and numerical tables, the best methods stay at the uncompressed ceiling while discarding most of the context, so here compression is essentially free. On summarization, results look even better: the uncompressed setting reaches only 0.35 and almost every compression method passes it. These broad overview questions span multiple sub-topics and have no single answer-bearing span, and with the full context generators tend to elaborate on a few sub-topics rather than covering all of them. Compression removes redundant details, and the resulting answers cover the sub-topics more evenly. Two factors help: how much is removed — holding the model fixed, Comp-H improves from 0.45 at τ0.4 to 0.62 at τ0.9 — and the compression family, where Comp-S achieves the best performance (0.75). Soft compression summarizes the context into a dense paraphrase instead of selecting sentences, which is exactly what an overview question rewards. Detailed results and qualitative examples are in Appendix F.

| BrowseComp-Plus |
| OfficeQA |
| Method |
| Mode |
| Acc. |
| Recall |
| Comp.% |
| Search |
| ±5% 5\% |
| ±1% 1\% |
| ±0.1% 0.1\% |
| Exact |
| Recall |
| Comp.% |
| Search |
| Baseline 66
 6
 
 
 
 For BrowseComp-Plus, we follow Chen et al. (2025) and truncate retrieved documents to the first 512 tokens. See Appendix H.1.2 for analysis. |
| Retrieval-only |
| 40.8 |
| 46.0 |
| 0 |
| 9.6 |
| 38.3 |
| 31.3 |
| 27.2 |
| 22.2 |
| 39.7 |
| 0 |
| 5.0 |
| Rerank-only (BGE) |
| 45.9 |
| 50.7 |
| 0 |
| 9.5 |
| 45.0 |
| 39.1 |
| 34.9 |
| 29.4 |
| 48.5 |
| 0 |
| 3.9 |
| Comp-H |
| Compr-only |
| 47.2 |
| 50.2 |
| 98.3 |
| 12.5 |
| 30.5 |
| 23.2 |
| 20.7 |
| 16.3 |
| 40.2 |
| 83.8 |
| 7.7 |
| Rerank+Compr. |
| 64.1 |
| 65.6 |
| 98.8 |
| 10.5 |
| 41.9 |
| 32.9 |
| 26.8 |
| 22.8 |
| 59.8 |
| 84.6 |
| 6.7 |
| DSLR-Zerank |
| Compr-only |
| 31.9 |
| 42.3 |
| 94.6 |
| 12.4 |
| 31.4 |
| 24.1 |
| 19.2 |
| 14.3 |
| 39.8 |
| 49.5 |
| 6.0 |
| Rerank+Compr. |
| 44.6 |
| 53.7 |
| 95.8 |
| 10.7 |
| 41.6 |
| 35.5 |
| 27.4 |
| 22.9 |
| 46.7 |
| 37.8 |
| 5.0 |
| OpenProvence |
| Compr-only |
| 43.3 |
| 47.2 |
| 97.0 |
| 11.9 |
| 32.9 |
| 25.6 |
| 20.3 |
| 16.3 |
| 39.5 |
| 78.3 |
| 7.7 |
| Rerank+Compr. |
| 56.3 |
| 59.0 |
| 97.4 |
| 10.1 |
| 37.8 |
| 27.2 |
| 19.9 |
| 17.5 |
| 49.9 |
| 79.2 |
| 7.1 |
| Provence |
| Compr-only |
| 38.6 |
| 46.2 |
| 96.3 |
| 11.9 |
| 27.2 |
| 20.7 |
| 16.7 |
| 15.0 |
| 39.7 |
| 80.1 |
| 8.0 |
| Rerank+Compr. |
| 52.5 |
| 58.1 |
| 95.7 |
| 11.6 |
| 29.3 |
| 23.6 |
| 19.1 |
| 16.3 |
| 43.7 |
| 81.1 |
| 8.0 |
| XProvence |
| Compr-only |
| 26.9 |
| 42.1 |
| 88.2 |
| 12.6 |
| 14.2 |
| 10.6 |
| 8.9 |
| 7.7 |
| 41.5 |
| 94.3 |
| 12.2 |
| Rerank+Compr. |
| 23.1 |
| 37.3 |
| 92.0 |
| 12.6 |
| 16.3 |
| 10.2 |
| 7.8 |
| 6.9 |
| 51.0 |
| 93.5 |
| 12.0 |
| Semantic HL |
| Compr-only |
| 41.9 |
| 46.9 |
| 96.4 |
| 12.7 |
| 37.0 |
| 30.1 |
| 25.2 |
| 19.5 |
| 38.8 |
| 44.4 |
| 5.8 |
| Rerank+Compr. |
| 48.9 |
| 53.1 |
| 97.0 |
| 11.3 |
| 39.8 |
| 31.3 |
| 26.0 |
| 20.7 |
| 46.6 |
| 43.1 |
| 4.8 |
| LLMLingua-2 |
| Compr-only |
| 28.9 |
| 35.1 |
| 46.2 |
| 6.4 |
| 25.6 |
| 18.3 |
| 16.7 |
| 13.8 |
| 38.8 |
| 36.8 |
| 6.0 |
| Rerank+Compr. |
| 23.1 |
| 32.5 |
| 46.0 |
| 4.7 |
| 28.6 |
| 20.4 |
| 15.9 |
| 12.2 |
| 46.9 |
| 36.6 |
| 5.2 |
| LongLLMLingua |
| Compr-only |
| 16.5 |
| 33.0 |
| 48.6 |
| 6.9 |
| 4.1 |
| 1.2 |
| 1.2 |
| 0.8 |
| 37.6 |
| 42.5 |
| 7.8 |
| Rerank+Compr. |
| 28.3 |
| 43.1 |
| 45.7 |
| 7.9 |
| 5.7 |
| 3.3 |
| 2.0 |
| 1.2 |
| 41.9 |
| 42.5 |
| 7.9 |
Table 6: System Test results with the gpt-oss-120B agent. Recall is the fraction of gold documents that the agent retrieves over the whole interaction. The bar in Comp.% is the percentage of retrieved tokens that the compressor removes. Search is the average number of search tool calls per query.

#### 6.2 Integration Test

#### Overview.

Figure 2 shows the average judge score and evidence recall against compression ratio, aggregated over 17 datasets.
Multiple models start from similar no-compression baselines but drop differently as compression increases. Token-level compressors and keyword snippets drop fastest, reaching around 0.2 accuracy at about 75% compression.
Comp-H defines the Pareto frontier in the accuracy–compression space. At about 75% compression, it keeps a judge score of 0.63, close to its no-compression baseline (0.68).

Comp-H  
 DSLR  
 OpenProv.  
 Prov.  
 XProv.  
 SemHL  
 LLMLingua-2  
 LongLLMLingua  
 Baseline (retrieval)  
 Baseline (+rerank)

Figure 3: System Test (Left: BrowseComp-Plus, Right: OfficeQA): answer accuracy vs. compression ratio using the 120B agent. Each method is shown at both operating points
(⋆ Rerank+Compress, ∙ Compress-only); ∘ and □ are the
no-compression baselines (retrieval-only and rerank-only with BGE). On OfficeQA the marker is the exact
numeric accuracy and the whisker above it reaches the accuracy within a ±5% 5\% tolerance;
the two dashed lines there are drawn at the ±5% 5\% level of each baseline. Top-right is
best: our model is alone in that corner on BrowseComp-Plus. On OfficeQA, no compressor
recovers the rerank-only baseline, but Comp-H comes the closest to it and matches
DSLR-Zerank while compressing about twice as much.

#### Compression depends on answer structure.

When answers require exact spans or structured values, fine-grained token-level compression can remove critical information. As in Table 5, on FinQA, every method performs below its typical level, but token-level compressors collapse (LLMLingua-2 and LongLLMLingua 0.05) compared with Comp-H (0.41). Token-level deletion removes decimal points and table delimiters, causing values to detach from row and column headers. Soft compression also fails here: replacing passages with a fixed number of memory embeddings forces the generator to regenerate rather than copy. Numeric values and proper names are easily lost under this constraint, so it struggles on numeric and entity-centric tasks (e.g., Academic Papers and FinQA).

In contrast, soft compression is preferable when answers require semantic judgment or aggregation rather than verbatim extraction. On ViDoRe Computer Science boolean queries, Comp-S (0.94) and OSCAR (0.80) match or exceed the gold-document oracle (0.82) despite 94% compression (Appendix G.1.3). Since Comp-S and OSCAR only run at a fixed rate (≈93.6%), we also compare all methods at a matched ratio (Table 19, Appendix G). Boolean questions often depend on the overall meaning of passages rather than a single answer-bearing sentence, causing sentence-level pruning to discard useful context. This pattern mirrors the Unit Test, where soft compression is strong for summarization or contextualized queries requiring coreference resolution. The advantage of each strategy is thus not determined by task difficulty alone, but by how evidence is distributed and answers are structured. See Appendix G.2 for examples.

#### Ranking and compression can disagree.

The Integration Test reveals that producing ranking scores and the
pruning mask from the same model does not guarantee alignment between the two. Our alignment diagnostics make this clear:
XProvence (τ0.3) removes all content from its rank-1 document for 33% of queries,
achieving only 0.16 judge accuracy on these cases compared with 0.47 when the
top-ranked document retains some content (Appendix G.1.2).
This pattern holds across methods: documents preserved by ranking can still be lost during compression, degrading answer quality.

#### Evidence recall as a proxy for final quality.

For sentence-level hard compression methods, evidence recall correlates strongly with judge accuracy across configurations (Pearson r=0.980r{=}0.980,
n=98n{=}98; partial r=0.967r{=}0.967 controlling for compression ratio). The association also holds per query (pooled r=0.55r{=}0.55, positive in all 17 datasets) and transfers to held-out datasets and compressors (Appendix D.2), indicating that performance depends on which evidence spans are retained,
not simply how much text is removed.
Evidence recall can therefore compare sentence-level compressors without running generation, but it is not a per-query substitute for end-task accuracy.

#### 6.3 System Test

#### BrowseComp-Plus.

The results exhibit a two-stage pattern. Compression alone improves over the retrieval-only baseline for three evaluated systems including Comp-H, even though both operate on the same per-search top-5 budget (Table 6). This suggests that removing redundant context can help the agent exploit retrieved evidence more effectively rather than just reducing the input length. Interestingly, compression also increases interaction-level retrieval recall across many evaluated systems, suggesting that a more focused context helps the agent exploit search more effectively. Adding reranking further improves performance for most systems by improving both evidence quality and final answer accuracy. The pattern is not universal, however. For XProvence and LLMLingua-2, reranking lowers interaction-level recall. A likely reason
is that a narrow reranker and an aggressive compressor remove too much together,
leaving the agent with insufficient context to form a good next query. Such interactions are difficult to observe in static retrieval benchmarks because they depend on how the agent adapts its search behavior over the course of retrieval.

#### OfficeQA.

OfficeQA shows a different trend. Compression alone performs worse than the retrieval-only baseline for every evaluated system, and reranking recovers only part of the loss. Reranking raises interaction-level recall for all compressors, by nearly 20 points in the best case, but only two systems exceed the retrieval-only baseline in exact match, and none reaches the rerank-only baseline. On numeric documents, therefore, compression degrades answer quality, and higher recall does not translate into higher answer accuracy. The main challenge is preserving small but critical numerical evidence, since removing a single token, row, or table cell can eliminate the exact value required for answering. Compressors that operate at the token level are the most vulnerable in this setting, which is consistent with the failures observed in our Unit and Integration Tests.

What compression still buys is cost: Comp-H matches the retrieval-only baseline (22.8 vs. 22.2 exact) while removing 84.6% of the retrieved tokens, whereas DSLR-Zerank reaches a similar score only by keeping most of the context (37.8% removed).
As shown in Appendix H.2.4, this also holds when accounting for all tokens in agentic trajectories.
We additionally benchmark end-to-end latency for all methods in Appendix J.

### 7 Conclusion

We introduced UniCoRn, a benchmark for joint evaluation of context compression and reranking across three levels, from controlled document-level tests to live search agents. Our analysis shows that compression is not simply a matter of reducing context length: the key is whether answer-critical evidence survives and whether compression decisions align with ranking. Sentence-level compressors often preserve critical evidence under high compression, while token-level methods struggle with structured evidence such as tables and exact values, and soft compression is more effective when answers require semantic aggregation rather than extraction. By training matched hard and soft compression models with the same base model and data, we enable a controlled comparison between compression regimes. We release UniCoRn to establish the base for a more comprehensive evaluation of compression methods on diverse and real-world data.
The failure cases revealed by UniCoRn simultaneously guide the way for future optimizations of compression methods in the context of RAG.

### Limitations

Our benchmark mainly relies on existing datasets, which inevitably contain a small number of queries that are not fully answerable from the available textual context alone (e.g., cases requiring non-textual evidence or lacking sufficient supporting information). Therefore, some residual noise remains. We retain these cases to preserve comparability with the original benchmarks, and because they do not systematically favor any particular compression method. Generators are instructed to abstain when the provided context is insufficient, and we additionally report gold-oracle results as a reference ceiling to contextualize the achievable performance. Removing queries flagged as unanswerable leaves the method rankings almost unchanged (overall Spearman’s ρ=0.993{=}0.993). Further analysis and human validation are provided in Appendix C.3.
Evidence recall matches gold spans against the compressed text, making it directly applicable to sentence-level pruning but not to soft compression.
We thus report evidence recall as a complementary diagnostic alongside end-task accuracy, which remains our primary metric.

Due to reliance on existing public data, our benchmark is also limited in the number of languages and domains covered. The majority of data is in English, with remaining data being in other high-resource languages.
Extending our benchmark to a wider range of languages and domains is a natural avenue for future work.

All reported results for trained models come from single runs due to required compute resources.
