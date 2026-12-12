# 原文存档｜ATLAS: Agenda Tracking and Linking through Adaptive Selection for Streaming Clinical Dialogues under Bounded Context

> 来源：arXiv 2612.16521　｜　日期：2026-12-10（arXiv 提交）
> 作者：Kuk Jin Jang、Jaewoo Kim、Hyoungjun Kim、Kwangho Lee、Gibae Son、Hyun woo Kim（弘益大学 / 韩国电子技术研究院）
> 原文链接：https://arxiv.org/abs/2612.16521
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照；参考文献与附录已截去。

---

## Abstract

Clinical conversations contain multiple concerns and questions that emerge, recur, and may remain unresolved. We introduce ATLAS (Agenda Tracking and Linking through Adaptive Selection), a streaming framework that updates a structured agenda state from each utterance under bounded context. ATLAS extracts typed events, associates them with dynamic agendas, links open questions to exact answer utterances or abstains, and derives whether each agenda is unaddressed, addressed, or fully addressed. A confidence router accepts high-confidence NLI candidates, rejects low-confidence ones, and sends only uncertain cases to an LLM verifier. On held-out conversations, confidence routing reduces verifier calls by about 83% at exact-link accuracy comparable to calling the verifier on every candidate, and the result holds on the test conversations that model selection never touched. Controlled synthetic conversations augment sparse agenda and unanswered-question patterns. A learned bounded context buffer matches unbounded retention at a small fraction of the tokens. These are component results on expert-created, role-played dialogues, and reliable end-to-end agenda tracking is not yet established.

## 1 Introduction

Conversational AI is moving from centralized deployments toward ambient systems that operate in the settings where conversations happen (Reddi, 2025). Clinical medicine is a leading example. Ambient documentation systems already listen to the visit and generate clinical notes at deployment scale (Tierney et al., 2024; Kanaparthy et al., 2025), yet their primary output is a clinical note rather than a live structured account of the encounter.
The clinical-communication literature identifies what such a system should track: agenda setting (eliciting and organizing the patient’s concerns) (Sierpe et al., 2024). In practice, physicians redirect patient openings after roughly 23 seconds (Marvel et al., 1999), and one observational study found agenda elicitation in only 36% of encounters (Singh Ospina et al., 2019). A system that tracks the agenda in real time could support agenda setting during the visit itself (Figure 1(a)), and an earlier feasibility study showed that LLMs can detect agenda items as a visit unfolds, with accuracy that depends on the context they are given (Jang et al., 2025).

(a) Motivation

(b) Response-time asymmetry

(c) ATLAS overview

Figure 1: (a) Real-time agenda tracking surfaces open concerns during the visit rather than as a post-visit note. (b) With lookahead-4 human annotations, physician questions are answered at the next utterance 97.4% of the time, while patient questions are 5.5×5.5 as likely to go unanswered within that window (7.1% vs. 1.3%), though most such questions are answered later in the encounter (Appendix L). (c) Each utterance xtx_{t} updates the agenda state S^t and a learned policy maintains the bounded working context CtC_{t} (§3).

The encounter itself is structurally imbalanced: physicians open 89.3% of agendas, and 98.7% of their questions are answered within four utterances, while patient questions wait longer and are far more likely to go unanswered within that window (Figure 1(b)). Patient questions are rare, and an unanswered one can fail silently, deflected by a counter-question, a backchannel, or a deferral, so neither party notices. A live system can fill this gap by tracking which concerns are open and whether each question was actually answered, not merely responded to.
The task is therefore not encounter summarization but live agenda-state tracking: at every utterance, the system must (i) identify agenda-relevant events, (ii) decide whether each opens a new agenda or belongs to an existing one, (iii) link each answered question to the exact answering utterance, (iv) abstain when no candidate answers it, (v) update every agenda’s status, and (vi) retain only the context needed later.

These requirements are hard for conventional pipelines. Topical similarity is not answerhood, since a semantically close reply may defer the question, acknowledge it, or answer a different one. Agenda identities are open-world, so no fixed slot schema applies, and an answer may arrive several turns after its question. Retaining all context does not help, because models attend unreliably to long contexts (Liu et al., 2024), and in our experiments retaining more context often hurts. Errors also propagate. An agenda opening missed at extraction blocks every later association and linking decision.

We introduce ATLAS (Agenda Tracking and Linking through Adaptive Selection), a streaming framework that treats clinical agenda understanding as structured next-state prediction: at each turn, the agenda state is updated from the current utterance, the previous state, and a bounded working context (Figure 1(c)). This formulation differs from slot-based dialogue-state tracking: the state is hierarchical and open-world, and every intermediate state is scored as the visit unfolds (§3). An extraction stage identifies typed events, an association stage attaches them to dynamically created agendas, and a linking stage connects open questions to exact answer utterances or abstains. An NLI model settles the clear cases, and an LLM verifier is consulted only in an uncertain confidence band. A learned selection policy decides which condensed evidence stays in the working context. Each agenda’s status (unaddressed, addressed, or fully addressed) is derived deterministically from recorded events and links, so every reported state is traceable. Our experiments show that selective verification and selective context, not scale, drive the component results, while end-to-end tracking remains limited by agenda-opening recall.

#### Contributions.

- 1.

Formulation: online agenda tracking as structured next-state prediction over an open-world hierarchical state, scored at every intermediate turn, with the update coupled to a learned bounded context.

- 2.

System: a streaming pipeline with typed event extraction, dynamic agenda association, exact answer linking whose calibrated abstention sends only an uncertain band to an LLM verifier, and attention-supervised context selection.

- 3.

Corpus: 207 clinical conversations with corrected speaker attributions and reference labels for events, parent links, and exact answers or abstentions, plus separately evaluated synthetic augmentation.

## 2 Related Work

#### Clinical agenda setting and ambient clinical intelligence.

Agenda setting structures patients’ concerns (Sierpe et al., 2024), but patients’ agendas are elicited inconsistently in practice (Marvel et al., 1999; Singh Ospina et al., 2019). Ambient documentation has reached deployment scale (Tierney et al., 2024; Kanaparthy et al., 2025), supported by dialogue corpora and synthetic generation (Yim et al., 2023; Wang et al., 2024), but its output is the clinical note. ATLAS instead maintains an online structured account during the encounter.

#### Dialogue-state tracking and answer linking.

Task-oriented dialogue-state tracking maintains user goals over a predefined slot schema, recently zero-shot with LLMs (Li et al., 2024b; Feng et al., 2023). Agenda identities are instead open-world, and status is derived from the tracked state rather than stored in a slot (§3). Answerability research established no-answer detection over fixed reference texts and conversational dialogue (Rajpurkar et al., 2018; Choi et al., 2018), with NLI models as answer verifiers (Williams et al., 2018; Chen et al., 2021), but each decision is made once over a fixed text. Our linker operates online over standing questions, emits the exact answer-utterance identifier or abstains, and directs only an uncertain confidence band to an LLM verifier.

#### Context selection and memory management.

KV-cache compression, prompt compression, and agent-memory systems manage long histories at the model and system levels (Xiao et al., 2024; Jiang et al., 2023; Packer et al., 2023). Our context selector operates at the application level, and our results (§7.4) show that a policy can keep the context that yields fluent summaries while evicting the rare evidence that later transitions depend on. An extended survey of each area appears in Appendix A.

## 3 Problem Formulation and Challenges

Agenda tracking differs from task-oriented dialogue-state tracking (§2) in three ways. The state is open-world and hierarchical: no slot schema exists, and every child attaches to a parent the tracker itself predicted. Prediction is streaming: every intermediate state is scored, so a correct final state does not excuse a late opening or answer link. Finally, the transition is context-coupled: inference at turn tt depends on what a learned bounded policy chose to remember, so tracking and context management cannot be optimized or evaluated separately.

#### Streaming next-state prediction.

A clinical encounter arrives as a stream D=(x1,…,xT)D=(x_{1}, of speaker-attributed utterances. ATLAS maintains two coupled objects across the stream. The first is a persistent structured agenda state, a two-level hierarchy over everything the conversation has raised,

|
| S^t=(𝒜t,{(Et​(a),Qt​(a),Rt​(a))}a∈𝒜t,Gt),
|
| (1)

where 𝒜t is the open-world set of agendas opened by turn tt, each agenda aa carries its typed events Et​(a)E_{t}(a), its questions Qt​(a)Q_{t}(a), and its exact question-to-answer links Rt​(a)⊆Qt​(a)×{1,…,t}R_{t}(a) Q_{t}(a) and GtG_{t} holds global events attached to no agenda. Agendas are opened by agenda_item events, and every other event type attaches to a parent agenda except social_history, which is global. A question is never itself an agenda item, so linking its answer does not by itself resolve the parent concern. The second is a bounded working context CtC_{t}: the condensed textual evidence that the next model call is allowed to see. Each extracted event carries a one-sentence summary, and CtC_{t} pools these summaries across all event types, so the typed split of the state does not partition the buffer. At every turn the system first updates the state,

|
| S^t+1=FΘ​(xt,Ct,S^t),
|
| (2)

and the context manager then decides what evidence the following update will condition on,

|
| Ct+1=πω​(xt,Ct,S^t+1,B).C_{t+1}=
|
| (3)

The budget BB is nominal at summary boundaries: eviction triggers once the buffer exceeds BB, and retained summaries are kept whole (§4.4). The two objects fail differently: errors in the agenda state are wrong or missing links, while errors in the working context are evictions of evidence a future transition depends on.

A fixed deterministic operator ψ constructs states from annotated events and their annotated parent and answer links, inducing the reference trajectory St∗=ψ⁡(E≤t∗)S^{*}_{t}= t}) over the annotation record E≤t∗E^{*}_{ t}. Reference states are therefore never annotated separately, and comparing the two trajectories isolates the errors of the learned components. Each predicted transition is scored against St+1∗S^{*}_{t+1} as the stream advances, so an error at turn tt propagates into all later states.

#### Typed event extraction.

Each utterance is converted into zero or more typed events, E^t=fθ​(xt,Ct,S^t) over six types: agenda_item, question, detail, medication, social_history, and follow_up. An event records its type, its source utterance index, and a one-sentence summary, so it is at once a structured entry for the state and the condensed text that enters the working context. Extraction is multi-label: a single utterance can carry several distinct events.

#### Agenda association and state construction.

Each extracted event must be attached to an agenda, αt​(e)∈𝒜t∪{New,Global} Since agenda identities are open-world, association subsumes four decisions: opening a new agenda, selecting the parent among existing ones, revisiting a dormant agenda, and merging apparent duplicates.

#### Exact answer-utterance linking and abstention.

For each open question qq, the candidates 𝒰t​(q) are the opposite-speaker utterances among the next KK utterances, set empirically at the elbow of the annotated answer-position distribution (§7.3). The window does for linking what the budget BB does for context. It makes the streaming decision finite, because without it a question can never be declared unanswered while the encounter is still running. A question with no accepted link once the KK-utterance window passes resolves to unanswered during the visit, at the price that answers beyond the window are unlinkable by construction (§7.3, Appendix L). The linker returns an exact answer utterance u^​(q)∈𝒰t​(q) or abstains (u^​(q)=∅ and a question counts as answered exactly when such a link exists. A returned link is what populates the state’s link component: it is recorded as (q,j)∈Rt+1​(a)(q,j) R_{t+1}(a), where xj=u^​(q)x_{j}= and aa is the question’s parent agenda. A question therefore stays pending for at most KK utterances, and the per-turn update FΘF_{ commits each linking decision as the candidate arrives (§4.3).
Abstention is a required output. Some patient questions receive no answer within the window, and a smaller set receives none anywhere in the encounter (§7.3). Unanswered physician questions typically draw replies that are topically adjacent but off target (§9). The linker must therefore be able to predict that no candidate answers qq.

#### Agenda-status semantics.

Status is derived from the state rather than predicted. An agenda is addressed once any evidence of engagement exists and fully addressed when every associated question has an answer link, giving zt​(a)∈{Unaddressed,Addressed,FullyAddressed}z_{t}(a) (formal definition in Appendix F).

## 4 The ATLAS Framework

ATLAS realizes the transition of §3 with four components (Figure 1(c)). C1 extracts typed events from each utterance. C2 associates them with dynamically created agendas and maintains the persistent agenda state. C2q resolves each open question to an exact answer utterance or an abstention. Together they implement the state update FΘF_{ C3 implements the context policy πω (§4.4).

### 4.1 C1: Typed event extraction

C1 (Agenda_LLM) converts each utterance into a set of typed events in a single pass over the stream. Its input is a pipe-delimited buffer of its own previous summaries ([Context]) and the current speaker-prefixed [Utterance], never the raw transcript of earlier turns. This instantiates fθ​(xt,Ct,S^t)f_{ of §3, with the state entering through the retained summaries.
The output is multi-label: an utterance may carry several typed events (§3), and irrelevant marks utterances without clinical content.

### 4.2 C2: Agenda construction and association

C2 (State_Tracker) organizes the C1 event stream into agenda nodes, one per clinical topic.
For an incoming topic, C2 first checks existing nodes for a case-insensitive name match.
Failing that, it merges the topic with the node whose embedding cosine similarity is above 0.85.
If neither match applies, C2 creates a new node.

C2 links each question, detail, medication, or follow-up event to a parent topic in three steps.
It first checks for a same-utterance match.
If that fails, it applies a semantic match when similarity is above 0.25.
If both fail, it uses an active-agenda fallback to the most recently active topic.
Each node also carries an internal state (mentioned, discussed, resolved) used only as a runtime diagnostic, distinct from the reported agenda statuses of §3.
Social-history events are stored separately and are not linked to a topic.
Exact tie-breaking, activation, fallback, and internal-state scoring rules are in Appendix I.

### 4.3 C2q: Candidate retrieval and edge scoring

Figure 2: C2q confidence router (left, §4.3) and C3 context selection (right, §4.4).

Candidates: When C1 emits a question, the system registers it as open. Its candidates are the bounded set of §3 with lookahead K=4K=4. The linker selects one as the answer or abstains, never generating or paraphrasing an answer. Links are recorded at the utterance level, and short replies stay eligible without an extracted event, so a direct answer is never lost to a failed extraction. Candidates are ordered by dialogue distance with the nearest two retained (Top-2).

Confidence router: The router (Figure 2) treats answerhood as an entailment decision rather than a similarity threshold. Scoring every question–candidate pair with a large model is too expensive for online use, so an NLI cross-encoder first assigns a confidence score ss to each retained candidate. A candidate with s≥τA=0.75s is accepted directly. A candidate with s≤τR=0.10s is rejected. Only candidates in the uncertain band τR&lt;s&lt;τA are passed to the C1 (Agenda_LLM) verifier. A question is reported as unanswered if all its candidates are rejected. Candidates are resolved one at a time in distance order (Appendix J).

Pending-question lifecycle: Linking is causal even though candidates lie after the question. A question opens as pending at the turn C1 emits it, and each later utterance is offered to every pending question before being examined for new ones, so a question never links to itself. An opposite-speaker utterance within distance KK is routed at the moment it arrives by the rule above. Acceptance records the link and closes the question, and a recorded link is never revised. A question closes as unanswered when its second eligible candidate is rejected, when distance KK passes without an acceptance, or when the conversation ends first.

### 4.4 C3: Attention-supervised MLP policy

C3 (Context_Manager) maintains, under a fixed token budget, the buffer of earlier C1 summaries that C1 conditions on. When the buffer exceeds the budget,
C3 scores each buffered source summary and
evicts the lowest-scoring ones until the buffer fits within the budget. It selects among existing summaries and never
generates or rewrites them. The budget is nominal at the summary boundary: a single retained summary longer than BB tokens is kept whole rather than truncated, so the buffer can briefly exceed BB (overrun bounds in Appendix P).

#### Pairwise features and MLP scorer.

Each source–target pair is represented by frozen embeddings of the two summaries together with auxiliary features covering position, recency, speaker, length, medical-entity count, and event type, and a small MLP assigns the pair a scalar score (architecture and feature details in Appendix Q). C3 scores only prior buffered summaries against the current-step output, which is never itself evicted.

#### Attention-derived training targets.

For each source summary ci∈Ctc_{i} C_{t}, the training target is derived from the attention that C1 assigns to it while generating the current target summary yty_{t}: the aggregate attention contribution ai,ta_{i,t} is normalized across the buffered summaries as wi,t=ai,t/∑j∈Ctaj,tw_{i,t}=a_{i,t}/ C_{t}}a_{j,t} and converted into a within-timestep percentile rank, so the target represents each summary’s relative utilization and trains the MLP scorer (aggregation details in Appendix M).

## 5 Dataset and Annotation

### 5.1 Dialogue corpus

The corpus comprises 207 standardized clinical conversations derived from ACI-BENCH (Yim et al., 2023). Relative to the source transcripts, it corrects speaker-attribution errors (which corrupt opposite-speaker candidate retrieval) and adds an annotation layer for the agenda-setting task. ACI-BENCH encounters are expert-created and role-played clinician–patient conversations rather than recordings of real visits, so the behavioural patterns reported here and in §9 describe these constructed dialogues.

Across the corpus’s 11,478 utterances, agenda openings are sparse (403 agenda_item labels, about two per conversation), so a missed opening is costly. The question set is heavily skewed by speaker role (2,261 physician versus 197 patient questions), which is why the two roles are evaluated separately. Patient questions carry human reference labels. The physician reference set is complete for answerability, but its unanswered subset is preliminary. Splits and further statistics appear in §6 and Appendix D.

#### Annotation pipeline.

Annotations are produced in a two-stage teacher–validate loop driven by Gemini 3.1 Flash Lite, with the reference clinical note as the primary annotation criterion. A 10% second pass accepts 92.1% of 1,197 sampled utterances. Rejected annotations were corrected by hand, and three human annotators then validated the whole corpus. The three-annotator agreement study, teacher-versus-reference comparison, schema, guidelines, and statistics are in Appendices C and D.

### 5.2 Annotation layers and synthetic data

Each conversation carries six aligned annotation layers: utterance-level event types, one-sentence event summaries, agenda identifiers with parent links, open questions, exact answer-utterance identifiers or explicit no-answer labels, and derived agenda statuses. The layers mirror the pipeline, supporting both component-wise evaluation and the end-to-end error analysis. Status is derived from details and answer links rather than labeled independently (§3).
Controlled synthetic generation covers rare patterns (implicit and multi-utterance answers, topically similar non-answers, unanswered questions) for augmentation, stress testing, and ablation only, never the human-annotated denominator. Since the human corpus contains zero utterance-level question_unanswered labels (the unanswered questions of §7.3 come from the separate answer-link layer), a constrained pipeline generates three implicit non-answer mechanisms across the 100 synthetic conversations, with automated validation (Appendix D).

## 6 Experimental Setup

#### Data splits and evaluation protocol.

All separation is at conversation level over the 207 encounter families, split 67/20/120 into train/validation/test. C1 extraction is evaluated over the pooled validation and test utterances (n=7,735n=7{,}735). The C1-v3 verifier was trained on the 67 training conversations, so all reported C2q results use the remaining 140, under a protocol frozen before scoring: fold-external cross-fitted NLI scores, human-annotated question roots, distance-order Top-2 candidates, and thresholds fixed in advance (split integrity and full protocol in Appendix P).

#### C1 training configuration.

C1 fine-tunes Llama-3.2-3B-Instruct (Meta AI, 2024) with 4-bit QLoRA (Dettmers et al., 2023), with learning rate 2×10−42 10^{-4} and rank 16 selected by validation macro-F1 (Figure 6, appendix). Training combines the 67 real training conversations with 100 synthetic conversations, expanded to 16,436 examples (full recipe in Appendix Q).

#### Evaluation modes.

Each results subsection isolates one source of error. C1 extraction is scored intrinsically over the pooled evaluation utterances (§7.1). C2 and C2q are evaluated reference-fed, taking annotated events and question roots as input to separate association and linking from extraction errors (§7.2, §7.3). C3 compares the learned policy against FIFO, sliding-window, random, attention-based, and unlimited-buffer conditions at budgets 64, 100, 128, and 256 on the 120 test conversations with C1 fixed (§7.4, with training details in Appendix H). The end-to-end error analysis crosses C1 input (reference vs. predicted) with context (full, no eviction, vs. bounded at budget 64), and the integrated run executes the full pipeline at budget 64 (§7.5).

#### Runs, statistics, and metrics.

Each reported result comes from a single run with fixed seeds. Routing and context-policy comparisons use conversation-cluster bootstrap CIs and paired significance tests (protocol in Appendices J and K). C1 is scored by macro-F1 over the seven event classes. C2 is scored by agenda-opening recall and exact parent-link accuracy. C2q reports balanced answerability accuracy, exact answer-utterance accuracy over answered questions, unanswered recall, and the number of verifier calls. C3 reports ROUGE and BERTScore against machine-generated reference summaries, Agenda Completeness (the fraction of annotated agenda items that at least one retained summary matches at BERTScore F1 above 0.85), and per-type detection F1 with their macro average. End-to-end status macro-F1 is a diagnostic over the agenda nodes whose status is determinate under all conditions. Full definitions are in Appendix G.

## 7 Results

### 7.1 C1: zero-shot to fine-tuned extraction

Zero-shot prompting is not a viable extractor: macro-F1 is only 0.212 (7-class), with the worst failures on the classes the tracker depends on most. Fine-tuning closes most of this gap, reaching 0.717 (training trajectory in Table 11 and Figure 5, appendix, and summary quality in Appendix P).

### 7.2 Agenda opening and association (C2)

To isolate C2, we feed it the reference events instead of C1 outputs. Exact parent-ID accuracy is 0.896 on the 4,190 child events with a non-null annotated parent (all 207 conversations). The merging, semantic-search, and fallback mechanisms account for the gain over a base tracker, at the cost of over-linking children with no annotated parent (Appendix I). The predicted-C1 integrated run, an end-to-end diagnostic, recovers 193 of 403 annotated agendas, 175 with zero opening delay (Figure 4, appendix).

### 7.3 C2q: exact linking and answerability

Table 1 reports the frozen four-way comparison on the 140 non-training conversations. The C1-v3 verifier was trained on the excluded 67 training conversations. NLI scores are cross-fitted by encounter family, and §8 examines what the verifier contributes.
Length routing shares the same judges as confidence routing but dispatches by reply form: a short affirmative or negative reply is sent to the C1-v3 verifier, and every other reply is accepted when its NLI score reaches τA

Lookahead. Most answers occur within one utterance after the question. Increasing the physician lookahead from 2 to 4 captures answers to 28 additional questions, and wider windows add few more. We therefore use K=4K=4 as the elbow.

Table 1: Held-out C2q routing comparison on 140 non-training conversations (distance-order Top-2, fixed band (0.10,0.75)(0.10,0.75)).

| Route
| Bal. acc.
| Exact ID
| Ans. rec.
| Unans. rec.
| Calls

| Patient questions (n=95n=95, 6 unanswered)

| NLI only
| .737
| .640
| .640
| .833
| 0

| Verifier only
| .755
| .798
| .843
| .667
| 118

| Length routing
| .803
| .607
| .607
| 1.000
| 19

| Confidence routing
| .727
| .775
| .787
| .667
| 20

| Physician questions (n=1,219n=1{,}219, 16 unanswered)

| NLI only
| .655
| .695
| .747
| .563
| 0

| Verifier only
| .680
| .796
| .860
| .500
| 1,475

| Length routing
| .704
| .728
| .782
| .625
| 542

| Confidence routing
| .683
| .812
| .866
| .500
| 255

On the held-out split, length routing gives the highest balanced accuracy for both roles, but by abstaining aggressively at a steep exact-ID cost (Table 1). Since exact, verifiable answer links are the task’s target output (§3), we adopt confidence routing as the primary operating point: the best physician and near-best patient exact-ID accuracy at 17–20% of the verifier-only calls. The statistics support this choice: the length-routing balanced-accuracy lead is not significant, confidence routing is more often correct per question than length routing (Holm-adjusted p≤0.0079p 0.0079 in both roles), and its exact-ID gap to verifier-only is not significant. Length routing’s lead is also brittle to answer phrasing: an N=10 rephrasing pilot that holds the questions, candidate order, and reference links fixed drops it from 1.000 to 0.700, while confidence routing moves 0.040.

Untouched test split and abstention denominators. The 140 held-out conversations include the 20 validation conversations that were used to select the C1 model. We therefore also score the 120 test conversations that model selection never touched. Exact-ID accuracy is unchanged there, at 0.775 for patient questions (n=85n=85) and 0.812 for physician questions (n=1,024n=1{,}024), with 19 and 215 verifier calls (Table 6, appendix). Balanced accuracy there is 0.694 and 0.683, and unanswered recall is 0.600 (3 of 5) and 0.500 (8 of 16). The unanswered denominators on the held-out split are small: 6 patient and 16 physician questions, of which confidence routing falsely accepts 2 and 8. The 43-question analyses in Appendix L draw on the full corpus and are not an independent confirmation of these rates, so unanswered recall should be read as preliminary.

Retention and band selection. Validation-selected bands do not consistently improve on the fixed band, and the threshold sweep trades answerability, exact linking, and verifier cost against one another, so we keep the fixed band (route accounting in Appendix L).

### 7.4 C3 context-policy comparison

Table 2: Comparison of learned context selection and no eviction. Sum. is the mean of the four summary-similarity metrics, AC is Agenda Completeness, and TypeF1 is the mean of the five detection-oriented F1 metrics.

| Setting
| Tokens
| Sum.
| AC
| TypeF1

| Learned-64
| 54.8
| 0.6784
| 0.5186
| 0.6301

| Learned-256
| 247.5
| 0.6852
| 0.4809
| 0.6166

| No eviction
| 413.5
| 0.6833
| 0.4787
| 0.6180

Table 3: End-to-end error analysis on 140 held-out conversations. Status macro-F1 is diagnostic only (column definitions and caveats in Appendix P).

| Condition
| Status
| Link
| First
| Pat.
| Phys.

| Reference C1 (full == bounded)
| 0.276
| 0.789
| 0.938
| 0.727
| 0.683

| Predicted C1, full
| 0.152
| 0.309
| 0.575
| 0.341
| 0.422

| Predicted C1, bounded
| 0.148
| 0.352
| 0.647
| 0.419
| 0.483

#### Unlimited context and larger budgets.

The no-eviction condition retains the most tokens yet scores the lowest Agenda Completeness of all 21 conditions, with summary similarity below the learned policy at B=256B=256 (Table 3). Its other detection scores are mixed rather than uniformly worse, so the consistent cost of unlimited retention falls on agenda completeness. The budget sweep shows the same pattern: from 64 to 256 tokens every strategy improves all four summary-similarity metrics while Agenda Item F1 and the six-metric agenda aggregate decline. More context helps summarization, interferes with agenda detection, and guarantees nothing over selective retention.

#### Policy comparison.

At B=64B=64 the learned policy achieves the highest score on six of the ten primary metrics, including all four summary-similarity metrics, Agenda Completeness, and Detail F1 (Table 8), though heuristic policies stay stronger on several detection metrics. At B=256B=256, Sliding uses 33.37% fewer final-buffer tokens than FIFO while outperforming it on six of the ten primary metrics (Appendix K). Which summaries are retained matters more than filling the available budget. Paired conversation-level bootstrap intervals with Holm-corrected Wilcoxon tests find no significant learned-versus-FIFO difference on any of the ten metrics at B=64B=64 or B=256B=256 (macro-F1 difference −0.005-0.005, 95% CI [−0.013,+0.002][-0.013,+0.002] at 64, Table 7, appendix). The supported claim is that the learned 64-token buffer matches no-eviction at about 13% of the tokens, not that learned selection beats the heuristics on detection.

### 7.5 End-to-end agenda status

Table 3 reports the end-to-end error analysis. The reference-fed full and bounded rows are identical by construction. Two findings stand out. First, swapping reference C1 events for predicted ones collapses parent linking and status F1, and the attribution analysis (§9) traces these errors chiefly to missed agenda openings. Second, under predicted C1 the bounded 64-token context improves four of five metrics over the full buffer despite similar status macro-F1, suggesting that context selection filters extractor noise.
At budget 64, the learned policy leads six policies in detection macro-F1 across all 207 conversations (0.465 vs. 0.462–0.464, C2q excluded), using 85.4% fewer tokens than no eviction (54.7 vs. 374.2). A 10-conversation profile averaged 1.51 s per utterance (p95 3.16 s). C1 used 94.2% of measured time, and C2q verifier calls cost 382 ms versus 24 ms for NLI, making the 83% reduction in §7.3 operationally meaningful. Once an agenda is opened, extraction recall is the remaining bottleneck.

## 8 Ablation and Analysis

#### Verifier routing and candidate ordering.

Every reference answer is present in the distance-order Top-2 candidate sets (89/89 patient and 1,203/1,203 physician), so the remaining errors arise from routing, answerhood, and exact-utterance selection rather than candidate coverage (Appendices J and L).

#### Hindsight versus attention supervision in C3.

On a 120-conversation test set with C1 fixed, we compare BERT-396, supervised by binary BERTScore-0.75 hindsight labels, with Attn-780, supervised by within-timestep attention percentile ranks. Attn-780 achieves higher scores on all ten primary metrics at budgets 64, 100, and 128, and retains an advantage on eight metrics at budget 256. The advantage under tighter budgets suggests semantic similarity to future summaries is an incomplete proxy for the context C1 actually uses. This compares complete policies, since the input representation (source-only versus pairwise) and the supervision change together, so it does not isolate the supervision signal. Details are in Appendix M.

#### Answer-removal analysis.

As a sensitivity analysis of standalone LLM verification, GPT-5.5 and Claude Opus 4.8 are evaluated as sole selectors. Both find the reference answer when it is present (97.4–97.7%), but after the answer utterance is removed they still select another utterance in 16–19% of physician windows, consistent with prior abstention evaluations (Madhusudhan et al., 2025; Lavi et al., 2026) (Table 10, Appendix O). A stronger verifier alone therefore does not solve abstention, which supports confining verification to the uncertain band.

## 9 Discussion

Online clinical agenda tracking is a structured next-state prediction problem, and the end-to-end analysis (§7.5) shows where it fails: with reference extraction, 79% of status errors trace to answer linking, and with the real extractor, 81–84% trace to missed agenda openings, so improving opening recall would reduce the most errors.

#### Selective verification and selective context.

On the held-out split, no single route dominates every endpoint. Length routing abstains best but at a steep exact-link cost, and its lead vanishes under rephrasing. The confidence band therefore provides an accuracy–cost operating point, not a universal optimum, and a stronger verifier alone is not a substitute for abstention. Context selection shows the same pattern: more context does not help, and under a noisy extractor bounded selection beats the full buffer. Summary quality and agenda coverage diverge across policies, which motivates selection signals that encode agenda structure (§7.3–§7.5, §8).

#### Patient–provider conversation dynamics.

Our annotations quantify patterns the clinical-communication literature has described qualitatively, and the failure modes are asymmetric: when a physician’s question fails, the patient has usually tried, replying topically adjacent but off-target (15 of 29 reviewed non-answers, versus 3 of 14 patient-side). When a patient’s question fails, the physician has usually not tried, deflecting rather than answering. Physician questions largely resolve themselves, so an agenda tracker is most useful for protecting the patient’s side, where reliable abstention matters most. The full analysis and caveats appear in Appendix N.

#### Limitations.

All experiments use a single corpus derived from ACI-BENCH, because real clinical conversations are rarely recorded and difficult to share (Yim et al., 2023). Its dialogues are expert-created and role-played, so the conversational patterns we report are those of constructed encounters, and generalization across specialties, institutions, and visit types is untested. The labeled unanswered-question set is thin, with 14 patient and 29 physician questions corpus-wide. Two annotation choices also matter. The guidelines admit content absent from the clinical note only when it is clinically relevant, so agenda openings never documented in the note may be under-annotated. Agenda openings are also the class on which annotators agreed least (κ=0.534 so part of the opening-recall deficit may be label noise rather than extractor error. The synthetic conversations are generated by a language model and were not reviewed by clinicians. On the evaluation side (Appendix P), the end-to-end status F1 is an error-propagation analysis over a 144-node subset rather than a fixed-population per-turn benchmark. C2q cannot see answers beyond its four-utterance window, and significance testing covers only the routing and context-policy comparisons.

#### Deployment risks.

ATLAS is a documentation-support aid, not a clinical decision system. An unanswered flag is window-relative. Ten of the 14 patient questions labeled unanswered are answered later in the encounter, so a live system would alert on delayed answers as well as missed ones. The foreseeable harms are alert fatigue and over-reliance on tracked status in place of clinician judgment. On-device execution keeps transcripts local, but deployment would require prospective evaluation with clinicians, alert thresholds calibrated to the visit, and an interface that exposes the linked utterance behind every status so that clinicians can verify it.

## 10 Conclusion

ATLAS models clinical agenda understanding as a streaming transition over a persistent structured state under a bounded working context. On the 140 conversations outside verifier training, confidence routing reaches 0.775 patient and 0.812 physician exact-link accuracy while reducing verifier calls by about 83% relative to verifier-only, and a learned 64-token context matches unbounded retention at about 13% of the tokens. The same accuracies hold on the 120 test conversations that model selection never touched. These are component results obtained with reference-fed inputs. The integrated tracker recovers 193 of 403 agenda openings, so reliable end-to-end tracking is not yet established, and agenda-opening recall is the bottleneck to close first. Future work includes a fixed-population, per-turn evaluation of the integrated tracker, broader annotation of unanswered questions, and deployment on live recorded encounters.

## Acknowledgments

This work was supported by Institute of Information & communications Technology Planning & Evaluation (IITP) grant funded by the Korea government(MSIT) (RS-2025-25457342, Development of scale-out cloud that interconnects micro data centers). We thank Sameer Bhatti, Sydney Pugh, and Kevin B. Johnson, our collaborators on the earlier feasibility study of real-time agenda setting (Jang et al., 2025) that motivated this work.
