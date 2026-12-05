# 原文存档｜The Resolution Blind Spot: How Proxy Metrics and LLM-as-a-Judge Mask Forgetting and Reject Patterns

> 来源：arXiv:2611.37140v1（cs.CL）　｜　日期：2026-11-27
> 原文链接：https://arxiv.org/abs/2611.37140
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Practitioners adapting 7B-scale open-weight language models on consumer hardware (8 GB VRAM) routinely iterate through synthetic data generation, 4-bit QLoRA fine-tuning, and pairwise LLM-as-a-Judge evaluation. Through a forensic audit of an end-to-end 10-checkpoint domain-adaptation pipeline for Chinese computer science education (Qwen2.5-7B-Instruct) and an accompanying retrieval upgrade (bge-small to bge-large), we uncover a compound Resolution Blind Spot that causes both false optimism and false rejection: (1) Standard open-ended proxies (validation loss, character F1, and single-pass judge scores) reward textbook style mimicry while masking statistically significant catastrophic forgetting on 1,359 uncontaminated, zero-noise objective CS/AI questions from C-Eval and CMMLU: all six chained incremental
r
=
r{=}8
, effective-batch-1 adapters lose
−
to
−
percentage points (pp) relative to the base model (
→
70.86\%\to 67.11\%
68.43\%
, exact McNemar
p
≤
p\leq 0.039
, with up to
−
pp loss on Computer Networks) and suffer up to
−
pp format-compliance drift. (2) When structural fixes—fresh-start retraining, doubled LoRA rank (
r
=
r{=}16
), larger effective batch size (
), and a grounded LLM-verified data gate (2,794 verified pairs)—completely eliminate this forgetting (
70.79\%
vs. base
70.86\%
p
=
p{=}1.000
;
+
+2.87
pp over the deployed model,
p
=
p{=}0.0084
) and cut representational prediction flips by
57\%
→
230\to 99
), a 144-item position-swapped LLM judge returns an exact
:
61{:}61
p
=
p{=}1.000
) tie, leading the engineer to discard the Pareto-superior model. (3) Exact binomial power analysis explains why: as candidates converge, judge position-flip rates climb from
11.8\%
to
21.5\%
, pushing the 80%-power Minimum Detectable Effect (MDE) of a 144-item benchmark to
pp (leaving

<
<18\%
power for realistic
+
+5
pp gains, which instead require
N
≈
N\approx 983
prompts). (4) A parallel retrieval audit reveals a similar trap: naive self-prefix testing falsely ranks bge-large
−
pp below bge-small, while a 934-query natural benchmark shows a statistically null gap (
88.76\%
vs.
87.90\%
, McNemar
p
=
p{=}0.5195
) at
×
14.7\times
×
15.9\times
compute overhead. We release sft-audit, a lightweight CPU-only four-gate auditing toolkit to prevent these failure modes in resource-constrained workflows.
1 Introduction
Low-resource domain adaptation of 7B–8B instruction-tuned models via 4-bit QLoRA [1, 3] has become the default recipe for academic labs, startups, and vertical-domain engineering teams operating on single consumer GPUs. Because domain experts rarely have budget to annotate thousands of gold open-ended responses, a widespread iterative loop has emerged: synthesize domain QA pairs with a frontier LLM, fine-tune a local 7B adapter, evaluate candidates with surface overlap (ROUGE/char-F1) or pairwise LLM-as-a-Judge [12], diagnose failure cases, synthesize targeted patches, and repeat.
In practice, this loop frequently stalls after one or two iterations. When subsequent rounds yield non-significant pairwise Arena results, practitioners face a fundamental ambiguity: did training genuinely hit a model-capacity or synthetic-data ceiling, or did the evaluation instrument lose resolution?
We answer this question through a comprehensive empirical autopsy of a real, multi-round Chinese computer science adaptation project built on Qwen2.5-7B-Instruct [8] on an 8 GB RTX 5060 Laptop GPU. Across 10 preserved checkpoints spanning six chained incremental runs and two fresh-start structural redesigns, plus 7 pairwise position-swapped Arena evaluations and a 934-query RAG embedding migration, we pair the original open-ended logs with a newly executed, strictly uncontaminated 1,359-question objective ground-truth anchor drawn from C-Eval [4] and CMMLU [5].
Our audit exposes four actionable findings:
1	1. Proxy and Retrieval Inversions. Validation loss diverges from generation quality after epoch 1; focused weak-point SFT achieves the highest character F1 (0.5435

) while inflicting the worst objective knowledge loss (−

pp, p
=

p{=}0.0012

); and self-prefix embedding tests invert the ranking of bge-large vs. bge-small by −

pp.

2	2. Asymmetric Dilution and Leakage. Targeted improvements (22
:

22{:}9

, p
=

p{=}0.029

) vanish under full-benchmark averaging (69
:

69{:}71

, p
=

p{=}0.933

), while generating error-correction data from evaluation misses injects 22

22\%

item overlap (12

pairs at Jaccard
≥

\geq 0.50

verbatim matches), inflating apparent win rates by +

+6

pp relative to a strictly decontaminated out-of-domain test set.

3	3. Hidden Forgetting and Rejection of a Pareto-Superior Checkpoint. Chained r
=

r{=}8

, effective-batch-1 adapters silently erode objective CS accuracy (70.86

→

70.86\%\to 67.92\%

for the deployed checkpoint, p
=

p{=}0.010

) and MCQ format probability mass (100.0

→

100.0\%\to 85.1\%

90.8\%

). Retraining from scratch with r
=

r{=}16

, effective batch 8

, and a grounded verification gate (verified) completely eliminates forgetting (70.79

70.79\%

, p
=

p{=}1.000

vs. base; +

+2.87

pp over deployed corr, p
=

p{=}0.0084

) and restores format compliance (99.6

99.6\%

)—yet was rejected as a 61
:

61{:}61

tie by the 144-item pairwise LLM judge.

4	4. Formalizing the Judge Resolution Ceiling. We derive exact binomial Minimum Detectable Effects (MDE) under position-swapped judging with indecisive rate η
=
ρ
+
τ

\eta=\rho+\tau

(position flips plus ties). Because ρ
\rho

rises from 11.8

11.8\%

to 21.5

21.5\%

near model parity, N
=

N{=}144

prompts only resolve
≥

\geq 13.1

pp win-rate gaps at 80

80\%

power, turning fine-grained LLM-judge hill-climbing into a random walk.

2 Experimental Setup and Iterative Trajectory
Hardware and Base Model.
All fine-tuning and inference experiments run on a single workstation with an Intel Core i7-14650HX CPU, 14 GB RAM, and an NVIDIA RTX 5060 Laptop GPU (8 GB VRAM). The base model is Qwen2.5-7B-Instruct loaded in 4-bit NF4 double quantization with bfloat16 compute. Fitting 7B QLoRA training inside 8 GB VRAM required disabling transformers 5.x caching allocator warmup (which pre-reserves
GiB), keeping only LayerNorm weights in fp32 rather than upcasting the 152k-token embedding and LM head (
+
+2.03
GiB), switching from paged_adamw_8bit to Adafactor, and segmented checkpoint restarts to bound slow allocator growth.
Ten-Checkpoint Adaptation Lineage.
Table 1 summarizes the 10 evaluated models spanning the full iterative lifecycle: (i) the unadapted base model; (ii) seven chained incremental
r
=
α
=
r{=}8,\alpha{=}16
runs initialized sequentially from an initial 1-epoch adapter (init) with effective batch size
: 3-epoch textbook/curriculum continuation (continue, 3,436 pairs), focused pure-weakness SFT (weak_focus,
×
71\times 3
steps), 1:1 mixed weakness SFT (weak_1to1), error-driven correction SFT (corr, deployed as production), contrastive concept-pair SFT (concept_v2), and decontaminated out-of-domain supplementation (fresh); (iii) two fresh-start
r
=
α
=
r{=}16,\alpha{=}32
runs trained from the base model after stabilizing gradient accumulation to effective batch size
(reducing gradient norm from
to
): r16 (2,810 mixed pairs) and verified (5,025 pairs, of which 2,794 were generated from 1,500 real course-corpus chunks and passed an LLM factuality verification gate with
64.3\%
acceptance and
97.7\%
5/5 grounding).
Evaluation Suites.
We cross-reference three evaluation layers: (1) Open-ended proxies on holdout QA sets (
N
=
N{=}176
and
N
=
N{=}120
weak probes) using char-F1, ROUGE-L, and 1–5 LLM rubric accuracy; (2) Position-swapped pairwise Arena (deepseek-flash) across 7 comparisons (
N
∈
{
}
N\in\{40,144,176\}
), where each pair
A
B
(A,B)
is judged in both orders and order-inconsistent items are logged as position-sensitive flips (
ρ
\rho
); (3) Objective Zero-Noise Anchor (New): 1,359 4-way Chinese CS/AI multiple-choice questions comprising 5 C-Eval test sets (Computer Architecture 193, Operating Systems 179, Computer Networks 171, Discrete Math 153, Probability & Statistics 166; subtotal 862) and 3 CMMLU test sets (Computer Science 204, Computer Security 171, Machine Learning 122; subtotal 497). A character 4-gram Jaccard audit against all 9,991 unique training instructions confirms strict non-contamination (max Jaccard
; zero items

≥
\geq 0.50
, only
item

≥
\geq 0.35
). Each model is scored in a single forward pass (logits_to_keep=1) over option tokens {A,B,C,D}, yielding exact accuracy, 95% Wilson CIs [10], paired exact McNemar
p
p
-values [7], 4-way negative log-likelihood (NLL), 10-bin Expected Calibration Error (ECE) [2], and raw vocabulary probability mass on {A,B,C,D} (OptMass) to measure format-following drift.
Model
Regime (Rank / Eff. BS)
Acc (%)
C-Eval
CMMLU
NLL
↓
\downarrow
ECE
↓
\downarrow
OptMass
p
p
vs Base
p
p
vs Prod
base
Unadapted Qwen2.5-7B
—
init
Chained (
r
=
r{=}8
, bs

=
=1
, 1ep)
continue
Chained (
r
=
r{=}8
, bs

=
=1
, 3ep)
↓
\downarrow
weak_focus
Chained (
r
=
r{=}8
, bs

=
=1
×
71{\times}3
↓
\downarrow
weak_1to1
Chained (
r
=
r{=}8
, bs

=
=1
, 1:1 mix)
↓
\downarrow
corr (Prod)
Chained (
r
=
r{=}8
, bs

=
=1
, corr mix)
↓
\downarrow
—
concept_v2
Chained (
r
=
r{=}8
, bs

=
=1
, contrast)
↓
\downarrow
fresh
Chained (
r
=
r{=}8
, bs

=
=1
, clean OOD)
↓
\downarrow
r16
Fresh (
r
=
r{=}16
, bs

=
=8
, 2.8k)
verified
Fresh (
r
=
r{=}16
, bs

=
=8
, 5k gated)
↑
\uparrow
Table 1: Objective Zero-Noise CS/AI Benchmark Results (
N
=
N{=}1{,}359
; 862 C-Eval + 497 CMMLU). All six post-init chained
r
=
r{=}8
, bs

=
=1
models suffer statistically significant catastrophic forgetting (
p
≤
p\leq 0.039
) and format-compliance drift (OptMass drops to
85.1\%
90.8\%
). Fresh-start
r
=
r{=}16
, bs

=
=8
with grounded verification gating (verified) completely eliminates forgetting (
70.79\%
vs. base
70.86\%
p
=
p{=}1.0
) and significantly outperforms the judge-selected production model corr (
+
+2.87
pp, exact McNemar
p
=
p{=}0.0084
3 Proxy Metric and Retrieval Illusions
Before introducing the objective ground-truth audit, three internal evaluation inversions already emerged inside the project’s own logs:
1. Validation Loss vs. Generation Inversion.
During 3-epoch continuation (continue), validation loss reached its minimum at epoch 1 (
) and worsened monotonically through epoch 2 (
) and epoch 3 (
), signaling token-level overfitting. Yet generation char-F1 improved monotonically over the same trajectory (
→
→
0.4320\to 0.4425\to 0.4539
, vs.
for base). Selecting checkpoints purely by validation loss would have stopped at epoch 1, whereas selecting purely by char-F1 invites verbosity overfitting, as seen next.
2. Verbosity/Template Overfitting Under Surface Metrics.
On 120 held-out weak-point probes, weak_focus (pure targeted SFT,
×
71{\times}3
steps) achieved the highest char-F1 (
vs.
baseline) and highest probe judge score (
vs.
). However, on the 60-item general holdout set, its char-F1 ticked up (
→
0.4459\to 0.4598
) while its rubric judge accuracy dropped (
→
3.70\to 3.48
) and average response length swelled by
+
+19.2
characters (
→
123.8\to 143.0
). Our objective audit in Section 5 confirms that this exact checkpoint suffered the worst factual degradation of all 10 models (
−
pp,
p
=
p{=}0.0012
3. Retrieval Proxy Reversal and Zero-Gain Compute Overhead.
Migrating a 24,170-chunk PostgreSQL/pgvector knowledge base from bge-small-zh-v1.5 (512-dim) to bge-large-zh-v1.5 (1024-dim) [11] exposed a striking benchmark-design trap (Figure 1). An initial self-retrieval proxy—querying each chunk using its own first 60 characters across 1,915 chunks (
N
=
N{=}300
)—ranked bge-large 9.7 pp worse than bge-small (
79.0\%
vs.
88.7\%
Top-1) because lexical self-overlap favors smaller token-matching representations. Replacing this proxy with 934 LLM-simulated natural student queries against 40 distractors eliminated the inversion, but revealed that the two encoders are statistically indistinguishable: bge-large achieves
88.76\%
Top-1 (95% CI
[
]
[86.57\%,90.63\%]
, MRR
) versus bge-small’s
87.90\%
(95% CI
[
]
[85.65\%,89.84\%]
, MRR
), with exact McNemar
p
=
p{=}0.5195
(63 vs. 55 discordant queries). Confirming this
+
+0.86
pp difference at
80\%
power would require
N
=
N{=}21{,}853
queries, yet bge-large incurs a
×
14.7\times
benchmark runtime cost (
s vs.
s) and
×
15.9\times
single-query CPU latency (
ms vs.
ms) for double the vector storage.
Figure 1: Retrieval Proxy Inversion and Efficiency Cost. (a) Self-prefix querying falsely penalizes bge-large by
−
pp; scaling to 934 natural student queries yields a statistically null gap (McNemar
p
=
p{=}0.5195
). (b) Doubling dimensionality incurs
×
14.7\times
×
15.9\times
compute overhead without significant retrieval gain.
4 Contamination Inflation vs. Global Dilution
Error-driven synthetic augmentation introduces two opposing distortions simultaneously:
Global Average Dilution.
After diagnosing 39 low-scoring questions (
22\%
) in the 176-item validation set and training corr on 231 targeted correction samples mixed with general data, evaluating on all 176 items produced an apparent stalemate (
:
69{:}71
, sign-test
p
=
p{=}0.9327
). Disaggregating the 39 targeted failure items revealed a
:
22{:}9
improvement (
p
=
p{=}0.029
) that had been washed out by the 137 already-passing items.
Quantifying Data-to-Eval Contamination.
Auditing qa_shard_correction.jsonl (234 entries) against qa_eval_holdout_v2.jsonl (176 entries) using our 4-gram Jaccard auditor (sft-audit) exposed the flip side: generating corrections directly from validation failures leaked
items at Jaccard

≥
\geq 0.35
items at

≥
\geq 0.50
, and
verbatim copies (
Jaccard
=
\text{Jaccard}=1.0
, covering DPO loss code, linearizability vs. sequential consistency, and PyTorch variational regression). Constructing a strictly decontaminated 144-item benchmark across six previously unseen CS subfields (4-gram Jaccard

<
<0.35
against all 23,991 corpus items) reduced the decisive win rate of prod over init from
75.0\%
:
24{:}8
p
=
p{=}0.007
) on the contaminated weak probe to
69.0\%
:
87{:}39
p
<
p<0.0001
) on the clean out-of-domain benchmark—cleanly separating
+
+6.0
pp of contamination inflation from genuine open-ended generalization.
5 Objective Ground-Truth Audit: Hidden Forgetting and the Rejected Champion
Running all 10 checkpoints on the 1,359-question uncontaminated C-Eval + CMMLU suite resolves the central ambiguity of the project’s five failed optimization rounds—and reverses its deployment decision (Table 1 and Figure 2).
Figure 2: Ten-Checkpoint Objective Audit. (a) Chained
r
=
r{=}8
, effective-batch-1 fine-tuning causes statistically significant forgetting (
→
70.86\%\to 67.11\%
68.43\%
), whereas fresh-start
r
=
r{=}16
, effective-batch-8 retraining with grounded verification gating (verified) completely recovers base accuracy (
70.79\%
) and beats the deployed model corr by
+
+2.87
pp (
p
=
p{=}0.0084
). (b) Chained runs erode MCQ format compliance (OptMass drops to
85.1\%
), which fresh-start training restores (
99.6\%
99.9\%
), while mild SFT initially softens RLHF overconfidence (ECE
→
24.2\%\to 10.4\%
) before multi-round overfitting rebounds.
5.1 Chained Incremental SFT Causes Statistically Significant Forgetting
While open-ended char-F1 rose from
(base) to
(corr) and pairwise judging awarded prod a
69\%
win rate over init, objective domain accuracy tells the opposite story:
•	• Every chained run beyond 1 epoch loses between −

pp and −

pp relative to base (70.86

70.86\%

), all statistically significant under exact two-sided McNemar tests (p
∈
[

]

p\in[0.0012,0.0391]

•	• The deployed production model corr drops to 67.92

67.92\%

(−

pp, p
=

p{=}0.0100

), and the char-F1 leader weak_focus drops to 67.11

67.11\%

(−

pp, p
=

p{=}0.0012

•	• Format-Following Drift. Total softmax probability mass on valid answer letters {A,B,C,D} drops from 100.0

100.0\%

(base) to 85.1

85.1\%

90.8\%

across chained runs, indicating that repeated batch-1 fine-tuning on 120-character textbook prose steadily overwrites concise instruction-following priors.

5.2 Subject-Level Mechanism and Representational Drift
Figure 3 disaggregates accuracy deltas across all eight subjects. Forgetting is highly non-uniform and hits both auxiliary and core in-domain subjects:
•	• Computer Networks (171 items): collapses by −

pp in corr (76.6

→

76.6\%\to 66.1\%

) and −

pp in weak_focus (64.3

64.3\%

), directly explaining why the open-ended clean audit flagged Networks as a weak subfield.

•	• Computer Security (171 items): drops −

pp to −

pp (90.1

→

90.1\%\to 83.6\%

84.8\%

•	• Machine Learning (122 items): despite being the largest single subject in the training set (644+ QA pairs), chained SFT degrades ML accuracy by −

pp in corr (71.3

→

71.3\%\to 67.2\%

) and −

pp in concept_v2 (65.6

65.6\%

Figure 3: Per-Subject Accuracy Delta vs. Base (Qwen2.5-7B-Instruct). Chained
r
=
r{=}8
, bs

=
=1
adapters suffer severe forgetting in Computer Networks (up to
−
pp), Security (
−
pp), and Machine Learning (
−
pp). Fresh-start
r
=
r{=}16
, bs

=
=8
retraining (r16, verified) sharply reverses these losses and surpasses the base model on Machine Learning (
+
+1.6
to
+
+3.3
pp) and General CS (
+
+1.5
pp).
5.3 Fresh-Start
r
=
r{=}16
, Batch-8 + Verification Gating Eliminates Forgetting—Yet Was Rejected
Switching from chained
r
=
r{=}8
, bs

=
=1
updates to fresh-start
r
=
r{=}16
, effective-batch-8 training triggers a sharp V-shaped recovery (Table 1, bottom two rows):
•	• Zero Catastrophic Forgetting: verified achieves 70.79

70.79\%

overall accuracy (p
=

p{=}1.000

vs. base 70.86

70.86\%

), restores OptMass to 99.6

99.6\%

, and surpasses base on CMMLU (83.50

83.50\%

vs. 82.70

82.70\%

) and Machine Learning (73.0

73.0\%

vs. 71.3

71.3\%

•	• Significant Superiority Over Deployed Production: On the 1,359 paired questions, verified beats the deployed corr model on 124

items vs. 85

losses (+

+2.87

pp, exact McNemar p
=

p{=}0.0084

•	• 57% Reduction in Representational Drift: Counting total discordant predictions against base, corr flips 230
/

230/1{,}359

answers (16.9

16.9\%

drift: 135 base-only vs. 95 corr-only), whereas verified flips only 99
/

99/1{,}359

7.3\%

drift: 50 vs. 49)—less than half the boundary perturbation while achieving the same open-ended textbook style (61
:

61{:}61

vs. corr).

•	• The RLHF Calibration Paradox: base exhibits severe RLHF overconfidence (ECE
=

\text{ECE}{=}0.2424

, NLL
=

\text{NLL}{=}2.0309

). One epoch of SFT (init) halves calibration error (ECE
=

\text{ECE}{=}0.1043

, NLL
=

\text{NLL}{=}0.8600

) by softening peaked logits, but multi-round chained overfitting pushes ECE back up (0.1690

). Crucially, verified retains base accuracy while still slashing NLL by 39

39\%

→

2.0309\to 1.2441

Because verified matches corr on open-ended textbook QA (
:
61{:}61
), strictly dominates corr on objective CS accuracy (
+
+2.87
pp,
p
=
p{=}0.0084
), and restores instruction-following compliance (
99.6\%
vs.
90.8\%
), verified is strictly Pareto-superior. Yet during the original engineering workflow, the pairwise LLM judge reported an exact
:
61{:}61
p
=
p{=}1.0
) tie, leading the team to discard verified and keep the degraded corr adapter in production.
6 The Judge Resolution Ceiling: Statistical Theory and Lookup Table
Why did a carefully designed, position-swapped LLM judge fail to distinguish verified and r16 from corr? Auditing all 7 Arena logs (Table 2 and Figure 4) reveals a structural statistical barrier.
Comparison
N
N
N
eff
N_{\text{eff&#125;&#125;
A:B
ρ
\rho
η
\eta
MDE
Pow(5)
orig vs prod (weak)
8:24
orig vs prod (clean)
39:87
prod vs corr (all)
69:71
prod vs v2 (weak)
15:16
prod vs fresh (clean)
56:55
prod vs ver (clean)
61:61
prod vs r16 (clean)
62:50
Table 2: Empirical Resolution Audit of All 7 Position-Swapped Arena Runs.
ρ
\rho
: position-flip rate;
η
\eta
: total indecisive rate (
ρ
+
tie
\rho+\text{tie}
); MDE: exact 80%-power Minimum Detectable decisive advantage (
α
=
\alpha{=}0.05
); Pow(5): statistical power to detect a true
+
+5
pp gain.
Position-Flip Inflation Near Parity.
When candidate quality differs strongly (orig vs. prod, win-share
69\%
75\%
), judge position-flip rates stay moderate (
ρ
=
\rho=11.8\%
12.5\%
). Once iterative SFT brings candidates close in open-ended style (win-share
50\%
55\%
ρ
\rho
climbs to
14.6\%
21.5\%
(Pearson
r
=
−
r=-0.599
between gap
|
p
^
−
|
|\hat{p}-0.5|
and
ρ
\rho
), and combined indecisive rates
η
=
ρ
+
τ
\eta=\rho+\tau
reach
15.3\%
22.9\%
. This behavior follows directly from any latent-margin judge model with position bias
γ
\gamma
[9]: when the true quality margin
d
i
d_{i}
approaches
, the probability that
d
i
−
γ
+
ϵ
d_{i}-\gamma+\epsilon_{1}
and
d
i
+
γ
+
ϵ
d_{i}+\gamma+\epsilon_{2}
disagree attains its maximum.
Exact Minimum Detectable Effect (MDE).
Under position-swapped judging on
N
N
prompts, dropping ties and order flips leaves
N
eff
=
−
η

N
N_{\text{eff&#125;&#125;=(1-\eta)N
decisive pairs. For a two-sided exact binomial sign test of
H
:
p
=
H_{0}:p{=}0.5
against
H
:
p
=
+
Δ
H_{1}:p{=}0.5+\Delta
at level
α
\alpha
and power
−
β
1-\beta
, the required total prompt budget scales as:

N
∗

Δ
η
≈
−
ρ
−
τ

z
α
/
+
z
β

−
Δ
Δ
N^{*}(\Delta,\eta)\approx\frac{1}{1-\rho-\tau}\left(\frac{0.5\,z_{\alpha/2}+z_{\beta}\sqrt{0.25-\Delta^{2&#125;&#125;}{\Delta}\right)^{2}.

As candidates converge, iterative SFT suffers a double penalty:
Δ
\Delta
shrinks quadratically in the denominator while
ρ
\rho
increases, inflating
N
∗
N^{*}
further. Evaluating exact binomial inversion (Table 3 and Figure 4b) shows that:
•	• At N
=

N{=}144

and η
∈
[

]

\eta\in[15\%,23\%]

, the 80%-power MDE is 13.1

pp (requiring a 63

+

63\%+

vs. 37

37\%

decisive landslide). Power for a realistic +

+5

pp gain is only 15.0

15.0\%

17.7\%

•	• Reliably detecting a +

+5

pp decisive improvement at η
=

\eta{=}20\%

requires N
=

N{=}983

prompts (1,966
1{,}966

swapped judge calls); detecting +

+3

pp requires N
=

N{=}2{,}737

prompts (5,474
5{,}474

judge calls).

Figure 4: The Judge Resolution Ceiling. (a) Empirical Arena runs show position-flip rates climbing from
11.8\%
12.5\%
(large gap) to
14.6\%
21.5\%
near parity. (b) Exact binomial power curves reveal that typical
N
=
N{=}40
LLM-judge benchmarks sit deep inside a statistical blind zone for incremental gains (
+
+2
to
+
+8
pp).
True Gain
Δ
\Delta
η
=
\eta{=}0\%
η
=
\eta{=}10\%
η
=
\eta{=}15\%
η
=
\eta{=}20\%
η
=
\eta{=}30\%
+
+15
pp (
→
50{\to}65\%
+
+10
pp (
→
50{\to}60\%
+
+8
pp (
→
50{\to}58\%
+
+5
pp (
→
50{\to}55\%
+
+3
pp (
→
50{\to}53\%
+
+2
pp (
→
50{\to}52\%
Table 3: Practitioner Sample-Size Lookup Table. Minimum prompts
N
∗
N^{*}
(each requiring
swapped judge calls) needed for
80\%
power (
α
=
\alpha{=}0.05
) under exact binomial sign testing at indecisive rate
η
=
ρ
+
τ
\eta=\rho+\tau
7 The sft-audit Four-Gate Protocol
To make these diagnostics immediately reusable by low-resource teams, we package our methodology into a standalone CPU-only CLI (sft-audit) enforcing four sequential gates before any model or retriever promotion:
1	1. Gate 1 — Contamination Guard (decontaminate): Character 4-gram Jaccard inverted-index scan across all training shards vs. held-out evaluation sets; blocks promotion or flags inflation whenever any item exceeds 0.35

2	2. Gate 2 — Judge Power Check (mde): Computes the exact MDE of a pairwise judge run given N
N

and observed η
\eta

; explicitly distinguishes evidence of absence from underpowered noise.

3	3. Gate 3 — Objective Ground-Truth Anchor (mcnemar): Evaluates candidates on
≥

\geq 1{,}000

zero-noise domain MCQs via single-forward option logits (
∼

\sim 3

min per 7B adapter on an 8 GB GPU), reporting exact McNemar p
p

-values and discordant-pair drift against both base and the incumbent production checkpoint.

4	4. Gate 4 — Format & Cost Hygiene: Tracks OptMass (flagging format drift
<

<95\%

), NLL/ECE calibration, and compute-adjusted significance for retriever upgrades (avoiding 15
×

15\times

latency penalties for McNemar-null gains).

Practical Takeaway for 8 GB QLoRA Practitioners.
Our 10-checkpoint autopsy yields a concrete training rule: avoid chaining multiple sequential batch=1 synthetic SFT patches on top of an already-adapted LoRA. When new verified data is collected, retrain fresh from the base model with gradient accumulation (
eff_bs
≥
\text{eff\_bs}\geq 8
) and higher rank (
r
≥
r\geq 16
), and gate deployment jointly on an objective anchor plus open-ended checks.
8 Related Work
LLM-as-a-Judge Biases.
Prior work established position bias, verbosity preference, and self-enhancement in LLM evaluators [12, 9]. Our contribution connects position-flip inflation near model parity directly to exact binomial statistical power, showing empirically how a
15.3\%
21.5\%
flip floor causes real-world rejection of a statistically superior model.
Catastrophic Forgetting and Calibration in SFT.
Continual fine-tuning of LLMs is known to induce alignment tax and general-capability forgetting [6], while RLHF models exhibit post-alignment miscalibration [2]. We complement large-scale studies by isolating the exact interaction between chained batch=1 QLoRA, synthetic error-correction leakage, format-compliance decay (OptMass), and fresh-start recovery under strict 8 GB consumer hardware constraints.
9 Limitations
Our study examines a single base model family (Qwen2.5-7B-Instruct) and one domain (Chinese computer science education), with pairwise judging performed by a single judge model (deepseek-flash). While multi-judge ensembles can reduce
ρ
\rho
, Equation (1) applies identically to any position-swapped judge once its empirical indecisive rate
η
\eta
is measured. Finally, our objective anchor measures closed-form factual knowledge and format compliance via MCQ logits; it complements—rather than replaces—human evaluation of open-ended pedagogical clarity.
10 Conclusion
Iterative low-resource fine-tuning fails silently at both ends of the evaluation pipeline: naive proxies reward style overfitting while hiding significant knowledge forgetting, and underpowered pairwise LLM judges discard genuine structural fixes once models converge into the judge’s position-flip noise floor. By combining a zero-noise objective anchor (
N
=
N{=}1{,}359
) with exact power auditing, we uncovered a
+
+2.87
pp (
p
=
p{=}0.0084
) Pareto-superior checkpoint that standard LLM judging had misclassified as a
:
61{:}61
tie, and demonstrated that fresh-start, stabilized-batch, verification-gated QLoRA completely eliminates catastrophic forgetting on an 8 GB GPU.
