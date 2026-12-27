# 原文存档｜Surface, Pairwise, or Joint: When to Escalate Context Selection under Reducible Uncertainty

> 来源：arXiv 2612.41020　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.41020
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

When a language agent’s history exceeds its context budget, selecting what to retain is challenging because message-level scores can favor repeated information, while pairwise
values can miss redundancy that emerges only across larger sets. Existing methods retrieve memories using recency, importance, and relevance, page information between active context and external memory, and link memory notes. However, they remain limited in certifying whether a fixed-size selection preserves task information carried jointly across messages. We introduce Certified Escalation (CE), which uses a certificate to establish when a fixed-size selection maximizes retained task information. We first characterize a hierarchy of surface, pairwise, and joint queries that guides CE to detect redundancy through pairwise comparisons, check representatives with a joint certificate, and trigger a targeted audit upon rejection. Under exact queries, acceptance guarantees optimality for monotone submodular objectives, while auditing recovers an optimum on the analyzed recap and disjoint copy-plus-recap families. With prompted judges, the same check provides a practical stopping test for language agents. We further separate selection omission from compression loss under a shared word budget, showing why compression alone cannot recover information lost during selection. Across controlled tasks and agent benchmarks, CE improves answer accuracy and evidence retention over query-agnostic compression.

#### Keywords:

### 1. Introduction

Three panels. Panel 1 lists six candidate messages; a bracket marks the first two as COPY and keeps e1. Panel 2 shows the representative set R and the joint test f(R) equals the sum of singleton values, which fails because the set holds 4 facts against 5 singleton values; a dashed, untaken branch says that a pass would keep the top K representatives and stop. Panel 3 scans e1, e3, e4, e5, e6: e1, e3, e4 add one fact each and are kept, e5 adds nothing and is skipped, e6 fills the slot, giving an optimal window of four facts.

Figure 1. Certified Escalation on a running example (K=4K{=}4).
(1) Pairwise values mark e1,e2e\_{1},e\_{2} as COPY (two statements of one
meeting time) and every other pair as INDEP, so CE keeps one
representative per block. (2) One joint query tests whether the
representatives RR are additive. Message e5e\_{5} is a consistency check
(reporting agreement) between e3e\_{3} and e4e\_{4}, so RR carries four facts
against five singleton values and the certificate rejects (without e5e\_{5},
it would pass and CE would stop). (3) The audit keeps a message only if it
adds information, so it skips e5e\_{5} and fills the freed slot with the
private fact e6e\_{6}.Three panels. Panel 1 lists six candidate messages; a bracket marks the first two as COPY and keeps e1. Panel 2 shows the representative set R and the joint test f(R) equals the sum of singleton values, which fails because the set holds 4 facts against 5 singleton values; a dashed, untaken branch says that a pass would keep the top K representatives and stop. Panel 3 scans e1, e3, e4, e5, e6: e1, e3, e4 add one fact each and are kept, e5 adds nothing and is skipped, e6 fills the slot, giving an optimal window of four facts.

Large Language Model (LLM) agent teams and long-lived assistants
accumulate histories
that can exceed the context available for the next decision
(Guo et al., 2024; Zhang et al., 2025).
Selection is challenging because a message’s value depends on what
else is retained (Nemhauser et al., 1978; Krause and Guestrin, 2005):
relevant restatements or consistency checks can crowd out unique evidence.
Inspecting these relations incurs additional cost.
A coordinator must therefore decide both what to retain and how much
relational evidence to gather before committing the next context.

Existing works organize and recover candidate evidence
through retrieval, external memory management, structured notes,
and the integration of memory with reasoning
(Park et al., 2023; Zhong et al., 2024; Packer et al., 2023; Sumers et al., 2024; Xu et al., 2025; Zhou et al., 2025).
Evidence use is sensitive to distractors and prompt position
(Liu et al., 2024; Shi et al., 2023), while LongMemEval measures
retention across long interactions (Wu et al., 2025).
However, organizing relevant memories does not by itself certify
that a bounded selection maximizes retained task information.
What remains is which bounded window is best, given only the
relations inspected so far.
Further queries narrow that uncertainty without observing the task
state.
The values those queries read have diminishing returns when a
repeated or implied fact adds less after related messages are already
kept, and submodular optimization is the framework for that case.
With full access to set values, greedy selection achieves a
(1−1/e)(1-1/e) approximation guarantee
(Nemhauser et al., 1978; Krause and Guestrin, 2005),
while sample access and adaptive queries limit what can be guaranteed
(Balkanski et al., 2017; Balkanski and Singer, 2018). Downie et al. characterize the limits of
low-order access and develop pairwise selection algorithms.
Pairwise evidence can identify repeated information but miss
higher-order redundancy (Downie et al., 2023). Suppose AA and BB are
two independent facts, and CC reports their parity (for example, a
consistency check on whether AA and BB agree). Each pair is additive,
yet CC adds nothing once AA and BB are both kept.
Joint queries can expose this dependence, but evaluating every
feasible window would be costly.

This selection problem becomes more consequential when chosen
messages are compressed into the next context (Xu et al., 2024).
A compressor operating only on those messages cannot increase
the task information they contain
(Cover and Thomas, 2006).
Before this handoff, the coordinator can still inspect message
relations and revise the window.
The central decision is therefore whether the available evidence
is sufficient to commit the selection or whether to inspect further:

To address this question, we introduce Certified Escalation
(CE), a context selector that gathers evidence about message relations
within a retrieved candidate pool
(Fig. 1).
CE uses progressively richer queries to construct a bounded window,
check a sufficient stopping condition, and audit selections that
remain uncertified.
We establish guarantees under exact set-value access and evaluate
prompted-judge implementations through evidence retention,
downstream answer accuracy, and query cost.
Our main contributions are as follows:

• 
An Instance-Level Stopping Certificate.
For any normalized monotone submodular objective with exact
query access, we prove that one additional joint query over the full
representative pool obtained from a valid pairwise COPY/INDEP
partition suffices to certify optimality under a KK-message
budget (Section 4).

• 
Access Limits and Audit Guarantees.
We construct mutual-information instances on which deterministic
surface-only selection retains at most 1/K1/K of the optimum, and for
every randomized pairwise-only selector there is an instance with
expected ratio O⁡(log⁡K/K)O( K/K).
The audit uses at most nn additional nested-set
queries and recovers the optimum on the analyzed recap menus
and their disjoint combinations with copy blocks and independent
private facts, where nn is the candidate-pool size
(Sections 3 and 4).

• 
Selection Before Compression.
We separate selection omission from compression loss and
evaluate CE through exact-oracle tests, controlled agent
histories, and LongMemEval-S, reporting evidence retention,
answer accuracy, and query cost under matched summary budgets
(Section 5).
On a 200200-item LongMemEval-S subset, CE improves
accuracy from 0.7750.775 to 0.8400.840 over a retrieval-and-summary
control with the same window size and summary budget.

### 2. Related Work

Agent Memory and Context Construction.
LLM agents retrieve experiences using recency, importance,
and relevance (Park et al., 2023), while MemoryBank updates
memory strength through forgetting and reinforcement
(Zhong et al., 2024).
MemGPT manages transfers between active context and external memory,
and Cognitive Architectures for Language Agents (CoALA) organizes
memory components within an agent architecture
(Packer et al., 2023; Sumers et al., 2024).
Agentic Memory (A-Mem) links and revises structured notes, Mem0 extracts and
consolidates conversational facts, MEM1 learns compact state
updates that integrate memory with reasoning, and coarse-to-fine
grounded memory extracts actionable tips from experiences for planning
(Xu et al., 2025; Chhikara et al., 2025; Zhou et al., 2025; Yang et al., 2025).
Long-context diagnostics assess evidence use under prompt position
and distractors (Liu et al., 2024; Shi et al., 2023), and
LongMemEval measures retention across interaction histories
(Wu et al., 2025).
While these approaches manage persistent memory, CE seeks to certify
the most informative fixed-size window from retrieved candidates
under exact queries before compression.

Submodular Selection with Access Limits.
Classical value-oracle methods compare conditional marginal gains,
with adaptive, matroid, and distributed formulations addressing
sequential observations, resource constraints, and coordination
(Nemhauser et al., 1978; Fisher et al., 1978; Golovin and Krause, 2011; Calinescu et al., 2011; Singh et al., 2009; Corah and Michael, 2019).
Conditional independence supports submodular mutual-information
objectives in sensor placement
(Krause and Guestrin, 2005; Krause et al., 2008).
Other studies examine query complexity, sampling and adaptivity
(Nemhauser and Wolsey, 1978; Badanidiyuru and Vondrák, 2014; Balkanski et al., 2017; Balkanski and Singer, 2018),
noisy values and approximately submodular objectives
(Singla et al., 2016; Hassidim and Singer, 2017; Horel and Singer, 2016),
or feedback-driven set cover (Guillory and Bilmes, 2010).
Closest to CE, Downie et al. use pairwise values to approximate
marginal gains, establish low-order access limits, and derive
post-hoc performance bounds under supermodularity of conditioning
(Downie et al., 2023).
In contrast, CE checks additivity of the full representative pool
from a valid COPY/INDEP partition with one additional joint query:
acceptance certifies optimality under exact normalized monotone
submodular values, while rejection triggers an audit optimal on
the analyzed recap menus and their disjoint combinations with
copies and private facts.

### 3. Problem and Limits of Cheap Queries

#### 3.1. Setup

To compare candidate windows, we need one quantity that says how much a
window tells the next agent about its task. Let EE be the candidate
messages already written to the transcript, XX the task state,
Θ the current goal, and Z=(X,Θ)Z=(X,) their joint latent state.
Let YeY\_{e} be the content of message ee. In a team, EE pools messages
written by several teammates and tools, and the window is the shared
context that the coordinator commits for the next acting agent, so
redundancy arises whenever agents restate, confirm, or recap one
another. We score a window
S⊆ESeq E by the mutual information between the task and the
messages it keeps,

| (1) |
| f⁡(S)=I⁡(Z,YS),ℱ={S⊆E:|S|≤K}.f(S)=I(Z{;}Y\_{S}),=\{Seq E:|S|≤ K\}. |
Here ℱF is the family of feasible windows. In words, f⁡(S)f(S)
is how much the kept messages reveal about the task state and the
current goal. The score counts evidence about the task and ignores
wording, since two differently worded messages may reveal the same
commitment while similar wording may encode a genuine update.

Our guarantees use one structural assumption, which treats each message
as a separate noisy report about ZZ.

#### Assumption 1 (Conditional independence).

For every subset S⊆ESeq E,
p⁡(yS∣Z,S)=∏e∈Sp⁡(ye∣Z,e)p(y\_{S} Z,S)=\_{e S}p(y\_{e} Z,e).

Two consequences matter later. Adding a message never lowers ff, so f⁡(∅)=0f()=0 and
ff is monotone. A message also adds less once other messages have
already reported part of the same fact, so ff is submodular
(Krause and Guestrin, 2005). These two properties are exactly the
conditions under which a joint check can certify a window, and
Assumption 1 is the model in which they are proved.
The language-agent studies test whether the selection rule justified
by this model retains task evidence when a prompted judge supplies the
queries.

The marginal value Δ⁡(e∣S)=f⁡(S∪{e})−f⁡(S)(e S)=f(S\{e\})-f(S) is the new task
information that ee adds once SS is known. The rest of the section
asks what can be certified about this overlap without scoring every
feasible window.

Access Levels.
A selector never sees ff itself. What it learns about ff depends on
which queries it can afford, and we distinguish three levels
(Table 1). A surface selector receives the candidate set, the
budget, and a fixed per-message record
𝒟=(E,K,{ϕe,se}e∈E)D=(E,K,\{\_{e},s\_{e}\}\_{e E}), where ϕe\_{e} may contain
the text, timestamp, span, or any other item-level feature and ses\_{e} is
an optional singleton score. It may compare records but may not query
ff on any set of two or more messages. A pairwise-value oracle adds
exact values f⁡({e,e′})f(\{e,e^\}) for every pair, and joint access can query
f⁡(S)f(S) for a proposed set SS. The levels differ in how much task
information the selector can query, so span overlap and embedding
cosine remain surface features, whatever heuristic computes them.

Each query eliminates candidate objectives that are inconsistent with
the observed answer. Many objectives can still agree with every answer
received so far, because the unqueried sets may hide different
dependencies.
The selector may stop once every remaining objective ranks its window
as best. Each new query rules some of those objectives out. We call
this uncertainty reducible.

#### Definition 0 (Reducible uncertainty).

Let 𝒱V be the set of normalized monotone submodular
objectives that reproduce the information the selector has received: a
surface record, the values of ff on a queried family 𝒬Q, or
both. In plain terms, these are the scores that could still be the true
ff: they match every answer so far, never fall when a message is
added, and give less credit to a fact already reported. This set is the
reducible uncertainty about ff, as distinct from
uncertainty about the task state ZZ. The received information
certifies a window S∈ℱSF when SS is a maximizer over
ℱF of every g∈𝒱gV. Several windows may attain
that maximum value.

In Theorems 2 and 6 some remaining objective
still ranks another window higher, so the cheap evidence does not yet
certify the choice. Once the singleton values, the pair values, and one
joint value are in hand, the selector may stop if every remaining
objective ranks its window best. The rest of the section asks how far
each access level gets, beginning with the cheapest.

| Access |
| Can inspect |
| Cannot inspect |
| Surface |
| Per-item record and optional singleton score |
| f⁡(A)f(A) for |A|≥2|A|≥ 2 |
| Pairwise |
| Singleton and pair values |
| f⁡(A)f(A) for |A|≥3|A|≥ 3 |
| Joint |
| Values on queried candidate sets |
| Unqueried sets |
Table 1. Information available at each query level.

#### 3.2. Surface Cues Cannot Identify Redundancy

A surface selector sees one record per message, so it cannot tell two
transcripts apart when their records match. Consider two transcripts
with the same per-message records and singleton scores. In the first,
several selected messages paraphrase one commitment and the unselected
messages carry distinct private facts. In the second, every message
carries new information. Because the surface selector receives the same
input in both worlds, no item-level ranking can tell it which window
preserves more task information.

#### Theorem 2 (Surface lower bound).

For every deterministic surface coordinator and every K≥2K≥ 2, there
is a discrete instance with approximation ratio at most 1/K1/K under
|S|≤K|S|≤ K.

The construction gives every selected item the same latent bit and
places KK distinct private facts among the unselected items, so the
chosen window retains one bit while a feasible window retains KK. The
supplement records the chain-rule argument and the indistinguishability
proof of this bound. Equal singleton scores
and disjoint text spans cannot certify distinct task value. The lower
bound applies to every deterministic surface coordinator, and ranking,
Jaccard filtering, and span coverage all attain it on the construction.
Random selection fares better here, although it still loses about half
of the private facts in expectation.

#### Proposition 0 (Random selection on copies).

On the copy construction, uniform random selection has expected ratio

| (2) |
| 𝔼⁡[f⁡(Srand)]f⁡(S⋆)=1K+K−12​K.{ {E}[f(S\_{ rand})]}{f(S_)}={1}{K}+{K-1}{2K}. |
Here the candidate set contains KK restatements of bit 00 and KK
further items, of which one also reads bit 00 and the remaining K−1K-1
read distinct private bits. A uniform KK-subset always contains a
bit-00 item and includes each private fact with probability 1/21/2. A
single pair query, in contrast, separates a duplicate from a private
fact, which raises the question of whether pairwise answers can certify
a whole window.

#### 3.3. Pairwise Values Miss Higher-Order Dependence

A pair query can show whether two messages repeat the same task fact or
contribute separately. We call the former COPY and the latter INDEP, and
we call intermediate gains PARTIAL.

#### Definition 0 (Pairwise-value oracle).

A pairwise-value oracle returns f⁡({e})f(\{e\}) and f⁡({e,e′})f(\{e,e^\}) for
candidate messages. This differs from a text-similarity score or
observation-only dependence between YeY\_{e} and Ye′Y\_{e^}.

| (3) |
| COPYCOPY |
| :f⁡({e,e′})=max⁡{f⁡({e}),f⁡({e′})},:\ f(\{e,e^\})=\{f(\{e\}),f(\{e^\})\}, |
| INDEPINDEP |
| :f⁡({e,e′})=f⁡({e})+f⁡({e′}),:\ f(\{e,e^\})=f(\{e\})+f(\{e^\}), |
| PARTIALPARTIAL |
| :otherwise.:\ otherwise. |
These labels refer to task information about ZZ. An INDEP label says
that the information the pair carries about ZZ is additive, not that
the strings are statistically independent. A PARTIAL pair represents
complementary but non-additive information, and CE does not merge such
pairs; it falls back to the audit. All three labels describe pairs only,
and none of them says whether the window as a whole is additive.

The consistency-check example of the introduction shows this gap in
words. To prove that the gap defeats every pairwise selector, we need a
version whose information can be computed exactly, and parity bits give
the smallest one. The parity construction is a minimal counterexample in
which every pair looks useful while the whole window is redundant. Take
two independent fair bits AA and BB, and let a third message report
their exclusive or (XOR), A⊕BA B. Any two of the messages reveal
both bits, so every pair is additive (INDEP), yet the third message adds
nothing once AA and BB are known, and all three together carry only two
bits. This is the consistency-check example in exact arithmetic: the
third message looks useful beside either of the other two, and it is
redundant only when all three are read together. In a team, such a recap
arises when one agent reports whether two teammates’ reports agree. That
report is informative on its own and redundant once both reports are
kept.

The same pattern scales to larger menus. Start with rr independent bits
and let each recap report the XOR of a subset of them, encoded by a
binary mask vev\_{e}. A collection of recaps then reveals as many bits as
it has linearly independent masks over 𝔽2{F}\_{2},

| (4) |
| f⁡(S)=rank𝔽2⁡{ve:e∈S}​ln​2.f(S)={rank}\_{ {F}\_{2} }\{v\_{e}:e S\} 2. |
Any two distinct nonzero masks are independent, so every pair reveals
two bits even more than rr recaps together reveal only rr.

#### Definition 0 (Pairwise-recap menu).

The menu contains KK distinct nonzero parity items of rank rr and
K−rK-r independent private facts, under a cardinality-KK budget. Every
distinct pair has value 2​ln⁡22 2, while all KK recaps together have
value r​ln⁡2r 2.

#### Theorem 6 (Pairwise lower bound).

For every deterministic pairwise-value coordinator and
2≤r<K≤2r−12≤ r<K≤ 2\^{r}-1, there are two mutual-information instances under
Assumption 1 with the same singleton and pair-value table, on one of
which its ratio is at most r/Kr/K. Hence pairwise-only selection has no
constant-factor guarantee independent of KK.

Both instances are noiseless functions of independent fair bits, so
Assumption 1 holds and ff is mutual information. Their tables agree,
so a deterministic coordinator returns the same window in both. In one
instance that window retains at most r​ln⁡2r 2, against a feasible value
K​ln⁡2K 2, while in the other every label reads a distinct private bit,
and no pair value tells the two instances apart.

#### Proposition 0 (Randomized pairwise lower bound).

For every randomized pairwise-value coordinator and sufficiently large
KK, there is a discrete instance on which its expected ratio is
O⁡(log⁡K/K)O( K/K).

A randomized rule returns a distribution over windows, so the private
bits cannot be hidden outside one fixed window. The supplement instead
hides them uniformly among labels that share the pair table, and the
choice r=⌈2​log2​K⌉r= 2\_{2}K keeps the averaged ratio at
O⁡(log⁡K/K)O( K/K).

Two rows of example windows. Row a, four slots: the surface window holds bit 0 and three copies, retaining 1 bit, ratio 1 over K; the certified window holds bit 0 and three distinct facts, retaining 4 bits, ratio 1. Row b, six slots with rank three: the pairwise window holds six recaps of which three are redundant, retaining 3 bits, ratio r over K; the audit window holds three independent recaps and three private facts, retaining 6 bits, ratio 1.

Figure 2. Separating windows. (a) A surface selector cannot tell
restatements of bit 0 from private facts and may keep a single bit,
whereas CE keeps four. (b) On the rank-3 recap menu every pair of
recaps looks INDEP, so a pairwise selector may keep six recaps worth
three bits, while the audit keeps a basis and three private
facts. Green cells add task information given the window, and rose
cells are redundant.Two rows of example windows. Row a, four slots: the surface window holds bit 0 and three copies, retaining 1 bit, ratio 1 over K; the certified window holds bit 0 and three distinct facts, retaining 4 bits, ratio 1. Row b, six slots with rank three: the pairwise window holds six recaps of which three are redundant, retaining 3 bits, ratio r over K; the audit window holds three independent recaps and three private facts, retaining 6 bits, ratio 1.

For a concrete case, take r=3r=3 and K=6K=6. Every recap is worth one bit
and every pair two bits, yet the six recaps together are worth only
three. Three independent recaps plus three private facts fill the window
with six bits, while a pairwise-only choice can retain just three
(Fig. 2; green cells add information and rose cells
are redundant). Both bounds are tight: item ranking and span filters
attain 1/K1/K, and a pairwise-only rule attains r/Kr/K. They also say what a better
selector must do. Pair values are enough to remove copies, and recap
redundancy is visible only to a query on a larger set.
Section 4 therefore uses pairwise values to merge copies and
then spends one joint query to decide whether that proposal is already
optimal.

### 4. Certified Escalation

As the bounds of Section 3 suggest, CE uses pairs first
and pays for a joint query only to check their result. It sits between
retrieval and compression. A retriever narrows the history
to a query-relevant candidate pool EE, CE queries relations only within
this pool, and a compressor then writes the selected evidence into the
next context. Below, n=|E|n=|E| denotes the size of this pool. CE has three
steps (Fig. 1). (1) Pairwise values merge
restatements and propose one representative per block. (2) One joint
query on the representatives decides whether the proposal is certified,
and CE stops if it is. (3) Otherwise, a targeted audit rebuilds the
window from messages that still add information. The first and third
steps decide what to keep, and the certificate decides whether the
evidence gathered so far justifies stopping. The consistency-check
example follows the same steps. Two independent facts AA and BB and
their parity C=A⊕BC=A B form additive pairs, so no pair is COPY. The
joint check then sees that CC adds nothing once AA and BB are kept, so
the certificate rejects and the audit drops it.

#### 4.1. Propose, Certify, Or Audit

CE first drops items with zero singleton value. By monotonicity and
submodularity, such items add nothing to any larger set, and removing
them makes the COPY and INDEP tests unambiguous for the remaining
items. CE then labels each pair by Eq. 3, groups messages
linked by COPY into connected components, and keeps one representative
of maximum singleton value per component. It treats the partition as
valid only when COPY pairs form cliques and messages in different blocks
are pairwise INDEP. If the partition is valid, CE spends one joint query
to ask whether the representatives add up,

| (5) |
| f⁡(R)=∑e∈Rf⁡({e}).f(R)=\_{e R}f(\{e\}). |
If they do, CE keeps the min⁡(K,|R|)(K,|R|) highest-value representatives
and stops. If the partition is inconsistent or the check fails, CE
sends the representative set RR to the audit. Here RR contains one
maximum-singleton representative per COPY connected component;
Proposition 2 applies to valid partitions.

The first stage is exact when messages report independent latent facts
and several messages may restate the same fact. In that case the window
value is a weighted coverage objective, pairwise COPY labels recover
the duplicate groups, and one representative per group preserves each
fact.

#### Theorem 1 (Copy recovery).

When messages are noiseless sufficient statistics of independent latent
coordinates, pairwise COPY labels recover the duplicate blocks, and
the copy branch returns an optimal cardinality-KK window.

The certificate itself does not rely on this generative model, which is
what makes it useful beyond the copy case.

#### Proposition 0 (Certificate soundness).

For any normalized monotone submodular ff queried exactly, an accepted
copy certificate makes the selected representatives optimal under
|S|≤K|S|≤ K.

One joint value is not a certificate on its own. After the pairwise
partition it is enough. If f⁡({e,r})=f⁡({r})f(\{e,r\})=f(\{r\}), monotonicity and
submodularity imply that ee adds nothing to any set that already
contains rr, so a feasible window can replace the other members of a
COPY block by the block’s highest-value representative without losing
value. That window then has at most one item from each block, and its
value is at most the sum of those singleton values. If RR is additive,
the top-KK representatives meet this bound. In the XOR example, every
pair is INDEP but the joint value is only two bits, so the certificate
rejects and CE moves to the audit.

Algorithm 1 Certified Escalation

When the certificate rejects, CE builds the window one message at a
time. It scans the representatives in order of singleton value and then
the remaining candidates, and it adds a message only when its marginal
value given the current set is positive. Each test is one query on a
nested set, the current window plus one candidate. On a recap menu this
marginal test becomes a rank test. On the rank-three, six-slot menu
every pair is INDEP, so the proposal contains all six recaps, whose
joint value of 3​ln⁡23 2 falls short of the singleton sum of 6​ln⁡26 2. The
audit then keeps three independent recaps and uses the freed slots for
three private facts.

#### Theorem 3 (Audit on recap menus).

Using at most nn additional nested-set queries, the audit retains a
rank-rr basis and K−rK-r private facts on the pairwise-recap menu,
attaining K​ln⁡2K 2.

#### Theorem 4 (Disjoint mixed families).

On a disjoint union of generative copy blocks, a pairwise-recap menu,
and independent facts, the copy partition followed by the audit
attains the cardinality-constrained optimum.

In the mixed family, pairwise COPY collapses duplicate blocks, the joint
test rejects rank-deficient recaps, and the audit keeps an independent
set that includes the private facts. After nn singleton queries and
(n2){n}{2} pair queries, an accepted branch uses one joint query,
and a rejected branch adds at most nn nested-set queries instead of
evaluating every feasible window (Table 2). These counts
are oracle queries. They do not
imply that CE makes fewer language-model calls than every retrieval or
summary baseline, so we measure those costs separately. Full proofs are
in the supplement.

| Selector |
| Queries |
| Guarantee |
| Surface |
| per-item record |
| 1/K1/K on copy construction |
| Pairwise |
| singletons and pairs |
| r/Kr/K on recap menu |
| CE |
| (n2){n}{2} pairs, one joint, at most nn audit |
| 1 on analyzed families |
| Value-oracle greedy |
| conditional marginals |
| 1−1/e1-1/e generally |
Table 2. Query effort and guarantees on the analyzed families. n=|E|n=|E|.

#### 4.2. Selection Before Compression

A correct window must still pass through the compressor that writes the
next context. The identity below diagnoses where any remaining loss
comes from. In language agents, the selected messages are often compressed
again to fit a word budget BB. Let CBC\_{B} be any compressor that emits
at most BB words, and write f~​(S,CB)=I⁡(Z;CB​(YS)){f}(S;C\_{B})=(Z;C\_{B}(Y\_{S})). For an
optimal window S⋆S_ and a selected window SS, the total loss
separates exactly into selection omission and compression loss.

#### Theorem 5 (Select-then-compress decomposition).

| (6) |
| f⁡(S⋆)−f~​(S,CB)=f⁡(S⋆)−f⁡(S)⏟selection omission+f​(S)−f~​(S,CB)⏟compression loss.f(S_)-{f}(S;C\_{B})={f(S_)-f(S)}\_{selection omission}+{f(S)-{f}(S;C\_{B})}\_{compression loss}. |
Although the identity is elementary, its value lies in diagnosis. For a
compressor CBC\_{B} applied only to YSY\_{S}, the compression term is
nonnegative by the data-processing inequality, so no compressor can
recover the first term, which is fixed before the compressor sees the
candidates. Holding CBC\_{B} and BB fixed in a comparison isolates the
contribution of selection. For example, with K=B=4K=B=4 one-word facts, a
window of four restatements of one bit incurs 3​ln⁡23 2 of selection
omission even under perfect compression, whereas a window of four
distinct facts lets the same compressor preserve all 4​ln⁡24 2. If the
compressor then keeps only two of these facts, the remaining 2​ln⁡22 2 is
compression loss. A large omission term calls for better selection or
the audit, and a large compression term calls for a better
summarizer.

From Exact Queries To Prompted Judges.
The guarantees above use exact set values. If the history already fits
the context, selection has nothing to recover. In the experiments a
prompted judge answers each pairwise or joint query by reading the
messages. Acceptance is then a stopping decision on those answers; it
matches Proposition 2 when the answers equal the exact set
values. If each comparison is wrong with probability at most
ε, the probability that CE’s execution differs from its
exact-oracle execution is at most Q​εQ
(Proposition 6).

#### Proposition 0 (Conditional effect of query errors).

If at most QQ comparisons are queried and each answer is wrong with
probability at most ε, CE matches its exact-oracle execution
with probability at least 1−Q​ε1-Q, without an independence
assumption.

This bound describes how such errors propagate. Section 5.4
reports the empirical judge-error screens.

### 5. Experiments

The experiments move from exact queries to prompted judges. Each
subsection states the claim it checks: the predicted ratios, a public
benchmark, selection versus compression, and call cost.

Setup.
Research question 1 (RQ1) uses exact rank oracles over the Galois field
GF(2), with no LLM in the loop, and RQ2 uses
LongMemEval-S (Wu et al., 2025). RQ3 and RQ4 use controlled
agent histories with seeded restatements, recaps, and updates, so that
the gold evidence is known. In all language studies, prompted judges
built on Qwen, MiniMax, and DeepSeek models stand in for the pairwise
and joint queries. Specifically: LongMemEval-S uses DeepSeek Flash reader
and MiniMax M2.7 judge/grader (the blind hold-out is graded by MiniMax
M2.7); RQ3/RQ4 histories use MiniMax M2.7 and Qwen 3.8 27B as actors with
the other model as judge; team handoff uses DeepSeek Flash; the
exact-oracle ablation uses no LLM. Prompts, protocols, and full intervals
are in the supplement.

Baselines.
We compare CE with three families of selectors. (1) Surface selectors
include exclusive ranking, span Jaccard, span coverage, Recent-KK,
retrieval-augmented generation (RAG) top-KK, and maximal marginal
relevance (MMR) reranking (Carbonell and Goldstein, 1998). (2) The pairwise
selector is the optimistic pairwise greedy of Downie et al. (Downie et al., 2023). Full-access value-oracle greedy on ff requires a
marginal query per candidate at each step; we list it as a reference in
Table 2 and use query-limited pairwise greedy and the audit branch as
its counterparts. (3) Compression policies include direct summary of the
full history, rolling and stepwise summary, and a budget-matched rolling
summary that receives about CE’s call budget. An ablation further adds
query levels one at a time.

#### 5.1. Exact-Oracle Validation (RQ1)

This subsection checks that the ratios of Section 3 hold
when every query is exact.

Restated Commitments And Pairwise Recaps.
In the copy construction, each of KK sources offers either a
restatement of one shared bit or a private fact. Exclusive ranking,
span Jaccard (τ=0.5{=}0.5), and span coverage keep the KK restatements
and attain exactly 1/K1/K, uniform random selection does strictly better
(Proposition 3), and CE attains 11. Pairwise selection fails
once recaps appear. On an XOR triple plus a private fact at K=3K{=}3,
Downie optimistic pairwise greedy wastes a slot on the redundant parity
and attains 2/32/3, whereas CE’s joint check rejects and the audit
recovers the optimum. On the pairwise-recap menu (r=3r{=}3, K=6K{=}6),
Downie and surface selection fill the window with recaps and attain
1/21/2, while CE keeps a basis and attains 11
(Fig. 2).

Scaling Check.
To rule out an artifact of the displayed examples, we evaluated
1,9001{,}900 randomized menus with exact GF(2)-rank queries, comprising
600600 copy and 1,3001{,}300 recap instances with 100100 encodings per frozen
parameter cell. Across copy capacities K∈{2,3,4,6,8,12}K\{2,3,4,6,8,12\}, surface
selection retained exactly 1/K1/K of the optimum, while pairwise copy
recovery and CE retained all of it. Across ranks r=2r=2–66 and 1313
recap-menu cells up to (r,K)=(6,63)(r,K)=(6,63), surface selection and the frozen
worst-case pairwise tie order attained r/Kr/K, whereas CE rejected every
rank-deficient menu and its audit attained the optimum. All 7,6007{,}600
selector–instance outcomes matched the predicted ratios.

Select, Then Compress.
On these menus with word budget B=KB{=}K, direct summary retains 1/K1/K
on restated commitments and 1/21/2 on the r=3r{=}3 recap menu, while
select-then-compress retains 11 in both cases
(Theorem 5).

#### 5.2. Public Benchmark: LongMemEval-S (RQ2)

This subsection checks whether a prompted-judge version of CE helps a
reader on a public long-memory benchmark, beyond retrieval alone.
LongMemEval-S embeds curated questions in long, simulated, and
human-edited dialogues (Wu et al., 2025). From its 500
questions, we evaluate a 200200-item subset and a
disjoint, blind-graded hold-out (n=150n{=}150). Both arms use the
same reader and an 8080-word output cap. The direct-summary baseline
compresses the full history, whereas CE retrieves at most 3030 sessions,
selects up to K=8K{=}8 of them, and applies the same summary step. For
each item we record whether the gold evidence survives and whether the
reader answers correctly.

| Protocol |
| Accuracy |
| Evidence kept |
| nn |
| 200-item subset |
| 0.705 / 0.840 |
| 0.415 / 0.560 |
| 200 |
| Blind hold-out |
| 0.673 / 0.753 |
| 0.360 / 0.460 |
| 150 |
Table 3. LongMemEval-S with a shared 80-word output cap. Each cell
reports full-history direct summary / retrieve–select–summarize (CE),
and higher is better.

Table 4. Exact retention under fixed budgets. Left: extractive
containment on forced-gap packs at B=80B=80. Right: exact key-state score
on ledger, schedule, and plain-revision packs, averaged over
B∈{20,40,60}B\{20,40,60\}, where the query-agnostic arm packs messages
chronologically. CE retains every target in both settings, while other
selectors succeed only on complementary subsets.

Forced-gap packs (B=80B=80)
Selector
High interf.
Revision
Multi-hop
Surface
0
0.083
0
Recent-KK
0
1
0.133
RAG-top-KK
1
0
1
CE
1
1
1

Exact key-state packs (mean)
Selector
Ledger
Schedule
Plain revision
Query-agnostic
0
0
0
Recent-KK
0.367
0.708
0.667
RAG-top-KK
1
1
0
CE
1
1
1

CE improves both outcomes on both sets (Table 3).
On the 200200-item subset, accuracy rises from 0.7050.705 to 0.8400.840
(exact McNemar p=1.98×10−4p=1.98× 10\^{-4}) and gold-evidence retention from
0.4150.415 to 0.5600.560 (gap +0.145+0.145, paired 95% confidence interval (CI)
[0.090,0.205][0.090,0.205]). On the
hold-out, whose grader never sees arm identity, accuracy rises from
0.6730.673 to 0.7530.753 (gap +0.080+0.080, paired 95% CI [0.009,0.152][0.009,0.152],
p=0.043p=0.043) and retention from 0.3600.360 to 0.4600.460 (gap +0.100+0.100, CI
[0.048,0.153][0.048,0.153]). The two outcomes need not move together, because
retention measures what selection preserves, whereas accuracy
also depends on whether the reader uses it. The joint check accepted,
and the audit was therefore skipped, on 109109 of the 200200
items (54.5%54.5\%). These gains come at a cost, since the run ledgers
record about 5050 application programming interface (API) requests per
paired item once both arms, judge
calls, retries, and grading are counted.

Because the CE arm also retrieves, we ran a retrieval-only control on
the same 200200 items with the same reader, recall pool, and summary
step but without pairwise or joint queries. Summarizing all 3030
retrieved sessions reaches an accuracy of 0.7600.760, and summarizing the
K=8K{=}8 sessions most similar to the question reaches 0.7750.775, both
below CE’s 0.8400.840 (exact McNemar p=0.017p=0.017 and p=0.041p=0.041, with a
paired 95% CI of [0.010,0.125][0.010,0.125] for the second gap). Retrieval
explains part of the gain over full-history compression, and relational
selection adds a further 0.0650.065 under the same eight-session budget. CE also keeps more evidence than the top-8
control (0.5600.560 against 0.5150.515), although this difference is not
significant (p=0.15p=0.15). On the blind hold-out, scored by its own
grader, the two controls reach 0.6730.673 and 0.7130.713 against CE’s
0.7530.753. CE beats the 3030-session summary (p=0.029p=0.029), but the
eight-session gap shrinks to +0.040+0.040 (1212 against 66, p=0.24p=0.24) and
containment is tied (0.4600.460 against 0.4670.467). Pooling the two sets, the accuracy
advantage over the eight-session summary is +0.054+0.054 (3636 against
1717, p=0.013p=0.013, 95% CI [0.014,0.094][0.014,0.094]).

A rolling summary does not close this gap under the same cap. Folding
the 3030 retrieved sessions one at a time into an 8080-word summary
answers 8484 questions (0.4200.420) and retains evidence on 7474 (0.3700.370).
CE wins 9090 of 9696 discordant items in accuracy
(p=2.5×10−20p=2.5× 10\^{-20}) and 4949 of 6060 in retention
(p=7.6×10−7p=7.6× 10\^{-7}), within every question type. Rewriting after
every session erodes early facts, so this fold falls below direct
summary. Rewriting once every five sessions, six updates, reaches
0.6550.655 (131/200131/200) with retention 0.4100.410, close to direct summary
(−0.050-0.050, p=0.26p=0.26). CE still leads that fold by 0.1850.185 in accuracy
(5454 against 1717, p=1.3×10−5p=1.3× 10\^{-5}, 95% CI [0.105,0.265][0.105,0.265]) and
by 0.1500.150 in retention (p=2.8×10−6p=2.8× 10\^{-6}). When the inputs are
unmatched the comparison can reverse. On an earlier n=120n{=}120 slice a
rolling summary reaches 0.7250.725 against 0.5920.592 for CE (Holm-adjusted
p=0.013p{=}0.013), because CE passes up to eight raw sessions while rolling
passes a short summary. Under a shared cap, CE beats full-history
compression on both sets, the eight-session retrieval summary on the
200200-item and pooled sets, and both rolling folds. The hold-out
eight-session gap is smaller (+0.040+0.040, p=0.24p=0.24). The retrieval
controls above hold retrieval fixed, and the exact-oracle ablation below
varies query levels.

#### 5.3. Selection Versus Compression Under A Shared Budget (RQ3)

This subsection separates the two loss terms of
Theorem 5. The benchmark evidence can be scored only by
string containment, so it mixes them. The tasks here hold the reader and the
final word budget fixed, vary only selection, and score evidence
exactly, so differences between arms come from the selection step. A query-agnostic
arm compresses or packs the full candidate pack, while CE first selects
and then compresses or packs the selected messages under the same
budget.

Exact Retention.
With extractive containment and no LLM grader, CE retains every target
in all three forced-gap settings, while surface selection retains at
most 0.0830.083 (Table 4, left). Recent-KK succeeds
only on revisions, and RAG-top-KK only on interference and multi-hop
packs. On exact key-state packs, chronological packing retains none of
the current gold, while CE retains all of it at every
B∈{20,40,60}B\{20,40,60\} (Table 4, right). Each baseline
covers a complementary subset of settings, and CE covers all of them.

Budget And Replication.
Exact retention shows what selection can preserve. On the harder Qwen
protocol both arms share the reader and the word budget, and the score
is answer containment with no judge in the chain. CE’s allergy gain
shrinks from 1.001.00 at B=8B{=}8 to 0.380.38 at B=30B{=}30; the ledger gain
stays at 1.001.00 and the same-entity gain at 0.590.59 (n=32n{=}32 per cell).
A tight budget makes a query-agnostic summary more likely to drop a
slot-critical fact that selection keeps
(Theorem 5). A matched DeepSeek Flash replication
(n=32n{=}32 per cell) gives gains of +0.59+0.59, +0.56+0.56, and +1.00+1.00 for
same-entity, allergy, and ledger at B=20B{=}20, and each paired interval
excludes zero.

Relations In Agent-Written Histories.
Recaps also appear when agents are not asked to repeat prior
requirements. Across nine 24-turn transcripts per model, pairwise
consistency checks were about one in ten agent sentences, and 6969 of
9292 later checks for MiniMax and 3333 of 5656 for Qwen related two or
three requirements. The other model judged 89%89\% and 70%70\% of those
check–input pairs INDEP.

Team Handoffs.
The same hierarchy is tested on a multi-writer history. In 3030 seeded
logs a planner, a specialist, a worker, an auditor, and a tool write
1212 messages, and the next coordinator keeps K=4K{=}4
(supplement). The window must hold two numbers that
four later confirmations name without stating. Recency and lexical
selection keep both in 0/300/30 logs. Under the prompted judge, Downie
pairwise and CE both keep both in 30/3030/30: the judge already ranks the
gold messages above those confirmations, so CE’s four joint queries
only confirm that window. Under exact goal labels the window counts
are 00, 00, 33, 3030, and 3030 for recency, lexical, Downie,
selective CE (M=0.25M{=}0.25), and CE. Flat singleton scores cannot rank
the two facts above a confirmation that names both.

#### 5.4. Long-Horizon Cost And Ablation (RQ4)

This subsection asks whether CE’s retention comes from extra calls or
from the certificate, and whether each query level is needed. Earlier
studies select a window once. Here the agent reselects it every turn
as requirements arrive, and each reselection costs calls. The task is a
scripted 3030-turn dialogue with six standing requirements.
Requirements AA–DD arrive at the
start and EE–FF at turn 1212. Each later turn adds a restatement or
a pairwise recap with probability ρ/2/2 each, and tool noise
otherwise. Every policy sees the same seeded transcript. We compare
3030 paired trajectories per actor at K=6K{=}6 and ρ=0.5{=}0.5, scoring
overall recall and post-update (late) recall.

| Policy |
| Actor |
| Recall |
| Late recall |
| Calls/turn |
| CE |
| MiniMax |
| 0.9800.980 |
| 0.9670.967 |
| 6.896.89 |
| Rolling summary |
| MiniMax |
| 0.9470.947 |
| 0.9190.919 |
| 2.042.04 |
| CE |
| Qwen |
| 0.9840.984 |
| 0.9740.974 |
| 6.536.53 |
| Rolling summary |
| Qwen |
| 0.6690.669 |
| 0.5960.596 |
| 1.961.96 |
| Stepwise summary |
| Qwen |
| 0.9130.913 |
| 0.9070.907 |
| 2.082.08 |
| Downie pairwise (Downie et al., 2023) |
| Qwen |
| 0.6770.677 |
| 0.5510.551 |
| 5.735.73 |
| MMR reranking (Carbonell and Goldstein, 1998) |
| Qwen |
| 0.4570.457 |
| 0.3270.327 |
| 1.021.02 |
Table 5. Long-horizon retention on scripted 30-turn dialogues at
K=6K{=}6, ρ=0.5{=}0.5 (n=30n{=}30 trajectories per actor). Higher recall
is better. Calls include actor and selector.

Line chart of evidence recall over 30 turns for six Qwen policies. A pale band shows CE's turn-wise bootstrap interval. CE stays above 0.94 at 6.53 calls per turn. Stepwise summary ends at 0.74 with 2.08 calls. After requirements E and F arrive at turn 12, Downie pairwise, rolling summary, the budget-matched rolling summary, and MMR end at 0.63, 0.53, 0.40, and 0.32, with 5.73, 1.96, 4.88, and 1.02 calls per turn.

Figure 3. Evidence recall across the 30 turns of the Qwen task in
Table 5 (K=6K{=}6, ρ=0.5{=}0.5, n=30n{=}30).
The vertical mark is the turn when requirements EE and FF arrive.
The legend gives LLM calls per turn, and the band on CE is its
turn-wise bootstrap interval.
Budget-matched is a rolling summary given about CE’s call budget,
and its curve stays with the cheaper summaries.Line chart of evidence recall over 30 turns for six Qwen policies. A pale band shows CE's turn-wise bootstrap interval. CE stays above 0.94 at 6.53 calls per turn. Stepwise summary ends at 0.74 with 2.08 calls. After requirements E and F arrive at turn 12, Downie pairwise, rolling summary, the budget-matched rolling summary, and MMR end at 0.63, 0.53, 0.40, and 0.32, with 5.73, 1.96, 4.88, and 1.02 calls per turn.

Does CE Retain More, And At What Cost?
CE has the highest recall and late recall for both actors
(Table 5), and all paired gaps to CE are
Holm-significant. The price is paid in calls, since CE uses
6.56.5–6.96.9 LLM calls per turn, about three times as many as rolling or
stepwise summary. Extra calls alone do not buy CE’s retention, however
(Fig. 3). Rolling summary given a near-matched budget
of 4.884.88 calls per turn retains 0.6560.656 on Qwen, and Downie pairwise
retains 0.6770.677 at 5.735.73 calls because pair values cannot expose
jointly redundant recaps (Theorem 6). Summaries remain
competitive for the stronger actor. On MiniMax, rolling summary comes
within 0.0330.033 of CE at about one third of its calls, and its
budget-matched variant comes within 0.0350.035.

Is Every Query Level Needed?
With exact oracles on the scripted task (K=8K{=}8, ρ=0.5{=}0.5,
n=30n{=}30), each level adds retention. Containment rises from 0.7610.761
with surface selection to 0.8330.833 with pairwise checks, and the audit
recovers full containment (Table 6). Pair checks
remove restatements; the audit removes the recap redundancy that pairs
cannot see. Across 355355 pair labels from 2626 copy, recap, and XOR
instances, kind agreement with the exact oracle was 0.9520.952 for MiniMax
and 0.9940.994 for Qwen, and both judges chose the oracle branch on all
2626 instances (Wilson lower bound 0.8710.871). On 3030 parity-cycle
contexts, MiniMax returned 0/300/30 false certificates and Qwen 14/3014/30.
A separate two-judge screen of 6060 false-certificate cases recorded
10/6010/60 false acceptances; counted separately, MiniMax accepted 12/6012/60
and Qwen 30/6030/60, and the screen accepted 53/6053/60 additive controls.
The LongMemEval and retention gains remain outcomes under the stated
protocols.

| Arm |
| Cont. |
| Ret. |
| Pairs |
| Audit |
| Surface |
| 0.7610.761 |
| 0.9400.940 |
| 00 |
| 00 |
| + Pairwise |
| 0.8330.833 |
| 0.9570.957 |
| 69.969.9 |
| 00 |
| + Audit |
| 1.0001.000 |
| 1.0001.000 |
| 69.969.9 |
| 0.7330.733 |
Table 6. Exact-oracle ablation on the scripted retention task
(K=8K{=}8, ρ=0.5{=}0.5, n=30n{=}30). Cont. is the share of evaluations
whose window holds every current requirement, Ret. the mean share of
current requirements retained, Pairs the mean number of pair checks per
evaluation, and Audit the share of evaluations that enter the audit.

### 6. Conclusion

Certified Escalation decides when existing checks suffice to commit a
context window and when one joint query should trigger an audit. Under
exact set-value queries, a valid COPY/INDEP partition plus an accepted
joint check certifies an optimal window for any normalized monotone
submodular objective; the audit recovers an optimum on the analyzed recap
menus and disjoint copy-plus-recap families. With prompted judges, the
same check gives a practical stopping test; on the pilot instances both
judges chose the oracle branch on all 2626 instances (Wilson lower bound
0.8710.871), and CE improves accuracy and retention on LongMemEval-S and
scripted retention tasks.
