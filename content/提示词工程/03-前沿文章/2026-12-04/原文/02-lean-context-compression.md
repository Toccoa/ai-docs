# 原文存档｜LEAN: Lightweight Evidence Extraction for Advanced Context Compression through Goal-aligned Training

> 来源：Korea University 等　｜　日期：2026-12-02
> 原文链接：https://arxiv.org/abs/2612.03679
> 说明：本文件为原文存档（arXiv HTML 清洗），自 Abstract 起、至 References 前截止，供与中文译文对照。

---

## Abstract

Effective context compression for Retrieval-Augmented Generation (RAG) requires a careful balance among three competing objectives: preserving evidence for accurate answer generation, achieving substantial context reduction, and minimizing latency introduced by the compression process. However, existing approaches struggle to harmonize these aspects, relying either on heuristic supervision or on large language models (LLMs), which fail to serve sufficient compression and incur considerable latency overhead. In this paper, we introduce LEAN, a lightweight, goal-aligned context compression framework that optimizes this triad of objectives through a tailored reward design and document-level inference. LEAN undergoes supervised warm-up to establish an evidence-aware policy and achieves a favorable balance through goal-aligned reinforcement learning, which employs answer quality and compression rate as a unified feedback signal. Empirical evaluations across various setups show that LEAN consistently achieves competitive RAG performance with high compression rates and extremely low compression latency compared to major baselines. Notably, these benefits become more evident as retrieval depth increases, as it discards a large portion of irrelevant content while maintaining essential cues. Furthermore, evidence-level analyses demonstrate LEAN’s capacity to discriminate between supporting evidence and misleading distractors in noise-intensive environments. Our code and model are available at https://github.com/dltmddbs100/LEAN.

2Soongsil University


## 1 Introduction

Retrieval-augmented generation (RAG) has emerged as a powerful paradigm for enhancing the capabilities of large language models (LLMs) by incorporating external knowledge (Lewis et al. 2020; Ram et al. 2023; Gao et al. 2023; Fan et al. 2024). By grounding generation in retrieved contexts, RAG mitigates the limitations that arise when models rely solely on their internal parameters. However, as the question becomes more complex, retrieving a larger set of documents to ensure the coverage of the relevant information introduces substantial inference overhead. Moreover, LLMs often struggle to effectively leverage long contexts; as the input context grows, key information in the middle may be overlooked (Shi et al. 2023; Liu et al. 2024).

To alleviate these limitations, context compression offers a promising solution by compressing retrieved documents into shorter contexts before passing them to the reader LLM (Li et al. 2023; Verma 2024; Wu et al. 2025; Guo et al. 2025). For context compression to be effective in RAG, it should preserve sufficient evidence supporting the answer while removing unnecessary information. These objectives are inherently intertwined: retaining more context increases the likelihood of covering relevant evidence, whereas aggressive compression reduces the computational cost of the reader but also increases the risk of discarding necessary cues. Furthermore, compression latency constitutes another important dimension. Since a large number of documents can be retrieved, the compressor should be able to process them at low latency. Therefore, an effective compressor must reconcile these three dimensions: distinguishing relevant evidence from noisy context, achieving a high compression rate, and operating efficiently (Do et al. 2026).

However, due to reliance on heuristic supervision, such as semantic relevance, token importance, or sentence-level evidence labels, existing approaches retain excessive content to avoid losing evidence, thereby failing to navigate the trade-off between accuracy and efficiency (Jiang et al. 2024; Hwang et al. 2025). Moreover, some compressors employ LLMs with billions of parameters or repeatedly process individual segments of the retrieved context (Chevalier et al. 2023; Yoon et al. 2024; Li et al. 2024). This can induce substantial inference latency and offset the computational savings obtained by compressing the reader input. These limitations become particularly pronounced in multi-hop question answering (QA), where evidence distributed across multiple documents must be jointly aggregated.

In this paper, we propose LEAN, a lightweight encoder-based compression framework using reinforcement learning. LEAN directly optimizes the quality–compression trade-off while achieving extremely low compression latency through a lightweight encoder architecture. To be specific, we formulate compression as a query-aware sentence-selection policy and warm up the compressor with evidence-level supervision to establish a reliable initial selection policy. Then, we optimize the compressor using a reward that combines the answer quality of the reader LLM with an explicit compression penalty. This objective enables the compressor to learn which information can be removed while maintaining sufficient evidence for accurate generation, rather than relying exclusively on proxy notions of relevance. In addition, LEAN simultaneously predicts decisions for multiple sentences in a single pass over each document, unlike most extractive approaches. This design reduces the number of encoding passes and further amplifies the latency benefits obtained from using a lightweight model.

Our experiments across five open-domain QA benchmarks and varying retrieval depths show that LEAN consistently delivers competitive RAG performance while achieving high compression rates at markedly lower latency. As the number of retrieved documents increases, LEAN removes a larger proportion of irrelevant context while maintaining accuracy, demonstrating its scalability to larger retrieval sets. Through an additional evidence-level analysis, we further demonstrate that LEAN selectively preserves vital information while filtering misleading distractors, rather than achieving a high compression rate through indiscriminate deletion. Our contributions are summarized as follows:

- •

We propose LEAN, a lightweight compressor that directly incorporates goal-aligned feedback signals into the learning objective

- •

We introduce an RL framework for encoder-based extraction that perturbs the encoder’s logits via temperature-scaled sampling to create a stochastic action space.

- •

Through systematic experiments across multiple benchmarks, reader scales, and retrieval depths, we demonstrate that LEAN achieves a sufficient compression rate while preserving valid evidence, yielding a favorable trade-off among core dimensions of effectiveness.

## 2 Related Work

Context compression has become a practical strategy for improving RAG pipelines by reducing the reader LLM’s input length and lowering inference cost (Li et al. 2023; Chevalier et al. 2023; Verma 2024; Wu et al. 2025; Guo et al. 2025). Early approaches include soft compression that encodes input contexts into dense representations, but their limited interpretability and reliance on reader-side architectural modifications hinder transfer across RAG pipelines (Mu et al. 2023; Chevalier et al. 2023; Cheng et al. 2024). Recent work, therefore, favors hard compression, which shortens retrieved contexts by either selectively retaining textual units or reconstructing them into a more compact form. These approaches are broadly divided into abstractive and extractive methods.

Abstractive methods employ generative models to summarize or restructure retrieved documents into a concise form (Xu et al. 2023; Wang et al. 2023; Yoon et al. 2024; Li et al. 2024; Cui et al. 2025). RECOMP-Abs (Xu et al. 2023) trains a T5 model to generate query-conditioned summaries. CompAct (Yoon et al. 2024) instead employs an instruction-tuned LLM to iteratively compress document segments using self-evaluation to determine whether to process additional information. However, abstractive approaches incur inevitable computational overhead and require multi-stage processing as they process all documents in single context window. Also, compressors may introduce parametric knowledge, weakening the reader’s grounding in the retrieved documents.

Instead, extractive methods avoid these risks by retaining important parts of the original documents, thereby preserving the provenance and factual content of the retrieved evidence (Li et al. 2023; Jiang et al. 2024; Pan et al. 2024; Hwang et al. 2025; Chirkova et al. 2025). They differ in whether they estimate importance using unsupervised signals, such as embedding similarity and perplexity, or supervised signals from relevance labels. LongLLMLingua (Jiang et al. 2024) performs token-level compression using question-aware perplexity and token-importance estimates. EXIT (Hwang et al. 2025) formulates compression as sentence-level decisions and trains a generative compressor using evidence supervision. Provence (Chirkova et al. 2025) fine-tunes a reranker to perform sentence-level pruning based on token importance. However, due to the absence of ground-truth compression labels, most methods rely on heuristic proxies and often fall short of achieving sufficient compression. In other words, optimizing these local signals does not necessarily produce a desirable balance between accuracy and compression rate.

In contrast, LEAN formulates extraction as a stochastic compression policy, which directly evaluates compression decisions through downstream answer quality and compressed output. We jointly account for correctness and retained context length, enabling the compressor to learn what can be safely removed among evidence candidates.

## 3 Methodology

### 3.1 Task Formulation

Given an input question $q$, a target output $y$, and a set of $k$ retrieved documents $D=\{d_{1},d_{2},\ldots,d_{k}\}$, our objective is to compress $D$ with respect to $q$ into a compressed context $c$ that preserves the necessary evidence while minimizing the length of $c$. Then $c$ is concatenated with $q$ and passed to a reader LLM, which generates the final answer for $q$. The process involves two key components: a compressor $\pi_{\theta}(q,D)=c$ and a reader LLM $\mathcal{R}(q,c)=\hat{y}$. Note that we focus exclusively on training the compressor.

### 3.2 Training Framework

Our framework follows a two-stage training procedure: (1) Warm-up Supervised Fine-Tuning to initialize an evidence-aware policy, and (2) Goal-aligned Reinforcement Learning to optimize answer quality and compression rate.

#### Warm-up Supervised Fine-Tuning

Directly applying reinforcement learning to the lightweight encoder can result in unstable optimization and degenerate selection policies due to the cold-start problem. To provide a reliable policy for the subsequent stage, we initialize LEAN with supervised fine-tuning, which encourages the compressor to identify relevant evidence in the retrieved contexts.

To be specific, we formulate context compression as sentence-level classification within each retrieved document. For each retrieved
document $d_{i}\in D$, we split it into a sequence of sentences
$d_{i}=\{s_{i1},s_{i2},\ldots,s_{in_{i}}\}$ and jointly encode the question and
all sentences as a single sequence: [CLS],  $q$,  [SEP],  $s_{i1}$,  [SEP], 
…,  $s_{in_{i}}$,  [SEP]. This jointly contextualizes every token with respect to the question while requiring only a single encoder pass per document.

To aggregate these token representations into sentence-level
representations, we employ a multi-head attention pooling module. Let $H$ denote the encoder hidden dimension and $M$ the number of pooling heads. Each token hidden state is split into $M$ contiguous slices, allowing each head to operate on an $H/M$-dimensional portion of the hidden state. For head $m$, $\mathbf{h}_{t}^{(m)}$ denotes the corresponding slice for token $t$, and $\mathbf{v}_{m}$ is a learned head-specific query vector. The head computes the token saliency score $e_{t}^{(m)}$ as

$e_{t}^{(m)}=\frac{\mathbf{v}_{m}^{\top}\mathbf{h}_{t}^{(m)}}{\sqrt{H/M}}$
(1)

By normalizing these scores over the tokens within each sentence $s_{ij}$ and using them to compute a weighted average of the corresponding token slices, the compressor determines the relative contribution of each token with respect to the query. This enables the compressor to emphasize token-level evidence and construct a fine-grained sentence representation rather than uniformly averaging all tokens.

Then, the resulting head outputs from all heads are concatenated and transformed by an output projection to obtain the representation $\mathbf{z}_{ij}$ of $s_{ij}$. This integration combines complementary token-level signals captured by different heads into a unified sentence representation. Finally, a linear classifier maps $\mathbf{z}_{ij}$ to the sentence keep probability:

$p_{ij}=\pi_{\theta}\left(\mathrm{keep}\mid q,d_{i},s_{ij}\right)=\sigma\!\left(\operatorname{Linear}(\mathbf{z}_{ij})\right)\in[0,1]$
(2)

where $\sigma$ denote the sigmoid function. The supervision signal is derived from a training dataset with sentence-level annotations. We assign $g_{ij}=1$ to supporting sentences and $g_{ij}=0$ otherwise, and optimize the weighted binary cross-entropy loss:

$\mathcal{L}_{\mathrm{SFT}}=-\mathbb{E}_{s_{ij}\in d_{i}}\left[w_{1}g_{ij}\log p_{ij}+w_{0}(1-g_{ij})\log(1-p_{ij})\right]$
(3)

where $w_{0}$ and $w_{1}$ are inverse-frequency weights determined by the sentence-label distribution in the training set. We apply this objective across the retrieved documents to train the compressor. Further details of warm-up stage are provided in Appendix A.

#### Goal-aligned Reinforcement Learning

While the warm-up stage establishes a reliable initial policy, the reinforcement learning stage aims to achieve more selective pruning by removing additional context without compromising evidence preservation. The selected sentences from all retrieved documents are concatenated and passed to the frozen reader LLM. Then, rewards computed from the compressor decisions and reader outputs provide goal-aligned feedback on answer quality and compression rate.

To this end, we employ REINFORCE Leave-One-Out (RLOO) algorithm (Ahmadian et al. 2024). RLOO is a critic-free policy optimization method that estimates the baseline from multiple sampled outputs for the same input, avoiding the need to train a separate value model.

For each input $x=(q,D,y)$, we sample $G$ selection masks $a^{(i)}\sim\pi_{\theta}(\cdot\mid x)$, obtain reader answers $\hat{y}^{(i)}$ from the resulting compressed contexts, and compute rewards $r^{(i)}$. The advantage estimate $A^{(i)}$ for the $i$-th rollout is then computed by subtracting the average reward of the remaining rollouts in the same group from $r^{(i)}$:

$A^{(i)}=r^{(i)}-\frac{1}{G-1}\sum_{i^{\prime}\neq i}r^{(i^{\prime})}.$
(4)

We optimize the compressor with the following objective:

$\mathcal{J}(\theta)=\mathbb{E}_{x,\{a^{(i)}\}_{i=1}^{G}}\left[\frac{1}{G}\sum_{i=1}^{G}\frac{A^{(i)}}{|S(D)|}\log\pi_{\theta}(a^{(i)}\mid x)\right]$
(5)

where $S(D)=\{s_{ij}\mid d_{i}\in D,\,1\leq j\leq n_{i}\}$ denotes all sentences in $D$.

#### Reward Function

The reward function is designed to reflect the goal of effective compression. The reward consists of an answer-quality term and a compression penalty.

- •

Exact Match (EM). We employ exact match as a binary correctness reward between $\hat{y}$ and $y$:

$r_{\text{EM}}=\mathbb{I}(\hat{y}=y)=\begin{cases}1&\text{if }\hat{y}=y,\\ 0&\text{otherwise}.\end{cases}$
(6)

- •

F1-score (F1). We also use token-level F1 to prevent the model from relying solely on the sparse binary EM signal:

$r_{\mathrm{F1}}=\frac{2\cdot\mathrm{Precision}(\hat{y},y)\cdot\mathrm{Recall}(\hat{y},y)}{\mathrm{Precision}(\hat{y},y)+\mathrm{Recall}(\hat{y},y)}\in[0,1],$
(7)

where $\mathrm{Precision}(\hat{y},y)$ and $\mathrm{Recall}(\hat{y},y)$ denote token-level precision and recall after normalization.

- •

Compression Penalty (CP). We introduce a compression penalty to favor more compact contexts by penalizing the proportion of sentences the compressor retains. Given a sentence-selection mask $a$ over the retrieved document set $D$, we define the compression penalty as:

$r_{\mathrm{CP}}=r_{\mathrm{F1}}^{2}\cdot\frac{\sum_{s_{ij}\in\mathcal{S}(D)}\mathbb{I}(a_{ij}=\mathrm{keep})}{|\mathcal{S}(D)|},$
(8)

Importantly, we weight the retained sentence ratio by $r_{\mathrm{F1}}^{2}$, making the penalty adaptive to answer quality. A fixed compression penalty can dominate the reward when answer quality is low, encouraging premature pruning of necessary evidence. Our adaptive design weakens compression pressure when evidence is insufficient and strengthens it as the reader approaches the gold answer.

The final reward for each rollout is defined as a linear combination of these terms:

$r=r_{\mathrm{EM}}+r_{\mathrm{F1}}-r_{\mathrm{CP}}$
(9)

## 4 Experimental Setup

### 4.1 Datasets

#### Warm-up Phase

We construct the supervised warm-up dataset from HotpotQA (Yang et al. 2018) training set, a multi-hop question answering benchmark containing 90,447 samples. Each sample consists of two gold documents that contain the supporting facts, along with eight distractor documents. Since supporting sentences are sparse compared to non-evidence sentences, we retain all positive documents and randomly downsample negative documents to match the number of positives.

Although HotpotQA is well-suited for training multi-hop evidence identification, its supporting fact annotations may not fully capture the evidence patterns required for simpler single-hop questions. To expose the compressor to such cases during warm-up, we further apply answer-span augmentation. Specifically, we relabel a subset of sentences as keep labels when they literally contain the ground-truth span in a gold document, and no annotated positive sentence already covers that answer span. This augmentation helps the compressor recognize sentences that directly contain answers, as well as annotated multi-hop supporting facts.

#### RL Phase

Unlike the warm-up stage, which relies on sentence-level gold annotations, the RL stage is performed on a realistic retrieved distribution and does not require gold sentence labels. We construct the RL training set from a mixture of HotpotQA and DPR (Karpukhin et al. 2020) training split of Natural Questions (Kwiatkowski et al. 2019). For each query, we retrieve the top-5 documents and train the compressor under our reward design. To prevent the reader LLM’s parametric knowledge from obscuring the effect of compression decisions, we exclude a subset that the reader can answer correctly without any retrieved documents. This retains queries whose answers depend on the retrieved documents and therefore provide meaningful learning signals for compression. After filtering, the RL training set contains 70,601 HotpotQA and 47,552 Natural Questions queries. Dataset statistics and details are provided in Appendix B.

### 4.2 Models

Our system consists of three main components: a retriever, a compressor, and a reader LLM. Following previous studies (Hwang et al. 2025; Xu et al. 2023), we use Contriever-MSMARCO (Izacard et al. 2021) to retrieve top-$k$ documents from the December 2018 Wikipedia corpus (Karpukhin et al. 2020) during the overall pipeline. LEAN is initialized from ModernBERT-base (Warner et al. 2025), a lightweight encoder model. For the reader LLM, we evaluate two scales of instruction-tuned models: Llama-3.1-8B-Instruct and Llama-3.3-70B-Instruct (Dubey et al. 2024).

### 4.3 Training Setup

We conduct all training on four NVIDIA A100 GPUs. Both stages use an AdamW optimizer and bf16 precision. For warm-up supervised training, we train for one epoch with a learning rate of $2\times 10^{-5}$ with label smoothing 0.1, a global batch size of 512 and a maximum sequence length of 512. For reinforcement learning, we train for 10k steps with learning rate of $5\times 10^{-6}$ using RLOO with $G=8$ rollouts per group, top-5 retrieved passages, and Llama-3.1-8B-Instruct as the frozen reader. We use a rollout temperature of $\tau=3$ to mitigate deterministic selection and maintain rollout diversity during training and greedy selection at inference. Further implementation details are provided in Appendix A.

### 4.4 Evaluation

#### Benchmarks

Our evaluation includes both single-hop and multi-hop open-domain QA benchmarks: Natural Questions (NQ) (Kwiatkowski et al. 2019) and TriviaQA (TQA) (Joshi et al. 2017) for single-hop QA, and HotpotQA (HQA) (Yang et al. 2018), 2WikiMultihopQA (2Wiki) (Ho et al. 2020), and MuSiQue (Trivedi et al. 2022) for multi-hop QA. We use the test set for TQA and development sets for all other datasets.

Beyond downstream QA performance, we also conduct an evidence-level analysis on QuoteSum (Schuster et al. 2024), a semi-extractive QA dataset with human-annotated evidence spans required to answer each question. We use QuoteSum to examine whether the compressor can retain answer-supporting segments while avoiding noise cues that may mislead the reader LLM. To avoid overlap with the NQ dev-set, we use the PAQ subset. The full explanation of QuoteSum and evaluation is provided in Appendix C.

#### Metrics

For each QA benchmark, we report four metrics covering the key desiderata of effective compression. We measure answer quality using Exact Match (EM) and token-level F1 of the reader LLM’s answer generated from the compressed context. These metrics assess whether the compressed context preserves sufficient evidence for the reader to generate the correct answer. For compression efficiency, we use Compression Rate (CR), defined as the reduction in input token count, and for latency, we measure the wall-clock time required by the compressor per query. For faithful comparison, CR is computed using the reader LLM’s tokenizer, reflecting the actual number of tokens consumed by the reader. All compressors are evaluated on the same hardware using the same batch size whenever batching is supported.

Table 1: Performance of compression methods across different readers and retrieval depths. CR is in percentage and Latency (Lat.) is reported in units of 10ms. We report extended results, including F1 score and confidence interval, in Appendix D.

| | Method | Size | NQ EM | CR | Lat. | TQA EM | CR | Lat. | HQA EM | CR | Lat. | 2Wiki EM | CR | Lat. | MuSiQue EM | CR | Lat. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Llama-3.1-8B | | | | | | | | | Top-5 | | | | | | | | |
| | Raw | - | 32.60 | 0.0 | - | 58.85 | 0.0 | - | 28.09 | 0.0 | - | 17.82 | 0.0 | - | 4.63 | 0.0 | - |
| $>1B$ | CompAct | 7B | 32.13 | 88.8 | 324.2 | 57.65 | 88.9 | 308.2 | 28.59 | 89.4 | 310.2 | 16.44 | 90.7 | 290.8 | 4.84 | 88.9 | 319.5 |
| $>1B$ | Refiner | 7B | 31.21 | 81.7 | 511.9 | 57.26 | 84.2 | 494.5 | 27.83 | 89.1 | 313.0 | 15.65 | 91.7 | 243.7 | 4.43 | 90.6 | 285.7 |
| $>1B$ | LongLLMLingua | 7B | 29.78 | 47.8 | 316.9 | 58.22 | 48.2 | 312.9 | 27.59 | 47.4 | 318.5 | 17.16 | 47.2 | 326.9 | 4.14 | 48.4 | 315.5 |
| $>1B$ | EXIT | 2B | 30.88 | 68.0 | 41.5 | 57.47 | 74.8 | 41.5 | 28.63 | 76.7 | 44.7 | 15.63 | 81.9 | 46.3 | 4.88 | 81.1 | 42.8 |
| $<1B$ | RECOMP-Abs | 0.8B | 31.93 | 91.7 | 48.9 | 52.75 | 93.5 | 41.3 | 24.62 | 87.9 | 97.4 | 17.65 | 89.3 | 97.2 | 4.76 | 86.8 | 95.7 |
| $<1B$ | Provence | 0.4B | 32.11 | 68.9 | 4.9 | 58.46 | 70.8 | 5.3 | 27.28 | 76.6 | 5.4 | 15.00 | 80.7 | 5.5 | 4.36 | 82.8 | 5.3 |
| $<1B$ | RECOMP-Ext | 0.2B | 33.00 | 90.3 | 2.4 | 55.86 | 90.7 | 2.5 | 23.65 | 90.2 | 2.5 | 12.72 | 90.1 | 2.7 | 4.30 | 90.1 | 2.5 |
| $<1B$ | LEAN (Ours) | 0.1B | 30.91 | 83.1 | 0.5 | 57.07 | 86.3 | 0.5 | 28.20 | 87.5 | 0.5 | 15.85 | 92.7 | 0.5 | 4.41 | 92.6 | 0.5 |
| Top-20 | | | | | | | | | | | | | | | | | |
| | Raw | - | 33.26 | 0.0 | - | 61.15 | 0.0 | - | 29.57 | 0.0 | - | 20.53 | 0.0 | - | 5.07 | 0.0 | - |
| $>1B$ | CompAct | 7B | 33.20 | 96.4 | 792.8 | 58.11 | 96.6 | 698.7 | 29.05 | 96.3 | 969.8 | 17.24 | 96.6 | 1035.0 | 4.72 | 95.6 | 1376.7 |
| $>1B$ | Refiner | 7B | 27.85 | 89.9 | 2208.2 | 56.17 | 92.6 | 1969.3 | 26.67 | 95.8 | 1338.0 | 16.29 | 96.7 | 1031.5 | 4.45 | 95.2 | 1553.0 |
| $>1B$ | LongLLMLingua | 7B | 32.39 | 52.6 | 1292.0 | 60.54 | 52.5 | 1303.3 | 29.87 | 52.8 | 1364.8 | 19.92 | 52.8 | 1389.4 | 5.01 | 52.5 | 1334.0 |
| $>1B$ | EXIT | 2B | 31.77 | 72.1 | 168.4 | 58.52 | 81.1 | 168.1 | 30.32 | 85.4 | 180.8 | 17.22 | 89.2 | 188.0 | 5.75 | 85.6 | 173.6 |
| $<1B$ | RECOMP-Abs | 0.8B | 32.57 | 97.9 | 54.7 | 53.65 | 98.4 | 43.7 | 25.56 | 96.9 | 101.3 | 16.86 | 97.3 | 98.1 | 4.51 | 96.6 | 101.7 |
| $<1B$ | Provence | 0.4B | 32.95 | 74.4 | 20.0 | 59.69 | 77.3 | 21.1 | 28.95 | 83.1 | 21.8 | 16.83 | 84.6 | 22.3 | 5.48 | 85.4 | 21.3 |
| $<1B$ | RECOMP-Ext | 0.2B | 31.54 | 97.6 | 9.7 | 55.39 | 97.9 | 10.0 | 22.48 | 97.6 | 10.2 | 11.79 | 97.7 | 10.8 | 3.64 | 97.6 | 9.9 |
| $<1B$ | LEAN (Ours) | 0.1B | 32.19 | 88.1 | 2.0 | 57.98 | 92.2 | 2.0 | 30.65 | 94.3 | 2.0 | 17.67 | 97.3 | 2.1 | 5.96 | 95.5 | 2.0 |
| Llama-3.3-70B | | | | | | | | | Top-5 | | | | | | | | |
| | Raw | - | 34.27 | 0.0 | - | 64.70 | 0.0 | - | 34.09 | 0.0 | - | 24.17 | 0.0 | - | 7.07 | 0.0 | - |
| $>1B$ | CompAct | 7B | 32.13 | 88.8 | 324.2 | 61.17 | 88.9 | 308.2 | 33.69 | 89.4 | 310.2 | 22.65 | 90.7 | 290.8 | 6.72 | 88.9 | 319.5 |
| $>1B$ | Refiner | 7B | 31.30 | 81.7 | 511.9 | 62.24 | 84.2 | 494.5 | 33.69 | 89.1 | 313.0 | 24.36 | 91.7 | 243.7 | 6.16 | 90.6 | 285.7 |
| $>1B$ | LongLLMLingua | 7B | 31.02 | 47.8 | 316.9 | 63.24 | 48.2 | 312.9 | 32.76 | 47.4 | 318.5 | 22.58 | 47.2 | 326.9 | 6.21 | 48.4 | 315.5 |
| $>1B$ | EXIT | 2B | 32.02 | 68.0 | 41.5 | 62.34 | 74.8 | 41.5 | 34.14 | 76.7 | 44.7 | 26.17 | 81.9 | 46.3 | 6.79 | 81.1 | 42.8 |
| $<1B$ | RECOMP-Abs | 0.8B | 31.91 | 91.7 | 48.9 | 54.07 | 93.5 | 41.3 | 27.24 | 87.9 | 97.4 | 20.13 | 89.3 | 97.2 | 4.96 | 86.8 | 95.7 |
| $<1B$ | Provence | 0.4B | 33.55 | 68.9 | 4.9 | 64.00 | 70.8 | 5.3 | 33.17 | 76.6 | 5.4 | 23.18 | 80.7 | 5.5 | 6.00 | 82.8 | 5.3 |
| $<1B$ | RECOMP-Ext | 0.2B | 32.65 | 90.3 | 2.4 | 60.77 | 90.7 | 2.5 | 28.20 | 90.2 | 2.5 | 18.73 | 90.1 | 2.7 | 5.79 | 90.1 | 2.5 |
| $<1B$ | LEAN (Ours) | 0.1B | 32.02 | 83.1 | 0.5 | 63.86 | 86.3 | 0.5 | 34.65 | 87.5 | 0.5 | 27.64 | 92.7 | 0.5 | 6.97 | 92.6 | 0.5 |
| Top-20 | | | | | | | | | | | | | | | | | |
| | Raw | - | 39.10 | 0.0 | - | 68.96 | 0.0 | - | 38.39 | 0.0 | - | 31.49 | 0.0 | - | 9.50 | 0.0 | - |
| $>1B$ | CompAct | 7B | 32.91 | 96.4 | 792.8 | 61.23 | 96.6 | 698.7 | 32.65 | 96.3 | 969.8 | 22.41 | 96.6 | 1035.0 | 6.37 | 95.6 | 1376.7 |
| $>1B$ | Refiner | 7B | 29.10 | 89.9 | 2208.2 | 61.32 | 92.6 | 1969.3 | 31.84 | 95.8 | 1338.0 | 24.99 | 96.7 | 1031.5 | 6.52 | 95.2 | 1553.0 |
| $>1B$ | LongLLMLingua | 7B | 35.70 | 52.6 | 1292.0 | 67.39 | 52.5 | 1303.3 | 37.07 | 52.8 | 1364.8 | 28.36 | 52.8 | 1389.4 | 8.54 | 52.5 | 1334.0 |
| $>1B$ | EXIT | 2B | 34.53 | 72.1 | 168.4 | 64.52 | 81.1 | 168.1 | 35.81 | 85.4 | 180.8 | 27.82 | 89.2 | 188.0 | 7.67 | 85.6 | 173.6 |
| $<1B$ | RECOMP-Abs | 0.8B | 32.42 | 97.9 | 54.7 | 55.06 | 98.4 | 43.7 | 28.16 | 96.9 | 101.3 | 19.20 | 97.3 | 98.1 | 4.94 | 96.6 | 101.7 |
| $<1B$ | Provence | 0.4B | 35.65 | 74.4 | 20.0 | 65.81 | 77.3 | 21.1 | 34.22 | 83.1 | 21.8 | 24.44 | 84.6 | 22.3 | 7.82 | 85.4 | 21.3 |
| $<1B$ | RECOMP-Ext | 0.2B | 30.83 | 97.6 | 9.7 | 60.33 | 97.9 | 9.9 | 26.90 | 97.6 | 10.2 | 17.48 | 97.7 | 10.8 | 4.74 | 97.6 | 9.9 |
| $<1B$ | LEAN (Ours) | 0.1B | 33.57 | 88.1 | 2.0 | 63.86 | 92.2 | 2.0 | 36.88 | 94.3 | 2.0 | 28.55 | 97.3 | 2.1 | 7.88 | 95.5 | 2.0 |

> 图注：Figure 1: Performance on 2Wiki across different Top-$k$ values (5, 10, 15, 20) using Llama-3.3-70B-Instruct as the reader, comparing EM, CR, and compression latency between baselines and LEAN.

### 4.5 Baselines

We compare LEAN against the following context compression methods. 1) Raw serves as the uncompressed baseline by directly feeding the top-$k$ retrieved passages to the reader LLM. For abstractive methods, 2) RECOMP-Abs (Xu et al. 2023) uses a T5-large summarizer trained for NQ, TQA, and HQA, with the HQA checkpoint reused for 2Wiki and MuSiQue; 3) CompAct (Yoon et al. 2024) performs Mistral-7B-based iterative segment-wise compression; and 4) Refiner (Li et al. 2024) uses a Llama-2-7B-based compressor. For extractive methods, 5) RECOMP-Ext (Xu et al. 2023) employs a Contriever-based sentence extractor that keeps the most query-relevant sentences, using the same checkpoint protocol as RECOMP-Abs; 6) LongLLMLingua (Jiang et al. 2024) performs token-level extraction using Llama-2-7B; 7) EXIT (Hwang et al. 2025) uses a Gemma-2B-it-based compressor for sentence-level keep/drop decisions; and 8) Provence (Chirkova et al. 2025) fine-tunes a DeBERTa-v3 reranker as a sentence pruner. For all baselines, we adopt the hyperparameters recommended in their original papers.

## 5 Results & Analysis

Table 1 shows the performance of all compression methods across five QA benchmarks in three essential dimensions. In most cases, context compression is not free: high compression rates incur some accuracy degradation. Methods with low CR remain relatively close to Raw, whereas more aggressive compression makes it increasingly difficult to preserve the evidence required for correct answers. Note that absolute accuracy alone is therefore insufficient, and baselines should be compared at similar compression levels.

### 5.1 Main Results

LEAN offers a favorable trade-off between accuracy and compression rate across reader scales. While the performance of baselines varies with the amount of retained context, LEAN consistently delivers robust answer quality at top-tier compression rates across evaluation settings. This pattern also holds for benchmarks and reader configurations that are not used for training.

This advantage is particularly pronounced on multi-hop QA, where relevant evidence should be aggregated across multiple documents. RECOMP-Ext attains a high compression rate but suffers performance degradation, achieving only 23.65 EM on HQA and 12.72 EM on 2Wiki at top-5 with the 8B reader. RECOMP-Abs exhibits a similar decline on multi-hop QA, while Provence retains more context yet still fails to generalize reliably. LEAN also remains highly competitive with larger 2B–7B compressors. Across top-20 setups on HQA, 2Wiki, and MuSiQue, LEAN surpasses most baselines in terms of EM along with high compression rates. Although LongLLMLingua occasionally reaches comparable EM, this stems from lower CR of 47–53.

LEAN also exhibits a marked latency benefit, requiring only 0.5 and 2.0 $(\times 10\ \mathrm{ms})$ at top-5 and top-20, respectively. This is significantly faster than LLM-based compressors and about five times faster than the second-fastest baseline.

Table 2: Trade-off analysis at different retrieval depths.

| Method | Lat. | QCE EM | F1 | CES EM | F1 |
|---|---|---|---|---|---|
| Top-5 | | | | | |
| CompAct | 310.6 | 0.939 | 0.940 | 0.481 | 0.481 |
| Refiner | 369.8 | 0.910 | 0.918 | 0.447 | 0.448 |
| LongLLMLingua | 318.1 | 0.603 | 0.600 | 0.400 | 0.399 |
| EXIT | 43.4 | 0.856 | 0.858 | 0.795 | 0.796 |
| RECOMP-Abs | 76.1 | 0.924 | 0.916 | 0.768 | 0.764 |
| Provence | 5.3 | 0.840 | 0.846 | 0.873 | 0.878 |
| RECOMP-Ext | 2.5 | 0.893 | 0.896 | 0.918 | 0.921 |
| LEAN (Ours) | 0.5 | 0.916 | 0.923 | $0.941^*$ | $0.946^*$ |
| Top-20 | | | | | |
| CompAct | 974.6 | 0.951 | 0.952 | 0.241 | 0.241 |
| Refiner | 1,620.0 | 0.901 | 0.907 | 0.162 | 0.163 |
| LongLLMLingua | 1,336.7 | 0.706 | 0.696 | 0.174 | 0.174 |
| EXIT | 175.8 | 0.894 | 0.900 | 0.600 | 0.602 |
| RECOMP-Abs | 79.9 | 0.927 | 0.931 | 0.763 | 0.764 |
| Provence | 21.3 | 0.880 | 0.884 | 0.860 | 0.863 |
| RECOMP-Ext | 10.1 | 0.862 | 0.887 | 0.875 | 0.893 |
| LEAN (Ours) | 2.0 | 0.962 | $0.961^*$ | $0.968^*$ | $0.967^*$ |

### 5.2 Trade-off between Accuracy, CR, and Latency

To analyze the balance among the three aspects more intuitively, we report two trade-off metrics. Quality–Compression Efficiency (QCE) is the harmonic mean of answer-quality retention and normalized compression rate, while Compression Efficiency Score (CES) further incorporates compression latency. The harmonic mean penalizes imbalance, ensuring that a low score on any component substantially reduces the overall metric (Appendix C).

> 图注：Figure 2: Token-level decomposition of the keep(red) / drop(blue) decision before (left) and after (right) RL, on the same TriviaQA passage. Each token is shaded by its signed contribution to the sentence’s decision margin (darker: larger contribution).

As shown in Table 2, LEAN significantly outperforms all baselines in CES. The advantage becomes larger at top-20, where LEAN exceeds 0.96, whereas the strongest baseline remains below 0.894. These results again underscore that LEAN offers the most favorable balance in the triad of effective compression. Even after excluding the latency axis, LEAN remains competitive in QCE. Crucially, our margin widens with retrieval depth: CES increases from 0.94 to 0.97, while other baselines deteriorate. This advantage can be attributed to the goal-aligned reinforcement learning objective, which directly incorporates the quality–compression trade-off into the learning signal. By discouraging both indiscriminate deletion and excessive retention, LEAN learns a compression policy that effectively aligns with the underlying objective of context compression.

### 5.3 Scalability & Robustness

To examine robustness as the retrieval set grows, we vary $k\in\{5,10,15,20\}$ on 2Wiki in Figure 1. We find that LEAN consistently improves EM as $k$ increases from 27.6 at $k=5$ to 28.5 at $k=20$, while remaining one of the highest CR across all cases. This contrasts with other baselines such as RECOMP variants (Ext: 18.7 $\rightarrow$ 17.5; Abs: 20.1 $\rightarrow$ 19.2) and Refiner. In terms of efficiency, LEAN also achieves the lowest latency among all baselines. This consistent behavior positions LEAN as a practical and scalable approach for RAG applications.

Table 3: Evaluation results on QuoteSum.

| Method | $\mathbfShort_r$ | $\mathbfSem_r$ | $\mathbfSem_p$ | $\mathbfSem_F1$ | $\mathbfNoise_r$ | $\mathbfSNR$ |
|---|---|---|---|---|---|---|
| CompAct | 51.62 | 67.67 | 50.82 | 52.04 | 16.17 | 51.50 |
| Recomp-Abs | 47.95 | 59.99 | 57.16 | 51.57 | 12.70 | 47.29 |
| Refiner | 63.27 | 75.11 | 53.33 | 56.29 | 20.93 | 54.18 |
| Recomp-Ext | 42.30 | 55.46 | 49.04 | 45.85 | 16.06 | 39.40 |
| LEAN (Ours) | 71.47 | 79.60 | 59.48 | 57.68 | 19.85 | 59.75 |

### 5.4 Evidence Discrimination in Noisy Contexts

Reader-based QA scores do not directly reveal whether the compressed context preserves the evidence underlying the answer. To directly evaluate whether a compressor preserves answer-supporting evidence, we employ QuoteSum as a reader-free benchmark, where each answer is annotated with its source quotation. Following the evaluation protocol of QuoteSum, we report semantic precision $\mathrm{Sem_{p}}$, semantic recall $\mathrm{Sem_{r}}$, and $\mathrm{Sem_{F1}}$, computed from the token overlap between the retained context and the human-annotated evidence spans. $\mathrm{Short_{r}}$ measures the recall of the short answer span. We additionally measure $\mathrm{Noise_{r}}$, the recall of distractor passages. $\mathrm{SNR}$, computed by subtracting $\mathrm{\mathrm{Noise_{r}}}$ from $\mathrm{Sem_{r}}$, is a net evidence-noise gap after discounting the distractor noise preserved in the compressed context.

For a focused comparison, we report the five compressors exhibiting the competitive compression rate in the main experiments. As shown in Table 3, LEAN achieves the highest $\mathrm{Sem_{r}}$, $\mathrm{Short_{r}}$ and $\mathrm{Sem_{F1}}$. Although RECOMP-Abs attains the lowest $\mathrm{Noise_{r}}$, its lower $\mathrm{Sem_{r}}$ suggests that this comes at the cost of discarding useful evidence. By contrast, the highest score of LEAN in $\mathrm{SNR}$ highlights that LEAN performs reasonable pruning that distinguishes evidence from distractor noise without relying on indiscriminate retention.

> 图注：Figure 3: Performance of the SFT and SFT+RL under Llama-3.1-8B-Instruct, macro-averaged over five benchmarks.

### 5.5 Ablation Study

We further analyze the effect of our training stages in Figure 3. Warm-up training establishes a strong initial policy, but this largely stems from maintaining substantial contextual information. The subsequent RL stage directly optimizes the downstream compression objective, increasing the compression rate by 9.8%p at top-5 and 7.5%p at top-20 while yielding nearly lossless compression.

Figure 2 compares the warm-up SFT and RL-tuned models by visualizing each token’s contribution to the sentence-level keep logit margin, computed by propagating its attention-weighted head representation through the output projection and classifier. For the given query, only the first sentence links Kevin McCallister to the Home Alone franchise, while the remaining sentences provide casting and additional details. The warm-up model follows a conservative selection policy, assigning relatively weak and diffuse contributions across the sentences. After RL, positive contributions become consistently concentrated on the first sentence, while the semantically related but unnecessary sentences receive stronger evidence for removal. This suggests that our goal-aligned RL does more than shift the decision boundary: it sharpens token-level evidence into a more coherent sentence-level relevance judgment.

## 6 Conclusion

In this paper, we propose LEAN, a lightweight context compression framework that directly optimizes the balance between evidence preservation and context reduction. We cast context compression as a policy optimization problem with a reward that combines reader performance and an adaptive compression penalty. Extensive experiments demonstrate that LEAN delivers a notable latency advantage and scales robustly across varying retrieval depths. Under substantial distractor noise, LEAN exhibits a strong capacity to isolate essential cues from misleading distractors. These findings underscore the value of our goal-aligned optimization strategy for developing practical and efficient context compression systems for RAG.
