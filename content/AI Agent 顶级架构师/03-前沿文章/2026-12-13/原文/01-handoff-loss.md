# 原文存档｜What Gets Lost in a Handoff? Query Awareness and Information Reuse Across Questions

> 来源：arXiv 2612.16320　｜　日期：2026-12-10
> 原文链接：https://arxiv.org/abs/2612.16320
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Large Language Model agents increasingly collaborate on complex tasks by passing information through handoffs. To manage strict context limits, agents typically condense accumulated evidence into summaries before passing them downstream. However, this creates a fundamental tension: tailoring a summary to optimise for an immediate task may inadvertently discard broader context required for future, unanticipated tasks. We empirically investigate this reuse penalty by comparing query-aware and generic summaries on a dataset of full research papers paired with multiple information-seeking questions. Downstream agents are evaluated on their ability to answer both the immediate question and held-out questions using only the compressed handoffs. Our results reveal a persistent “held-out gap”: while query-aware summaries outperform generic summaries on the immediate question, they consistently underperform them on held-out questions. Crucially, simply increasing word budgets fails to close this gap, as tailored summaries inherently strip away evidence outside the current query’s scope. Extractive sentence selection narrows the gap but yields lower absolute performance. These findings expose a critical vulnerability in multi-agent architectures: optimising context for the present fundamentally degrades the robustness of the shared knowledge base for the future. Consequently, evaluating agent handoffs must move beyond measuring immediate utility to explicitly assessing the preservation of reusable information.

#### Keywords:

### 1 Introduction and Background

In multi-agent systems powered by Large Language Models (LLMs), complex tasks are often divided among multiple agents, each operating with isolated context. When these agents pass work to one another, transferring large amounts of accumulated context becomes a significant bottleneck. While handoffs can point to source files, as in the claude-handoff skill [12], reopening those files incurs additional time and token costs. To minimise the passed context size, a common approach is to write a handoff summary that condenses the evidence gathered so far [18]. This allows the next agent to continue from the summary alone, making the retained evidence immediately available. However, a summary that supports the immediate task may omit information needed for later questions.

One natural way to decide what information a handoff should preserve is to use the current question11
 1
 
 
 
 We use the terms question and query interchangeably throughout this work. the agent is dealing with as a guide. The summarizer will then prioritize the evidence needed to answer that question and omit material that appears less relevant. Query-biased snippets [14], query-focused summarization [16], question-aware prompt compression [6], and retrieval-augmented context compressors such as RECOMP [15] apply this principle by tailoring the retained information to the immediate query.

But a handoff may also need to support questions beyond the one that guided its creation (handoff reuse). Related work examines this reuse problem in other forms of compressed context. KVzip [7] shows that query-aware compression of a model’s key–value cache loses effectiveness when the cache is reused for later queries, while SCBench [9] evaluates long-context methods when one context serves several requests. Another approach is to compress information without access to any questions, whether the current question or those that may arise later, as in query-agnostic prompt compression [5, 8, 11, 17] and Chain of Summaries [2]. We examine how providing the current question during the creation of a natural-language handoff changes both its immediate usefulness for handling the current question and its value as evidence for other questions unknown at handoff.

To study this trade-off, we simulate a multi-agent workflow with the QASPER dataset [3], which pairs complete research papers with multiple information-seeking questions. For each paper, we designate one question as the current task to guide the creation of a query-aware handoff summary, while treating the paper’s remaining questions as future, held-out queries. We then compare these query-aware summaries against generic handoff summaries, which are generated without seeing any questions, under identical word budgets. Using QA-based evaluation [4], the answerer is evaluated on current and held-out questions using only the handoff summary. This experimental design allows us to quantify both a summary’s immediate usefulness as a handoff and its viability for reuse on unanticipated tasks.

Our findings reveal a persistent held-out gap: a measurable loss in future-question performance when summaries are biased toward an immediate query. While query-aware summaries predictably improve accuracy on the current question, they consistently underperform generic summaries on held-out questions. Our main contributions are: (1) we provide a controlled empirical study demonstrating this reuse penalty in LLM handoffs, showing that simply increasing the summary’s word budget disproportionately benefits generic summaries rather than closing the gap, (2) through evidence analysis, we isolate this deficit to the omission of passages outside the immediate query’s scope, and we verify that this gap persists across different answerer models and successive handoffs, (3) we explore extractive summarization (copying source sentences) as a potential mitigation, finding that while it narrows the held-out gap, it yields lower absolute performance than abstractive generation. Together, these results highlight a fundamental tension in multi-agent system design: optimising context for the present task degrades the robustness of the shared knowledge base for the future.

### 2 Experimental Methodology

Handoff Protocol. To evaluate how question awareness affects information reuse, we use two agent roles. The summarizer produces a handoff summary from the source paper. The answerer receives only this summary and one evaluation question (current or held-out), without access to the source paper. The generic summarizer receives only the paper, while the query-aware summarizer also receives the current question. Neither summarizer sees the held-out questions. For both summary generation and sentence selection, the generic and query-aware conditions receive the same instructions and maximum word limit, differing only in whether the current question is supplied.22
 2
 
 
 
 Code: https://github.com/FabioZheng/handoff-information-reuse

Data and Summarization Methods. Our main study uses 200 complete QASPER papers containing 780 answerable questions, with 3 to 6 per paper. Each question serves as the current question, while the remaining questions are held out. For each paper, budget and summarisation method, one generic summary is reused across all current questions, while a separate query-aware summary is produced for each current question. We use Mistral-Small-3.2-24B [10] as both the summarizer and the primary answerer. We compare generated summaries with selection-based summaries, for which the summarizer selects source sentences to copy verbatim within the word budget.

Evaluation. The primary metric is token F1 between the answer and a reference answer. As a secondary measure, Phi-4 [1], an LLM from a different family, judges whether the answer conveys the same fact as the reference (t​e​m​p​e​r​a​t​u​r​e=0temperature=0). For each current question, we average held-out F1 over the remaining questions, then across current questions per paper, and finally across all papers with equal weight. We also report retention, the share of the full-source improvement over no-summary performance preserved by a summary R=U−CF−CR={U-C}{F-C},
where UU, CC and FF are aggregate F1 scores obtained with the summary, no summary and the full source, respectively, on the same questions. We compute retention from these aggregate scores rather than averaging per-paper ratios.

Choosing the Word Budgets. We select the shared word limits using 40 QASPER papers reserved for calibration. We first generate one generic and two query-aware summaries per paper, using different current questions for the latter, with Mistral-Small-3.2-24B (t​e​m​p​e​r​a​t​u​r​e=0temperature=0) without a word limit. Median lengths are 279 words for generic summaries and 198 for query-aware summaries. This difference motivates comparing the two conditions under equal available capacity, while allowing summaries to use less than the permitted space. We select word budgets such that at least half of the unconstrained generic summaries would exceed them, while allowing at least two source sentences and yielding 20–80% retention for generic summaries on the 40 calibration papers. These criteria yield a range of 96–256 words, from which we fix six budgets for the main study: 96, 120, 144, 176, 208 and 256 words.

Both conditions receive an “at most” word-budget instruction. Shorter outputs are accepted without retry, overlength outputs may be retried, and any remaining overlength output is truncated to the limit. Truncation affects 3–13% of summaries across budgets.

Paired Comparisons. For each budget and summarization method, we compare the generic and query-aware conditions for the same source paper and designated current question, evaluating both on the same questions (the current one and each held-out one). We report query-aware minus generic differences, with 95% confidence intervals calculated from 2,000 paired bootstrap re-samples of papers. Tests across the six budgets use Holm correction. The main comparison averages the paired difference across all six fixed budgets.

### 3 Main Results

We test whether larger budgets reduce the held-out gap for generated summaries, then examine evidence coverage and compare sentence selection with generation.

Figure 1: QASPER results (n=200n=200 papers). (A–B) Current versus held-out F1 for generic and query-aware summaries; marker size indicates word budget, and the diagonal marks equal scores. (C) Held-out F1 for generated summaries. (D) Paired query-aware minus generic held-out F1 for generated and selection-based summaries; shading shows 95% paper-bootstrap intervals.

Query Awareness and Word Budgets. Generated query-aware summaries outperform generic summaries on the current question but underperform them on held-out questions at every tested budget. The mean held-out gap across the six budgets is −0.082-0.082 [−0.094-0.094, −0.069-0.069], with a significant loss at every budget after Holm correction (p<0.001p<0.001).

Between 96 and 256 words, held-out F1 increases more for generic than for query-aware summaries (Figure 1C), widening the gap from −0.052-0.052 to −0.108-0.108 (Figure 1D). The current-question advantage remains positive but decreases over this range (Figure 1A–B). Additional capacity therefore improves held-out performance in both conditions but does not close the gap.

To contextualise these scores, the answerer obtains 0.031 F1 with no summary and 0.326 with the full paper content. From 96 to 256 words, generic summaries increase their retention from 30% to 61%, compared with 12% to 25% for query-aware summaries. The Phi-4 judge corroborates this pattern: held-out accuracy improves more for generic summaries, with a mean gap of −0.161-0.161 [−0.185-0.185, −0.138-0.138] and a statistically significant loss at all six word budgets after Holm correction. Judged accuracy is 0.05 with no summary and 0.73 with the full paper content.

Evidence Coverage and Location. To examine how this performance difference relates to evidence coverage, we measure lexical recall of content words from QASPER’s annotated evidence passages, using the highest recall score across annotators. We group held-out evidence by its location relative to the passage supporting the current question: overlapping, disjoint within three paragraphs, and far-away. These groups describe spatial proximity within the paper.

Lexical recall increases with the budget for both summary types, but query-aware summaries gain less. For farther-away evidence, the recall gap widens from −0.096-0.096 [−0.110-0.110, −0.084-0.084] at 96 words to −0.144-0.144 [−0.163-0.163, −0.126-0.126] at 256 words.

Held-out answer performance shows a corresponding deficit, consistent with the lexical recall results. Pooling budgets, the F1 gap is +0.004+0.004 [−0.028-0.028, +0.035+0.035] for overlapping evidence, −0.100-0.100 [−0.124-0.124, −0.078-0.078] for disjoint nearby evidence, and −0.104-0.104 [−0.118-0.118, −0.090-0.090] for far-away evidence. The overlapping group shows no clear difference, whereas both disjoint groups show a deficit. The loss is therefore observed even when the supporting evidence is nearby but outside the current passage.

Sentence Selection versus Generation. Sentence selection produces a smaller held-out gap than generation. Its mean gap is −0.007-0.007 [−0.019-0.019, +0.006+0.006], compared with −0.082-0.082 for generated summaries. At 256 words, the generated-minus-selection difference in held-out gaps is −0.082-0.082 [−0.103-0.103, −0.058-0.058] (Figure 1D).
However, this smaller gap yields lower absolute performance. At 256 words, both selection-based conditions obtain lower held-out F1 than generated counterparts (Figure 1A–B), and selection-based retention remains below 20% across tested budgets. Query-aware selection also uses less of the available capacity: at the 256-word limit, its median delivered length is 119 words, compared with 256 for generic selection.

### 4 Ablation Studies

In the previous comparisons, shared word limits controlled available capacity but still allowed differences in delivered length. We now extend the main generated-summary comparison to matched-length summaries, a different answerer, and successive handoffs (Figure 2).

Figure 2: Robustness checks. (A) Mean query-aware minus generic held-out F1 for Mistral and Qwen answerers under shared budgets or matched lengths (n=200n=200 papers; available matches only); whiskers show 95% paper-bootstrap intervals. (B–C) Current and held-out F1 across handoffs at a 256-word budget (n=50n=50 papers); marker area indicates median summary length, diamonds full-source performance.

Delivered Length. Previously, shared word budgets allowed summaries to differ in delivered length. We now match query-aware summaries with generic summaries from the same paper within 15% of the query-aware summary’s length, successfully matching 85% of query-aware summaries. With the primary Mistral answerer, the mean held-out gap remains −0.070-0.070 [−0.083-0.083, −0.057-0.057]. The disadvantage therefore persists after length matching, although this does not establish that length has no effect on performance.

Answerer Choice. To examine whether the main pattern extends to another answerer, we use Qwen3-32B [13] on the same questions and Mistral summaries. For generated summaries, the mean held-out gap is −0.078-0.078 [−0.088-0.088, −0.068-0.068], and query-aware summaries retain their current-question advantage. The trade-off observed with Mistral therefore also appears with Qwen. Selection-based summaries yield a smaller negative gap of −0.022-0.022 [−0.031-0.031, −0.011-0.011]. This contrasts with the Mistral selection estimate whose interval includes zero, but does not alone establish a significant difference between answerers.

Successive Handoffs. We next examine whether the generated-summary gap persists when summaries are repeatedly compressed. On a subset of 50 papers, summaries pass through five successive handoffs at budgets of 96 and 256 words. Each later summarizer receives the preceding summary as its only source, while the query-awareness condition, current question and budget remain fixed. At 256 words, both conditions have lower median summary length (generic 155.5 vs 197.5 words; query-aware 125 vs 166.5 words) and lower held-out F1 at the fifth handoff than at the first (Figure 2B–C). The held-out gap remains negative at every evaluated depth under both budgets. At 96 words, it is −0.043-0.043 at the first handoff and −0.052-0.052 [−0.080-0.080, −0.022-0.022] at the fifth. These results show persistence under repeated handoffs with a fixed current question; whether the same pattern holds when questions change along the chain remains open.

### 5 Conclusion

In multi-agent systems, agents frequently rely on handoff summaries to transfer knowledge without incurring the high costs of passing full context histories. This study investigated a fundamental tension: the trade-off between tailoring a summary to an immediate task and preserving broader context for future use.
Our results reveal that while query-aware summaries excel at answering the immediate question, they consistently discard information necessary for subsequent, unanticipated questions: a deficit we term the held-out gap. Simply providing larger word budgets fails to close this gap, as the loss stems from omitting evidence outside the current query’s scope. Extractive sentence selection narrows the gap but yields lower absolute performance.
These findings demonstrate that multi-agent architectures cannot safely assume that context optimised for one task will robustly support others. Consequently, the evaluation of agent handoffs must move beyond immediate task success to explicitly measure knowledge retention and reusability.

Our setup is limited to a single corpus and specific summarizer-answerer LLM pairings where answerers cannot reopen source documents. Future work will broaden this analysis across diverse models and domains, investigate changing questions across handoffs, and explore instructions that preserve information for later use.

#### Acknowledgements

This work was supported by resources provided by The University of Queensland
Research Computing Centre’s Bunya supercomputer
(https://dx.doi.org/10.48610/wf6c-qy55).
