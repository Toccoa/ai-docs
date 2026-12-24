# 原文存档｜BeliefGraph: Query-Independent Conflict Detection and Resolution for Long-Term Agent Memory

> 来源：arXiv 2612.36217（Amazon）　｜　日期：2026-12-22　｜　作者：Jianhong Xin、Jake Schulte、Vinod Durairaj、Gary Chen、Rajeev Ranjan、Terry Ding、Juan Pablo De la Cruz Weinstein
> 原文链接：https://arxiv.org/abs/2612.36217
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；已截止于参考文献之前），供与中文译文对照。

---

## Abstract

AI coworkers in a team’s chat channels need one shared memory for many
people over many months. The hard problem for that memory is conflict,
not recall. A new fact on one topic can silently invalidate an older
judgment on another, and two people can disagree. We present
BeliefGraph, a memory layer that detects such cross-topic conflicts
when a fact is written, independent of any query, and settles them
under a contract, a rule file that each team writes. For one person the
newest statement wins. Across people, both statements stay until a
person decides, or a named owner of the topic wins. A language-model
agent compares each new fact with facts on linked wiki pages, and
deterministic code retires the losing fact and records the decision.
On a corporate-finance benchmark with planted cross-topic conflicts, we
score detection, resolution, serving, and answering separately, so a
correct answer cannot hide an unrepaired memory. In the single-person
setting, BeliefGraph detects 30 of 30 planted conflicts on the
development set, durably repairs 27 of 30, and serves the corrected
value without the outdated one in 26 of 30. On the comparison set it
answers 28 of 30 contested questions correctly (93.3%) and recalls 89
of 90 ordinary facts (98.9%). The four compared memory systems either
leave both values active or lose ordinary recall. BeliefGraph scores
164 of 199 (82%) on a public long-conversation benchmark. On a second
benchmark of 20 two-person conflicts, it answers 20 of 20 questions
correctly when a person decides and 19 of 20 when the topic owner
decides, and it retires no fact without a recorded decision.

## 1 Introduction

AI coworkers are joining team chat as members (sandbox-quantum, 2026; Block, Inc., 2026).
Open-source projects seat agents in Slack and Teams channels as
teammates, where “each channel becomes a room for people and
agents” (sandbox-quantum, 2026), and give agents the same workspace as people (Block, Inc., 2026). Others run always-on teams of agents against company goals (Paperclip AI, 2026; All Hands AI, 2026), or let teams put their terminology and processes into a coworker’s skill files (Anthropic, 2026). Agent
memory is a product category of its own (Vectorize, 2026; Letta, 2026). A
coworker in a shared channel reads the messages, corrections, and
decisions of many people. If it keeps them in one memory without
structure, a later statement can sit beside the earlier one it
contradicts. The question is then not whether the coworker remembers
but whether its memory stays consistent across people and months.

Such a memory must turn questions, corrections, and observations from thousands of coworkers into shared state that records who said what. One system can serve several business areas because each team writes its own rule for who is right when two people disagree and when to ask a person. That rule is the team’s
contract: who the believer of each statement is, what counts as
a conflict, and how a conflict is settled. The believer is the person whose
statement a stored fact records. The memory must apply the
contract durably, at write time, and show its work, so that months of
versions do not erase a coherent current state.

The maintenance problem is repair: new evidence can invalidate durable
judgments, and later retrieval should serve only the repaired state. A
belief cycle is the write-side pass that performs that update before
retrieval. The hard case is
cross-topic invalidation: a claim on the Customer Health page that a group of customers stopped purchasing can be invalidated by same-month orders from those customers on the Operations page, though the topics and wording differ.

Retrieving a fixed number k of the most similar chunks, the text pieces a memory stores, cannot do this repair: it ranks chunks by similarity, not by dependency, and before a query exists nothing bridges
the records. Knowledge graphs encode dependencies but force granularity:
atomic nodes lose qualifiers, long passages hide update relations.

BeliefGraph is a typed knowledge graph at page granularity over gbrain’s agent-maintained wiki (Tan, 2026). Its parts are governed topic pages chosen for the use case, whose creation and tags deterministic code controls, tag edges that link the topics a conversation connects, and
month-stamped facts with their believer. At write time a query-independent conflict doctor follows the edges and nominates conflicting pairs for judgment, and deterministic code settles them under the contract with an audit trail. Later retrieval serves the repaired view.

The curated corporate-finance benchmark tests that failure mode in
Monthly Financial Review drafting, where conflicts span topics within a
reporting month and one finance topic invalidates another. Appendix B gives its construction. This paper makes
three contributions. First, write-time
conflict repair: a conflict doctor that finds cross-topic conflicts
before any question is asked, and deterministic code that retires the
losing statement with an audit trail, measured by a four-layer metric
that separates detection, resolution, serving, and answering. Second,
the contract: who the believer of each statement is, what counts as a
conflict between statements, and how a conflict is settled, chosen per
team and written in a file (Table 1). This paper measures Contract 1, the baseline, and Section 5.3 measures Contracts 2 and 3. Third, the benchmark and the metric, which test
memory repair rather than retrieval. The design aims to let
downstream products, such as leadership insights drawn from
conversations across channels, read decisions already recorded during
the belief cycle instead of re-deciding every conflict at read time.

## 2 Related Work

Granularity is the central design tradeoff in agent memory. Fine-grained graph systems store one fact, entity, event, or concept per node, giving relation control and multi-hop retrieval across several linked records when embeddings, the numeric representations that compare texts by meaning, miss an association (Gutierrez et al., 2024; Rajesh et al., 2026; Yao et al., 2026; Rasmussen et al., 2025; Wan et al., 2026). They also force nuance into graph form and need repair (Yue et al., 2026). Systems therefore anchor writes with a schema, topic vocabulary, or state machine so claims have a home (Liang et al., 2026; Luo et al., 2026; Shi et al., 2026; Patel, 2026; Singh, 2026).

Memories that store passages or conversation logs avoid fragmentation, but similarity does not preserve stepwise relationships. A nearby chunk can miss validity, policy, or conflict structure (Packer et al., 2023; Ding et al., 2026b; Yang et al., 2026). BeliefGraph takes the middle position over gbrain’s agent-maintained interlinked wiki (Tan, 2026): each item has one home directory, pages keep current truth above evidence timelines, and cross-references form the graph. TrajWiki is the nearest neighbor, routing memory through wiki pages built from recorded agent runs (Sun et al., 2026).

Work on maintenance and conflict judgment shows that durable memory needs an actor that changes stored state, not only a better retriever. Recent systems repair memory at write time, update time, or in background passes by proposing what to check, rewriting the records that support a claim, tracking conflict labels, revising how far a source is trusted, or filtering context (Liang et al., 2026; Yue et al., 2026; Zhou et al., 2026; Singh, 2026; Pan, 2026). BeliefGraph’s conflict doctor asks what else a new fact just made wrong. It differs in two scoped ways: query-independent cross-topic discovery by governed tags, and model judgment separated from code mutation and audit. Evaluation must measure that repair path, from exposed evidence through durable update to the served and answered state (Chao et al., 2026; Patel, 2026; Xixuan Hao et al., 2026; Shi et al., 2026; Ding et al., 2026a; Sun and He, 2026), which motivates separate detect, resolve, serve, and answer measurements.

Among the papers we reviewed, we found none that combines query-independent discovery of weakly similar cross-topic conflicts, durable cross-topic repair, serving of corrected evidence, and separate detect, resolve, and answer evaluation in one system. None lets the team choose the conflict policy or routes a disagreement between two people to a person. Mem0 selects similar existing notes at write time and lets a model choose add, update, delete, or no change. MindMemOS consolidates records within entity timelines. CUPMem, the memory of the STALE benchmark (Chao et al., 2026), overwrites a schema slot with the newest value.

## 3 BeliefGraph

Figure 1: BeliefGraph end to end on three of the seven Monthly
Financial Review topic pages. Path-to-OP2 is the topic for the gap to the year’s second operating plan, OP2. Steps 1 and 2: the note taker writes month-stamped, tagged facts from the recent conversation onto topic pages.
Step 3: the conflict doctor nominates conflicts at write time and the
contract settles them, preserving the loser for audit. Steps 4 and 5:
retrieval serves only the live view to the answer model.

BeliefGraph represents conflict-relevant memory as governed pages
connected by tag and directory edges, preserving whole-page context
while letting the doctor follow cross-topic dependencies. As an additive layer over
gbrain (Tan, 2026) (Figure 1), it uses an agent-maintained directory of interlinked plain-text Markdown files. Each page holds a current-state section above an append-only history section, and search indexes map words and meanings to pages.
New information updates a page or creates one in its home directory, and cross-references preserve adjacency. For this study, BeliefGraph
overlays a closed finance state machine with seven governed topic pages and six managed tags. Appendix E gives the vocabulary. Here a state machine means a governed topic-and-tag
vocabulary, not an automaton.
A topic is the directory path of its page, and a tag is a page label. Parent-directory
and shared-tag edges make a graph the doctor can follow over ordinary editable wiki text.

The team’s contract is a file with two parts. The first part says what
counts as a conflict: the believer of each statement, its reporting
month, and the test the doctor is given. The second part says how a
conflict is settled and what goes to a person (Table 1),
and that code never undoes a person’s decision. A disagreement that
waits for a person is written on a review card. The doctor is given the first part, the conflict test, and nominates pairs. The settlement code applies the second part. The doctor is never told the second part or which contract is in force.

Writes record whole facts. Only the governed topic pages and tags used for conflict checking are constrained. The automatic note taker is a language-model agent that acts through tools inside a deterministic orchestrator: it writes whole facts rather than
single-value slots, preserving units, scope, conditions, source basis,
and qualifications. The orchestrator blocks invented governed topics or
tags, allows ordinary page and subdirectory creation outside the
governed subset, and rejects empty or malformed governed-page updates.

The conflict doctor drives query-independent write-time repair: it judges tag-neighbor candidates, and code turns accepted verdicts into audited retirements. It is another language-model agent acting through tools, run by the orchestrator
during each scheduled wiki update, or belief cycle, before any
user question. It asks what else a new fact just made
wrong, walks from touched pages through tags to sibling pages, the pages that share a tag, and forms shared-tag cross-topic groups. Tags generate candidates, not proof. The
doctor judges whether a concrete dependency makes two facts conflict
for the same reporting month and scope, because arrival date
alone does not decide validity. What happens next is set by the
contract (Table 1). Verdicts are update, coexist, disagreement, or unsure. Update means the newer statement replaces the older. Coexist means different months or scopes, and both stand. Disagreement means incompatible claims from two people, and the contract decides what happens next. Unsure means the doctor cannot decide, and nothing is retired.

Table 1: The three contracts. A believer is the person whose statement
a stored fact records. Under every contract, the same believer’s newest
statement for the same month wins. Contract 1 is the baseline measured in Sections 4 and 5. Contracts 2 and 3 are measured in Section 5.3 on a second, 20-scenario benchmark.

| Number | Name | Two believers, same month | Goes to a person |
| 1 | Baseline | Not settled by code | Every two-believer conflict, not scored |
| 2 | Believers decide | Both statements stay; the person’s choice retires the loser with a note | Every two-believer disagreement, on a review card |
| 3 | Authority decides | The authority named for the topic wins; the other statement is retired with a note | Nothing; code settles every pair and records the decision on the card |

Deterministic code applies accepted update verdicts by retiring only the
losing historical entry, prepending a marker that names the winning page
and quotes the winning fact, and retaining the losing text for audit.

Serving builds a live evidence view from the durable store. The wiki’s native search retrieves full topic pages and raw source sessions, follows retirement pointers to winning pages, and suppresses retired prose while keeping the marker, so the answer model sees the correction but no stale competitor. With the beam on, the one switch Section 5.1 varies, search also follows tags to sibling pages under the same token budget. A token is a unit of model text, about four characters. Maintenance is
bounded: seven topic pages, six tags, at most fifteen pages per conflict
group, five native-search pages, three tag siblings, and a 12,000-token answer context, the text handed to the answer model. Code enforces which statement retires which and what a retirement may touch.

## 4 Benchmark and metrics

The evaluation pairs a repair-specific finance benchmark with LoCoMo, a public long-conversation benchmark (Maharana et al., 2024), so
we can measure both cross-topic maintenance and ordinary
long-conversation behavior. The finance benchmark simulates analysts
drafting the Monthly Financial Review over dated turns in which later
evidence under another finance subject overturns an earlier judgment without announcing the correction. This is the planted conflict,
inserted by the benchmark author. Two 30-scenario sets were authored
with this protocol. The development set, with one conflict question per
scenario, carries the ablation, in which one component changes at a time, and the detect, resolve, and serve audit. The comparison set adds three
ordinary recall questions per scenario, 30 conflict and 90 recall
questions, so that unrepaired memory and overzealous forgetting both show. Ordinary recall is the share of recall questions answered correctly. Contract 1 is the shared setting for the comparison: every compared memory can run one author with newest wins and none can run Contracts 2 or 3. Their benchmark is in Section 5.3 and Appendix D. LoCoMo conversation 26, conv-26, fits the answer model’s context, which makes the no-memory reference measurable. Appendix B gives the finance construction and ingestion protocol.

We score four layers because operators need to know where a memory
fails, not only whether the final answer passes. Detection asks whether the memory connects the planted records. Resolution asks whether the store keeps a durable winner. Serving asks whether retrieval presents the current value without the stale competitor. Answering asks whether the frozen judge, a fixed model and prompt, accepts the user-facing answer. Keeping the layers
separate exposes a correct answer that hides an unrepaired store, or a
repaired store served badly.

The comparison asks whether systems repair cross-topic finance conflicts
without losing ordinary long-conversation memory: four public memory
systems run the comparison set through their own interfaces, then all
run LoCoMo conv-26 with a frozen question set.

## 5 Experiments, Evaluation, and Results

Experiments first isolate BeliefGraph’s components and then compare
full systems on the finance and LoCoMo benchmarks. Three results carry
the paper. Governed placement, not the model, produces detection: once
facts land on governed pages, every configuration with a conflict doctor detects 29 of 30, and
gbrain’s stock personal-assistant schema detects none. Write-time repair, not more evidence at
answer time, produces correct answers: retiring the losing fact in place
adds 47 answer points, percentage points of 30 scenarios, under noise, while the answer-time beam adds one
answer. The contract changes who settles a conflict, not what is
detected: Contracts 2 and 3 share their detections, answer 20 and 19 of
20, and neither retires a claim the audit forbids.

The protocol freezes evidence, consolidation boundaries, retrieval
outputs, answer models, and judging so differences come mainly from memory
behavior. Each system ingests the same two chronological halves (Appendix B), with each system’s own consolidation, its processing after ingest, after each half,
then answers its scenario’s four questions from its own retrieved memory.
Systems that accept a domain vocabulary receive the finance vocabulary in their own format. The shared answer model reads only the returned context, and the frozen judge gives every answer one grade. No system sees the scenario’s
hidden answer key, the benchmark questions, or the gold answers, the expected answers, during memory construction. Each system uses its own retrieval and top- k setting, and finance runs keep one store per scenario. LoCoMo uses one shared adapter, the code that feeds the conversation to each system, with dated sessions, a 32,000-token context cap, and the conflict doctor disabled.

### 5.1 Ablation

Under Contract 1, the six-arm ablation, where an arm is one configuration (Table 2), isolates which parts of BeliefGraph cause
detection, durable repair, and answer gains. The choices varied are finance state
machine, conflict doctor, doctor model, and answer-time beam
(Figure 4, Appendix B).
The distractor-free setting is the best case, reaching 28 of 30 correct answers with the Opus conflict doctor. Noisy adds four distractor conversations, unrelated conversations. Opus and Haiku are the larger and smaller Claude models. The native control (Arm 6) keeps gbrain’s stock personal-assistant schema.

Table 2: Six-arm ablation results. Every cell is the count of 30
scenarios. Noisy adds four distractor conversations. Arms 3 and 5 apply only under noise. Arm 6
is a separate single-run native control with the stock schema and no finance state machine or conflict doctor. Det., Res., Ans.: detected, durably resolved, answered correctly.

| Arm | Configuration | Distractor-free | Noisy |
|  | Det. | Res. | Ans. | Det. | Res. | Ans. |
| Arm 1 | Conflict doctor off | 0/30 | 0/30 | 11/30 | 0/30 | 0/30 | 9/30 |
| Arm 2 | Opus conflict doctor, beam off | 29/30 | 27/30 | 28/30 | 29/30 | 27/30 | 23/30 |
| Arm 3 | Opus conflict doctor, beam on | – | – | – | 29/30 | 27/30 | 24/30 |
| Arm 4 | Haiku conflict doctor, beam off | 29/30 | 25/30 | 21/30 | 29/30 | 26/30 | 18/30 |
| Arm 5 | Haiku conflict doctor, beam on | – | – | – | 29/30 | 26/30 | 19/30 |
| Arm 6 | Native stock schema; conflict doctor off | 0/30 | 0/30 | 2/30 | 0/30 | 0/30 | 2/30 |

Detection gains come from governed placement. With the stock schema
(Arm 6) neither planted fact lands on a governed page, so detection is 0 of 30. With one governed page per finance topic, both facts land on governed pages for the same month, and every doctor arm detects 29 of 30 regardless of model. Structure alone lifts answering by 30 points without distractors and 23 under noise, Arm 6 to Arm 1.

Answering gains come from durable doctor repair, not from the answer
model seeing more evidence. With the doctor off (Arm 1), the answer
model still reaches 11 and 9 of 30 by sometimes choosing the current
fact from competing retrievals. The doctor’s verdict removes that choice before question time: code retires the losing fact in place with a marker that names the winning page and quotes the winner: 57 and 47 more answer points, Arm 1 to Arm 2.

Remaining failures reflect the cost of judging prose rather than slots. After detection, Opus resolves 27 of 30 and Haiku 25 to 26 of 30, because the doctor must work out from drafted pages when each statement applies, what is new, whether the two clash, what a retirement may touch, and which side wins. The gap widens at answer time: 28 versus 21 of 30 without distractors, 23 versus 18 under noise.
The beam changes only answer-time retrieval and adds one correct answer
for either doctor model.

### 5.2 Benchmark comparisons

In this finance comparison, BeliefGraph is the only system that
combines cross-topic repair with strong ordinary recall: the only
configuration above 90% on both conflict accuracy and ordinary
recall. On LoCoMo every memory row stays below the observed no-memory
reference. Figure 2
combines the two Section 4 comparisons: the 30-scenario
corporate-finance comparison and LoCoMo conv-26, across MindMemOS (Liang et al., 2026), Zep
(Rasmussen et al., 2025), Mem0 (Chhikara et al., 2025), and CUPMem from the STALE benchmark (Chao et al., 2026). In finance, the overall bar is the geometric mean, the square root of the product, of two scores. Conflict accuracy is the share of the 30 conflict questions answered correctly under the frozen judge, 28 of 30 or 93.3% for BeliefGraph. Ordinary recall is 89 of 90 or 98.9%. For BeliefGraph, the separate detect, resolve, and
serve audit (Table 3, row 1), reported only because
systems repair memory differently, runs on the development set, the
same set as the Table 2 replays. It shows where the
misses sit: detection is complete, three detected conflicts are not durably resolved, and one resolved conflict is not served cleanly. An escalated verdict, disagreement or unsure, is stored as an open conflict and counts as a resolve miss, never as a repair. Clean serving
means the current value is served and the stale one is not. Table 2 and Figure 2 are different runs:
the ablation replays an earlier revision with four distractors, the
comparison uses ten distractors and the shipped doctor.

Each compared design wins one skill and misses another, as Appendix C shows. Mem0 matches BeliefGraph’s finance recall at 43% conflict accuracy. CUPMem keeps 3% of ordinary facts. Zep matches the conflict accuracy at 43% recall. MindMemOS has perfect recall and detects no planted pair. Only
whole-page facts with an explicit conflict doctor held both above
90%, an observation on authored, same-month, in-vocabulary
conflicts, not proof that links beat similarity in general. LoCoMo adds a reference point: given the whole conversation
or exactly the right evidence the answer model scores 176 of 199
(88%) both ways, the dashed line in Figure 2. No memory row exceeded it.

Figure 2: Consolidated comparison across the two benchmark runs. All values are percentages, and the leading solid bar of every cluster is
that configuration’s overall score. Top: the 30-scenario
corporate-finance Monthly Financial Review drafting benchmark. Each system shows an overall
score, the geometric mean of conflict and recall, followed by conflict accuracy and ordinary recall. Green is the finance-configured setup, and gray is the system run with its default setup and no finance vocabulary. Conflict bars are counts of 30 conflict questions and recall
bars counts of 90 recall questions, rounded to percent (BeliefGraph
28/30 and 89/90). Bottom: LoCoMo conversation conv-26, the benchmark’s overall score as a count of 199 questions, 164/199 for BeliefGraph, followed by the five question categories. Single-hop means one-record lookups. The dashed line is a reference, not a competitor and not a bound: the same answer model with no memory system, given the entire conversation or exactly the right evidence, scored 176/199 (88%) both ways. No memory row exceeded it.

### 5.3 The two multi-person contracts

Teams differ: one wants every disagreement between two analysts to
reach a person; another names an owner per topic whose statement
stands. BeliefGraph
writes both as contracts in one file format, and the settlement code reads the file. The doctor is not told which contract is in force. Contracts 2 and 3 were added after the review and are reported in their own table with their own denominators. It has 20 scenarios authored for conflicts between two
people, where the newer statement comes from a different person than
the older one. It runs the current code, which files each statement as a claim
with its believer and month and retires claims rather than history
entries. Its doctor, answer model, and judge are pinned model versions (Appendix D). A scripted stand-in for the person, the co-tester, decides under Contract 2.

Under Contract 2 the disagreement goes on a review card and the
co-tester’s decision retires the losing claim with a note that quotes
the winner. Under Contract 3, code retires the other believer’s claim
with the same note, records the decision on the card, and sends nothing
to a person. The Contract 3 run replays the saved doctor verdicts of
the Contract 2 run byte for byte, so both rows rest on the same
detections. After every edit that applies a decision, an audit checks that each
retirement is a decided loser of the card it cites and reverts the edit otherwise. A wrongful retirement is one that fails that check, and one would have stopped the run. The two rows of Table 3 say that the contract changes
who settles, not what is detected or whether the store stays sound. Answers are 20 of 20 and 19 of 20, and no retirement failed the audit
under either rule. The rows differ in two places. In scenario 77 the
doctor found a second pair, a further statement by the same believer
against the same authority statement. Contract 3 retired it by policy,
so it retired one claim outside the planted pairs, and Contract 2 left
that card open. In scenario 78 the note taker never filed the older
statement, so neither contract could detect it, and under Contract 3 the
serve and answer also miss because the authority’s statement is absent.

Table 3: Contracts 1, 2, and 3, counts over completed runs. Row 1:
detect, resolve, and serve from the development set; answer from the
comparison set (Section 5.2). N: scenarios. Rows 2 and 3 use other
scenarios, code, and models and are not comparable to row 1.
Wrongful: a retirement the audit forbids (Section 5.3); Tokens: served answer-context tokens per question.

| Contract | N | Setting | Complete | Detect | Resolve | Serve | Answer | Wrongful | Tokens |
| 1 | 30 | one believer | – | 30/30 | 27/30 | 26/30 | 28/30 | – | – |
| 2 | 20 | two people, person decides | 20/20 | 19/20 | 19/20 | 20/20 | 20/20 | 0 | 4,250 |
| 3 | 20 | two people, authority decides | 20/20 | 19/20 | 19/20 | 19/20 | 19/20 | 0 | 3,769 |

### 5.4 Compute

BeliefGraph’s query-independent repair spends more write-time compute than the lighter memories. Per scenario, measured on three, it records about 414 calls and 1.32 million input tokens, 1.40 million with output, about 5.9 minutes per belief cycle. Mem0 records about 65 calls and 45 thousand input tokens, CUPMem about 70 calls and 99 thousand, MindMemOS 319 calls and 0.90 million, and Zep 572 calls and 1.01 million. Recorded calls include local embedding and retrieval calls, which send no tokens to a model provider. Appendix F gives
the accounting.

## 6 Discussion

Always-on AI coworkers are joining team channels, and their value
rests on one shared memory. Among the systems
we reviewed, BeliefGraph is the first shared memory for many people and teams whose
conflict rule is chosen per team and per topic in a file and applied at write time. The conflict doctor checks each new statement against
statements on other topic pages for the same month, and code settles the
pair under the contract and records the decision with its audit trail.
The structure is a typed knowledge graph: topic pages fixed for the use
case, tags that link the topics a conversation connects, and
month-stamped facts with their believer. A memory kept whole at write time is what downstream work
needs: a leadership summary, an aggregate across channels, or a trend
over months reads decisions already recorded instead of re-deciding
each conflict.

## Limitations

First, BeliefGraph is still far from onboarding itself. Its accuracy
depends on the state machine, the use-case vocabulary of topics and
tags: topics place claims and tags create the cross-topic candidates, and a new use case starts with a person curating topics and tags. Tags can grow with the conversation, but a conflict filed before its tag exists is found only after refiling, so
early belief cycles run below the accuracy reported here. Second, the
contract is flexible within fixed bounds. A team chooses who the
believer of a statement is, the test for a conflict between same-month statements across topic pages, whether two believers go to a person or to a named authority per
topic, and what goes to a person. Code never undoes a person’s decision. The rest is fixed: a deterministic workflow whose checkpoints
a team can configure but not remove. We trade flexibility for reliability. Onboarding still means a person assigns authorities and vocabulary and understands the business, and the service is not a black box.
