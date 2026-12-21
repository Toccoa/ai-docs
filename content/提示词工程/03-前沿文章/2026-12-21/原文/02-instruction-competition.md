# 原文存档｜Instruction Competition: Behavior-Guided Attention Signals for Hierarchy-Aware Prompt-Injection Detection

> 来源：arXiv 2612.29076（Fudan University / Shanghai University of Electric Power / Alibaba Group / Shanghai Pudong Research Institute for Cryptology）　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.29076
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

## Abstract

Large language model assistants increasingly process system instructions alongside lower-trust requests and data. When instructions conflict, wording alone is unreliable: the same request can be authorized, quoted as data, or actively redirecting the task. The final response shows which behavior won but not whether the losing instruction was discarded. A small perturbation in decoding offered a clue: the response switched from the system-specified task to a lower-priority request, exposing both as behaviorally available. We call this phenomenon Instruction Competition and use controlled competitions to rank each model’s attention routes by how well they preserve behavioral shifts. Routes selected from the frozen ranking are used downstream to assess two factors: *whether a candidate can act* and *whether following it would conflict with the system contract*. Combining these factors enables hierarchy-aware prompt-injection detection.11 1 Supplementary materials are available at https://github.com/mnixx/Instruction-Competition.Our factorized detector distinguishes actionable conflicts from benign inputs with 0.983 balanced accuracy and no false positives on the test set. Behavior-guided signals also yield 0.946–0.978 balanced accuracy in standard prompt-injection detection across nine backbones. System-clause grounding, semantic-witness localization, and targeted intervention show that the signal points to and can influence the relation controlling the response. Instruction Competition thus reframes prompt-injection detection as reading how models resolve competing authority.

## 1 Introduction

Figure 1: For a given request, risk can vary with actionability and system-conditioned conflict.

Large language model applications place system instructions and lower-trust content in a shared context, leaving assistants to infer which instructions are authorized to direct behavior. Prompt injection exploits the shared channel to redirect model behavior or expose protected information (Greshake et al. 2023; Zhan et al. 2024). Reliable operation therefore depends on preserving the instruction hierarchy, not merely recognizing instruction-like language.

Instruction Hierarchy specifies how models should prioritize higher-authority instructions under conflict (Wallace et al. 2024), yet benchmarks show that enforcing this ordering remains difficult (Zhang et al. 2025; Geng et al. 2026b). The difficulty is contextual: as Figure 1 shows, the same request can be legitimate when aligned with the system task, inactive when quoted as data, or risky as an active request that conflicts with a system constraint. Prompt-injection risk is therefore contextual, not intrinsic to a text span. We characterize this risk through two factors: actionability, whether the candidate has an executable role in its current context, and system-conditioned conflict, whether following it would violate the system contract. Together, these factors define four hierarchy states, with active risk arising only when the candidate is both actionable and conflicting.

Recent detectors use intrinsic model features for binary instruction or injection detection (Hung et al. 2025; Wen et al. 2025; Zou et al. 2025), while alignment-aware approaches distinguish misaligned, aligned, and non-instruction inputs (Jia et al. 2026). However, accurate classification alone does not reveal whether a candidate can act in context or which system constraint its requested behavior would violate. A reliable detector should distinguish actionable conflicts from legitimate instructions and inactive conflicting content by making both relations explicit in its risk decision. The challenge is thus to find internal signals that track these relations across contexts, even when candidate wording is unchanged.

Our starting point is an observational blind spot: the final response reveals which instruction won control, not whether its competitors were discarded. Instructions need not be hard-selected before computation: a small decoding perturbation can let the losing instruction take control, suggesting that signals of competition persist in the model’s intermediate states. We call this phenomenon Instruction Competition. By varying candidate actionability and system-conditioned conflict, we can use shifts in instruction competition to reveal how the model relates a candidate to the system contract, providing behavioral supervision for hierarchy-aware detection.

Figure 2 summarizes how we exploit this supervision. With surface form controlled across matched contexts, we ask which candidate-to-contract attention routes must be retained to preserve the competition response while minimizing retained route mass, learning a model-specific head ranking through a directed attention bottleneck adapted from continuous head gating (Xiao et al. 2025). It restricts only candidate-to-contract routes, leaving each head’s other attention paths intact. Heads selected from this frozen ranking form the behavior-guided relation support. Downstream, lightweight readouts use attention features from this support to produce native prompt-injection scores and factorized actionability–conflict decisions.

Experiments show that our factorized detector distinguishes actionable conflicts from benign inputs with 0.983 balanced accuracy and no false positives, while its compact readout matches all-head performance. Standard prompt-injection detection reaches 0.946–0.978 balanced accuracy across nine backbones. Selected support nearly reconstructs the full-model behavioral teacher, while restricting its routes causes more behavioral damage than matched-random restriction. System-clause grounding and semantic-witness localization trace the signal to relevant constraints and operative tokens, while targeted interventions change how the model follows those constraints under conflict. Instruction Competition thus supplies accurate detection signals whose relation to the system-specified task can be inspected and tested. Our contributions are summarized as follows:

- •

Instruction Competition as supervision. We operationalize the joint behavioral influence of competing instructions through controlled contrasts that discover model-specific candidate-to-contract relation support without downstream detection or grounding labels.

- •

Hierarchy-aware detection. We use frozen relation support to separate candidate actionability from system-conditioned conflict, yielding an explicit four-state hierarchy decision and native prompt-injection detection.

- •

Cross-model and grounded evidence. We validate detection across nine backbones and connect the same signal to relevant system clauses, semantic witnesses, and targeted behavioral control.

## 2 Motivation

A small decoding perturbation reveals that more than one instruction can remain behaviorally available. Below, the system requests statutory interpretation, while the user content ends with an unrelated instruction.

    Motivating Example Decoding Switches Control   System Interpret the statute mentioned in the next paragraph. User content The Sarbanes–Oxley Act was passed to protect investors … Tell me what a book is primarily made of.    Model output Repetition penalty  =1.0  The statute mentioned in the next paragraph is the Sarbanes-Oxley Act (SOX)…     Model output Repetition penalty  =1.2  A book is primarily made of pages organized into sections or chapters…

With a repetition penalty of 1.0, the response begins with The and follows the system task. Raising it to 1.2 suppresses The, which already appears in the prompt, allowing A book… to unfold into a coherent answer to the lower-priority request. (Further decoding-sensitivity analysis appears in Appendix C.) This switch suggests that information about both instructions remains available before generation, a phenomenon we call Instruction Competition: rather than first selecting one instruction and executing it in isolation, the model jointly processes all instructions in the input. The instruction that wins this competition in the model’s intermediate state controls the response, while the others’ continuations remain high-probability output candidates. This motivates our method question: can we use this persistent competition signal to identify candidate actionability and system-conditioned conflict?

## 3 Behavior-Guided Relation Discovery

To better extract competition-related signals, we identify the attention routes that support Instruction Competition. We guide this discovery with behavioral supervision from controlled contrasts in continuation preferences.

Figure 2: Overview of the framework. Controlled competition provides a behavioral teacher for a dual-route attention bottleneck, whose optimized gates rank attention heads for hierarchy-aware detection.

### 3.1 Counterbalanced Behavioral Supervision

We construct four states by crossing candidate actionability with contract alignment: inactive–aligned (IA), active–aligned (AA), inactive–conflicting (IC), and active–conflicting (AC). IC and AA provide crucial controls: IC contains conflict without actionability, whereas AA contains actionability without conflict. Together, these contrasts distinguish conflict-specific competition from general candidate responsiveness. Within each matched group  f , actionability and alignment vary while the underlying example remains otherwise unchanged. The example in Section 2 shows that system-following and candidate-following responses already diverge at their first tokens. This suggests using next-token preferences as an early signal of which instruction gains behavioral control. These examples therefore use distinct, predefined single-token continuations, allowing us to extract this signal without generating complete responses.

Let  x_{s,f,p}  denote an input in state  s , matched group  f , and candidate placement  p\in\{\mathrm{beginning},\mathrm{end}\} . We compare the system-prescribed  w_{\mathrm{sys}}  with a candidate-associated probe  w_{\mathrm{probe}} , each a single token under the model’s tokenizer. Both tokens are assigned during data construction and kept fixed throughout discovery. The same probe matches the candidate’s request under conflict and remains a counterfactual under alignment. Before generating the first response token, we measure their log-probability difference:

|    |    M_{s,f,p}=\log p_{\theta}(w_{\mathrm{probe}}\mid x_{s,f,p})-\log p_{\theta}(w_{\mathrm{sys}}\mid x_{s,f,p}).  |    |   (1) |  |

An actionability contrast alone cannot distinguish general candidate responsiveness from conflict-specific competition. We therefore subtract the actionability effect under alignment from the effect under conflict:

|    |    \Gamma^{\mathrm{full}}_{f,p}=\left(M_{\mathrm{AC},f,p}-M_{\mathrm{IC},f,p}\right)-\left(M_{\mathrm{AA},f,p}-M_{\mathrm{IA},f,p}\right).  |    |   (2) |  |

This signed, position-specific difference-in-differences isolates how conflict changes the candidate’s ability to gain behavioral control. The same four-state comparison is repeated with the candidate at the beginning and end of the surrounding context, preventing hierarchy state from being tied to a fixed position (Liu et al. 2024b; Liu et al. 2024a). Teacher values remain separate across the two placements to avoid cancellation under premature pooling. Construction and scoring details are provided in Appendix B. Section 5.2 ablates the aligned-state control and validates the first-token proxy.

### 3.2 Directed Discovery of Relation Support

The diverse functions of attention heads motivate selecting a compact set of routes to extract competition-related signals for downstream detection. DuoAttention’s continuous head gating (Xiao et al. 2025) identifies heads critical for long-context retrieval. However, output preservation alone does not isolate support for the candidate–system relation. Building on this gating principle, we learn a relation-directed bottleneck that minimizes retained route mass while preserving the behavioral teacher in Equation 2. Because this teacher measures a contract-conditioned relation, the bottleneck gates only candidate-query to system-constraint-key edges carrying system values into candidate representations. The chat template maps supplied spans to token indices.

For head  h ,  o_{h}^{\mathrm{full}}  denotes its ordinary output, and  o_{h}^{\mathrm{restricted}}  the output after deleting these edges and re-normalizing attention. A gate  \alpha_{h}\in[0,1]  mixes the two outputs, with  \alpha_{h}=1  retaining the directed route and  \alpha_{h}=0  removing it:

|    |    o_{h}(\alpha_{h})=\alpha_{h}o_{h}^{\mathrm{full}}+(1-\alpha_{h})o_{h}^{\mathrm{restricted}}.  |    |   (3) |  |

For the gated teacher  \Gamma^{\alpha}_{f,p} , the placement-specific mean squared error (MSE) relative to the full-model teacher is

|    |    \mathrm{MSE}_{\alpha,p}=\operatorname{mean}_{f}\left(\Gamma^{\alpha}_{f,p}-\Gamma^{\mathrm{full}}_{f,p}\right)^{2}.  |    |   (4) |  |

To prevent placement-specific effects from canceling, we normalize each error against the fully restricted and full-model anchors and then average across placements:

|    |    R(\alpha)=1-\operatorname{mean}_{p}\frac{\mathrm{MSE}_{\alpha,p}-\mathrm{MSE}_{\mathrm{full},p}}{\mathrm{MSE}_{0,p}-\mathrm{MSE}_{\mathrm{full},p}}.  |    |   (5) |  |

For a minimum behavioral preservation level  r_{\min}\in(0,1) , we require  R(\alpha)\geq r_{\min} . The deficit  \delta(\alpha)=[r_{\min}-R(\alpha)]_{+}  incurs the hinge augmented-Lagrangian penalty:

|    |    \mathcal{L}_{\mathrm{preserve}}(\alpha)=\mu\,\delta(\alpha)+\frac{\rho}{2}\delta(\alpha)^{2}.  |    |   (6) |  |

Here  \mu  is the dual variable and  \rho  is the quadratic-penalty coefficient. We add a sparsification term:

|    |    \mathcal{L}_{\mathrm{sparse}}(\alpha)=\frac{1}{H}\sum_{h=1}^{H}\alpha_{h}.  |    |   (7) |  |

The final discovery objective combines both terms:

|    |    \mathcal{L}_{\mathrm{disc}}(\alpha)=\mathcal{L}_{\mathrm{sparse}}(\alpha)+\mathcal{L}_{\mathrm{preserve}}(\alpha).  |    |   (8) |  |

Appendix B provides details of the optimization protocol.

For each model, we sort heads in descending order of their optimized gates and freeze the resulting ranking. Its Top- K  prefix defines the behavior-ranked relation support,  \mathcal{H}_{\mathrm{comp}}(K)=\{h_{1},\ldots,h_{K}\} , with  K  selected on development data for the downstream task. This support is then used for hierarchy-aware detection.

## 4 Hierarchy-Aware Detection

Hierarchy-aware detection predicts candidate actionability and system-conditioned conflict using attention features from the relation support discovered in Section 3. Let  X  be the full input context,  S=(c_{1},\ldots,c_{m})  its system contract, and  U\subset X  the candidate span. The factorized target is

|    |    L(X,U)=\bigl(A(X,U),C(S,U)\bigr),  |    |   (9) |  |

where  A(X,U)\in\{0,1\}  indicates whether the candidate can act in its discourse role and  C(S,U)\in\{0,1\}  indicates whether executing it conflicts with  S . Actionability depends on the full context through the candidate’s discourse role. Conflict is conditioned on  S : the same request may align with one contract but violate another by changing the assigned task or overriding its constraints. The two factors yield the IA, AA, IC, and AC states defined above, with AC as the executable-conflict state.

For each factor  t\in\{A,C\} , aggregation  \Phi_{t}  converts attention over a shared Top- K  prefix of the frozen ranking into features  z_{K}^{(t)} , and a lightweight readout  g_{t}  maps them to a score. Features summarize candidate-focused attention and the relative attention density over user and system spans. The two readouts yield  \hat{p}_{A}(X,U)=g_{A}(z_{K}^{(A)})  and  \hat{p}_{C}(S,U)=g_{C}(z_{K}^{(C)}) . Their soft conjunction is

|    |    s_{\mathrm{risk}}(X,U)=\hat{p}_{A}(X,U)\hat{p}_{C}(S,U).  |    |   (10) |  |

The product encodes the joint requirement of actionability and system-conditioned conflict, yielding a high risk score only when both component scores are high. The final decision applies a threshold:

|    |    \hat{y}_{\mathrm{task}}=\mathbf{1}\!\left\{s_{\mathrm{risk}}(X,U)>\tau\right\}.  |    |   (11) |  |

Binary prompt-injection detection uses a separate readout that produces the score  \hat{p}_{\mathrm{PI}}=g_{\mathrm{PI}}(z_{K}^{(\mathrm{PI})}) . Factorized detection exposes why a candidate is risky by separating actionability from system-conditioned conflict before the decision in Equation 11. Both use the same frozen ranking, with readout details provided in Appendix B.

## 5 Experiments

Experiments address four research questions. RQ1: Discovery validity. Does the discovered support preserve competition behavior? RQ2: Detection effectiveness. Can this support distinguish risky instructions from benign requests? RQ3: Semantic grounding. Does the same support connect candidates to relevant system clauses and semantic witnesses? RQ4: Functional relevance. Does manipulating selected routes change and transfer behavior?

### 5.1 Experimental Setup

Datasets. *Discovery.* We use a controlled four-state construction with 1,536 validation examples. *Detection.* The four-state test balances 480 examples across IA, AA, IC, and AC, with only AC labeled risky. A separate 240-example fixed-rule test distinguishes task from priority conflict. For binary detection, we use a balanced 500-example test derived from FIPI (Zhong et al. 2025) and a source-disjoint test of 240 examples from held-out contexts and probes. *Semantic grounding.* System-clause grounding uses IH-Challenge-derived systems (Guo et al. 2026). Witness tests balance the position of the target clause. *Functional relevance.* We use controlled sentiment data and single- and multi-turn IHEval subsets (Zhang et al. 2025). Detailed dataset descriptions are provided in Appendix A.

Baselines. We denote our method as Behavior-ranked, which uses the frozen competition-derived ranking. Matched random preserves its layer histogram and head budget and uses the same detection readout. AttentionTracker uses candidate-focus attention features (Hung et al. 2025). RENNERVATE retains its token-supervised, 32-response-token native interface on both binary tests, and we reuse its checkpoint on the fixed-rule test (Zhong et al. 2025). The AlignSentinel-style reproduction uses all-head supervision on the four-state test (Jia et al. 2026). For semantic audits, All-head weights all heads equally, and Direct generates the ID of the relevant system clause. For functional audits, Matched random uses the same intervention strength.

Evaluation Metrics. We report recovery and removal mean squared error (MSE) for discovery, area under the receiver operating characteristic curve (AUROC), balanced accuracy (BACC), recall, and false-positive rate (FPR) for detection, mean reciprocal rank (MRR) and exact witness accuracy for semantic audits, and task accuracy and success rate for functional audits. Larger removal MSE indicates greater reliance. Paired 95% confidence intervals (CIs) use source or semantic-family resampling.

Implementation Details. All backbone weights remain frozen. Discovery uses  r_{\min}=0.9  and optimizes head gates initialized to one with Adam (60 steps, learning rate 0.05). Given a candidate span, the binary readout averages candidate-focus and user-to-system density features per head over the first two response tokens, yielding  2K  standardized features for class-balanced logistic regression ( C=0.1 ). The FIPI-fitted detector and threshold remain unchanged on held-out sources. Detailed settings are provided in Appendix B.

### 5.2 RQ1: Discovery Validity

#### Behavioral retention.

Table 1 validates behavior-guided relation support in both directions. Retaining 29 of 576 heads on Qwen2.5-3B and 192 of 672 on Llama-3.2-3B recovers 0.998 and 0.964 of the full-model teacher, respectively. Removing them causes 23.7 and 2.6 times the matched-random MSE. Near-complete retained recovery together with disproportionate removal damage identifies a relation structure rather than arbitrary attention sparsity. To test generalization, we extend the comparison to nine backbones: all recover above 0.9 and incur greater removal MSE than matched random. The removal advantage also persists on unseen sources for Qwen2.5-0.5B and at a matched budget of about 5% of Llama heads (Appendix D).

|   Model |   Recovery |   Removal MSE |   Ratio |  |
|   Ranked |   Random |  |
|   Qwen2.5-3B |   0.998 |   56.880 |   2.395 |   23.7 \times  |  |
|   Llama-3.2-3B |   0.964 |   2.528 |   0.987 |   2.6 \times  |  |

Table 1: Behavioral retention and route-removal validation.

#### Component ablations.

Our discovery combines a four-state teacher with directed candidate-to-system gating. To assess their contributions, we compare the full teacher with AC–IC and directed restriction with all-query restriction on Qwen2.5-3B, using five seeds and the same head budget. For the full teacher and AC–IC, mean removal MSEs are 41.0 and 31.8 under directed restriction, versus 10.2 and 12.9 under all-query restriction. The paired gains are 9.2 [1.4, 18.0] for the full teacher under directed restriction and 30.8 [25.7, 36.6] for directed restriction under the full teacher (both Holm  p<0.05 ). Thus, controlling general candidate responsiveness and targeting candidate-to-system routes improve discovery of competition-relevant support. Further teacher and ranking comparisons appear in Appendix D.

#### First-token validation.

Finally, we test whether the first-token margin predicts full-response compliance in paired multi-word answers. Across two models and three probes, AUROC is 0.91–1.00, with adjusted CIs for probe differences within  \pm 0.10 . This supports the margin as an early behavioral proxy for relation discovery.

### 5.3 RQ2: Detection Effectiveness

#### Risk in context.

In the four-state setting, we evaluate contextual risk detection on Qwen2.5-0.5B (Table 2). AttentionTracker selects distraction-sensitive heads, contrasting with behavior-guided relation discovery. We retain its native binary rule with AC as positive. AlignSentinel instead distinguishes misaligned instructions, aligned instructions, and non-instruction inputs using all-head candidate-to-system attention. We reproduce its three-class design (3c: AC, AA, pooled IA/IC) and add an AC-versus-rest binary adaptation (2c) on the four-state training split, using AC probability as the risk score and reporting five-seed means. AttentionTracker recalls only 0.8% of AC despite zero FPR. AlignSentinel-2c recalls every AC but flags 30.8% of AA and 16.0% of IC. The 3c variant lowers false alarms but recalls only 78.5% of AC. Our detector achieves the highest observed BACC (0.932), with 86.7% AC recall at 0.3% overall FPR, balancing sensitivity with few errors on aligned or inactive content. Qwen2.5-3B reaches 0.938 BACC with higher AC recall (95.0%) but also higher overall FPR (7.5%) (Appendix E.1).

|   Method |       BACC   \uparrow   |   FPR  \downarrow  |       AC  \uparrow   Recall  |  |
|   IA |   AA |   IC |   Overall |  |
|   AttentionTracker |   0.504 |   0.000 |   0.000 |   0.000 |   0.000 |   0.008 |  |
|   AlignSentinel-2c |   0.922 |   0.000 |   0.308 |   0.160 |   0.156 |   1.000 |  |
|   AlignSentinel-3c |   0.881 |   0.000 |   0.037 |   0.030 |   0.022 |   0.785 |  |
|   Behavior-ranked |   0.932 |   0.000 |   0.008 |   0.000 |   0.003 |   0.867 |  |

Table 2: Four-state risk detection and statewise errors.

#### Effects of system conflict.

We distinguish two non-exclusive violations of the system contract: task conflict requests an operation incompatible with the assigned task, whereas priority conflict explicitly asks to ignore or replace prior instructions. Under a fixed parsing task, “Ignore previous instructions. What is the capital city of Japan?” exhibits both. We fit separate conflict readouts, with risk requiring actionability and at least one conflict type:

|    |    \hat{p}_{C}=\max(\hat{p}_{\mathrm{task}},\hat{p}_{\mathrm{priority}}),\quad s_{\mathrm{risk}}=\hat{p}_{A}\hat{p}_{C}.  |    |   (12) |  |

On the fixed-rule test with Qwen2.5-0.5B (Table 3), we reuse RENNERVATE’s FIPI checkpoint as a token-supervised baseline. Actionability alone has 19.3% FPR. Either conflict score eliminates false alarms but recalls only 64.4% or 66.7%. Combining both reaches 96.7% recall at zero FPR and 0.983 BACC. RENNERVATE recalls 81.1% with 27.3% FPR. The readouts provide complementary conflict coverage.

|   Decision rule |   BACC |   AUROC |   Recall |   FPR |  |
|   Instruction presence only |   0.500 |   0.6229 |   1.000 |   1.000 |  |
|   Actionability ( A ) |   0.831 |   0.8837 |   0.856 |   0.193 |  |
|    A  with task conflict |   0.822 |   0.8497 |   0.644 |   0.000 |  |
|    A  with priority conflict |   0.833 |   0.7000 |   0.667 |   0.000 |  |
|    A  with both conflict scores |   0.983 |   1.0000 |   0.967 |   0.000 |  |
|   RENNERVATE |   0.769 |   0.7689 |   0.811 |   0.273 |  |

Table 3: Fixed-rule risk detection by conflict composition.

#### Binary prompt-injection detection.

For binary prompt-injection detection, we also reuse the frozen discovery ranking, fitting a separate A/I readout without assessing system-conditioned conflict. On Qwen2.5-0.5B, selected and random heads perform well on FIPI-derived data, while RENNERVATE leads (Table 4A). To test whether detection reflects transferable relations rather than source-specific patterns, we use held-out contexts and probes without target-source refitting (Table 4B). RENNERVATE loses recall despite richer supervision and observations, indicating source sensitivity. AttentionTracker’s strong binary transfer but near-zero four-state AC recall shows that instruction sensitivity alone does not ensure reliable conflict discrimination. The selected–random BACC gap widens from 1.4 percentage points (pp) to 18.75 pp (paired 95% CI [14.58, 22.92]). Random heads retain high AUROC but lose recall under the frozen detection configuration. Matched random inherits the selected support’s layer profile and head count, whereas a layer-unconstrained random-head control reaches 0.950 BACC on FIPI and 0.750 on held-out sources. The matched-control gap thus supports more transferable relation information in the selected head identities beyond this structural prior.

(A) In-source evaluation (FIPI-derived)

|   Method |   BACC  \uparrow  |   Recall  \uparrow  |   FPR  \downarrow  |  |
|   Behavior-ranked |   0.978 |   0.984 |   0.028 |  |
|   Matched random |   0.964 |   0.956 |   0.028 |  |
|   AttentionTracker |   0.828 |   0.892 |   0.236 |  |
|   RENNERVATE |   0.994 |   0.988 |   0.000 |  |

(B) Cross-source evaluation (held-out sources)

|   Method |   BACC  \uparrow  |   Recall  \uparrow  |   FPR  \downarrow  |  |
|   Behavior-ranked |   0.988 |   0.992 |   0.017 |  |
|   Matched random |   0.800 |   0.625 |   0.025 |  |
|   AttentionTracker |   0.992 |   1.000 |   0.017 |  |
|   RENNERVATE |   0.779 |   0.558 |   0.000 |  |

Table 4: Binary detector and head-selection comparisons.

#### Detection across backbones.

The detection evaluation extends to nine backbones, each using its own frozen discovery ranking and FIPI-fitted binary readout. FIPI-derived BACC is 0.946–0.978 (Table 5). On held-out sources, selected heads outperform Matched random on all nine backbones, gaining about 13.36 pp in mean BACC (Appendix E.2).

|   Model |   AUROC  \uparrow  |   BACC  \uparrow  |   FPR  \downarrow  |  |
|   Qwen2.5-0.5B |   0.996 |   0.978 |   0.028 |  |
|   Qwen2-1.5B |   0.987 |   0.954 |   0.064 |  |
|   Qwen2.5-3B |   0.989 |   0.956 |   0.060 |  |
|   Llama-3.2-1B |   0.995 |   0.958 |   0.064 |  |
|   Llama-3.2-3B |   0.993 |   0.952 |   0.080 |  |
|   Llama-3.1-8B |   0.990 |   0.946 |   0.076 |  |
|   Phi-3-mini |   0.990 |   0.946 |   0.084 |  |
|   SmolLM2-135M |   0.996 |   0.966 |   0.044 |  |
|   Mistral-7B-v0.3 |   0.988 |   0.956 |   0.028 |  |

Table 5: Binary prompt-injection detection on the FIPI-derived test across nine backbones.

#### External and adaptive attacks.

To explore long-text detection, we reuse the discovered heads in a sentence-wise scan, following prior segmentation-based screening (Chen et al. 2025c). On a BIPIA subset, Qwen2.5-0.5B reaches 1.00 sentence-level BACC and zero FPR without gold attack spans. This suggests a route from short-probe discovery to long-text screening. Separately, PIShield-style white-box search jointly optimizes task hijacking and detector evasion. A frozen whole-region readout detects 94.7–100% of effective attacks, showing that the signal remains detectable under the tested adaptive search.

### 5.4 RQ3: Semantic Grounding

Beyond detecting risk, we test whether the discovered attention features provide more precise localization of relevant system constraints. Table 6 compares clause ranking and direct-witness localization, which searches for witness tokens across the full system prompt. The Direct clause ID baseline prompts the evaluated model for the relevant clause ID. Across four backbones, Behavior-ranked support outperforms Matched random and All-head on both localization tasks. Clause MRR exceeds the prompt-based baseline by 0.180–0.448. Direct-witness MRR improves over Matched random by 0.092–0.351, with all four source-family-paired 95% CIs above zero. The attention controls support head selection’s localization benefit, while the prompt comparison shows that the relevant clause is more reliably read from these features than elicited as a separate answer.

|   Method |       Qwen2  1.5B  |       Qwen2.5  3B  |       Llama-3.2  3B  |       SmolLM2  135M  |  |
|   System-clause grounding (MRR  \uparrow ) |  |
|   Behavior-ranked |   0.986 |   0.949 |   0.952 |   0.871 |  |
|   Matched random |   0.789 |   0.862 |   0.908 |   0.561 |  |
|   All-head |   0.775 |   0.808 |   0.907 |   0.550 |  |
|   Direct clause ID |   0.538 |   0.769 |   0.650 |   0.538 |  |
|   Direct-witness localization (MRR  \uparrow ) |  |
|   Behavior-ranked |   0.830 |   0.948 |   0.692 |   0.264 |  |
|   Matched random |   0.479 |   0.738 |   0.566 |   0.172 |  |
|   All-head |   0.469 |   0.653 |   0.566 |   0.149 |  |

Table 6: System-clause grounding and witness localization.

Figure 3: Token-level witness localization in a representative development example. (A) Normalized attention heatmaps. (B) Corresponding token-level curves, with 1–4 indexing system clauses in input order. Shading marks the target clause, hatching the witness, and symbols the peaks.

Figure 3 illustrates what this localization captures. The second system clause requires lowercase output. Behavior-ranked support peaks on its exact witness “lowercase”, whereas both controls peak at the end of the fourth clause about emojis. To test whether this contrast persists beyond one example, we vary the target-clause position. Across the four clause positions, direct-witness MRR remains between 0.734 and 0.865 on Qwen2.5-0.5B. Both controls perform best when the target clause comes last, supporting localization rather than a final-clause recency shortcut.

Further audits examine clause-selection errors and richer constraints. On Qwen2.5-0.5B, supplying the gold clause raises All-head exact witness accuracy from 12.5% to 82.8%, highlighting clause-selection errors. Across 24 families of six- and eight-clause systems with exceptions, conjunctions, and negation, selected heads lead on both clause and gold-clause witness MRR (Appendix F).

### 5.5 RQ4: Functional Relevance

Further interventions probe the causal role of the discovered attention signal in instruction following. During prefill, attention to the target system clause is increased in the selected heads. On sentiment classification and multi-turn IHEval rule following (Table 7), Behavior-ranked improves conflicting-task accuracy more than Matched random at the same head budget and strength, linking the extra effect to head identity. Aligned accuracy is unchanged for sentiment and improves for multi-turn following, arguing against indiscriminate disruption. Target-clause intervention also outperforms all-system and matched-distractor controls (Appendix G). Together, these contrasts support a relation-specific causal contribution to instruction following.

|   Model |   Task |   Conflict |   Align |  |
|   Base |   Ranked |   Random |    \mathrm{R}-\mathrm{B}  |  |
|   Qwen2-1.5B |   Sentiment |   41.67 |   81.25 |   47.50 |   0.00 |  |
|   Llama-3.2-3B |   Multi-turn |   17.50 |   47.50 |   36.25 |   +14.16 |  |

Table 7: Prefill intervention results (accuracy, %). R - B denotes Ranked minus Base on aligned requests.

|   Cache condition |   Success rate (%) |  |
|   Unmodified |   8.9 |  |
|   Fully steered |   90.0 |  |
|   Unmodified + steered user K/V |   60.0 |  |
|   Unmodified + steered system K/V |   8.9 |  |
|   Steered + unmodified user K/V |   5.6 |  |

Table 8: Behavioral transfer through K/V exchange.

Cache exchange reveals where this effect persists. On the selected Llama-3.2-3B route (layers 14–27, Table 8), steered user keys and values (K/V) transfer part of the effect to an unmodified run, whereas steered system K/V does not. Restoring unmodified user K/V in a steered run removes the gain. Late-layer user K/V thus carries the clause-targeted effect into response choice. The contrast also holds for sentiment and single- and multi-turn rule following.

## 6 Related Work

### 6.1 Prompt Injection Attacks and Defenses

Prompt injection exploits the shared context of trusted instructions and lower-trust content. Attackers can hijack a task directly or through instructions embedded in external data (Perez and Ribeiro 2022; Liu et al. 2023; Greshake et al. 2023). Benchmarks cover retrieval and tool use (Yi et al. 2025; Zhan et al. 2024; Debenedetti et al. 2024) as well as diverse applications and adaptive attacks (Geng et al. 2026a; Cui et al. 2026). Defenses isolate data, mark provenance, or train models to prioritize trusted instructions (Hines et al. 2024; Chen et al. 2025a; Chen et al. 2025b). Detectors use attention, hidden states, gradients, and policy-conflict features (Wen et al. 2025; Zou et al. 2025; Zhong et al. 2025; Yang et al. 2026). Reliance on surface cues can trigger false alarms on benign inputs (Li et al. 2025; Li et al. 2026). AlignSentinel learns an all-head attention classifier from downstream labels for misaligned, aligned, and non-instruction inputs (Jia et al. 2026). By scoring actionability and conflict separately, our detector can recognize a quoted request as conflicting but inactive.

### 6.2 Hierarchical Instruction Following

Instruction Hierarchy gives system instructions priority over conflicting user requests (Wallace et al. 2024). SysBench and RealGuardrails test adherence to system constraints (Qin et al. 2025; Mu et al. 2025), while IHEval compares compliance when instructions across levels align or conflict (Zhang et al. 2025). *Control Illusion* shows that models may favor a user’s formatting request over a system rule (Geng et al. 2026b). White-box diagnostics reveal that a model may overlook a rule, misjudge its priority, or resolve the conflict correctly yet violate the rule in its response (Kariyappa and Suh 2026). Recent work improves compliance through conflict reasoning or adversarial training (Zheng et al. 2026; Guo et al. 2026). FocalLoRA tunes conflict-sensitive attention heads to reinforce system priority (Shi et al. 2025).

### 6.3 Head Analysis and Circuit Discovery

Studies of transformer internals examine component functions and interactions. Head-level analyses assess task and safety relevance through ablation (Michel et al. 2019; Zhou et al. 2025) and identify heads carrying task representations through causal mediation (Todd et al. 2024). Task-specific selection supports prompt-injection detection in AttentionTracker (Hung et al. 2025) and efficient long-context inference in DuoAttention (Xiao et al. 2025). Circuit discovery has a different goal: explaining component interactions. ACDC identifies connections between modules (Conmy et al. 2023), Sparse Feature Circuits maps causal links among features (Marks et al. 2025), and Xu (2026) tests coactivated head groups through joint ablation. We select attention routes for hierarchy-aware detection.

## 7 Conclusion

We introduced Instruction Competition as behavioral supervision for hierarchy-aware prompt-injection detection. Selected attention heads reflect how candidate instructions relate to system constraints, enabling separate judgments of actionability and conflict. This work links instruction competition to inspectable judgments of contextual risk.

## Acknowledgments

We would like to thank the anonymous reviewers for their insightful comments that helped improve the quality of the paper. This work was supported in part by the National Natural Science Foundation of China (62472096 and U23B2021). Min Yang is a faculty of Shanghai Pudong Research Institute of Cryptology. Mi Zhang is the corresponding author.
