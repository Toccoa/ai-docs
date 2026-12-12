# 原文存档｜Finding and Reading the Right Evidence: Choquet Fusion and Question-Gated Evidence Spotlighting for Domain-Specific Question Answering

> 来源：arXiv 2612.17191　｜　日期：2026-12-10（arXiv 提交）
> 作者：Nasser Alkhulaifi（诺丁汉大学 / University of Nottingham）
> 原文链接：https://arxiv.org/abs/2612.17191
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照；参考文献与附录已截去。

---

## Abstract

We describe our solution to the IEEE CIS challenge on domain-specific question answering, where every team uses the same 32-billion-parameter language model on one GPU within one hour. Once retrieval placed the deciding passage in the context, the remaining errors were judgement errors: confusing look-alike papers, answering from the gist instead of the sentence that answers, and slipping in arithmetic. We address them with three inspectable mechanisms: a Choquet integral that fuses the model’s own relevance judgement with a hybrid lexical-dense score and a document prior; a question-type gate that repeats the six evidence sentences closest to an explanatory question just before it; and a deterministic verifier that recomputes recognised arithmetic expressions in the answer. Changes were adopted only under decision rules written before their outputs were read, in blind tests on held-out questions. The spotlight increased correct answers from 14 to 16 out of 25 in-sample organiser questions and from 55 to 59 out of 69 held-out explanatory questions (one-sided exact sign test, p=0.21p=0.21). A retrieval-only ablation found that Choquet fusion and its additive counterpart achieved the same top-one and top-five retrieval counts, so we claim interpretability, not accuracy, for its non-additive form. We also report six rejected variants. The source code is publicly available at
https://github.com/Nasser-Alkhulaifi/IEEE-CIS-2026-DSQA.

#### Index Terms:
Choquet integral, information retrieval, large language models,
question answering, retrieval-augmented generation.

## I Introduction

The challenge11

https://cis.taskforce.ieee.org/gpais/tc-domain-qa-llms/
asks for answers to expert questions on the IFMIF-DONES neutron source and on the AI research literature, using a fixed model (OLMo-3.1-32B-Instruct [1]) on one H100 GPU within one hour, indexing included. A hidden LLM judge gives a binary verdict per question, and teams are ranked by the mean of the two per-domain accuracies. With retrieval-augmented generation [2] and the model fixed, the design space reduces to which evidence the model sees and how it is asked to use it.

Our public score rose from 61.43 for a first version with lexical retrieval to 68.10 for one with hybrid retrieval and query expansion. A failure analysis of the organiser’s sample questions then found the deciding evidence in the context for every question whose source was in our local corpus. Answers still failed: they took a value from a neighbouring condition or a look-alike paper, followed the gist of the excerpts instead of the sentence that answers, accepted a false premise, or slipped in arithmetic. We treat these as judgements over evidence and give each an explicit, inspectable mechanism (Fig. 1). Our contributions are:

- •

C1: Choquet fusion of three relevance criteria [3, 4], characterised by Shapley and interaction indices and tested against its additive counterpart;

- •

C2: a question-gated spotlight that repeats the evidence sentences closest to an explanatory question, keeping the full evidence;

- •

C3: deterministic verification of recognised arithmetic expressions;

- •

C4: blind, pre-registered tests on a leaderboard-calibrated benchmark of our own, including six rejected variants.

We neither fine-tune the model nor learn the fuzzy measure, and no paired comparison is significant at the 5% level.

Fig. 1: Per-question pipeline. Shaded boxes are our contributions C1 to C3; outlined boxes are standard components or engineering. Questions that name a paper skip the passage judgements and read that paper whole; only explanatory questions pass through the spotlight.

## II Related Work

Our retrieval combines standard parts: BM25 [5], a compact dense embedder [6], hypothetical-document expansion [7] and relevance read from a target-token probability [8]. In entity linking, uncertainty in mention boundary and entity type predictions has been used to adapt the fuzzy matching threshold for candidate retrieval [9]. Fuzzy integrals aggregate interacting criteria [4, 10], and iAggregator [11] applied the Choquet integral to multidimensional relevance in retrieval; our criteria include the generating model’s own judgement. Language models use long contexts unevenly [12] and are distracted by irrelevant content [13]. Extractive compression keeps selected sentences and drops the rest [14], whereas our spotlight repeats them and keeps the evidence, so a selection error cannot remove the answer. Adaptive-RAG routes questions with a learned classifier [15]; our gate is a fixed lexical rule. Program-aided models write code for an interpreter [16]; our verifier re-checks arithmetic the model has already written. Models judge their own reasoning poorly without external feedback [17], and LLM evaluators show position bias [18]; both findings reappear in our negative results.

## III System

### III-A Evidence Identification

While the model loads, a process pool parses the PDFs with PyMuPDF, removes running headers and footers, excludes reference lists from retrieval and cuts passages of about 190 words with a 45-word overlap. A time governor keeps the average below 52 s per question by dropping query expansion, then the relevance judgements, if the run falls behind.

The corpus contains near-duplicate papers (ZeroDiff and ZeroDiff++, SimCLR and BYOL). Title anchoring pins a document when most of its cleaned title appears in the question, when a distinctive name opens its title or is defined in parentheses in it and occurs in at most two titles, or when a method name is introduced in exactly one abstract; an anchored paper that fits in 20k tokens is read whole. For other questions the model first writes a title guess, keywords and a hypothetical answer passage [7]. Each passage receives a hybrid score hh, the equal-weight mix of normalised BM25 and dense similarity, whose dense part is the larger of the question’s similarity and 0.8 times that of the hypothetical passage; each document receives a prior pp from BM25 over titles, abstracts and full texts and from name and fuzzy title matching. Up to 56 candidates come from the best passages by h+0.3​ph+0.3p, the best passages of the three highest-prior documents and the 16 best dense matches. For each, the model reads question and passage and returns

|
| r=σ(log∑t∈𝒴ezt−log∑t∈𝒩ezt),r=
|
| (1)

where σ is the logistic function, ztz_{t} are the next-token logits and 𝒴,𝒩 are the token variants of “Yes” and “No”; no text is generated.

### III-B Choquet Evidence Fusion (C1)

The criteria x=(xL,xH,xP)=(r,h~,p)x=(x_{L},x_{H},x_{P})=(r, with h~ the hybrid score scaled to the best candidate, are aggregated by the discrete Choquet integral [3, 4]

|
| Cμ​(x)=∑i=13(x(i)−x(i−1))​μ​(A(i)),C_{
|
| (2)

where x(1)≤x(2)≤x(3)x_{(1)} x_{(2)} x_{(3)}, x(0)=0x_{(0)}=0 and A(i)A_{(i)} is the set of criteria whose value is at least x(i)x_{(i)}. The fuzzy measure μ (Table I) encodes three judgements: the model’s relevance judgement dominates; a passage the model finds relevant inside the paper the question is about deserves more trust than either signal alone (LL–PP synergy); and lexical overlap and the document prior partly measure the same thing (HH–PP redundancy). We set μ by these judgements and did not fit it to data. Table I reports each criterion’s Shapley importance ϕi its average marginal contribution over all orders of adding criteria, and the pairwise interaction index Ii​jI_{ij} [19], positive for synergy. The model’s judgement carries 64% of the importance, and the only sizeable interaction is the LL–PP synergy (+0.105+0.105). CμC_{ is monotone and bounded by the smallest and largest criterion; with an additive measure it would reduce to the weighted mean with weights ϕi the baseline of our ablation.

TABLE I: Fuzzy Measure of the Evidence Fusion and Its Indices

| SS
| {L}
| {H}
| {P}
| {L,H}
| {L,P}
| {H,P}
| {L,H,P}

| μ⁡(S)
| 0.60
| 0.15
| 0.20
| 0.72
| 0.88
| 0.30
| 1.00

| ϕi or Ii​jI_{ij}
| 0.642
| 0.127
| 0.232
| −0.005-0.005
| +0.105+0.105
| −0.025-0.025
| –

LL: model relevance rr (1); HH: hybrid lexical-dense score; PP: document prior. Second row: Shapley value for singletons, interaction index for pairs [19].

### III-C Evidence-First Answering and Gated Spotlight (C2)

The answer prompt asks for a short analysis that first copies verbatim the one to three sentences or table entries that answer the question, with document numbers, then resolves conflicting values by the question’s conditions (component, operating mode, dataset), checks the premise and does any calculation; a self-contained answer opening with a direct statement follows.

The spotlight targets answers written from the gist of the excerpts. Every sentence ss of the assembled evidence is scored against the question qq by

|
| score⁡(s)=0.65​c^​(s,q)+0.35​b^​(s,q),
|
| (3)

where c^ is the dense cosine similarity and b^ is BM25 over the sentences of this context, each min-max normalised within the context; in causal questions, sentences with a causal connective gain 0.05. The six best non-redundant sentences are repeated verbatim, with document numbers, just before the question, and the analysis is asked to look at them first and verify them against the excerpts. Nothing is removed from the evidence. A fixed lexical gate applies the spotlight only to explanatory questions, those with a cue such as why, purpose, how does, difference or advantage and without a numerical cue such as how many or calculate. All other questions are answered byte-identically to the system without the spotlight, because an ungated version harmed fact questions (Section V-A).

### III-D Deterministic Arithmetic Verification (C3)

Every explicit statement “expression =y~= in the answer and in its analysis is re-evaluated in Python with units stripped. Let yy be the computed value, d≥2d 2 the number of significant digits written in y~ and u⁡(y~)=10⌊log10⁡|y~|⌋−d+1u( one unit in its last digit. We replace y~ and its rounded repetitions, by yy at the same precision only if

|
| 1.01​u​(y~)<|y−y~|≤ρ​|y~|1.01
|
| (4)

and y/y~y/ is not within 5% of a power of ten, which would indicate a unit conversion. We use ρ=0.5 for “expression == result” and ρ=0.25 for results stated before their formula (“about 637,000 m3, calculated as 137 m × 111 m × 40.5 m”), where only products and quotients following a cue in the same clause are checked.

## IV Evaluation Protocol

Questions and grading. The organisers provide 25 sample questions (10 DONES, 15 AI) built like the hidden benchmark; having analysed failures on them, we treat them as in-sample. We wrote 139 more (70 DONES, 69 AI): 101 from passages drawn at random with a fixed seed (factual, calculation, causal, comparative and false-premise questions), whose references an independent auditor checked against the source text, and 38 in the organiser style. The local corpus holds 176 PDFs collected from the organisers’ list of source websites, including topical distractors. Graders were LLM agents of a different model family (Claude), not the hidden judge. They graded blind against criteria written before any answer existed, with shuffled system labels and a strict binary verdict. To compare answer prompts we re-ran only the answer step on identical stored evidence. Locally the model ran in 4-bit NF4 quantisation on two 16 GB GPUs.

Decision rules and calibration. The rule for adopting each change (for example “net gain of at least two questions with at most one loss”) was logged before its outputs were read. We report exact one-sided sign tests on discordant pairs and Wilson 95% intervals. The held-out sets proved necessary: v5, whose answer features were designed from organiser failures, beat its predecessor v2 on the organiser samples (16 vs 14 of 25) but lost on the public leaderboard (63.81 vs 68.10), while our random-passage questions ranked the two as the leaderboard did (key facts in 37 vs 35 of 44 answers). Strict blind grading of v2 on the organiser samples gave 66%, close to its public 68.10.

## V Results

Spotlight. Table II compares the full system with the same system without the spotlight on identical evidence. On the organiser samples the spotlight fixed two answers and broke none. In sample 20 the deciding sentence (“At the testing stage, we cannot get real unseen class representations … Thus, we train another representation generator”) was in the context, but the earlier answer explained how the generator works, not why it is needed. On 69 held-out explanatory questions the spotlight won 9 discordant pairs and lost 5; the gain came from the organiser-style sets (4 to 0), not the random-passage sets (5 to 5). By domain the held-out counts were 22 vs 21 of 28 (DONES) and 37 vs 34 of 41 (AI); over all 81 explanatory questions, 66 vs 60 (one-sided p=0.11p=0.11).

TABLE II: Paired Effect of the Gated Spotlight on Identical Evidence

| Question set
| nn
| Base
| Full
| W/L
| pp
| Full, 95% CI

| Organiser samplesa
| 25
| 14
| 16
| 2/0
| 0.25
| 45–80%

| explanatory
| 12
| 5
| 7
| 2/0
| 0.25
| 32–81%

| Held-out explanatory
| 69
| 55
| 59
| 9/5
| 0.21
| 75–92%

| organiser-style
| 28
| 20
| 24
| 4/0
| 0.06
| 69–94%

| random-passage
| 41
| 35
| 35
| 5/5
| –
| 72–93%

| Held-out factualb
| 60
| 50
| 50
| 0/0
| –
| 72–91%

Base: system without C2. Counts of correct answers; W/L: discordant pairs; pp: exact one-sided sign test. aIn-sample for the gate; domain-balanced accuracy 58.3% (Base) vs 65.0% (Full). bGate closed: identical answers by construction.

Fig. 2: Retrieval-only ablation of the evidence fusion on the 70 questions with a gold passage among the candidates: share whose first gold passage is ranked within the top kk. Choquet and its additive counterpart (dashed) coincide.

Choquet fusion. We tested C1 after submission, on the retrieval stage alone and under a rule registered before the run. For all 126 local questions we recorded the three criteria of every reranked candidate and re-ranked the candidates with other aggregators (Fig. 2). Of these, 52 were anchored and never reach the fusion; for 70 of the other 74, a gold passage was among the candidates, identified by regular expressions on the organiser references or by the source pages in our reference audit. The Choquet integral ranked a gold passage first for 51 of 70 questions and in the top five for 66, exactly as often as the weighted mean with the Shapley weights of Table I; the two ranked the first gold passage differently for only 2 questions. The non-additive form yielded no gain over the additive baseline on either reported retrieval metric. Fusion as such helped modestly: against the model’s judgement alone (49 first, 65 in the top five) it moved the first gold passage up for 15 questions and down for 6, and against the hybrid score alone (45 and 61) up for 18 and down for 7, but it missed our pre-registered margin of two more questions in the top five.

Verifier and anchoring. Replayed over 1,047 distinct answers archived during development, the reversed-formula check matched 35 statements and changed two, both correctly (sample 9: 637,000 to 615,884 m3), and no correct value. On a 278-document corpus with near-duplicate papers, title anchoring pinned the named paper for every question that names it, where our earlier locking logic gave mixed contexts for 6 of 20; the two rules added last changed the selected paper for 9 of 89 local questions, each time to the correct one.

Efficiency. The added mechanisms are cheap. The relevance judgements cost one batched forward pass over at most 56 prompts without generation, the Choquet integral and the verifier take well under a millisecond per question, and the spotlight adds one embedding pass over the 300 to 800 evidence sentences of an explanatory question. Anchored questions skip expansion and judgements altogether; 52 of our 126 local questions were anchored.

Leaderboard. On the public half of the benchmark the submitted system scored 67.62, against 68.10 for v2. The submission ran within the one-hour limit.

### V-A Rejected Variants

Table III lists changes that failed their pre-registered rules. Highlighted evidence helps when a question asks for a stated explanation but hurts fact questions: the model adopts a highlighted statement before checking the premise or the operating condition. The readings with and without the spotlight also fail on nearly disjoint questions (on 41 random-passage questions: both right 30, one right 5 and 5, both wrong 1), so a per-question oracle would reach 71 of 81 explanatory questions instead of 66; yet neither the model nor a model-free signal could choose, and a chain-of-thought selector mostly picked the first answer shown.

TABLE III: Variants Rejected by Their Pre-Registered Rules

|

Variant

|

Result

|

Failure mechanism

|

Spotlight on all questions

|

15 vs 14 of 25

|

false premise accepted; wrong rounding

|

Fact spotlight with premise checks

|

9 → 6 of 13

|

highlights override the checks

|

Statements picked by the model’s rr

|

net −2-2, no win

|

on-topic sentences mislead

|

Question before and after evidence

|

10 → 9 of 16

|

no gain; a calculation slip

|

Selecting one of two readings

|

right on 5/10 and 5/16 disagreements

|

chance-level choice

|

Merging two readings

|

9 vs 11 of 16 disagreements

|

keeps wrong values; imports contradictions

## VI Discussion and Conclusion

With a fixed mid-sized model and adequate retrieval, our further gains came from controlling which evidence the model reads first and from checking what it computes. Each mechanism can be traced: the fusion measure is read off Table I, the spotlight’s input is printed in the prompt, and the verifier logs every correction. The limits are equally clear. The samples are small, and our graders were LLM agents rather than domain experts, although strict grading of v2 matched its public score within three points. The spotlight helped on organiser-style questions and was neutral on random-passage ones, so its benefit depends on the hidden questions’ style. Our hand-set measure was dominated by one criterion, and Choquet fusion matched the weighted mean on both reported retrieval metrics. Learning the measure from relevance judgements [10] would allow us to test whether stronger interactions improve retrieval.

The largest open problem is selection. Two readings that fail on different questions offer five more correct answers out of 81, but the model could not pick the better one, consistent with the limits of self-evaluation [17, 18]. A selector needs an external, verifiable signal, of the kind the arithmetic verifier provides for numbers.

## Acknowledgment

AI tools were used to assist with system development and experimentation, in accordance with the challenge guidelines.
