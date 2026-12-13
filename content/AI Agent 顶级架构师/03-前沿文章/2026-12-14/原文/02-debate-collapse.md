# 原文存档｜Beyond Debate Collapse: Evidential Aggregation in Multi-Agent Debate under Epistemic Uncertainty

> 来源：arXiv 2612.15896　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.15896
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Multi-agent debate (MAD) has emerged as a powerful paradigm for enhancing the reasoning capabilities of large language models. However, existing methods mainly rely on heuristic aggregation, implicitly assuming that majority agreement indicates correctness. This assumption fails to hold in majority-incorrect scenarios, where most agents initially support an incorrect answer, suppressing minority reasoning and driving premature convergence to incorrect consensus. We refer to this failure mode as debate collapse and trace this vulnerability to scalar confidence scores, which cannot separately represent an agent’s epistemic uncertainty and disagreements among agents. To address this issue, we propose EviMAD, the first training-free framework that reformulates multi-agent debate as evidential aggregation. Grounded in Dempster–Shafer Theory, EviMAD models agent beliefs as evidential mass functions to capture epistemic uncertainty and represents disagreements among agents as epistemic conflict. In addition, we introduce reliability calibration and trust evolution into multi-round interaction, enabling reliable evidential aggregation. Extensive experiments on six benchmarks demonstrate that EviMAD consistently outperforms state-of-the-art MAD baselines, achieving a 4.00% average accuracy gain. Further analysis shows that EviMAD effectively mitigates debate collapse and progressively recovers from incorrect early majorities.

1College of Systems Engineering, National University of Defense Technology, China

2HiTZ Center, University of the Basque Country (EHU), Spain

{lizituonudt, sunjianbin, chen_gz, songqi, kayyang27}@nudt.edu.cn,
{a.soroa, e.agirre}@ehu.eus

### 1 Introduction

Multi-agent debate (MAD) has recently gained attention as an effective framework for improving the reasoning reliability of large language models (LLMs) (Liu et al. 2025b; Tian et al. 2026; Kaesberg et al. 2025). By enabling iterative argument exchange among multiple agents, MAD is particularly effective for complex reasoning tasks (Guo et al. 2024; Shi et al. 2025; Du et al. 2024b).

However, existing MAD frameworks often rely on heuristic aggregation, such as voting or consensus-based selection (Wang et al. 2023; Lin and Hooi 2025), which implicitly treats agreement as evidence of correctness. This assumption fails in majority-incorrect(MI) scenarios, where multiple agents share similar misconceptions. As a result, incorrect majority opinions may overwhelm correct minority reasoning signals, leading to premature convergence on erroneous consensus. We refer to this failure mode as debate collapse, where multi-agent interaction degenerates into reinforcing the majority opinion rather than collective reasoning.

A central reason for debate collapse is that current aggregation methods lack a structured representation of uncertainty (Pandey et al. 2026; Zhu et al. 2026; Zhang et al. 2025). In many MAD frameworks, agent beliefs are compressed into scalar confidence scores over predefined candidate labels (Choi et al. 2025; Yi et al. 2025). Such representations cannot explicitly distinguish an agent’s epistemic uncertainty about its own reasoning from inter-agent disagreements. As a result, aggregation mechanisms may prematurely favor majority opinions, suppressing minority reasoning despite its potential correctness.

To mitigate this issue, we introduce EviMAD, the first framework to reformulate multi-agent debate as evidential aggregation under epistemic uncertainty. Inspired by Dempster–Shafer Theory (DST) (Shafer 1992), EviMAD adopts a restricted evidential representation that assigns belief mass to singleton hypotheses and an explicit ignorance state Θ, enabling a principled distinction between inherent ignorance and epistemic conflict. By preserving uncertainty during evidential aggregation, EviMAD avoids premature consensus under insufficient evidence, thereby mitigating debate collapse and improving collective reasoning reliability.

Building on this framework, EviMAD introduces two complementary mechanisms to model the dynamics of multi-round interaction. First, a reliability calibration module adjusts each agent’s belief distribution by integrating external quality assessment with its historical reliability, redistributing unreliable mass toward an explicit uncertainty component. Second, a trust evolution strategy dynamically updates agent reliability based on their contribution to reducing collective uncertainty. Together, these mechanisms operate at different levels, enabling a transition from static voting to dynamic evidential aggregation.

We evaluate EviMAD on six benchmarks spanning knowledge-based question answering, logical reasoning, and hallucination detection. Experimental results show that EviMAD consistently outperforms strong MAD baselines, with particularly notable gains in scenarios where early majority opinions are incorrect. Further analysis indicates that explicit uncertainty modeling enables EviMAD to avoid premature consensus under insufficient evidence and progressively recover from incorrect early majorities during multi-round debate.

In summary, our main contributions are threefold:

• 
We introduce a DST-inspired uncertainty-aware aggregation framework for multi-agent debate that explicitly preserves epistemic uncertainty during consensus formation.

• 
We introduce multi-round interaction through two complementary mechanisms, reliability calibration and trust evolution, enabling evidential aggregation under epistemic uncertainty.

• 
We demonstrate state-of-the-art performance on six benchmarks, show that EviMAD effectively mitigates debate collapse and recovers from erroneous early majority opinions. Ablation studies further show the value of all components.

### 2 Related Work

Multi-Agent Debate Paradigm.
MAD has emerged as an effective paradigm for enhancing the reasoning capabilities of LLM through iterative interaction. While early research utilized role-based diversification (Liu et al. 2025b; Long et al. 2025; Zhang et al. 2026) to foster divergent thinking, subsequent studies have introduced structured interaction mechanisms to stabilize the reasoning process (Du et al. 2024b; Fan et al. 2026; Liang et al. 2024). These advancements include external knowledge retrieval to overcome cognitive islands (Wang et al. 2025a), guided protocols for factual consistency (Ma et al. 2025), and memory management to mask erroneous historical data (Tian et al. 2026). Notably, the ACE framework (Gu et al. 2026) enables dynamic debate by adaptively composing discussion acts based on real-time context. Despite these improvements in interaction dynamics, existing frameworks remain constrained by the limitations of their final aggregation schemes. Representative methods (Choi et al. 2025; Wang et al. 2025b; Pitre et al. 2025) typically rely on heuristic consensus-seeking or prompt-based voting. Such designs implicitly assume that consensus aligns with correctness; however, this assumption often fails when agents share systematic biases or knowledge gaps, leading the collective to reinforce majority bias with a limited capacity for error rectification.

Uncertainty Modeling in Multi-Agent Debate. While uncertainty quantification is essential for mitigating the phenomenon of debate collapse (Zhu et al. 2026; Zhang et al. 2025), existing studies predominantly rely on isolated confidence scores. Conventional frameworks (Kaesberg et al. 2025; Wang et al. 2023; Lin and Hooi 2025) typically assign a single static value to represent the certainty of each agent with respect to its output. Such approaches neglect the possibility of complete inherent ignorance or out-of-distribution scenarios. As a result, these scalar confidence scores fail to distinguish between internal uncertainty arising from individual reasoning and external conflict induced by disagreements among agents. This limitation often results in the misinterpretation of informed dissent as arbitrary guessing (Tang et al. 2026). In addition, existing frameworks treat uncertainty as a post-hoc annotation rather than a dynamic signal and lack a principled approach to global evidential aggregation (Lin and Hooi 2025; Pandey et al. 2026). Moreover, these methods do not account for the dynamic evolution of trust and therefore cannot adaptively adjust the reliability of each agent based on its contribution to resolving collective ambiguity.

### 3 Method

#### 3.1 Framework of EviMAD

We reformulate multi-agent debate as an evidential aggregation process under epistemic uncertainty. Instead of directly aggregating scalar confidence scores, EviMAD models each agent’s reasoning state as evidential beliefs and iteratively updates the global consensus through uncertainty-aware evidential aggregation.

Formally, let Θ={y1,y2,…,yk}=\{y_{1},y_{2},,y_{k}\} be the frame of discernment containing kk mutually exclusive decision hypotheses, and 𝒜={a1,a2,…,aN}A=\{a_{1},a_{2},,a_{N}\} denote a set of NN heterogeneous language agents. To model the dynamic evolution of reliability during collective decision-making, each agent aia_{i} is assigned a dynamic trust weight wi(t)∈[0,1]w_{i}^{(t)}[0,1] at iteration tt.

As illustrated in Fig. 1, at each round tt, EviMAD maintains a global debate state D(t)={y^(t),P(t),ℋ(t)}D^{(t)}=\{ {y}^{(t)},P^{(t)},H^{(t)}\}, which is initialized as D(0)=∅D^{(0)}=. Here, y^(t){y}^{(t)}, P(t)P^{(t)}, and ℋ(t)H^{(t)} represent the consensus label, the collective pignistic probability distribution, and the argument history accumulated up to round tt, respectively. At each round, EviMAD proceeds through four stages: (i) uncertainty modeling, (ii) reliability calibration, (iii) consensus aggregation, (iv) trust evolution. The debate terminates once all agents agree on the same prediction; otherwise, the updated global debate state is passed to the next round.

Figure 1: Framework of EviMAD.

#### 3.2 Uncertainty Modeling

EviMAD represents each agent’s prediction as an evidential belief state rather than a scalar confidence score. At each round tt, each agent aia_{i} receives the input TT together with the previous global debate state D(t−1)D^{(t-1)} and predicts a confidence score for each candidate hypothesis in Θ, along with supporting textual evidence Ei(t)E_{i}^{(t)}. These outputs are represented as the prediction tuple:

| {yi(t),𝐜i(t),Ei(t)}=fai​(T,D(t−1)),\{y_{i}^{(t)},c_{i}^{(t)},E_{i}^{(t)}\}=f_{a_{i} }(T,D^{(t-1)}), |
| (1) |
where
𝐜i(t)=[ci,1(t),…,ci,k(t)]c_{i}^{(t)}=[c_{i,1}^{(t)},,c_{i,k}^{(t)}]
denotes the confidence vector over all hypotheses in Θ, and
ci,j(t)∈[0,1]c_{i,j}^{(t)}[0,1]
denotes the confidence assigned by agent aia_{i} to hypothesis yjy_{j}.
The prediction tuples generated by all agents are collected into the argument history
ℋ(t)H^{(t)}.

Inspired by DST, EviMAD adopts a restricted evidential representation that assigns belief mass only to singleton hypotheses and the full hypothesis space Θ. We map each prediction tuple into a Basic Probability Assignment (BPA):

| mi(t):2Θ→[0,1],m_{i}^{(t)}:2^arrow[0,1], |
| (2) |
where 2Θ2^ denotes the power set of hypotheses, and only singleton hypotheses together with the full hypothesis space are assigned nonzero mass. Let ci,j(t)c_{i,j}^{(t)} denote the confidence assigned by agent aia_{i} to hypothesis yjy_{j}. The confidence scores are normalized such that ∑j=1kci,j(t)≤1_{j=1}^{k}c_{i,j}^{(t)}≤ 1, and are mapped to the BPA as follows:

| mi(t)​(X)={ci,j(t),X={yj},1−∑j=1kci,j(t),X=Θ,m_{i}^{(t)}(X)={cases}c_{i,j}^{(t)},&X=\{y_{j}\},\\[5.69054pt]
1-_{j=1}^{k}c_{i,j}^{(t)},&X=,\\[5.69054pt]
{cases} |
| (3) |
The remaining belief mass is assigned to Θ, explicitly representing epistemic uncertainty rather than forcing all belief to be committed to singleton hypotheses.

#### 3.3 Reliability Calibration

The initial BPAs are constructed from self-reported confidence scores. To improve the reliability of evidential aggregation, EviMAD calibrates the resulting mass functions by jointly considering two complementary signals: the agent’s historical trust and the quality of its current reasoning evidence.

To estimate evidence quality, we introduce an independent referee language model 𝒥J, distinct from the debating agents, which evaluates the logical consistency and evidential validity of the generated rationale and assigns an evidence quality score:

| qi(t)=𝒥⁡(T,Ei(t))∈[0,1].q_{i}^{(t)}=J(T,E_{i}^{(t)})[0,1]. |
| (4) |
The evidence quality score is combined with the historical trust weight to produce a discounting factor:

| di(t)=wi(t−1)⋅qi(t).d_{i}^{(t)}=w_{i}^{(t-1)} q_{i}^{(t)}. |
| (5) |
The calibrated mass function m~i(t){m}_{i}^{(t)} is then defined as:

| m~i(t)​(X){m}_{i}^{(t)}(X) |
| =di(t)mi(t)(X),∀X⊊Θ,=d_{i}^{(t)}m_{i}^{(t)}(X), Xneq, |
| (6) |
| m~i(t)​(Θ){m}_{i}^{(t)}() |
| =1−di(t)​∑X⊊Θmi(t)​(X).=1-d_{i}^{(t)}_{Xneq}m_{i}^{(t)}(X). |
This transformation reduces the committed belief assigned to specific hypotheses and reallocates the discounted portion to the hypothesis space Θ.

#### 3.4 Consensus Aggregation

After calibration, EviMAD recursively aggregates evidence from all agents using the Dempster rule of combination:

| mg​l​o​b​a​l(t)=⨁i=1Nm~i(t).m_{global}^{(t)}=_{i=1}^{N}{m}_{i}^{(t)}. |
| (7) |
For any two mass functions m1m_{1} and m2m_{2}, the Dempster combination operator ⊕ is defined as:

| (m1⊕m2)​(X)=11−K​∑B∩C=Xm1​(B)​m2​(C),∀X≠∅,(m_{1} m_{2})(X)={1}{1-K}_{B C=X}m_{1}(B)m_{2}(C), X, |
| (8) |
where B,C⊆ΘB,Ceq denote the focal elements of m1m_{1} and m2m_{2}, respectively, and the summation is taken over all pairs whose intersection equals XX. The conflict coefficient is defined as

| K=∑B∩C=∅m1​(B)​m2​(C)K=_{B C=}m_{1}(B)m_{2}(C) |
| (9) |
which explicitly measures the degree of evidential conflict among agents during aggregation. Unlike epistemic uncertainty represented by belief mass on Θ, KK captures conflict between competing agent beliefs during consensus formation. In cases of extreme contradiction (K=1K=1), a Yager-style conflict transfer strategy (Yager 1987) is applied as detailed in Appendix A.1.

To obtain the collective pignistic probability distribution, we apply the pignistic transformation:

| P(t)​(yk)=∑yk∈B⊆Θmg​l​o​b​a​l(t)​(B)|B|,∀yk∈Θ.P^{(t)}(y_{k})=_{y_{k} Beq}{m_{global}^{(t)}(B)}{|B|}, y_{k}. |
| (10) |
where |B||B| is the number of hypotheses in BB. This transformation converts the fused evidential belief into a probabilistic decision distribution while preserving the contribution of uncertainty mass.

The collective consensus is then obtained as:

| y^(t)=arg⁡maxyk∈Θ​P(t)​(yk).{y}^{(t)}=_{y_{k} }P^{(t)}(y_{k}). |
| (11) |

#### 3.5 Trust Evolution

After obtaining the collective belief distribution, EviMAD dynamically updates agent reliability according to its marginal contribution to the collective consensus.

To estimate each agent’s marginal contribution to the collective consensus, we construct a counterfactual consensus distribution using a Leave-One-Out strategy (Cui et al. 2025). Specifically, for each agent aia_{i}, we aggregate all calibrated evidence excluding that agent:

| m∖i(t)=⨁j≠im~j(t).m_{ i}^{(t)}=_{j i}{m}_{j}^{(t)}. |
| (12) |
The corresponding probability distribution is obtained through the pignistic transformation:

| P∖i(t)​(yk)=∑yk∈B⊆Θm∖i(t)​(B)|B|.P_{ i}^{(t)}(y_{k})=_{y_{k} Beq}{m_{ i}^{(t)}(B)}{|B|}. |
| (13) |
Let P(t)P^{(t)} denote the collective pignistic probability distribution obtained by aggregating evidence from all agents. The marginal information gain of agent aia_{i} is defined as the reduction in collective entropy induced by including its evidence in the aggregation:

| Δ​Ii(t)= I_{i}^{(t)}= |
| −∑yk∈ΘP∖i(t)(yk)logP∖i(t)(yk)-_{y_{k} }P_{ i}^{(t)}(y_{k}) P_{ i}^{(t)}(y_{k}) |
| (14) |
| +∑yk∈ΘP(t)(yk)logP(t)(yk).+_{y_{k} }P^{(t)}(y_{k}) P^{(t)}(y_{k}). |
When Δ​Ii(t)>0 I_{i}^{(t)}>0, incorporating agent aia_{i} reduces the entropy of the collective distribution and increases consensus certainty. However, entropy-increasing evidence is not always detrimental, since high-quality minority opinions may temporarily increase disagreement while steering the debate toward the correct answer. Therefore, EviMAD incorporates a dissent-preservation mechanism to preserve high-quality dissenting evidence.

Accordingly, the trust weight is updated recursively as

| wi(t)=clip​(wi(t−1)+δi(t),0,1),w_{i}^{(t)}=clip(w_{i}^{(t-1)}+_{i}^{(t)},0,1), |
| (15) |
where the update step δi(t)_{i}^{(t)} is defined as:

| δi(t)={ηc,Δ​Ii(t)>0,ηw,Δ​Ii(t)<0∧qi(t)≥τ,−ηd,otherwise._{i}^{(t)}={cases}_{c},& I_{i}^{(t)}>0,\\
_{w},& I_{i}^{(t)}<0 q_{i}^{(t)}≥,\\
-_{d},&otherwise.{cases} |
| (16) |
Here, ηc_{c}, ηw_{w}, and ηd_{d} denote the coefficients for consensus reward, dissent preservation, and disagreements penalty, respectively, while τ is a predefined evidence-quality threshold. The second case preserves high-quality dissenting evidence even when it temporarily increases collective entropy, allowing minority reasoning signals to remain active during consensus formation.

Finally, the updated trust weights serve as priors for the next debate round through Eq. (5), forming a recursive feedback loop between posterior consensus evaluation and future evidence calibration.

### 4 Experiments

#### 4.1 Experimental Settings

Dataset and Evaluation Metric. We evaluate EviMAD across six datasets spanning three core task categories: (1) Knowledge-based QA: CSQA (Talmor et al. 2019) and MMLU Professional Medicine (Hendrycks et al. 2020); (2) Logical Reasoning: LogiQA (Liu et al. 2020) and MMLU Formal Logic (Hendrycks et al. 2020); (3) Hallucination Detection: TruthfulQA (Lin et al. 2022) and PHD (Yang et al. 2023). All tasks are reformulated into a unified multiple-choice format, as detailed in Appendix B.1. We report Accuracy (ACC) as the primary metric.

Baselines. We compare EviMAD against representative MAD baselines, including Standard MAD (Du et al. 2024b), Div-MAD (Liang et al. 2024), DMAD (Liu et al. 2025b), ConfMAD (Lin and Hooi 2025), MAD-Follower (Choi et al. 2025), and Majority Voting (Wang et al. 2023). These methods cover diverse communication and aggregation strategies, including iterative consensus, role diversification, confidence-aware interaction, and leader-guided coordination. The debate round of all MAD paradigms is aligned with the optimal configurations reported in the respective original literature. Implementation details are provided in Appendix B.2.

Hyperparameter Settings. The trust weight is initialized to 0.5, representing a neutral prior. Following the optimal configurations in (Shi et al. 2025), we set the sampling temperature to 0.8. The trust update coefficients (ηc,ηw,ηd)(_{c},_{w},_{d}) are configured as (0.05, 0.40, 0.05) based on a grid search conducted on the high-conflict subset of the PHD dataset, while the confidence threshold τ is fixed at 0.8 to gate the dissent protection mechanism. These hyperparameters are kept fixed across all six benchmarks without further adjustment. Detailed sensitivity analyses are provided in Appendix B.3.

Agent Configuration. To ensure ensemble diversity, we instantiate agents using DeepSeek-V3.2 (Liu et al. 2025a), GLM-Z1 (Glm et al. 2024), and Qwen-3-Omni (Xu et al. 2025) following (Shi et al. 2025). Agents are prompted to produce confidence distributions over the solution space Θ, as detailed in Appendix B.2. DeepSeek-V3 serves as the independent referee model 𝒥J defined in Sec. 3.3. The referee evaluates evidence quality from three aspects: logical consistency, factual support, and argument sufficiency, with detailed evaluation protocol and prompt provided in Appendix B.2.

#### 4.2 Main Results

| Method |
| Knowledge Q&A |
| Logical Reasoning |
| Hallucination Detection |
| Avg. ACC (%) |
| Majority-Incorrect
(MI) subset |
| CSQA |
| MMLU-PM |
| LogiQA |
| MMLU-FL |
| TruthfulQA |
| PHD |
| EviMAD (A​v​g.T=1.9Avg.T=1.9) |
| 86.32 ±0.14 |
| 97.18 ±0.21 |
| 82.13 ±0.35 |
| 98.41 ±0.79 |
| 95.49 ±0.19 |
| 80.44 ±0.38 |
| 89.99 ±0.34 |
| 42.46 ±0.16 |
| Improvement Δ |
| (+0.68) |
| (+1.47) |
| (+6.81) |
| (+1.58) |
| (+3.03) |
| (+3.77) |
| (+4.00) |
| (+8.64) |
| DeepSeek-V3.2 |
| 84.47 ±0.17 |
| 89.95 ±0.21 |
| 71.79 ±0.35 |
| 91.80 ±0.46 |
| 86.43 ±0.26 |
| 74.67 ±0.33 |
| 83.19 ±0.30 |
| 32.52 ±0.52 |
| GLM-Z1 |
| 80.73 ±0.19 |
| 92.65 ±0.37 |
| 57.45 ±0.46 |
| 89.15 ±0.92 |
| 84.87 ±0.29 |
| 72.00 ±0.58 |
| 79.48 ±0.47 |
| 33.82 ±0.47 |
| Qwen-3-Omni |
| 82.94 ±0.21 |
| 91.42 ±0.42 |
| 63.13 ±0.53 |
| 80.95 ±0.79 |
| 78.17 ±0.36 |
| 70.22 ±0.51 |
| 77.80 ±0.47 |
| 33.71 ±0.49 |
| DeepSeek-V3 (independent referee) |
| 84.00 ±0.50 |
| 94.85 ±0.37 |
| 69.64 ±0.35 |
| 91.53 ±1.21 |
| 84.20 ±0.55 |
| 74.22 ±0.38 |
| 83.07 ±0.57 |
| 30.58 ±0.61 |
| Majority Voting |
| 85.37 ±0.13 |
| 94.49 ±0.37 |
| 65.08 ±0.39 |
| 89.42 ±0.92 |
| 85.97 ±0.25 |
| 76.22 ±0.38 |
| 82.76 ±0.41 |
| —— |
| MAD (T=3T=3) |
| 85.07 ±0.29 |
| 80.39 ±0.56 |
| 71.33 ±0.69 |
| 96.83 ±0.79 |
| 91.95 ±0.44 |
| 74.56 ±0.69 |
| 83.35 ±0.58 |
| 17.88 ±0.19 |
| Div-MAD (T=3T=3) |
| 83.51 ±0.26 |
| 93.38 ±0.64 |
| 75.32 ±0.58 |
| 89.68 ±0.79 |
| 91.82 ±0.41 |
| 75.00 ±0.58 |
| 84.79 ±0.54 |
| 25.07 ±0.50 |
| ConfMAD (T=3T=3) |
| 85.45 ±0.19 |
| 94.98 ±0.42 |
| 71.22 ±0.39 |
| 96.83 ±0.79 |
| 92.46 ±0.36 |
| 71.33 ±0.58 |
| 85.38 ±0.46 |
| 25.12 ±0.16 |
| DMAD (T=3T=3) |
| 83.40 ±0.29 |
| 94.12 ±0.37 |
| 70.40 ±0.58 |
| 93.65 ±0.79 |
| 81.46 ±0.48 |
| 73.11 ±0.69 |
| 82.69 ±0.53 |
| 18.04 ±0.77 |
| MAD-follower (T=5T=5) |
| 85.64 ±0.21 |
| 95.71 ±0.42 |
| 72.40 ±0.47 |
| 96.83 ±0.79 |
| 88.66 ±0.32 |
| 76.67 ±0.33 |
| 85.99 ±0.42 |
| 24.96 ±0.32 |
Table 1: Performance Comparison of Multi-Agent Debate Methods. Bold with blue shading indicates the best performance, while underlined values represent the second-best baseline. Results are reported as mean accuracy (A​C​CACC) ± standard deviation over 3 runs, following common practice in recent LLM debate literature. "Δ" denotes the absolute improvement over the strongest baseline. The second block of rows refers to individual LLMs, and the third block to consensus methods. For all iterative MAD baselines, TT is fixed to the optimal setting reported in the original papers.

Figure 2: Accuracy gain (Δ) across different initial consensus states, where Δ denotes the improvement of the final consensus over the Round-1 majority vote. All Correct and All Incorrect denote cases in which all agents initially predict the same correct or incorrect answer, while Majority Correct and Majority Incorrect denote cases in which the initial majority prediction is correct or incorrect.

#### Comparison with MAD Methods.

As shown in Table 1, EviMAD consistently outperforms all MAD baselines across six benchmarks, achieving an average accuracy of 89.99% and surpassing the strongest baseline by 4.00%. The improvements are particularly pronounced on LogiQA, a challenging benchmark involving complex logical reasoning and evidentiary conflicts, where EviMAD achieves 82.13% accuracy, outperforming Div-MAD by 6.81%. On knowledge-intensive benchmarks such as CSQA and MMLU-PM, EviMAD improves over the strongest baseline by 1.47%. For hallucination detection tasks, EviMAD also yields consistent gains, with improvements of 3.03% and 3.77% on TruthfulQA and PHD, respectively. Unlike baselines that use a fixed number of debate rounds (e.g., MAD-follower with T=5T=5), EviMAD adopts a dynamic stopping criterion, requiring only A​v​g.T=1.9Avg.\ T=1.9, highlighting its superior efficiency. As summarized in Appendix Table 11, average API calls and token consumption are additionally reported to provide a more comprehensive analysis. These results demonstrate that EviMAD achieves consistent performance gains across diverse tasks while maintaining competitive inference cost.

Table 1 also evaluates the independent referee model. Achieving only 83.07% average accuracy, this baseline underperforms EviMAD by a wide margin. This underscores that EviMAD’s gains stem from the interaction between uncertainty-aware evidential aggregation and trust evolution, rather than the referee alone.

#### Performance on Majority-Incorrect Scenarios.

To further characterize the source of EviMAD’s performance improvements, we construct a Majority-Incorrect (MI) subset aggregated from all six benchmarks, consisting of samples where the initial majority prediction among agents is incorrect while at least one minority agent predicts the correct answer. Further details on the MI subset are provided in Appendix C.1. As shown in Table 1, EviMAD achieves 42.46% accuracy on the MI subset, representing an 8.64% improvement over the strongest baseline. In contrast, strong standalone models such as DeepSeek-V3.2 and GLM-Z1 achieve only 32.52% and 33.82% accuracy on the MI subset, remaining close to the theoretical one-third accuracy level. Overall, these results indicate that EviMAD is particularly effective at mitigating debate collapse under erroneous majority states rather than merely reinforcing dominant opinions.

Figure 2 illustrates the accuracy gain (Δ) of EviMAD under different initial consensus states, where Δ denotes improvement over the Round-1 majority vote. The results show that EviMAD’s performance gains are concentrated in MI cases. EviMAD achieves gains of +0.77 on MMLU-FL, +0.57 on TruthfulQA, and +0.54 on PHD when the initial majority is incorrect, and the same trends are observed across the remaining benchmarks. In contrast, when the initial majority is correct, EviMAD introduces limited performance changes, with Δ ranging from 0.00 to −0.18-0.18. These results further confirm that EviMAD improves performance primarily by recovering from incorrect early majorities while largely preserving correct initial consensus.

#### Comparison with Non-MAD Methods.

To further assess the effectiveness of EviMAD, we compare it with representative non-MAD methods on four benchmarks spanning three task categories. As shown in Table 2, EviMAD achieves competitive performance without supervised training or task-specific parameter updates, outperforming the strongest baselines on three of the four benchmarks. Detailed analysis is provided in Appendix C.2.

| Task / Dataset |
| Baseline Method |
| ACC (%) |
| Task / Dataset |
| Baseline Method |
| ACC (%) |
| Knowledge QA |
| UDPO (Tang et al. 2026) |
| 91.50 |
| Logical Reasoning |
| RWG(Han et al. 2025) |
| 63.44 |
| (CSQA) |
| Sketch-of-Thought(Aytes et al. 2025) |
| 84.60 |
| (LogiQA) |
| CoT-SC(Wang et al. 2023) |
| 67.10 |
| Paths-over-Graph(Tan et al. 2025) |
| 81.40 |
| CoT-SC + IFDNS(Wang et al. 2026) |
| 76.40 |
| MCF(Shi et al. 2025) |
| 79.10 |
| LoT + CoT(Wang et al. 2026) |
| 73.20 |
| SoT(Qi et al. 2025) |
| 86.20 |
| IFDNS + CoT(Wang et al. 2026) |
| 77.10 |
| EviMAD |
| 86.32 (-5.18) |
| EviMAD |
| 82.13 (+5.03) |
| Hallucination Detection |
| DMR(Jin et al. 2025) |
| 86.60 |
| Hallucination Detection |
| GCA(Fang et al. 2025) |
| 68.30 |
| (TruthfulQA) |
| TSV(Park et al. 2025) |
| 88.70 |
| (PHD) |
| RVQG (Yang et al. 2023) |
| 65.30 |
| HaloScope(Du et al. 2024a) |
| 78.60 |
| SC(Wang et al. 2023) |
| 65.70 |
| SAPLMA(Azaria and Mitchell 2023) |
| 83.70 |
| Semantic Entropy(Farquhar et al. 2024) |
| 62.70 |
| UDPO (Tang et al. 2026) |
| 88.70 |
| Focus(Zhang et al. 2023) |
| 62.00 |
| EviMAD |
| 95.49 (+6.79) |
| EviMAD |
| 80.44 (+12.14) |
Table 2: Performance Comparison of Non-Debate Methods. Parentheses denote absolute gains over the strongest baseline.

#### 4.3 Mechanism Analysis

Since EviMAD’s performance improvements are primarily observed in Majority-Incorrect (MI) scenarios, we focus our mechanism analysis on these cases to understand how it recovers from erroneous early majorities. We provide representative case studies in Table 12 of Appendix C.8.

#### Reliability Calibration Promotes Reconsideration.

To analyze the effect of Reliability Calibration, we select agents assigning high belief mass to incorrect labels and trace how their belief mass is redistributed toward the uncertainty component m⁡(Θ)m() after calibration. We further analyze the resulting changes in global belief during aggregation. All values are averaged across benchmarks. As shown in Fig. 3, Reliability Calibration substantially reduces the belief mass assigned to incorrect labels and reallocates the discounted mass toward the uncertainty component m⁡(Θ)m(). During aggregation, the global belief assigned to incorrect labels decreases further, while uncertainty mass continues to accumulate. These results suggest that Reliability Calibration weakens erroneous majority reinforcement by shifting overconfident incorrect evidence into uncertainty-aware belief states before consensus aggregation.

Figure 3: Belief mass redistribution after Reliability Calibration and its impact on aggregation. (a) Redistribution for overconfident but incorrect agents. (b) Resulting changes in global belief during aggregation.

#### Correction Emerges from Trust Evolution.

We further analyze how Trust Evolution drives the transition from uncertainty to correct consensus under MI scenarios. We compare the full framework against a variant without Trust Evolution (w/o Trust Evolution) by tracking trust weights and belief mass across debate rounds. As shown in Fig. 4(a) and (b), Reliability Calibration first reallocates overconfident incorrect belief into the uncertainty component m⁡(Θ)m(), delaying premature convergence on erroneous majorities. Trust Evolution then progressively amplifies reliable minority signals, allowing the correct label to eventually dominate the global belief state. In contrast, Fig. 4(c) shows that without Trust Evolution, debate dynamics often stagnate at high uncertainty levels without converging toward the correct label. These results suggest that EviMAD mitigates debate collapse through a two-stage process: Reliability Calibration weakens erroneous majority reinforcement, while Trust Evolution transforms uncertainty into correct consensus.

Figure 4: Dynamics of belief mass and trust evolution on MI subset. All curves are averaged over instances. (a) Trust weight trajectories show the evolution of trust assigned to incorrect majority agents and correct minority agents. (b) Belief mass trajectories show the evolution of the erroneous majority label, correct label, and ignorance mass m⁡(Θ)m(). (c) Belief mass trajectories without Trust Evolution.

#### 4.4 Ablation Study

| Method |
| CSQA |
| MMLU PM |
| LogiQA |
| MMLU FL |
| TruthfulQA |
| PHD |
| Avg. ACC |
| MI subset |
| Ablation on framework components |
| w/o Uncertainty Modeling |
| 84.60 (-1.72) |
| 96.69 (-0.49) |
| 79.88 (-2.25) |
| 96.83 (-1.58) |
| 90.90 (-4.59) |
| 77.33 (-3.11) |
| 87.70 (-2.29) |
| 38.09 (-4.37) |
| w/o Reliability Calibration |
| 85.01 (-1.31) |
| 96.69 (-0.49) |
| 80.49 (-1.64) |
| 97.62 (-0.79) |
| 93.93 (-1.56) |
| 77.00 (-3.44) |
| 88.46 (-1.53) |
| 39.06 (-3.40) |
| w/o Trust Evolution |
| 84.28 (-2.04) |
| 95.59 (-1.59) |
| 80.18 (-1.95) |
| 97.62 (-0.79) |
| 94.06 (-1.43) |
| 77.67 (-2.77) |
| 88.23 (-1.76) |
| 38.41 (-4.05) |
| w/o Dissent Preservation |
| 84.68 (-1.64) |
| 94.85 (-2.33) |
| 78.65 (-3.48) |
| 97.62 (-0.79) |
| 92.54 (-2.95) |
| 78.00 (-2.44) |
| 87.72 (-2.27) |
| 36.95 (-5.51) |
| w/o Referee |
| 78.38 (-7.94) |
| 91.18 (-6.00) |
| 75.27 (-6.86) |
| 92.06 (-6.35) |
| 86.98 (-8.51) |
| 76.33 (-4.11) |
| 83.37 (-6.62) |
| 32.74 (-9.72) |
| Comparison of alternative aggregation strategies |
| Referee-based Reranking |
| 79.85 (-6.47) |
| 92.28 (-4.90) |
| 76.50 (-5.63) |
| 92.86 (-5.55) |
| 88.50 (-6.99) |
| 76.67 (-3.77) |
| 84.44 (-5.55) |
| 33.55 (-8.91) |
| Referee-score-weighted Voting |
| 80.26 (-6.06) |
| 92.65 (-4.53) |
| 76.80 (-5.33) |
| 93.65 (-4.76) |
| 88.62 (-6.87) |
| 77.33 (-3.11) |
| 84.89 (-5.10) |
| 35.82 (-6.64) |
| Reliability-weighted Probability Averaging |
| 80.67 (-5.65) |
| 93.01 (-4.17) |
| 77.11 (-5.02) |
| 93.65 (-4.76) |
| 89.38 (-6.11) |
| 77.00 (-3.44) |
| 85.14 (-4.85) |
| 37.60 (-4.86) |
| Uncertainty-aware Weighted Voting |
| 82.31 (-4.01) |
| 94.12 (-3.06) |
| 78.96 (-3.17) |
| 94.44 (-3.97) |
| 91.02 (-4.47) |
| 77.33 (-3.11) |
| 86.36 (-3.63) |
| 38.90 (-3.56) |
| Full Framework |
| 86.32 |
| 97.18 |
| 82.13 |
| 98.41 |
| 95.49 |
| 80.44 |
| 89.99 |
| 42.46 |
Table 3: Ablation study of EviMAD components and comparison
of alternative fusion strategies.

We conduct ablation studies to assess the contribution of individual components, referee feedback, and DST-based aggregation to mitigating debate collapse. Table 3 shows that the full framework achieves the best performance on both standard benchmarks and the MI subset, with more pronounced improvements on MI cases. Removing Uncertainty Modeling (cf. Sec. 3.2), Reliability Calibration (cf. Sec. 3.3), Trust Evolution, and Dissent Preservation (cf. Sec. 3.5) reduces MI accuracy by 4.37, 3.40, 4.05, and 5.51 percentage points, highlighting the importance of uncertainty representation, evidence discounting, dynamic trust adaptation, and minority evidence preservation. To isolate the referee’s contribution, we remove its feedback from both Reliability Calibration and Dissent Preservation, reducing average accuracy to 83.37% and MI accuracy to 32.74%. However, referee-based reranking and referee-score-weighted voting remain substantially inferior to EviMAD, indicating that referee feedback alone cannot account for its performance gains. Furthermore, replacing Dempster’s combination rule with alternative aggregation strategies (see Appendix B.4) while retaining all other components consistently degrades performance. These results demonstrate the additional contribution of DST-based aggregation beyond referee feedback and highlight the complementary roles of the proposed components in correcting erroneous majority consensus.

#### 4.5 Robustness Analysis

#### Robustness to Referee Capability.

We evaluate the sensitivity of EviMAD to the capability of the independent referee by replacing DeepSeek-V3 with referees of varying scales, ranging from GLM-5-774B (Zeng et al. 2026) to Qwen3-8B. As detailed in Fig. 6 in Appendix C.3, EviMAD maintains strong performance across all evaluator settings and consistently outperforms conventional MAD baselines. On the reasoning-intensive LogiQA benchmark, performance improves progressively with stronger referees, increasing from 77.78% with Qwen3-8B to 82.13% with DeepSeek-V3. In contrast, performance on MMLU-PM remains comparatively stable across referees, varying only from 96.20% to 97.18%. Further analysis of trust evolution and entropy dynamics shows that stronger evaluators further improve trust calibration and consensus refinement.

#### Robustness Across Model Families and Scales.

We further evaluate EviMAD using smaller-scale base models, including Qwen3-8B, Meta-Llama-3.1-8B-Instruct, and DeepSeek-R1-Distill-Qwen-7B (Guo et al. 2025). As reported in Table 8 in Appendix C.4, EviMAD consistently achieves the best or near-best performance across all task categories despite the reduced model capacity. In particular, EviMAD achieves the highest average accuracy of 72.54%, outperforming the strongest baseline by 7.17%. These results indicate that EviMAD generalizes well across different model families and scales.

#### Effect of Agent Group Size.

We additionally investigate the impact of the number of agents N∈{3,6,9}N\{3,6,9\} on both performance and computational efficiency. As shown in Table 9 in Appendix C.5, increasing the number of agents yields limited accuracy gains but substantially increases debate rounds and inference latency. The best trade-off between effectiveness and efficiency is achieved with N=3N=3, which is therefore adopted as the default setting throughout the paper.

### 5 Conclusion

In this paper, we propose EviMAD, a training-free multi-agent reasoning framework integrating epistemic uncertainty modeling, reliability calibration, and trust evolution. By preserving uncertainty and amplifying reliable evidence, EviMAD mitigates debate collapse and enables recovery from erroneous majority consensus. Experiments across six benchmarks demonstrate consistent improvements, particularly on MI cases. Future work will address evaluator dependence and explore more scalable, decentralized uncertainty-aware reasoning frameworks.

### Acknowledgments

This work has been partially supported by the National Natural Science Foundation of China
(Grant Nos. 72231011, 72571278, 72471238 and 72401287) , the China Scholarship Council (Grant No. 202506110018) and the Basque Government (Research group funding IT2004-26, and SARETU project KK-2026/00094).
