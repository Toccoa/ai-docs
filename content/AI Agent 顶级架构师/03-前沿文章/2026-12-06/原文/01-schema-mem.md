# 原文存档｜Schema-Mem: Structured and Evolving Memory for Long-term Conversational Knowledge

> 来源：arXiv 2612.03541　｜　日期：2026-12-02
> 原文链接：https://arxiv.org/abs/2612.03541
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Long-term conversational agents require memory systems that continuously acquire and maintain user-specific knowledge from unstructured dialogue histories. Existing LLM memory solutions often rely on flat text storage or coarse summaries, which suffer from redundancy and weak factual grounding, making it difficult to reason over evolving information in long-term interactions. To address this issue, we propose Schema-Mem, a structured and evolving memory framework inspired by Schema Theory in cognitive psychology, which represents conversational knowledge as fact-level schema units. Schema-Mem incrementally builds a connected memory graph by extracting key facts from each dialogue turn, linking related historical units through hybrid lexical-semantic search, and refining memory via LLM-based verification to resolve conflicts and incorporate new details. For response generation, it performs multi-source retrieval to provide grounded evidence for reliable answers. Extensive experiments on LoCoMo and LongMemEval show the efficacy of Schema-Mem in maintaining long-term memory and producing reliable responses during extended interactions.

1University of Science and Technology of China, Hefei, China

2University of Electronic Science and Technology of China, Chengdu, China

3NetEase, Inc., Hangzhou, China

4IROOTECH TECHNOLOGY, Hangzhou, China

jiajunzhu@mail.ustc.edu.cn, kkzhang08@ustc.edu.cn, baomeikai@mail.ustc.edu.cn, yeliu.liuyeah@gmail.com, 2023120905014@std.uestc.edu.cn, zhurenyu@corp.netease.com, wurunze1@corp.netease.com

### 1 Introduction

Large Language Models (LLMs) have become a strong foundation for conversational agents (Matarazzo and Torlone 2025; Yi et al. 2025), but they still struggle with long dialogue histories due to limited context windows and lost-in-the-middle effects (Baek et al. 2025). As conversations grow longer, important information from earlier interactions becomes increasingly difficult to preserve and reuse, leading to degraded long-term reasoning and response consistency. Without explicit memory mechanisms, these limitations become even more pronounced (Jia et al. 2025).

To better support long-term interactions, recent research has augmented LLM-based conversational agents with explicit memory mechanisms. Early memory systems represent dialogue histories as discrete retrievable text chunks at different levels of granularity (e.g., utterance, turn, or session level) (Pan et al. 2025; Tan et al. 2025; Yue et al. 2026), but often fail to capture semantic and relational dependencies within context of the conversation. More recent approaches represent and organize long-term conversational memory using explicit structures, such as trees, graphs, or hierarchical abstractions, to better preserve relationships and support long-term reasoning (Wu et al. 2025; Zhang et al. 2026; Gutiérrez et al. 2025; Xu et al. 2025a; Hu et al. 2025).

Figure 1: Comparison of memory at different levels.

Despite these advances, existing memory representations still struggle to support reliable factual reasoning and long-term memory maintenance. Although recent methods introduce increasingly sophisticated memory structures, their underlying memory units are still typically constructed at the utterance level through coarse segmentation or summarization, leaving individual facts implicit rather than explicitly represented. As illustrated in Figure 1(a), this utterance-level design suffers from two key limitations: fact entanglement, where facts stored in the same memory unit semantically interfere with one another, making relevant facts harder to retrieve, and fact fragmentation, where related facts are scattered across different utterances without explicit connections. Consequently, useful evidence can be both diluted and disconnected during memory access. For example, utterances 1.2 and 2.1 contain clues that Evan repeatedly loses his keys, but these clues are entangled with unrelated supportive content, while across 1.2 and 2.1 the related clues remain fragmented and cannot be naturally combined into a coherent recurring fact. As a result, the memory system fails to surface this evidence effectively and instead relies on the misleading statement “dealing with health issues can be tough,” which leads to an incorrect answer. In contrast, Figure 1(b) shows that factual-level memory provides a finer-grained representation, making relevant facts easier to retrieve precisely and to further link and integrate effectively, thus better supporting accurate response generation.

To address these challenges, we propose Schema-Mem, a structured memory framework that stores and evolves conversational knowledge at the factual level.
Inspired by Schema Theory in cognitive psychology (Anderson and Pearson 1984), which posits that human knowledge is organized into structured schemas incrementally refined as new information arrives, Schema-Mem represents salient facts as schema units and links them to related historical units, forming a structured knowledge scaffold for cross-turn aggregation and continual refinement. Specifically, Schema-Mem first extracts key information from conversation histories into schema units that capture factual content and salient elements. It then identifies candidate-related units via a hybrid retrieval strategy combining lexical matching with semantic similarity, and uses an LLM to validate relational relevance and establish reliable links. Schema-Mem further consolidates new units with these candidates to enrich missing details and resolve potential conflicts, allowing memory to evolve with the conversation rather than naively accumulate. At inference time, Schema-Mem retrieves query-relevant schema units together with their linked context, grounding the LLM with both structured facts and supporting dialogue evidence to improve retrieval precision and response consistency.

In summary, the main contributions of our work can be summarized as follows:

• 
We identify two fundamental limitations of widely used utterance-level memory representations and introduce factual-level memory as a new perspective for long-term conversational memory.

• 
We propose Schema-Mem, a structured and evolving memory framework that represents conversational knowledge as interconnected factual schema units, enabling continual schema linking and updating to aggregate related facts and maintain memory consistency over time.

• 
We conduct extensive evaluations of Schema-Mem on LoCoMo and LongMemEval, demonstrating that it consistently outperforms strong baselines in long-context conversational settings.

### 2 Related Work

#### Memory Systems for LLM-based Agents.

LLMs face significant challenges with long-context information in extended dialogs (Liu et al. 2025; Li et al. 2024), due to context window limits and degraded comprehension near the upper bound (Baek et al. 2025). Recent work augments LLMs with external memory modules: MemGPT (Packer et al. 2023) introduces virtual context management that transfers information between LLMs and external storage; MemoryBank (Zhong et al. 2024) draws on human memory decay and reinforcement to update and selectively forget information; A-Mem (Xu et al. 2025b) adopts structured memory evolution with interconnected units to capture changes in long-term dialogues. However, these approaches typically treat memory as unstructured text (Zhang et al. 2024; Zeng et al. 2024), where coarse granularity hinders precise retrieval and updating of fine-grained facts (Zhang et al. 2024; Du et al. 2025), and new information is appended rather than integrated (Xu et al. 2025b; Zhang et al. 2024). In contrast, Schema-Mem structures memory at the proposition level, organizing facts into schema units and explicitly linking related units across dialogues, enabling precise retrieval, incremental integration, and coherent long-term representation.

#### Structured Knowledge Extraction and Applications.

Extracting structured knowledge from unstructured text is a fundamental NLP problem (Dagdelen et al. 2024; Wu et al. 2024b; Mo et al. 2025), traditionally studied through tasks such as named entity recognition, relation extraction, and event extraction (Li et al. 2022; Nguyen and Grishman 2015; Xiang and Wang 2019). Recent LLM-based approaches construct richer knowledge structures for retrieval and reasoning, including graph-based retrieval (Guo et al. 2024), structured reasoning chains (Bao et al. 2026), temporal knowledge graphs (Rasmussen et al. 2025b), and dynamically composable memory graphs (Ke et al. 2025). However, these methods mainly rely on static or one-shot construction with limited support for continuous memory evolution between conversations. In contrast, Schema-Mem treats factual-level schema units as persistent memory elements that are dynamically linked and consolidated over time, enabling evolving structured memory for long-term conversational question answering.

Figure 2: The framework of our Schema-Mem. It consists of four modules: (1) Schema Extraction, (2) Schema Linking, (3) Schema Update, and (4) Schema Retrieval and Response Generation.

### 3 Methodology

We propose Schema-Mem for implementing long-term conversational memory, aiming to generate consistent responses by storing and utilizing information spanning the conversation history. Given a historical conversation U={(u1,τ1),(u2,τ2),…,(ut,τt)}U=\{(u_{1},_{1}),(u_{2},_{2}),,(u_{t},_{t})\}, where utu_{t} is the content of the utterance and τt_{t} its associated timestamp at turn tt, the framework aims to retain the conversational history and generate responses to a query qq that are consistent with the context of UU. As shown in Figure 2, Schema-Mem comprises four main modules: (1) Schema Extraction, which extracts raw dialogue into predicate-argument structures and metadata; (2) Schema Linking, which establishes semantic connections between newly generated schema units and historical units through hybrid retrieval and LLM-based verification; (3) Schema Update, which dynamically integrates new schema units with historical context to ensure memory consistency and evolution; and (4) Schema Retrieval and Response Generation, which synthesizes evidence to generate accurate responses.

#### 3.1 Schema Extraction

Schema Extraction aims to identify key facts from raw conversations and transform them into a structured memory representation that is suitable for storage, retrieval, and evolving. Specifically, Schema-Mem first leverages an LLM to analyze each utterance and extract key semantic information. To preserve contextual coherence across turns, the summary from the previous turn of the utterance st−1s_{t-1} is concatenated with the current content of the utterance utu_{t} and the timestamp τt_{t} and fed into the LLM:

| (st,Kt,Tt)=LLM⁡(st−1,ut,τt),(s_{t},K_{t},T_{t})=LLM(s_{t-1},u_{t},_{t}), |
| (1) |
where sts_{t}, KtK_{t}, and TtT_{t} denote the summary, keywords, and categorical tags of the current turn, respectively. Tags provide higher-level semantic categories that support coarse topical organization and memory filtering. utu_{t}, τt_{t}, sts_{t}, KtK_{t} and TtT_{t} together compose the utterance information, which is defined as dt=⟨ut,τt,st,Kt,Tt⟩d_{t}= u_{t},_{t},s_{t},K_{t},T_{t}. dtd_{t} is stored in the utterance repository 𝒟D for response generation. After obtaining the utterance-level information, Schema-Mem further extracts factual information from the conversation. We refer to such factual information as propositions, which are represented as pit=⟨cit,vit⟩p_{i}^{t}= c_{i}^{t},v_{i}^{t}, where citc_{i}^{t} denotes the content of the proposition, and vitv_{i}^{t} denotes the set of proposition keywords, which explicitly includes the predicate and arguments of the proposition. Concretely, for the current turn, we prompt the LLM to extract factual knowledge and output it in the form of a proposition set:

| 𝒫t=LLM(ut,τt,ut−3:t−1,τt−3:t−1,Kt),P_{t}=LLM(u_{t},_{t},u_{t-3:t-1},_{t-3:t-1},K_{t}), |
| (2) |
where 𝒫t={p1t,p2t,…,pnt}P_{t}=\{p_{1}^{t},p_{2}^{t},,p_{n}^{t}\} is the set of propositions extracted from the current utterance. To ensure completeness of the factual extraction, we additionally provide the preceding three turns ut−3:t−1u_{t-3:t-1} as a contextual input to the LLM.

Finally, the proposition content, proposition keywords, timestamp and the tags of the associated utterance are combined to form a schema unit. The ii-th schema unit extracted from utu_{t} is defined as:

| mit=⟨cit,vit,τt,Tt⟩.m_{i}^{t}= c_{i}^{t},v_{i}^{t},_{t},T_{t}. |
| (3) |
Schema units serve as the minimal structured storage elements in Schema-Mem. After processing the schema units {mit}i=1n\{m_{i}^{t}\}_{i=1}^{n} with Schema Linking and Schema Update, they can be stored in the schema repository ℳM.

#### 3.2 Schema Linking

Schema Linking establishes explicit connections between newly generated schema units and historical schema units, organizing related facts across dialogue turns into a traceable memory structure. To robustly identify cross-turn relevance under paraphrasing and lexical variation, Schema-Mem adopts a hybrid retrieval strategy that combines lexical matching and semantic similarity, followed by an LLM-based refinement step.

Specifically, for the ii-th schema unit mitm_{i}^{t} in the current utterance utu_{t}, we retrieve the Top-kk most relevant historical schema units from the memory repository. We define a fused relevance score by linearly combining BM25 and embedding-based semantic similarity:

| Score⁡(mit,mj)Score(m_{i}^{t},m_{j}) |
| =α⋅Sim⁡(mit,mj)=(m_{i}^{t},m_{j}) |
| (4) |
| +(1−α)⋅BM25(mit,mj),+(1-)BM25(m_{i}^{t},m_{j}), |
where BM25⁡(⋅)BM25() measures lexical overlap, Sim⁡(⋅)Sim() denotes semantic similarity (e.g., cosine similarity), and α∈[0,1][0,1] is a weighting factor. Based on this score, we obtain the Top-kk related schema units:

| Rit=TopKmj∈ℳ<t​Score​(mit,mj),R_{i}^{t}=TopK_{m_{j}M_{<t} }\ Score(m_{i}^{t},m_{j}), |
| (5) |
where Rit={mi​1,mi​2,…,mi​k}R_{i}^{t}=\{m_{i1},m_{i2},,m_{ik}\}, and ℳ<tM_{<t} denotes the set of all schema units in the schema repository accumulated from dialogue turns before tt.

To improve efficiency, instead of invoking the LLM independently for each schema unit, we batch all schema units extracted at the current turn together with their retrieved candidates and perform joint filtering in a single call. Let {mit}i=1n\{m_{i}^{t}\}_{i=1}^{n} denote the collection of schema units generated in turn tt, and {Rit}i=1n\{R_{i}^{t}\}_{i=1}^{n} denote their Top-kk related schema units. The LLM outputs the final linked set for each schema unit:

| {Lit}i=1n=LLM⁡({mit}i=1n,{Rit}i=1n),\{L_{i}^{t}\}_{i=1}^{n}=LLM(\{m_{i}^{t}\}_{i=1}^{n},\{R_{i}^{t}\}_{i=1}^{n}), |
| (6) |
where Lit⊆RitL_{i}^{t}eq R_{i}^{t}. The resulting links between mitm_{i}^{t} and elements in LitL_{i}^{t} are used to support subsequent memory retrieval and response generation.

#### 3.3 Schema Update

Schema Update aims to fuse and refine the schema units generated at the current turn by integrating relevant information from historical memory. Because conversational facts may evolve across turns, directly appending new units can accumulate redundant or conflicting fragments. Schema-Mem therefore consolidates each current schema unit with its Top-kk retrieved historical candidates, updating factual content and keywords to form a more coherent memory representation.

To improve efficiency, Schema-Mem performs schema updating in a batched manner. Let {mit}i=1n\{m_{i}^{t}\}_{i=1}^{n} denote the set of schema units extracted in the current utterance utu_{t}. For each mitm_{i}^{t}, we retrieve a Top-kk set of relevant historical candidate schema units, denoted as RitR_{i}^{t}. We then jointly input {mit}i=1n\{m_{i}^{t}\}_{i=1}^{n} and their candidate sets {Rit}i=1n\{R_{i}^{t}\}_{i=1}^{n} into the LLM to refine their content and keywords:

| ℰt=LLM⁡({mit}i=1n,{Rit}i=1n),E_{t}=LLM(\{m_{i}^{t}\}_{i=1}^{n},\ \{R_{i}^{t}\}_{i=1}^{n}), |
| (7) |
where ℰtE_{t} denotes the set of all schema units updated at turn tt, including both current schema units and historical candidate units refined during consolidation. This batched update strategy improves efficiency and promotes memory consistency, and the updated units are stored for subsequent retrieval and response generation.

#### 3.4 Schema Retrieval and Response Generation

Given the user’s query, Schema-Mem retrieves the most relevant evidence from the structured memory repository. Specifically, given a query qq, we first decompose the query into a set of keywords KqK_{q} using LLMs, explicitly capturing the entities, relations, and constraints of the query:

| Kq=LLM⁡(q).K_{q}=LLM(q). |
| (8) |
Subsequently, Schema-Mem employs a hybrid retrieval strategy within the schema unit memory repository, combining BM25 and semantic similarity to retrieve the Top-kk schema units most relevant to the query, denoted as:

| Rqs R_{q}^{s} |
| =TopKmj∈ℳ​(α⋅Sim⁡(q,mj)CLOSE=TopK_{m_{j}M}((q,m_{j}) |
| (9) |
| +(1−α)⋅BM25(Kq,mj)),+(1-)BM25(K_{q},m_{j})), |
where mjm_{j} represents a schema unit in the schema repository ℳM. At the same time, the linked schema units of RqsR_{q}^{s}, denoted as LqsL_{q}^{s}, are also extracted from ℳM. To compensate for any potential missing contextual details in the structured representation, Schema-Mem also performs semantic retrieval directly from the original dialogue history, retrieving the Top-kk most semantically similar utterance segments to the query, denoted as:

| Rqd=TopKd∈𝒟​(Sim⁡(q,d)),R_{q}^{d}=TopK_{dD}(Sim(q,d)), |
| (10) |
where dd denotes an utterance entry in the utterance repository 𝒟D. Finally, Schema-Mem combines the retrieved schema units, their linked units, and the retrieved utterance segments as evidence, and feeds them to the LLM together with the query qq to generate the final response.

### 4 Experiments

#### 4.1 Experiment Setup

#### Datasets and Evaluation Metrics.

We evaluate Schema-Mem on two long-term conversational memory benchmarks: LoCoMo (Maharana et al. 2024) and LongMemEval (Wu et al. 2024a). LoCoMo features very long multi-session dialogues with diverse reasoning tasks spanning single-hop, multi-hop, temporal, and open-domain questions, while LongMemEval emphasizes dynamic memory abilities such as information extraction, multi-session reasoning, and knowledge updates over scalable chat histories. Together, they evaluate long-range dependency modeling and dynamic fact tracking. More details about the datasets are provided in the supplementary material.

Following established protocols, we report F1 and BLEU-1 (BLEU) on both benchmarks, where F1 measures factual consistency and BLEU evaluates surface-level linguistic similarity between generated responses and ground truth. For LoCoMo, we also report Avg. Rank, which denotes the average rank of each model in the four types of questions, where a lower value indicates a better overall performance. Following previous work (Fang et al. 2025), for LongMemEval we additionally adopt an LLM-based accuracy metric, using GPT-4o to evaluate prediction correctness with the prompt from (Fang et al. 2025).

Table 1: Main results on the LoCoMo benchmark across multi-hop, temporal, open-domain, and single-hop. Best and second-best results are highlighted in bold and underlined, respectively.

| Model |
| Method |
| Category |
| Avg. Rank |
| Multi Hop |
| Temporal |
| Open Domain |
| Single Hop |
| F1 |
| BLEU |
| F1 |
| BLEU |
| F1 |
| BLEU |
| F1 |
| BLEU |
| F1 |
| BLEU |
| GPT-4o-mini |
| LoCoMo |
| 25.02 |
| 19.75 |
| 18.41 |
| 14.77 |
| 12.04 |
| 11.16 |
| 40.36 |
| 29.05 |
| 3.75 |
| 3.50 |
| ReadAgent |
| 9.15 |
| 6.48 |
| 12.60 |
| 8.87 |
| 5.31 |
| 5.12 |
| 9.67 |
| 7.66 |
| 6.25 |
| 6.25 |
| MemoryBank |
| 5.00 |
| 4.77 |
| 9.68 |
| 6.99 |
| 5.56 |
| 5.94 |
| 6.61 |
| 5.16 |
| 6.75 |
| 6.50 |
| MemGPT |
| 26.65 |
| 17.72 |
| 25.52 |
| 19.44 |
| 9.15 |
| 7.44 |
| 41.04 |
| 34.34 |
| 3.25 |
| 3.50 |
| Zep |
| 17.83 |
| 13.24 |
| 12.86 |
| 9.19 |
| 6.75 |
| 5.61 |
| 18.71 |
| 12.08 |
| 5.00 |
| 5.25 |
| A-Mem |
| 27.02 |
| 20.09 |
| 45.85 |
| 36.67 |
| 12.14 |
| 12.00 |
| 44.65 |
| 37.06 |
| 2.00 |
| 2.00 |
| Ours |
| 30.78 |
| 23.51 |
| 51.04 |
| 41.94 |
| 15.09 |
| 13.04 |
| 49.49 |
| 42.00 |
| 1.00 |
| 1.00 |
| Qwen2.5-3B |
| LoCoMo |
| 4.61 |
| 4.29 |
| 3.11 |
| 2.71 |
| 4.55 |
| 5.97 |
| 7.03 |
| 5.69 |
| 5.25 |
| 5.25 |
| ReadAgent |
| 2.47 |
| 1.78 |
| 3.01 |
| 3.01 |
| 5.57 |
| 5.22 |
| 3.25 |
| 2.51 |
| 6.25 |
| 6.25 |
| MemoryBank |
| 3.60 |
| 3.39 |
| 1.72 |
| 1.97 |
| 6.63 |
| 6.58 |
| 4.11 |
| 3.52 |
| 6.00 |
| 6.00 |
| MemGPT |
| 5.07 |
| 4.31 |
| 2.94 |
| 2.95 |
| 7.04 |
| 7.10 |
| 7.26 |
| 5.52 |
| 4.50 |
| 4.25 |
| Zep |
| 12.68 |
| 9.44 |
| 12.74 |
| 8.11 |
| 10.22 |
| 6.73 |
| 19.43 |
| 11.38 |
| 2.25 |
| 3.00 |
| A-Mem |
| 12.57 |
| 9.01 |
| 27.59 |
| 25.07 |
| 7.12 |
| 7.28 |
| 17.23 |
| 13.12 |
| 2.50 |
| 2.00 |
| Ours |
| 16.17 |
| 10.33 |
| 23.76 |
| 21.44 |
| 11.85 |
| 10.03 |
| 25.91 |
| 20.15 |
| 1.25 |
| 1.25 |
Table 2: Main results on LongMemEval with different backbone models. Bold numbers indicate the best result within each backbone.

| Model |
| Methods |
| F1 |
| BLEU |
| Acc. |
| GPT-4o-mini |
| LoCoMo |
| 16.44 |
| 12.41 |
| 0.16 |
| MemoryBank |
| 14.69 |
| 8.98 |
| 0.51 |
| Zep |
| 19.69 |
| 4.25 |
| 0.60 |
| A-Mem |
| 14.84 |
| 9.52 |
| 0.58 |
| Ours |
| 20.94 |
| 13.17 |
| 0.66 |
| Qwen2.5-3B |
| LoCoMo |
| 11.50 |
| 8.25 |
| 0.14 |
| MemoryBank |
| 4.27 |
| 2.41 |
| 0.13 |
| Zep |
| 3.33 |
| 1.58 |
| 0.11 |
| A-Mem |
| 7.56 |
| 4.58 |
| 0.14 |
| Ours |
| 13.96 |
| 10.16 |
| 0.16 |

#### Implementation Details.

To evaluate the versatility and robustness of Schema-Mem across varying model scales and access paradigms, we adopt two different backbone LLMs. We select GPT-4o-mini (OpenAI 2024) as the representative for state-of-the-art proprietary models. For open-source experiments, we use Qwen2.5-3B (Yang et al. 2024) with local deployment via SGLang for efficient inference. In both the Schema Linking and Schema Update stages, the retrieval size parameter kk is set to 5. During the response generation stage, the retrieval size parameter kk is set to 15 for GPT-4o-mini and 10 for Qwen2.5-3B, respectively. The weighting factor α is set to 0.7. For text embedding, we use the all-MiniLM-L6-v2 model. All experiments are conducted on a Linux server with two NVIDIA 4090 GPUs.

#### Baselines.

To evaluate the effectiveness of our Schema-Mem, we compare it with a diverse set of state-of-the-art baselines: LoCoMo (Maharana et al. 2024), ReadAgent (Lee et al. 2024), MemoryBank (Zhong et al. 2024), MemGPT (Packer et al. 2023), Zep (Rasmussen et al. 2025a) and A-Mem (Xu et al. 2025b). The detailed introduction of baselines can be found in the supplementary material.

Table 3: Ablation study on LoCoMo and LongMemEval.

| Method |
| LoCoMo (F1) |
| LongMemEval |
| Multi Hop |
| Temporal |
| Open Domain |
| Single Hop |
| Total |
| F1 |
| Acc. |
| Schema-Mem |
| 30.78 |
| 51.04 |
| 15.09 |
| 49.49 |
| 44.24 |
| 20.94 |
| 0.66 |
| w/o schema |
| 26.55 |
| 48.57 |
| 12.09 |
| 46.10 |
| 40.91 |
| 16.48 |
| 0.40 |
| w/o schema extraction |
| 28.03 |
| 50.42 |
| 13.92 |
| 47.65 |
| 42.53 |
| 17.39 |
| 0.48 |
| w/o schema linking |
| 29.27 |
| 49.48 |
| 13.70 |
| 49.91 |
| 43.78 |
| 20.19 |
| 0.61 |
| w/o linking and update |
| 30.36 |
| 50.89 |
| 12.24 |
| 48.21 |
| 43.26 |
| 20.07 |
| 0.54 |
| w/o link verification |
| 28.74 |
| 47.81 |
| 12.06 |
| 49.00 |
| 42.73 |
| 20.17 |
| 0.60 |
(a) Multi Hop

(b) Temporal

(c) Open Domain

(d) Single Hop

(e) Average

Figure 3: Impact of hybrid retrieval weight α across different task categories with GPT-4o-mini as the base model on LoCoMo benchmark. Bold labels mark the maximum value. α=0.70=0.70 is the default setting used in the main experiments.

(a) Faithfulness of schema extraction

(b) Propagation of extraction errors

Figure 4: Faithfulness and propagation analysis of schema extraction. (a) Faithfulness outcomes for 1,000 sampled propositions evaluated against their source dialogues. (b) Propagation outcomes for 136 unsupported schemas traced through retrieval and downstream QA.

#### 4.2 Experiment Results

The experimental results on LoCoMo and LongMemEval demonstrate the effectiveness and robustness of our approach across diverse reasoning tasks and evaluation settings. As shown in Table 1, Schema-Mem consistently achieves the best results across all task categories under the GPT-4o-mini backbone, demonstrating its effectiveness in leveraging structured and evolving memory for long-context conversational reasoning. Under the smaller Qwen2.5-3B backbone, Schema-Mem still achieves the best average rank and performs strongly on multi-hop, open-domain, and single-hop questions. Compared with strong memory-based baselines such as A-Mem and Zep, our method demonstrates more consistent overall performance across task categories, including scenarios that require long-range dependency modeling and multi-step reasoning. Moreover, simultaneous improvements in F1 and BLEU indicate that the performance gains reflect improved generation quality rather than metric-specific optimization. On LongMemEval, Table 2 shows that our approach outperforms all baselines across F1, BLEU, and accuracy metrics under different backbone models, demonstrating its effectiveness in retaining and utilizing long-term contextual information.

#### 4.3 Ablation Study

Table 3 presents the ablation results on LoCoMo and LongMemEval to evaluate the effectiveness of schema units as well as the linking and updating mechanisms for long-term memory modeling.

#### Impact of schema units.

Removing schema extraction together with linking and updating (w/o schema) causes the largest performance drop, showing that schema units are essential for organizing long-term memories. In the w/o schema extraction setting, schema units are replaced with utterance summaries and keywords while retaining linking and update operations. Although this setting partially recovers performance compared with w/o schema, it still performs worse than the full model, indicating that schema units provide a more accurate and stable representation for memory construction and retrieval.

#### Effectiveness of linking and update.

Removing schema linking (w/o schema linking) or disabling both linking and update (w/o linking & update) reduces the overall performance on LoCoMo and LongMemEval, indicating that schema association and memory maintenance are beneficial at the aggregate level. Moreover, removing the LLM-based link verification process (w/o link verification), where new schema units are directly linked to retrieved candidates without semantic verification, leads to even larger performance degradation than removing schema linking, highlighting the necessity of LLM-guided semantic linking for constructing reliable memory structures.

#### 4.4 Hybrid Retrieval Analysis

We analyze the sensitivity of Schema-Mem to the hybrid retrieval weight α on LoCoMo using GPT-4o-mini, where α balances BM25-based lexical matching and embedding-based semantic similarity. As shown in Figure 3, increasing α from 0 to 0.70 improves the overall F1 from 41.06 to 44.24 and also gives the highest average BLEU, indicating that semantic retrieval helps complement lexical matching. However, moving further toward embedding-only retrieval does not consistently improve performance, suggesting that exact lexical cues remain useful for identifying entities and cross-turn evidence. The best value varies slightly across task types, with Multi-hop and Temporal questions peaking around α=0.70=0.70, while Open-domain and Single-hop questions show a less uniform trend. Overall, a moderately semantic-oriented hybrid weight (e.g., α=0.70=0.70) provides the most robust balance across settings.

Figure 5: Case study of Schema-Mem.

#### 4.5 Faithfulness and Error Propagation Analysis

To assess the reliability of schema extraction and the downstream impact of its errors, we sampled 1,000 propositions directly from the extraction log and evaluated each against its source dialogue. As shown in Figure 4(a), 86.4% of the extracted propositions are supported by the source dialogue. Among the remaining cases, 9.1% are mild over-generalizations or unsupported details that preserve the main topic, 1.9% involve speaker or context mixing from nearby dialogue, and 2.6% contain clearly unsupported factual content. We further traced the 136 unsupported schemas through retrieval and QA. Figure 4(b) shows that 74.3% were never retrieved and 25.0% were retrieved without an identifiable downstream effect; only one schema (0.7%) formed an identified harmful retrieval-to-answer chain. This trace-based audit suggests limited observed harmful propagation of extraction errors in the evaluated setting, while not constituting a causal guarantee.

#### 4.6 Efficiency Analysis

To evaluate Schema-Mem’s efficiency, we compare its computational cost with A-Mem on LoCoMo using GPT-4o-mini in both the Memorizing and Response phases. As shown in Table 4, Schema-Mem incurs higher memorization cost than A-Mem, requiring more tokens (3061.30 vs. 1953.99), LLM calls (2.71 vs. 2.00), and runtime (22.48 s vs. 11.25 s) per utterance, mainly due to schema extraction, linking, and updating. This overhead can be moved away from the user-facing path through asynchronous or incremental memory construction. In the Response Phase, Schema-Mem substantially reduces inference cost, consuming fewer tokens (4584.85 vs. 10341.29) and less runtime (2.75 s vs. 3.18 s) per query. This suggests that structured schema units and explicit memory links help retrieve more compact and relevant evidence, reducing redundant context during response generation.

Table 4: Comparison of token usage, LLM calls, and runtime in memorizing and response phases.

| Evaluation |
| Memorizing |
| Response |
| A-Mem |
| Ours |
| A-Mem |
| Ours |
| Token |
| 1953.99 |
| 3061.30 |
| 10341.29 |
| 4584.85 |
| LLM Calls |
| 2.00 |
| 2.71 |
| 2.00 |
| 2.00 |
| Time (s) |
| 11.25 |
| 22.48 |
| 3.18 |
| 2.75 |

#### 4.7 Case Study

As shown in Figure 5, we present a representative example where Schema-Mem successfully retrieves the correct evidence from long-term conversation history and produces the correct answer, while A-Mem fails due to irrelevant memory retrieval. Specifically, the query asks: “Which activity did Sam resume in December 2023 after a long time?” Given this query, Schema-Mem retrieves factual-level factual memories that directly capture both the long-term inactivity and the recent resumption, such as “it has been a while since Sam had a memorable hiking experience” and “Sam went on a hiking trip with his friends”, which provide sufficient and consistent evidence for answering the question correctly (Hiking). In contrast, A-Mem retrieves utterance-level memory contexts centered on an unrelated topic (Evan’s marriage announcement and family reactions), which do not contain the queried activity and therefore mislead the model into producing an incorrect response (got married last week). The contrast shows that structured schema units are more robust to topic drift and better ground answers in relevant evidence, while utterance-level memory introduces off-topic contexts that hurt retrieval and accuracy.

### 5 Conclusion

In this paper, we propose Schema-Mem, a structured and evolving memory framework that overcomes the limitations of existing conversational memory systems in fact-level storage and memory evolution. To effectively capture factual knowledge from conversations, Schema-Mem analyzes each utterance and extracts propositions that represent key facts. These fact-centric representations are stored as schema units, enabling compact and structured long-term memory. Moreover, newly generated schema units are linked with previously stored units and further integrated through knowledge consolidation, allowing the memory to be continuously refined and evolved as the conversation progresses. Extensive experiments on two challenging benchmark datasets demonstrate that Schema-Mem consistently achieves state-of-the-art performance compared to strong baseline methods.
