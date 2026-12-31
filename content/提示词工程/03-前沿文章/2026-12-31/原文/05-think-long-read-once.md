# 原文存档｜Think Long, Read Once: Reasoning Models Still Pay for the Size of Their Input

> 来源：arXiv 2612.46915（Tsinghua University / Nanyang Technological University）　｜　日期：2026-12-29　｜　作者：Jiwei Fang, Zhirui Fang, Xiu Li
> 原文链接：https://arxiv.org/abs/2612.46915
> 说明：本文件由 arXiv LaTeXML HTML 清洗生成：正文、表题、图注与表格文字保留，全部数字按原文保留；不含参考文献列表；公式以上下文 LaTeX 文本保留；图注中由 LaTeXML 宏占位符生成的不可读内容已省略。

---

## Abstract

Abstract Reasoning models spend substantial compute on long chains of thought yet freeze their input key-value cache after prefill, reading the prompt only once. Across four reasoning models, adding candidate facts cuts multi-hop accuracy by 10.4 – 24.0 percentage points. Controls matching length and target position recover 9.4 – 15.9 points of pooled accuracy, showing the drop comes from candidate count rather than length. Attention attribution and a Gaussian scaling law trace this decay to cumulative background dilution from many ordinary distractors outweighing the worst rival; once a distractor leads, uniform sharpening provably fails. Refreshing all-layer keys and values on just the 0.23\% of rows mentioned mid-trace realigns queries and keys across layers and repairs 86.6\% of misreads at zero cache growth, versus only 3.1\% for in-place overwrites without suffix replay. Frozen-cache dilution and stateful refresh extend to Wikipedia prose; on non-templated MuSiQue, frozen retrieval heads route sparse paragraph repair without entity matching. A training-free online probe shows that trigger lag and replay cost cap external patching, motivating native in-loop refresh during decoding.

###### Keywords:

Reasoning Models, Long Context, KV Cache, Softmax Dilution, Mechanistic Interpretability
††affiliationnotice:

Code Project Page

## 1 Introduction

> Figure 1: The Think Long, Read Once bottleneck and matched-length example. (a) Attention schematic with refreshed rows outlined, and pooled nine-head, table-normalized mass on N{=}97 misreads across four models (Section 5). (b) Equal-length Qwen3-14B case at 16{,}619 tokens, hop 2 at 12{,}344: both 60 -fact controls recover Odo III, while the 1{,}000 -fact input fails.

Reasoning models have transformed math and coding through long chains of thought (Wei et al., 2022; Snell et al., 2025; Guo et al., 2025). On document-grounded tasks such as multi-hop question answering (Ho et al., 2020; Trivedi et al., 2022), however, inference hides a structural asymmetry we call Think Long, Read Once: decoding states evolve across thousands of tokens, while the input key-value (KV) cache stays frozen after prefill. Along a multi-hop chain A\to B\to C\to D, the question reveals only anchor A at prefill; intermediate bridges B and C surface only mid-chain, after keys and values are locked in. When the model later queries B\to C, it must search hundreds of stale prefill facts encoded before B was known.

Figure 1b illustrates this bottleneck on Qwen3-14B with both prompt length and hop-2 target position held fixed. Keeping 60 unique facts while matching length via inert padding or cycled background rows preserves the full multi-hop chain, whereas replacing that table with 1{,}000 distinct facts causes a hop-2 misread. Inside retrieval heads, Figure 1a further shows that no single rival drives static-KV misreads across four models: stale background rows absorb 56.0\% of table attention, nearly twice the worst rival, leaving just 14.3\% on the target. Refreshing keys and values on only the few rows mentioned mid-trace restores target attention to 64.9\% and sharply suppresses the top rival without expanding the prefill KV cache.

Prior work links long-context decay to position and length (Liu et al., 2024; Du et al., 2025) or conflicts and distractors (Liu, 2026; Lee et al., 2026). Countermeasures use attention scaling (Peng et al., 2024; Nakanishi, 2025), or prompt rereading and trace-conditioned re-encoding (Xu et al., 2024; Zou & Tang, 2026). Yet two core questions remain open. First, why do frozen caches break once mid-chain bridges emerge even at matched length and position, and why can post-hoc sharpening not undo this dilution? Second, how little of the input KV cache must be updated to restore lookup, what cross-layer attention mechanism enables repair, and what limits sparse refresh in free-text prose and online deployment?

We study both questions across four reasoning models on tables and prose, extending our scaling test to nine models in four families, with three contributions:

- • Diagnosis and scaling law (Sections 3 and 4). Equal-length, target-pinned controls attribute decay to candidate count m, not prompt length; row-level attribution and our zero-parameter Gaussian law in Theorem 1 (Veličković et al., 2025, cf.) trace loss to background dilution, while Corollary 1.1 proves uniform sharpening collapses target attention once a distractor leads.
- • Minimal all-layer K{+}V repair channel (Section 5). Causal surgery shows that all-layer K{+}V refresh on only the mentioned rows is sufficient and strongly localized at zero cache growth, matching a prepended-trace baseline, whereas single-side updates misalign subspaces and alignment builds across tokens.
- • Prose transfer and patching limits (Section 6). Dilution and stateful refresh extend to Wikipedia passages, and sparse K{+}V paragraph repair transfers to non-templated MuSiQue; frozen retrieval heads (Wu et al., 2025) route without entity matching, while a training-free online probe exposes the trigger lag and recomputation cost capping post-hoc refresh.

## 2 Experimental Setup

#### Models and decoding.

All primary experiments evaluate four unmodified open-weight reasoning models: Qwen3-8B, Qwen3-14B, Qwen3-32B (Yang et al., 2025), and Magistral-24B (Mistral AI et al., 2025). Unless noted, questions on one table share a prefill cache and run independently under greedy BF16 decoding with a 3{,}072 -token budget—over 6\times mean solved length, never expanded by refresh. To operate in a comparable non-saturated regime ( 70\% – 89\% accuracy), high-scale evaluations use 1{,}000 rows for Qwen3 and 2{,}000 for Magistral-24B, with Qwen3-8B equal-length controls run at the 500 -row tier (Appendix A).

#### Benchmarks.

Our primary suites extend 2-hop 2WikiMultiHopQA (2Wiki) dev chains (Ho et al., 2020) with a third matching triple into templated 3-hop relation tables and Wikipedia passage pools. The table suite spans 24 disjoint tables for scaling, with 12 held out for matched-length controls, while Section 5 harvests per-model hop-2+ misreads across an expanded table pool (Section C.1). The prose suite embeds 80 such questions in 320 disjoint Wikipedia passages each, paired in Section 6 with general-domain MuSiQue (Trivedi et al., 2022). For Section 4, we adapt GraphWalks (OpenAI, 2025) into a dev split and 96 nested BFS items from 60 up to 2{,}000 rows. Here we evaluate nine models, adding Qwen3-4B, DeepSeek-R1-Distill-Llama-8B (R1-Llama-8B; Guo et al., 2025; Grattafiori et al., 2024), and three Gemma-4 scales (Gemma Team, 2026).

#### Metrics and statistical protocol.

Deterministic final-answer accuracy checks normalized exact match, date equivalence, or gold token-set containment within four extra tokens, alongside strict SQuAD exact match (EM) in Section D.1. The hop-2+ first-lookup misread rate is the fraction of first-pass post-hop-1 lookups retrieving a wrong value, parsed from explicit trace fact statements (Section A.3). Because questions on one table share an entity pool, primary endpoints in Tables 1 and 2 and held-out suites are clustered by table or passage set (Miller, 2024) with Holm–Bonferroni correction (Holm, 1979); descriptive checks use unadjusted cluster tests, with full confidence intervals (CIs) and p -values in the appendices.

| | Scaling Ladder ( 24 Tables†) | Equal-Length, Target-Pinned Controls ( 12 Held-Out Tables) |
| Model (High Scale) | Low ( 60 Facts) | High | High (Ref.) | Uniform Padding | Balanced Repetition |
| Qwen3-8B ( 1\mathrm{k} / 500 ctrl) | 100.0\%/0.00\% | 79.7\%^{**}/4.78\% | 83.3\%/4.95\% | 99.0\%^{*}/0.00\% | 86.5\%/2.11\% |
| Qwen3-14B ( 1\mathrm{k} ) | 99.5\%/0.00\% | 89.1\%^{**}/5.16\% | 85.4\%/8.57\% | 100.0\%^{*}/0.00\% | 95.8\%/2.11\% |
| Qwen3-32B ( 1\mathrm{k} ) | 99.5\%/0.00\% | 87.0\%^{**}/2.54\% | 85.4\%/3.47\% | 99.0\%^{*}/0.53\% | 97.9\%^{*}/0.53\% |
| Magistral-24B ( 2\mathrm{k} )† | 93.8\%/0.52\% | 69.8\%^{**}/9.36\% | 69.8\%/9.36\% | 89.6\%^{*}/0.00\% | 81.3\%/1.06\% |
| 4-Model Pooled ( G{=}12,N{=}384 ) | — | — | \mathbf{81.0\%}/\mathbf{6.56\%} | \mathbf{96.9\%^{**} }/\mathbf{0.13\%} | \mathbf{90.4\%^{**} }/\mathbf{1.46\%} |

> Table 1: Candidate-count scaling and equal-length, target-pinned controls on 2Wiki. Single-question multi-hop accuracy and hop-2+ first-lookup misread rate (Acc% / Err%) across candidate scales and target-pinned 60 -fact controls.

## 3 Candidate-Count Scaling Decay

As shown in Table 1, expanding candidate tables from 60 to 1{,}000 – 2{,}000 facts cuts single-question accuracy by 10.4 – 24.0 percentage points (pp) across all four reasoning models, accompanied by a sharp climb in hop-2+ lookup misreads. Within Qwen3, scaling from 8\text{B} to 32\text{B} raises high-scale accuracy, but even Qwen3-32B loses 12.5\,\text{pp} at 1{,}000 facts.

To disentangle candidate count m from sequence length L and positional drift, we build two complementary 60 -fact controls on 12 held-out tables with identical prompt length and aligned hop-2 target positions (Section F.1). Uniform row padding expands each candidate fact with inert boilerplate, whereas balanced row repetition cycles non-target rows without adjacent repeats to hold even the prompt vocabulary fixed. Together, both controls rule out length drift and out-of-distribution filler artifacts at pinned target positions. Limiting unique competitors lifts accuracy across all four models (Table 1): over the pooled high-load baseline, uniform padding restores +15.9\,\text{pp}, reaching near-ceiling accuracy across Qwen3, while balanced repetition still recovers +9.4\,\text{pp} under fixed vocabulary. In parallel, both controls slash pooled hop-2+ lookup misreads from 6.56\% to 0.13\% – 1.46\% at matched length and position.

This candidate-count decay generalizes across tasks and decoding settings. On GraphWalks, scaling from 60 to 2{,}000 candidates cuts retrieval-head target top- 1 win rate from 75.0\% – 87.8\% to 33.1\% – 52.5\% as mass shifts to diffuse background dilution (Section 4), tracking the 2Wiki misread climb. On 2Wiki itself, the drop likewise persists under T{=}0.6 sampling, NoWait decoding (Wang et al., 2025), and an 8{,}192 -token limit, showing that high-scale errors are not merely budget truncations: lifting the cap raises pooled holdout accuracy by only +0.5\,\text{pp} while leaving hop-2+ misreads intact (Section A.2). High-load failure therefore stems from candidate competition rather than prompt length, task format, or decoding configuration, with per-model tests and CIs in Appendix A.

Even on items solved at both scales, extra candidates shift thinking length in opposite directions across model families. Greedy Qwen3 lengthens traces by 18.5\% – 37.0\% with 2.3\times – 3.1\times more backtracking, while stateful refresh trims this trace inflation. Conversely, Magistral-24B shortens traces by 31.8\%, echoing the contraction in Rodionov et al. (2026) but driven by unique candidates rather than length (Figure A.1, Section A.4). Because trace-length shifts flip sign across families while hop-2+ lookup decay is shared across models, diagnosing this bottleneck requires inspecting retrieval-head attention and the frozen prefill KV cache (Sections 4 and 5).

## 4 Why Static KV Fails

> Figure 2: Long-tail dilution, cross-architecture scaling, and nine-head margin prediction. (a) Log-odds attribution on GraphWalks ( 60\to 2{,}000 rows). (b) Nine models ( m{=}1{,}000; Q3/Mag/R1-L/G4: Qwen3/Magistral/R1-Llama/Gemma-4) vs. no-fit Gaussian law ( \pm 0.5\,\mathrm{SD} ). (c) Binned repair over eight Section 5 arms ( N{=}776, 95\% Wilson CIs); red ticks: static failures (Appendices B and C).

### 4.1 Dilution Scaling and Sharpening Barrier

Why does adding unrelated facts break lookup when prompt length and target position are held fixed? Attention mass leaves the target row through only two channels: either a single high-scoring rival captures the head (a peak failure), or hundreds of individually weak rows collectively inflate the softmax denominator (a long-tail failure). Peak errors invite suppressing one rival; long-tail dilution erodes target mass diffusely and invites temperature scaling.

To separate both channels without scale artifacts, we calibrate nine retrieval heads (Wu et al., 2025) per model on 24 disjoint synthetic GraphWalks-format dev items by mean target-row softmax mass (Section E.1). Expanding a nested table from m_{0} to m_{1} rows for a fixed query, let r^{*} be the target row and A_{r}\triangleq\ln\sum_{i\in r}e^{s_{i} } row r ’s log-partition over scaled logits s_{i}. We partition non-target tokens into five groups \mathcal{G}: the top rival ( \mathrm{peak} ), surviving distractors, added distractors (together the tail), other valid rows, and non-table tokens (Section B.1). Relative softmax-mass odds p_{g}^{(m)}/p_{r^{*} }^{(m)} at scale m then attribute target log-odds changes while canceling global logit shifts. Theorem 1 pairs this row-level accounting with a zero-parameter Gaussian law governed by distractor score spread, showing in Figure 2 when attention collapses into a diffuse tail.

###### Theorem 1 (Log-Odds Attribution and Score-Spread Scaling).

Consider a nested expansion from m_{0} to m_{1} rows partitioned by \mathcal{G}, with baseline-replacement Shapley attributions \tilde{\phi}_{g} (Shapley, 1953).

- (1) Log-odds closure and anti-bundling concavity. Target log-odds are invariant to any global logit shift and obey \displaystyle\operatorname{logit}p_{r^{*} }^{(m)} \displaystyle\triangleq\ln\frac{p_{r^{*} }^{(m)} }{1-p_{r^{*} }^{(m)} }=-\ln\!\sum_{g\in\mathcal{G} }\frac{p_{g}^{(m)} }{p_{r^{*} }^{(m)} }, (1) \displaystyle\sum_{g\in\mathcal{G} }\tilde{\phi}_{g} \displaystyle=\operatorname{logit}p_{r^{*} }^{(m_{1})}-\operatorname{logit}p_{r^{*} }^{(m_{0})}. Whenever top-rival odds p_{\mathrm{peak} }^{(m)}/p_{r^{*} }^{(m)} grow from m_{0} to m_{1}, bundling \geq 2 added non-peak distractor rows strictly exaggerates peak blame under Shapley attribution (Owen’s multilinear extension; Owen, 1972); if in addition other non-target odds do not shrink, unbundling strictly raises both tail-dilution magnitude and the tail-to-peak ratio (Section B.2).
- (2) Gaussian score-spread scaling. Conditional on the query, let n distractor rows have A_{1},\dots,A_{n}\stackrel{ {\scriptstyle\mathrm{i.i.d.} }}{ {\sim} }\mathcal{N}(\mu_{A}(n),\sigma_{A}(n)^{2}) with score-spread ratio \kappa_{n}\triangleq\sigma_{A}(n)/\sqrt{2\ln n}. As n\to\infty with \kappa_{n}\to\kappa\in(0,\infty), Z_{\mathrm{peak} }\triangleq\max_{j}e^{A_{j} } and Z_{\mathrm{tail} }\triangleq\sum_{j}e^{A_{j} }-Z_{\mathrm{peak} } obey (Derrida, 1981; Bovier, 2006) \frac{1}{\ln n}\ln\!\left(\frac{Z_{\mathrm{tail} }}{Z_{\mathrm{peak} }}\right)\xrightarrow{\mathbb{P} }\big[\max(0,\,1-\kappa)\big]^{2}. (2) When \kappa<1, tail mass dominates polynomially in n as n^{(1-\kappa)^{2} }. When \kappa>1, peak share Z_{\mathrm{peak} }/(Z_{\mathrm{peak} }+Z_{\mathrm{tail} }) converges in distribution to the largest atom V_{(1)} of Poisson–Dirichlet \mathrm{PD}(1/\kappa,0) (Bovier, 2006; Pitman & Yor, 1997), with \mathbb{E}[V_{(1)}]\in(1-1/\kappa,1), leaving strictly positive non-peak mass (substantial near \kappa{=}1 ).

Theorem 1 separates exact accounting from distributional scaling. Part (1) is distribution-free: bundling added rows exploits marginal-value concavity in odds space to inflate peak blame, so fair attribution must unbundle each row. Part (2) turns Random Energy Model and Poisson–Dirichlet asymptotics into the zero-parameter law of Equation 2 governed by \kappa. Intuitively, \kappa compares distractor score spread against the \sqrt{2\ln n} extreme-value threshold of n distinct competing rows (not raw token count): flat scores ( \kappa<1 ) let sheer count overwhelm the top rival, while sharper heads ( \kappa>1 ) concentrate on a few rivals yet still leak residual tail weight. Expanding m couples both effects: the bulk tail erodes target mass diffusely while extreme-value distractors overtake the stale target, leaving a negative target margin that defeats post-hoc uniform sharpening (Corollary 1.1).

| | Refreshed Layers | Next-Hop Repair ( \%,\,N{=}97 ) | 9-Head Diagnostics |
| KV Replacement ( 0.23\% Rows) | Early ( <L_{\mathrm{split} } ) | Late ( \geq L_{\mathrm{split} } ) | Pooled | 8\mathrm{B}/14\mathrm{B}/32\mathrm{B}/24\mathrm{B} | Margin | Target Attn |
| Static Read-Once (Vanilla) | Static KV | Static KV | 0.0\% | 0.0/0.0/0.0/0.0 | -1.82 | 14.3\% |
| All-Layer Sparse K{+}V | Updated K{+}V | Updated K{+}V | \mathbf{86.6\%^{**} } | \mathbf{80.0}/\mathbf{80.0}/\mathbf{90.9}/\mathbf{96.0} | \mathbf{+2.29} | \mathbf{64.9\%} |
| Late-Layer KV Only | Static KV | Updated K{+}V | 11.3\% | 0.0/0.0/45.5/4.0 | -4.61 | 7.2\% |
| Early-Layer KV Only | Updated K{+}V | Static KV | 23.7\% | 8.0/4.0/63.6/24.0 | -2.90 | 11.2\% |
| Early K{+}V + Late K (Static V ) | Updated K{+}V | Updated K, Static V | 50.5\% | 32.0/60.0/9.1^{\dagger}/96.0 | -0.35 | 34.0\% |

> Table 2: Single-question causal KV replacement matrix on N{=}97 frozen hop-2+ misreads ( G{=}47 tables; 0.23\% of rows updated). All-layer K{+}V repairs 86.6\%, whereas single-half and static- V ablations degrade sharply or poison deep cascades.

###### Corollary 1.1 (Negative-Margin Sharpening Barrier).

Consider uniform post-hoc rescaling s_{i}\mapsto\beta s_{i} ( \beta\geq 1 ) on static scores, yielding target attention p_{r^{*} }(\beta).

- (i) Post-hoc iso-length invariance. On equal-length controls, prompt length L and matched-offset causal length t stay fixed, so any length-only schedule \beta=f(L) or f(t) —such as fixed-score YaRN (Peng et al., 2024) or post-hoc SSMax ( \propto\log t; Nakanishi, 2025)—acts identically on m_{0} and m_{1}, ignoring the added distractor rows.
- (ii) Negative-margin collapse. Let \Delta_{m} be the logit margin between the peak token in r^{*} and the highest-scoring non-target distractor token. Whenever \Delta_{m}<0, every \beta\geq 1 obeys \frac{p_{r^{*} }(\beta)}{1-p_{r^{*} }(\beta)}\leq|r^{*}|\,e^{-\beta|\Delta_{m}|}\xrightarrow{\beta\to\infty}0. (3) Thus the bound decays strictly monotonically and drives p_{r^{*} }(\beta)\to 0 exponentially; Section B.4 further shows p_{r^{*} }(\beta)<1/2 for all \beta\geq 1 whenever A_{r^{*} } also trails that peak distractor token logit.

Uniform sharpening amplifies whichever token leads: moderate \beta can transiently clear weak tail noise, but once a distractor leads ( \Delta_{m}<0 ), larger \beta drives target attention to zero by Equation 3 (non-monotonicity example in Section B.4). This barrier applies to fixed-score scaling rather than training-time geometry changes: escaping a negative margin requires updating the underlying query–key scores, not rescaling frozen logits. Proofs and extensions appear in Appendix B.

### 4.2 Empirical Validation Across Architectures

#### Long-tail dilution outweighs the worst rival (Figure 2a).

On GraphWalks ( 60{\to}2{,}000 ), nine-head attribution puts tail loss at 4.7\times – 11.3\times the top rival across all four primary models, and diffuse dilution already dominates at 1{,}000. At 1{,}000, bundling added rows inflates peak blame across all six non-Gemma-4 models by Theorem 1(1), while Gemma-4 shows pure-tail dilution. Linking attention dilution back to end-to-end errors, GraphWalks tail mass tracks 2Wiki hop-2+ lookup misreads across all 13 model-scale tiers (Pearson r{=}0.80, p{<}10^{-3}; Section B.5).

#### Score spread predicts concentration across architectures (Figure 2b).

On GraphWalks over nine models in four families, tail log-odds grow linearly with \ln m across tested scales ( R^{2}{=}0.89 – 0.999 ), while audited raw distractor log-partitions closely match normality with negligible skew and excess kurtosis. At finite m{=}1{,}000, the \kappa{=}1 boundary rounds smoothly and is captured by our zero-parameter finite- n Gaussian model ( r{=}0.96, \mathrm{MAE}{=}5.4\,\text{pp} ). Extrapolating empirical spread \hat{\sigma}_{A} from 60 rows still predicts 1{,}000 -row concentration across all nine models ( r{=}0.94 ), with sharp-end residuals tracing to tail kurtosis (Section B.5). Even in our sharpest model, Qwen3-32B at \hat{\kappa}_{1\mathrm{k} }{=}1.070, the top rival captures only 33.3\% of total distractor mass, leaving two-thirds of the competing weight spread across the remaining diffuse background tail.

#### Nine-head margin predicts repair (Figure 2c).

Across the N{=}97 hop-2+ static-KV failures in Section 5, 84.5\% sit at a negative nine-head mean margin \bar{\Delta}_{m} —with most individual heads likewise negative—inside Corollary 1.1’s collapse regime. Direct \beta -sharpening confirms this barrier: uniform rescaling peaks weakly at 21.6\% repair before collapsing to 7.2\% at \beta{=}8 as stronger sharpening locks onto the leading distractor. Rescaling only the nine retrieval heads exposes the sign boundary, stalling near one-tenth on negative margins while rescuing half of positive-margin branches; closed-form sharpened attention shows the same sign split (Section C.5). Because static scores cannot reverse negative margins, repair must change the scores themselves: across all N{=}776 KV-edit continuations in Section 5, the nine-head retrieval margin cleanly separates repaired from failed readouts around zero ( \mathrm{AUROC}{=}0.976; Appendices B and C).

## 5 Sparse KV Refresh

> Figure 3: Sparse K{+}V sufficiency, locality, and cross-layer co-alignment. (a) Repair on N{=}97 misreads (dashed: full refresh) and (b) rollback on N{=}89 repaired branches reverting mentioned vs. random rows (both: 95\% cluster CIs). (c) Logit waterfall from Equation 4: key q_{\mathrm{stat} }{\cdot}\Delta k or query \Delta q{\cdot}k_{\mathrm{stat} } alone hurts; joint \Delta q{\cdot}\Delta k drives net gain (points: models; Section B.6).

### 5.1 Mid-Generation Refresh and Online Sparsity

Because Corollary 1.1 rules out uniform sharpening under negative static margins, we next probe full stateful refresh: every 128 tokens on Qwen3 and at step boundaries on Magistral-24B (Section C.4), we prepend the partial trace, re-encode the table, and discard the copy at zero cache growth. On the 12 held-out tables (Qwen3-8B at 1{,}000 rows, 76.0\% baseline), full stateful refresh lifts four-model accuracy from 79.2\% to 94.5\% and cuts hop-2+ misreads from 6.91\% to 1.08\%. Across the 24 -table Qwen3-8B suite, it also beats stateless refresh using only the question ( 98.4\% vs. 83.9\% ) and cuts truncation from 15.1\% to 1.6\%, ruling out question visibility alone.

To test whether full-table KV updates are necessary, we next restrict online writeback to rows matched by entity mention in the trace. Updating just those 0.35\% of rows (leaving the rest static) lifts every model ( 84.1\% pooled) and rescues 56 failures—nearly matching full refresh’s 66 —yet also breaks 37 previously solved items. That such sparse updates both rescue failures and break solved items points to cross-layer subspace mismatch in hybrid caches, isolated next via causal surgery (Appendix C).

### 5.2 The 0.23% Cross-Layer K{+}V Channel

To isolate the repair channel without trigger lag, we freeze N{=}97 hop-2+ misreads across all four models over G{=}47 tables at the failing lookup token, immediately before the wrong entity is emitted. Conditioned on that partial trace, we re-encode the table, overwrite only the entity-matched rows (mean 2.56, or 0.23\%; >99.7\% static), and RoPE-rotate keys back to original indices (Su et al., 2024) at zero cache growth. Finally, we replay the reasoning prefix through this hybrid cache to update the query state and decode the next entity, summarized in Table 2 and Figure 3.

#### Sufficiency, locality, and zero cache growth (Table 2, Figure 3a,b).

Refreshing all-layer K{+}V on the mentioned rows ( 0.23\% ) repairs 86.6\% of misreads ( 94.4\% of full refresh), matching a prepended-trace baseline adapted from Trace as State (Zou & Tang, 2026) at zero cache growth. Both K and V are required—either alone fails (Figure 3a)—and repair is local: reverting mentioned rows inside full refresh destroys 67.4\% of repairs vs. 0.75\% for random rows. Query-aware selection fails on frozen keys. Static-KV masking—a Quest-style proxy (Tang et al., 2024) keeping top- 1.5\% retrieval-head rows without rewriting K{+}V —retains the leading rival and repairs 16.5\% ( 32.0\% with replay), far below rewriting at 82.5\% (Section 6.2). Even oracle removal of all unmentioned rows reaches only 72.2\%, still well behind fresh K{+}V (Section C.5).

#### Joint cross-layer query–key co-alignment (Table 2 Rows 3–4, Figure 3c).

Early and late layers are not independently sufficient. Splitting each model at its earliest calibrated retrieval-head layer L_{\mathrm{split} }, neither early-only ( 23.7\% ) nor late-only ( 11.3\% ) suffices: early updates rotate queries while late updates rotate keys, so either alone breaks alignment. At the refreshed peak target token, write \Delta q\triangleq q_{K+V}-q_{\mathrm{stat} } and \Delta k\triangleq k_{\mathrm{fresh} }-k_{\mathrm{stat} } for the retrieval-query and scaled post-RoPE key shifts. Over all N{=}97 branches, the +1.87 -nat logit gain obeys

| | | \displaystyle q_{K+V}\!\cdot\!k_{\mathrm{fresh} }-q_{\mathrm{stat} }\!\cdot\!k_{\mathrm{stat} }= | | (4) |
| | | \displaystyle\underbrace{q_{\mathrm{stat} }\!\cdot\!\Delta k}_{-4.15\,(\text{key shift})}+\underbrace{\Delta q\!\cdot\!k_{\mathrm{stat} }}_{-4.33\,(\text{query shift})} | |
| | | \displaystyle+\underbrace{\Delta q\!\cdot\!\Delta k}_{\mathclap{\mathbf{+10.35}\,(\text{co-alignment})} }. | |

Isolated key or query shifts misalign subspaces, whereas joint cross-layer rotation locks them onto a shared subspace, driving positive synergy in every model ( +7.20 to +12.34 nats). A shift-invariant nine-head margin interaction confirms this synergy ( +9.09 nats; Section B.6). Repair thus requires cross-layer Q/K-composition (Elhage et al., 2021), explaining how shifted queries over unrefreshed keys destabilize mixed caches (Section 5.1).

> Figure 4: Prose transfer and online patching limits (ShortKV). (a) Wikipedia prose ( 20\to 320 passages, N{=}320, G{=}80; full-set bars; EM and diverse split in Section D.1). (b) MuSiQue surgery ( N{=}52, 95\% Wilson CIs; rollback in Section D.3). (c) Online ShortKV on tables ( N{=}384 ) and Qwen3-8B compute frontier ( N{=}96; broken Y-axis \geq 70\%, 306.4 -TFLOP prefill; Appendix E).

#### Why query rotation requires an active reasoning span.

Overwriting mentioned rows without replay ( w{=}1 ) collapses repair to 3.1\% (none on Qwen3; 6.2\% even under full refresh). Decomposing \Delta q shows why: single-token propagation yields only +0.35 nats of the full synergy, while the rest builds across prior reasoning tokens. Extending trailing replay to w{=}64 lifts pooled repair to 50.5\% —already 92.0\% on compact-trace Magistral-24B—at a small fraction of full replay cost. Stratifying trailing replay windows on repairable branches reveals a sharp hop-onset step: repair is 4.7\% when w misses the bridge’s last mention and 24.9\% when short of its first, jumping to 93.9\% once w covers onset, nearly restoring full-replay query alignment (Section C.3). Retroactive patching thus requires suffix replay, while native refresh can trigger directly at hop onset.

#### Frozen late values reveal depth-dependent poisoning (Table 2 Row 5).

Updating early K{+}V and late K while freezing late V recovers 96.0\% on Magistral-24B and 60.0\% on Qwen3-14B, showing static late values retain answers. Yet repair weakens on Qwen3-8B and plunges 54.5\,\text{pp} below early-only to 9.1\% on the deepest 64 -layer Qwen3-32B. Larger key rotation on Qwen3 ( 46.4^{\circ} – 48.0^{\circ} vs. 29.8^{\circ} on Magistral-24B) tracks this split: refreshed late keys match queries at L_{\mathrm{split} }, yet feed off-manifold static values to deeper heads (Sections C.2 and C.3), requiring paired K{+}V.

## 6 Prose Transfer and Patching Limits

Do static-KV dilution and sparse K{+}V repair hold in natural prose, and what limits regex-free patching? We test transfer on Wikipedia prose and non-templated MuSiQue, then probe training-free online routing.

### 6.1 Free-Text Prose and General-Domain Transfer

Natural prose reproduces the static-KV bottleneck without tables (Figure 4a). Expanding Wikipedia prompts from 20 to 320 disjoint passages cuts pooled accuracy from 92.5\% to 57.5\%, mirroring strict SQuAD EM drops (Rajpurkar et al., 2016) and lengthening solved Qwen3 traces while Magistral-24B stays flat. Stateful refresh lifts accuracy to 85.3\% ( +11.3\,\text{pp} over stateless); on Qwen3-8B/Qwen3-14B, repeated stateless re-encoding yields no extra gain, trailing stateful refresh by 10.0 – 25.0\,\text{pp}. On Magistral-24B, stateful refresh restores full-set hop-3 retrieval to its 20 -passage ceiling ( 83.8\%\to 98.8\% ), though overall accuracy barely moves due to off-by-one counting errors on repeated-relation templates (rising 63.0\%\to 77.8\% on the 54 diverse chains; Section D.1).

Sparse K{+}V repair also transfers beyond templated chains to non-templated MuSiQue reading comprehension (Trivedi et al., 2022) in Figure 4b. On Qwen3-8B/Qwen3-14B hop failures, refreshing only the mentioned paragraphs recovers nearly two-thirds of full refresh’s 51.9\% ceiling, driven by +2.23 nats of bilinear synergy. Rollback inside full refresh destroys 66.7\% vs. 14.8\% for random sets (Sections D.2 and D.3).

### 6.2 Zero-Regex Routing and Patching Limits

Free-text deployment cannot rely on entity regexes to pick which context to refresh, yet static retrieval heads retain a strong routing signal. ShortKV (Table E.1, Table E.1) operationalizes this signal without task tuning: it scores candidate units over the trailing 32 tokens via the nine frozen GraphWalks heads, re-encodes the prompt header, partial trace, and top-scoring units in a compact buffer, writes K{+}V back at original RoPE indices, and replays the suffix. Transferred zero-shot to MuSiQue, those frozen heads locate the gold paragraph at 5.8\times the top- 3 rate of uncalibrated upper-half heads and deliver 2.3\times higher next-hop repair (Figure 4b). Offline on our table failures, the same heads rank the target row in the top 1.5\% on nearly all cases and lift compact-buffer K{+}V repair to 82.5\% versus 48.5\% for uncalibrated heads.

As a four-model online diagnostic probe (Figure 4c), ShortKV significantly halves hop-2+ lookup misreads and length-cap truncations (both p_{\mathrm{Holm} }{=}0.012 ), while periodic-trigger regressions mute pooled accuracy gains ( 79.2\%\to 83.1\%, p{=}0.065 ). On Qwen3-8B, this external wrapper runs 3.1\times cheaper than full refresh, yet remains Pareto-dominated by static majority voting (Maj@4; Wang et al., 2023) in both accuracy and forward compute (Figure 4c, right). However, extra sampling hits a frozen-cache ceiling because every independent rollout attends over the same stale prefill keys: 7/96 items are 0/16 blind spots capping Oracle Pass@16 at 92.7\%, whereas single-rollout stateful refresh cures 6/7 to reach 97.9\% overall, while zero-regex ShortKV already unlocks 5/7 of those zero-hit items (Section E.2).

Two barriers from Section 5 cap external patching. First, periodic polling causes over-triggering and mixed-cache mismatch per Equation 4, rescuing 51 failures while breaking 36 solved items. Second, retroactive suffix replay rivals or exceeds re-encoding the compact buffer itself across Qwen3 (Figure 4c; Appendix E), pointing toward native in-loop refresh at hop onset.

## 7 Related Work

#### Long-context interference and test-time reasoning.

Prior work links long-context decay to position (Liu et al., 2024), hard distractors and multi-hop tracing (Hsieh et al., 2024), and non-literal lookup (Modarressi et al., 2025). Du et al. (2025) show pure-length reasoning decay despite intact verbatim retrieval, while Liu (2026) shows on single-hop lookup that neutral filler is nearly lossless whereas same-key conflicts drive context rot. In reasoning models, distractors trigger inverse test-time scaling—countered by rationale-aware RL, not KV repair (Lee et al., 2026)—and shorten traces (Rodionov et al., 2026), distinct from general overthinking (Chen et al., 2025; Wang et al., 2025). Extending Liu (2026) to matched-length multi-hop reasoning, we isolate candidate count, separate trace-length shifts from shared KV decay, and localize the channel via causal surgery.

#### Softmax dispersion and attention scaling.

Veličković et al. (2025) prove universal asymptotic \Theta(1/n) softmax dispersion and propose entropy-adaptive scaling, Bansal et al. (2026) formalize static-attention score dilution and thinking saturation, and Wu et al. (2025) identify sparse retrieval heads. Length schedules like YaRN (Peng et al., 2024) and SSMax (Nakanishi, 2025) rescale logits by length, while DySCO (Ye et al., 2026) selects top- p tokens via retrieval heads with a uniform +\log\beta bias. Theorem 1 derives an asymptotic score-spread law (validated at finite n ) separating tail dilution from peak distraction. Corollary 1.1 shows length schedules fail at equal length and uniform sharpening collapses target mass when \Delta_{m}<0, so uniform frozen-KV boosting preserves negative margins among co-selected rivals without sparse K{+}V refresh (Sections 4 and 5).

#### Rereading, KV composition, and stateful memory.

Prefill rereading strengthens question/prompt encoding (Xu et al., 2024; Leviathan et al., 2025) without updating bridge keys, while iterative RAG (Trivedi et al., 2023; Jiang et al., 2023; Jin et al., 2025) re-queries external corpora in text rather than fixing in-window KV staleness. Trace as State (Zou & Tang, 2026) prepends first-pass traces before context on a fresh pass; we localize in-place repair to a 0.23\% cross-layer K{+}V channel through Q/K-composition (Elhage et al., 2021), an in-context counterpart to layer-depth bottlenecks (Biran et al., 2024). Static eviction (Li et al., 2024), query-aware selection (Tang et al., 2024; Yuan et al., 2025), and trained memory reselection/pooling (PReM; Yu et al., 2026) leave context KV unrewritten, whereas Guan et al. (2026) undo sparse-attention drift. Dynamic prefill recomputation (CacheBlend; Yao et al., 2025) and composable KV caches (Li, 2026) target prefill equivalence rather than decode-time refresh; LUMEN (de Jong et al., 2023) fine-tunes encoder–decoder weights, while qTTT (Bansal et al., 2026) freezes KV and updates query weights via test-time gradients. Our co-alignment constraints thus link looped models (Giannou et al., 2023; Xie et al., 2026) and fast-weight memory (Sun et al., 2025; Behrouz et al., 2025) to native sparse K{+}V rewriting during long-chain inference rather than static caching.

## 8 Conclusion and Limitations

Thinking longer cannot fix a memory that was only read once. Across equal-length controls, scaling theory, and sparse KV surgery, multi-hop reasoning degrades with candidate count rather than length, as stale distractors dilute attention and frozen keys misalign with mid-chain queries across tables and prose. Extra sampling still stalls on frozen-cache blind spots that single-rollout refresh cures beyond Oracle Pass@16 (Section 6.2).

Our masking, layer-split, and replay ablations expose a sharp constraint: query-aware selection cannot rescue frozen keys; updating one layer half, or only keys or values, breaks cross-layer alignment; and zero-replay overwrites fail since alignment builds across the active span. External wrappers therefore trade trigger lag against retroactive replay cost, pointing toward native in-loop sparse K{+}V refresh triggered directly at hop onset during long-chain decoding—avoiding both penalties at bounded cache size.

#### Limitations.

- (1) Model scope and external wrapper limits. Causal surgery covers four dense 8\text{B} – 32\text{B} models across two families, while scaling spans nine models across four; extending interventions to larger or alternative architectures and replacing our diagnostic external ShortKV wrapper with native in-loop refresh remain future work (Sections 6.2 and E.2).
- (2) Prose scaling controls. Equal-length, target-pinned controls cover our relation-table suite, whereas free-text Wikipedia prose scales passage count naturally; stateful vs. stateless refresh is compared at identical 320 -passage length (Section D.1).
- (3) General-domain scope. Non-templated MuSiQue surgery evaluates two Qwen3 scales; full KV refresh alone repairs 51.9\% of hop failures, establishing cache staleness as a major though not sole error source alongside non-KV reasoning errors (Section D.3).

## Impact Statement

This paper diagnoses an architectural and mechanistic bottleneck in long-context multi-hop reasoning across open-weight language models using public academic benchmarks. Our findings clarify why scaling test-time reasoning alone does not eliminate static-cache lookup errors and motivate more factual, compute-efficient memory designs for future models. Because all experiments analyze existing checkpoints on public datasets without releasing new capabilities or sensitive data, we do not anticipate negative societal or dual-use risks beyond standard considerations for language model deployment.

## AI Disclosure Statement

Generative AI tools were used as coding, literature-search, consistency-checking, and copy-editing assistants. All research ideas, mathematical proofs, experimental runs, numerical analyses, primary-source citations, and claims were conceived and independently verified by the authors against raw logs and original sources; the reasoning models studied are evaluated solely as open-weight experimental subjects under deterministic, non-LLM scoring pipelines.
