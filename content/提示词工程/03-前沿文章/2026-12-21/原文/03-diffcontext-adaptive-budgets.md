# 原文存档｜DiffContext: Learning Adaptive Budgets for Risk-Controlled Context Compression

> 来源：arXiv 2612.28907（University of Macau）　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.28907
> 说明：本文件为原文存档（arXiv LaTeXML HTML 清洗），供与中文译文对照。

---

## Abstract

Context compression can reduce language model inference costs, but a fixed retention budget may discard essential evidence in one input while retaining redundant passages in another. We introduce Differentiated Context Compression (DiffContext), a controller that selects a budget for each input while keeping the compressor and task model frozen. We define harm as a drop in task utility beyond a specified tolerance relative to full-context inference. DiffContext uses offline task feedback to estimate harm and token cost across budgets and construct candidate policies. It then tests the policies in a fixed order on independent calibration data, reverting to full context if none passes. When calibration inputs are sampled i.i.d. from the deployment distribution, this procedure provides a finite-sample guarantee on the population harm rate. At deployment, each input requires at most one compressor call and one task-model call. Across twelve configurations spanning three datasets and five compressors, mean task-model token savings on the original budget grid increase from 3.61% for certified fixed budgets to 12.14% for DiffContext under the same 10% limit on the harm rate.

## 1 Introduction

Long contexts enable language models to integrate evidence across passages for retrieval-augmented question answering (Tan et al., 2023; Rau et al., 2024; Yue et al., 2025) and document understanding (Bai et al., 2024), but increase the token cost of inference (Mu et al., 2023; Zhang et al., 2025). Context compression reduces this cost by removing or summarizing input content (Li et al., 2025; Liskavets et al., 2025). However, compression may also discard evidence required for the task and thereby degrade downstream performance (Nagle et al., 2024).

A retention budget specifies how much context a compressor should preserve, but the amount needed for the task varies across inputs. As illustrated in Figure 1, repeated evidence can allow substantial compression, whereas removing a necessary link between facts from different passages may make an input unanswerable. Applying one budget across inputs can therefore discard essential evidence in some cases while retaining unnecessary content in others, motivating adaptive budget selection.

Figure 1:  The same retention budget can affect inputs differently. Schematic examples using the same frozen compressor  G  and retention budget  b . (a) Redundant evidence allows the compressed context to retain the information needed to answer the question. (b) Compression removes a necessary link between distributed facts, leaving insufficient evidence to answer the question.

LongLLMLingua prioritizes content according to its relevance to the question (Jiang et al., 2024), while AdaComp predicts how many retrieved documents are needed to answer a query (Zhang et al., 2024). Building on this input-dependent perspective, we study budget policies for existing compressors under an explicit task-risk requirement. The challenge is to make these decisions from the input, before the resulting task outcome is available. Directly comparing budgets for each new input would require repeated task-model calls, potentially offsetting the savings.

We introduce Differentiated Context Compression (DiffContext), a task-aware, plug-in budget controller for compressors with adjustable retention budgets. Its design separates content selection from budget allocation: the compressor determines what to retain, while the controller learns how much to request from offline task feedback. With the compressor and task model frozen, we seek to reduce expected token cost while keeping the population frequency of harm below a prescribed limit. Here, harm denotes a utility drop beyond a specified tolerance relative to full-context inference. For each compressor–task configuration, offline evaluations across budgets support a harm predictor and a token-cost estimator, whose scores generate a finite family of input-dependent policies with different risk–cost preferences.

Because predicted harm alone does not ensure risk control, DiffContext certifies the frozen candidate policies on independent calibration data through Learn then Test fixed-sequence testing (Angelopoulos et al., 2025). Under i.i.d. calibration and deployment sampling, the selected policy satisfies the population-harm limit with a finite-sample guarantee, even when harm varies non-monotonically across budgets. Full context provides a fallback if no candidate passes. Once calibrated, the controller selects a budget from each input’s features, followed by at most one compressor call and one task-model call.

Our main contributions are:

- •

We formulate task-aware budget allocation as a modular decision layer over existing compressors. Learning from offline task feedback, DiffContext adapts retention budgets to individual inputs while keeping the compressor and task model frozen.

- •

We integrate learned budget allocation with independent policy certification, providing a finite-sample population-harm guarantee under i.i.d. calibration and deployment sampling. This design accommodates prediction errors and non-monotonic compression effects.

- •

We conduct extensive experiments on three datasets across five compression backbones, covering twelve dataset–compressor configurations. The results show that DiffContext recovers token savings where certified fixed budgets revert to full context, demonstrating the benefit of adaptive allocation under a common harm-frequency constraint.

## 2 Problem Formulation

We consider a task instance  x=(q,C,y)\sim\mathcal{D} , where  q  is the query,  C  is the full context, and  y  is the reference answer used for offline training and evaluation. Given a frozen compressor  G  and task model  M , we seek a policy that chooses how much context to retain for each input  (q,C) . The policy  \pi  maps  (q,C)  to a retention budget  b\in\mathcal{B} , where  \mathcal{B}\subset(0,1]  is a finite budget set containing the full-context action  b=1 .

For a selected budget  b=\pi(q,C) , the compressor produces the context passed to the task model. Smaller budgets request less retained content, whereas  b=1  uses the full context directly. Thus, the resulting context and prediction are

|    |    C_{b}=\begin{cases}G(q,C;b),&b<1,\\
C,&b=1,\end{cases}\qquad\hat{y}_{b}=M(q,C_{b}).  |    |   (1) |  |

#### Compression-induced harm.

To assess the effect of compression, we compare its utility with that of the same task model given the full context. Let  u(x,b)=\operatorname{Eval}(\hat{y}_{b},y)\in[0,1]  denote task utility at budget  b . Compression causes harm when the utility loss exceeds a tolerance  \epsilon\geq 0 :

|    |    \Delta u(x,b)=[u(x,1)-u(x,b)]_{+},\qquad h_{\epsilon}(x,b)=\mathbf{1}\{\Delta u(x,b)>\epsilon\}.  |    |   (2) |  |

This definition gives  h_{\epsilon}(x,1)=0  because full context is the reference. For compressed actions, we allow harm to vary arbitrarily with the retention budget. Applying a policy to the input population then gives the harm rate

|    |    R_{\epsilon}(\pi)=\mathbb{E}_{x\sim\mathcal{D}}\left[h_{\epsilon}\bigl(x,\pi(q,C)\bigr)\right].  |    |   (3) |  |

#### Risk-constrained budget selection.

Our goal is to reduce token cost while keeping this harm rate below a prescribed limit. Let  c_{\mathrm{tok}}(x,b)  be the task model’s total input and output token count at budget  b , normalized by its count under full-context inference for the same instance. Thus,  c_{\mathrm{tok}}(x,1)=1 . For policy class  \Pi  and risk limit  \alpha\in(0,1) , the objective is

|    |    \displaystyle\min_{\pi\in\Pi}  |    \displaystyle\mathbb{E}_{x\sim\mathcal{D}}\left[c_{\mathrm{tok}}\bigl(x,\pi(q,C)\bigr)\right]  |    |   (4) |  |
|    |    \displaystyle\text{subject to}  |    \displaystyle R_{\epsilon}(\pi)\leq\alpha.  |    |  |

Here,  \epsilon  specifies how much utility loss constitutes harm, while  \alpha  limits how frequently that harm may occur. The policy class includes  \pi_{\mathrm{full}}(q,C)=1 , providing a feasible fallback with zero compression-induced harm.

## 3 DiffContext

Figure 2:  Overview of DiffContext. Offline preparation comprises (a) policy construction and (b) independent risk calibration; (c) shows one-pass online inference. In (b), testing stops at the first failure and selects the last passing policy, with full context as the fallback if none passes. Lock icons indicate the frozen compressor  G  and task model  M .

DiffContext selects a retention budget before task inference while keeping the compressor and task model frozen. As illustrated in Figure 2, it separates the use of task feedback from deployment through offline preparation and online inference. Offline evaluations at multiple budgets record task outcomes and token costs relative to full-context inference. These observations support a harm predictor and a cost estimator, whose scores are used to construct input-dependent candidate policies. The candidate policies are fixed before independent calibration assesses their harm and selects one for deployment. For a new input, the selected policy scores the available budgets using input features and chooses how much context to retain. The task model then receives either the full context or the output of one call to the frozen compressor.

### 3.1 Offline Budget Scoring

Let  z=(q,C)  denote the query and context available when a budget is chosen, and let  x=(z,y)  include the reference answer available during offline evaluation. To choose a budget before compression, DiffContext evaluates the available budgets on a fit split  \mathcal{D}_{\mathrm{fit}} , recording task outcomes and realized token costs alongside the full-context reference. These observations support a harm predictor  \hat{r}_{\theta}(\phi(z),b)  and a cost decision score  \hat{c}(z,b) ; neither uses  y  at deployment.

#### Harm estimation.

To score the compressed budgets, DiffContext feeds input and budget features into a shared classifier. Input features include context length, query length, and lexical overlap; budget features include the requested retention ratio and length proxies. The classifier is trained on binary labels  \widetilde{h}_{i}(b)  stored with the fit evaluations, and a Platt map is fitted to out-of-fold scores on the same split. In six QA configurations, the fit labels encode drops in binary answer correctness, whereas calibration evaluates the F1-drop event in Eq. 2. Full context receives predicted harm zero because it is the reference action. Appendix B.3 reports label agreement and a nested comparison of the two supervision targets within the fit split.

#### Cost estimation.

Alongside harm, budget selection must account for the cost savings available from each action. Let  L_{q}  denote the query-token count and  L_{C}  the sum of context-unit token counts. The requested retained context length gives an initial approximation of normalized input length:

|    |    a(z,b)=\frac{L_{q}+bL_{C}}{L_{q}+L_{C}}.  |    |   (5) |  |

Since this approximation may differ from realized token cost, we use the offline observations to fit a median residual for each budget:

|    |    d_{b}=\operatorname{median}_{x\in\mathcal{D}_{\mathrm{fit}}}\left[c_{\mathrm{tok}}(x,b)-a(z,b)\right].  |    |   (6) |  |

We apply a scaling fixed on the fit split to the corrected estimate  a(z,b)+d_{b} , yielding  \hat{c}(z,b) . This scaled value is used to rank budget actions; actual token savings are evaluated from realized  c_{\mathrm{tok}} , not from the scaled score. Appendix B gives the feature, model-selection, and scaling details.

### 3.2 Risk–Cost Policy Construction

Using these scores, DiffContext selects budgets by minimizing a weighted combination of estimated cost and predicted harm. For a risk weight  \lambda\geq 0 , we define

|    |    \pi_{\lambda}(z)=\arg\min_{b\in\mathcal{B}}\left[\hat{c}(z,b)+\lambda\hat{r}_{\theta}(\phi(z),b)\right].  |    |   (7) |  |

Although a policy uses the same weight for all inputs, their different scores can lead to different budget choices. Meanwhile, full context enters the comparison with zero predicted harm, allowing the policy to retain all content when appropriate. By comparing budget scores directly, the rule also accommodates non-monotone predicted risks across retention levels.

Different values of  \lambda  express different risk–cost preferences, but not every weight produces a new budget decision. For a given input, the selected action can change only where two budget scores intersect. We therefore use these intersections to construct a finite candidate family. For budgets  b  and  b^{\prime}  with unequal predicted risks, the intersection is

|    |    \lambda_{b,b^{\prime}}(z)=\frac{\hat{c}(z,b^{\prime})-\hat{c}(z,b)}{\hat{r}_{\theta}(\phi(z),b)-\hat{r}_{\theta}(\phi(z),b^{\prime})}.  |    |   (8) |  |

The positive finite intersections on fit inputs partition the weight range into intervals with unchanged fit-set decisions in their interiors. Using out-of-fold fit scores, we choose representative weights, remove policies with identical fit-set actions, and order the remaining candidates by decreasing measured fit cost. The selected classifier is refitted on all fit inputs while retaining the fitted Platt map. Each ordered candidate weight, the refitted predictor, the cost estimator, and the tie-breaking rule together define a final policy function  (\pi_{1},\ldots,\pi_{K}) . We freeze these functions and their order before examining calibration data. Calibration and deployment evaluate the same final functions, rather than the out-of-fold fit decisions. The order reflects *fit-set* savings; it does not assert monotone population costs. Appendix B.5 gives the construction details.

### 3.3 Independent Risk Calibration

Once the final candidate functions and their order are fixed, we evaluate their formal harm events on a calibration set  \mathcal{D}_{\mathrm{cal}}  independent of the fit data (Angelopoulos et al., 2024; Angelopoulos et al., 2025). For policy  \pi_{j} , the number of harm events across the  n=|\mathcal{D}_{\mathrm{cal}}|  inputs is

|    |    m_{j}=\sum_{x_{i}\in\mathcal{D}_{\mathrm{cal}}}h_{\epsilon}\bigl(x_{i},\pi_{j}(z_{i})\bigr).  |    |   (9) |  |

Each calibration input is evaluated at the budget assigned by  \pi_{j} , so the harm count summarizes the policy’s input-dependent decisions across the calibration set. The resulting certificate applies to this complete decision rule, including its full-context choices, which contribute zero compression-induced harm. From this count, we compute the one-sided Clopper–Pearson upper bound  U_{\delta}(m_{j},n)  at confidence level  1-\delta . A candidate passes when  U_{\delta}(m_{j},n)\leq\alpha . Fixed-sequence testing evaluates candidates in the predetermined order and stops at the first failure (Angelopoulos et al., 2025). We select the last passing policy, or fall back to full context if none passes.

###### Proposition 1 (Fixed-sequence risk control).

Suppose the candidate policy sequence is fixed independently of the calibration data and calibration instances are sampled i.i.d. from the deployment distribution. The selected policy  \hat{\pi}  satisfies

|    |    \Pr_{\mathcal{D}_{\mathrm{cal}}}\left[R_{\epsilon}(\hat{\pi})\leq\alpha\right]\geq 1-\delta.  |    |   (10) |  |

Selecting an unsafe policy requires the first policy with risk above  \alpha  to pass its test, an event with probability at most  \delta . Thus, fixed-sequence testing requires neither monotone policy risks nor independent tests. The upper-bound definition and full proof appear in Appendix C.

#### Deployment.

After calibration, DiffContext computes predictor and decision-cost scores from each new input  z  and selects  b^{*}=\hat{\pi}(z) . If  b^{*}<1 , the compressor produces the corresponding context; otherwise, the full context is used directly. The task model then generates its output from that context. Because budget comparison uses these scores before task inference, each input requires at most one compressor call and one task-model call.

## 4 Experiments

To assess whether DiffContext reduces token costs while controlling compression-induced harm, we address the following four research questions:

- •

RQ1: How much compression does DiffContext retain under different risk limits?

- •

RQ2: How does adaptive budget selection compare with fixed budgets?

- •

RQ3: What does independent risk certification contribute to adaptive budget selection?

- •

RQ4: Do token savings reduce task-model expenditure after fit-label costs are amortized?

### 4.1 Experimental Setup

#### Tasks and models.

We use Qwen-Plus as the frozen task model and evaluate on HotpotQA (Yang et al., 2018), MuSiQue (Trivedi et al., 2022), and ProcessBench (Zheng et al., 2025). HotpotQA includes BM25 (Robertson & Zaragoza, 2009), a dense selector, LongLLMLingua (Jiang et al., 2024), Selective Context (Li et al., 2023), and RECOMP (Xu et al., 2024); MuSiQue uses the latter four; and ProcessBench uses the dense selector, LongLLMLingua, and Selective Context. Compressor–dataset pairings are chosen based on compatibility with each task’s input structure and evaluation protocol.

All configurations use retention budgets  \mathcal{B}=\{0.25,0.50,0.75,1\} , with 90 or 240 fit inputs and 180 inputs each for calibration and testing. ProcessBench uses MATH for fitting and Olympiad for calibration and testing. We set the utility-loss tolerance to  \epsilon=0.10  and the certification error level to  \delta=0.01 . We use  \alpha=0.10  as a reference risk budget to study the compression–risk trade-off, and evaluate stricter budgets of 3%, 5%, and 7.5% in RQ1.

#### Comparisons and ablations.

We compare DiffContext with three uncalibrated fixed budgets and a certified fixed-budget baseline selected by the same certification procedure, testing budgets in decreasing retention order. All policies use matched test inputs within each configuration. To examine the contribution of independent certification, we also evaluate a fit-only selector sharing DiffContext’s fitted predictor, cost estimator, and frozen adaptive candidate family.

#### Evaluation metrics.

We report Token-Cost Saving (CTS) relative to full-context inference and observed test harm. Let  N_{i}^{\pi}  and  N_{i}^{\mathrm{full}}  denote the task model’s total input and output token counts for instance  i  under policy  \pi  and full context, respectively:

|    |    \displaystyle\operatorname{CTS}(\pi)  |    \displaystyle=\frac{1}{n}\sum_{i=1}^{n}\left(1-\frac{N_{i}^{\pi}}{N_{i}^{\mathrm{full}}}\right),  |    |   (11) |  |
|    |    \displaystyle\widehat{H}_{\epsilon}(\pi)  |    \displaystyle=\frac{1}{n}\sum_{i=1}^{n}h_{\epsilon}\bigl(x_{i},\pi(q_{i},C_{i})\bigr).  |    |   (12) |  |

Higher CTS and lower harm are preferred. Task utility is answer token F1 for HotpotQA and MuSiQue, and error-localization correctness for ProcessBench. To summarize the savings–harm trade-off, we additionally report a post hoc risk-priority score. With CTS and harm expressed as fractions, define

|    |    \displaystyle s_{\alpha}(\pi)  |    \displaystyle=\begin{cases}1+\dfrac{\operatorname{CTS}(\pi)}{1+\widehat{H}_{\epsilon}(\pi)/\alpha},&\widehat{H}_{\epsilon}(\pi)\leq\alpha,\\[4.0pt]
\dfrac{\alpha}{\widehat{H}_{\epsilon}(\pi)},&\widehat{H}_{\epsilon}(\pi)>\alpha,\end{cases}  |    |   (13) |  |
|    |    \displaystyle T^{\mathrm{rel}}_{\alpha}(\pi)  |    \displaystyle=\frac{s_{\alpha}(\pi)}{s_{\alpha}(\pi_{\mathrm{CF}})}.  |    |   (14) |  |

Here,  \pi_{\mathrm{CF}}  is the certified fixed-budget policy for the same configuration. The score rewards savings within the observed harm limit and penalizes exceedance. Certified fixed is normalized to one, with higher scores indicating a more favorable trade-off under this criterion. We average scores after configuration-level normalization. Appendix D.2 provides calculation details; mean harm excess is defined in Table 2.

### 4.2 RQ1: Compression under Different Risk Limits

Figure 3: Token savings under a common certification requirement. Panels report mean test CTS across compressors within each dataset at risk limits of 3%, 5%, 7.5%, and 10%; higher CTS indicates greater savings. DiffContext and certified fixed budgets use the same fixed-sequence calibration protocol ( \delta=0.01 ), with fitted predictors and candidate families held fixed. Each configuration has 180 calibration and 180 test inputs. Markers identify evaluated settings; lines guide the eye.

Figure 3 examines compression savings under different risk limits while holding the fitted predictors and candidate sequences fixed. Relaxing the limit allows additional cost-saving policies to pass certification, increasing mean CTS on both question-answering datasets. ProcessBench retains smaller savings, showing that the compression available under a common risk requirement depends on the task–compressor combination.

At the reference risk limit, DiffContext retains nonzero compression in eleven of twelve configurations, with observed test harm below the limit throughout. Independent certification therefore permits useful compression across most evaluated settings, while the risk budget determines how much compression can be retained.

### 4.3 RQ2: Adaptive Selection versus Fixed Budgets

Table 1: Fixed-budget and adaptive policies on 180 matched test inputs per configuration. CTS and observed Harm are percentages; higher CTS and lower Harm are preferred. The dimensionless descriptive score  T^{\mathrm{rel}}_{0.10}  is normalized to certified fixed within each configuration (baseline 1; higher is preferred). Bold marks the highest score in each row, including ties;  \dagger  marks test Harm above 10%. Individual fixed-budget columns report test outcomes without certification; certified-policy selection uses independent calibration data. Certified fixed and DiffContext use  \alpha=0.10 ,  \delta=0.01 ; certified fixed selects 0.50 for HotpotQA–RECOMP and full context otherwise.

      Dataset Compressor Fixed 0.25 Fixed 0.50 Fixed 0.75 Certified fixed DiffContext (certified)  CTS Harm  T^{\mathrm{rel}}_{0.10}  CTS Harm  T^{\mathrm{rel}}_{0.10}  CTS Harm  T^{\mathrm{rel}}_{0.10}  CTS Harm  T^{\mathrm{rel}}_{0.10}  CTS Harm  T^{\mathrm{rel}}_{0.10}   HotpotQA BM25 74.23 21.11† 0.474 50.61 9.44 1.260 27.16 8.89 1.144 0.00 0.00 1.000 22.66 6.67 1.136  Dense 74.13 22.22† 0.450 50.56 15.00† 0.667 27.78 6.67 1.167 0.00 0.00 1.000 14.47 5.56 1.093  LongLLMLingua 83.02 46.67† 0.214 67.28 40.56† 0.247 38.14 25.56† 0.391 0.00 0.00 1.000 3.07 2.22 1.025  Selective Context 68.13 32.78† 0.305 38.25 19.44† 0.514 16.41 5.00 1.109 0.00 0.00 1.000 14.88 6.67 1.089  RECOMP 68.77 16.11† 0.510 43.33 10.00 1.000 18.91 3.89 0.934 43.33 10.00 1.000 39.81 7.78 1.006  MuSiQue Dense 73.87 25.00† 0.400 50.03 15.56† 0.643 25.26 8.89 1.134 0.00 0.00 1.000 15.29 6.11 1.095  LongLLMLingua 88.19 43.33† 0.231 74.51 40.56† 0.247 47.36 31.11† 0.321 0.00 0.00 1.000 6.00 1.11 1.054  Selective Context 69.67 42.22† 0.237 40.03 29.44† 0.340 17.13 11.67† 0.857 0.00 0.00 1.000 8.11 6.67 1.049  RECOMP 70.55 18.33† 0.546 44.52 10.56† 0.947 19.33 6.67 1.116 0.00 0.00 1.000 15.58 2.22 1.127  ProcessBench Dense 54.13 36.67† 0.273 38.92 34.44† 0.290 21.46 26.67† 0.375 0.00 0.00 1.000 5.06 2.78 1.040  LongLLMLingua 50.23 44.44† 0.225 40.50 43.33† 0.231 29.18 42.22† 0.237 0.00 0.00 1.000 0.74 0.00 1.007  Selective Context 49.94 39.44† 0.254 29.37 35.56† 0.281 11.61 27.78† 0.360 0.00 0.00 1.000 0.00 0.00 1.000  Mean across configurations 68.74 32.36 0.343 47.33 25.32 0.556 24.98 17.09 0.762 3.61 0.83 1.000 12.14 3.98 1.060

Under the same independent certification requirement, DiffContext increases mean CTS from 3.61% to 12.14%, with higher savings in most configurations (Table 1). Certified fixed returns full context in all but one configuration, whereas DiffContext retains positive savings in eleven. This difference highlights the benefit of input-dependent allocation: adaptive policies can preserve more context where predicted harm is high and compress more aggressively elsewhere, instead of applying one retention budget to every input. DiffContext also exceeds the certified-fixed reference on the relative score in most configurations. The full-context fallback of certified fixed budgets indicates that none of the tested uniform compression budgets passed the certification procedure in those configurations; adaptive allocation nevertheless recovers savings under the same requirement.

Against uncalibrated fixed budgets, DiffContext achieves a higher risk-priority relative score in most settings, including eight of twelve configurations against Fixed 0.75. Although this fixed budget yields greater mean token savings, its test harm exceeds the limit in half of the configurations, whereas DiffContext has no observed exceedances. Consequently, DiffContext obtains a higher mean relative score, 1.060 versus 0.762. The comparison shows how input-dependent selection preserves useful compression while reducing the harm associated with a uniform budget.

### 4.4 RQ3: The Role of Independent Risk Certification

Table 2: Independent certification applied to the same frozen adaptive candidate family on 180 matched test inputs per configuration. CTS and observed Harm are percentages;  T^{\mathrm{rel}}_{0.10}  is dimensionless and uses the same certified-fixed reference as Table 1. Higher CTS and scores and lower Harm are preferred. Bold marks the higher paired score;  \dagger  marks observed test Harm above 10%. Mean excess is  \max(\mathrm{Harm}-10,0)  in percentage points, averaged over all twelve configurations.

      Dataset Compressor Fit-only (uncertified) DiffContext (certified)  CTS Harm  T^{\mathrm{rel}}_{0.10}  CTS Harm  T^{\mathrm{rel}}_{0.10}   HotpotQA BM25 38.19 8.89 1.202 22.66 6.67 1.136  Dense 50.18 17.22† 0.581 14.47 5.56 1.093  LongLLMLingua 19.78 15.00† 0.667 3.07 2.22 1.025  Selective Context 35.70 18.89† 0.529 14.88 6.67 1.089  RECOMP 42.95 8.33 1.015 39.81 7.78 1.006  MuSiQue Dense 40.62 17.22† 0.581 15.29 6.11 1.095  LongLLMLingua 36.11 16.11† 0.621 6.00 1.11 1.054  Selective Context 27.92 16.67† 0.600 8.11 6.67 1.049  RECOMP 42.16 11.11† 0.900 15.58 2.22 1.127  ProcessBench Dense 24.46 16.11† 0.621 5.06 2.78 1.040  LongLLMLingua 9.40 7.22 1.055 0.74 0.00 1.007  Selective Context 20.18 15.56† 0.643 0.00 0.00 1.000  Mean across configurations 32.30 14.03 0.751 12.14 3.98 1.060

Table 2 compares two policy-selection procedures using the same fitted predictor, cost estimator, and frozen adaptive candidate family. Fit-only selection uses fit-set outcomes, whereas DiffContext selects a policy through independent calibration. DiffContext reduces mean test harm from 14.03% to 3.98%, while the number of configurations exceeding the observed harm limit falls from nine to zero. Mean harm excess likewise falls to zero.

This reduction comes with lower CTS, reflecting more conservative budget allocation. Nevertheless, the mean relative score increases from 0.751 to 1.060, with DiffContext achieving a higher score in most configurations under the risk-priority criterion. These results highlight the trade-off between compression savings and harm: while fit-only selection achieves greater savings, it more frequently exceeds the harm limit, whereas DiffContext retains compression benefits at lower observed harm. Furthermore, Appendix E shows that restricted-feature controls achieve comparable savings under the same certification procedure, while the full predictor yields slightly lower mean observed harm.

### 4.5 RQ4: Task-Model Expenditure and Amortization

Figure 4: Task-model expenditure relative to full context. (a) Online expenditure ratios. (b) Ratios after amortizing fit-label token expenditure over deployment inputs; lines and bands show medians and interquartile ranges across compressors within each dataset. Lower ratios are better, and values below the dashed parity line indicate savings. This partial cost accounting excludes compressor compute, calibration, predictor fitting, and controller execution.

The preceding experiments measure compression benefits through token counts. Since input and output tokens have different prices, we price them separately to assess task-model expenditure. All eleven configurations with nonzero compression reduce online expenditure to 0.61–0.99 times that of full-context inference (Figure 4a). Generating fit labels introduces an upfront token expenditure, which these online savings offset after approximately 640–14,000 deployment inputs (Figure 4b). As deployment volume grows, the fit-label expenditure allocated to each input decreases, and the amortized expenditure ratio approaches the online ratio. Thus, per-input savings determine the long-run expenditure reduction, while deployment scale determines when the initial fit-label expenditure is fully recovered through cumulative savings on task-model inference. When independent calibration is included, the break-even volume increases from 640–14,000 to 1,917–49,922 deployment inputs (Appendix G). Calibration evaluates every candidate policy on the 180 calibration inputs, so it can cost as much as generating the fit labels.

## 5 Related Work

#### Context compression.

Context compression reduces task-model input by selecting or summarizing content (Li et al., 2025). Text-filtering methods decide what to retain (Chung et al., 2024; Jiang et al., 2023; Liskavets et al., 2025; Zhang et al., 2025): Selective Context uses self-information, LongLLMLingua uses question relevance, and LLMLingua-2 learns token-level retention (Li et al., 2023; Jiang et al., 2024; Pan et al., 2024). Summarization and task-oriented reformulation provide other ways to preserve useful information, including RECOMP’s task-feedback-trained compressor (Lee et al., 2024; Xu et al., 2024; Zhao et al., 2025; Cheng et al., 2024). DiffContext leaves content selection to these compressors and instead controls the requested retention budget.

#### Adaptive resource allocation.

Input-dependent methods also vary the amount of context or computation used (Yue et al., 2025). AdaComp predicts how many retrieved documents a query needs (Zhang et al., 2024); RouteLLM routes between models, while Conformal Thinking calibrates reasoning-time computation (Ong et al., 2025; Wang et al., 2026). PoC predicts normalized task-performance retention relative to full context and selects the smallest retention ratio meeting a predicted performance floor for an existing compressor (Zhao et al., 2026). Instead, DiffContext learns harm scores from binary harm labels and constructs budget policies by minimizing predicted cost plus a weighted harm score. Independent calibration then selects a deployment policy from a policy family frozen before calibration, providing a finite-sample population-harm guarantee under the stated sampling assumptions.

#### Statistical risk control.

Conformal Risk Control calibrates predictive rules for bounded losses, with monotonicity required in its basic formulation (Angelopoulos et al., 2024). Learn then Test instead constructs candidate rules before calibration and tests them against a risk requirement (Angelopoulos et al., 2025). DiffContext uses its fixed-sequence testing procedure to select among frozen budget policies; the resulting guarantee does not require their population risks to vary monotonically along the prespecified policy testing sequence.

## 6 Conclusion

DiffContext uses offline task feedback to construct input-dependent budget policies for a frozen compressor and task model, then selects a deployment policy through independent calibration. Under i.i.d. calibration and deployment sampling, fixed-sequence testing provides a finite-sample population-harm guarantee for the selected policy. Across twelve configurations, DiffContext retains useful compression in most settings and improves token reduction over certified fixed budgets. These results show that risk control need not impose one retention budget on every input. In future work, we will incorporate measured compressor execution costs into the budget-selection objective and evaluate whether richer semantic features improve allocation enough to justify their additional inference cost.

### AI use statement

We have not used generative AI tools to generate synthetic data, develop theoretical models, formulate or prove mathematical claims, propose or refine hypotheses, design or implement the methodology, or interpret results; these tasks were performed by the authors, and the remaining tasks requiring disclosure are not applicable to this work. We used generative AI tools to edit the manuscript for readability, to brainstorm phrasing and structure, and to format references. All AI-assisted edits were reviewed and verified by the authors. We take responsibility for the final content of this work, including text, claims, and artifacts produced with the aid of generative AI.
