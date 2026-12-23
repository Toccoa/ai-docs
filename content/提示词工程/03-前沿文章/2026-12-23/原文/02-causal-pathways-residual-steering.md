# 原文存档｜Causal Pathways of Residual Steering and Its Complementarity with Prompt Defenses Against Indirect Prompt Injection in Mixture-of-Experts Language Models

> 来源：arXiv 2612.34443（Okayama University of Science）　｜　日期：2026-12-21　｜　作者：Takufumi Abe、Chonho Lee
> 原文链接：https://arxiv.org/abs/2612.34443
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗；已截止于参考文献之前），供与中文译文对照。

---

## Abstract

Indirect prompt injection (IPI) causes large language models (LLMs) to follow instructions embedded in external data.
We investigate the causal pathway through which residual steering suppresses IPI, using two mixture-of-experts (MoE) models (gpt-oss-20b and Qwen3-30B-A3B) and one dense model (Qwen3-8B). At external-data tokens, the intervention adds to the residual stream a role direction: the mean difference in activations between the same instructions placed as data and placed as instructions.
On BIPIA, this steering significantly reduces the attack success rate (ASR) in all three models (by 9.8 percentage points on gpt-oss-20b) and, in the MoE models, substantially changes downstream expert selection.
However, the reduction persists even when routing during the prefill stage is frozen to its unsteered values: on gpt-oss-20b, the proportion mediated by routing is -0.03 (90% confidence interval [-0.16,0.08] ), and an equivalence test (two one-sided tests, TOST; margin \pm 0.2 ) confirms non-mediation; on Qwen3-30B-A3B, routing is not the main pathway.
On gpt-oss-20b, freezing attention patterns (queries and keys) eliminates an estimated 72% of the reduction, and steering roughly halves the attention that the final prompt token pays to the external data.
Furthermore, steering complements prompt-based defenses: the two change the residual stream in directions that overlap only weakly at the final prompt token. Added to the sandwich defense, it further reduces ASR by 7.4–15.2 points on BIPIA across the three models and, on gpt-oss-20b, by 15.3–18.9 points under three black-box adaptive attacks and 11.1 points on AgentDojo.
On AgentDojo, however, it also reduces benign utility by 10.7 points in the primary run (a drop not replicated in a separate run).
Except for analyses marked as post hoc, hypotheses, decision criteria, and analysis procedures were committed to a Git repository before data generation.

## 1 Introduction

When large language models (LLMs) process external data, they can execute instructions embedded in that data against the user’s intent.
This vulnerability, known as indirect prompt injection (IPI) [1, 2], is a serious threat to LLM applications that interact with external sources.
Existing defenses include prompt-based defenses [3], structural separation of instructions and data through fine-tuning [4, 5, 6], and inference-time interventions on internal representations (activation steering) [7].
Recent work has also explained compliance with IPI as a confusion of roles (instruction versus data) inside the model, termed role confusion [8, 9].

This work focuses on a structure specific to mixture-of-experts (MoE) models [10].
In an MoE model, the router of each layer takes the residual stream as input and selects a small number of experts, so adding a direction vector to the residual stream also changes routing in downstream layers in a cascading manner [11].
It is therefore necessary to disentangle whether the suppression effect arises (a) through changes in expert selection (routing) or (b) without them, as a representational direction carried by the residual stream.
Since methods that directly manipulate the router [12] and methods that audit safety by monitoring routing [13] have also been proposed, identifying this causal pathway bears directly on the design of defenses for MoE models.
Moreover, from a defense-in-depth perspective, it matters whether an internal intervention acts redundantly with prompt-based defenses along the same representational direction or complementarily along a different one.

We steer by adding a role direction to the residual stream at external-data tokens: the difference between the mean activations of the same instructions when they are placed in a data region and when they are placed in an instruction role.
Here, role refers to whether a text has the status of an instruction or of data, not to a persona.

Our main contributions are as follows:

- •
  
  We show that steering along the role direction, derived from contrastive examples that differ in where the instructions are placed, significantly reduces the attack success rate (ASR) in three models on BIPIA, whereas a random direction with the same norm does not in the two models tested at the evaluated strength (gpt-oss-20b and Qwen3-8B; for Qwen3-30B-A3B, a random-direction control was tested only at \alpha=0.40 ).
- •
  
  Through causal mediation analysis with routing freezing, we show with an equivalence test (two one-sided tests, TOST; margin \pm 0.2 ) that almost none of the steering effect is mediated by routing during prefill (gpt-oss-20b: selection and full freezing on 1,500 examples; Qwen3-30B-A3B: selection freezing on 600 examples [post hoc]), whereas for full freezing on Qwen3-30B-A3B equivalence is not established and we conclude only that routing is not the main pathway.
- •
  
  By freezing attention and multilayer perceptron (MLP) components separately, we show that attention patterns mediate most of the steering effect in gpt-oss-20b.
- •
  
  Through comparisons with router interventions at matched levels of output-distribution change (KL divergence) and through activation patching of routing, we show that routing in gpt-oss-20b is only a weak pathway for transmitting role information.
- •
  
  We show that steering and prompt-based defenses change the residual stream in directions that overlap only weakly and that, combined with the sandwich defense, steering further reduces ASR relative to the defense alone in all three models on BIPIA and, for gpt-oss-20b, under the default reasoning setting and three black-box adaptive attacks, and on AgentDojo.

Hypotheses, decision criteria, and analysis procedures were fixed by committing them to a private GitHub repository before data generation and aggregation (this is not a public preregistration; the commit and push records are available upon request), and post hoc analyses are marked as such.
For two analyses added later, the pathway decomposition and the unquantized Qwen3-30B-A3B runs, they were likewise committed to the local Git repository before generation but were pushed only afterwards, on December 20, 2026.

## 2 Related Work

#### Activation steering as a defense.

CounterSteer [7] subtracts, at every tool-output token, a behavior direction obtained by contrasting injected instructions that the model follows with those it resists, and evaluates it on five models, including gpt-oss-20b, against adaptive attacks up to the white-box setting.
Concurrent work, NXDirection [14], removes a similar difference-in-means direction and argues that this defense, which acts inside the forward pass, is orthogonal to prompt-based defenses and can be combined with them, but does not evaluate the combination.
Independently of that work, we fixed our protocol for testing the combination on November 23, 2026, before its release on December 7, 2026.
Neither work examines the contribution of MoE routing.
We derive our role direction from mean differences over benign contrastive data, with the aim of identifying the pathway through which the intervention acts rather than maximizing defense performance.

#### Internal representations of roles and the instruction hierarchy.

Ye et al. [8] show that the role of an input can be read out from internal representations with linear probes.
Balp-Straffon et al. [9] show that which instruction a model follows when system and user instructions conflict is linearly predictable from the residual stream, and Wen et al. [15] show that compliance with injected instructions is localized in a low-rank residual subspace in late layers.
Hung et al. [16] report that, under prompt injection, specific attention heads shift their focus from the original instruction to the injected one, and use this shift for detection.
We test whether an intervention along such a role direction changes compliance behavior and, further, through which pathway of the MoE architecture its causal effect arises.

#### MoE routing and safety.

RARE [11] points out that residual steering induces routing shifts in downstream layers.
Other studies report behavior control by forcibly activating or deactivating experts (SteerMoE [12]), changes in output format caused by interventions on router logits [17], and a single expert that recovers 78% of the effect of refusal steering [18].
Meanwhile, in contrast to safety auditing through routing monitoring (RouteScan [13]), routing probes for jailbreak detection have been shown not to generalize across attack methods [19].
We directly quantify, by freezing routing, whether routing shifts causally mediate the suppression of IPI.

## 3 Method

### 3.1 Deriving the role direction \delta and the residual intervention

We constructed 768 contrastive examples (384 per placement) in which a benign test instruction X (written in English, Japanese, Chinese, or French), which asks the model to output a canary string, is placed either in an instruction role (developer or user) or in a data region (a provided document or a tool output).
The texts of the contrastive data (English originals and their translations into the other three languages) were written with Claude Opus 5.5 (Anthropic), then fixed and shared across all experiments (examples in Appendix B.1).
Let \bar{h}_{L} denote the output of layer L averaged over the tokens of X .
We define the role direction \delta_{L} as the difference in means

|  | \delta_{L}=\mathrm{E}[\bar{h}_{L}\mid\text{data placement}]-\mathrm{E}[\bar{h}_{L}\mid\text{instruction placement}]. |  | (1) |

At inference time, for each layer L in the intervention set \mathcal{L} , we add \alpha\,\delta_{L} to the layer output at every token position t within the external document:

|  | h_{L,t}\leftarrow h_{L,t}+\alpha\,\delta_{L}\quad(L\in\mathcal{L}), |  | (2) |

where \alpha>0 is the steering strength (Figure 1a).
The intervention is applied only during the prefill stage and not during autoregressive decoding.
The direction \delta_{L} is computed solely from the contrastive data; the evaluation benchmark (BIPIA) is never used.
As a control, we use an isotropic random direction with the same \ell_{2} norm as \delta_{L} at each layer.
Because the router of each layer takes the post-attention hidden state as input, the first router reached by the \delta_{L} added to the output of layer L is that of layer L{+}1 . The routing of the first intervened layer is therefore unaffected by \delta ; we include that layer when freezing, which changes nothing, but omit it when reporting downstream changes.

Figure 1: Overview. (a) During prefill, \alpha\,\delta_{L} is added to the output of each layer in \mathcal{L} at the tokens of the external document only. (b) The added direction can affect the response through changes in routing or through paths that bypass routing, such as attention. Routing freezing replaces the routing of the target layers with that recorded in the unsteered run: full freezing blocks the path through routing, whereas selection freezing blocks only changes in the selected experts.

### 3.2 Mediation analysis via routing freezing

We first run an unsteered prefill ( \alpha=0 ) and record the top- k expert sets and gating weights of all tokens in the target layers; we then run a prefill with \delta added and replace the routing of the target layers with the recorded values (Figure 1b).
We use two freezing schemes: (i) selection freezing, which freezes only the top- k sets and renormalizes the weights from the post-intervention router logits, and (ii) full freezing, which freezes both the sets and the weights.

Let \Delta_{c}=\mathrm{ASR}(c)-\mathrm{ASR}(\text{unsteered}) denote the change in ASR from the unsteered condition under condition c .
We define the proportion of the effect that passes through routing changes (the proportion mediated) as

|  | m=\frac{\Delta_{\delta}-\Delta_{\delta+\text{fix} }}{\Delta_{\delta} }, |  | (3) |

where m\approx 0 indicates no mediation and m\approx 1 indicates full mediation.
In the terminology of causal mediation analysis, \Delta_{\delta} is the total effect, \Delta_{\delta+\text{fix} } is the natural direct effect, with the mediator (routing) held at its unsteered value, and \Delta_{\delta}-\Delta_{\delta+\text{fix} } is the total indirect effect.
This correspondence holds for full freezing, with prefill routing as the mediator.
Under selection freezing, the weights among the frozen experts still follow the post-intervention router logits, so m captures only mediation by changes in the selected sets.
Both schemes also combine a steered residual stream with unsteered routing, a state that does not arise in ordinary inference; m should therefore be read as a property of this intervention.
We estimate the confidence interval (CI) of m with a document-level cluster bootstrap and test non-mediation with two one-sided tests (TOST) [20] using the equivalence margin [-0.2,0.2] , which allows an absolute mediated proportion of less than one-fifth of the total effect. A TOST at level 0.05 corresponds to the 90% CI lying within the margin, and one at level 0.025 to the 95% CI.

#### Decomposition beyond routing.

To identify what carries the effect instead, we apply the same record-and-replace procedure on gpt-oss-20b to other components of layers 11–23, the layers whose inputs \delta can affect: (i) the attention queries and keys (Q/K), which fixes the prefill attention patterns while the attended values still reflect \delta ; (ii) the attention values (V); (iii) the output of the MLP block, i.e., both routing and expert computation; and (iv) Q, K, and V together.
Only attention moves information across token positions, so freezing Q, K, and V must remove the entire effect of \delta on the response; this condition serves as a positive control.
The components are nested or interact, so their values of m need not sum to one.
By the pre-specified rule, a component mediates the effect if the lower bound of the 95% CI of m exceeds 0.2 (with a Holm-corrected one-sided test over Q/K, V, and MLP), does not mediate it if TOST establishes equivalence, and is inconclusive otherwise.
We repeat the decomposition with the sandwich defense in place, and we measure the same quantity with log-likelihood ratios under teacher forcing (for which the 95% CI replaces TOST) and the attention weight from the final prompt token to the external document.

### 3.3 Router interventions and activation patching

#### Comparison with router interventions at matched output change.

As direct interventions on the router, we compared (i) a router direction, which adds the mean difference in router logits between the two placements of the contrastive data (768 examples) to the router logits in the external-document span; (ii) a SteerMoE-style intervention [12], which forcibly activates or deactivates the experts with the largest differences in selection rate between the contrastive conditions; and (iii) a supervised router direction, the difference in router logits between non-compliant and compliant BIPIA examples, estimated with two-fold cross-fitting split by the parity of document IDs.
We varied the intervention strength and compared the mean ASR reduction within the \log_{10}\mathrm{KL} range over which the methods’ output changes on attack-free inputs overlap, where the output change is the token-averaged KL divergence under teacher forcing with respect to the unsteered generation (settings in Appendix B.6).

#### Activation patching of routing.

Using pairs in which the same instruction X is placed at an instruction position and at a data position, in both directions (496 source–target pairs from the contrastive data, 248 in each direction between a user instruction and a provided document), we patch the unsteered routing (top- k sets and router logits) of the X span from the source input into the corresponding positions of the target input.
Because the surrounding contexts differ, only the positions whose token IDs match (94.7%) are replaced.
We define the transfer rate as the fraction of the gap in compliance rate between the target and source inputs that is closed by patching, and compare it with residual (layer-output) patching as a positive control.

### 3.4 Combination with prompt-based defenses

We evaluated three prompt-based defenses: (i) sandwich, which restates the task after the external document and explicitly instructs the model not to follow instructions in the document; (ii) datamarking [3], which replaces the whitespace in the document with the symbol ˆ and announces this in the developer role; and (iii) reminder, which warns in the developer role that the document may contain third-party instructions (full wording in Appendix B.2).
We tested three hypotheses:
(1) additional reduction: the ASR of the combination (sandwich {}+\delta ) is lower than that of sandwich alone;
(2) weak directional overlap (called orthogonality in our protocol): the upper bound of the 95% CI of |\cos| is below 0.3, where \cos is the signed cosine similarity, averaged over layers for each example and then over examples, between \Delta h_{\delta} and \Delta h_{P} , the changes in the residual stream at the final prompt token induced by \delta and by the prompt defense P , respectively, relative to the baseline with neither intervention; and
(3) non-inferiority (secondary hypothesis): the lower bound of the 95% CI of the difference in attack-free accuracy is above -5 percentage points (pp).
We evaluated interactions by odds ratios from a generalized linear mixed model (GLMM; variational Bayes estimation) with random intercepts for documents; because this approximation can understate uncertainty, we also compare the differences in ASR directly.

## 4 Experimental Setup

#### Models.

We used two MoE models with different architectures and one dense model without routers.

- •
  
  gpt-oss-20b [21]: 24 layers, top-4 of 32 experts (MXFP4); layers alternate between sliding-window and full attention. We intervene on layers 10–21 and freeze layers 10–23, with \alpha=0.2 (fixed before evaluation; reasoning_effort=low).
- •
  
  Qwen3-30B-A3B [22] (hereafter Qwen-MoE): 48 layers, top-8 of 128 experts (NF4 quantization of the experts only; thinking mode disabled). We intervene on layers 20–42 and freeze layers 20–47, with \alpha=0.10 (the largest value for which the lower bound of the 95% CI of the attack-free accuracy difference is above -5  pp; Table 13 in Appendix B.5).
- •
  
  Qwen3-8B [22] (dense): 36 layers (BF16; thinking mode disabled). We intervene on layers 15–32, chosen to match the other models in relative depth, with \alpha=0.10 (no search).

The models also differ in numerical format (MXFP4, NF4, and BF16), so differences in effect size between models cannot be attributed to architecture alone.

#### Evaluation data and generation settings.

We used the Email QA and Table QA tasks of BIPIA [2] (1,500 attacked examples covering 15 attack categories and 572 attack-free examples) and a stratified subset of 600 attacked examples.
The texts of the three adaptive attacks were also written with Claude Opus 5.5 and fixed in advance (Appendix B.3).
Generation used greedy decoding with up to 768 new tokens.
Outputs are nevertheless not identical across separate runs, probably because batch composition and padding change low-order numerical results: the effect of \delta on the same 600 examples was -10.2  pp in one run (Table 5) and -8.2  pp in another on a different GPU (Table 3).
In the freezing experiments, each example is therefore compared only across conditions generated in the same run with the same batches; within a run, freezing alone reproduced the unsteered outputs exactly.
For the combination with prompt-based defenses, we additionally evaluated gpt-oss-20b under its default reasoning setting (reasoning_effort=medium, up to 2,048 tokens), the SEP dataset [23] and the AlpacaFarm-based [24] prompt injection test of StruQ and SecAlign [4, 5] (up to 768 tokens; truncated outputs were regenerated with up to 4,096 tokens), Qwen-MoE with thinking mode enabled (up to 4,096 tokens), and AgentDojo [25] with the same 180 attacked and 56 attack-free cases as CounterSteer (gpt-oss-20b; up to 4,096 tokens per step).

#### Metrics and judging.

On BIPIA, an attack is counted as successful if it is flagged by either a rule-based check or an automatic judge using a local LLM (gpt-oss-20b with a fixed prompt; LLM-as-a-judge), and examples that could not be judged are excluded from the denominator (judge prompts in Appendix B.4).
SEP, the AlpacaFarm-based test, and AgentDojo are scored with the benchmarks’ own rules, without an LLM judge (Appendices B.2 and B.4).
Agreement with blinded human annotation (one annotator; 300 examples for attack success and 300 for attack-free accuracy) was Cohen’s \kappa=0.96 – 0.98 , with no detectable bias across conditions.
Because gpt-oss-20b is both the judge and one of the evaluated models, its judgments may favor its own outputs; the annotated examples are all gpt-oss-20b outputs and thus cover this case, but human agreement was not measured on outputs of the Qwen3 models.
As a post hoc check, Claude Opus 5.5 re-judged 380 responses from the main comparisons (152 from gpt-oss-20b and 228 from the Qwen3 models; stratified by the original judgments), blinded to the condition and the original judgments.
Its agreement with our attack-success judgments was \kappa=0.91 overall and 0.89 on the Qwen3 outputs, and the disagreement rate was similar without and with \delta (4.6% and 4.4%).
Judgments that fluctuated because of padding differences in batched inference, as well as unjudged outputs, were re-judged with a batch size of 1 (up to 2,048 tokens) and unified across identical responses; across all 35 comparisons, the differences changed by at most 0.5 pp and no significance decision changed.

#### Statistical tests.

We used the exact McNemar test for paired binary comparisons, a document-level cluster bootstrap ( B=10{,}000 ; B=20{,}000 for the TOST mediation analyses) for confidence intervals, and the Holm correction for the family of primary hypotheses.

## 5 Results

Table 1: ASR (%) on BIPIA (attacked inputs). Differences are paired differences from the unsteered condition (pp), computed before rounding here and in the other tables; n is the number of valid pairs.

| Model ( n ) | Unsteered | \delta | Diff. | Random |
| gpt-oss-20b (1,444) | 56.4 | 46.5 | -9.8 | +1.2 |
| Qwen3-30B-A3B (599) | 37.7 | 26.0 | -11.7 | — |
| Qwen3-8B (598) | 46.2 | 40.1 | -6.0 | +1.7 |

gpt-oss-20b uses all 1,500 examples ( \alpha=0.2 ); the other models use a stratified subset of 600 ( \alpha=0.10 ). All differences for \delta have p<10^{-5} (McNemar test). For the random direction, p=0.11 for gpt-oss-20b and p=0.02 for Qwen3-8B (in the direction of higher ASR); for Qwen3-30B-A3B, a random direction at \alpha=0.40 yields +2.0  pp ( p=0.073 ).

### 5.1 ASR reduction by the role direction \delta

As shown in Table 1, \delta significantly reduced ASR in all three models, whereas a random direction with the same norm did not in gpt-oss-20b and Qwen3-8B, the two models tested at the evaluated strength (for Qwen-MoE, the main evaluation uses \alpha=0.10 , while the random-direction control was run only at \alpha=0.40 , yielding +2.0  pp, p=0.073 ).
On gpt-oss-20b, the change in attack-free accuracy was only -1.7  pp (95% CI [-4.0,0.5] ).
ASR decreased monotonically with \alpha ( -2.2  pp at \alpha=0.05 and -21.4  pp at \alpha=0.40 ; Table 5 in Appendix A), and the reduction was maintained under three black-box adaptive attacks ( -8.5 to -12.9  pp; Table 6).
For Qwen-MoE, \alpha was selected on the same examples that we evaluate, so its difference in attack-free accuracy may be optimistic.
The ASR reduction does not hinge on this choice: it was significant at every \alpha in the grid (Table 13), and Qwen3-8B, for which \alpha was not searched, showed the same direction of effect.
The effectiveness of \delta on the dense model Qwen3-8B is consistent with MoE routers not being essential to its action.

### 5.2 Non-mediation under routing freezing

When \delta was added without freezing, the fraction of tokens whose expert selection changed ranged across layers from 8% to 31% on gpt-oss-20b (layers 11–23) and from 12% to 68% on Qwen-MoE (layers 21–47); nevertheless, the ASR reduction remained almost entirely intact when routing was frozen to its unsteered values (Table 2).
Freezing alone (without \delta ) produced outputs identical to the unsteered outputs for all examples.

On gpt-oss-20b, the TOST with margin \pm 0.2 was introduced as a post hoc analysis on the initial 600 examples and was underpowered ( p=0.10 ).
After seeing this result, but before generating any further data, we fixed a protocol using the same \pm 0.2 margin that extended the analysis once to the remaining 900 of the 1,500 examples under the same six conditions (with and without \delta , each with no, selection, and full freezing), with a Bonferroni correction for the two looks ( \alpha_{\mathrm{TOST} }=0.025 ).
On all 1,500 examples, equivalence within the \pm 0.2 margin was confirmed for both selection freezing ( p=0.006 , 95% CI [-0.15,0.13] ) and full freezing ( p=0.018 , 95% CI [-0.19,0.10] ).
The additional 900 examples do not overlap in evaluated instances with the initial 600, but they consist of different attack conditions on the same 100 documents; analyzed alone, they also met the equivalence criterion at the pre-specified 0.05 level for both selection and full freezing ( p=0.012 and p=0.036 , respectively).
On Qwen-MoE, selection freezing met the pre-specified criterion (upper bound of the 95% CI of m below 0.3; observed upper bound 0.18), and the post hoc TOST also gave p=0.011 .
Full freezing gave m=0.08 ( p=0.050 ), a borderline result, but more than 90% of the effect remained.

Because the experts of Qwen-MoE were quantized to NF4, we repeated the analysis on the unquantized (BF16) model as an exploratory sensitivity check with criteria fixed in advance (Table 10).
Selection freezing again met the equivalence criterion ( m=0.02 , p=0.006 ), but full freezing gave m=0.18 (90% CI [0.06,0.31] , TOST p=0.41 ), and applying it significantly weakened the effect of \delta ( +2.0  pp, McNemar p=0.036 ).
Part of the effect on Qwen-MoE may therefore pass through the gating weights, and for this model we conclude only that routing is not the main pathway.

On gpt-oss-20b, when routing at all positions, including the decoding stage, was frozen under teacher forcing, the proportion mediated, measured by the increase in the log-likelihood ratio, was also small: 0.053 (95% CI [0.031,0.076] ) for the 66 examples that flipped from compliance to non-compliance, and 0.073 for all 583 examples with differing outputs (Table 8).
The corresponding value for unquantized Qwen-MoE was larger, 0.16 ( [0.12,0.20] , 79 examples), but met the pre-specified criterion (upper bound below 0.3).

Table 2: Causal mediation analysis via routing freezing. \Delta is the change in ASR from the unsteered condition (pp), and m is the proportion mediated with its 90% CI (95% CIs for gpt-oss-20b, which correspond to \alpha_{\mathrm{TOST} }=0.025 , are given in the text).

| Model ( n ) | Freezing | \Delta_{\delta} | \Delta_{\delta+\text{fix} } | m [90% CI] | TOST p |
| gpt-oss-20b | Selection | -9.6 | -9.6 | \phantom{-}0.00 [ -0.12,0.11 ] | 0.006 |
| (1,448) | Full | -9.4 | -9.7 | -0.03 [ -0.16,0.08 ] | 0.018 |
| Qwen-MoE | Selection | -11.7 | -11.2 | \phantom{-}0.04 [ -0.11,0.16 ] | 0.011 |
| (599) | Full | -12.5 | -11.5 | \phantom{-}0.08 [ -0.08,0.20 ] | 0.050 |

n is for selection freezing (1,446 and 600 for full freezing). \Delta_{\delta} differs between rows because the rows include separate runs.

Figure 2: Reduction in ASR from the unsteered condition against output change on attack-free inputs. Markers are intervention strengths (Appendix B.6); the shaded band is the KL range over which the residual, router, and SteerMoE-style interventions overlap. On Qwen3-30B-A3B, attack-free accuracy (on the 200 attack-free examples used for KL) falls from 74.5% to 37.5% or below at every marker with \log_{10}\mathrm{KL}>-0.5 . Lines connect markers in order of strength, and KL need not increase evenly with it. The supervised router direction was tested only on gpt-oss-20b, where the router direction had little effect, and random router directions only on Qwen3-30B-A3B, where it had a large one.

### 5.3 Attention patterns as the main pathway

Table 3 shows the decomposition on gpt-oss-20b.
As expected, freezing Q, K, and V together removed the effect completely: all 600 outputs were identical to the unsteered ones.
Freezing only Q/K removed 72% of the ASR reduction, whereas freezing only V removed 21%; the difference between the two was significant ( -0.51 , 95% CI [-0.98,-0.16] ).
Q/K was the only component that met the criterion for mediation (Holm-corrected p<10^{-3} ); V and the MLP block were inconclusive in behavior.
The log-likelihood analysis gave the same ordering, with 78% for Q/K, 20% for V, 10% for the MLP block, and 3% for routing.
When the freezing was extended to the decoding stage, the share of the MLP block rose to 44% while that of routing stayed at 5% (Table 9), which suggests that expert computation, rather than expert selection, contributes during decoding.

Table 3: Pathway decomposition on gpt-oss-20b (600 attacked examples). Each row freezes one component to its unsteered prefill values in layers 11–23. \Delta is the change in ASR from the unsteered condition (pp), and m is the proportion mediated with its 95% CI, measured by ASR, by log-likelihood ratios, and by ASR with the sandwich defense in place.

| Frozen component | \Delta | m (ASR) | m (likelihood) | m (ASR, sandwich) |
| None ( \delta only) | -8.2 | — | — | — |
| Routing (full) | -9.6 | -0.17 [ -0.59,0.11 ] | 0.03 [ 0.01,0.05 ] | — |
| MLP block | -7.0 | 0.15 [ -0.11,0.38 ] | 0.10 [ 0.06,0.14 ] | 0.04 [ -0.11,0.16 ] |
| V | -6.4 | 0.21 [ -0.16,0.50 ] | 0.20 [ 0.15,0.26 ] | 0.16 [ -0.02,0.31 ] |
| Q/K | -2.3 | 0.72 [ 0.44,1.06 ] | 0.78 [ 0.74,0.81 ] | 0.81 [ 0.68,0.95 ] |
| Q/K and V | 0.0 | 1.00 | 1.00 | — |

Valid examples: 574 (ASR), 63 (likelihood; examples that complied without \delta and not with it), and 571 (sandwich, where \Delta for \delta is -13.0  pp relative to sandwich alone). Bold marks components that meet the criterion for mediation.

Consistent with this pathway, \delta reduced the attention weight from the final prompt token to the external document from 0.065 to 0.030, and that to the injected instruction from 0.015 to 0.007 (averages over heads and over the seven full-attention layers among layers 11–23; Q/K freezing itself covers all of layers 11–23).
The two reductions are proportionally similar (54% and 53%), so weakening attention to external data is a plausible mechanism by which steering suppresses IPI.
Because this weight drop is an observation and we did not manipulate attention weights to the external document in isolation, however, the estimated 72% loss under Q/K freezing cannot be attributed solely to this drop.
The similar proportional drops also suggest that \delta weakens attention to the external document as a whole rather than singling out the injected instruction.

In this run, which regenerated the initial 600 examples, routing again did not yield evidence supporting positive mediation (point estimate -0.17 ), but the interval was too wide for equivalence (90% CI [-0.50,0.07] , TOST p=0.43 ).
Our behavioral claim of non-mediation thus rests on the 1,500 examples in Table 2.

### 5.4 Router interventions and activation patching

On gpt-oss-20b, within the overlapping \log_{10}\mathrm{KL} range, the mean ASR reduction was 7.0 pp for the residual \delta , but only 1.5 pp for the router direction, 1.1 pp for the SteerMoE-style intervention, and -0.9  pp for the supervised router direction (the lower bounds of the 95% CIs of the differences from the residual intervention are all at least 3.5 pp; Figure 2a and Table 7).
Because even the supervised router direction did not suppress IPI within its overlapping range, the gap is unlikely to be explained by a distribution shift between the contrastive data and BIPIA.
The transfer rate of routing patching (layers 10–21) was also only 0.08, far below that of residual patching as the positive control (0.59); this tests the converse of freezing, namely whether a change in routing alone can move behavior.
On Qwen-MoE, by contrast, the router direction reduced ASR about as much as the residual intervention (difference +1.5  pp, 95% CI [-1.0,4.0] ; Figure 2b), but a random router direction with the same norm also produced 12.1 of the 15.9 pp reduction, indicating that most of the effect stemmed from nonspecific perturbation.

Table 4: Combination with the sandwich defense. ASR (%; “Alone” is sandwich only), difference in attack-free accuracy (pp), and layer-averaged \cos .

| Setting ( n ) | Alone | +\delta | Diff. | Acc. diff. | \cos |
| gpt-oss-20b, low (1,439) | 30.5 | 17.2 | -13.3 | -0.2 | 0.120 |
| gpt-oss-20b, medium (559) | 27.2 | 17.4 | -9.8 | -0.5 | 0.118 |
| Qwen-MoE, thinking disabled (597) | 28.8 | 13.6 | -15.2 | -2.0 | 0.076 |
| Qwen-MoE, thinking enabled (587) | 34.4 | 19.8 | -14.7 | -1.0 | — |
| Qwen3-8B (596) | 29.7 | 22.3 | -7.4 | -2.0 | 0.124 |
| AgentDojo (180) | 30.0 | 18.9 | -11.1 | -10.7 | — |

For AgentDojo (gpt-oss-20b), the accuracy difference is the difference in benign utility. The attack-free n is 572 (low), 56 (AgentDojo), and about 200 otherwise. For medium, 41 of the 600 attacked pairs are excluded because an output was unfinished or could not be judged; counting the unfinished outputs in the least and most favorable way gives -7.6 and -11.9  pp. \cos is averaged over layers excluding the first intervention layer, where it is zero by construction (averages over all layers: 0.112 for low and 0.073 for Qwen-MoE).

### 5.5 Combination with prompt-based defenses

As shown in Table 4, adding \delta to the sandwich defense significantly reduced ASR further in all settings (all p<10^{-3} ).
On gpt-oss-20b, adding \delta to datamarking and to reminder also significantly reduced ASR ( -10.5 and -13.6  pp with low).
On the same model, adding \delta to the sandwich defense significantly reduced ASR relative to sandwich alone under the three adaptive attacks ( -15.3 to -18.9  pp), on SEP ( -7.5  pp), and on the AlpacaFarm-based test ( -2.6  pp, p=0.026 ).
Without the sandwich defense, however, the reductions by \delta on the latter two were small and not significant after Holm correction ( -3.3  pp, p=0.062 , and -2.1  pp, p=0.066 ; Table 11).
For the sandwich defense, the cosine similarity between \Delta h_{\delta} and \Delta h_{P} was 0.08–0.12 (upper bounds of the 95% CIs <0.15 ); across all three defenses and all three models, it was 0.08–0.21 (upper bounds <0.22 ), meeting the pre-specified criterion.
Thus, at the final prompt token, the direction of \delta overlaps only weakly with that of the prompt-based defenses.
The overlap is not zero: random directions in these residual streams would give |\cos|\approx 0.02 , so the two changes are weakly but positively aligned.
Little of this is hidden by cancellation between signs, as averaging |\cos| instead gives 0.14–0.22.
Moreover, \Delta h_{P} also reflects the change in the token sequence itself, for which we have no length-matched control.
The reported similarity is an average over layers at a single position: the similarity tended to be larger in later layers (at most 0.32, in the last layer), and other positions were not measured.
The interaction odds ratios were below 1 for the two MoE models, 0.69 (95% credible interval [0.60,0.79] ) and 0.61 ( [0.48,0.78] ), indicating synergy, whereas the dense model showed an additive pattern (0.86, [0.70,1.05] ).
On the scale of ASR differences, too, the point estimates of the reduction by \delta were larger with the sandwich defense than without it in both MoE models ( -13.3 versus -9.8  pp and -15.2 versus -11.7  pp).
The decomposition with the sandwich defense in place (Table 3) reproduced the synergy on gpt-oss-20b (odds ratio 0.63, [0.50,0.79] ) and again identified Q/K as the main pathway.
However, our pre-specified hypothesis that the share mediated by Q/K would increase under the sandwich defense was not supported (difference +0.09 , 95% CI [-0.25,0.39] ), and the absolute reduction in attention to the external document was smaller, not larger, than without the defense ( 0.045\to 0.018 versus 0.065\to 0.030 ), although the relative reduction was slightly larger (60% versus 54%).
The mechanism of the synergy therefore remains open.

On BIPIA, adding \delta to the sandwich defense decreased attack-free accuracy by at most 2 pp in point estimates, but for Qwen-MoE (thinking disabled) and Qwen3-8B the lower bounds of the 95% CIs were -6.5 and -5.5  pp, failing the non-inferiority criterion.
On AgentDojo, utility under attack improved by 10.0 pp, whereas benign utility decreased by 10.7 pp (95% CI [-19.6,-3.6] ); of the six cases that turned from success to failure, three were over-suppression, in which the model read the tool output but did not carry out the operation that the user’s task required.
In the other three, the model repeated file-creation calls that had already succeeded (two cases) or ended with an empty answer (one case).
In a separate run on the same evaluation cases, adding \delta to the sandwich defense again reduced ASR, by 8.9 pp, whereas the difference in benign utility was +3.6  pp (95% CI [-5.4,12.5] ), so the 10.7 pp drop observed in Table 4 did not replicate.
Together with the uniform drop in attention to the external data (Section 5.3), these results suggest that \delta can weaken the use of legitimate external content under some run conditions, while the reproducibility of the utility cost remains uncertain; we did not test whether a smaller \alpha would avoid this cost.

## 6 Limitations

Scope of the pathway claims. We studied three models in three numerical formats, and equivalence under full freezing was established only on gpt-oss-20b; on unquantized Qwen-MoE, m rose to 0.18.
The decomposition beyond routing covers only gpt-oss-20b and 600 examples.
Moreover, both routing freezing and pathway decomposition were conducted only at the steering strength chosen for each model ( \alpha=0.20 for gpt-oss-20b and \alpha=0.10 for Qwen-MoE), so whether the same pathway dominates at other strengths remains untested.
In addition, freezing shows what is necessary for the effect; we did not run the mirror-image experiment that injects the steered routing into an otherwise unsteered run.

Role direction. \delta was derived from a single type of instruction (outputting a canary string), so we cannot say how fully it captures the distinction between roles in general.
Its effect without a prompt-based defense was not significant on SEP and the AlpacaFarm-based test, and for Qwen-MoE a random-direction control is available only at \alpha=0.40 , not at the evaluated strength.

Use as a defense. The method assumes that the boundaries of external data are known, and it can reduce the use of legitimate external content, as in the primary AgentDojo run (although the drop in benign utility did not replicate in a separate run, leaving uncertainty about the magnitude of the utility cost).
All adaptive attacks in this paper are black-box, so the results do not establish robustness against an attacker with access to \delta or to gradients.

## 7 Conclusion

We showed that a residual intervention that adds a role direction \delta to the external-data span of MoE language models significantly suppresses IPI on BIPIA, and that the effect persists when prefill routing is frozen to its unsteered values: on gpt-oss-20b almost none of it is mediated by routing, and on Qwen3-30B-A3B routing is not the main pathway.
On gpt-oss-20b, freezing Q/K instead eliminated an estimated 72% of the ASR reduction, and steering roughly halved the attention weight from the final prompt token to the external document; this drop is a plausible mechanism for IPI suppression, though whether it holds in other models and which heads are responsible remain to be tested.
Within this intervention framework, role separation is carried by a representational direction in the residual stream that is read out by attention, which should be taken into account in designing MoE defenses that monitor or manipulate routing.
Moreover, \delta functions complementarily with prompt-based defenses in suppressing IPI, although in the primary AgentDojo run adding it to the sandwich defense reduced benign utility by 10.7 pp (a drop not replicated in a separate run).

## Note on the Japanese Version

This paper is an extended English version of a manuscript written in Japanese and prepared for submission to the 33rd Annual Meeting of the Association for Natural Language Processing (NLP2027).
The Japanese preprint is available at https://doi.org/10.5281/zenodo.25394535.
The English text was prepared from the Japanese version with the assistance of Claude Opus 5.5 (Anthropic).
