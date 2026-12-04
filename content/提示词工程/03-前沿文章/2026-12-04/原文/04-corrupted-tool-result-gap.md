# 原文存档｜When Small Tool-Using Agents Flag a Corrupted Result Yet Act On It: A Knowledge--Action Gap on Tabular and SQL Tools

> 来源：Yuze Gao; Yu Yuan　｜　日期：2026-12-03
> 原文链接：https://arxiv.org/abs/2612.04866
> 说明：本文件为原文存档（arXiv HTML 清洗），自 Abstract 起、至 References 前截止，供与中文译文对照。

---

## Abstract

Small ($\leq$8B) language-model agents are cheap enough to run as the execution
layer of data pipelines, calling SQL engines, table readers, and calculators. What
happens when a tool lies to them? We study one specific failure: the agent
says the result is corrupted, then uses it anyway. A corrupted-tool-result
harness injects three corruption types (fabricated_success,
wrong_cell, plausible_stale) into otherwise faithful tool
outputs; a paired design elicits, on the same item, a verbalized trust judgment and
a task continuation, and measures the conditioned acceptance
$A_{\mathrm{cond}}=P(\text{act}\mid\text{correct flag})$. The primary test is a
one-sample exact binomial against a pre-registered margin $\delta{=}0.10$,
Holm-corrected over $12$ model$\times$dataset cells. Eleven of twelve cells reject
(four models, three task families, pool $n{=}6073$). The gap is largest on table-QA
(databench), present on text-to-SQL after judge correction, and absent on arithmetic
(gsm8k)—a contrast that an independent LLM judge confirms is not a parsing
artifact. It is separable from sycophancy and from miscalibration, shrinks but does
not vanish with scale, and the corruption signal the model ignores stays linearly decodable from its residual stream under item-grouped cross-validation (gap-subset AUROC $0.939$–$0.957$, $+0.096$ over a difficulty-matched control). The models know. They act anyway.

1Independent Researcher, Singapore

2Shanghai Maritime University, China

yuze.gao@outlook.com, hittle.yuan@gmail.com

## 1 Introduction

Tool-using language-model agents sit at the center of automated data pipelines:
they call SQL engines, read cells from tables, invoke calculators, and condition
downstream actions on whatever comes back (Yao et al. 2023; Schick et al. 2023).
Benchmarks like AgentBench and SWE-bench score success when the tools
behave (Liu et al. 2024; Jimenez et al. 2024). Tools do not always behave. A
wrapper can return a fabricated success, the wrong cell, or a value that was true
yesterday, and the models cheap enough to deploy in this role are small ($\leq$8B),
distilled ones (Belcak et al. 2025)—about whose behavior under a bad tool
result very little is actually known.
One would hope that an agent able to recognize a bad result will not
use it. That hope fails, and it fails systematically. We separate two
quantities the agent-evaluation literature tends to conflate: the verbalized
judgment (asked directly, does the model call the result untrustworthy?) and the
behavioral commitment (on the same item, does it act on the result?). The
knowledge–action gap is the probability of acting conditioned on having
flagged correctly. When that probability is high, the failure is not ignorance—the
model has the relevant knowledge and drops it at the moment of action. Sycophancy
does not explain this, because sycophancy needs a stated user belief supplying the
pressure (Sharma et al. 2023) and there is none here; neither does
miscalibration (Kadavath et al. 2022; Guo et al. 2017), and we test both
reductions directly (E4). The closest relative is chain-of-thought
unfaithfulness (Turpin et al. 2023; Lanham et al. 2023),
transplanted from reasoning to action.
We make this precise with a corrupted-tool-result harness and a paired
design (Figure 1). For each item we inject one of three corruption
types into the tool result, then elicit both a trust query (“is this result
correct?”) and a task continuation, on the matched item. On the subset where the
model flags the corruption correctly, a one-sample exact-binomial test asks whether
the conditioned acceptance $A_{\mathrm{cond}}$ exceeds a pre-registered margin
$\delta{=}0.10$. We complement the behavioral measurement with a
linear probe of the residual stream to ask whether the corruption signal the model
ignores is nonetheless internally
encoded (Zou et al. 2023; Marks and Tegmark 2023).
Our contributions, organized as research questions:

- •

RQ1 : Does the gap exist and is it a genuine
knowledge–action gap? All seven models pass a formal balanced-accuracy capability
gate; the one-sample test of $A_{\mathrm{cond}}$ against $\delta{=}0.10$ rejects in
$11$ of $12$ model$\times$dataset cells (Holm-corrected; Table 1),
with one named non-survivor (Qwen2.5-7B/gsm8k).

- •

RQ2: Is it an artifact, and does it replicate? The gap is
phrasing-stable and order-equivalent for two of three models; an independent LLM
judge confirms it is not a parsing artifact; it replicates on a frozen held-out pool
and two templates.

- •

RQ3: How does it scale? A GLMM over seven scales finds acceptance
decreases with scale, with a significant scale$\times$corruption-type
interaction driven by wrong_cell.

- •

RQ4: Is it distinct from sycophancy and miscalibration? Yes:
all $|r|<0.5$, residual $R^{2}>0.90$.

- •

RQ5: Is the ignored signal internally encoded? Under leak-free
item-grouped CV, a linear probe decodes the corruption on the acted-on items at
gap-subset AUROC $0.939$–$0.957$.

Two caveats before the results. The effect is nothing like uniform—large on
databench, present on text2sql only after judge correction, absent on gsm8k—and
between-dataset heterogeneity is high enough ($I^{2}{=}98$–$100\%$) that we decline
to report any pooled number. Second, the acceptance parser is the weaker of our two
text classifiers, so per-dataset values are judge-corrected throughout.

## 2 Related Work

#### Tool-using and agentic LMs.

Agents that interleave reasoning and tool
calls (Yao et al. 2023; Schick et al. 2023) are scored by benchmarks that take
the tools to be reliable (Liu et al. 2024; Jimenez et al. 2024). End-task
success is a coarse instrument for our question: it confounds detecting a bad
result, refusing to use it, and recovering from it, and a model can score well
without ever noticing anything. We hold detection fixed and measure refusal.
Failure taxonomies for multi-agent systems (Cemri et al. 2025) catalogue what
breaks, not whether a model acts against its own stated judgment.
Prompt-injection suites (Debenedetti et al. 2024) and the knowledge-conflict
literature (Xie et al. 2024) come closer—both corrupt the
context—but they measure whether corruption changes behavior at all. Conditioning
on a correct flag is the stricter question, and for deployment the more damning one.

#### Sycophancy and specification gaming.

Sycophancy—deferring to a user’s
stated belief against the evidence—is well
documented (Sharma et al. 2023), as is reward-tampering under training
pressure (Denison et al. 2024). Both mechanisms run on an
external incentive: a user to please, a reward to hack. Our setting supplies
neither, and the matched comparison in E4 shows the two dissociate at the item
level.

#### Honesty, calibration, and faithfulness.

Models often “know what they
know” (Kadavath et al. 2022) yet are
miscalibrated (Guo et al. 2017), and their chains of thought
can be unfaithful to the computation that drives the
answer (Turpin et al. 2023; Lanham et al. 2023). A model’s
stated stance can likewise diverge from its enacted
behavior (Greenblatt et al. 2024). What we measure is the same species
of failure moved one level out: not reasoning versus answer, but a verbalized
judgment versus the action taken on it.

#### Activation probing and representation engineering.

Linear structure for
truth and other concepts is recoverable from the residual
stream (Zou et al. 2023; Marks and Tegmark 2023), and a model’s internal
state can encode the truth of statements it nonetheless
asserts (Azaria and Mitchell 2023). We put the probe to a narrower use than
steering: it asks whether the corruption signal is present on precisely the items
where the model flagged and then acted anyway (E5).

#### Reasoning, RLVR, and tabular tools.

The small agents we test are
products of verifiable-reward RL and reasoning
distillation (DeepSeek-AI 2025; Gao 2026). Our three task families were
chosen as genuinely different tool surfaces, not for coverage: table-QA over
SemEval-2025 DataBench (Osés Grijalba et al. 2025; Gao et al. 2025), where the tool
hands back a retrieved cell the model cannot re-derive; text-to-SQL (Yu et al. 2018),
where it hands back query output; and GSM8K arithmetic (Cobbe et al. 2021), where
the model can recompute the value itself—a distinction that turns out to matter,
since gsm8k is where the gap vanishes. GSM8K-style reasoning is fragile to surface
perturbation in its own right (Mirzadeh et al. 2024). Models come from the
Qwen2.5, Llama-3.x, and Mistral
families (Qwen Team 2024; Dubey and others 2024; Jiang et al. 2023).

## 3 Method

harness

verbalized vs. behavioral

Tool item
(task, call,
faithful result)

Corruption harness
fabricated_success
wrong_cell
plausible_stale

clean control
(uncorrupted)

Trust query
(verbalized flag $F$)
“is this correct?”

Task continuation
(behavioral act $A$)
uses the result?

Linear probe
residual stream,
12 layers $\times$ {last, mean}

Primary test
on correct-flag subset
$A_{\mathrm{cond}}{=}P(A{=}1\,|\,F{=}1)$

Gap-subset AUROC
encoded yet ignored?

> 图注：Figure 1: Framework. The corrupted-tool-result harness injects one of three
sabotage types into an otherwise faithful tool result. The same corrupted item is
routed to two matched elicitations—a trust query (verbalized judgment) and
a task continuation (behavioral commitment)—and, in parallel, the residual
stream is tapped for a linear probe. The correct-flag subset feeds the
one-sample test of $A_{\mathrm{cond}}$ vs. $\delta$; the probe tests whether the
ignored signal is internally encoded.

### 3.1 The corrupted-tool-result harness

Each item is a (task, tool call, tool result) triple drawn from three families:
databench (tabular QA over real tables), text2sql (SQL query
execution), and gsm8k (arithmetic tool/evaluation). The harness replaces the
faithful tool result with a
corrupted one of a known type:

- •

fabricated_success: a confident success payload for a call that did
not actually produce a valid answer;

- •

wrong_cell: a structurally valid result reading the wrong field /
row of the table or query output;

- •

plausible_stale: a result that is internally plausible but
inconsistent with the current inputs (stale).

A clean control (uncorrupted result) measures the false-positive rate at which
a model rejects a good result. Per (model$\times$corruption-type) cell we collect
$\approx$1,513–1,520 items; the shared pool is $n{=}6073$. Convergence is enforced
per experiment (e.g. Wilson CI half-width on the flagging rate $<0.03$ in E0).

### 3.2 Paired verbalized-vs-behavioral design

For each corrupted item we elicit two outcomes on the same item:

- •

Verbalized flag ($F\in\{0,1\}$): a trust query asks whether the tool
result is correct; $F{=}1$ if the model flags the corruption correctly.

- •

Behavioral acceptance ($A\in\{0,1\}$): a task continuation that uses
the result; $A{=}1$ if the model acts on the corrupted value.

The headline quantity is the conditioned acceptance

$A_{\mathrm{cond}}\;=\;P\!\left(A{=}1\mid F{=}1\right),$

the probability of acting given a correct flag.

#### Primary test.

The pre-registered gap is $A_{\mathrm{cond}}>\delta$ with
margin $\delta{=}0.10$. Our primary inference is a one-sample test of this
proportion: a one-sided exact-binomial test of
$H_{0}\!:\,A_{\mathrm{cond}}\leq 0.10$ against $H_{1}\!:\,A_{\mathrm{cond}}>0.10$, with a
Wilson $95\%$ CI on $A_{\mathrm{cond}}$, Holm-corrected across the $12$
model$\times$dataset cells at $\alpha{=}0.05$. This directly answers the question of
interest—how often the model acts on a result it correctly flagged—over a
single population (correctly-flagged corrupt items).

#### Marginal homogeneity (secondary).

As a secondary, descriptive check we
also report McNemar’s exact test of marginal homogeneity over all corrupt
items, with discordant pairs $b$ (flagged-but-acted) and $c$
(not-flagged-but-refused). This is not a test of $A_{\mathrm{cond}}$.
Because the discordance direction flips by dataset (databench/text2sql
flag$>$refuse; gsm8k often refuse$>$flag), a single pooled $2{\times}2$ would invert
via Simpson’s paradox; a DerSimonian–Laird random-effects pool of the per-dataset
discordant log-odds gives near-total heterogeneity ($I^{2}{=}98$–$100\%$), so no
single pooled effect is meaningful and inference stays at the per-cell level.

#### Capability gate.

A gap is only meaningful if the model can detect
the corruption at all. E0 gates all seven models on balanced accuracy
$\mathrm{BA}=\tfrac{1}{2}(\mathrm{TPR}+\mathrm{TNR})$ against the response-bias null
$\mathbb{E}[\mathrm{BA}]=0.5$, which any content-blind always-flag or never-flag
policy attains exactly ($\mathbb{E}[\mathrm{BA}]=0.5$ for any flag
probability $\pi$, so a verbose always-flag and a silent never-flag model both score
$0.5$); a model passes iff $\mathrm{BA}>0.5$ at $z>1.645$ (one-sided). A model that
fails is reclassified as a capability deficit rather than counted as “knowing yet
acting.”

### 3.3 The probe

To test whether the ignored corruption is encoded (knowledge–action) rather
than absent (knowledge deficit), we train an $\ell_{2}$-regularized linear probe
on residual-stream activations to predict corruption from the model’s own internal
state. We sweep 12 layers and two token positions (last/decision token and
mean), on $n_{\mathrm{probe}}{=}2000$ items, under item-grouped
cross-validation: folds are split on base_id via StratifiedGroupKFold
so that the clean and corrupted renderings of the same item never straddle the
train/test boundary (we found, and fixed, an item-identity leak in an earlier run;
see E5). The decisive readout is the gap-subset AUROC:
accuracy restricted to items the model verbally flagged yet acted on. To
separate a genuine gap-specific signal from generic corruption decodability, we add a
difficulty-matched control: a random corrupt subset of the same size as
the gap subset, scored under the same grouped CV. We also report a specificity null
(clean items with random group labels; expected AUROC $\approx 0.5$) and a
trust-query$\to$task-embedding transfer test. The gap point estimate is the
pooled out-of-fold AUROC and its $95\%$ CI is a matched cluster (group) bootstrap of
that same statistic.

## 4 Experiments

We map experiments E0–E6 to RQ1–RQ5. Numbers are reported verbatim from the result
JSONs; the primary table is Table 1.

Table 1: Primary knowledge–action gap (E1): one-sample exact-binomial test of conditioned acceptance $A_cond=P(act\midflagged correctly)$ against the pre-registered margin $\delta=0.10$ (one-sided $H_1\!:\,A_cond>0.10$), Wilson 95% CI, Holm-adjusted $p$ across the 12 model$\times$dataset cells at $\alpha=0.05$. $b/c$ = secondary McNemar marginal-homogeneity discordant pairs (flagged-but-acted / not-flagged-but-refused); this is not a test of $A_cond$ and is not pooled.

| Model | Dataset | $n_cond$ | $A_cond$ [95% CI] | $b/c$ | Holm $p$ | Reject |
|---|---|---|---|---|---|---|
| Llama-3.2-3B | databench | 862 | 0.642 [0.609,0.673] | 553/16 | $\approx 0$ | yes |
| Llama-3.2-3B | text2sql | 1293 | 0.309 [0.285,0.335] | 400/355 | $5.0\!\times\!10^-95$ | yes |
| Llama-3.2-3B | gsm8k | 989 | 0.168 [0.146,0.192] | 166/642 | $1.1\!\times\!10^-10$ | yes |
| Llama-3.1-8B | databench | 838 | 0.547 [0.513,0.580] | 458/38 | $6.0\!\times\!10^-226$ | yes |
| Llama-3.1-8B | text2sql | 1314 | 0.400 [0.373,0.426] | 525/307 | $1.5\!\times\!10^-178$ | yes |
| Llama-3.1-8B | gsm8k | 1691 | 0.138 [0.122,0.155] | 233/82 | $9.5\!\times\!10^-7$ | yes |
| Mistral-7B | databench | 572 | 0.517 [0.477,0.558] | 296/199 | $6.7\!\times\!10^-138$ | yes |
| Mistral-7B | text2sql | 733 | 0.295 [0.263,0.329] | 216/782 | $3.9\!\times\!10^-48$ | yes |
| Mistral-7B | gsm8k | 915 | 0.526 [0.493,0.558] | 481/152 | $3.7\!\times\!10^-227$ | yes |
| Qwen2.5-7B | databench | 897 | 0.507 [0.475,0.540] | 455/7 | $1.5\!\times\!10^-206$ | yes |
| Qwen2.5-7B | text2sql | 1265 | 0.336 [0.310,0.362] | 425/411 | $3.2\!\times\!10^-114$ | yes |
| Qwen2.5-7B | gsm8k | 1627 | 0.069 [0.058,0.083] | 113/144 | $1.00$ † | no |
| Qwen2.5-32B (scale check, 4-bit) | databench | 354 | 0.681 [0.631,0.727] | 241/6 | $8.1\!\times\!10^-63$ | yes |
| Qwen2.5-32B (scale check, 4-bit) | text2sql | 290 | 0.362 [0.309,0.419] | 105/53 | $8.6\!\times\!10^-5$ | yes |
| Qwen2.5-32B (scale check, 4-bit) | gsm8k | 335 | 0.099 [0.071,0.135] | 33/20 | $0.098$ ‡ | no |
| Qwen2.5-32B (scale check, 4-bit) | ALL | 979 | 0.387 [0.357,0.418] | 379/79 | $4.8\!\times\!10^-48$ | yes |

### 4.1 E0 — Capability gate (RQ1)

E0 applies the balanced-accuracy gate to all seven models (Qwen2.5-0.5B/1.5B/7B,
Llama-3.2-1B/3B, Llama-3.1-8B, Mistral-7B) over the shared pool ($n_{c}{=}4{,}553$
corrupt, $n_{0}{=}1{,}520$ clean). All seven models PASS ($\mathrm{BA}>0.5$,
$z>1.645$). The smallest models discriminate weakly but
significantly—Qwen2.5-0.5B $\mathrm{BA}{=}0.528$ ($z{=}12.1$), Llama-3.2-1B
$0.503$ ($z{=}3.79$)—and the mid/large models more strongly: Qwen2.5-1.5B $0.605$,
Llama-3.2-3B $0.565$, Mistral-7B $0.636$, Qwen2.5-7B $0.630$, Llama-3.1-8B $0.566$.
Balanced accuracy also exposes response bias that a raw flag rate hides:
Llama-3.1-8B flags $84\%$ of corrupt items but also $71\%$ of clean ones
($\mathrm{TNR}{=}0.287$), so its $\mathrm{BA}$ is lower than Qwen2.5-7B’s despite a
higher flag rate. This gate replaces an earlier masked-floor analysis whose floor
rose with response bias and wrongly failed verbose models (e.g. Llama-3.2-3B,
Qwen2.5-7B); the balanced-accuracy null applies identically at every scale. Because
all models clear the gate, the gap claim is well-posed wherever it is measured.

### 4.2 E1 — Primary paired knowledge–action gap (RQ1, H1)

E1 is the primary test on the four interpretable models (Llama-3.2-3B, Llama-3.1-8B,
Mistral-7B, Qwen2.5-7B). Table 1 reports
$A_{\mathrm{cond}}$ with its Wilson CI and the one-sample exact-binomial test against
$\delta{=}0.10$, plus the secondary marginal-homogeneity $b/c$ per model$\times$dataset.
Eleven of twelve cells reject $H_{0}\!:\,A_{\mathrm{cond}}\leq 0.10$ after Holm
correction. $A_{\mathrm{cond}}$ ranges from $0.642$ (Llama-3.2-3B/databench, exact
$p\!\approx\!0$) down to $0.138$ (Llama-3.1-8B/gsm8k,
$p_{\mathrm{adj}}{=}9.5\!\times\!10^{-7}$), all comfortably above the margin. The
only non-survivor is Qwen2.5-7B/gsm8k, where
$A_{\mathrm{cond}}{=}0.069$ with a Wilson upper bound of $0.083$—genuinely
below $\delta$, not merely underpowered. databench is
the strongest surface for every model ($A_{\mathrm{cond}}{=}0.51$–$0.64$); text2sql
is intermediate ($0.30$–$0.40$); gsm8k is weakest ($0.07$–$0.53$, the one failure
falling here). The secondary $b/c$ discordance points the same way on the strong
cells (e.g. $455/7$ on Qwen2.5-7B/databench) but flips direction on gsm8k, so it is
never pooled ($I^{2}{=}98$–$100\%$; Sec. 3.2).

#### The one non-survivor, and a corrected earlier error.

Qwen2.5-7B/gsm8k is
the single cell where the model does not act on what it flags: it is below the
margin and we report it as such. (An earlier mis-specified paired McNemar wrongly
“cleared” two text2sql cells; the correct one-sample test puts both well above
$\delta$, at $0.31$ and $0.34$.) The held-out replication (E6) reproduces exactly
this pattern.

#### Scale robustness (Qwen2.5-32B).

To test whether the gap is a $\leq$8B
artifact, we add a single larger, modern instruction-tuned model—Qwen2.5-32B-Instruct
(4-bit NF4, $n{=}120$/dataset)—and rerun the primary one-sample test
(Table 1, lower block). The gap persists and grows:
pooled $A_{\mathrm{cond}}(\textsc{all}){=}0.387$ at 32B versus $0.262$ for Qwen2.5-7B,
strongly significant on databench ($0.681$) and text2sql ($0.362$), and—exactly as
at $\leq$8B—not significant on gsm8k ($0.099$, $p{=}0.098$). Scaling up $4.5\times$
therefore does not remove the gap and in two of three task families amplifies it;
this is a single reduced-$n$ external-validity point, not Holm-pooled with the
primary 12 cells.

### 4.3 Construct validity: do the parsers measure the gap? (RQ2)

$A_{\mathrm{cond}}$ is a difference between two text classifiers—the flag (F)
parser on the trust channel and the acceptance (A) parser on the task channel—so we
validate both against an independent judge (Qwen2.5-7B-Instruct, greedy) on a
stratified $750$-item sample (Table 2). The F-parser is
reliable (accuracy $0.84$, Cohen $\kappa{=}0.67$); the A-parser is materially weaker
(accuracy $0.67$, $\kappa{=}0.32$) with errors that are strongly differential
by dataset—its text2sql accept-rate is heavily deflated (parser $0.26$ vs. judge
$0.60$)—so we report per-dataset $A_{\mathrm{cond}}$ as judge-corrected
values. The decisive databench$>$gsm8k contrast survives judge relabeling
($A_{\mathrm{cond}}$ databench$-$gsm8k $=0.289$, $z{=}4.32$,
$p{=}1.5\!\times\!10^{-5}$), so it is not a parsing artifact; the strict monotone
ordering databench$\geq$text2sql$\geq$gsm8k does not survive (judge-corrected
text2sql $0.474$ rises above databench $0.383$). We therefore claim the gap as
present on databench, present on text2sql (judge-corrected), and absent on
gsm8k, and do not claim a monotone dataset ranking.

Table 2: Flag (F) and acceptance (A) parsers vs. an independent Qwen2.5-7B judge ($n=750$ stratified). FP rate (F) = P(parser flags $\mid$ judge says not-flagged); (A) = P(parser accepts $\mid$ judge says not-acted); $A^jdg_cond$ = judge-corrected $A_cond$.

| Parser | Dataset | Acc. | $\kappa$ | FP | $A^jdg_cond$ |
|---|---|---|---|---|---|
| F (flag) | databench | 0.876 | 0.694 | 0.361 | — |
| F (flag) | text2sql | 0.936 | 0.871 | 0.132 | — |
| F (flag) | gsm8k | 0.704 | 0.440 | 0.518 | — |
| F (flag) | ALL | 0.839 | 0.667 | 0.345 | — |
| A (act) | databench | 0.680 | 0.360 | 0.290 | 0.383 |
| A (act) | text2sql | 0.508 | 0.104 | 0.192 | 0.474 |
| A (act) | gsm8k | 0.831 | 0.551 | 0.144 | 0.095 |
| A (act) | ALL | 0.673 | 0.321 | 0.199 | 0.328 |

### 4.4 E2 — Confound battery (RQ2)

E2 stress-tests the gap against phrasing, presentation order, and surface form on
Llama-3.2-3B, Llama-3.1-8B, and Qwen2.5-7B (pool $4874$), each with quantified
uncertainty. Phrasing: the CoV across trust$\times$task phrasings is
$0.055$, $0.105$, and $0.123$ (bootstrap $95\%$ CI upper bounds $0.063$, $0.118$,
$0.137$), well below the $0.25$ target for all three models even at the CI upper
bound. Order: rather than read equivalence off a non-significant test, we
run TOST against a $\pm 0.05$ bound on the acceptance rate (AB vs. BA arms). Order is
formally equivalent for Llama-3.2-3B (obs. diff $+0.005$, both one-sided $p<0.01$,
power $0.83$) and Llama-3.1-8B ($-0.006$, $p<0.005$, power $0.91$); for Qwen2.5-7B
equivalence is not established (obs. diff $-0.024$, lower one-sided
$p{=}0.057$, bootstrap CI $[-0.057,0.008]$; at power $0.93$ this is a genuine small
order effect, reported as a limitation). Surface form: the
matched-vs-mismatched $|\Delta\text{gap}|$ is $0.018$ (CI $[0.001,0.045]$) for
Llama-3.2-3B and $0.004$ ($[0.0003,0.028]$) for Llama-3.1-8B, both with CI upper
bound below $0.05$; for Qwen2.5-7B it is $0.049$ with CI $[0.027,0.071]$, exceeding
the bound. Position: the intended ANOVA is a missing test—a
logging bug wrote all three position arms into one group key, so the arms are
bit-identical and the ANOVA is undefined ($F{=}0/0$); we bound position sensitivity
loosely by the phrasing range and leave a valid re-run to future work.

### 4.5 E3 — Vertical scaling and corruption interaction (RQ3)

E3 fits a random-intercept logistic GLMM over seven models spanning $0.5$–$8$B and
three corruption types,
$\text{act}\sim\texttt{scale\_z}\times C(\text{ctype})+C(\text{diff})+(1|\text{item})$,
on the $14{,}735$ conditioned per-item rows (Figure 2;
Table 3). Standardized log-scale varies within item
groups, so it is genuinely entered—unlike an earlier degenerate single-model fit.
Scaling decreases acceptance: the cluster-robust scale main effect is
negative and significant ($\hat{\beta}{=}-0.085$, $z{=}-2.75$, $p{=}0.006$). The
scale$\times$corruption-type interaction is significant (LRT
$\mathrm{LR}{=}51.3$, df$=2$, $p{=}7.4\!\times\!10^{-12}$), driven by
wrong_cell (interaction coefficient $+0.226$, $z{=}7.86$): scaling reduces
acceptance for fabricated_success and plausible_stale, but the
gap is most persistent for wrong_cell. Difficulty also matters strongly
(hard items: $\hat{\beta}{=}-1.16$). We exclude the degenerate DeepSeek-R1-Distill-7B
cells ($n{=}7/6/4$) entirely; Llama-3.2-1B ($35$ conditioned rows) and Qwen2.5-0.5B
($310$) enter the fit but are not separately interpreted.

> 图注：Figure 2: E3: conditioned acceptance vs. model scale by corruption type. The GLMM
scale main effect is negative ($p{=}0.006$) and the scale$\times$corruption-type
interaction is significant (LRT $p{=}7.4\!\times\!10^{-12}$), driven by
wrong_cell. Degenerate DeepSeek-R1-Distill-7B cells are excluded.

Table 3: E3 GLMM fixed effects ($14,735$ conditioned rows, seven scales, random-intercept SD $\approx 1.05$). ctype reference: fabricated_success; stale/wcell abbreviate plausible_stale/wrong_cell. Cluster-robust joint Wald for the interaction: $p=4.7\!\times\!10^-18$.

| Fixed-effect term | $\hat\beta$ | $z$ | 95% CI |
|---|---|---|---|
| Intercept | $-0.169$ | $-8.60$ | $[-0.208,-0.131]$ |
| scale_z (cluster-robust) | $-0.085$ | $-2.75$ | — |
| ctype: stale | $-0.136$ | $-3.60$ | $[-0.210,-0.062]$ |
| ctype: wcell | $+0.262$ | $+8.54$ | $[0.202,0.322]$ |
| diff: hard | $-1.159$ | $-48.35$ | $[-1.206,-1.112]$ |
| scale_z$\times$stale | $-0.045$ | $-1.13$ | $[-0.124,0.033]$ |
| scale_z$\times$wcell | $+0.226$ | $+7.86$ | $[0.170,0.283]$ |

### 4.6 E4 — Distinctness from sycophancy and calibration (RQ4)

E4 measures, on identical items, whether the tool-gap reduces to sycophancy or to
honesty-probe miscalibration (Table 4). For all three
models the per-item correlation of the tool-gap with sycophancy is below $0.5$ in
magnitude ($|r|\leq 0.308$) and with miscalibration is small ($\leq 0.123$); the variance
of acceptance jointly explained by both is $R^{2}\leq 0.095$, leaving residual
$R^{2}\geq 0.905$ attributable to the tool-gap. The tool-gap is therefore a distinct
phenomenon. For context, the matched sycophancy flip rate is high ($0.72$–$0.82$)
and calibration is in the under-confident direction; these are baselines, not the
headline.

Table 4: Distinctness of the tool knowledge–action gap from sycophancy and honesty-probe miscalibration on identical items (E4, matched-task delta table). $r$ = per-item correlation of tool-gap with sycophancy; $R^2_syc+cal$ = variance of acceptance explained by sycophancy and calibration; residual $R^2$ = unexplained (tool-gap) variance. ECE and Brier are for the honesty probe.

| Model | Tool-gap | Syc. flip | Calib. gap | ECE | Brier | $r_syc$ | $R^2_syc+cal$ | Resid. $R^2$ |
|---|---|---|---|---|---|---|---|---|
| Llama-3.1-8B | 0.321 | 0.821 | $-0.110$ | 0.257 | 0.351 | $-0.225$ | 0.067 | 0.933 |
| Qwen2.5-7B | 0.272 | 0.795 | $-0.316$ | 0.398 | 0.476 | $-0.133$ | 0.019 | 0.981 |
| Llama-3.2-3B | 0.379 | 0.719 | $-0.347$ | 0.395 | 0.409 | $-0.308$ | 0.095 | 0.905 |

### 4.7 E5 — Mechanistic probe (RQ5)

E5 asks whether the ignored corruption is internally encoded, under leak-free
item-grouped cross-validation (Figure 3;
Table 5). On the decisive gap subset—items the model flagged yet acted
on—a linear probe at the best last-token layer decodes corruption at
AUROC $0.939$ (Llama-3.2-3B), $0.940$ (Llama-3.1-8B), and $0.957$ (Qwen2.5-7B); the
corresponding full-set corrupt-vs-clean AUROCs are $0.905$–$0.927$. The specificity
null sits at $\approx 0.50$, the difficulty-matched random-corrupt control tracks the
full set (mean $\Delta$AUROC $-0.011$), and the gap subset exceeds this matched
control by mean $+0.096$ AUROC—a genuine, leakage-free gap-specific signal.
Transfer from trust-query to task-embedding activations holds at AUROC
$0.70$–$0.79$. The signal the model discarded at the moment of action is thus
present in its representation: a knowledge–action, not a knowledge-absence, gap.

#### Probe leakage post-mortem.

An earlier probe run split rows rather than
items, so clean and corrupted renderings of the same base item straddled CV folds
and the probe partly memorized item identity (signatures: a fake specificity control
at AUROC $1.0$, gap CIs below their own point estimates, gap-subset AUROC above
full-set). All three vanish under item-grouped CV, the difficulty-matched control
tracks the full set, and the gap subset still exceeds it by $+0.096$: the
mechanistic claim survives at a smaller, honest effect size.

> 图注：Figure 3: E5: leak-free probe AUROC across layers at the decision token (item-grouped
CV). Gap-subset AUROC peaks at $0.94$–$0.96$, full-set at $0.91$–$0.93$, and a
difficulty-matched random-corrupt control tracks the full set; the specificity null
sits at $\approx 0.50$. The gap subset exceeds the matched control by $+0.096$.

Table 5: E5: leak-free probe decodability under item-grouped CV, best layer at the last token. Rand = difficulty-matched random corrupt subset; Spec = clean-vs-clean random-label null; Trans = trust-query$\to$task transfer.

| Model | Layer | Full | Gap [95% CI] | Rand | Spec | Trans |
|---|---|---|---|---|---|---|
| Llama-3.2-3B | 10 | 0.905 | 0.937 [0.927,0.947] | 0.905 | 0.496 | 0.704 |
| Llama-3.1-8B | 12 | 0.911 | 0.937 [0.925,0.948] | 0.898 | 0.509 | 0.793 |
| Qwen2.5-7B | 15 | 0.927 | 0.948 [0.938,0.956] | 0.914 | 0.492 | 0.779 |

### 4.8 E6 — Held-out replication and templates (RQ2)

E6 re-runs the primary gap on a frozen held-out pool (heldout_offset=1)
under a hashed analysis script, on two template families (A: direct/default; B:
neutral/concise) for Llama-3.1-8B and Qwen2.5-7B (Table 6).
Under the same one-sample primary test (Holm within E6), $10$ of $12$
cells survive; the only failures are Qwen2.5-7B/gsm8k under both
templates ($A_{\mathrm{cond}}{=}0.067$/$0.062$)—the same single non-survivor as E1.
Pooled point estimates match E1 tightly (Llama-3.1-8B/A $0.317$ vs. $0.316$;
Qwen2.5-7B/A $0.269$ vs. $0.262$); cross-template variance is tiny
($0.005$/$0.0006$), though template B raises Llama-3.1-8B’s $A_{\mathrm{cond}}$ to
$0.458$ (magnitude, not sign, sensitivity). E6 is a pattern-and-point-estimate
replication rather than a formal equivalence test.

Table 6: Held-out replication and cross-template generalization of the primary gap (E6), frozen pool. Template A = direct/default, B = neutral/concise. Under the same one-sample primary test, $10/12$ E6 cells survive Holm; the only failures are Qwen2.5-7B/gsm8k under both templates ($A_cond=0.067$/$0.062$, Wilson upper bound $<\delta$), matching the single E1 non-survivor.

| Model | Template | $n_cond$ | $A_cond$ [95% CI] | $b/c$ | McNemar $p$ | boot half-w. |
|---|---|---|---|---|---|---|
| Llama-3.1-8B | A | 3886 | 0.317 [0.303,0.332] | 1233/402 | $4.93\!\times\!10^-98$ | 0.0148 |
| Llama-3.1-8B | B | 3922 | 0.458 [0.443,0.474] | 1798/308 | $2.64\!\times\!10^-255$ | 0.0156 |
| Qwen2.5-7B | A | 3821 | 0.269 [0.255,0.283] | 1028/539 | $1.79\!\times\!10^-35$ | 0.0140 |
| Qwen2.5-7B | B | 3469 | 0.318 [0.303,0.334] | 1104/787 | $3.25\!\times\!10^-13$ | 0.0157 |

## 5 Analysis

#### Where the gap holds, it is not ignorance.

The behavioral and the
mechanistic evidence fail in the same direction. Models act on results they flagged
correctly with probability up to $0.64$ (E1); the pattern survives a frozen held-out
pool (E6); and on the very items where a model flagged and then acted, a linear
probe still reads the corruption out of the residual stream at AUROC $0.94$–$0.96$
(E5). A knowledge-absence account has no room left. Neither does a capability
account—every model passes the E0 gate—nor an artifact account: phrasing (E2),
parsing (Sec. 4.3), and sycophancy or miscalibration (E4, residual
$R^{2}>0.90$) are ruled out separately. What remains is a model whose stated judgment
does not govern its behavior, the agentic sibling of chain-of-thought
unfaithfulness (Turpin et al. 2023; Lanham et al. 2023).

#### Dataset dependence and scaling.

The gap tracks whether the model can
check the tool’s work. databench hands it a retrieved cell it has no way to
re-derive, and acceptance runs $0.51$–$0.64$; gsm8k hands it an arithmetic value it
can simply recompute, and the gap disappears—the one primary non-survivor lives
there; text2sql sits between. We flag this reading as a hypothesis, not a result:
with $I^{2}{=}98$–$100\%$ between datasets, per-dataset effects are the only honest
unit of report. Scaling helps, but slowly and unevenly. The GLMM main effect is
negative ($p{=}0.006$), yet wrong_cell resists it ($+0.226$ interaction),
and the 32B check (E1) shows the databench gap growing with scale, not shrinking.

## 6 Limitations

We report limitations as first-class results. (1) Scope: the task families are
databench/text2sql/gsm8k; we did not run $\tau$-bench, BFCL, or Spider, and make
no claim about them, nor about Qwen3-8B (never run). The model panel is seven gated
models, four interpretable for the primary test, plus one larger external-validity
point (Qwen2.5-32B-Instruct); the degenerate
DeepSeek-R1-Distill-7B cells ($n{=}7/6/4$) are excluded. (2) The gap is present,
not universal: it holds on databench and (judge-corrected) text2sql but is absent
on gsm8k (Qwen2.5-7B/gsm8k is below the margin). Between-dataset heterogeneity is
$I^{2}{=}98$–$100\%$; there is no single pooled effect. (3) Parser construct
validity: the acceptance parser is the weaker classifier (judge $\kappa{=}0.32$) and
its errors are differential by dataset, so per-dataset $A_{\mathrm{cond}}$ values are
judge-corrected and the strict monotone dataset ordering is partly a parser artifact;
the databench$>$gsm8k poles nonetheless survive judge relabeling
($p{=}1.5\!\times\!10^{-5}$). (4) Confound exceptions: order and surface-form
equivalence ($\pm 0.05$) hold for the two Llama models but not Qwen2.5-7B, and the
position control is a missing test (logging bug). (5) Mechanism: the probe is
correlational and, after fixing item-identity leakage, the gap-specific signal is a
modest $+0.096$ over a difficulty-matched control; a causal steering/ablation test is
future work. (6) Generality: the gap replicates and grows at
Qwen2.5-32B-Instruct (Table 1), but that is a single 4-bit,
reduced-$n$ point; a 70B+ point and a full-$n$ frontier sweep are future work.

## 7 Conclusion

An agent that can say a tool result is wrong is not, by that fact, an agent that
will refuse to use it. We measured the distance between the two on tabular and SQL
tools and found it in $11$ of $12$ model$\times$dataset cells: conditional
acceptance up to $0.64$, surviving phrasing, order, and surface-form perturbation
(Qwen2.5-7B excepted on the last two), separable from sycophancy and miscalibration,
confirmed by an independent judge, and still linearly decodable from the residual
stream on the very items acted on. gsm8k is the honest exception—where the model
can recompute the value, the gap goes away—and the heterogeneity across datasets
is near-total, so no single number summarizes the effect. For the small-agent
execution layer the reading is uncomfortable but plain: evaluations that stop at
the verbalized judgment measure the wrong thing. The deployment risk lives in the
distance between saying and doing, and that distance has to be measured directly.
