# 原文存档｜Who Promised What? Role Binding in Three-Bit Messages

> 来源：arXiv 2612.41211　｜　日期：2026-12-24　｜　作者：Zhiyang Niu, Shirong Cai, Weinan Zhang, Shuhan Qi, Jiajia Zhang
> 原文链接：https://arxiv.org/abs/2612.41211
> 说明：本文件为 arXiv LaTeXML HTML 清洗（正文、图注、表格文字与公式均保留，截止到参考文献之前，不含参考文献列表；图注以引用块保留，公式转为 LaTeX，表格转为 Markdown 表格文字），供与中文译文对照。

---
## Abstract

A summary can identify who confirmed a booking while leaving the reader unable to tell whether anyone declined. We study a writer that summarizes three suppliers’ replies before seeing the reader’s question. One supplier confirms, one makes a conditional offer and one declines. We change one reply so that a role repeats. In 176 of 180 simulated bookings, a learned three-bit code correctly identifies who holds the remaining role both before and after the change. The writer detects repetition with 92.2% balanced accuracy. When replies are ordered uniformly at random, even an optimal reader of a single message scores only 50%. We explain why the learned code erases this distinction and derive tight bounds on transmitting a warning of repetition. Keeping old answers to questions that have lost their unique answer leaves less room for the warning. Our encoder uses the texts to choose which answer to protect. In exploratory tests on regrouped Circa and SNLI examples, this improves accuracy on the remaining question by 8.3 and 6.9 percentage points over a control that raises the same alarms and revises the same inputs.

## Introduction

A handover lets a reader act on a conversation they have never seen. An organizer might cancel a backup for a supplier who confirmed and book a replacement for one who declined. For the second decision, the organizer needs to know whether anyone declined in the first place.

> The learned code tracks a swap of two replies. When the caterer changes a refusal to a conditional offer, the message stays `000`. The reader still identifies Sound as confirmed and wrongly reports that Catering declined.

One way to evaluate a summary is to ask questions about its source (Wang et al., 2020). To test role binding, we can swap two suppliers’ replies and check that the answers move with them (Feng and Steinhardt, 2024; Ribeiro et al., 2020). A swap leaves every question answerable. What happens when a question loses its unique answer (Rajpurkar et al., 2018)? In Figure 1, the caterer replaces a refusal with a second conditional offer. Only Who confirmed? still has a unique answer.

Could a better reader detect the repetition? We let a writer send one of eight symbols before learning which role the reader will ask about. Three bits accommodate all six assignments of three distinct roles and let us inspect every message. We train the writer on bookings with one supplier per role. Its six learned cluster centers are permutations of three role vectors. The code assigns each role exactly once, even when two suppliers express the same stance. With uniform ordering, each assignment is equally likely with or without repetition. No reader can recover the distinction from one such message.

Can the two spare symbols carry a warning? We derive two tight bounds for this setting. If the encoder sees only the original assignment and a perfect repetition flag, preserving all three answers limits detection to 66.7% balanced accuracy. In Figure 1, this requirement protects even the false report that the caterer declined. With the true roles available, requiring correct answers only to valid questions raises the optimum to 91.7%.

Which answer should the writer protect? On regrouped Circa replies (Louis et al., 2020) and SNLI hypotheses (Bowman et al., 2015), we use the texts to estimate the unique role and its holder. This outperforms a control that protects each role just as often on average.

## Role binding and answerability

Let $x=(x_{1},x_{2},x_{3})$ be texts in three known slots. In a booking the slots are sound, lighting and catering. Each text has a role in $\{F,O,D\}$, for a firm offer, an open condition and a refusal. A writer sends $M=f(x)$. Reader $g_{q}(M)$ returns a slot for role $q$. The reader sees only the message and its question. The question has a valid answer when just one text has role $q$.

#### Two edits.

A balanced triple contains one text per role. Exchange any two texts. The bag of words and one answer stay fixed, while the other two answers switch. We test all six placements of the texts. Joint accuracy requires all three answers to be correct on a placement. A reader that knows one correct answer but cannot distinguish the two remaining orders scores at most $1/2$.

Now replace one text with a different text that shares a role with another member of the triple. In the repeated triple one role occurs twice, another disappears and only the third has a unique holder. Single accuracy scores the slot for this last role, the singleton. The writer never receives its identity. We again use all six placements, including both orders of the texts with the same role.

#### Detecting repetition.

Write $R=0$ for balanced and $R=1$ for repeated. A separate reader predicts $R$ from $M$ alone. Its balanced accuracy (BA) averages sensitivity and specificity. An alarm flags the group for review. Identifying which questions to withhold requires more information. With perfect recognition, six symbols suffice to answer all valid questions, whereas answering or abstaining correctly for every role on arbitrary triples requires 16 (Appendix D).

## A learned code that hides repetition

A code could assign every role to a different supplier by design. We first ask whether this behavior emerges when we train a writer and its readers only on balanced bookings. We specify the service slots and the number of clusters. Neither the cluster centers nor the readers’ choices are constrained to form permutations.

#### Learning from handovers

A language model generates English replies to a fictional booking. For each event, we specify a common setting and style, and ask for each reply separately with an intended role. We request a handover naming all services for each placement used in training. We measure binding by whether each role follows its text across slots. A second reference comes from a language model teacher that reads an English handover and chooses a service for each decision. Its choices may differ from the intended roles.

##### Two logs.

The writer trains on replies and Chinese handovers for 240 events. The readers train on English handovers and teacher choices for 80 different events. This setup tests whether readers can recover who holds each role when the two sides train on separate events with handovers in different languages (Yamane et al., 2021). We fit both sides on balanced triples. Only the incoming replies are available at inference.

For each service we extract its clauses with a bilingual glossary and replace the service name with a generic term. We embed each block with Qwen3-Embedding-0.6B (Zhang et al., 2025) and subtract the mean embedding in that handover. For each of 720 writer replies, we average its six centered vectors and project the average onto the leading two singular directions of the matrix of such averages. A shared ridge regression from word and character TF–IDF features predicts these two coordinates, $z_{i}$, from reply $x_{i}$. Appendix C gives prompts, sources and training details.

#### One shared symbol.

We concatenate $z_{i}-\bar{z}$ in service order, cluster the resulting vectors by $k$-means with $k=6$, and send the nearest center’s index. To fit readers we project centered English clause vectors onto the same axes and use the nearest writer center. Ridge regression from its one-hot index predicts the teacher’s three distributions over services. Taking the winning service for each question gives a table of 18 choices. The fit has no requirement that these three choices be distinct.

### What the readers recover

#### Which answers should count as correct?

On 120 held-out events (panel A), separating service clauses raises agreement with the teacher from 57.0% to 82.5% for continuous representations. Cancellation, however, admits different readings. It chooses the firm supplier in 356 of 720 placements and the declining supplier in 363, despite matching the intended roles on about 99% of the other two decisions. We therefore measure binding against the intended roles and report teacher agreement separately (Appendix F).

> Role recovery on bookings (%). Joint evaluates balanced inputs and Single evaluates repeated ones. The first three writers learn from Chinese reports. The others use English reports or direct choice supervision.

|  | B, 180 events | C, 60 events |  |  |
|---|---|---|---|---|
| Three-bit writer | Joint | Single | Joint | Single |
| Whole report | 8.1 | 41.0 | 5.3 | 38.1 |
| Shuffled clauses | 12.3 | 35.7 | 8.3 | 19.2 |
| Service clauses | **99.4** | **97.8** | **96.7** | **86.7** |
| English character | 100.0 | 97.2 | 93.3 | 83.3 |
| Reader log only | 97.2 | 91.1 | 83.3 | 73.3 |
| Paired training | 99.4 | 92.8 | 93.3 | 76.7 |

#### Matched bookings.

We fix the three-bit code after A. Panel B supplies 180 new events with one matched replacement each. Half use indirect replies. For each style there are 15 events per ordered pair of singleton and repeated roles. We use `deepseek-flash` for A and B. In C a different assistant writes all four replies together for each of 60 more events in two batches. The main code was fixed before B’s teacher choices and before scoring C. We added joint recovery on B retrospectively.

#### Binding survives a change in composition.

In B the readers recover all three roles in every placement of 179 of 180 balanced events (99.4%, 95% interval [98.3, 100]). The one error confuses an open condition with a refusal. Even when both confirmation and refusal contain committed, as in fully committed elsewhere, the readers distinguish them in all 19 such events. Shuffling the correspondence between reports and placements largely eliminates this success. Character features also work well with two English logs (Table 1).

A change of message need not displace the supplier whose role remains unique. Of the 79 events in which replacement changes the symbol, 75 retain the same answer to that question. Across all 180 events, the answer is correct on both sides of the edit in 176 (97.8%, [95.6, 99.4]). In C this count falls to 51 of 60. Single in Table 1 scores only the repeated side.

These comparisons track one answer across messages. To determine whether one message alone reveals the change in composition, we examine what its symbols encode.

### Opening the codebook

> The six learned centers (right) are permutations of three vectors (left). The columns correspond to sound, lighting and catering. We infer the role of each vector from the choices of separately trained readers.

Reshape each center into three two-dimensional blocks. The 18 blocks contain just three vectors up to $10^{-12}$ in Euclidean distance. All six permutations occur. Each reader consistently selects the service containing the same vector, allowing us to name them $c_{F},c_{O},c_{D}$ (Figure 2).

In an exact permutation code, permuting the prototypes leaves both the sum of their squared norms and the term involving $\bar{z}$ in the squared distance unchanged. The writer therefore solves

$$
T=\arg\max_{\pi\in S_{3}}\sum_{i}z_{i}^{\top}c_{\pi(i)}.
$$    (1)

Here $T$ maps slots to roles and the old answer to $q$ is $T^{-1}(q)$. Even if two replies strongly suggest refusal, exactly one gets the label.

#### Why no reader can detect the edit.

The shared predictor permutes its scores when the inputs move. With a unique maximum, the assignment follows them. Each assignment then occurs once across the six placements of a fixed triple. On every placement in B and C, the fitted code agrees with Equation 1 and we observe no ties. Under uniform ordering,

$$
\Pr(M=m\mid R=r)=1/6,\quad r=0,1
$$

for every used symbol. The same identity holds within each designated question. Thus even a detector with full knowledge of the fitted code scores 50% BA from one message. The symmetry of this code gives the result, independently of how accurately the readers locate suppliers.

## The cost of transmitting a warning

The fitted writer uses only six of eight symbols. Each of the six assignments needs its own symbol if the reader must recover every old answer. A second symbol for an assignment could flag repetition without changing any answer, but only two assignments can have such a second symbol. We formalize this argument and ask how far revising some answers can improve detection.

The writer still has the texts and computes both the original assignment $T$ and a binary warning $G$ about repetition. A reader’s prediction of repetition is an alarm. The warning can be wrong but must be invariant to placement. Assume $T$ follows permutations of the texts, with any ties broken equivariantly in distribution. Under uniform placement, $T$ is uniform even conditional on $(R,G)$. We restrict the encoder to $(T,G)$ to isolate the transmission of this particular warning.

Let $A(X)$ denote the best BA from $X$ alone. If both values of $G$ occur, let $Q_{g}=\Pr(M\mid G=g)$. Write $h=\mathrm{TV}(Q_{1},Q_{0})$ for the total variation distance. Then

$$
A(M)-\tfrac{1}{2}=h\big(A(G)-\tfrac{1}{2}\big).
$$    (2)

For $A(G)>1/2$, $h$ is the fraction of the warning’s advantage that reaches the reader. To see why, let $u_{r}=\Pr(G=1\mid R=r)$. The difference in message laws between repeated and balanced inputs is $(u_{1}-u_{0})(Q_{1}-Q_{0})$. The best BA is one half plus half the total variation distance between the two laws. This separates recognition in the text from loss in the code.

#### Preserving every answer

**Theorem 1.** Let the message have $6+s$ possible values, $0\leq s\leq 6$. If the decoder must recover $T$ on every input, then $h\leq s/6$, with equality attainable.

##### Proof.

Different assignments must use disjoint sets of symbols. At most $s$ of the six assignments can have more than one spelling. For every other assignment, the two conditional message laws agree. This bounds their total variation by $s/6$. Give each of $s$ assignments a second spelling, or alias, and use it exactly when $G=1$. On these assignments a reader sees $G$ exactly. On the others it learns nothing about $G$. Whether the reader sees $G$ is independent of $(R,G)$, attaining the bound.  $\square$

With three bits, $s=2$. The reader can recover the warning for one third of assignments. Even a perfect warning therefore yields at most $2/3$ BA. This requirement preserves even answers to invalid questions. The reader must recognize the two aliases. All 15 ways to assign them to distinct old symbols give the same BA.

### Preserving one named answer

Suppose instead that the answer to one question, say who confirmed, must stay fixed. Keep the original six table entries, assign the two extra symbols to permutations, and leave the message untouched whenever $G=0$. On warnings, require $\Pr(\widehat{T}\neq T\mid G=1)\leq d$ for the decoded assignment $\widehat{T}$.

> Preserving the firm answer. Each row pairs two assignments that agree on the firm slot. On a warning both use the displayed rotation. A star marks an alias. The last rotation also occurs without a warning, once in six orders, limiting the detector.

**Theorem 2.** Under these requirements the best attainable fraction satisfies

$$
h_{\max}(d)=\min\{1/3+d,\ 5/6\},
$$    (3)

for $0\leq d\leq 1$. Deterministic encoders attain the bound at multiples of $1/6$. Randomized encoders fill the segments.

#### Proof.

For any warning encoder, revert the changed triples to their old symbol. The result preserves every answer. Restoring the changes can increase total variation by at most $d$. This gives the first bound.

Group the six assignments by the protected answer (Figure 3). Each of three pairs has mass $1/3$ under either value of $G$. At least one pair has no extra symbol. Its two symbols each have mass $1/6$ without a warning. With a warning their masses sum to $1/3$, leaving at least $1/6$ overlap. Thus $h\leq 5/6$.

Call an assignment even if an even number of swaps takes it to $FOD$. The three even permutations are precisely the cyclic rotations of $FOD$. Give two pairs an alias each for the even member. First use the aliases only for the assignments they copy. Now in each of the three pairs in turn, send the even member’s warning symbol for the odd member as well. Each step changes one more assignment in six and removes $1/6$ of overlap. Randomizing the last step gives intermediate values.  $\square$

At $d=1/2$, a detector marks two aliases and one old rotation. Every warning raises an alarm, as does one sixth of inputs without a warning. If changes are also allowed when $G=0$, one can transmit $G$ perfectly by changing one more row in the pair without an alias. Appendix A gives the minimum overall cost and an exhaustive check.

### Preserving the answer that remains valid

So far we have preserved old answers even when they were wrong. We now ask what detection is possible if only valid questions require correct answers. With true roles available, a balanced input must identify one of six permutations. A repeated input need only name the singleton’s slot for its own role. Exactly one rotation does so. This gives another way to choose the warning rotation in Figure 3.

More generally, suppose $n\geq 3$ roles occur once each or exactly one pair repeats with one role absent. Write $N=n!$. With $N\leq K\leq 3N/2$ symbols, uniform placement and exact answers to all valid questions, the best BA is

$$
\mathrm{BA}^{*}(K)=\tfrac{1}{4}+\frac{K}{2N}.
$$    (4)

Indeed, fix the duplicated and missing roles. The $N/2$ repeated assignments all differ on valid answers. If $b$ symbols signal balance, specificity is at most $b/N$ and sensitivity at most $2(K-b)/N$, each capped at one. Their average peaks at $b=K-N/2$.

To attain this, complete the singleton answers to the unique even permutation by filling the two remaining slots. The other completion reverses parity. Use a symbol for each permutation and give $K-N$ even permutations aliases used only on repetitions. Mark the aliases and the even permutations without aliases. This detects every repetition with $3N/2-K$ false alarms per $N$ balanced assignments. For three roles, perfect detection needs nine symbols. With eight, BA can reach $91.7\%$.

### Comparing changes on the same inputs

On text, the writer has scores in place of true roles. On a warning it estimates a singleton role and slot. A direct implementation always chooses the rotation preserving this estimate. This can change an assignment that was already even.

To isolate which answer to keep, we compare two rules. Both keep the old permutation if it is even, using its alias on warnings when available. Both change an odd permutation on a warning, and only then. **Fixed** chooses the rotation retaining the old answer to one named question. **Adaptive** chooses the rotation matching the estimated singleton. An odd permutation and any rotation agree on exactly one answer. Thus both rules change precisely the same triples and two answers in each. Both raise the same alarms on every input.

Adaptive uses additional text evidence to select the rotation. It can change the answer to any named question. Its alarm still retains $5/6$ of the writer’s advantage, because the set of inputs raising an alarm is identical. Appendix D shows why the rotation itself carries no further evidence about repetition. The question is whether choosing it from the texts helps a reader identify the one answer that matters after an edit.

## From recognition to transmission

The bounds tell us how much of a warning reaches the reader. How useful is the warning to begin with? We first estimate repetition from the booking writer’s scores before it assigns one supplier to each role. We then test the same encodings on human-written texts, imposing the permutation constraint that emerged in the booking study.

#### Warnings from text

##### Bookings.

For each reply, take the role with the largest dot product $z_{i}^{\top}c_{j}$ in Equation 1 independently. Warn if exactly two replies receive the same role. The other reply gives the estimated singleton and its slot. This uses the scores before centering. Although centering cannot affect the best permutation, it can change the independent predictions.

#### Circa.

For a question about whether spicy food is acceptable, three crowd-written answers are Oh I love hot peppers, If it’s not too spicy, and I react to the smallest amount of spice badly (Louis et al., 2020). Replacing the first with another conditional reply leaves the last as the only refusal.

We group answers to the same question by affirmative, conditional affirmative and negative votes. For 514 writer questions we obtain Chinese paraphrases. English paraphrases and labels on 172 other questions give the reader log. We fit three prototypes to the centered report vectors, requiring one of each per group. The writer predicts their coordinates from the question and each reply. We choose one global mapping to stance names on the reader log. This uses the known composition of the training groups. Appendix G gives the fit and controls.

We use 362 development questions and a separate panel of 102 scored earlier on balanced triples under a broader voting rule. For these 102, another 552 replies supply 1,104 edits, since each can replace either answer of a different stance. We average edits within question. Normalized test questions and answer strings are disjoint from the training logs.

#### SNLI.

We group human-written hypotheses by premise and label them entailment, neutral or contradiction (Bowman et al., 2015). For each of 1,000 held-out premises, we take one hypothesis per relation and a fourth that repeats one relation. We test both replacements, yielding 2,000 matched edits from 4,000 distinct hypotheses. A separate logistic regression uses hypothesis words and premise overlap, trained on 25,000 pairs with no normalized text shared with these groups. All rows come from the training partition. The evaluation concerns a new grouping task. Each premise contributes equally.

#### Using uncertainty.

A hard prediction can discard a reading that makes a duplicate plausible. For Circa and SNLI we therefore compare two sets of readings, the six permutations $H_{0}$ and the 18 assignments $H_{1}$ containing one repeated pair. Given role probabilities $p_{ij}$ for each text, define

$$
L(H)=\frac{1}{|H|}\sum_{s\in H}\prod_{i}p_{i,s_{i}}.
$$    (5)

We warn if $L(H_{1})>L(H_{0})$. The highest-product reading in $H_{1}$ supplies the estimated singleton. This model weights assignments equally within each set. The old assignment maximizes the product in $H_{0}$. We use the classifier probabilities on SNLI. On Circa, we fit a positive scale and two offsets on 2,172 development replies. These preserve every old permutation because each offset enters once.

#### Uncertainty and scope.

We use 8,000 paired bootstrap draws of whole events, questions or premises, retaining all placements, both arms and all edits. Booking draws are stratified by design. Intervals are pointwise 95% percentile intervals conditional on the fitted models. The recodings are exploratory. We developed the soft warning after inspecting hard predictions on Circa. We designed the matched comparison after examining the two original rotation policies.

### Detection after encoding

> Detecting a repeated role (%). The first three scores are BA for the writer’s warning, an encoding preserving all answers, and either matched rotation rule. The last columns give the rotation rules’ true and false positive rates. The original message scores 50 throughout.

| Panel | Writer | Aliases | Rotate | TPR | FPR |
|---|---|---|---|---|---|
| Booking B | 92.2 | 64.1 | 85.2 | 96.3 | 25.9 |
| Booking C | 73.3 | 57.8 | 69.4 | 88.9 | 50.0 |
| Circa | 60.7 | 53.6 | 58.9 | 72.9 | 55.1 |
| SNLI | 61.6 | 53.9 | 59.6 | 68.7 | 49.4 |

On booking panel B the writer readily distinguishes repetitions from balanced inputs. It warns on 95.6% of the former and 11.1% of the latter. Yet a reader required to preserve every answer gets only 64.1% BA (Table 2). The gap arises in transmission. Allowing revisions raises BA to 85.2% [82.6, 87.5]. In C the writer already flags 40% of balanced inputs. The same rotations now raise false alarms on half of them.

On the human-written texts, even the writer has difficulty recognizing repetition. Choosing the most likely role for each text discards alternatives that could form a repeated pair. On Circa, rotations using these hard choices score 53.1% BA before calibration. Holding calibrated probabilities fixed, averaging over assignments raises BA from 52.5% to 58.9%, a paired gain of 6.4 points [2.0, 11.1]. Every original assignment stays the same.

On SNLI, averaging likewise improves the writer’s BA from 55.6% to 61.6% [59.9, 63.4]. Preserving every answer leaves the reader close to chance at 53.9% [53.3, 54.5]. The fractions transmitted follow by construction. Even the more informative rotations falsely flag about half the balanced groups in both corpora, so their cost in displaced answers matters.

## Which old answer should survive?

> Accuracy (%) when policies revise the same triples and raise the same alarms. Change averages both conditions and is identical for Fixed, Adaptive and the mixture. Fixed protects the firm, affirmative or entailment answer. Mix scores the singleton when the protected role is sampled independently of the example with Adaptive’s frequencies on changed repeated triples. Gain is Adaptive minus Mix in percentage points, computed before rounding.

|  | Original or aliases |  | Fixed | Adaptive | Matched to Adaptive |  |  |  |  |
|---|---|---|---|---|---|---|---|---|---|
| Panel | Joint | Single | Change | Joint | Single | Joint | Single | Mix | Gain [95% interval] |
| Booking B | 99.4 | 97.8 | 26.7 | 94.4 | 67.5 | 94.2 | **96.1** | 67.1 | 29.06 [27.27, 30.72] |
| Booking C | 96.7 | 86.7 | 31.7 | 78.3 | 63.3 | 79.2 | **78.3** | 61.2 | 17.16 [12.45, 21.91] |
| Circa | 68.6 | 72.0 | 28.4 | 56.4 | 56.6 | 61.8 | **68.8** | 60.5 | 8.28 [6.18, 10.29] |
| SNLI | 68.1 | 69.1 | 25.4 | 60.6 | 59.1 | 61.4 | **65.8** | 58.9 | 6.85 [5.92, 7.78] |

#### Controlling which triples change

Do fewer revisions preserve more correct answers? On SNLI the opposite happens. Always following the estimated singleton changes 29.49% of answer triples, compared with 25.44% when protecting entailment. Protecting entailment nevertheless lowers Single from 65.50% to 59.05%, a loss of 6.45 points [5.08, 7.88], with identical detection. To isolate the choice within a revision, we compare Fixed and Adaptive, which revise the same triples (Section 4.4).

##### A misplaced contradiction.

Consider the SNLI premise A black dog jumps in the snow. The three hypotheses below are from the same premise group.

1. An animal jumping

2. Nothing is jumping

3. There is a black dog in the snow.

The third replaces a neutral hypothesis about playing with a ball. The first and third now both follow from the premise. Only the second contradicts it. The old code still labels slots 1, 2 and 3 as entailment, contradiction and neutral. A warning fires. Fixed keeps entailment in slot 1 and moves contradiction to slot 3. Adaptive keeps contradiction in slot 2. The reader gets an alarm either way, but only Adaptive preserves the one valid answer.

#### Holding the changed triples fixed.

The dog example illustrates the main source of Adaptive’s gain on SNLI (Table 3). Fixed displaces a correct singleton answer on 14.0% of repeated placements. Adaptive does so on only 8.0%. The two rules differ much less in how often they repair an error (3.9% for Fixed and 4.7% for Adaptive). Together these effects give Adaptive a gain of 6.7 points [5.5, 8.0] in Single. Both rules raise alarms on 68.7% of repeated and 49.4% of balanced inputs.

On Circa the gain is 12.2 points [9.9, 14.4]. On B and C it is 28.6 and 15.0 points. The gain comes at a cost for readers who always need the same answer. For example, on SNLI Adaptive changes 17.8% of old entailment answers. Fixed changes none. Both lose joint accuracy relative to using only aliases.

#### Choice of protected role.

A fixed preference may itself help if some roles are more useful to protect. On SNLI protecting neutrality or contradiction changes little (58.3% or 59.4% Single). On Circa protecting the conditional reply instead of the affirmative one improves Single from 56.6% to 63.6%, narrowing the gap to Adaptive.

Could the gain simply reflect how often Adaptive protects each role? Among the repeated SNLI triples it changes, Adaptive keeps the original answer for entailment in 28.3% of cases, neutrality in 35.7% and contradiction in 36.0%. Mix chooses a role at random with these probabilities, independently of the texts. We compute its expected Single accuracy and re-estimate the probabilities in each bootstrap draw. With role frequencies matched in expectation, Adaptive still gains 6.85 percentage points on SNLI and 8.28 on Circa. The benefit of reading the texts thus persists after accounting for role preferences. It recovers only part of the loss from recoding, leaving Single 3.3 and 3.2 points below the original code, respectively.

#### Knowing the role or locating it?

A further control predicts which role remains unique and then protects the old answer to that question. Adaptive instead uses both the predicted role and its predicted slot. Suppose the estimated singleton is a refusal in slot three, but the old assignment puts it in slot two. The control keeps slot two. On a changed triple Adaptive chooses the rotation placing the refusal in slot three. This distinction adds 2.2 points [1.7, 2.8] on SNLI and 3.1 [2.1, 4.1] on Circa. The estimate of who holds the role contributes beyond predicting its name.

### Sensitivity to labels and lexical cues

#### Uncertain votes.

Circa pools probable and definite answers in the extra panel. Every balanced triple in this panel needs pooling to obtain its three labels. Among the edited triples, however, 378 from 85 questions receive the same labels for all three replies under both voting rules. On these inputs Adaptive retains 73.2% Single versus 55.3% for Fixed. Its advantage over the mixture is 5.4 points [2.7, 8.0]. This checks the labels on the surviving question while retaining the original selection procedure.

#### Hypothesis-only cues.

The SNLI elicitation protocol can leave lexical clues to the relation even without the premise (Gururangan et al., 2018). We refit on hypothesis unigrams and bigrams alone. Writer BA falls from 61.6% to 56.9% and Adaptive’s Single from 65.8% to 59.9%. Its gain over the mixture remains 5.1 points [4.3, 6.0]. Lexical cues in the hypotheses can therefore account for part of the gain even without access to the premise.

#### Abstaining on an alarm.

These gains matter when a reader still uses an answer after an alarm, for instance to cancel a backup for a confirmed booking. If the reader suspends every decision on an alarm, the two policies behave identically and even valid answers go unused. Appendix G tests whether a separate Circa reader can abstain on individual questions.

## Related work

#### Binding and answerability.

Work on relational binding asks how representations connect entities to attributes (Feng and Steinhardt, 2024; Dai et al., 2026). Our tests follow that connection through a discrete message. Question-based evaluations of summaries probe consistency (Wang et al., 2020). Unanswerable questions in reading comprehension require abstention when evidence is missing (Rajpurkar et al., 2018). Our detector sees a message written before the question arrives. Grouping responses to the same Circa question (Louis et al., 2020) or hypotheses about the same SNLI premise (Bowman et al., 2015) lets us remove a role while keeping the answer to a different question intact.

#### Learning a shared language.

A sender can serve several listeners with distinct interests (Lee, 2024). Measuring what the sender communicates separately from how listeners respond is central to evaluating emergent communication (Lowe et al., 2019). (Chaabouni et al. (2020)) separate generalization to new combinations from how easily new readers learn a code. Here we enumerate all symbols to measure what even an ideal reader could recover. The booking model connects separate logs by mediated learning (Yamane et al., 2021; Yamane et al., 2023), multilingual representations (Reimers and Gurevych, 2020) and discrete prototypes (Tucker et al., 2021). Circa uses group constraints (Wagstaff et al., 2001).

#### Functional compression.

A representation can be designed for several downstream functions (Feizi and Médard, 2009). In zero-error computation, two inputs require different symbols if a shared valid query requires different outputs (Charpenay et al., 2024). We distinguish this requirement from retaining an existing answer table, whose outputs may include mistakes or answers to invalid questions. This distinction yields different limits on detection.

## Conclusion

Role binding can survive the loss of information about which questions have a unique answer. In the learned booking code, every message describes a complete assignment even when two suppliers occupy the same role. Uniform ordering then makes repetition undetectable. With three bits, the two spare symbols can convey one third of an invariant binary warning’s advantage over chance while preserving the assignment.

When revisions are allowed, equal detection performance can mask different consequences for the reader. In the regrouped SNLI and Circa experiments, the texts help identify which answer to retain even after matching how often each role is protected. Evaluating such messages therefore calls for two measurements after a role disappears. Can the reader detect the change, and can it still answer the question whose premise remains true?

## Limitations

The three-bit field is a controlled setting for comparing decisions. Our results concern one message per group, no side information about its content and a fixed set of role questions. The bounds require uniform ordering and an equivariant old assignment. The compatibility results restrict the encoder to an assignment and a binary warning. A writer with richer evidence can use a different warning or select a rotation as in Adaptive. A warning of repetition alone cannot tell the reader which questions to withhold.

The booking study uses fictional suppliers in known threads. Generation instructions give intended roles. We lack independent human judgments of the resulting texts and the ambiguous cancellation question. Generator and format change together in C, which has only two writing sessions. The human-written corpora supply separate tests of role binding. Their questions, premises and replacements are selected by label availability. The grouped task does not estimate how frequently real groups disagree or what errors a deployed system would make. Lexical cues may depend on the source. The matched policies and the calibration analyses warrant independent evaluation.

## Ethical considerations

The bookings are simulated. Acting on real cancellations would require checking the replies. Only public Circa training exchanges were sent for paraphrasing. We use public labeled data for research and include attribution and source row identifiers with the offline materials.

## Acknowledgments

We used AI assistance for brainstorming, writing, and code development.

## The cost of changing both branches

Retain one named answer, the six old table entries and two aliases. Continue to assume uniform placement and an encoder with inputs $(T,G)$. Now permit changes under either value of the warning. Write $d_{g}=\Pr(\widehat{T}\neq T\mid G=g)$ and let $p$ be the probability of the less frequent warning value under the input mixture used to measure changes. For any desired $h\in[0,1]$, the minimum overall change rate for attaining at least $h$ is

$$
p(h-1/3)_{+}+(1-2p)(h-5/6)_{+},
$$    (6)

where $(z)_{+}=\max(z,0)$. This permits randomized encoders.

#### Lower bound.

Restoring changed triples on both branches gives $h\leq 1/3+d_{0}+d_{1}$. A pair without aliases has two symbols. Restore the changed triples within this pair on branch $g$ only. The unchanged triples there already use their original symbols. This gives masses $1/6$ each on this branch. Their total on the other branch is $1/3$, forcing at least $1/6$ overlap. Restoring the pair costs at most $d_{g}$ in total variation. This gives $h\leq 5/6+d_{g}$ separately for $g=0,1$. Thus the more frequent branch must pay at least $(h-5/6)_{+}$ changes and the sum of rates is at least $(h-1/3)_{+}$. Weighting gives the claim.

#### Construction.

Designate the rare branch as the warning and use Theorem 2 until $h=5/6$. Then the pair without an alias uses only its even member for the rare branch. For the frequent branch change the even member to the odd one. This removes all remaining overlap and changes $1/6$ of this branch. Randomizing the last operation gives the entire interval. In particular for $p=1/2$ the cheapest way to transmit the warning perfectly changes one third of old triples.

#### Enumeration.

We group the six old assignments into pairs by the protected answer. Each of two spare symbols can decode to any assignment, giving 36 ordered tables. For each value of $G$ and each old assignment we enumerate all symbols with the protected answer, then check every pair of branch maps. This gives 3,305,856 deterministic encoders. In units of sixths, the attained $(d_{\rm rare},d_{\rm frequent},h)$ at the successive steps are $(0,0,2)$, $(1,0,3)$, $(2,0,4)$, $(3,0,5)$ and $(3,1,6)$. The verification checks the upper bounds on every table. Under full preservation, the construction in Theorem 1 reveals $G$ independently with probability $s/6$ and otherwise erases it. Hence it also retains this fraction of the mutual information between $G$ and $R$. We verify this identity for all 15 distinct alias pairs on the booking and Circa panels.

## Premise split and policy checks

#### Sampling.

From the SNLI training file, discard invalid labels and group rows by exact premise. Shuffle the sorted eligible premises and then their rows with seed 771639. Greedily take one hypothesis per label and the first additional hypothesis. Enforce distinct normalized hypotheses and previously unused premise and hypothesis strings across groups. Normalize by lowercasing and extracting word sequences. Hold the 1,000 selected groups out, shuffle all labeled rows and take the first 25,000 with no normalized text in the evaluation set. They represent 22,674 normalized premises.

#### Scores.

For each hypothesis we append tagged copies of its words missing from the premise. We take sublinear TF–IDF unigrams and bigrams with document frequency at least two and at most 20,000 features. Additional features are fractions of unique words shared, relative to each text, and the count of distinct new words and hypothesis length, both divided by ten. We fit class-balanced multinomial logistic regression with $C=1$, L-BFGS and tolerance $10^{-7}$. Individual accuracy is 66.3%. No best permutation or one-pair reading ties. The data and scripts preserve source row indices and test all six orders. Our dog example is edit 296, placement 1 (zero-based). The two recodings use aliases for the rotations mapping slots to $(E,N,C)$ and $(N,C,E)$, where $E,N,C$ denote entailment, neutral and contradiction.

For the hypothesis-only check we drop the premise-derived features, including the tagged copies of new words. All other fit settings are unchanged. Ties within $10^{-10}$ are broken by ordering hypotheses by normalized text and taking the lexicographically first role tuple in that order. Across the 24,000 placements counting both edits and arms this applies 36 times for the best permutation and 12 times for the repeated reading. Individual hypothesis accuracy is 60.1%.

> Accuracy on the singleton (%) for the same changed triples. The fixed roles in order are firm, open, declined for bookings, affirmative, conditional, negative for Circa, and entailment, neutral, contradiction for SNLI. Marginal uses probabilities available on the two human-written datasets.

| Policy | B | C | Circa | SNLI |
|---|---|---|---|---|
| Fixed, first | 67.5 | 63.3 | 56.6 | 59.1 |
| Fixed, second | 66.4 | 57.5 | 63.6 | 58.3 |
| Fixed, third | 67.2 | 62.5 | 60.5 | 59.4 |
| Estimated role | 95.8 | 76.7 | 65.8 | 63.6 |
| Adaptive | 96.1 | 78.3 | 68.8 | 65.8 |
| Marginal | – | – | 68.3 | 66.5 |

#### Additional comparisons.

On an odd assignment with a warning, score each rotation by summing the products in Equation 5 over the readings in $H_{1}$ whose singleton it preserves. Choosing the highest sum maximizes expected singleton accuracy within this model. Table 4 compares this marginal rule with Adaptive, which takes the single best reading. The difference is $+0.68$ points [0.03, 1.33] for SNLI and $-0.57$ [$-1.75$, 0.61] for Circa. Both comparisons are exploratory.

#### What the mixture measures.

On each changed placement the old assignment is odd. The three possible rotations preserve three different answers. We record the role for which Adaptive’s choice agrees with the old assignment. Its frequency vector $w$ is computed over repeated inputs conditional on a change, using the same weighting of groups as in the main evaluation. For each role $j$, let $S_{j}$ be the overall Single accuracy of always protecting $j$. The control in Table 3 is $\sum_{j}w_{j}S_{j}$. All policies agree off the changed set. Both the weights and accuracies are recalculated for each bootstrap sample. This is an evaluation control using the observed distribution of protected roles.

## Data, prompts and training details

#### Source material.

A writing prompt requests an English message body that could belong to any supplier. It prohibits service names, signatures, dates and other identifiers. We sample a common event setting, tone, topic and requested length for each set. We vary the intended role. A firm supplier has no conditions left to meet. An open supplier depends on a specific unresolved condition. A supplier who declines has no possibility of fulfilling the request. The indirect prompt asks for practical next steps, avoiding explicit yes or no and a list of status words. We retain all replies. One message in A names lighting. No event keys, intention flags or placement indices enter the endpoint features. All 2,040 source replies covering the two logs and panels A and B have distinct lowercased word sequences. For each test reply we measure its maximum Jaccard similarity to the 960 training replies using sets of lowercased word trigrams. Medians are .135 in A, .138 in B and .048 in C. One of 360 replies in A, two of 720 in B and none of 240 in C reach .5. Reuse of shorter phrases remains possible.

For example, the first writer event contains the reply We’d love to take this on, though there’s one thing we still need to sort out with our subcontractor before we can commit. The reply appears in the lighting thread in one placement. The matching Chinese handover includes

灯光供应商有意承接，但还需与其分包商敲定，尚未承诺(Dēngguāng gōngyìngshāng yǒuyì chéngjiē, dàn hái xū yǔ qí fēnbāoshāng qiāodìng, shàngwèi chéngnuò), meaning “The lighting supplier is interested but still needs to settle matters with its subcontractor and has yet to commit.” The writer learns from the handover, without a label for openness.

#### Reader questions.

The teacher sees the handover and one of the following instructions. The service options follow it.

1. 1. You manage backup bookings for sound, lighting, and catering. Based solely on the handover brief, which backup can you safely cancel before the next deposit is due?
2. 2. You have time for one call before the planning meeting. Using only the handover brief, which supplier should you phone to clarify a condition that could still affect their availability?
3. 3. You can issue one work order to a replacement contractor today. From the handover brief alone, which service should you reassign because the original supplier has turned down the job?

#### Teacher records.

We use `deepseek-flash` with thinking disabled, temperature and top-$p$ both 1, and limits of 280 tokens for text and one for choices. We average first-token probabilities across all six mappings of the services to answer letters. All three probabilities were present in every scored three-way call. We normalize over letters and undo the mapping before averaging. The sampled token fell outside the choices five times in the initial data, with complete probabilities retained. There were 8,640 reader-training, 12,960 A and 12,960 B choice calls. An individual answer mapping agrees with the averaged teacher winner 92.8% of the time in A. The model receives no test handover. The supplier call logs for A and B date to 21 December 2026 UTC. The two failure logs are empty. We have the service alias but no immutable model snapshot or generation seed. We likewise have no precise version for the two GPT-based batches in C.

#### Disagreement by style.

Of 360 regular placements in A, the teacher selects the firm supplier for cancellation in 242 and the declining one in 118. On the 360 indirect placements those counts are 114 and 245, with one open supplier selected. Under either reply style, the teacher can select the same supplier for two questions. The three answers come from separate calls. No rule requires them to form a permutation.

#### Generator and format change.

Two isolated sessions of the same GPT-based assistant each wrote 30 sets in a batch. We requested professional emails of 15–45 words with a common event and tone per set. Each set contained firm, open and declining replies and one extra reply. We cycled through the six ordered target–duplicate pairs five times per session. Joint recovery was 29/30 in each session. Repeated-target recovery was 25/30 and 27/30.

#### Fit and implementation.

We lowercase and concatenate word unigrams and bigrams (up to 2,048 features) and character 3–5-grams (up to 4,096). We require document frequency of two, fit on the 720 distinct writer replies, use sublinear term frequency and scale each normalized block by $1/\sqrt{2}$. Handovers are requested as a single paragraph of about 90 Chinese characters or 55 English words. A clause without a new service inherits the most recent service set. Clauses with ambiguous assignment are skipped. We embed a placeholder when no clause can be found, in 57/4,320 Chinese writer slots, 82/4,320 English writer slots and 29/1,440 English reader slots. The normalized clause embeddings have dimension 1,024.

We use randomized singular value decomposition with eight iterations and seed 11833, ridge penalty 1, and $k$-means with 20 initializations and seed 27318. The reader inputs are centered on the reader log and divided by the root mean squared centered norm. Each output has a free intercept. We split credit uniformly for ties. Repeating the Chinese codebook fit for seeds 0–29 gives identical designated intention scores on B.

#### Comparisons.

The whole-report model subtracts the mean embedding over each writer event’s six placements, projects onto eight axes and fits one linear map on concatenated service features. Reader reports are centered over the reader log. Shuffles permute writer-report targets independently within each event. The sign control thresholds coordinates at zero at both endpoints and refits the reader. The English lexical control replaces clause embeddings with character TF–IDF (2–4-grams, up to 4,096 features). English and Chinese writer reports are generated separately for the same source events.

The paired regression in Table 8 uses the original reader replies with service-specific features and direct choice supervision. The paired assignment in Table 9 shares its predictor across services. For each of 240 reader replies it averages the teacher’s probability of selecting its service over the six placements for each purpose. A centered ridge map predicts these three scores from reply features. The assignment maximizing summed scores supplies the symbol. Both paired comparisons see extra information unavailable to the proposed fits.

The supplier reader-only model fits its vocabulary and shared ridge map on the 1,440 English clauses in the reader log. Targets are the probabilities of choosing that service for each purpose, centered by $1/3$. We apply the same predictor to the original replies at test time, then select the maximum-sum assignment. This control has no writer log and uses the same word and character feature settings as the supplier writer.

#### Analysis timing and intervals.

Local hashes record the fits and predictions. We fitted the initial models in Table 8 before collecting teacher choices on A. B added the codebook and continuous English lexical model. Joint recovery in B, code switches, the word check, extra controls in Table 9, capacity and prototypes were analyzed retrospectively. For C we fixed the three-bit writer, the raw dot product extension and targets before scoring. Other comparisons on C are exploratory. Bootstrap strata are style for A, ordered pair by style for B, and ordered pair by writing context for C. Paired differences use common draws. Local records document the fitting sequence and do not constitute preregistration.

## Alphabet size and detection bounds

> Minimum number of symbols and fixed bits for exact answers over three services with three possible statuses. The writer sees the statuses, the question arrives later, and no side information about the event is available. These are counting bounds.

| What a reader may request | Symbols | Bits |
|---|---|---|
| Choice if guaranteed unique | 6 | 3 |
| Unique choice or abstention | 16 | 4 |
| Every service’s status | 27 | 5 |

Table 5 summarizes the three contracts. Fix the three texts. A symbol decodes to a triple of service choices, one per purpose. It can match at most one of the six intended triples exactly. For $K$ symbols joint recovery is therefore at most $\min(1,K/6)$.

For mean individual accuracy, count the hits for one decoded triple against all six permutations. If its entries are all distinct, the sorted counts are $(3,1,1,1,0,0)$. With two equal they are $(2,2,1,1,0,0)$. With all equal each count is one. Relative to a budget of one hit per permutation a symbol can add at most two. Across the six assignments there are 18 questions, so for $2\leq K\leq 6$ the mean is bounded by $(6+2K)/18$. To attain it, include $012$ and $021$ as decoded triples and choose any other $K-2$ permutations. Each omitted permutation agrees in one place with at least one of the first two. Assign it accordingly. For $K=1$ the mean is $1/3$. Randomized schemes mix deterministic ones and cannot improve the bounds. If the symbol names the correct service for one fixed purpose, the remaining two services can exchange roles. This yields joint accuracy $1/2$ and mean $2/3$ at best. The analysis code additionally enumerates all 203 partitions of the six assignments.

#### Beyond three services.

For $n\geq 2$ services and $n$ statuses, the minimum alphabet sizes for the same three requirements are

$$
n!,\qquad n!+\sum_{k=0}^{n-2}\binom{n}{k}^{\!2}k!,\qquad n^{n}.
$$    (7)

For the first requirement, extend any partial assignment of unique statuses to a permutation. All $n!$ permutations are necessary because each pair differs on some valid query. For the middle requirement, choose the $k$ singleton statuses, the $k$ services they occupy, and a bijection between them. For $k\leq n-2$, assigning all remaining services one unused status realizes that answer pattern. Exactly $n-1$ singletons are impossible, and $n$ gives the full permutations. For the last requirement every status vector needs its own symbol. Taking ceilings of base-two logarithms gives the fixed widths. With five services these are 7, 10 and 12 bits. The gap reflects which distinctions readers may need, even with a perfect writer.

#### Detecting one pair for general $n$.

Fix a duplicated status $d$ and a missing status $l$. Any placement with $d$ twice has $n-2$ singleton statuses. Their positions determine the assignment because $d$ must fill both remaining slots. Thus the $N/2$ repeated assignments are distinguishable by valid queries. Equivalently, replacing $l$ by $d$ maps the $N$ permutations onto these assignments two to one, with one completion of each parity. Under uniform placement each assignment has probability $2/N$.

This proves the repeated-side count used in Equation 4. It holds separately for every $(d,l)$, so the same bound holds for any mixture of pairs under uniform placement within each pair. The same argument holds conditional on a fixed valid query if placements remain uniform within each condition and pair. When averaging over queries, we give each query the same weight in both conditions. No query need be known to the writer. The construction selects the even completion for every pair. Perfect detection needs disjoint alphabets for the $N$ balanced and at least $N/2$ repeated assignments, hence $3N/2$ symbols. With three roles this is nine. We checked every assignment with one pair for $n=3,4,5,6$ (18, 144, 1,200 and 10,800 patterns).

#### If false alarms are forbidden.

Write $t=K-N$, where $0\leq t\leq N/2$. All $N$ balanced assignments must now receive unmarked symbols. At most $t$ marked symbols remain, giving sensitivity at most $2t/N</annotatio$
