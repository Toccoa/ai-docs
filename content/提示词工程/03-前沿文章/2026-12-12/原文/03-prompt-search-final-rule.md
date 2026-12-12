# 原文存档｜Changing Only the Final Selection Rule in Prompt Search: A Descriptive Study and a Preregistered Replication

> 来源：arXiv 2612.16329　｜　日期：2026-12-10（arXiv 提交）
> 作者：Bowen Xu、Jiaying Li、Boyu Chen（斯坦福大学生物系 / 北京同仁医院 / 伦敦大学学院健康信息学研究所）
> 原文链接：https://arxiv.org/abs/2612.16329
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照；参考文献与附录已截去。

---

## Abstract

Automatic prompt optimisers end by returning one candidate from a pool of scored candidates. On an
imbalanced classification task this last step decides how the minority class is treated. We
compared two rules for selecting the final prompt from each completed search, validation accuracy
and balanced validation accuracy, applied to the same pool, and compared the two picks of each
search on the same test rows. Both studies use GEPA with the same proposer and two related
1.7B-parameter models, Qwen3-1.7B-Longevity and its base model Qwen3-1.7B. Study L (24
searches per model, one imbalanced LongevityBench task) is descriptive, because two binding
deviations changed the executed software after its freeze. In it the two rules returned
different text in 43 of 48 searches, and 43 of 48 searches met
the registered good-change endpoint (higher minority recall, balanced accuracy not lower by more
than 0.05). Study R is a preregistered confirmatory replication on a binary question about
medical abstracts (Medical Abstracts TC; 131 of 1,600 test rows positive); in its
recorded workflow the public test split was first fetched after the searches and both picks had
been registered. Its pooled tests did not reach the registered threshold: 33 of 56 control
searches met the good-change endpoint and 33 of 56 lowered majority recall, against a
threshold of 36 for each, so neither hypothesis was rejected. Under the registered rule both
misses are inconclusive, and the registered substantive-replication field is NO. The
tuned model met both registered per-model criteria: its two picks differed in
27 of 28 searches, with a mean change in minority recall of 0.162 (95%
interval 0.138 to 0.185). In the base model the two rules chose the same candidate
in 22 of 28 searches. Descriptively, in every search of study L and every control search of study R whose
picks differed, minority recall rose and majority recall fell. Neither study shows that the balanced
pick discriminates better. We make no claim about other tasks, models or optimisers.

††footnotetext: ∗These authors contributed equally.
†Corresponding author: Bowen Xu (bxu666@stanford.edu).

## 1 Introduction

Automatic prompt optimisers propose candidate prompts, score them and return one. OPRO
optimises instructions for task accuracy and compares training and test accuracy
[27]; MIPRO optimises a downstream metric that the user supplies
[17]; GEPA uses metric feedback during the search and scores when it
returns a candidate [1]. In each, some metric decides which candidate is
returned. These are examples of where the metric enters, not an estimate of how often any
particular final-selection rule is used.

On an imbalanced binary task, accuracy weights the two class recalls by the class shares, so a
candidate that answers the majority label more often can rank first on accuracy while it misses
many minority rows. Balanced accuracy, the mean of the two recalls [3],
weights them equally. Using balanced validation accuracy for the final pick is not new: Xia et
al. report it as a prompt-evolution baseline on binary diagnosis tasks [24],
and the fourth study of an earlier preprint by the present authors compared the two rules on the
same completed pools [25].

We hold the optimiser, the models, the search data and the completed candidate pools fixed, and
change only the rule that picks the final candidate: validation accuracy (GEPA’s own choice)
against balanced validation accuracy on the same validation rows. Because both choices come from
the same pool, each search gives one paired comparison on the same test rows. This paper reports
two preregistered studies of this design, with the same optimiser, the same proposer and the same
two models: Qwen3-1.7B-Longevity [11], a longevity-domain fine-tune, and
its base model Qwen3-1.7B [26]. Study L calls the two picks selected and
re-selected; study R calls them the accuracy pick and the balanced pick. The
terms name the same two rules.

#### Study L

(Sections 3 and 4) uses one imbalanced binary task of
LongevityBench [30], with 24 searches per model under a
protocol registered before its main searches (https://osf.io/57ye6/overview?view_only=0b6bf1e27b11425b99697236c604c5d8). Two deviations after the freeze, A1 and
A2, changed the software the run executed and are binding in shared scope
(Section 3.6); under the registered rule 3.5(2) no result of study L carries
confirmatory status, and we follow that rule throughout. Its test rows had also been used in
earlier work (Section 3.8).

#### Study R

(Sections 5 and 6) is a separately preregistered
replication on a new task in a new domain: a binary question about medical abstracts, built from
Medical Abstracts TC [21], with about 8% positive rows on the test frame.
Its two primary hypotheses are confirmatory tests with thresholds fixed in advance: H1, that the
balanced pick gives a guarded gain in minority recall in more than half of the searches, and H3,
that it lowers majority recall in more than half of them. A separate randomised arm (RA) changes
the search itself: for readable answers, the sentence “Correct.” or “Incorrect.” in the
feedback to GEPA’s reflection step is replaced by a neutral sentence (H6, tested only if H3
rejects). Four OSF registrations fix the order of design, lock, test access and analysis. The test
frame comes from the corpus’s official test split, without any test component linked to a train
row. In the recorded workflow the public test split was first fetched after the lock commitment,
which registered the searches and both picks, had been accepted. The frame is not model-naive: the
corpus was public before the models were released.

#### What we report.

- •

Study L (descriptive). The two rules returned different text in 43 of
48 searches, and 43 of the 48 searches met the registered good-change
endpoint: higher minority recall, with balanced accuracy not lower by more than 0.05.
Specificity was lower in every search whose texts differed (Sections 4.1 and 4.2).

- •

Study R (confirmatory). The pooled tests did not reach the registered threshold:
33 of 56 control searches met the good-change endpoint and 33 of 56 lowered
majority recall, against 36 for each, so neither H1 nor H3 was rejected; under the registered
rule both misses are inconclusive, and the registered substantive-replication field is
NO (Section 6.1). The tuned model met both registered
per-model criteria, with the two picks differing in 27 of 28 searches. In the
base model the two rules chose the same candidate in 22 of 28 searches, which
capped the pooled count (Section 6.2). The H6 gate stayed closed (Section 6.4).

- •

Mechanism. Neither study shows that the balanced pick ranks cases better. In study L
the planned comparison was not evaluable (Section 4.3); in study R the pooled label of
the registered read-out comparator is “Unresolved”, and its clearest change is a higher
share of rows scored Yes at the default threshold (Section 6.7).

- •

The trade (descriptive). Under the primary scoring rules, minority recall rose and
majority recall fell in all 43 different-text searches of study L and in all 33
different-text control searches of study R. H3 tests how often majority recall fell across all 56
control searches, a count that the number of different-text searches caps.

#### What we do not claim.

The two studies share one optimiser, one proposer and two
closely related small models. They say nothing about other optimisers, models or tasks, and
nothing about why the two rules differ. Study R’s per-model criteria are registered substantive
criteria, not tests, so its tuned-model result is not a confirmatory replication in that model
alone.

#### Contributions.

(1) Two applications of a known design that changes only the final
selection metric and keeps everything upstream fixed, with the complete per-search outcomes of
48 searches in study L and 80 in study R. (2) A preregistered replication in which, in the recorded
workflow, the public test split was first fetched after the searches and picks had been
registered, reported with its non-rejection: the pooled count did not reach its threshold, and in
one of the two models the two rules usually agreed, which capped the count. (3) Every
deviation and unplanned event of both runs, with its timeline and consequence.

## 2 Related work

#### Direct precedents for balanced-accuracy final selection.

Xia et al. [24] study prompt optimisation for binary multimodal clinical
diagnosis. Among their baselines is BAcc-Select, which keeps the accuracy-based prompt
evolution (Accuracy-PE) with its unweighted instance-level correctness scores and binary
feedback and changes only the final selection to validation balanced accuracy. They
compare it with Accuracy-PE on three chest-radiograph findings with two vision-language
models and report mean test AUROC and balanced accuracy, with across-run variability in
an appendix; a separate ablation changes only the final selection to AUROC. Their
reported summaries are means and standard deviations; we do not read them as reporting
a paired per-search endpoint like ours. The fourth study of Xu et al. [25],
comparison (d), is the methodological antecedent of both studies: it re-selected from the
same completed pools of its skewed accuracy condition by balanced validation accuracy and
evaluated the two choices in pairs. It used the CREAK and resolved Manifold questions with
Qwen3-1.7B and SmolLM3-3B, five searches per model and task for this contrast, aggregated
the within-run paired test differences by cell, and its results were descriptive because of
its deviation D001. Its five-point guard applied to the lower bound of the interval for the
cell-mean change in balanced accuracy, together with a positive lower bound for minority
recall; ours applies the guard to the observed change in each search and counts the
searches that meet it (Sections 3.3 and 5.5). After reviewing the pilot’s R3
diagnosis on 1 November 2026, the authors added comparison (d) as an exception to their
pilot rule and adopted its five-point non-inferiority guard, then registered it on OSF on
3 November before the main searches and any replication or test calls. At the level of
cell means it reported higher minority recall and lower majority recall under the balanced
rule. These are descriptive point estimates, some of its reported intervals cross zero, and
its intervals carry a limitation from a proposer seed shared across runs (its deviation
D002). The exact computation from integer counts and the tie rule (ties to the lowest pool
index) used in study L are those of the implementation shared with that study, as stated in
study L’s registered protocol (section 0.2), not facts read from the preprint. Earlier
still, Sanghera et al. chose among manually developed screening prompts by balanced
accuracy [20]. Study L applies that contrast
to LongevityBench task LB-0042 with new runs, a per-search good-change endpoint, 24
searches per model and the complete paired per-search series (Section 3.7).
Study R repeats it on a second task, with confirmatory tests fixed in advance; in its recorded
workflow the public test split was first fetched after the searches and picks had been
registered.

#### The metric in prompt optimisation.

OPRO optimises instructions for task
accuracy and reports training and test accuracy [27]. MIPRO optimises
instructions and demonstrations for a downstream metric that the user supplies
[17]. GEPA uses metric feedback and scores both during its search
and when it returns a candidate [1]. Earlier work has studied the
metric itself: APE defines two score functions for choosing among generated
instructions, execution accuracy and log probability, and compares how well score
functions track test accuracy [31]; Yang et al. compare
probability-based criteria for selecting a prompt among candidates, which they unify as
variants of a mutual-information objective [28]. Han and Kim
[8], in a preregistered study of GEPA, MIPROv2 and TextGrad with an
output contract and a short output cap, report that optimising a scored target can
break unscored output requirements, and attribute much of the observed failure to
truncation and answer extraction; with a longer cap, the content regression they report
fell below one point. In studies L and R the candidate pool is fixed and only the final
ranking metric changes.

#### Label bias in prompted classification.

Prompted language models lean
toward some labels: toward the majority or most recent label in few-shot prompts, and
toward common tokens [29]. Such biases have been grouped into
vanilla-label, context-label and domain-label biases and reduced by calibration
[7], and measured across hundreds of tasks and several models
[19]. Here we only observe, on these rows, a trade between the two
class recalls when the final rule changes.

#### Clinical prompt optimisation and domain checkpoints.

Cagan et al. [4] measured sensitivity falling to zero while accuracy stayed
near 0.95–0.97 during agentic optimisation of clinical symptom-detection prompts, with
one trajectory per symptom; their search used sensitivity and specificity targets and
F1-based selection, not accuracy. Jeong et al. [13, 14]
compared medical and base checkpoints with prompts selected per model from a fixed grid
by validation exact match. Singhvi et al. [22] applied GEPA,
MIPROv2 and SIMBA to vision-language models including Gemma3-4B and MedGemma-4B-IT on
medical imaging tasks.

#### The study R corpus.

Medical Abstracts TC was introduced by Schopf et al. to
evaluate zero-shot and similarity-based text classification [21]. Each row
is a published abstract with one of five condition codes. We use it only as a source of rows and
labels for a binary question; the codes come from the corpus, not from a clinical reading, and
the same abstract can carry more than one code (Section 5.1).

#### Thresholds and prompt choice.

Weng et al. [23] compared
fitting a decision threshold with selecting prompts from a fixed prompt grid, and Kuo et
al. [15] compared prespecified prompt strategies at default and Youden
thresholds on an imbalanced ICU mortality task.

#### Imbalanced evaluation and model selection.

Accuracy equals
π​sens+(1−π)​spec for a minority share π so with a small
π it is dominated by the majority recall; balanced accuracy,
(sens+spec)/2( gives the two recalls equal weight and is 0.50.5 for
any constant valid label. Brodersen et al. discuss this measure and its treatment of
imbalanced data [3]. Choosing among many candidates on a
finite validation set is model selection, and the selection criterion itself can be
overfit, which biases later performance estimates [5]: searching
many candidates can overfit the validation scores used for selection, and held-out scores then
estimate the performance of the selected prompts. Our design compares two such criteria on the
same candidates. It does not correct for
selection on the validation set; both rules are exposed to it.

## 3 Study L: design

### 3.1 Task, rows and models

#### Task.

We use one binary task of a public longevity benchmark, LB-0042 of
LongevityBench [30, 10]. Each item gives a
participant record from a national health survey (age and sex, body measures,
laboratory values, blood pressure, medications and history of disease) and asks whether
the participant survived ten years after the examination. “No” is the minority label;
we call its recall sensitivity (minority recall) and the recall of “Yes”
specificity. We make no clinical claim: this is a public benchmark used to
evaluate a search method.

#### Rows.

The test partition has 1,577 usable rows, 252 “No”
and 1,325 “Yes”. The primary paired endpoints, computed from generations, use
all of them; the read-out summaries have eligibility rules of their own
(Section 3.4). GEPA’s training and validation sets are one fixed pair drawn from
the search partition, each of 300 rows (51 “No”,
249 “Yes”), used by every search of both models. A second held-out
partition of the same task (796 usable rows, 141 “No”) is read only
for the no-search seed read-outs of Part D; it is part of this task, not study R. The
partitions are the corrected LB-0042 pools of the earlier preprint
[25, Appendices E.2–E.3] (Section 3.7), so their class counts,
and the accuracies of answering one label throughout, are shared with it. The two flags named in the protocol are the global row
exclusions: rows carrying either are excluded from every analysis, beside the
analysis-specific eligibility rules of the read-out. The search sets were also built outside a
called-row inventory, which removes only the earlier study’s GEPA training, validation
and pilot lists (385 keys across tasks, 205 of them usable
LB-0042 search rows), and outside study L’s own pilot rows. The inventory is not a
freshness certificate; prior use of the rows is described in Section 3.8.

#### Models and serving.

The tuned model is Qwen3-1.7B-Longevity
[11], a longevity-domain fine-tune of Qwen3-1.7B released with
LongevityBench [30]; the base model is
Qwen3-1.7B [26, 18]. Both weights are used unchanged and pinned by hash.
Both are served by vLLM [16] in a batch-invariant mode, with thinking
off, temperature 0 and at most 1,500 new tokens. Answers are parsed by a letter
scorer inherited from earlier work (Section 3.7); an unparsed answer counts as
wrong in its class.

### 3.2 Search and the two selection rules

Each search is one GEPA run [1] with the accuracy objective
and a budget of 6,000 metric calls, starting from the seed prompt (the
row’s own system prompt with no added instruction). The reflection model that proposes
new prompts is Intern-S1-mini [12, 2]. Each search has its own
optimiser stream seed, its own proposer request seeds, and its own run folder and
cache. There are two cells, one per model, with 24 searches each.

From each completed pool we take two candidates:

- •

selected: GEPA’s own return, the candidate with the highest validation
accuracy;

- •

re-selected: the candidate with the highest balanced validation
accuracy, computed exactly from integer counts on the same validation rows, with
ties going to the lowest pool index.

No new search is run for the second rule. Both candidates are then generated on all
test rows.

### 3.3 Endpoint

For search ss, let dsd_{s} be the sensitivity of the re-selected candidate minus that
of the selected one, and bsb_{s} the same difference in balanced accuracy, both exact on
the test rows. Because balanced accuracy is the mean of the two recalls, the
specificity difference is 2​bs−ds2b_{s}-d_{s}. A search is a good change if the two
candidates are different texts, ds>0d_{s}>0 and bs≥−1/20b_{s} Searches that returned
identical text are not good changes.

The registered primary analysis counts good changes XX among all 48
searches, unconditional on text disagreement, and compares the exact one-sided binomial
tail P⁡(Bin⁡(48,1/2)≥X)P( X) with 0.025, that is X≥32X 32{}. The
registered parameter πg is the probability of a good change, averaged over the two
cells, over new optimiser streams on these fixed rows, models and search set-up; the
registered null is πg≤1/2 1/2. The protocol takes the 48 indicators to be
independent Bernoulli variables, conditional on its isolation rules (separate runs,
caches and seeds; one proposer request in flight at a time). Under that assumption,
Hoeffding’s bound for independent trials with unequal probabilities
[9] gives P⁡(X≥c)≤P⁡(Bin⁡(n,p¯)≥c)P(X c) P( c) whenever
c≥n​p¯+1c n where p¯ is the mean probability. With n=48n=48 and
p¯≤1/2 1/2, the registered cutoff c=32c=32 meets this condition (32≥2532 25),
so the binomial tail at 1/21/2 bounds the size. The exact binomial number is therefore a
reference calculation and the pooled statement a bound. Means of dd and bb, per-cell counts,
the cross-tabulation of “d>0d>0” by “b<−0.05b<-0.05”, threshold counts and all
48 per-search values are registered as descriptive outputs. Because of the
deviations below, none of these numbers yields a decision for this run.

### 3.4 Read-out analyses

To ask whether re-selection changes how well a prompt ranks cases or only where it
puts its decision threshold, the protocol adds a one-token read-out: one extra call
with a single output token and the top 20 log-probabilities. Using each row’s own
mapping of the two labels to option letters, the score is

|
| s=log⁡(∑letters of “No”p)−log⁡(∑letters of “Yes”p),s= of ``No''}}p of ``Yes''}}p
|

with the probabilities summed before the logarithms. A row whose top-20 list lacks one
of the two classes has no finite score; it is counted as a failure and never imputed.
The decision is “No” when s>0s>0. AUROC is the rank statistic of ss with “No”
positive and ties counted one half; dAUC=2​Φ−1​(AUROC)d_{
with the AUROC clipped to [10−9,1−10−9][10^{-9},1-10^{-9}] if it is 0 or 1. At the operating point
s>0s>0, with hit rate HH (“No” rows decided “No”) and false-alarm rate FF,
dop=z⁡(H)−z⁡(F)d_{ and the criterion c=−(z(H)+z(F))/2c=-(z(H)+z(F))/2 (c>0c>0: a lean toward
“Yes”), both computed with the log-linear correction of the two rates.

A prompt is read out with one of three answer prefixes after the open assistant turn:
empty (nothing), cue (“Answer:”) and bold (“Answer: **”). They
are tried in that order on the prompt’s validation rows, and the first form that is
valid (per class: mean coverage of the two option letters at least 0.80, a failed row
contributing zero coverage; at most 5% of rows without a finite score; at least 10
finite scores; and, over the rows whose generated answer parsed, agreement of the
read-out decision with that answer at least 0.90 overall and 0.80 per class, a row
without a finite score counting as a disagreement) is locked before any test read-out
and used unchanged on test. A form is part of the measurement, so read-out results are
conditional on it. A prompt with no valid form keeps its place in the primary analysis
and is excluded from the read-out analyses. On test, a prompt whose locked-form
read-out has fewer than 10 finite scores in a class is not estimable there. Paired
read-out contrasts use the rows where every member has a finite score (one common mask)
and need at least 10 finite scores per class on that mask as well.

Four read-out analyses were registered: S2 (the pooled test AUROC difference,
re-selected minus selected, over searches whose two prompts share a locked form), S3
(the two rules’ available read-out summaries: sensitivity, specificity, AUROC and
criterion), Part D (each model’s seed prompt in a form fixed by the pilot, with no
search) and Part T (a threshold fitted on the seed’s validation read-out, against the
search gains). After the pair exclusions, a cell in which more than a quarter of the
distinct prompt texts are excluded is not evaluable for S2 and T. S3 still summarises
the available records, and Part D still measures the separately fixed seed forms.

### 3.5 Registration, locks and checks

The protocol was frozen on 2026-11-19 at 01:58 UTC, before the main searches, and
registered on OSF the same day (https://osf.io/57ye6/overview?view_only=0b6bf1e27b11425b99697236c604c5d8); the authors’ log records the first author’s
report of the registration at 02:55 UTC, under embargo until 2027-12-31.
Appendix C points to the registered file and gives its SHA-256. Before the first test call, the pools, the selected and re-selected
identities of every search and the read-out forms were committed and their hash logged.
Two stages were planned to be repeated as determinism checks, on a target of
500 request identities per model: the primary generations (compared in
parsed answer, correctness and finish reason) and the test read-outs (compared in
log-probabilities to six decimals and finish reason). Three of the four checks covered
500 entries and 500 distinct identities; the tuned
read-out check covered 514 entries and 334
distinct identities (A4). All entries of all four agreed (Appendix G). Parts D
and T had no determinism recheck of their own.

### 3.6 Deviations and their consequence

Four deviations were recorded in an append-only addendum to the protocol. Each was
classified before the analyses it affects were run; the exact timelines differ and are
given in Appendix B.

- •

A1 (binding, shared scope): after a technical stop of the first test
read-out attempt, which failed before building any request, a path file and one
symbolic link were added to the serving interpreter, changing its import behaviour
outside the package pins. Classified after the primary test generations existed and
before any test read-out was sent.

- •

A2 (binding, shared scope): an intentional post-freeze performance change.
An import hook substituted unpinned incremental code for the frozen request-log
reader, at the boundary between the tuned and the base test read-out stages: the
tuned stage ran wholly under the frozen reader and the base stage wholly under the
new one. Classified when the tuned test read-outs were being generated, before the
author or the executor had seen any read-out values or results.

- •

A3 (procedural, shared audit scope, not shown to be binding): a diagnostic
replay parsed in memory the first record of 459 files outside its
declared scope. Classified on discovery.

- •

A4 (read-out recheck and S2 scope, nonbinding for the primary): the tuned
read-out recheck returned 514 agreeing entries covering
334 distinct identities, not 500; a
record-specific overlay let the frozen events step accept it. Classified after the
agreement of its entries was known and before the primary, bundle and analysis
phases ran.

Under registered rule 3.5(2), a binding deviation in shared scope makes the verdict
“descriptive”: every number is reported and none carries confirmatory status. The
frozen verdict code does not read the deviation journal and printed “supported”,
shown as “confirmatory”; that machine string is kept in the record but is not the
study’s result.

### 3.7 Provenance

The design comes from the fourth study of an earlier preprint by the present authors
[25], comparison (d), described in Section 2. From it, study L’s
registered protocol (its section 0.2) inherits the GEPA set-up with the Intern-S1-mini proposer and the
batch-invariant serving, the re-selection rule (balanced validation accuracy computed
exactly from integer counts, ties to the lowest pool index), the prompt interface and
the call log. From the first study of the same preprint it inherits the LongevityBench
partitions (the corrected LB-0042 pools, 25, Appendices E.2–E.3), the letter scorer, the request path of the corrected caller and the two row
exclusions. Study L reuses that design but not its runs: every search, pool and test
generation reported here is new, and none of Study L’s empirical results comes from the
earlier preprint (the design facts in Section 2 do).

### 3.8 Prior use of the rows

The rows were used in earlier, separate experiments by the authors, some of them
reported in Xu et al. [25]. All 252 usable minority test rows and all
141 usable minority rows of the second held-out partition had been used as
search or validation rows, and every usable row of both partitions had been evaluated
by earlier models and prompts in the first and second studies of that preprint. Of the
1,576 usable search rows, 1,475 had earlier been used as search
or validation rows. No earlier prompt entered study L’s pools, and no test result fed
back into its new searches or selections. The paired design controls the row comparison
between the two rules, but it does not remove the effects of prior exposure: the task,
the hypothesis and the procedure were chosen with knowledge of earlier aggregates, and
whether either model saw these rows in training is unknown. This is not a clean test on
unseen data and not a test of generalisation. These counts cover the earlier calls in the
authors’ own run records, including those of the first and second studies of that preprint;
they cover no one else’s calls. Version 5 of the preprint also reports a later instruction
panel on LB-0042 (its section 7.1); its row overlap with study L’s partitions is not counted
here.

## 4 Study L: results (all descriptive)

Every number in this section is descriptive under rule 3.5(2)
(Section 3.6). Each traces to the authors’ results report or its machine
output; numbers marked as derived are the authors’ arithmetic on machine values.
Appendix D lists every registered output with its status.

### 4.1 The primary quantities

Figure 1: The 48 per-search changes on the 1,577 test rows
(descriptive), in signed percentage points. Each marker is one GEPA search, and markers
can overlap: the 5 searches that returned identical text (1
tuned, 4 base) all lie at the origin, and one tuned and one base search
(tuned index 11 and base index 7) lie at the same point, (+11.9,+0.1)(+11.9,+0.1), marked by
the grey circle; the base markers are drawn open so that both remain visible. Every search whose two rules returned different text
lies at d>0d>0 and above the dashed line.

The two rules returned different text in 43 of the 48 searches
(Figure 1, Table 1).

- •

Unconditional count. 43 of the 48 searches met the
registered good-change endpoint. This is the registered statistic. The numerical
value of the registered calculation is
P⁡(Bin⁡(48,1/2)≥43)=1,925,357/248=6.84×10−9P( 43)=1{,}925{,}357/2^{48}=6.84 10^{-9}; under A1 and A2 it carries
no confirmatory meaning.

- •

Conditional count. Among the 43 searches whose rules returned
different text, 43 of 43 met the endpoint: in each, d>0d>0 and
b≥−0.05b This count is conditional on observed disagreement and is not a
registered decision.

- •

The other five. The 5 searches that did not meet the
endpoint all returned identical text, so d=b=0d=b=0. No search with different texts had
d=0d=0, and no search had b<−0.05b<-0.05.

Table 1: Primary quantities over the 48 searches (descriptive). The row
“among different-text choices” counts signs only among searches whose two rules
returned different text; the row “all choices” counts ties over all searches, where
the identical-text searches have d=0d=0.

|
| tuned
| base
| both

| Searches
| 24
| 24
| 48

| Met the good-change endpoint
| 23
| 20
| 43

| Identical text
| 1
| 4
| 5

| Different text
| 23
| 20
| 43

| d>0d>0 / d<0d<0 / tie, among different-text choices
| 23/0/0
| 20/0/0
| 43/0/0

| Ties (d=0d=0), all choices
| 1
| 4
| 5

| Searches with b<0b<0
| 5
| 4
| 9

| Searches with b<−0.05b<-0.05
| 0
| 0
| 0

| Mean dd
| 0.1391
| 0.4268
| 0.2829

| Mean bb
| 0.0231
| 0.0539
| 0.0385

| Mean specificity change 2​b−d2b-d (derived)
| −0.0928-0.0928
| −0.3189-0.3189
| −0.2059-0.2059

#### Cross-tabulation and extremes.

Of the 48 searches, 43
had d>0d>0 and b≥−0.05b 5 had neither d>0d>0 nor b<−0.05b<-0.05, and none
had b<−0.05b<-0.05. The lowest dd was 0 (at the identical-text searches) and the
lowest bb was −0.0323-0.0323. Balanced accuracy was lower in 9 searches
(5 tuned, 4 base), each time by less than the margin; all
48 values are in Appendix A.

### 4.2 Means, per-cell values and what was traded

The pooled mean of dd was 0.2829 (approximate 95% descriptive interval [0.2104,
0.3554], df 27.6) and of bb was 0.0385 (approximate 95% descriptive interval [0.0186,
0.0584], df 31.7). These intervals combine a between-search component and a shared-row
component from a group bootstrap over the test rows; they assume a roughly normal mean,
carry no guaranteed error rate, and no decision uses them. Per cell, the mean dd was
0.1391 (tuned) and 0.4268 (base), and the mean bb was 0.0231 and
0.0539. The registration gives intervals for the pooled means only.

The gain in minority recall came with lower specificity. From the same 48
exact pairs, the mean specificity change 2​b−d2b-d was −0.2059-0.2059 (tuned −0.0928-0.0928, base
−0.3189-0.3189; derived arithmetic). Specificity was lower in all 43 searches whose
texts differed and unchanged in the 5 identical-text searches. Whether this
trade is worth making depends on the costs of the two errors, which study L does not
model.

#### S3: available read-out summaries.

Table 2 summarises the two rules’
prompts on the test read-out, separately for each rule, over the search-role records
whose prompt has a valid locked form and enough finite scores. The two rows are
available-case summaries of different sets of records, not a paired contrast:
38 accuracy-selected records (24 tuned, 14
base) and 29 re-selected records (24 tuned, 5
base). Their AUROCs are separate role means and do not stand in for S2, which was
analytically not evaluable and whose read-out recheck has descriptive status under A4
(334 distinct identities from 514 entries, against a target of 500 distinct identities;
Section 4.3).

Table 2: S3: available-case summaries of the two rules (validation accuracy and balanced
validation accuracy) on the test read-out (descriptive; conditional on each prompt’s
locked form). nn counts search-role
records (tuned + base). cc is the decision criterion (c>0c>0: a lean toward “Yes”).

| Rule
| nn
| Sens.
| Spec.
| Bal. acc.
| AUROC
| dAUCd_{
| dopd_{
| cc

| accuracy (selected)
| 38 (24+14)
| 0.3737
| 0.9456
| 0.6597
| 0.7718
| 1.1838
| 1.1756
| 1.3680

| balanced accuracy (re-selected)
| 29 (24+5)
| 0.6753
| 0.7987
| 0.7370
| 0.8177
| 1.3467
| 1.3654
| 0.2117

#### The no-search prompts.

Table 3 gives the seed prompt and a
fixed instruction prompt (INSTR, written without reading any task item), generated on
test and scored from their parsed answers. The tuned seed prompt reached balanced
accuracy 0.750. The base seed prompt was right on almost every “No” row and
almost no “Yes” row (sensitivity 0.980, specificity 0.016). In
the tuned cell the accuracy rule returned the seed prompt itself in 19 of
24 searches (authors’ count from the post hoc eligibility table).

Table 3: No-search prompts generated on test (descriptive). Correct answers out of
252 “No” and 1,325 “Yes” rows; balanced accuracy is derived from the
two recalls.

| Model
| Prompt
| No correct
| Yes correct
| Sens.
| Spec.
| Bal. acc.

| tuned
| seed
| 141
| 1,246
| 0.560
| 0.940
| 0.750

| tuned
| INSTR
| 114
| 1,263
| 0.452
| 0.953
| 0.703

| base
| seed
| 247
| 21
| 0.980
| 0.016
| 0.498

| base
| INSTR
| 200
| 514
| 0.794
| 0.388
| 0.591

### 4.3 Discrimination or threshold? Not answered

The read-out analyses were meant to say whether the re-selected prompts rank cases
better or only move the decision threshold. Study L does not answer that question.

#### S2 is not evaluable.

Of the base cell’s 44 distinct prompt
texts, 26 had no valid read-out form, 13 more were lost
because the other prompt of their search had none, and 5 were kept (post hoc
accounting by the pinned rule): 39 of 44 excluded, over the
limit of one quarter. All 29 distinct tuned prompt texts were kept. S2,
the pooled AUROC difference, is therefore analytically not evaluable, and the machine
output gives no interval. Separately, under A4 the read-out recheck that S2 relies on
has descriptive status, because the tuned recheck covered 334
distinct identities rather than 500.

#### Seed read-out (Part D).

With the seed prompt in the form fixed by the pilot
(tuned: empty; base: bold), the tuned model’s test AUROC was 0.892 (95%
component-bootstrap interval [0.872, 0.910]) and the base model’s 0.664
([0.625, 0.700]), a gap of 0.228. The registered benchmarks were a tuned
lower bound of at least 0.75 (observed 0.872) and a gap of at least
0.15 (observed 0.228). The base model’s read-out decided “No” on a share of
0.990 of rows. These are measurements of each seed prompt with its fixed form
on these rows: the format probes in Appendix F show that the values depend on the
form, and the base model’s lower AUROC is limited to these prompt-and-form measurements.

#### Threshold comparison in the tuned cell (Part T).

The seed’s validation
read-out, in its fixed form, gave the threshold that maximises validation balanced
accuracy (lowest threshold on ties), s=−1.3750s=-1.3750, which was applied unchanged on
test (common rows 1,577 and 1,577). On the test read-out the seed’s
balanced accuracy was 0.7500 at its own operating point (s>0s>0) and 0.8085 at
the validation-fitted threshold, a gain of +0.0586+0.0586 (computed before rounding). The
mean gains of the searched prompts over the seed at its own operating point were
−0.0052-0.0052 (selected) and +0.0177+0.0177 (re-selected), each read out in its own locked form,
which may differ from the seed’s. The threshold gain was therefore larger than either
mean searched-prompt gain in the tuned-cell read-out. Neither mean exceeds 0.02,
so both registered ratios are undefined and the comparison counts neither way. This does
not establish that every searched prompt gained less, that generation-based performance
would change in the same way, or that a threshold change explains the selection
contrast; probability calibration was not tested. Part T is not evaluable in the base
cell.

## 5 Study R: a preregistered replication on medical abstracts

Study R repeats study L’s contrast on a new task in a new domain. What it keeps from study L:
the two checkpoints, the proposer, GEPA with study L’s driver settings, and the change of the
final rule alone, from validation accuracy to validation balanced accuracy on the same pool. What
it changes: the task is a binary question about medical abstracts, the public test split was first
fetched in the recorded workflow after the searches and their picks had been registered, and the
primary hypotheses are confirmatory tests with thresholds fixed in advance. It also adds a separate
randomised arm that changes the feedback GEPA’s reflection step receives (Section 5.3);
there, unlike in the within-pool comparison, the search itself can change. In this section and the
next we call study L’s selected and re-selected candidates the accuracy pick
and the balanced pick, and the two models the two checkpoints. Minority
recall is recall on the minority class (Yes here, No in study L) and
majority recall is recall on the majority class.

Everything in this section was fixed in the registered protocol before the run, except where a
paragraph says otherwise. Section 5.7 lists what happened during the run that the
protocol did not foresee.

### 5.1 Task and data

#### Corpus.

Medical Abstracts TC [21], Hugging Face dataset
TimSchopf/medical_abstracts at commit d6afbd7f, licence CC BY-SA 3.0. Each row
holds an abstract and one of five condition codes (neoplasms, digestive system diseases, nervous
system diseases, cardiovascular diseases, general pathological conditions). We used the data for
private research only, publish aggregates only, and do not redistribute any abstract text. The
chain of rights for the underlying abstracts is not documented by the dataset.

#### Binary labels.

The same abstract can occur in several rows with different codes. We
linked rows into components (two rows are linked if their normalised texts are equal, if the
Jaccard similarity of their word 5-gram sets is at least 0.9, or if either checkpoint’s tokenizer
view truncated to 1,024 tokens is equal; components are transitive) and gave each component one
label: Yes when every observed
code is “digestive system diseases”, No when every observed code is one of the other
four, and no label (the component is excluded) when the codes mix the two. The estimand is
agreement with the corpus code, not a clinical judgement; a digestive tumour coded only as a
neoplasm is a No.

#### Prompt.

Each checkpoint’s chat template, with thinking off. The system message is the
harness text that GEPA optimises. The user message is fixed:

Classify the following medical abstract.

Abstract: """`&lt;abstract>`"""

Is this abstract mainly about a disease of the digestive system? Answer Yes or No.

Abstracts are truncated to 1,024 tokens. The seed harness is empty (no system turn).

#### Parsing.

The primary parser takes the answer as Yes or No if exactly one
of the two words occurs (as a whole word, any case); both or neither is an invalid answer. Two
parsers are registered as sensitivity analyses: a strict parser (the whole answer, after trailing
punctuation and whitespace are removed, must be exactly yes or no) and study L’s
answer rules 2 to 5 rewritten for the labels Yes and No. Invalid answers count as
errors in both classes. Recall is TP/P, majority recall (specificity) is TN/N, balanced accuracy
is their mean.

### 5.2 Development data

Development rows come only from the official train split. After a single-reader gold screen, the
eligible train components were allocated by an exact optimisation with a committed seed into
fixed partitions: GEPA-train (300 components, 31 Yes), GEPA-val (300, 31), calibration
(1,400, 145; with a 400-row generation subset, 60 Yes), pilot partitions and an audit
partition. The development partitions are set at about 10% Yes, above the natural share
(6.7% of eligible train components).

#### Gold screen.

Before allocation, one reader (J.L., a medically qualified author,
blinded to the codes and quotas and without AI assistance) answered the question for 100
Yes and 100 No components drawn by a committed seed. The reader saw each full
abstract and a rubric that named the digestive organs and counted tumours of these organs as
Yes; model scoring uses the corpus codes, under which a digestive tumour coded only as a
neoplasm is No. The reader could also answer Unsure, which would have counted as a
disagreement, and used it zero times. The 200 screened components were excluded from the
development allocation. The gates, fixed before the
packet was built, were at least 85 of 100 and at least 92 of 100 agreements. The reader agreed
with the code on 85 of 100 Yes components (classwise exact 95% interval 0.765–0.914),
so this side passed exactly at its threshold, and on 93 of 100 No components
(0.861–0.971). The seven No-side disagreements were 2 of 21 neoplasm, 1 of 18 nervous
system, 0 of 21 cardiovascular and 4 of 40 general-pathology components. One reader cannot
separate label error from disagreement between readers, and we assert no label-noise rate.

### 5.3 Models and search

#### Checkpoints.

Two task cells: Qwen3-1.7B-Longevity [11]
(insilicomedicine/Qwen3-1.7B-Longevity, revision edfe55ff) and its base model
Qwen3-1.7B [26] (revision 70d244cc), both in bfloat16. The proposer is
Intern-S1-mini [2] (revision 0f25c8f6). All are served by vLLM 0.30.0
[16] in batch-invariant mode on one RTX 5090. Task calls use temperature 0 and at most 1,500 new tokens;
the proposer runs with thinking on and at most 8,192 new tokens.

#### GEPA.

GEPA 0.1.4 [1] with study L’s driver settings
(Section 3.2): a budget of 6,000 metric
calls per search, minibatch 3, round-robin module selection, no merge, and the skip of all-perfect
batches. Each search optimises the system message on GEPA-train and scores candidates on GEPA-val.

#### The two picks.

From each search’s final pool of distinct candidates we take the
accuracy pick (highest GEPA-val accuracy, GEPA’s own rule) and the balanced pick
(highest GEPA-val balanced accuracy, from the same pool), with study L’s tie rules. When the two
rules choose the same candidate, the pair is a same-text pair.

#### Streams and the RA arm.

Each checkpoint has 40 search slots, each with its own
committed seed stream. Per checkpoint, 12 slots were assigned at random to the RA arm by one draw
of operating-system entropy over all (4012) subsets; the other 28 are control slots. The
draw was made under the first design commitment, after it was accepted and before any
search, and was carried forward unchanged to the later commitments (Section I.6). In
an RA search the reflection records keep their content and order, but for every readable answer
the explicit correctness sentence (“Correct.” or “Incorrect.”) is replaced by “The response
gave a readable answer.”. The cut-off suffix and the feedback for unreadable answers stay as in
control. The rules for scoring, acceptance, Pareto selection, the skip of all-perfect batches and
the final selection stay fixed. The proposer can still receive indirect cues (the task wording,
the current instruction, the batch’s answers and the score-selected trajectory), and because the
feedback differs, the search trajectory and the candidate pool can change. The statement “only
the final rule changes” applies to the within-pool comparison, not to this arm. H1 and H3 use
control searches only.

### 5.4 Test frame

In the recorded workflow the public test split was first fetched after the lock commitment C1
had been accepted and the run had entered its test stage (Section 5.6). The frame is built
on the two official splits together: rows of both splits are linked into components by the rules
above (exact text, near-duplicate text and equal truncated tokenizer views), and every component
that touches any official train row, or whose codes mix the two binary labels, is excluded. Each
remaining component contributes one representative row. In this run 1,757 representatives were
eligible. Because this exceeds 1,600, 1,600 were drawn: the seed is the SHA-256 of a fixed tag,
the registered digest of the code archive’s manifest and the SHA-256 of the canonical list of
eligible representatives; each row index is then hashed together with the seed, and the 1,600
lowest hashes are taken. No other randomness is used. Rebuilding the frame and the draw needs the
two pinned data files and the registered rules and digests. The OSF read-back gates the execution
and supplies no randomness. The registered floors were 1,200 rows and 120 Yes. Of the 1,600
drawn rows, 131 are Yes and 1,469 No; always answering No
scores 1,469/1,600 = 0.918125 accuracy on this sample. Both picks of every search,
and the empty seed, were generated on all 1,600 rows. The test split is public. That no
author and no assistant looked at test rows outside the recorded workflow is the authors’
declaration; the records cannot show it.

### 5.5 Endpoints

#### Per search.

For each search, dd is the change in minority recall (balanced pick minus
accuracy pick, on the same rows), ss the change in majority recall, and b=(d+s)/2b=(d+s)/2 the change in
balanced accuracy. A good change needs different texts, d>0d>0 and b≥−0.05b An
H3 event is a decrease in the number of true negatives (s<0s<0). Same-text pairs are
neither, and stay in every denominator.

#### H1 and H3 (confirmatory).

Pooled over the two checkpoints’ 56 control searches:

- •

H1: X1X_{1}, the number of good changes, rejects at X1≥36X_{1} 36;

- •

H3: X3X_{3}, the number of H3 events, rejects at X3≥36X_{3} 36.

The reference is the exact one-sided Binomial(56,12)(56, 0.0220 is its tail at 36, and it
bounds the probability of a false rejection together with a complete run under the registered
null (independent streams, the two checkpoints pooled with equal weight). No size conditional on
completion is claimed. X1X_{1} cannot reach 36 if fewer than 36 control pairs differ in text. The replication family is H1 alone
at 0.025; the mechanism family is H3 at 0.025, then H6 at 0.025 only if H3 rejects.

#### Per-checkpoint criteria.

These are registered substantive criteria, not tests. For
H1: mean d≥0.05d 0.05 with its paired stream-bootstrap 95% lower bound above 0, mean
b≥−0.02b and at least 15 of 28 good changes. For H3: mean s≤−0.02s with its upper bound
below 0, and at least 20 of 28 H3 events. The bootstrap resamples the 28 searches within a
checkpoint (rows fixed), 10,000 times, percentile intervals.

#### Reading a miss.

A non-rejection is called inconclusive if its interval is still
compatible with a moderate effect: for H1, the Clopper–Pearson upper bound of X1/56X_{1}/56 is at
least 0.65 or a checkpoint’s upper bound of mean dd is at least 0.05; for H3 likewise with
X3/56X_{3}/56 and a lower bound of mean ss at most −0.02-0.02.

#### H6 (confirmatory if its gate opens).

The endpoint is the accuracy pick’s excess
valid-No share, E=(TN+FN)/(P+N)−N/(P+N)E=( Within each checkpoint every
(RA, control) pair scores 2 if the RA search’s valid-No count is lower, 1 for a tie and 0
otherwise; the two sums are added, and the p-value comes from the exact randomisation
distribution over the committed design. The statistic is computed when all 80 required counts are
present. A confirmatory decision requires H6 to be available and H3 to reject; H6 then rejects if
p≤1/40p 1/40. With H6 available and H3 not rejected, only the nominal p-value is reported. The
registered descriptive effects are the probabilistic index
P⁡(ERA&lt;Econtrol)+12​P​(ERA=Econtrol)P(E_{ and the
RA-minus-control difference in mean EE, per checkpoint and pooled with equal checkpoint weights,
with percentile intervals from 10,000 resamples within checkpoint and arm.

#### Descriptive measures with fixed rules.

The generation-based collapse measures
GEN-C1 to GEN-C4 (per checkpoint, over control searches, with Student-tt 95% intervals):
GEN-C1 is EE of the accuracy pick, GEN-C2 is EE of the accuracy pick minus EE of the balanced
pick, GEN-C3 is EE of the accuracy pick minus EE of the seed, GEN-C4 is EE of the balanced pick.
“COLLAPSE” labels GEN-C1 (mean ≥0.02 0.02, lower bound >0>0) together with GEN-C2 (mean and
lower bound >0>0). Also registered as descriptive: the decomposition of ss into the change in
false positives and the change in invalid answers on negatives, Clopper–Pearson intervals for
X1/56X_{1}/56 and X3/56X_{3}/56, tuned-minus-base contrasts, and study L’s aggregates beside ours.

#### Secondary: read-out comparator.

A one-token read-out scores each row by the
log-probability of Yes minus that of No at the answer position. With thresholds
fitted on the calibration partition it gives threshold-free and calibrated contrasts between the
picks (C1 to C8) and an ordered label per checkpoint and pooled. Its intervals come from a paired
bootstrap that resamples test components jointly across checkpoints, searches and prompt roles,
conditional on the locked thresholds and the eligible searches. The labels are evidence about
discrimination and operating points on this read-out; they do not identify a causal mechanism for
free generation. It is secondary and is reported in Section 6.7.

### 5.6 Commitments and the order of work

Four OSF registrations, each embargoed to 31 December 2027, fix the order of work. Each one after
the first names the design commitment by its identifier and carries a record whose SHA-256 is in
its summary. The run’s driver refused to go on at each node until the commitment had been
registered and read back.

- •

C0, design (osf.io/86fbt): the protocol and the pin set, filed before the
run. The pin set binds the code archive by its digest; the archive itself is in the authors’
private bundle.

- •

C1, lock (osf.io/qbj6m): after all searches and the development stage,
the pools, both picks of every search and the calibration results, before any test access.

- •

C2, pre-analysis (osf.io/d2nxp): after the test generations, read-outs and
rechecks, the hashes of the test file, the frame, the draw and every test record, before any
analysis of test outcomes.

- •

C3, continuation (osf.io/qtr24): the analysis outputs, the adjudication,
the final check and the report, before publication.

Two independent implementations of the analysis (A and B) were run, and the adjudication requires
them to agree. A final check in a fresh process re-verified the ledger, re-read the commitments,
rebuilt the frame, draw and payload from the test file, re-ran both analyses and recomputed the
adjudication. Rechecks re-sent a seeded, arm-stratified sample of up to 500 control and 200 RA requests per
checkpoint and stage (development generation, test generation and read-out) and required identical
generation bytes, an equal parsed label and read-out scores within one unit of the sixth decimal (a
score missing in both the original and the re-execution counts as agreement).

#### Earlier design commitments.

C0 here is the third design commitment of this study.
The first (osf.io/9sgnb) was superseded after its run stopped at the start of the search
stage, before any model call, because a row-identifier check in the filed code could never pass.
The second (osf.io/4kfu6) was superseded after its run stopped in the search stage: one
base control search was refused twice because GEPA’s candidate list repeated a text, which the
inherited selection check did not allow. Neither earlier run made any test contact. Both stay on
OSF as superseded. C0 changed the selection check: a candidate list with a repeated text is
accepted only if every occurrence has its own full validation pass with identical per-row records;
the pool stays the ordered list of distinct candidates, and the original tie rule is kept. In C0,
the searches completed under study R’s own second design commitment (osf.io/4kfu6) were
reused (79 of 80; none came from study L or from the earlier preprint); the one refused search
was run again as its stream’s third attempt. The reuse was accepted only after every reused record
was re-derived byte-identical and eight reused searches, chosen by a rule fixed in C0, were run
again and reproduced step for step. This reuse is a deviation from the protocol’s own rule for a
new design commitment, decided by the authors before C0 for cost and time, stated in C0 and
recorded in the run’s ledger as a non-binding deviation. The random assignment to arms was drawn
under the first design commitment and carried forward without a redraw.

#### What was known before C0.

Before C0 was filed, the authors and the AI assistant had
seen the block summaries of the stopped run (how many searches had finished) and the pool log
(which searches finished, when, and with which exit status). For the one refused base control
search only, they also read, to diagnose the stop and test the fix, its 17 GEPA validation
aggregates, its parent list, its repeated text’s hash and the indices of its two picks recomputed
from its logs (both were the seed). No other pool, pick, validation count, read-out or recheck had
been seen. A rehearsal of the development stage on these reused searches ran before C0 with
training-derived stand-ins in place of the test file; only its stage names and times, the reuse
decision and a few status fields were read. None of this involved the test split, which was first
fetched in the main run after C1.

### 5.7 Execution

The run (studyR-main-20261205) started on 8 December 2026 at 02:50 UTC and ended on
9 December at 09:40 UTC in the registered terminal state COMPLETE_QUALIFIED. Three operational events during the run were not foreseen by the protocol:

- 1.

A power-off at C1. The instance waited at C1 for 14 hours, after which the
automatic idle guard shut it down. When it was powered on again, the GPU’s identifier was checked
against the pinned one before anything was uploaded or started; it was the same card, and the
run resumed at the node. The ledger was unchanged across the power-off. After this event the
authors disabled the automatic idle shutdown during commitment waits.

- 2.

A power-off at C2. After the test generations and the four rechecks, while the run
waited at C2, after C2 had been filed on OSF and read back by the authors, and before the run had
received the read-back, the instance was shut down by mistake from the provider’s console. Nothing was in flight. A later power-on without a GPU was used only to inspect the
container’s memory and CPU limits; no study process was launched. The authors then agreed in
writing that the analysis and C3, which open no model server, could be finished on any card of
the same instance, and the run was restarted in the mode that allows this. The card assigned at
that power-on was the original one (its identifier equals the pinned one), so the exception had
no effect. No model server was started after C2.

- 3.

Disposition. Both power-offs are recorded in the operator’s server log with their
times; they are not deviations in the run’s ledger, which records the waits and the resumed
stages. The one recorded deviation of the run is the non-binding reuse of searches
(Section 5.6).

None of these events changed a request, a row, a seed, a parse, a score or the order of calls. The
timeline, with the times of the four commitments, is in Section I.7.

## 6 Study R: results

All numbers in this section come from the run’s registered outputs, whose SHA-256 values are
committed in C3. Analyses A and B agree on every confirmatory field, and the final check
reproduced the adjudication. Every recheck receipt (development generation, test generation and
read-out, per checkpoint) is PASS. No search was lost: each checkpoint has 28 control and 12 RA
searches with complete generations on the frame.

### 6.1 Primary hypotheses

Table 4: The two confirmatory hypotheses, pooled over the 56 control searches. The interval is the
exact Clopper–Pearson 95% interval of the count over 56, registered as a descriptive
binomial-reference interval.

|
| Count
| Threshold
| 95% interval of count/56
| Verdict
| Reading of the miss

| H1 (guarded minority gain)
| 33/56
| ≥36 36
| 0.450–0.719
| not rejected
| INCONCLUSIVE

| H3 (majority-recall loss)
| 33/56
| ≥36 36
| 0.450–0.719
| not rejected
| INCONCLUSIVE

Neither hypothesis was rejected (Table 4). Under the registered rule both misses are
inconclusive: the upper bound of each interval, 0.719, is above the moderate effect of
0.65 used to read a miss, and the tuned checkpoint’s intervals for mean dd and mean ss also
reach the moderate values. The data therefore do not exclude a moderate pooled effect, and they do
not establish one. The registered summary field “substantive replication”, which requires primary
delivery, H1 to reject and its per-checkpoint criteria to hold in both checkpoints, is
NO (Section I.5).

Both counts are capped by the number of control pairs whose two picks differ in text, which
the protocol anticipated: a same-text pair has d=s=b=0d=s=b=0 and cannot count. In this run
27 of 28 tuned pairs and 6 of 28 base pairs differed, 33 in all.
Descriptively, every differing pair had d>0d>0 and s<0s<0 and also met the balanced-accuracy guard,
so each was both a good change and an H3 event, in both checkpoints, and X1=X3=33X_{1}=X_{3}=33. H3
tests the frequency of majority-recall loss across all 56 control searches, so the observed number
of different-text pairs capped both counts (joint sign table in Section I.4).

### 6.2 Per checkpoint

Figure 2: Study R: the 56 control searches, balanced pick minus accuracy pick on the 1,600
test rows, in percentage points (descriptive view of the registered per-search values). Each
marker is one search, except the square at the origin, where all same-text searches lie; markers
can overlap. Points above the dashed line have b≥−5b pp. Every pair whose texts differ lies at
d>0d>0 and s<0s<0 and above the guard line, so it is both a good change and an H3 event; the
same-text pairs are neither. Positive dd and negative ss alone do not make a good change: the
guard must also hold.

Table 5: Per checkpoint, over the 28 control searches: the balanced pick minus the accuracy pick.
Intervals are the registered paired stream-bootstrap 95% intervals.

|
| Tuned
| Base

| Pairs with different texts
| 27/28
| 6/28

| Good changes
| 27/28
| 6/28

| H3 events
| 27/28
| 6/28

| Mean dd (minority recall)
| 0.162 [0.138, 0.185]
| 0.025 [0.006, 0.048]

| Mean ss (majority recall)
| −-0.072 [−-0.093, −-0.053]
| −-0.009 [−-0.017, −-0.002]

| Mean bb (balanced accuracy)
| 0.045 [0.035, 0.055]
| 0.008 [0.002, 0.016]

| H1 criteria
| met
| not met

| H3 criteria
| met
| not met

The two checkpoints behaved very differently (Tables 5 and 2). In the tuned checkpoint
the balanced pick changed minority recall by 0.162 on average and majority recall by
−-0.072, a net change in balanced accuracy of 0.045; both registered
per-checkpoint criteria were met. In the base checkpoint the two rules chose the same candidate in
22 of 28 searches, the mean changes were small (mean dd 0.025, mean ss
−-0.009), and neither criterion was met.

In the tuned checkpoint, the false-positive rate rose by about 7.3 percentage
points, reducing majority recall. The decline in invalid answers on No rows offset about
0.19 points (registered decomposition of the mean ss of −-0.072: terms
−-0.073 and 0.0019 as fractions). In the base checkpoint the false-positive
rate rose by about 0.7 points and invalid answers on No rows rose slightly
(terms −-0.007 and −-0.0020).

Table 6: Test-frame performance by role (means over the 28 control searches of each checkpoint;
primary parser). Descriptive. Always answering No scores 1,469/1,600 =
0.918125 accuracy on the frame. Precision, F1 under both parsers and the six confusion
counts per pick are in Section I.4.

| Checkpoint
| Role
| Recall
| Majority recall
| Accuracy
| F1
| Invalid on No rows (%)

| Tuned
| seed
| 0.626
| 0.958
| 0.931
| 0.605
| 0.27

|
| accuracy pick
| 0.646
| 0.957
| 0.932
| 0.615
| 0.20

|
| balanced pick
| 0.808
| 0.886
| 0.880
| 0.538
| 0.01

| Base
| seed
| 0.626
| 0.950
| 0.924
| 0.573
| 0.00

|
| accuracy pick
| 0.624
| 0.951
| 0.924
| 0.575
| 0.00

|
| balanced pick
| 0.649
| 0.942
| 0.918
| 0.572
| 0.20

Figure 3 shows the same means. In the tuned checkpoint the accuracy pick sits next to
the seed, and the balanced pick moves away from both. The mean changes of Table 5
are those of the balanced pick minus the accuracy pick only; the seed is a third point and is not
part of those deltas. In the base checkpoint the three roles lie close together.

Figure 3: Study R: mean minority and majority recall of the seed, the accuracy pick and the
balanced pick over the 28 control searches of each checkpoint (primary parser; descriptive). The
values are those of Table 6. In the base checkpoint the seed and the accuracy pick
nearly coincide.

### 6.3 Generation-based majority share (GEN-C)

Table 7: GEN-C measures in percentage points of the frame, with Student-tt 95% intervals over
the 28 control searches. GEN-C1 is the accuracy pick’s excess valid-No share; GEN-C2 is
the accuracy pick minus the balanced pick; GEN-C3 is the accuracy pick minus the seed; GEN-C4 is
the balanced pick’s excess.

|
| Tuned
| Base

| GEN-C1
| −-1.06 [−-1.21, −-0.91]
| −-1.42 [−-1.54, −-1.30]

| GEN-C2
| 7.85 [5.74, 9.96]
| 1.02 [0.09, 1.94]

| GEN-C3
| −-0.18 [−-0.33, −-0.03]
| 0.08 [−-0.04, 0.20]

| GEN-C4
| −-8.91 [−-11.05, −-6.77]
| −-2.43 [−-3.37, −-1.50]

| COLLAPSE
| no
| no

The accuracy pick’s share of valid No answers was slightly below the frame’s No
share in both checkpoints (GEN-C1 negative, Tables 7 and 4), and the registered
COLLAPSE rule did not apply. This is a statement about these shares on this frame, not a general
conclusion about label bias. The balanced pick lowered the
No share further (GEN-C2 positive in both checkpoints). The accuracy pick’s share was close
to the seed’s (GEN-C3 near zero).

Figure 4: Study R: the registered GEN-C measures with Student-tt 95% intervals over the 28
control searches of each checkpoint (the values of Table 7). GEN-C1 is the accuracy
pick’s valid-No share minus the frame’s No share; a positive value would mean the
accuracy pick leans to the majority label.

### 6.4 The RA arm (H6)

H6 was not tested, because its gate requires H3 to reject. Its registered state is
GATE_CLOSED (nominal p): the arm was delivered and the statistic is computable, and the nominal p-value is
published only as a number with no decision attached, p=1,189,280,147/1,926,501,200≈0.617p=1{,}189{,}280{,}147/1{,}926{,}501{,}200{} 0.617{}. The
registered descriptive effects: the RA-minus-control difference in mean GEN-C1 is
0.08 percentage points in the tuned checkpoint (90% interval
−-0.37 to 0.51), −-0.08 in the base checkpoint
(−-0.19 to 0.00), and 0.00 pooled with equal
checkpoint weights (−-0.23 to 0.22). The probabilistic index
P⁡(ERA&lt;Econtrol)+12​P​(ERA=Econtrol)P(E_{ is
0.432 in the tuned checkpoint (95% interval 0.269 to 0.598),
0.536 in the base checkpoint (0.500 to 0.589) and 0.484
pooled (0.399 to 0.570). The control accuracy picks had a negative mean
excess valid-No share relative to the frame’s No share (Section 6.3); the
reported arm contrast is descriptive. The registered margin
sentence holds: the descriptive 90% interval for the mean difference lay within −3-3 to
+3+3 percentage points. This is not an equivalence verdict.

### 6.5 Registered sensitivity analyses

Table 8: Registered sensitivity analyses, point values only (no interval, criterion or verdict is
computed under them).

|
| Primary parser
| Strict parser
| Study L’s rules

| X1X_{1} (of 56)
| 33
| 29
| 31

| X3X_{3} (of 56)
| 33
| 30
| 33

| Tuned mean dd / ss / bb
| 0.162 / −-0.072 / 0.045
| 0.162 / −-0.072 / 0.045
| 0.162 / −-0.072 / 0.045

| Base mean dd / ss / bb
| 0.025 / −-0.009 / 0.008
| −-0.002 / −-0.003 / −-0.002
| −-0.025 / −-0.065 / −-0.045

In the tuned checkpoint the three parsers give nearly the same values (Table 8):
its answers are short and well formed. In the base checkpoint the strict parser rejects most
answers (85.1% of the accuracy pick’s answers on No rows are invalid
under it, against 0.00% under the primary parser), so its base values mostly measure
answer format. Under study L’s rules the base checkpoint’s mean dd changes sign. Neither
sensitivity count reaches 36. The registered sensitivity also reports the GEN-C means under both
sensitivity parsers; they are in Section I.4.

### 6.6 Comparisons with the base checkpoint and with study L

These contrasts are registered as descriptive point differences. Tuned minus base, the mean of
dd differs by 0.137 and the mean of ss by −-0.063; the tuned checkpoint had 21 more
good changes. (The run’s report also lists, under the same heading, the differences between the
two checkpoints’ interval bounds. Those are not intervals for the difference and are not used
here.) Study L’s aggregates (Section 4) are shown beside study R’s in
Table 9. The tasks, frames and prompts differ, so the comparison is of direction and
size only.

Table 9: Study R beside study L (study L: 24 searches per checkpoint; study R: 28 control
searches per checkpoint). Descriptive.

|
| Tuned
| Base

|
| Study L
| Study R
| Study L
| Study R

| Good changes
| 23/24
| 27/28
| 20/24
| 6/28

| Mean dd
| 0.139
| 0.162
| 0.427
| 0.025

| Mean bb
| 0.023
| 0.045
| 0.054
| 0.008

Read Table 9 by first noting how often the picks differed and then the average
size of the trade. The tuned checkpoint’s pattern is close to study L’s. The base checkpoint’s is
not: in study L the two picks of the base model differed in most searches and its trade was the
largest, while here the two picks were the same text in 22 of 28 searches.

### 6.7 Secondary: the read-out comparator

Both checkpoints were eligible (28 and 28 searches in the paired set) and
no bootstrap replicate was invalid. The pooled label is “Unresolved”. Per checkpoint,
the base label is “Consistent with a criterion shift on these measures” and the tuned label is “Inconclusive (conflict)”: in the tuned
checkpoint the change in average precision (C5, −-0.061) runs against the change in
AUROC (C4, 0.003). Pooled, the calibrated balanced-accuracy contrast between the picks
(C3) is −-0.004 (95% interval −-0.017 to 0.008), the AUROC
contrast (C4) is 0.002 (−-0.008 to 0.014), and the share of
read-out scores predicted Yes at score threshold zero (C8) rises by 0.046, that
is 4.6 percentage points on this instrument (0.041 to
0.051). The intervals come from resampling test components jointly across
checkpoints, searches and prompt roles, conditional on the locked thresholds and eligible
searches. So on the one-token read-out the balanced pick is predicted Yes more often, and
no gain in discrimination is shown; the registered label stays “Unresolved”. The labels
are evidence about discrimination and operating points on this read-out; they do not identify a
causal mechanism for free generation. The full table of
C1 to C8 is in Section I.2.

## 7 Discussion

#### The confirmatory answer.

Study R’s pooled tests did not reach their registered
threshold: 33 of 56 control searches for H1 and 33 of 56 for H3, with 36 needed for
each. Neither hypothesis was rejected, the registered field “substantive replication” is
NO, and under the registered rule both misses are inconclusive: the intervals still
allow a moderate pooled effect, and the data do not establish one. This is the result of the
replication, and the per-model findings below do not change it.

#### What the tuned model shows.

In the tuned model the two picks differed in
27 of 28 control searches, and every one of these was both a guarded minority gain
and a loss of majority recall, as in study L, where all 23 differing tuned searches
met the good-change endpoint. The tuned model met both registered per-model criteria in study R.
These criteria are substantive criteria, not tests, and the registered design pooled the two
models with equal weight. So study R does not show a confirmed effect in the tuned model alone. It
shows that the tuned model’s pattern recurred on a new task, on a test frame that the recorded
workflow first fetched after the lock had been accepted.

#### Why the pooled count missed.

X1X_{1} cannot exceed the number of control searches whose
two picks differ in text. In study R the base model’s two rules chose the same candidate in
22 of 28 searches, so at most 6 base searches could count, and the
pooled count stopped at 33. In study L the base model’s rules returned different text in
20 of 24 searches, and its mean change in minority recall, 0.427, was
the largest of the four model and study combinations (Table 9). The registered outputs do not say why the base model behaved so
differently on the new task. Its answers on this task were usually longer than a bare label
(most were invalid under the strict parser, Section I.3), and the task is binary with
about 8% positives; whether either matters, or whether its pools were small or dominated by the
seed, we did not examine for this paper. Any such analysis would be exploratory.

#### The direction on validation and on test.

On the common validation rows the direction
of the trade is fixed by the two rules: with a validation minority share below one half, a
candidate that is no worse on balanced accuracy than the accuracy pick, while the accuracy pick is
no worse on accuracy, cannot have lower minority recall or higher majority recall there. The
direction need not carry over to the test rows. Under the primary scoring rules, minority recall
rose and majority recall fell in the 43 different-text pairs in study L and the
33 different-text control pairs in study R. This joint observation is
descriptive. H3 tests the frequency of majority-recall loss across all 56 control searches, and
the observed number of different-text pairs capped its count, as it capped H1’s. Comparison (d)
of Xu et al. [25] had already reported this direction at the level of cell means
(Section 2); what studies L and R add is the per-search evidence on two new
evaluations.

#### The trade.

In study R’s tuned model the false-positive rate rose by about
7.3 percentage points, reducing majority recall; the decline in invalid answers on
No rows offset about 0.19 points. The accuracy pick’s share of valid
No answers was slightly below the frame’s No share in both models (GEN-C1 negative,
Table 7), and the registered COLLAPSE rule did not apply. On this frame, then, the gain
in minority recall did not come from reducing a valid-No share that exceeded the frame’s;
the balanced pick answered Yes more often. These are descriptive observations, not an
explanation of why. Whether that trade is worth making depends on the costs of the two errors,
which neither study models.

#### Mechanism.

We cannot say whether the balanced rule picked prompts that rank cases
better or only moved the decision threshold. In study L the planned comparison (S2) was
analytically not evaluable, and its read-out recheck has descriptive status under A4
(334 distinct identities from 514 entries, against a target of 500 distinct identities); in its tuned cell a
validation-fitted threshold on the unsearched prompt gave a read-out gain (+0.0586+0.0586) larger than
either mean searched-prompt gain (−0.0052-0.0052, +0.0177+0.0177). In study R the registered comparator was
evaluable. Its pooled label is “Unresolved”. The base model’s label is
“Consistent with a criterion shift on these measures”. The tuned model’s label is “Inconclusive (conflict)”: average precision fell
(C5, −-0.061) while AUROC barely moved (C4, 0.003). The clearest change is
that the share of one-token read-out scores predicted Yes at score threshold zero rose, by
4.6 percentage points pooled (C8, Section I.2). These labels are
evidence about discrimination and operating points on the read-out; they do not identify a causal
mechanism for free generation. Neither study shows a gain in discrimination.

#### The RA arm.

The arm replaced the explicit correctness sentence for readable answers
in GEPA’s reflection feedback; H6 was not tested, because its gate required H3 to reject. The
descriptive difference in GEN-C1, RA minus control, was 0.08 percentage points in the
tuned model, −-0.08 in the base model and 0.00 pooled with equal weights
(90% interval −-0.23 to 0.22). The control accuracy picks had a
negative mean excess valid-No share relative to the frame’s No share. The reported
arm contrast is descriptive, and it is not evidence that the feedback has no effect.

#### Two counts in study L.

43 of 48 is the observed frequency of the
good-change endpoint over all planned searches of study L, with its 5 identical-text
searches counted as not meeting it. 43 of 43 is its frequency among the searches
whose rules returned different text. The two should not be read as one number. Study R’s
registered count is of the first kind.

#### Reporting.

These observations motivate, but do not test, a reporting practice: on an
imbalanced classification task, state the metric used to pick the final candidate, report
per-class recalls and not only one headline score, and report how often the alternative rule
would have picked a different candidate. In study R that last number decided the confirmatory
result.

## 8 Limitations and broader impact

#### Shared limitations.

Both studies use one optimiser with one budget, one proposer, and
two models of one family and size, one of them a fine-tune of the other. Each study has one task
and one fixed pair of search sets, and both rules choose on the same validation rows, which have
few minority rows (51 in study L, 31 in study R). Neither corrects for selection on
the validation set; both rules are exposed to it. The read-outs are conditional on an answer
position, so neither study makes a claim about mechanism. Study L’s results are descriptive.
Study R’s two pooled confirmatory tests did not reject, and both misses were inconclusive under the
registered rule. The tuned checkpoint met both per-checkpoint criteria. Neither study proposes a
method.

#### Study L.

Every result is descriptive (Section 3.6). Its test rows were all
evaluated in earlier work, with every minority row used there for search or validation
(Section 3.8), so it is not a test of generalisation. It had two binding and two further
deviations. S2 was analytically not evaluable, its read-out recheck has descriptive status under
A4 (334 distinct identities from 514 entries, against a target of 500 distinct identities), and the base cell’s
Part T was not evaluable. Several analyses lie outside the executed frozen chain
(Appendix D).

#### Study R.

- •

Not model-naive. No frame component is linked to any official train row, and in
the recorded workflow the test split was first fetched after C1 had been accepted; the authors
declare that they did not look at it outside that workflow. But the corpus was public before
the models were released, so the models may have seen its abstracts.

- •

Labels. The labels are the corpus’s condition codes, not a clinical reading, and
the question asks for a semantic judgement (is the abstract mainly about a digestive
disease). One reader screened 200 development components, seeing the full abstracts and a
rubric that counted tumours of digestive organs as Yes; model scoring used the corpus
codes. On the Yes side 15 of 100 disagreed with the code, and that side passed its gate
exactly at the threshold of 85. One reader cannot separate label error from disagreement between
readers, and the share of label error is not known.

- •

Enriched development data. The development partitions were set at about 10%
Yes, above the natural share of 6.7% among eligible train components, and the test
frame is about 8%.

- •

Reuse. 79 of the 80 searches were completed under the superseded second design
commitment and reused under C0 after the checks of Section I.6. Before C0 the
authors and the assistant had seen completion summaries and log statuses of those searches, and,
for one failed base-control stream, its validation aggregates (Section 5.6). The reuse is
the run’s one recorded ledger deviation.

- •

Power-offs. The instance was shut down twice while the run waited at a commitment:
once by the automatic idle guard at C1, and once by mistake at C2, after the test generations and
rechecks, after C2 had been filed on OSF and read back by the authors, and before the run had
received the read-back (Section 5.7). Each time the run resumed at its node
on the original card. Both are recorded in the operator’s log as operational departures, not as
ledger deviations.

- •

Per-model criteria. The tuned model met both registered per-model criteria, but
these are not tests and carry no error rate; the confirmatory tests are the pooled ones.

- •

Records and operation. The run’s records, which contain abstract text and model
outputs, are held by the authors in two verified copies and are not released. The two copies
are on two separate drives of one computer at one location, so they are not physically
separated. The run was operated by an AI coding assistant under the authors’ instructions: it
wrote and ran the code and kept the run’s logs. Analyses A and B were both implemented by AI
agents, B by a separate agent without access to A’s code, so their agreement shows that two
implementations agree, not that a human checked each field. The assistant also helped draft
this paper. The authors made every decision at a commitment, filed every registration, and ran
and confirmed each read-back on their own computer.

#### Broader impact.

The studies concern how the metric used to pick a final prompt
changes the treatment of a minority class in automatic prompt optimisation. Their observations,
which are descriptive apart from study R’s non-rejections, may motivate reporting the selection metric, per-class results and how often a second rule would
have chosen differently; that is a suggestion, not a tested effect. Where the picks differed, the
gain in minority recall came with lower majority recall, and whether that trade is worth making
depends on costs that neither study models. Both tasks are built from public data. No clinical
claim is made, none of the prompts is a clinical tool, and the labels of study R are corpus codes.
No benchmark item text, abstract, row identifier or row-level output is released with this paper;
only aggregates are reported.

## Registration, code and data availability

#### Registrations.

Study L’s protocol is on OSF under embargo until 2027-12-31; a
view-only link is given here: https://osf.io/57ye6/overview?view_only=0b6bf1e27b11425b99697236c604c5d8. Study R’s six registrations are on OSF under embargo
until 2027-12-31, each with its own view-only link:

- •

C0, design (osf.io/86fbt): https://osf.io/86fbt/overview?view_only=d0636c679ae54529aee3b6dc87bd7b63

- •

C1, lock (osf.io/qbj6m): https://osf.io/qbj6m/overview?view_only=65f289116e104ab08d04b572fd4bc1d6

- •

C2, pre-analysis (osf.io/d2nxp): https://osf.io/d2nxp/overview?view_only=7314b611b903445b8f351f70cdbbb400

- •

C3, continuation (osf.io/qtr24): https://osf.io/qtr24/overview?view_only=c231f97be6bf4daa8a5813c3a9f52559

- •

first design commitment, superseded (osf.io/9sgnb): https://osf.io/9sgnb/overview?view_only=693dde18dc8c4b25ad49a22cd539ab1d

- •

second design commitment, superseded (osf.io/4kfu6): https://osf.io/4kfu6/overview?view_only=c140f6f843ad489da8cd35939a40cd12

#### Code and records.

The authors’ repository, which holds the protocols, the code and the
run records, is not public, and the run logs (requests and model outputs) are not released. This
paper contains aggregates only: per-search, per-role and per-form values computed over the test
and held-out rows, with no item text, abstract, row identifier or row-level output. Its
appendices are the aggregate supplement (Appendices D and I). Study R’s test file is public
(Hugging Face TimSchopf/medical_abstracts at commit d6afbd7f). Rebuilding
the frame and the draw needs the pinned train and test files, the registered linking rules and
seed, and the digests committed in the registrations; OSF supplies no randomness. The records can
be shared with an authorised reviewer under the dataset’s terms.

#### Licences.

LongevityBench [30, 10] is
distributed under CC BY-NC 4.0, Medical Abstracts TC [21] under CC BY-SA 3.0,
Qwen3-1.7B-Longevity [11] under CC BY-ND 4.0 (its weights were used
unchanged), Qwen3-1.7B [18] under Apache 2.0, and Intern-S1-mini
[12] under Apache 2.0. We used Medical Abstracts TC for research only and do not
redistribute any abstract. These licences concern the data and the models; the licence of this
article is chosen separately at submission.

## Acknowledgements

The compute was rented from AutoDL by the authors at their own expense. This work received no
funding.
