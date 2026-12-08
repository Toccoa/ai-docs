# 原文存档｜Equal Predictive Information, Unequal Context Utilization: Evidence Structure in Long-Context Language Models

> 来源：arXiv（AAAI 2027 接收）　｜　日期：2026-12-04
> 原文链接：https://arxiv.org/abs/2612.07339
> 说明：本文件为原文存档（arXiv HTML 清洗，正文自 Abstract 起、References 前止），供与中文译文对照。

---

# Equal Predictive Information, Unequal Context Utilization: Evidence Structure in Long-Context Language Models

## Abstract

Long-context evaluations often treat token length as a proxy for capacity, although equal-length contexts can differ in predictive information and evidence structure. Using standard conditional mutual information, denoted Contextual Predictive Information (CPI), we separate the Bayes log-loss benefit of context from a model-specific utilization gap. The exact Contextual Information Frontier (CIF) is the descriptive, resource-conditioned zero-gain surface where incremental CPI equals the incremental gap; a separately fitted model predicts held-out gaps. We find that (i) hidden-representation differential entropy is not identifiable from model behavior under invertible reparameterizations; (ii) at fixed CPI, higher evidence order and answer-like distractors increase the utilization gap, with effects attenuated but not eliminated by model scale; and (iii) evidence-structure variables predict held-out gaps better than context length or comparably parameterized task descriptors. In the primary one-bit-CPI comparison, increasing jointly necessary XOR shares from one to eight raised the gap by .64 bits for a 20M-parameter model and .33 bits for a 310M-parameter model. The held-out estimator reduced RMSE by 63% relative to length alone and 46% relative to a matched raw task-descriptor baseline. Natural-carrier experiments reproduced the controlled trends, external tasks provided directional evidence only because their CPI and evidence order were unobserved. Thus CPI bounds available benefit, while evidence structure and resources shape how much finite models realize.

1 School of Information Management, Nanjing University, China

2 School of Public Administration, Nanjing University of Finance & Economics, China

3 Institute for Intelligent Government Services, Nanjing University of Finance & Economics, China

4 Baidu Inc, Beijing, China

shuzhou@smail.nju.edu.cn, fantao0916@gmail.com

### Introduction

An 8K-token context may contain one decisive sentence, several dispersed records that must be combined, or thousands of answer-like but irrelevant statements. Equal-length contexts can therefore differ in both task-relevant information and evidence structure. Yet maximum context length and token count remain the dominant coordinates for comparing long-context language models, conflating information availability, evidence interaction, distance, and semantic interference. Nominal window size is consequently an unreliable measure of effective context capacity.

Window-extension methods use continued pretraining and positional rescaling to admit longer inputs ( Xiong et al. 2024 ; Peng et al. 2024 ; Zhou et al. 2026g ) , while controlled evaluations continue to reveal positional failures, distractor sensitivity, and gaps between nominal and effective context length ( Liu et al. 2024 ; Hsieh et al. 2024 ; Zhou et al. 2026f ) . Most closely, Shi et al. (2026) decompose long-context loss into Bayes risk and approximation loss and derive a data-dependent optimal length. We treat that decomposition and its zero-gain condition as prior art. What remains unresolved is how evidence structure changes the finite-model gap when predictive information is held fixed, and whether hidden-space entropy is identifiable from model behavior.

[图注] Figure 1: The Contextual Information Frontier. (A) Equal-length contexts vary in evidence structure. (B) Context helps when incremental CPI Δ ​ B \Delta B exceeds the incremental utilization gap Δ ​ A \Delta A ; equality defines the descriptive zero-gain boundary. (C) Evidence structure and resources support a held-out estimator of that boundary.

We organize these questions with the Contextual Information Frontier (CIF; Figure  1 ). We use Contextual Predictive Information (CPI), the standard conditional mutual information between a target and additional context given a query, as the Bayes log-loss benefit made available by context. A model-specific utilization gap measures the remaining distance to the conditional Bayes predictor. The exact CIF is the resource-conditioned zero-gain surface where incremental CPI equals the incremental utilization gap; it describes observed behavior. Our predictive question is whether that gap can be estimated on held-out conditions from evidence structure and model resources, without using their losses.

Our contributions are threefold:

(1) We show that hidden-state differential entropy is not identifiable from input–output behavior under invertible reparameterizations, while remaining potentially useful under a fixed representation convention.

(2) We construct matched equal-CPI contexts that vary the number and placement of jointly necessary evidence units and the surrounding nuisance, and show that these factors separate finite-model utilization gaps within controlled operation families.

(3) We fit evidence-structure predictors on training cells and evaluate them on held-out context structures and model scales, excluding target-cell losses until final evaluation.

### Related Work

#### Long-Context Scaling and Evaluation

Continual pretraining, length curricula, and positional extrapolation extend nominal windows: effective long-context scaling studies data mixtures and curricula ( Xiong et al. 2024 ; Zhou et al. 2026a ) , while YaRN and LongRoPE extend rotary-position models through rescaling ( Peng et al. 2024 ; Ding et al. 2024 ; Zhou et al. 2026c ) . Evaluation work instead measures effective use. LongBench spans bilingual single- and multi-document tasks ( Bai et al. 2024 ) ; Lost in the Middle isolates positional sensitivity ( Liu et al. 2024 ) ; RULER adds multi-hop tracing and aggregation ( Hsieh et al. 2024 ) ; and controlled studies expose degradation from irrelevant padding or the removal of literal question–evidence matches ( Levy et al. 2024 ; Modarressi et al. 2025 ; Zhou et al. 2026b ; Zhou et al. 2025b ; Zhou et al. 2025a ; Zhou and Zhou 2025 ) . These studies show that models may admit tokens they cannot use, but their evaluations often vary information, location, reasoning structure, and nuisance jointly. Our controls hold information supply fixed while varying evidence structure.

#### Information-Theoretic Accounts

General scaling accounts relate loss to data, model scale, and intrinsic dimension ( Bahri et al. 2024 ; Zhou et al. 2026b ) , while bipartite mutual information characterizes regional long-range dependence ( Chen et al. 2025 ; Zhou et al. 2026d ) . Most closely, Shi et al. (2026) decompose cross entropy into Bayes risk and approximation loss. Their S ntp ​ ( l ) = H ⁡ ( P 0 ) − H ⁡ ( P l ) S\_{\mathrm{ntp} }(l)=H(P\_{0})-H(P\_{l}) is the next-token special case of CPI, and their critical point is the one-dimensional differential analogue of the finite-difference balance Δ ​ B = Δ ​ A \Delta B=\Delta A . These identities are prior art. We instead show that hidden entropy is not coordinate invariant, isolate evidence order, reach, and nuisance at fixed CPI, and predict held-out utilization gaps from evidence structure and resources.

#### Context Selection and Compression

Retrieval and compression increase useful-evidence density and reduce inference cost ( Xu et al. 2024 ; Zhou et al. 2026e ; Zhou et al. 2026j ; Zhou et al. 2026h ; Zhou et al. 2026i ) ; LongLLMLingua uses question-aware pruning to reduce information dilution and positional bias ( Jiang et al. 2024 ) . These methods rely on model- or compressor-specific importance scores rather than quantifying the task-relevant information retained or the evidence units that must be combined. Our framework characterizes those quantities and evaluates evidence-preserving selection, but does not introduce a new retriever or compressor.

### From Representation Entropy to Predictive Information

#### Representation Entropy Is Not Behaviorally Intrinsic

Let a model contain an intermediate representation Z = f θ ​ ( Q , C ) Z=f\_{\theta}(Q,C) followed by a map g θ g\_{\theta} . A continuous hidden-space entropy may be useful under a fixed representation convention, but it cannot be an intrinsic property of the model’s behavior.

Proposition 1. For any invertible differentiable map T T , the reparameterized representation Z ′ = T ⁡ ( Z ) Z^{\prime}=T(Z) and downstream map g θ ′ = g θ ∘ T − 1 g^{\prime}\_{\theta}=g\_{\theta}\circ T^{-1} produce the same output distribution for every input, whereas

In particular, if T ⁡ ( Z ) = A ​ Z T(Z)=AZ for invertible A A , then h ⁡ ( A ​ Z ) = h ⁡ ( Z ) + log ⁡ | det A | h(AZ)=h(Z)+\log|\det A| .

Proof. Substitution gives g θ ′ ​ ( Z ′ ) = g θ ​ ( T − 1 ​ ( T ⁡ ( Z ) ) ) = g θ ​ ( Z ) g^{\prime}\_{\theta}(Z^{\prime})=g\_{\theta}(T^{-1}(T(Z)))=g\_{\theta}(Z) , so all logits and losses are unchanged. The entropy statement follows directly from the change-of-variables density p Z ′ ​ ( z ′ ) = p Z ​ ( T − 1 ​ ( z ′ ) ) ​ | det J T − 1 ​ ( z ′ ) | p\_{Z^{\prime} }(z^{\prime})=p\_{Z}(T^{-1}(z^{\prime}))|\det J\_{T^{-1} }(z^{\prime})| . QED.

We verified this construction between the final normalization and language-model head by replacing the head matrix W W with W ​ A − 1 WA^{-1} . Table  5 reports unchanged behavior to numerical precision while coordinate entropy and covariance effective rank varied substantially. The proposition does not invalidate representation entropy as a proxy under a specified gauge; it rules out universal comparison without that convention.

#### Contextual Predictive Information

Let Q Q denote a query, task instruction, or always-visible recent context; let C l C\_{l} denote additional context of length l l ; and let Y Y denote the answer or next token. For the data distribution p p and model q θ q\_{\theta} , define

and, for compactness, denote the standard conditional mutual information as Contextual Predictive Information:

We use CPI as task-conditioned shorthand for standard conditional mutual information. Because it is defined from observable distributions, it is invariant to hidden-coordinate changes. With a fixed recent suffix as Q Q and a more distant prefix as C l C\_{l} , CPI specializes to S ntp S\_{\mathrm{ntp} } in next-token prediction; with a question as Q Q , it measures the value of a document segment for answering Y Y .

Identity 1 (conditional cross-entropy decomposition). Restating the standard Bayes-risk decomposition in this notation, model log loss satisfies

where

Proof. Conditional cross entropy gives

Substituting H ⁡ ( Y ∣ Q , C l ) = H ⁡ ( Y ∣ Q ) − I ⁡ ( Y ; C l ∣ Q ) H(Y\mid Q,C\_{l})=H(Y\mid Q)-I(Y;C\_{l}\mid Q) yields the result. QED.

Thus B ⁡ ( l ) B(l) is an information supply determined by the task distribution, whereas A θ ​ ( l ) A\_{\theta}(l) is a model-dependent utilization gap. For evaluation, let the directly measurable contextual gain be

The identity immediately gives

This identity separates potential benefit from realized benefit. In particular, B ⁡ ( l ) B(l) is nonnegative, but G θ ​ ( l ) G\_{\theta}(l) can be negative when context increases the utilization gap by more than its information supply.

The KL term A θ A\_{\theta} is deliberately not called an integration cost. It contains every source of mismatch between the conditional data distribution and the evaluated model, including calibration, optimization, prompting, label bias, and distribution shift. Evidence-structure variables below are therefore candidate predictors of the utilization gap, not a decomposition of that gap into causal computational costs.

### The Contextual Information Frontier

#### Minimum Sufficient Evidence Order

CPI alone does not specify how many pieces of evidence must be jointly present. We fix a partition C = ( C 1 , … , C m ) C=(C\_{1},\ldots,C\_{m}) before model evaluation: one formatted share, relation, or aggregate item is one unit in synthetic tasks; one generator-labeled atomic record is one unit in natural-carrier tasks; and an external task receives a K ϵ K\_{\epsilon} value only when compatible gold evidence units are available. For I ⁡ ( Y ; C ∣ Q ) > 0 I(Y;C\mid Q)>0 and tolerance ϵ \epsilon , define the minimum sufficient evidence order

We set K ϵ = 0 K\_{\epsilon}=0 when I ⁡ ( Y ; C ∣ Q ) = 0 I(Y;C\mid Q)=0 . Main results use ϵ = .05 \epsilon=.05 , with the partition held fixed and sensitivity evaluated at ϵ ∈ { 0 , .05 , .10 } \epsilon\in\{0,.05,.10\} . Hereafter K K and S S abbreviate K .05 K\_{.05} and S .05 S\_{.05} . To make placement well defined when several minimum sets exist, let ℳ ϵ \mathcal{M}\_{\epsilon} be all qualifying sets of size K ϵ K\_{\epsilon} and define the evidence reach

with remaining ties broken by a fixed lexicographic rule. Unlike within-set diameter, this query-to-farthest-evidence definition remains meaningful for K ϵ = 1 K\_{\epsilon}=1 . We pair it with nuisance load N N , the number of generator-labeled distractor units conditionally independent of Y Y given the query and planted evidence. Generic document entropy is not treated as noise; on natural text, N N is used only for controlled distractors or compatible evidence annotations.

K ϵ K\_{\epsilon} measures evidential interaction order, not general computational complexity. It does not encode the operation type, reasoning depth, or algorithmic difficulty: a single unit may contain a hard cryptographic problem, whereas eight units may require only counting. Its value also depends on the predeclared evidence partition. The empirical hypothesis is only that K ϵ K\_{\epsilon} , S ϵ S\_{\epsilon} , and N N help predict A θ A\_{\theta} , and that data D D and parameters P P attenuate some associations. This hypothesis is falsifiable and is not a consequence of Identity 1. The secret-sharing construction below identifies the order effect within one operation family because a direct bit and a k k -share XOR have the same CPI, answer distribution, length, evidence reach, and record template while differing in the number of jointly necessary units. Table  1 summarizes how these quantities map to experimental controls and observations.

[图注] Table 1: Theory experiment map. B B and the Bayes loss are exact on generated tasks; G G and A A are behavioral; K ϵ , S ϵ , N K\_{\epsilon},S\_{\epsilon},N are predeclared utilization-gap predictors.

#### Resource-Conditioned Frontier

For nested contexts C l ⊂ C l ′ C\_{l}\subset C\_{l^{\prime} } , define Δ ​ B = B ⁡ ( l ′ ) − B ⁡ ( l ) \Delta B=B(l^{\prime})-B(l) and Δ ​ A θ = A θ ​ ( l ′ ) − A θ ​ ( l ) \Delta A\_{\theta}=A\_{\theta}(l^{\prime})-A\_{\theta}(l) . The incremental model gain is exactly

For a context transition and resource setting x x , the exact surface is

We call this descriptive zero-gain surface the Contextual Information Frontier. It does not determine Δ ​ A θ \Delta A\_{\theta} before model evaluation. Additional context is beneficial when Δ ​ B > Δ ​ A θ \Delta B>\Delta A\_{\theta} and harmful when the inequality reverses; an optimal token length is one projection for a particular nesting order.

Prediction is a separate empirical hypothesis. For a condition z = ( B , K ϵ , S ϵ , N , D , P ) z=(B,K\_{\epsilon},S\_{\epsilon},N,D,P) , we fitted

using training cells only. For a held-out transition x : z → z ′ x:z\rightarrow z^{\prime} , we computed Δ ​ A ^ ϕ ​ ( x ) = A ^ ϕ ​ ( z ′ ) − A ^ ϕ ​ ( z ) \widehat{\Delta A}\_{\phi}(x)=\widehat{A}\_{\phi}(z^{\prime})-\widehat{A}\_{\phi}(z) and the predicted frontier

The target condition’s NLL, observed gain, and observed utilization gap are excluded from fitting and frontier construction; they are revealed only for final evaluation. Thus ℱ θ \mathcal{F}\_{\theta} describes observed behavior, whereas ℱ ^ ϕ \widehat{\mathcal{F} }\_{\phi} can make a held-out prediction. The preregistered empirical tests are whether equal-CPI conditions separate with K ϵ K\_{\epsilon} , answer-like distractors raise the gap more than random padding, resources attenuate these associations without changing B B , and ( B , K ϵ , S ϵ , N , D , P ) (B,K\_{\epsilon},S\_{\epsilon},N,D,P) predict held-out gaps better than ( l , D , P ) (l,D,P) .

### Experimental Design

#### Noisy Secret-Sharing Context

We sampled Y ∼ Bernoulli ⁡ ( 1 / 2 ) Y\sim\mathrm{Bernoulli}(1/2) , formed E = Y ⊕ ε E=Y\oplus\varepsilon with ε ∼ Bernoulli ⁡ ( p ) \varepsilon\sim\mathrm{Bernoulli}(p) , and encoded E E into k k -of- k k XOR shares by sampling X 1 , … , X k − 1 X\_{1},\ldots,X\_{k-1} uniformly and setting

The context therefore supplies exactly B = 1 − H 2 ​ ( p ) B=1-H\_{2}(p) bits of CPI. All k k shares recover E E , whereas every strict subset is independent of it, so p p controls CPI and k = K ϵ k=K\_{\epsilon} for all tested tolerances. This identifies evidence order within the parity family, not general computational complexity. Table  2 summarizes the tested CPI, order, length, placement, and nuisance levels. Paired examples matched labels, placement templates, token and record counts, token marginals, and nuisance load; K K comparisons additionally used matched S S templates. A fractional-factorial mixture estimated the prespecified main effects and K × P K\!\times\!P , K × D K\!\times\!D , and N × P N\!\times\!P interactions. Label permutation, evidence deletion, and share-order randomization tested for shortcuts.

[图注] Table 2: Summary of experimental configurations and held-out protocols.

[图注] Figure 2: Orthogonal control of information and evidence order. Points and bars show means across three seeds; error bars are 95% model/seed/example-bootstrap intervals. Panels vary (A) CPI at fixed length and structure, (B) evidence order at fixed CPI, and (C) distractor type at fixed CPI and order.

#### Natural-Carrier and External Tasks

The Natural-Carrier CIF benchmark embedded per-example randomized entity–attribute relations in SQuAD paragraphs ( Rajpurkar et al. 2016 ) , preventing parametric recall from determining the target. Generator-defined atomic records served as evidence units, while lookup, relational, secret-sharing, contradictory, and redundant variants manipulated interaction and nuisance. Uniform 4- or 16-way candidates enabled exact forced-choice probabilities and CPI, with 2K/8K/16K contexts paired by carrier and evidence location. For external validity, we used RULER document QA, word extraction, and variable tracking ( Hsieh et al. 2024 ) , plus LongBench single- and multi-document QA ( Bai et al. 2024 ) . Because CPI and K ϵ K\_{\epsilon} are unobserved on these external tasks, they test only whether query-aware evidence retention outperforms equal-budget recent truncation and whether stronger models better tolerate distributed or noisy evidence.

#### Implementation Details

##### Models, scoring, and uncertainty.

Table  2 summarizes the configurations. Scratch models used decoder-only Transformers with rotary positions and a shared SentencePiece vocabulary ( Vaswani et al. 2017 ; Su et al. 2024 ; Kudo and Richardson 2018 ) . Each model-scale seed was trained once on the mixed-condition distribution, with intermediate checkpoints providing the data-scale axis. Open models were scored deterministically under a common prompt using normalized full-label probabilities. All scratch seeds shared paired evaluation IDs. Because open checkpoints lack training-seed replication, three fixed evaluation shards exposed sample heterogeneity but were not treated as independent seeds; figures report complete-sample means.

All intervals are two-sided 95% percentile intervals from 10,000 stratified multilevel bootstrap replicates. We resampled applicable model/checkpoint, seed, task-cell, and paired-example levels within task-family × \times architecture strata; benchmark summaries also resampled held-out task families. Paired contrasts and RMSE comparisons shared resampled IDs. Planned contrasts report paired standardized mean differences d z d\_{z} ; tests are two-sided with raw and within-family Holm-adjusted p p values. Losses were computed in nats and divided by log ⁡ 2 \log 2 when reported in bits.

##### Inferential model.

For example i i , cell c c , seed s s , model/checkpoint m m , architecture a a , and task family f f , let k = log 2 ⁡ K k=\log\_{2}K , n = log ⁡ ( 1 + N ) n=\log(1+N) , d = log ⁡ D d=\log D , p = log ⁡ P p=\log P , and 𝐱 = ( B , k , S ~ , n , 𝐓 , d , p , k ​ p , k ​ d , n ​ p ) \mathbf{x}=(B,k,\widetilde{S},n,\mathbf{T},d,p,kp,kd,np) . The confirmatory mixed model was:
 A i ​ f ​ a ​ m ​ c ​ s = β 0 + β → T ​ 𝐱 + γ a + u i ​ f ​ a ​ m ​ c ​ s + ε A\_{ifamcs}=\beta\_{0}+\vec{\beta}^{\rm T}\mathbf{x}+\gamma\_{a}+u\_{ifamcs}+\varepsilon .
 𝐓 \mathbf{T} contains two nuisance-type indicators, S ~ \widetilde{S} is normalized evidence reach, the last three entries of 𝐱 \mathbf{x} are the prespecified interactions, and γ a \gamma\_{a} is a fixed architecture effect. The term u i ​ f ​ a ​ m ​ c ​ s = b f + b m ⁡ ( a ) + b s ⁡ ( m ) + b c + b i ⁡ ( c ) u\_{ifamcs}=b\_{f}+b\_{m(a)}+b\_{s(m)}+b\_{c}+b\_{i(c)} collects Gaussian random intercepts for family, model, seed, cell, and example. Continuous predictors were standardized using training-fold statistics. We fitted by restricted maximum likelihood with nloptwrap , required a nonsingular fit and scaled gradients below 10 − 3 10^{-3} , used Satterthwaite fixed-effect tests and reconstructed planned contrasts on the original bit scale.

[图注] Table 3: Prespecified contrasts and interactions. Endpoint rows report paired d z d\_{z} ; interaction rows report standardized β \beta . Replicates are training seeds except for the 4B intervention, which uses three fixed evaluation shards.

[图注] Figure 3: Observed boundary and nested held-out prediction. (A–B) Measured incremental gain over evidence order and nuisance load for two model scales; the black contour is the descriptive ℱ θ \mathcal{F}\_{\theta} . (C) Outer-fold predictions after all tuning in grouped inner folds; brackets give 95% hierarchical-bootstrap RMSE intervals.

##### Prediction and held-out evaluation.

The predictor f ϕ f\_{\phi} used monotone cubic I-splines for ( B , k , S ~ , n , d , p ) (B,k,\widetilde{S},n,d,p) , the three interactions, and the same hierarchy. Each smooth used a second-difference L 2 L\_{2} penalty and nonnegative increments; grouped five-fold inner CV selected 4/5/6 basis functions and penalties from 10 − 4 10^{-4} to 10 3 10^{3} . The selected models had median effective degrees of freedom 17.6 (IQR 16.9–18.4) and were fitted by L-BFGS-B. The squared-error XGBoost comparator used 2,000-round caps and 50-round early stopping; inner CV selected learning rate { .02 , .05 , .10 } \{.02,.05,.10\} , depth { 2 , 3 , 4 } \{2,3,4\} , minimum child weight { 5 , 10 , 20 } \{5,10,20\} , and L 2 L\_{2} penalty { 1 , 10 } \{1,10\} , with row and column subsampling fixed at .8.

All feature construction, standardization, tuning, and early stopping occurred within inner folds. Outer folds held out length, ( B , K ) (B,K) , nuisance type, model/checkpoint scale, task family, or architecture. Baselines used l l , ( l , D , P ) (l,D,P) , ( B , D , P ) (B,D,P) , labeled-evidence density, retrieval/count/position summaries, or raw task descriptors, with the same basis candidates and an 18-effective-degree-of-freedom cap. Analytic Δ ​ B \Delta B was supplied only to predictors containing B B ; target-fold NLL never entered tuning and was revealed only after predictions were frozen.

### Results

#### Equal-CPI Controls Separated Evidence Order

At fixed length, evidence order, reach, and nuisance, contextual gain increased with CPI (Figure  2 A). At one-bit CPI and matched controls, raising evidence order from K = 1 K=1 to K = 8 K=8 increased the utilization gap by .64 bits for the 20M model and .33 bits for the 310M model (Figure  2 B; Table  3 ). Answer-like distractors likewise produced larger gaps than random padding, with a .25-bit contrast for the 82M model (Figure  2 C; Table  3 ). Evidence-deletion and label-permutation controls remained near zero. Thus model scale attenuated but did not eliminate sensitivity to evidence order and nuisance.

#### Resource-Conditioned Boundaries and Prediction

Figure  3 A–B maps incremental gain over evidence order K K and nuisance load N N while holding Δ ​ B = .55 \Delta B=.55 bits fixed. Additional context was beneficial in 71% of cells for the 20M model and 96% for the 310M model, with the zero-gain contour retreating to only the most demanding conditions at larger scale; increasing training from .25B to 2B tokens produced the same shift at fixed parameter count. Figure  3 C evaluates the frozen estimator on outer-fold observations whose NLL was excluded from fitting and tuning: evidence-structure prediction achieved RMSE .094 [.084,.104], versus .251 [.233,.269] for length alone. Thus A–B describe the observed boundary, whereas C shows that its resource-dependent shift can be predicted out of sample.

[图注] Figure 4: Natural-language validation and intervention. Bars show complete-sample means; error bars are 95% task-cell/example-bootstrap intervals. Panels compare (A) evidence order at equal CPI, (B) distractor type at equal length, (C) evidence-selection methods, and (D) external benchmark scores.

Evidence Structure Improved Held-Out Prediction. 
Table  4 quantifies six outer protocols. The gap predictor reduced mean RMSE to .094 [.084,.104], compared with .251 [.233,.269] for length, .207 [.191,.223] for conventional ( l , D , P ) (l,D,P) scaling, and .175 [.161,.189] for comparably parameterized raw task descriptors—reductions of 62.5%, 54.6%, and 46.3%, respectively (all Holm-adjusted p ≤ 1.15 × 10 − 11 p\leq 1.15\times 10^{-11} ). It was statistically indistinguishable from the boosted tree using the same evidence variables (.090 [.081,.099]; paired difference .004 [ − .003 -.003 ,.011], p = .272 p=.272 ), indicating that the variables rather than the spline form drove the improvement. Leave-one-family-out and leave-one-architecture-out RMSEs remained .112 and .106, while R 2 R^{2} and Spearman correlation increased from .14 to .79 and from .47 to .91 relative to length alone.

[图注] Table 4: Held-out contextual-gain prediction. Entries report outer-fold RMSE; brackets in the mean column are 95% hierarchical-bootstrap intervals. Family and architecture columns hold out the entire target group.

[图注] Table 5: Behavior-preserving hidden reparameterization. Invertible maps are applied before a compensating LM head; entropy is reported per coordinate and effective rank is computed from the hidden covariance.

#### Hidden Statistics Changed Without Behavioral Change

Table  5 verifies Proposition 1 by applying invertible maps before a compensating LM head. Across transformations, maximum logit error remained at most 5.2 × 10 − 6 5.2\times 10^{-6} and | Δ ​ NLL | |\Delta\mathrm{NLL}| at most 0.6 × 10 − 7 0.6\times 10^{-7} , while per-coordinate KDE entropy changed from 1.84 to as much as 3.92 and covariance effective rank fell from 716 to 211. Thus input–output behavior remained numerically unchanged even as representation statistics varied substantially, showing that hidden entropy and effective rank are not behaviorally identifiable without a fixed representation convention.

#### Natural-Carrier Results Followed the Controlled Direction

Natural carriers reproduced the controlled order and nuisance effects. Replacing direct evidence with four jointly necessary textual shares increased NLL by .34 for Qwen3-4B, with smaller effects at larger scales; hard entity-overlap distractors showed the same scale-attenuated pattern. Under the 2K-token intervention, query-aware selection reduced 4B NLL by .23, compared with .03 for recent truncation. At the same budget, it improved RULER and LongBench QA by 8.6 and 6.1 points, respectively. All reported contrasts remained significant after Holm adjustment. Because CPI and K ϵ K\_{\epsilon} are unavailable on the external tasks, those results provide directional evidence only.

### Conclusion

In controlled generative tasks, equal-CPI contexts produced different utilization gaps as evidence interaction order, placement, and nuisance changed, with effects attenuated but not eliminated by model scale. Behavior-preserving reparameterizations further showed that hidden differential entropy is not a representation-independent quantity, although it may remain useful under a fixed convention. CPI specifies the Bayes benefit available under log loss but not how much finite models realize. The exact CIF is a descriptive zero-gain boundary; the separately fitted gap model provides benchmark-specific held-out estimates. Natural-carrier experiments reproduced the controlled trends, whereas external tasks supplied directional evidence only because their CPI and evidence order were unavailable. Together, these results motivate evaluating predictive information and evidence structure separately from token length.

### Acknowledgments

This work is supported by National Natural Science Foundation of China (Grant No. 72574098, 72504122, 72074108) and Fundamental Research Funds for the Central Universities at Nanjing University (Grant No. 010814370338), Jiangsu Young Talents in Social Sciences and Tang Scholar of Nanjing University.