# 原文存档｜What Matters Under a Token Budget? An Empirical Study of Conversational Memory Retrieval

> 来源：arXiv 2612.40094　｜　日期：2026-12-24　｜　作者：Keerthi Koneru, Sheethal Kumar, Ramesh Radhakrishnan
> 原文链接：https://arxiv.org/abs/2612.40094
> 说明：本文件为 arXiv LaTeXML HTML 清洗（正文、图注、表格文字与公式均保留，截止到参考文献之前，不含参考文献列表；图注以引用块保留，公式转为 LaTeX，表格转为 Markdown 表格文字），供与中文译文对照。

---
## Abstract

Conversational assistants must select useful evidence from growing interaction histories without unnecessarily increasing inference cost. We study candidate availability, reranking, and memory representation under history-content budgets of 512–8192 tokens on LongMemEval and LoCoMo. In internally prespecified evaluations at 512 tokens, cross-encoder reranking of a hybrid top-50 candidate pool improves answer accuracy over selection from the full hybrid ranking by 22.6 percentage points (pp) on LongMemEval ($n=84$) and 11.0 pp on LoCoMo ($n=200$), without establishing an additional advantage from supervised fine-tuning over zero-shot reranking. On LoCoMo at 2048 tokens, the top-50 pool underfills its budget; post hoc expansion to top-100 improves accuracy from 60.0% to 66.0% and budget utilization from 76.7% to 99.8%. A post-review exploratory extension compares hybrid selection, zero-shot reranking, and fine-tuned reranking within shared candidate pools at 4096 and 8192 tokens. Zero-shot reranking improves annotated-evidence coverage in all four dataset–budget conditions and has positive answer-accuracy contrasts with confidence intervals excluding zero in two. The fine-tuned system has no observed accuracy advantage over zero-shot in any of the four conditions. Exploratory full-context and Mem0 OSS comparisons reveal benchmark-dependent accuracy–cost trade-offs. These findings distinguish candidate availability, delivered evidence, realized token usage, and downstream correctness.

**Resources.**

LongMemEval:

https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned;

LoCoMo:

https://github.com/snap-research/locomo/blob/main/data/locomo10.json;

Mem0 OSS v2.2.1:

https://github.com/mem0ai/mem0/releases/tag/v2.2.1.

## Introduction

A conversational assistant may need to combine a user’s current preference with an earlier correction or an event discussed several sessions ago. As interaction histories grow, the required evidence can become distributed across unrelated turns. Modern long-context models can accommodate extensive histories, but context capacity does not eliminate inference cost or guarantee effective use of relevant information (Liu et al. (2024)). Retrieving original turns or constructing persistent memories offers an alternative to supplying the full history (Packer et al. (2023); Chhikara et al. (2025)).

The retrieval problem extends beyond ranking individual turns. A system may retrieve relevant candidates yet omit supporting evidence from its final context. It may also exhaust a bounded candidate pool before filling its token allowance. Candidate recall, complete evidence coverage, and answer accuracy therefore measure different stages of conversational memory. We ask when improvements in retrieval translate into better answers, and how those improvements change under different token constraints.

We study retrospective, query-conditioned memory retrieval: the question is known when the system selects evidence from its temporally eligible history. We compare hybrid retrieval, zero-shot and supervised reranking, and varying candidate pools on LongMemEval and LoCoMo (Wu et al. (2025); Maharana et al. (2024)). We place these comparisons alongside extracted-memory retrieval using Mem0 OSS and full-context answering, with a common answerer and evaluation protocol. Our study addresses three research questions:

**RQ1: Evidence selection and answer quality.** How do candidate availability and reranking relate to evidence coverage and downstream answer accuracy, and what additional benefit does supervised fine-tuning provide?

**RQ2: Budget sensitivity.** How do retrieval and answer quality change across token ceilings and candidate-pool configurations?

**RQ3: Memory strategy and efficiency.** How does budgeted original-turn retrieval compare with extracted memories and full context in answer accuracy, token usage, estimated API cost, and ingestion reliability?

Our contributions are empirical: (i) a controlled investigation of candidate availability and reranking, followed by internally prespecified answer-level evaluations; (ii) a fixed-budget candidate-expansion study and shared-pool evaluations up to 8192 tokens, now including a post-review pretrained zero-shot control that separates the observed effects of reranking and task-specific fine-tuning; and (iii) comparative evaluation of memory strategies with separate accounting for query-time tokens, memory construction, and ingestion failures. The study uses established retrieval components rather than proposing a new memory architecture.

## Related Work

#### Conversational memory.

Generative Agents and MemoryBank use persistent memory, reflection, and memory updates (Park et al. (2023); Zhong et al. (2024)); MemGPT manages context across memory tiers (Packer et al. (2023)). A-Mem organizes interconnected memory notes, and Mem0 extracts and retrieves salient conversational facts (Xu et al. (2025); Chhikara et al. (2025)). We focus on evidence selection for an already-known question rather than predicting what information future questions will require.

#### Retrieval and evaluation.

BM25, dense sentence embeddings, Reciprocal Rank Fusion (RRF), and cross-encoder reranking provide established retrieval components (Robertson & Zaragoza (2009); Reimers & Gurevych (2019); Cormack et al. (2009); Nogueira & Cho (2019); Nguyen et al. (2016); Wang et al. (2020)). ConvMemory v2 applies MiniLM reranking within a protected top-10 memory set (Pan (2026)). LongMemEval examines indexing, retrieval, and reading, while LoCoMo evaluates long-horizon conversational reasoning (Wu et al. (2025); Maharana et al. (2024)). LOCOMO-CONV distinguishes retrieval quality from response quality (Chang & Chen (2026)). We examine candidate availability and answer-level outcomes jointly under explicit history-token ceilings.

#### Budgeted retrieval and evidence selection.

Prior work compares retrieval with long-context prompting (Li et al. (2024)) and explicit memory with raw-history retrieval (Zhou et al. (2026)). SmartSearch combines deterministic retrieval with learned reranking and adaptive truncation (Derehag et al. (2026)). Sharma and Lall examine budget-dependent reranking and raw-turn selection versus extracted memory using a preregistered evaluation (Sharma & Lall (2026)). EviCover tracks supporting-evidence loss across retrieval and context selection, distinguishing coverage from answer correctness (Roshchupkin & Khodorchenko (2026)). Vernier introduces joint candidate scoring and budgeted evidence packing (Huang et al. (2026)). We report a fixed-budget top-50/top-100 candidate-pool comparison and shared-pool hybrid, pretrained, and fine-tuned reranking evaluations through 8192 tokens, measuring evidence coverage and downstream answer accuracy. Table 1 summarizes representative research directions and our experimental scope.

> Positioning against representative studies on conversational memory and evidence retrieval. The comparison reflects research scope rather than relative system performance.

| **Study** | **Research focus** | **Scope addressed by our study** |
|---|---|---|
| Generative Agents (Park et al. (2023)); MemoryBank (Zhong et al. (2024)) | Persistent memory, reflection, and memory updating. | Query-conditioned evidence selection under token constraints. |
| MemGPT (Packer et al. (2023)); A-Mem (Xu et al. (2025)) | Hierarchical context management and interconnected memory records. | Controlled evaluation of retrieval and context selection. |
| Mem0 (Chhikara et al. (2025)) | Memory extraction, consolidation, and retrieval. | Matched-ceiling comparison with original-turn retrieval, including ingestion costs and failures. |
| LongMemEval (Wu et al. (2025)); LoCoMo (Maharana et al. (2024)) | Long-term conversational memory benchmarks. | Budget-dependent evidence coverage and downstream answer accuracy. |
| ConvMemory v2 (Pan (2026)) | Fine-tuned cross-encoder reranking of a protected candidate set. | Candidate expansion, reranking supervision, and answer-level evaluation. |
| LOCOMO-CONV (Chang & Chen (2026)) | Context-driven memory retrieval and response quality. | Evidence coverage and answer correctness under explicit token constraints. |
| (Li et al. (2024)) | Retrieval versus long-context prompting and query routing. | Accuracy–cost trade-offs in conversational memory retrieval. |
| (Zhou et al. (2026)) | Controlled comparison of explicit memory systems and raw-history retrieval. | Fixed-budget candidate expansion, reranking supervision, and evidence-to-answer performance up to 8192 tokens. |
| This study | Budget-constrained conversational evidence selection (512–8192 tokens). | Joint evaluation of candidate availability, hybrid/zero-shot/fine-tuned reranking, evidence coverage, answer accuracy, realized token usage, and memory-strategy trade-offs. |

## Problem Statement and Formulation

Let $q$ denote a question, $H_{q}$ its temporally eligible historical turns, and $\tau(t)$ the content-token length of turn $t$ (`cl100k_base`). A selection policy $\pi_{B}$ constructs a context $S_{q}=\pi_{B}(q,H_{q})\subseteq H_{q}$ subject to

$$
\sum_{t\in S_{q}}\tau(t)\leq B,\quad B\in\{512,1024,2048,4096,8192\}.
$$    (1)

For a fixed answerer $A$ and reference answer $a_{q}^{*}$, define $r(q,S_{q})=\operatorname{Correct}(A(q,S_{q}),a_{q}^{*})$. The ideal objective is

$$
\pi_{B}^{*}=\arg\max_{\pi_{B}}\mathbb{E}_{q\sim\mathcal{Q}}[r(q,\pi_{B}(q,H_{q}))],
$$    (2)

over policies satisfying Eq. 1. This is a desired objective, not one that our pipeline solves exactly.

For nonempty annotated evidence sets $E_{q}\subseteq H_{q}$, we distinguish evidence recall and complete annotated-evidence coverage:

$$
R(q,S_{q})=\frac{|S_{q}\cap E_{q}|}{|E_{q}|},\quad F(q,S_{q})=\mathbb{I}[E_{q}\subseteq S_{q}].
$$    (3)

With a candidate pool $C_{N}(q)\subseteq H_{q}$ of at most $N$ turns, selection must satisfy $S_{q}\subseteq C_{N}(q)$, giving

$$
F(q,S_{q})\leq\mathbb{I}[E_{q}\subseteq C_{N}(q)].
$$    (4)

Reranking cannot recover annotated evidence outside the pool. A bounded pool can also underfill the budget. We measure realized history-content usage $U=\sum_{t\in S_{q}}\tau(t)$ separately from API-billed input tokens. Evidence annotations may omit alternative support, so coverage is not a guarantee of correctness. We do not assign turn-level coverage to extracted facts without comparable provenance. Appendix A gives the remaining formal definitions.

## Methodology and Experimental Setup

#### Memory Strategies

Figure 1 shows three paths that use the same question, eligible history, answerer, and primary judging protocol. Retrieval ablations assess selected configuration changes; comparisons across memory strategies capture system-level differences rather than isolated effects of representation.

> Conversational memory retrieval architecture. (A) Original-turn retrieval with configurable candidate pools, ranking strategies, and token budgets; (B) extracted-memory retrieval using Mem0 OSS; (C) full-context answering. All paths share the answerer and primary judging protocol; the secondary judge is used for selected comparisons. The existing architecture is unchanged by the post-review S2-ext control.

##### Path A: Original-turn retrieval.

Hybrid retrieval ranks eligible turns using BM25 and normalized `all-MiniLM-L6-v2` embeddings, fused by RRF with $k=60$. We select either the full hybrid ranking or its top-$N$ candidates. A pretrained or fine-tuned `ms-marco-MiniLM-L-6-v2` cross-encoder can rerank question–turn pairs. The supervised scorer averages logits from five pointwise models trained on annotated evidence using 158 LongMemEval training questions. We reuse the checkpoints on both benchmarks without LoCoMo-specific model training. Greedy selection visits turns by score, retaining only complete turns that fit the remaining budget, and presents them chronologically. Appendix B specifies training and selection details.

#### Path B: Extracted-memory retrieval.

Mem0 OSS v2.2.1 (Chhikara et al. (2025)) uses GPT-5.4-mini through Azure to construct facts with session-date information. It stores facts locally in embedded Qdrant and uses MiniLM embeddings and BM25 hybrid search (up to 200 results, minimum score 0.1, no reranker). M1-A supplies all returned facts in native rank order; M1-A-chrono presents the same facts chronologically; M1-B greedily selects whole facts under 512, 1024, or 2048 history tokens. We construct one isolated state per LongMemEval question and one per LoCoMo conversation; the latter supports reuse across questions.

#### Path C: Full context.

S5 supplies the entire eligible history without explicit retrieval, summarization, or extraction.

> Original-turn configurations and full-context reference. S4 has access to annotated evidence. FT5 denotes the five-model fine-tuned ensemble.

| System | Context construction |
|---|---|
| S0 | Full hybrid ranking; no reranking. |
| S1 | Hybrid top-50; FT5 reranking. |
| S2 | Hybrid top-50; zero-shot reranking. |
| S3 | Smaller G0 pool ($\sim$24); FT5. |
| S4 | Gold-first, then recent-turn filler. |
| S5 | Entire eligible history. |
| S0-ext | Shared top-$N$ pool; hybrid order. |
| S1-ext | Same top-$N$ pool; FT5 reranking. |
| **S2-ext** | **Same top-$N$ pool; pretrained zero-shot reranking (new).** |
| S1 ($N=100$) | Hybrid top-100; FT5 (LoCoMo@2048). |

### Configurations and Candidate-Pool Sizing

Table 2 defines the systems. For 4096 and 8192 tokens, S0-ext and S1-ext use identical candidate pools within each dataset and budget. We select the smallest candidate count from $\{50,100,200,300,400,600,800\}$ satisfying a mean hybrid-selection fill ratio of at least 0.95 and no more than 10% of questions below 0.90 (normalized by the smaller of the budget and eligible history length). We use the largest available pool if no candidate count satisfies both conditions. The rule uses test-history lengths and hybrid rankings, not gold evidence or answer outcomes. It selects $N=50/100$ on LongMemEval and $N=200/300$ on LoCoMo for 4096/8192 tokens, respectively. A separate LoCoMo comparison varies $N$ from 50 to 100 at 2048 tokens. Appendix B gives the formal rule and implementation settings.

#### Post-review zero-shot control.

S2-ext applies the frozen, pretrained S2 cross-encoder to those same shared candidate pools at 4096 and 8192 tokens. The question sets, whole-turn selection, chronological presentation, answerer, primary judge, and token-ceiling rules remain unchanged. This additional comparison is exploratory and reuses questions whose original results had already been examined; no new supervised training is performed. The S2-ext integrity audit reproduced all 852 original S2 context hashes and matched all 1,136 existing S0-ext/S1-ext context hashes. All 568 S2-ext answer cells were completed, with 567 fresh generations and one exact-context reuse.

### Benchmarks and Experimental Design

We use 84 eligible held-out LongMemEval-S questions (from 100 sampled questions) and 200 LoCoMo questions from ten conversations, excluding abstention, temporally ineligible or unmappable evidence, and adversarial questions as applicable. The retrieval models use no test-time gold evidence except S4. Training and test histories share no session identifiers; 16 of 178 test gold turns have exact-text duplicates in training histories, appearing only as non-pool negatives in training. Dataset details and the isolation audit appear in Appendix C.

Development studies examine answer-utility supervision (E1), reranking (E2), and candidate generation (E3). The internally prespecified downstream evaluations on LongMemEval (E4) and LoCoMo compare S1 against S0 primarily at 512 tokens, with designated secondary contrasts at 512–2048 tokens. Fixed-budget expansion, the original 4096/8192-token comparisons, S5, Mem0, and the new S2-ext comparison are post hoc exploratory analyses on the same previously evaluated questions. The original extended pool-sizing choices were frozen before generating extension answers; the post-review S2-ext control reuses those candidate pools. None of these extensions is an independent confirmatory evaluation.

Azure content filtering leaves 11 LongMemEval histories incompletely ingested by Mem0. Its primary comparison (stratum A) uses 73 fully ingested LongMemEval and all 200 LoCoMo questions, with identical question IDs across systems. We report the affected questions separately (stratum B), as well as deployment-inclusive results over all questions (stratum C).

### Evaluation and Statistical Analysis

Claude Sonnet 4.6 (temperature zero) generates answers; Claude Opus 5.5 assigns binary correctness under a fixed reconstructed LongMemEval-style rubric adapted to the benchmark categories. GPT-5.5 provides secondary judgments for selected comparisons, excluding the original candidate/budget extensions and the new S2-ext control. We report mean correctness, evidence recall, complete coverage, realized history tokens, billed input/output tokens, and estimated API charges when recorded. The reconstructed rubric is not verified as identical to the official evaluator.

We estimate paired differences using 95% percentile bootstrap intervals (10,000 resamples). LongMemEval uses question-level resampling. The prespecified LoCoMo analyses retain their specified question-level inference and Holm corrections for designated secondary hypotheses; exploratory LoCoMo comparisons resample the ten conversations. The S2-ext contrasts use the same question-level and conversation-clustered resampling conventions; these intervals are exploratory and unadjusted for multiplicity, and do not establish equivalence or non-inferiority. Estimated API charges separate answering and memory construction and exclude local scoring, indexing, training, storage, hardware, and judging costs; they are not total system costs. Appendix C documents the protocol and Appendix H details cost accounting.

#### Model selection.

We use lightweight MiniLM encoders for local retrieval and reranking. Development experiments showed comparable evidence recall between L6 and L12 cross-encoder backbones, with lower selection latency for L6. We selected Claude Sonnet 4.6 following a development-only full-history pilot against GPT-5.4-mini (82.7% versus 65.3% accuracy); Appendix C details the sample, protocol, and limitations. Claude Opus 5.5 provides consistent primary evaluation, while GPT-5.5 assesses sensitivity to evaluator choice for selected contrasts. For memory extraction, we use GPT-5.4-mini to constrain upfront API expenditure. We hold these model choices fixed across applicable system comparisons.

## Experimental Results and Analysis

We report accuracy differences in percentage points (pp) and use the primary judge unless otherwise specified. Figures 2 and 3 show the prespecified results and post hoc extensions, including the new S2-ext control. Tables 4 and 5 report the corresponding three-way accuracy, coverage, and paired accuracy contrasts. Appendix E includes complete prespecified results; Appendix F documents exploratory budget and pool comparisons.

> LongMemEval accuracy and complete annotated-evidence coverage ($n=84$). Solid series at 512–2048 tokens represent internally prespecified configurations; dashed series at 4096/8192 use distinct shared top-$N$ pools and are exploratory. The post-review S2-ext points use the original pretrained cross-encoder and unchanged candidate pools. S5 full-context accuracy is shown as a reference. Lines within the two regimes do not identify a causal budget effect.

> LoCoMo answer accuracy and annotated-evidence recall (200 questions from ten conversations). Solid curves denote the original 512–2048-token configurations; dashed curves denote exploratory shared pools at 4096/8192. The open diamond at 2048 denotes exploratory S1 top-100. S2-ext zero-shot answer accuracy and annotated-evidence recall are shown at 4096/8192, using the same candidate pools as S0-ext and S1-ext. The original and extended candidate-pool regimes differ.

#### RQ1: From Candidate Availability to Answer Quality

##### Choosing a retrieval configuration.

E1 did not establish incremental held-out benefit from answer-utility supervision over gold-evidence labels, motivating gold supervision. On 130 development questions (E2), evidence recall at 512 tokens increased from 0.698 with hybrid retrieval to 0.787 with zero-shot reranking and 0.846 with pointwise fine-tuning. Of 39 residual missed evidence turns, 29 (74%) were absent from the candidate pool. E3 therefore examined candidate availability: across 329 non-test questions, candidate recall increased from 0.907 to 0.974 with flat hybrid top-50 and to 0.986 with top-100. On a separate 170-question development/isolated-validation population, expanding the smaller pool to 50 increased final recall from 0.843 to 0.890 (paired difference 0.048, CI [0.022,0.078]); further expansion to 100 added 0.006 (CI [0.000,0.014]). The decision rule selected top-50. Appendix D reports the full development comparisons and their limitations.

#### Prespecified answer-level evidence.

In E4 at 512 tokens, S1 improves LongMemEval accuracy from 63.1% to 85.7% ($+22.6$ pp; CI $[+13.1,+32.1]$), meeting the prespecified primary criterion. Evidence recall rises from 0.714 to 0.900 and complete coverage from 0.619 to 0.845. Under the same budget, S1 exceeds the smaller-pool S3 by 9.5 pp (CI $[+3.6,+16.7]$; Holm-adjusted $p=0.002$), but the difference from zero-shot S2 ($+8.3$ pp; CI $[0.0,+16.7]$) does not survive correction ($p=0.119$). A secondary judge preserves the primary direction ($+20.2$ pp; CI $[+10.7,+31.0]$).

On LoCoMo, S1 improves accuracy from 46.0% to 57.0% ($+11.0$ pp; prespecified question-level CI $[+5.5,+16.5]$). An exploratory conversation-clustered sensitivity analysis supports the same positive direction (CI $[+7.6,+15.4]$; Appendix E). Zero-shot S2 obtains 58.0%, and the fine-tuned-minus-zero-shot difference is not established ($-1.0$ pp; Holm-adjusted $p=0.716$). Thus, the internally prespecified evaluations support the combined retrieval configuration at the primary tight budget, not a consistently established benefit of supervision beyond zero-shot reranking.

### RQ2: Candidate Capacity and Budget Sensitivity

#### A reversal at 2048 tokens.

The S1–S0 accuracy difference on LongMemEval decreases from $+22.6$ pp at 512 to $+13.1$ pp at 1024 and $+7.1$ pp at 2048; the last contrast does not survive Holm correction ($p=0.119$). On LoCoMo the difference reverses: S1 achieves 60.0% against S0’s 65.5% at 2048 ($-5.5$ pp; prespecified question-level CI $[-10.0,-1.5]$; Holm-adjusted $p=0.027$). S1’s 50-turn pool exhausts its content, delivering only 1,572 history tokens on average, versus S0’s 2,047.

#### Candidate expansion at a fixed ceiling (post hoc).

We evaluate a 100-turn S1 pool at 2048 tokens, retaining the reranker and answerer. Accuracy increases from 60.0% to 66.0% ($+6.0$ pp; conversation-clustered CI $[+2.0,+11.1]$): 20 questions change from incorrect to correct and eight change in the opposite direction. Table 3 shows corresponding changes in evidence and token use. The expanded S1 differs from S0 by only $+0.5$ pp (CI $[-2.8,+4.7]$). The negative point-estimate gap with S0 closes, but this does not establish equivalence. Increasing the pool changes realized context length, evidence availability, and context composition together; the experiment does not isolate their individual contributions.

> LoCoMo at 2048 history tokens ($n=200$). S1 top-100 is exploratory; S0 and S1 top-50 are frozen references.

| Metric | S0 | S1 (50) | S1 (100) |
|---|---|---|---|
| Accuracy (%) | 65.5 | 60.0 | 66.0 |
| Evidence recall (%) | 68.6 | 64.4 | 72.2 |
| Complete coverage (%) | 58.5 | 55.0 | 62.0 |
| History tokens | 2,047 | 1,572 | 2,045 |
| Utilization (%) | 99.9 | 76.7 | 99.8 |

#### Fine-tuned reranking at extended budgets (original post hoc comparison).

At 4096 and 8192 tokens, S0-ext and S1-ext use shared candidate pools. On LongMemEval, S1-ext achieves 89.3% and 85.7% versus S0-ext’s 82.1% and 81.0%: differences of $+7.1$ pp (CI $[0.0,+14.3]$) and $+4.8$ pp (CI $[-3.6,+13.1]$). On LoCoMo, S1-ext obtains 74.5% and 82.0%, with differences of $+2.0$ pp (clustered CI $[-2.3,+6.5]$) and 0.0 pp (CI $[-3.8,+4.1]$). All four S1-ext–S0-ext accuracy intervals include or reach zero. Yet S1-ext improves complete annotated-evidence coverage by 6.0–10.7 pp, with paired intervals excluding zero. The same pattern holds for evidence recall. This original comparison therefore demonstrates an evidence-selection advantage without an established answer-accuracy advantage for the fine-tuned reranker. Cross-ceiling comparisons change both budget and pool size and do not isolate the effect of budget alone.

> Extended-budget paired answer-accuracy differences for S2-ext versus S0-ext, S1-ext versus S2-ext, and S1-ext versus S0-ext. Error bars show exploratory, unadjusted 95% paired bootstrap intervals: question-resampled for LongMemEval and conversation-clustered for LoCoMo. This updated accuracy-only plot does not replace the evidence-recall and coverage numerical analysis in Tables 4 and A5.

#### Zero-shot reranking at extended budgets (new exploratory comparison).

Table 4 adds S2-ext at 4096 and 8192 tokens using the same candidate pool as S0-ext and S1-ext. Zero-shot reranking improves complete annotated-evidence coverage over S0-ext by approximately $+10.7$, $+8.3$, $+6.0$, and $+7.0$ pp across LongMemEval 4096/8192 and LoCoMo 4096/8192, respectively. Its answer-accuracy differences over hybrid selection are $+7.1$ pp on LongMemEval 4096 (CI $[0.0,+14.3]$), $+11.9$ pp on LongMemEval 8192 (CI $[+6.0,+19.0]$), $+5.5$ pp on LoCoMo 4096 (conversation-clustered CI $[+1.4,+10.1]$), and 0.0 pp on LoCoMo 8192 (CI $[-2.9,+3.1]$). Thus two unadjusted paired accuracy intervals exclude zero in favor of S2-ext, whereas one reaches zero and one spans zero.

#### Fine-tuning versus zero-shot at extended budgets.

S1-ext minus S2-ext answer accuracy is 0.0 pp on LongMemEval 4096 (CI $[-4.8,+4.8]$), $-7.1$ pp on LongMemEval 8192 (CI $[-13.1,-2.4]$), $-3.5$ pp on LoCoMo 4096 (conversation-clustered CI $[-6.0,-1.2]$), and 0.0 pp on LoCoMo 8192 (CI $[-3.3,+3.5]$). The two unadjusted intervals excluding zero favor zero-shot reranking; none favors FT5. The reported complete annotated-evidence coverage is the same for S1-ext and S2-ext in all four conditions. These observations do not establish equivalence, universal superiority of the pretrained model, or the cause of answer-level differences. The new run has one generated answer per condition–question cell and no secondary-judge adjudication.

> Post-review extended-budget control using identical candidate pools. Accuracy and complete annotated-evidence coverage are percentages. The original S0-ext and S1-ext results are retained unchanged; S2-ext is an additional exploratory control.

| Dataset | Budget ($N$) | Answer accuracy (%) | Complete coverage (%) |  |  |  |  |
|---|---|---|---|---|---|---|---|
|  |  | S0-ext | S2-ext | S1-ext | S0-ext | S2-ext | S1-ext |
| LongMemEval | 4096 (50) | 82.1 | 89.3 | 89.3 | 82.1 | 92.9 | 92.9 |
| LongMemEval | 8192 (100) | 81.0 | 92.9 | 85.7 | 88.1 | 96.4 | 96.4 |
| LoCoMo | 4096 (200) | 72.5 | 78.0 | 74.5 | 68.0 | 74.0 | 74.0 |
| LoCoMo | 8192 (300) | 82.0 | 82.0 | 82.0 | 80.0 | 87.0 | 87.0 |

> New paired answer-accuracy contrasts, percentage points [95% percentile-bootstrap interval]. All comparisons are exploratory and unadjusted; LoCoMo intervals resample ten conversations.

| Dataset | Budget | S2-ext $-$ S0-ext | S1-ext $-$ S2-ext | S1-ext $-$ S0-ext |
|---|---|---|---|---|
| LongMemEval | 4096 | $+7.1\ [0.0,+14.3]$ | $0.0\ [-4.8,+4.8]$ | $+7.1\ [0.0,+14.3]$ |
| LongMemEval | 8192 | $+11.9\ [+6.0,+19.0]$ | $-7.1\ [-13.1,-2.4]$ | $+4.8\ [-3.6,+13.1]$ |
| LoCoMo | 4096 | $+5.5\ [+1.4,+10.1]$ | $-3.5\ [-6.0,-1.2]$ | $+2.0\ [-2.3,+6.5]$ |
| LoCoMo | 8192 | $0.0\ [-2.9,+3.1]$ | $0.0\ [-3.3,+3.5]$ | $0.0\ [-3.8,+4.1]$ |

#### Evidence coverage and answer correctness.

On LongMemEval at 512 tokens, pooled S0/S1 answer accuracy was 93.5% with complete annotated-evidence coverage versus 22.2% without. On LoCoMo, 52 of 58 questions answered incorrectly by S1@512 but correctly by S5 lacked complete S1 evidence. At 8192 tokens, pooled S0-ext/S1-ext accuracy on LoCoMo reached 87.1% with complete coverage and 56.1% without. These associations highlight the diagnostic value of evidence coverage without establishing it as a necessary or sufficient condition for correctness. The new LoCoMo S2-ext@8192 result provides an additional example: complete coverage rises from 80% (S0-ext) to 87% without an increase in answer accuracy (82% in both). Appendix F provides the detailed original comparisons; the new S2-ext accuracy contrasts appear in Table 5.

### RQ3: Memory Strategies, Accuracy, and Cost

#### Full context (post hoc).

On LongMemEval ($n=84$), S1@512 obtains 85.7% versus S5’s 81.0% ($+4.8$ pp; CI $[-3.6,+13.1]$), using 99.3% fewer billed answerer input tokens (868 versus 124,860 per question). The accuracy difference is not established. On LoCoMo, S5 instead exceeds S1@512 by 26.0 pp (S1–S5 CI $[-32.4,-21.5]$). At 8192 tokens, both S0-ext and S1-ext attain 82.0% versus S5’s 83.0% (S1-ext–S5 clustered CI $[-4.1,+2.1]$), with S1-ext using 44.5% of S5’s billed input. The latter comparison does not establish equivalence or a reranking-specific benefit.

#### Extracted memory (post hoc).

Table 6 compares Mem0 with the fixed-pool original-turn systems on the fully ingested question sets. The original S2 zero-shot arm is already included in this table at 512–2048 tokens and is unchanged by S2-ext. At 512 tokens, Mem0 M1-B obtains 76.7% versus S1’s 84.9% on LongMemEval (Mem0–S1 $=-8.2$ pp; CI $[-17.8,+1.4]$). The differences at 1024 and 2048 also include or reach zero. On LoCoMo, Mem0 exceeds fixed-pool S1 by 11.0, 15.0, and 19.0 pp at 512, 1024, and 2048, respectively (clustered CIs $[+5.4,+16.0]$, $[+8.0,+20.9]$, and $[+12.5,+26.8]$). The 2048 ceiling does not imply equal delivered content: S1 uses 1,572 tokens versus Mem0’s 2,043. Mem0 extracts denser facts using an additional LLM process; matching token ceilings therefore does not isolate the causal effect of memory representation. The matched-ceiling Mem0 comparison does not include expanded top-100 S1 or 4096/8192-token configurations.

> Primary-judge accuracy on stratum A (fully ingested Mem0 histories): LongMemEval $n=73$, LoCoMo $n=200$. Identical question IDs within each dataset. Native Mem0 and S5 have no explicit history-token ceiling. This original table is unchanged.

|  | LongMemEval ($n{=}73$) | LoCoMo ($n{=}200$) |  |  |  |  |
|---|---|---|---|---|---|---|
| System | 512 | 1024 | 2048 | 512 | 1024 | 2048 |
| S0 Hybrid (BM25+dense, RRF) | .630 | .699 | .808 | .460 | .560 | .655 |
| S2 G1-50 + zero-shot MiniLM | .781 | .808 | .877 | .580 | .600 | .600 |
| S1 G1-50 + FT5 (frozen) | .849 | .877 | .904 | .570 | .590 | .600 |
| Mem0 budgeted (M1-B) | .767 | .808 | .863 | .680 | .740 | .790 |
| No token budget (one value per dataset) |  |  |  |  |  |  |
| S5 Full context (entire history) | .795 | .830 |  |  |  |  |
| Mem0 native (M1-A; all returned facts) | .877 | .845 |  |  |  |  |
| Mem0 native, chronological (M1-A-chrono) | .918 | .840 |  |  |  |  |

Native Mem0 obtains 84.5% on LoCoMo versus S5’s 83.0% ($+1.5$ pp; clustered CI $[-3.9,+7.6]$); budgeted Mem0 remains below S5 at 512 and 1024 tokens. The LongMemEval native-Mem0–S5 result is judge-sensitive (Appendix G). Azure filtering prevented ingestion of 1,355 chunks across 11 LongMemEval histories. At 512 tokens, deployment-inclusive Mem0 accuracy is 67.9% versus S1’s 85.7%, characterizing this deployment, not fully ingested Mem0 retrieval. Appendix G reports all strata and a descriptive sensitivity bound.

#### Estimated API expenditure.

On LongMemEval ($n=84$), S1@512 costs approximately $0.0044 per answer compared with $0.3762 for S5. On LoCoMo, S1-ext@8192 costs $0.0396 against S5’s $0.0863. These comparisons have different accuracy trade-offs. Mem0 introduces a separate estimated extraction charge: $143.41 for the 73 fully ingested LongMemEval states and $39.62 for ten LoCoMo conversation states. Observed reuse distributes the latter across 200 questions (approximately $0.20 per question in ingestion charges). Native Mem0 and budgeted Mem0 also incur answer-model charges. Appendix H reports the cost and token breakdown, local selection timings, and the limitations of remote latency measurements. For S2-ext, estimated answer-generation charges per question are $0.0176 and $0.0329 on LongMemEval at 4096 and 8192 tokens, and $0.0222 and $0.0395 on LoCoMo, respectively
(Table A5). These estimates exclude judging and local computation.

## Discussion and Limitations

#### Interpretation.

Candidate expansion at a fixed ceiling improved LoCoMo accuracy, but also changed realized token usage and context composition. At larger budgets, the original S1-ext–S0-ext comparison improved evidence coverage without an established answer-accuracy advantage. The new S2-ext control shows that this conclusion should not be generalized to every reranking strategy: zero-shot reranking had positive paired accuracy intervals excluding zero in two of four exploratory conditions. These distinctions reinforce that retrieval metrics cannot substitute for answer-level evaluation (Appendices E and F).

#### Fine-tuning and the pretrained control.

The pretrained cross-encoder requires no task-specific fine-tuning and has no lower observed answer accuracy than FT5 in any evaluated shared-pool extended-budget condition. The two observed S1-ext–S2-ext accuracy differences with intervals excluding zero favor the pretrained model. This is a practical reason to treat zero-shot reranking as the simpler default within the tested conditions, not a demonstration that fine-tuning is generally harmful, or that the pretrained model has lower end-to-end cost or latency. The matching annotated-evidence coverage values do not establish that the two systems selected identical context or that answerer variability caused the discrepancies.

#### Extracted-memory trade-offs.

Relative to fixed-pool S1, budgeted Mem0 achieves higher accuracy on LoCoMo but lower point estimates on fully ingested LongMemEval; ingestion failures also affect the deployment-inclusive comparison. Equal token ceilings do not equalize information density, realized tokens, extraction effort, or provenance across original-turn retrieval and extracted-memory systems.

#### Limitations.

The study uses two constructed conversational benchmarks, including only ten independent LoCoMo conversations, and does not establish generalization to naturally occurring user interactions. Exploratory analyses reuse evaluated questions and report unadjusted intervals; internally prespecified LoCoMo inference resamples questions rather than conversations. Extended pool sizes depend on dataset-level test-history statistics, and cross-budget comparisons also change candidate counts. Mem0 was not evaluated beyond 2048 tokens; S2-ext now evaluates pretrained reranking at 4096/8192, but only using the existing shared-pool conditions. The new control has one answer per question–condition cell, no additional secondary-judge or human adjudication, and only ten LoCoMo clusters. Other limitations include one answerer, a reconstructed correctness rubric, incomplete Mem0 ingestion, annotations that may omit alternate support, and costs excluding local operations. The fixed-budget expansion does not isolate the separate causal effects of pool availability, context length, and composition. Appendix I documents reproducibility controls and further limits.

## Conclusion

We evaluated conversational memory retrieval under history-token ceilings from 512 to 8192. The internally prespecified evaluations support the accuracy benefits of the combined retrieval configuration at 512 tokens, without establishing an additional benefit from supervised fine-tuning over zero-shot reranking. A post hoc candidate-expansion experiment at a fixed token ceiling improved LoCoMo accuracy. At 4096 and 8192 tokens, the original fine-tuned comparison improved evidence coverage without establishing an accuracy gain, whereas a post-review zero-shot control improved accuracy in two exploratory paired contrasts. Fine-tuned reranking did not show an observed answer-accuracy advantage over zero-shot reranking in any of the new conditions. Comparisons with full context and extracted memory reveal different accuracy–cost trade-offs across benchmarks. These results motivate jointly evaluating candidate availability, selected evidence, realized token usage, and downstream answers.

## Appendix A: Formal Definitions

Let $d_{q}$ denote the temporal cutoff for question $q$ and $H_{q}=\{t_{1},\ldots,t_{n}\}$ the historical turns eligible under the benchmark’s temporal rules. The question distribution is $\mathcal{Q}$. Equation 2 maximizes expected binary correctness subject to Eq. 1 for every question. The selection procedure approximates this objective using relevance scores rather than directly optimizing answer correctness.

For example, retaining three of four annotated supporting turns gives evidence recall $0.75$ and complete coverage zero. Candidate evidence recall applies the recall definition to $C_{N}(q)$ rather than $S_{q}$. The bound in Eq. 4 follows from $S_{q}\subseteq C_{N}(q)$; it is an upper bound on complete annotated-evidence coverage, not on answer accuracy.

#### Memory representations.

Original-turn retrieval selects $S_{q}\subseteq H_{q}$. Extracted-memory retrieval constructs $M_{q}=\operatorname{Extract}(H_{q})$ and selects a subset $S_{q}^{M}\subseteq M_{q}$ of memory facts. The budgeted configuration satisfies

$$
\sum_{m\in S_{q}^{M}}\tau(m)\leq B.
$$    (A1)

Full-context answering supplies $S_{q}^{\mathrm{S5}}=H_{q}$ without a history-token ceiling. The representation and amount of evidence can both differ between strategies.

#### Realized usage and cost.

For a budgeted policy $\pi$, let

$$
U_{\pi}(q,B)=\sum_{x\in S_{q}^{\pi}}\tau(x)\leq B,
$$    (A2)

where $x$ denotes either an original turn or extracted fact. Budget utilization is $U_{\pi}(q,B)/B$. API-billed input tokens also include question text, system instructions, and context serialization. We use these measurements separately. For a memory state reused across $k$ questions, an illustrative API cost per question is

$$
C_{\mathrm{API}}(k)=C_{\mathrm{answer}}+\frac{C_{\mathrm{ingest}}}{k}.
$$    (A3)

Here $C_{\mathrm{answer}}$ denotes estimated mean answer-generation API cost per question, and $C_{\mathrm{ingest}}$ the estimated memory-construction API cost per state. This accounting excludes unpriced system components (Appendix H).

## Appendix B: Implementation and Candidate Sizing

#### Hybrid retrieval and reranking

For each question, we combine BM25 lexical ranking and normalized `all-MiniLM-L6-v2` semantic representations using Reciprocal Rank Fusion:

$$
s_{\mathrm{RRF}}(t_{i})=\frac{1}{60+r_{b}(t_{i})}+\frac{1}{60+r_{d}(t_{i})},
$$    (A4)

where $r_{b}$ and $r_{d}$ denote lexical and dense ranks, respectively. The top-$N$ candidate set $C_{N}(q)$ consists of at most $N$ eligible turns with the highest fused relevance scores. S0 selects from the full hybrid ranking without a cross-encoder. S1 and S2 select from top-50, whereas S3 uses the smaller hybrid-derived G0 pool (approximately 24 turns). S4 forces annotated evidence first and then fills remaining space with recent turns. It is a reference, not a deployable retrieval system or a mathematically optimal oracle.

We use `cross-encoder/ms-marco-MiniLM-L-6-v2`. For supervised scoring, each input contains the question, followed by the turn’s role, session date, and text; truncation limits the input to 256 tokens. We train with weighted binary cross-entropy on positive gold-evidence turns and negative candidate turns; the positive weight derives from the training negative-to-positive ratio. The training set contains 158 LongMemEval questions. We use AdamW, learning rate $5\times 10^{-5}$, two epochs, batch size 16, weight decay 0.01, and independent seeds 1–5. FT5 averages logits:

$$
\bar{z}(q,t_{i})=\frac{1}{5}\sum_{s=1}^{5}z_{s}(q,t_{i}).
$$    (A5)

The zero-shot configuration uses the pretrained cross-encoder without task-specific fine-tuning. We reuse the trained checkpoints on LoCoMo. Greedy selection skips turns that do not fit into the remaining history-content allowance and continues through the ranking. It does not split turns. Reranker ties favor newer turns; the final selected context is ordered chronologically. The history-content tokenizer is `cl100k_base`.

### Budget-aware candidate-pool sizing

Let $H_{q}^{\tau}=\sum_{t\in H_{q}}\tau(t)$. For selection in hybrid order from the top-$N$ pool, define

$$
f_{N}(q,B)=\frac{U_{\mathrm{S0\text{-}ext}}(q,B;N)}{\min(B,H_{q}^{\tau})}.
$$    (A6)

For each dataset and extended ceiling, consider $N\in\{50,100,200,300,400,600,800\}$, capped by eligible turn count. Select the smallest count satisfying both

$$
\mathbb{E}_{q}[f_{N}(q,B)]\geq 0.95,\qquad\Pr_{q}(f_{N}(q,B)<0.90)\leq 0.10.
$$    (A7)

If none satisfies both criteria, retain the largest available pool. The rule uses turn lengths and hybrid rankings, not gold evidence or answer correctness. The selected counts are in Table A1. S0-ext, S1-ext, and the post-review S2-ext control use the same pool for each question. The fixed-budget LoCoMo comparison instead holds $B=2048$ and varies S1’s pool from 50 to 100.

> Selected shared candidate-pool sizes at extended history-token ceilings.

| Dataset | 4096 | 8192 |
|---|---|---|
| LongMemEval | 50 | 100 |
| LoCoMo | 200 | 300 |

### Extracted memory and full context

Mem0 OSS version 2.2.1 uses its native additive extraction workflow with GPT-5.4-mini through Azure. We retain the extraction prompt with session-date hints in custom instructions and metadata. LongMemEval ingestion uses user–assistant pairs; LoCoMo uses the conversation-turn granularity of the evaluated implementation. Each isolated LongMemEval memory state corresponds to one question; each LoCoMo state corresponds to one conversation. Only temporally eligible historical content is supplied. The local store uses embedded Qdrant, MiniLM embeddings and BM25. Native hybrid retrieval returns up to 200 facts (score threshold 0.1) without additional reranking.

M1-A supplies all returned facts in native retrieval order; M1-A-chrono reorders those same facts chronologically to test presentation-order sensitivity. Neither imposes an explicit history-token ceiling. M1-B visits facts in native order, includes a whole fact only if it fits, and uses ceilings of 512, 1024 and 2048 tokens. These results characterize the configured OSS implementation rather than every feature of the managed platform. S5 supplies the complete eligible history without truncation, summarization, reranking or memory construction. All configurations share the answerer and judging framework.

## Appendix C: Datasets, Evaluation Protocol, and Experimental Status

#### LongMemEval.

We use the cleaned LongMemEval-S benchmark with question-level splits. The held-out sample contains 84 eligible questions from 100: six abstention/no-evidence questions and ten with supporting evidence after the temporal cutoff are excluded. Question types include single-session information, multi-session reasoning, temporal reasoning, knowledge updates, and preferences. The retrieved context is gold-free except for S4. The isolation audit finds no shared training/test session identifiers; 16 of 178 test gold-evidence turns have exact-text duplicates in training histories, only as non-pool negatives in training. These findings do not establish complete textual disjointness.

#### LoCoMo.

The selected 200 questions come from ten conversations: 70 single-hop, 55 multi-hop, 55 temporal, and 20 open-domain questions. We exclude the adversarial category and questions without usable evidence mappings. We fix question identifiers and the retrieval contexts for the internally prespecified experiment before answer evaluation; the transfer evaluation uses the LongMemEval-trained scorer without changing weights or retrieval configuration. The exploratory studies vary candidate counts without retraining. The 200 questions are not 200 independent conversations.

#### Answerer-selection pilot.

We selected the frozen answerer using a development-only pilot comprising 50 stratified questions from the 150-question LongMemEval development split, with no overlap with the held-out test set. Claude Sonnet 4.6 and GPT-5.4-mini each generated three independent, uncached answers per question (150 successful calls per model). Both received the same full-history context and answer prompt, with a 500-token output limit. Sonnet used temperature zero; the GPT-5.4-mini endpoint did not support temperature control. Claude Opus 5.5 evaluated answers against reference answers using a fixed judging prompt. Sonnet achieved 82.7% accuracy (124/150) versus 65.3% (98/150) for GPT-5.4-mini. The paired difference (GPT-5.4-mini minus Sonnet) was $-17.3$ pp (95% question-clustered bootstrap CI $[-30.0,-4.7]$), resampling 50 questions while retaining their three repetitions together. A post hoc correction to judge-output parsing reprocessed 36 stored judgments without additional judge calls. Duplicate and superseded records were resolved to one canonical judgment per answer; no conflicting non-null verdicts remained. The pilot used model-based judging without human adjudication. Its full-history inputs could include sessions after the question date, unlike the temporally eligible histories in the held-out evaluations. Consequently, pilot accuracy is not directly comparable with the main retrieval results.

#### Protocol provenance.

The E4 and LoCoMo primary hypotheses, decision criteria, bootstrap procedures, and missing-result rules were internally prespecified in version-controlled configurations. The corresponding commits precede the stored test-result artifacts, with manifests preserving code, prompt, and checkpoint provenance. This constitutes an internal protocol freeze, not external preregistration. Individual first-answer timestamps were not recorded, limiting independent verification of the execution chronology.

#### Answer generation and evaluation.

Claude Sonnet 4.6 (temperature 0) receives the question and selected context. Claude Opus 5.5 produces a binary judgment relative to the benchmark reference using a fixed reconstructed LongMemEval-style rubric adapted to question categories. GPT-5.5 provides secondary judgments for selected comparisons only. Judge agreement is not independent evidence of human correctness, and absolute scores should not be directly equated with official benchmark leaderboard scores. We calculate mean answer accuracy as $\operatorname{Acc}=n^{-1}\sum_{j=1}^{n}r(q_{j},S_{q_{j}})$. We compare paired answers using percentile bootstrap 95% intervals with 10,000 resamples; the internally prespecified downstream analyses retain question-level inference and Holm correction for designated secondary hypotheses. Exploratory LoCoMo intervals resample conversations, retaining question-level results in the underlying analysis records. Exploratory intervals are unadjusted; inclusion of zero does not establish equivalence or non-inferiority.

#### Experimental status.

The original research questions are grouped in the main text without altering internally prespecified comparisons: the earlier RQ1–RQ3 correspond to main RQ1; earlier RQ4 to main RQ2; and earlier RQ5–RQ6 to main RQ3. E1 studies evidence versus answer-utility supervision; its repeat-set completion is post hoc. E2 studies training objectives, backbones, and input representations on development data. E3 studies candidate expansion and alternatives on non-test data. E4 and LoCoMo are internally prespecified answer-level tests at 512–2048 tokens; the primary S1–S0 comparison is at 512. The S5/Mem0 comparisons, both original budget/pool extensions, and the separate post-review S2-ext control are post hoc on previously evaluated question sets. Their specifications and candidate-sizing decisions are fixed before the corresponding new answers, not before the original test outcomes were viewed.

## Appendix D: Development Experiments

#### E1: Supervision.

Utility positives were sparse (approximately 2–4%). The original reliability sample confirmed 36 of 37 positive labels by majority of repeated evaluations. A post hoc completion of the defined repeat subset yielded combined counts of 105/110 confirmed positives (95.5%) and 10/246 nonzero zero-label controls (4.1%). Reliability did not establish incremental utility: the average-precision contrast was $+0.023$ (CI $[-0.017,+0.089]$; $n=17$), and the downstream accuracy contrast was $-0.019$ (CI $[-0.057,0.000]$; $n=53$). We therefore use gold-evidence supervision. This does not establish that answer-utility supervision is ineffective in other settings.

#### E2: Reranking a fixed candidate pool.

On 130 development questions with the approximately 24-turn pool, hybrid recall/complete coverage at 512 tokens was 0.698/0.592, zero-shot 0.787/0.723, and gold-supervised pointwise reranking 0.846/0.788. Fine-tuned minus hybrid recall was $+0.148$ (CI $[+0.099,+0.200]$); fine-tuned minus zero-shot recall was $+0.059$ (CI $[+0.027,+0.097]$). Pairwise and listwise variants reached recall 0.834 and 0.841. These comparisons informed the choice of pointwise training. Of 39 residual evidence misses, 29 were outside the candidate pool, motivating separate candidate-generation analysis.

#### E3: Candidate generation.

Across 329 non-test questions, candidate recall rose from 0.907 to 0.974 and 0.986 with flat expansion to 50 and 100 candidates. Session-aware and complementary generators did not reliably improve over flat expansion; the proposed full generator was below the flat top-50 generator by 0.008 (CI $[-0.013,-0.003]$). The restored five-seed ensemble was evaluated on a distinct 170-question development/isolated-validation population. Table A2 shows candidate recall and final evidence recall/coverage separately. Expanding G0 to G1-50 improved recall at 512 from 0.843 to 0.890 (difference 0.048, CI $[0.022,0.078]$) and complete coverage from 0.776 to 0.824 (difference 0.047, CI $[0.012,0.088]$). Increasing to 100 added 0.006 recall (CI $[0.000,0.014]$) with greater scoring cost; the decision rule selected G1-50. The two populations in these analyses are distinct and their candidate-recall estimates should not be conflated.

> Candidate expansion with the restored fine-tuned ensemble ($n=170$). Hybrid-fill, zero-shot, and FT5 columns give evidence recall at 512 tokens; “FT5 full cov.” is complete annotated-evidence coverage. These are development-stage measurements, not the untouched E4 answer test.

| Candidates | Cand. recall | Hybrid fill | Zero-shot | FT5 | FT5 full cov. |
|---|---|---|---|---|---|
| G0 ($\approx$24, hybrid-derived) | .905 | .706 | .798 | .843 | .776 |
| G1-50 (flat hybrid top-50) | .958 | .706 | .818 | .890 | .824 |
| G1-100 | .967 | .706 | .819 | .896 | .841 |

#### Invalid stress arm.

A separate hard-negative stress experiment failed its prespecified validity criterion because residual supporting content remained among the distractors. The study makes no robustness claim from this arm.

## Appendix E: Prespecified Answer-Level Evaluations

Tables A3 and A4 report the internally prespecified retrieval configurations separately from the extension configurations. Figure A1 shows original paired intervals and the new exploratory S2-ext contrasts together.

> Prespecified LongMemEval ($n=84$): answer accuracy / annotated evidence recall / complete coverage at each history-token ceiling. S4 is an oracle-assisted reference.

| System | 512 | 1024 | 2048 |
|---|---|---|---|
| S0 | .631/.714/.619 | .738/.807/.702 | .833/.874/.774 |
| S2 | .774/.815/.738 | .810/.888/.810 | .857/.936/.881 |
| S3 | .762/.857/.774 | .821/.898/.821 | .845/.910/.833 |
| S1 | .857/.900/.845 | .869/.960/.917 | .905/.971/.929 |
| S4 | .917/.988/.988 | .929/1.00/1.00 | .940/1.00/1.00 |

> Prespecified LoCoMo ($n=200$, ten conversations): answer accuracy / annotated evidence recall.

| System | 512 | 1024 | 2048 |
|---|---|---|---|
| S0 | .460/.445 | .560/.570 | .655/.686 |
| S2 | .580/.604 | .600/.626 | .600/.644 |
| S1 | .570/.599 | .590/.637 | .600/.644 |

#### LongMemEval secondary contrasts.

With question-level inference, the S1–S0 contrast at 1024 is $+13.1$ pp (CI $[+3.6,+22.6]$, Holm-adjusted $p=0.015$), versus $+7.1$ pp at 2048 (CI $[-1.2,+15.5]$, $p=0.119$). S1–S3@512 is $+9.5$ pp (CI $[+3.6,+16.7]$, $p=0.002$); S1–S2@512 is $+8.3$ pp (CI $[0.0,+16.7]$, $p=0.119$). S1@512 numerically exceeds S0@2048 (85.7% versus 83.3%), but the exploratory paired interval includes zero. Descriptive 512-token S1–S0 gains are largest for multi-session questions ($+50.0$ pp, $n=24$) and temporal questions ($+26.7$ pp, $n=15$); the single-session-assistant subset decreases by 9.1 pp ($n=11$). Pooled S0/S1 answer accuracy at 512 is 93.5% with complete annotated coverage versus 22.2% without. These are descriptive associations. GPT-5.5 agrees on 98.8% of 168 S0/S1@512 answers ($\kappa=0.968$) and yields a difference of $+20.2$ pp (CI $[+10.7,+31.0]$).

#### LoCoMo secondary contrasts.

The internally prespecified S1–S2@512 difference is $-1.0$ pp (question-level CI $[-5.0,+3.0]$, Holm-adjusted $p=0.716$); S1–S0@1024 is $+3.0$ pp (CI $[-1.0,+7.0]$, $p=0.378$). At 2048, S1–S0 is $-5.5$ pp (CI $[-10.0,-1.5]$, $p=0.027$). At 512, recall increases from 0.445 to 0.599 and complete coverage from 0.385 to 0.515 for S0 to S1. The internally prespecified inference is preserved rather than replaced by subsequent clustered intervals.

> **Selected paired answer-accuracy differences (pp). Points denote the first system minus the second; bars denote paired 95% percentile bootstrap intervals. (q): question-level; (c): conversation-clustered. Shaded rows distinguish the new S2-ext extension from original comparisons. LongMemEval contrasts use $n=84$ except the Mem0 contrasts ($n=73$, fully ingested); LoCoMo uses 200 questions from ten conversations. Displayed intervals are not multiplicity-adjusted; internally prespecified Holm-adjusted tests are reported separately. The newly added S2-ext comparisons are post-review and exploratory.**

## Appendix F: Fixed-Budget Expansion and Extended Budgets

#### Fixed-budget expansion.

On the same 200 LoCoMo questions, top-100 S1@2048 improves candidate recall from 0.644 to 0.741 and final recall from 0.644 to 0.722 relative to top-50. Conversation-clustered recall and complete-coverage contrasts are $+7.8$ pp (CI $[+4.7,+10.8]$) and $+7.0$ pp (CI $[+3.6,+10.6]$). Relative to S0, the top-100 configuration has recall $+3.6$ pp (CI $[+1.3,+6.2]$) and coverage $+3.5$ pp (CI $[+1.0,+6.4]$). Accuracy improves by $+6.0$ pp (CI $[+2.0,+11.1]$) relative to top-50 and differs by $+0.5$ pp (CI $[-2.8,+4.7]$) from S0. The corresponding clustered reference contrast for top-50 versus S0 is $-5.5$ pp (CI $[-9.4,-2.4]$); this is distinct from the prespecified question-level interval. Mean billed input increases from 3,024 to 3,758 tokens (S0: 3,793). The fraction of questions below 90% budget utilization decreases from 81% to zero. The temporal subset ($n=55$) decreases by 3.6 pp, so the improvement is not uniform. These category splits are descriptive.

#### Extended-budget comparisons.

Table A5 reports selection and answer metrics for the original systems and the available S2-ext results. The same pool is available to S0-ext, S1-ext, and post-review S2-ext at each ceiling. The top-50 pool would fill only 38.5% of LoCoMo’s 4096-token ceiling on average; top-100 fills 80.2%. At 8192, top-200 fills 83.7%, motivating the top-300 choice. The chosen configurations achieve approximately 99–100% mean utilization. On LongMemEval at 4096 and 8192, S1-ext–S0-ext recall differences are $+7.7$ and $+5.3$ pp and complete-coverage differences are $+10.7$ and $+8.3$ pp. On LoCoMo, the corresponding recall differences are $+5.2$ and $+4.2$ pp and coverage differences $+6.0$ and $+7.0$ pp. Their paired intervals exclude zero. In contrast, all four original S1-ext–S0-ext answer-accuracy intervals include or reach zero (main text). The separate post-review S2-ext comparisons are in Tables 4 and 5. At 8192 on LoCoMo, the available pool of 300 turns is close to the approximately 265 turns retained by the selector, restricting the room for ranking differences. S0-ext is not identical to S0 over the full hybrid ranking: the selected sets match for only 13–68% of questions across the four conditions. Cross-ceiling comparisons therefore do not isolate a token-budget effect.

> Exploratory extended-budget results. Accuracy, annotated-evidence recall, complete annotated-evidence coverage, and candidate-pool evidence recall are proportions. History-content tokens and billed input/output tokens are per-question means. Costs are estimated answer-generation API charges per question in USD; judging, local compute, and other operational costs are excluded. S0-ext, S1-ext, and S2-ext use the same candidate pool within each dataset and budget. The S2-ext control is exploratory.

| Dataset | Budget ($N$) | System | Acc. | Recall | Coverage | Pool recall | Util. | History | Billed in/out | $/q |
|---|---|---|---|---|---|---|---|---|---|---|
| LME ($n=84$) | 4096 (50) | S0-ext | .821 | .895 | .821 | .971 | 99.8% | 4,088 | 5,254/122 | .0176 |
|  |  | S1-ext | .893 | .971 | .929 | .971 | 98.9% | 4,050 | 5,421/124 | .0181 |
|  |  | S2-ext | .893 | .971 | .929 | .971 | 99.7% | 4,083 | 5,241/124 | .0176 |
|  | 8192 (100) | S0-ext | .810 | .935 | .881 | .988 | 99.9% | 8,187 | 10,374/123 | .0330 |
|  |  | S1-ext | .857 | .988 | .964 | .988 | 99.5% | 8,147 | 10,760/120 | .0341 |
|  |  | S2-ext | .929 | .988 | .964 | .988 | 99.9% | 8,184 | 10,382/119 | .0329 |
| LoCoMo ($n=200$) | 4096 (200) | S0-ext | .725 | .778 | .680 | .850 | 99.9% | 4,093 | 6,754/122 | .0221 |
|  |  | S1-ext | .745 | .830 | .740 | .850 | 99.9% | 4,093 | 6,736/126 | .0221 |
|  |  | S2-ext | .780 | .833 | .740 | .850 | 99.9% | 4,093 | 6,757/129 | .0222 |
|  | 8192 (300) | S0-ext | .820 | .884 | .800 | .927 | 100.0% | 8,189 | 12,460/130 | .0393 |
|  |  | S1-ext | .820 | .926 | .870 | .927 | 99.9% | 8,188 | 12,518/133 | .0396 |
|  |  | S2-ext | .820 | .925 | .870 | .927 | 100.0% | 8,188 | 12,501/133 | .0395 |

#### Post-review zero-shot control.

S2-ext extends the frozen pretrained zero-shot scorer to the same candidate pools and repeats the same selection and answer protocol. Table A5 reports selection, token-use, and cost metrics for all three strategies. S2-ext annotated-evidence recall is 0.971/0.988 on LongMemEval and 0.833/0.925
on LoCoMo at 4096/8192 tokens, respectively. All comparisons remain exploratory and reuse the original question sets.

#### Coverage and answers.

Pooling original S0-ext/S1-ext answer cells, accuracy with versus without complete annotated coverage is 91.8% versus 42.9% on LongMemEval at 4096, and 87.7% versus 30.8% at 8192. On LoCoMo the corresponding pairs are 89.4% versus 34.5% and 87.1% versus 56.1%. These conditional rates are observational, not effects of intervening on coverage. At 8192 on LoCoMo, incomplete-coverage cells have higher observed accuracy than at 4096, but the analyses vary context size and candidate availability.

## Appendix G: Full-Context and Mem0 Comparisons

#### Full context.

At 2048 history tokens, LongMemEval S1–S5 is $+9.5$ pp (CI $[+2.4,+16.7]$, exploratory); at 4096 and 8192, S1-ext–S5 is $+8.3$ pp (CI $[+2.4,+15.5]$) and $+4.8$ pp (CI $[-2.4,+11.9]$). These configurations use approximately 95.7% and 91.4% fewer billed input tokens at 4096 and 8192, respectively. On LoCoMo S1@2048 trails S5 by 23.0 pp; S1-ext@4096 trails by 8.5 pp (clustered CI $[-13.6,-2.7]$). At 8192, the difference is $-1.0$ pp (CI $[-4.1,+2.1]$). At 512 on LoCoMo, the 103 questions with complete S1 evidence yield S1/S5 accuracy 89.3%/91.3%, while the other 97 yield 22.7%/74.2%. Of 58 questions incorrect under S1 but correct under S5, 52 lack complete S1 coverage. This association does not identify a unique causal mechanism.

#### Fully ingested Mem0 evaluation (stratum A).

All systems use the same 73 LongMemEval and 200 LoCoMo questions, as reported in Table 6. Figure A2 shows the budgeted configurations only. Native configurations are evaluated at actual context lengths. LongMemEval M1-B–S1 at 512, 1024 and 2048 is $-8.2$ pp (CI $[-17.8,+1.4]$), $-6.8$ pp (CI $[-15.1,0.0]$), and $-4.1$ pp (CI $[-11.0,+1.4]$). The 1024 interval ends exactly at zero; none establishes a strictly nonzero difference. The LoCoMo contrasts favor M1-B at all three ceilings for the fixed-pool S1 configuration; the 2048 comparison has unequal realized history usage. S5 remains above budgeted Mem0 at 512 and 1024 on LoCoMo (Mem0–S5 differences $-15.0$ and $-9.0$ pp, clustered intervals below zero). Native Mem0 achieves 87.7% on LongMemEval versus S5’s 79.5%; the primary-judge difference is $+8.2$ pp (CI $[-1.4,+17.8]$). GPT-5.5 instead yields $+11.0$ pp (CI $[+1.4,+20.5]$), so this comparison is judge-sensitive. On LoCoMo, native Mem0 achieves 84.5% versus S5 at 83.0% ($+1.5$ pp; clustered CI $[-3.9,+7.6]$). Native chronological presentation retains the same retrieved facts, with point accuracies of 91.8% on LongMemEval and 84.0% on LoCoMo. These comparisons do not establish a general ranking of memory architectures.

> **Budgeted-system accuracy at identical history-content ceilings. Fully ingested stratum A: LongMemEval $n=73$ and LoCoMo $n=200$. Only the 512/1024/2048 fixed-pool configurations appear. Curves show point accuracies; Figure A1 reports selected paired intervals. Equal ceilings need not imply equal realized content (Figure A3). Table 6 also reports native Mem0 and S5.**

#### Ingestion failures and population selection.

Azure filtering rejected 1,355 historical chunks across eleven LongMemEval histories; none of the LoCoMo histories was affected. Across these eleven questions (stratum B), each of the five Mem0 configurations answers one correctly while S1@512 answers ten correctly. Five affected questions concern temporal reasoning, compared with fifteen of all 84. Filtering may correlate with question content, type, or difficulty; this is not a random exclusion and the observed failures do not establish Mem0 ranking failures. In deployment-inclusive stratum C (all 84 LongMemEval and all 200 LoCoMo questions), M1-B@512 obtains 67.9% versus S1 at 85.7% on LongMemEval ($-17.9$ pp; CI $[-28.6,-7.1]$). If all eleven missing-ingestion outcomes became correct while the 73 fully ingested outcomes remained fixed, M1-B@512 could reach at most 79.8% on the full 84, against S1’s 85.7%. This is a descriptive best-case bound conditional on the observed 73 outcomes, not a confidence bound, estimated recovery outcome, or superiority test.

## Appendix H: Token Usage, API Costs, and Latency

#### Actual history versus budget ceiling.

Figure A3 contrasts actual mean history-content tokens at 2048. In stratum A LongMemEval, S1 uses 2,028 tokens and budgeted Mem0 uses 2,034. On LoCoMo fixed-pool S1 and S2 use approximately 1,572, versus S0 at 2,047 and budgeted Mem0 at 2,043. The top-100 S1 uses 2,045. Thus the nominal ceiling is not a realized-content match. The extension configurations’ utilization is in Table A5.

> **Realized token utilization at the 2048-token history-content ceiling. Stratum A: LongMemEval $n=73$, LoCoMo $n=200$. Hatched bar: exploratory LoCoMo top-100 S1; original S1/S2 use top-50. The dashed line indicates the ceiling. Labels show mean history-content tokens and percentages of the ceiling, not billed input tokens.**

#### Estimated billable API costs.

Answer API charges use common list-price rates of $3 per million input and $15 per million output tokens. Mem0 extraction uses estimated prices of $0.75 and $4.50 per million input and output tokens. We separate query-time charges from the observed allocation of upfront construction costs under Eq. A3. On all 84 LongMemEval questions, S1@512 requires 868 mean billed input tokens and $0.0044 per answer versus S5 at 124,860 tokens and $0.3762 (99.3% fewer billed input tokens and 98.8% lower estimated answer-API charges). On LoCoMo S1@512 costs approximately $0.0051 versus S5 at $0.0863, but at lower accuracy. At LongMemEval 4096/8192 tokens, S1-ext uses 5,421/10,760 billed input tokens without an observed accuracy increase over S1@2048. On LoCoMo S1-ext@8192 uses 12,518 billed input tokens versus S5’s 28,130, costing $0.0396 versus $0.0863. The changes in LoCoMo budget and accuracy involve both candidate availability and token ceilings.

> **Estimated billable API costs on stratum A. “Billed in” denotes mean answerer input tokens per question; “$/q” denotes query-time answer-API cost. The one-time Mem0 ingestion cost appears as its observed per-question allocation. Local embedding, indexing, reranking, fine-tuning, storage, hardware, engineering and judge costs are excluded; provider invoices were not independently reconciled.**

|  | LongMemEval | LoCoMo | Ingestion, |  |  |
|---|---|---|---|---|---|
|  | billed in | $/q | billed in | $/q | $/q (LME / LoCoMo) |
| S1 @512 (frozen) | 867 | 0.0045 | 1,144 | 0.0051 | – |
| Mem0 budgeted @512 | 860 | 0.0043 | 859 | 0.0043 | 1.96 / 0.20 |
| Mem0 native (M1-A) | 10,986 | 0.0348 | 11,145 | 0.0355 | 1.96 / 0.20 |
| S5 full context | 125,405 | 0.3780 | 28,130 | 0.0863 | – |

Table A6 restricts baselines to stratum A, unlike the full-84 LongMemEval comparisons above. Mem0 extraction costs an estimated $143.41 for 73 LongMemEval states ($1.965 per state; one question per state) and $39.62 for ten LoCoMo states ($3.962 per conversation; about 20 evaluated questions per state). M1-B@512 answer charges are about $0.0043 per question; including observed allocated ingestion gives approximately $1.969 per LongMemEval question and $0.202 per LoCoMo question. Further reuse changes that allocation. These are not total-system expenditure estimates or invoice reconciliation.

#### Latency.

On the recorded Apple-MPS configuration with cached embeddings, S1 median local selection is approximately 548 ms versus 27 ms for S0. Remote latencies arise from separate executions with different caching, concurrency and service conditions. For example, the 30.84-second LoCoMo S2@2048 median uses only three uncached calls; 197/200 answers are cached. The study makes no comparative end-to-end latency claim.

## Appendix I: Reproducibility, Limitations, and Future Work

#### Integrity controls.

We preserve question identifiers, checkpoints, prompts and evaluation configurations across applicable comparisons, reuse existing answers where appropriate, and check context reproduction, question coverage, answer completeness and consistency with preserved records. The extended-budget evaluation reproduces all 1,704 original S0/S1 context hashes. Both extensions preserve the earlier experimental artifacts by hash. The extended-budget run includes 1,136 answer cells with one unparsed judge response; its text begins “No.” and the frozen missing-result rule counts it incorrect. The fixed-budget expansion has 200 judged cells with no failed or unparsed items. The separate post-review S2-ext run reports all 568 answer cells complete, with no failed or unparsed verdicts, 567 new calls, and one exact-context reuse. The S0-ext/S1-ext configurations and recorded comparisons were not modified. The S2-ext integrity checks found no token-ceiling
violations, temporal-eligibility violations, or
failed or unparsed answer evaluations. We do not claim independent confirmatory evidence from either extension because their questions and prior outcomes were already examined.

#### Limits of inference.

We exclude specified abstention and evidence-ineligible cases and evaluate questions from only two benchmarks, including ten independent LoCoMo conversations. The internally prespecified LoCoMo analysis uses question-level inference and the exploratory analyses use conversation-level bootstrap; the small number of clusters limits inference. The model-based rubric, single answerer, and partial secondary judging limit generalization across evaluators. The Mem0-native/full-context comparison on LongMemEval is judge-sensitive. The budget extensions, including S2-ext, lack secondary-judge evaluation. Evidence annotations may omit alternate sources. The extended pools use test-history length statistics (without answer outcomes or gold evidence), so their generalizability to new question distributions is untested. Mem0 is not tested at 4096/8192; a post-review extension evaluates zero-shot reranking at those ceilings using the same shared pools. The fixed-budget experiment varies candidate availability but does not isolate the contributions of realized length, coverage, and context composition. Cost and latency measurements exclude or fail to control several local and operational components.

#### Future work.

We plan to investigate question-specific candidate sizing and evidence sufficiency estimation without access to gold annotations; hybrid systems combining extracted facts and original turns; and selective use of full context. Independent evaluation is needed to establish whether these adaptations improve on the tested configurations. Other priorities are evaluation on more independent conversations, additional answerer and judge models, human adjudication of disagreements, full-system cost and standardized timing measurements, memory-state reuse, and recovery from failed ingestion.
