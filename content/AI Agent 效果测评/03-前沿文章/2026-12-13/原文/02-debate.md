# 原文存档｜Beyond Debate Collapse: Evidential Aggregation in Multi-Agent Debate under Epistemic Uncertainty

> 来源：arXiv:2612.15896v1（cs.AI）　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.15896
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Multi-agent debate (MAD) has emerged as a powerful paradigm for enhancing the reasoning capabilities of large language models. However, existing methods mainly rely on heuristic aggregation, implicitly assuming that majority agreement indicates correctness. This assumption fails to hold in majority-incorrect scenarios, where most agents initially support an incorrect answer, suppressing minority reasoning and driving premature convergence to incorrect consensus. We refer to this failure mode as debate collapse and trace this vulnerability to scalar confidence scores, which cannot separately represent an agent’s epistemic uncertainty and disagreements among agents. To address this issue, we propose EviMAD, the first training-free framework that reformulates multi-agent debate as evidential aggregation. Grounded in Dempster–Shafer Theory, EviMAD models agent beliefs as evidential mass functions to capture epistemic uncertainty and represents disagreements among agents as epistemic conflict. In addition, we introduce reliability calibration and trust evolution into multi-round interaction, enabling reliable evidential aggregation. Extensive experiments on six benchmarks demonstrate that EviMAD consistently outperforms state-of-the-art MAD baselines, achieving a 4.00% average accuracy gain. Further analysis shows that EviMAD effectively mitigates debate collapse and progressively recovers from incorrect early majorities.

1College of Systems Engineering, National University of Defense Technology, China
2HiTZ Center, University of the Basque Country (EHU), Spain
Contact: lizituonudt, sunjianbin, chen_gz, songqi, kayyang27 (at) nudt.edu.cn; a.soroa, e.agirre (at) ehu.eus

1 Introduction

Multi-agent debate (MAD) has recently gained attention as an effective framework for improving the reasoning reliability of large language models (LLMs) (Liu et al. 2025b; Tian et al. 2026; Kaesberg et al. 2025). By enabling iterative argument exchange among multiple agents, MAD is particularly effective for complex reasoning tasks (Guo et al. 2024; Shi et al. 2025; Du et al. 2024b).

However, existing MAD frameworks often rely on heuristic aggregation, such as voting or consensus-based selection (Wang et al. 2023; Lin and Hooi 2025), which implicitly treats agreement as evidence of correctness. This assumption fails in majority-incorrect (MI) scenarios, where multiple agents share similar misconceptions. As a result, incorrect majority opinions may overwhelm correct minority reasoning signals, leading to premature convergence on erroneous consensus. We refer to this failure mode as debate collapse, where multi-agent interaction degenerates into reinforcing the majority opinion rather than collective reasoning.

A central reason for debate collapse is that current aggregation methods lack a structured representation of uncertainty (Pandey et al. 2026; Zhu et al. 2026; Zhang et al. 2025). In many MAD frameworks, agent beliefs are compressed into scalar confidence scores over predefined candidate labels (Choi et al. 2025; Yi et al. 2025). Such representations cannot explicitly distinguish an agent’s epistemic uncertainty about its own reasoning from inter-agent disagreements. As a result, aggregation mechanisms may prematurely favor majority opinions, suppressing minority reasoning despite its potential correctness.

To mitigate this issue, we introduce EviMAD, the first framework to reformulate multi-agent debate as evidential aggregation under epistemic uncertainty. Inspired by Dempster–Shafer Theory (DST) (Shafer 1992), EviMAD adopts a restricted evidential representation that assigns belief mass to singleton hypotheses and an explicit ignorance state Θ, enabling a principled distinction between inherent ignorance and epistemic conflict. By preserving uncertainty during evidential aggregation, EviMAD avoids premature consensus under insufficient evidence, thereby mitigating debate collapse and improving collective reasoning reliability.

Building on this framework, EviMAD introduces two complementary mechanisms to model the dynamics of multi-round interaction. First, a reliability calibration module adjusts each agent’s belief distribution by integrating external quality assessment with its historical reliability, redistributing unreliable mass toward an explicit uncertainty component. Second, a trust evolution strategy dynamically updates agent reliability based on their contribution to reducing collective uncertainty. Together, these mechanisms operate at different levels, enabling a transition from static voting to dynamic evidential aggregation.

We evaluate EviMAD on six benchmarks spanning knowledge-based question answering, logical reasoning, and hallucination detection. Experimental results show that EviMAD consistently outperforms strong MAD baselines, with particularly notable gains in scenarios where early majority opinions are incorrect. Further analysis indicates that explicit uncertainty modeling enables EviMAD to avoid premature consensus under insufficient evidence and progressively recover from incorrect early majorities during multi-round debate.

In summary, our main contributions are threefold:

- We introduce a DST-inspired uncertainty-aware aggregation framework for multi-agent debate that explicitly preserves epistemic uncertainty during consensus formation.
- We introduce multi-round interaction through two complementary mechanisms, reliability calibration and trust evolution, enabling evidential aggregation under epistemic uncertainty.
- We demonstrate state-of-the-art performance on six benchmarks, show that EviMAD effectively mitigates debate collapse and recovers from erroneous early majority opinions. Ablation studies further show the value of all components.

2 Related Work

Multi-Agent Debate Paradigm. MAD has emerged as an effective paradigm for enhancing the reasoning capabilities of LLM through iterative interaction. While early research utilized role-based diversification (Liu et al. 2025b; Long et al. 2025; Zhang et al. 2026) to foster divergent thinking, subsequent studies have introduced structured interaction mechanisms to stabilize the reasoning process (Du et al. 2024b; Fan et al. 2026; Liang et al. 2024). These advancements include external knowledge retrieval to overcome cognitive islands (Wang et al. 2025a), guided protocols for factual consistency (Ma et al. 2025), and memory management to mask erroneous historical data (Tian et al. 2026). Notably, the ACE framework (Gu et al. 2026) enables dynamic debate by adaptively composing discussion acts based on real-time context. Despite these improvements in interaction dynamics, existing frameworks remain constrained by the limitations of their final aggregation schemes. Representative methods (Choi et al. 2025; Wang et al. 2025b; Pitre et al. 2025) typically rely on heuristic consensus-seeking or prompt-based voting. Such designs implicitly assume that consensus aligns with correctness; however, this assumption often fails when agents share systematic biases or knowledge gaps, leading the collective to reinforce majority bias with a limited capacity for error rectification.

Uncertainty Modeling in Multi-Agent Debate. While uncertainty quantification is essential for mitigating the phenomenon of debate collapse (Zhu et al. 2026; Zhang et al. 2025), existing studies predominantly rely on isolated confidence scores. Conventional frameworks (Kaesberg et al. 2025; Wang et al. 2023; Lin and Hooi 2025) typically assign a single static value to represent the certainty of each agent with respect to its output. Such approaches neglect the possibility of complete inherent ignorance or out-of-distribution scenarios. As a result, these scalar confidence scores fail to distinguish between internal uncertainty arising from individual reasoning and external conflict induced by disagreements among agents. This limitation often results in the misinterpretation of informed dissent as arbitrary guessing (Tang et al. 2026). In addition, existing frameworks treat uncertainty as a post-hoc annotation rather than a dynamic signal and lack a principled approach to global evidential aggregation (Lin and Hooi 2025; Pandey et al. 2026). Moreover, these methods do not account for the dynamic evolution of trust and therefore cannot adaptively adjust the reliability of each agent based on its contribution to resolving collective ambiguity.

3 Method

3.1 Framework of EviMAD

We reformulate multi-agent debate as an evidential aggregation process under epistemic uncertainty. Instead of directly aggregating scalar confidence scores, EviMAD models each agent’s reasoning state as evidential beliefs and iteratively updates the global consensus through uncertainty-aware evidential aggregation.

Formally, let Θ = (y_1, y_2, …, y_k) be the frame of discernment containing k mutually exclusive decision hypotheses, and A = (a_1, a_2, …, a_N) denote a set of N heterogeneous language agents. To model the dynamic evolution of reliability during collective decision-making, each agent a_i is assigned a dynamic trust weight w_i^(t) in [0, 1] at iteration t.

As illustrated in Fig. 1, at each round t, EviMAD maintains a global debate state D^(t) = (ŷ^(t), P^(t), H^(t)), which is initialized as the empty set. Here, ŷ^(t), P^(t), and H^(t) represent the consensus label, the collective pignistic probability distribution, and the argument history accumulated up to round t, respectively. At each round, EviMAD proceeds through four stages: (i) uncertainty modeling, (ii) reliability calibration, (iii) consensus aggregation, (iv) trust evolution. The debate terminates once all agents agree on the same prediction; otherwise, the updated global debate state is passed to the next round.

Figure 1: Framework of EviMAD.

3.2 Uncertainty Modeling

EviMAD represents each agent’s prediction as an evidential belief state rather than a scalar confidence score. At each round t, each agent a_i receives the input T together with the previous global debate state D^(t−1) and predicts a confidence score for each candidate hypothesis in Θ, along with supporting textual evidence E_i^(t). These outputs are represented as the prediction tuple:

(y_i^(t), c_i^(t), E_i^(t)) = f_(a_i)(T, D^(t−1)),

where c_i^(t) = [c_(i,1)^(t), …, c_(i,k)^(t)] denotes the confidence vector over all hypotheses in Θ, and c_(i,j)^(t) in [0, 1] denotes the confidence assigned by agent a_i to hypothesis y_j. The prediction tuples generated by all agents are collected into the argument history H^(t).

Inspired by DST, EviMAD adopts a restricted evidential representation that assigns belief mass only to singleton hypotheses and the full hypothesis space Θ. We map each prediction tuple into a Basic Probability Assignment (BPA):

m_i^(t) : 2^Θ → [0, 1],

where 2^Θ denotes the power set of hypotheses, and only singleton hypotheses together with the full hypothesis space are assigned nonzero mass. Let c_(i,j)^(t) denote the confidence assigned by agent a_i to hypothesis y_j. The confidence scores are normalized such that Σ_(j=1..k) c_(i,j)^(t) ≤ 1, and are mapped to the BPA as follows: m_i^(t)(X) = c_(i,j)^(t) when X is the singleton hypothesis y_j, and m_i^(t)(X) = 1 − Σ_(j=1..k) c_(i,j)^(t) when X equals Θ.

The remaining belief mass is assigned to Θ, explicitly representing epistemic uncertainty rather than forcing all belief to be committed to singleton hypotheses.

3.3 Reliability Calibration

The initial BPAs are constructed from self-reported confidence scores. To improve the reliability of evidential aggregation, EviMAD calibrates the resulting mass functions by jointly considering two complementary signals: the agent’s historical trust and the quality of its current reasoning evidence.

To estimate evidence quality, we introduce an independent referee language model J, distinct from the debating agents, which evaluates the logical consistency and evidential validity of the generated rationale and assigns an evidence quality score:

q_i^(t) = J(T, E_i^(t)) in [0, 1].

The evidence quality score is combined with the historical trust weight to produce a discounting factor:

d_i^(t) = w_i^(t−1) · q_i^(t).

The calibrated mass function m̃_i^(t) is then defined as: m̃_i^(t)(X) = d_i^(t) · m_i^(t)(X) for every proper subset X strictly contained in Θ, and m̃_i^(t)(Θ) = 1 − d_i^(t) · Σ_(X strictly contained in Θ) m_i^(t)(X).

This transformation reduces the committed belief assigned to specific hypotheses and reallocates the discounted portion to the hypothesis space Θ.

3.4 Consensus Aggregation

After calibration, EviMAD recursively aggregates evidence from all agents using the Dempster rule of combination:

m_global^(t) = ⊕_(i=1..N) m̃_i^(t).

For any two mass functions m_1 and m_2, the Dempster combination operator ⊕ is defined as: (m_1 ⊕ m_2)(X) = 1/(1−K) · Σ_(B ∩ C = X) m_1(B) · m_2(C), for all X not equal to the empty set, where B, C are subsets of Θ denoting the focal elements of m_1 and m_2, respectively, and the summation is taken over all pairs whose intersection equals X. The conflict coefficient is defined as

K = Σ_(B ∩ C = empty set) m_1(B) · m_2(C)

which explicitly measures the degree of evidential conflict among agents during aggregation. Unlike epistemic uncertainty represented by belief mass on Θ, K captures conflict between competing agent beliefs during consensus formation. In cases of extreme contradiction (K = 1), a Yager-style conflict transfer strategy (Yager 1987) is applied as detailed in Appendix A.1.

To obtain the collective pignistic probability distribution, we apply the pignistic transformation:

P^(t)(y_k) = Σ_(y_k in B, B subset of Θ) m_global^(t)(B) / |B|, for all y_k in Θ,

where |B| is the number of hypotheses in B. This transformation converts the fused evidential belief into a probabilistic decision distribution while preserving the contribution of uncertainty mass. The collective consensus is then obtained as:

ŷ^(t) = argmax over y_k in Θ of P^(t)(y_k).

3.5 Trust Evolution

After obtaining the collective belief distribution, EviMAD dynamically updates agent reliability according to its marginal contribution to the collective consensus.

To estimate each agent’s marginal contribution to the collective consensus, we construct a counterfactual consensus distribution using a Leave-One-Out strategy (Cui et al. 2025). Specifically, for each agent a_i, we aggregate all calibrated evidence excluding that agent:

m_(∖i)^(t) = ⊕_(j not equal to i) m̃_j^(t).

The corresponding probability distribution is obtained through the pignistic transformation:

P_(∖i)^(t)(y_k) = Σ_(y_k in B, B subset of Θ) m_(∖i)^(t)(B) / |B|.

Let P^(t) denote the collective pignistic probability distribution obtained by aggregating evidence from all agents. The marginal information gain of agent a_i is defined as the reduction in collective entropy induced by including its evidence in the aggregation:

ΔI_i^(t) = − Σ_(y_k in Θ) P_(∖i)^(t)(y_k) · log P_(∖i)^(t)(y_k) + Σ_(y_k in Θ) P^(t)(y_k) · log P^(t)(y_k).

When ΔI_i^(t) is greater than 0, incorporating agent a_i reduces the entropy of the collective distribution and increases consensus certainty. However, entropy-increasing evidence is not always detrimental, since high-quality minority opinions may temporarily increase disagreement while steering the debate toward the correct answer. Therefore, EviMAD incorporates a dissent-preservation mechanism to preserve high-quality dissenting evidence.

Accordingly, the trust weight is updated recursively as

w_i^(t) = clip(w_i^(t−1) + δ_i^(t), 0, 1),

where the update step δ_i^(t) is defined as: δ_i^(t) = η_c when ΔI_i^(t) is greater than 0; δ_i^(t) = η_w when ΔI_i^(t) is less than 0 and q_i^(t) ≥ τ; δ_i^(t) = −η_d otherwise.

Here, η_c, η_w, and η_d denote the coefficients for consensus reward, dissent preservation, and disagreements penalty, respectively, while τ is a predefined evidence-quality threshold. The second case preserves high-quality dissenting evidence even when it temporarily increases collective entropy, allowing minority reasoning signals to remain active during consensus formation. Finally, the updated trust weights serve as priors for the next debate round through Eq. (5), forming a recursive feedback loop between posterior consensus evaluation and future evidence calibration.

4 Experiments

4.1 Experimental Settings

Dataset and Evaluation Metric. We evaluate EviMAD across six datasets spanning three core task categories: (1) Knowledge-based QA: CSQA (Talmor et al. 2019) and MMLU Professional Medicine (Hendrycks et al. 2020); (2) Logical Reasoning: LogiQA (Liu et al. 2020) and MMLU Formal Logic (Hendrycks et al. 2020); (3) Hallucination Detection: TruthfulQA (Lin et al. 2022) and PHD (Yang et al. 2023). All tasks are reformulated into a unified multiple-choice format, as detailed in Appendix B.1. We report Accuracy (ACC) as the primary metric.

Baselines. We compare EviMAD against representative MAD baselines, including Standard MAD (Du et al. 2024b), Div-MAD (Liang et al. 2024), DMAD (Liu et al. 2025b), ConfMAD (Lin and Hooi 2025), MAD-Follower (Choi et al. 2025), and Majority Voting (Wang et al. 2023). These methods cover diverse communication and aggregation strategies, including iterative consensus, role diversification, confidence-aware interaction, and leader-guided coordination. The debate round of all MAD paradigms is aligned with the optimal configurations reported in the respective original literature. Implementation details are provided in Appendix B.2.

Hyperparameter Settings. The trust weight is initialized to 0.5, representing a neutral prior. Following the optimal configurations in (Shi et al. 2025), we set the sampling temperature to 0.8. The trust update coefficients (η_c, η_w, η_d) are configured as (0.05, 0.40, 0.05) based on a grid search conducted on the high-conflict subset of the PHD dataset, while the confidence threshold τ is fixed at 0.8 to gate the dissent protection mechanism. These hyperparameters are kept fixed across all six benchmarks without further adjustment. Detailed sensitivity analyses are provided in Appendix B.3.

Agent Configuration. To ensure ensemble diversity, we instantiate agents using DeepSeek-V3.2 (Liu et al. 2025a), GLM-Z1 (Glm et al. 2024), and Qwen-3-Omni (Xu et al. 2025) following (Shi et al. 2025). Agents are prompted to produce confidence distributions over the solution space Θ, as detailed in Appendix B.2. DeepSeek-V3 serves as the independent referee model J defined in Sec. 3.3. The referee evaluates evidence quality from three aspects: logical consistency, factual support, and argument sufficiency, with detailed evaluation protocol and prompt provided in Appendix B.2.

4.2 Main Results

Table 1 reports the per-dataset accuracy for EviMAD, for the individual LLMs, and for the consensus-based MAD methods, together with the Majority-Incorrect (MI) subset column. The averaged stopping round of EviMAD is reported as Avg. T = 1.9. The improvement row reports the following absolute gains over the strongest baseline: (+0.68), (+1.47), (+6.81), (+1.58), (+3.03), (+3.77), (+4.00), and (+8.64), corresponding to CSQA, MMLU-PM, LogiQA, MMLU-FL, TruthfulQA, PHD, the six-benchmark average, and the MI subset respectively. The baselines compared in the table are Majority Voting, MAD (T = 3), Div-MAD (T = 3), ConfMAD (T = 3), DMAD (T = 3), and MAD-follower (T = 5), alongside DeepSeek-V3.2, GLM-Z1, Qwen-3-Omni, and DeepSeek-V3 as the independent referee.

Table 1: Performance Comparison of Multi-Agent Debate Methods. Bold with blue shading indicates the best performance, while underlined values represent the second-best baseline. Results are reported as mean accuracy (ACC plus or minus standard deviation over 3 runs), following common practice in recent LLM debate literature. Δ denotes the absolute improvement over the strongest baseline. The second block of rows refers to individual LLMs, and the third block to consensus methods. For all iterative MAD baselines, T is fixed to the optimal setting reported in the original papers.

Figure 2: Accuracy gain (Δ Acc) across different initial consensus states, where Δ Acc denotes the improvement of the final consensus over the Round-1 majority vote. All Correct and All Incorrect denote cases in which all agents initially predict the same correct or incorrect answer, while Majority Correct and Majority Incorrect denote cases in which the initial majority prediction is correct or incorrect.

Comparison with MAD Methods. As shown in Table 1, EviMAD consistently outperforms all MAD baselines across six benchmarks, achieving an average accuracy of 89.99% and surpassing the strongest baseline by 4.00%. The improvements are particularly pronounced on LogiQA, a challenging benchmark involving complex logical reasoning and evidentiary conflicts, where EviMAD achieves 82.13% accuracy, outperforming Div-MAD by 6.81%. On knowledge-intensive benchmarks such as CSQA and MMLU-PM, EviMAD improves over the strongest baseline by 1.47%. For hallucination detection tasks, EviMAD also yields consistent gains, with improvements of 3.03% and 3.77% on TruthfulQA and PHD, respectively. Unlike baselines that use a fixed number of debate rounds (e.g., MAD-follower with T = 5), EviMAD adopts a dynamic stopping criterion, requiring only Avg. T = 1.9, highlighting its superior efficiency. As summarized in Appendix Table 11, average API calls and token consumption are additionally reported to provide a more comprehensive analysis. These results demonstrate that EviMAD achieves consistent performance gains across diverse tasks while maintaining competitive inference cost.

Table 1 also evaluates the independent referee model. Achieving only 83.07% average accuracy, this baseline underperforms EviMAD by a wide margin. This underscores that EviMAD’s gains stem from the interaction between uncertainty-aware evidential aggregation and trust evolution, rather than the referee alone.

Performance on Majority-Incorrect Scenarios. To further characterize the source of EviMAD’s performance improvements, we construct a Majority-Incorrect (MI) subset aggregated from all six benchmarks, consisting of samples where the initial majority prediction among agents is incorrect while at least one minority agent predicts the correct answer. Further details on the MI subset are provided in Appendix C.1. As shown in Table 1, EviMAD achieves 42.46% accuracy on the MI subset, representing an 8.64% improvement over the strongest baseline. In contrast, strong standalone models such as DeepSeek-V3.2 and GLM-Z1 achieve only 32.52% and 33.82% accuracy on the MI subset, remaining close to the theoretical one-third accuracy level. Overall, these results indicate that EviMAD is particularly effective at mitigating debate collapse under erroneous majority states rather than merely reinforcing dominant opinions.

Figure 2 illustrates the accuracy gain (Δ Acc) of EviMAD under different initial consensus states, where Δ Acc denotes improvement over the Round-1 majority vote. The results show that EviMAD’s performance gains are concentrated in MI cases. EviMAD achieves gains of +0.77 on MMLU-FL, +0.57 on TruthfulQA, and +0.54 on PHD when the initial majority is incorrect, and the same trends are observed across the remaining benchmarks. In contrast, when the initial majority is correct, EviMAD introduces limited performance changes, with Δ Acc ranging from 0.00 to a small negative value. These results further confirm that EviMAD improves performance primarily by recovering from incorrect early majorities while largely preserving correct initial consensus.

Comparison with Non-MAD Methods. To further assess the effectiveness of EviMAD, we compare it with representative non-MAD methods on four benchmarks spanning three task categories. As shown in Table 2, EviMAD achieves competitive performance without supervised training or task-specific parameter updates, outperforming the strongest baselines on three of the four benchmarks. Detailed analysis is provided in Appendix C.2.

Table 2: Performance Comparison of Non-Debate Methods. Parentheses denote absolute gains over the strongest baseline. Reported comparisons cover Knowledge QA (CSQA; baselines include UDPO, Sketch-of-Thought, CoT-SC, CoT-SC + IFDNS, LoT + CoT, and IFDNS + CoT), Logical Reasoning (LogiQA; baselines include RWG, CoT-SC, Paths-over-Graph, MCF, and SoT), and Hallucination Detection (TruthfulQA and PHD; baselines include DMR, TSV, HaloScope, SC, SAPLMA, Semantic Entropy, UDPO, Focus, GCA, and RVQG). The reported absolute gains for EviMAD are 82.13 (+5.03) on LogiQA, 95.49 (+6.79), and 80.44 (+12.14).

4.3 Mechanism Analysis

Since EviMAD’s performance improvements are primarily observed in Majority-Incorrect (MI) scenarios, we focus our mechanism analysis on these cases to understand how it recovers from erroneous early majorities. We provide representative case studies in Table 12 of Appendix C.8.

Reliability Calibration Promotes Reconsideration. To analyze the effect of Reliability Calibration, we select agents assigning high belief mass to incorrect labels and trace how their belief mass is redistributed toward the uncertainty component m(Θ) after calibration. We further analyze the resulting changes in global belief during aggregation. All values are averaged across benchmarks. As shown in Fig. 3, Reliability Calibration substantially reduces the belief mass assigned to incorrect labels and reallocates the discounted mass toward the uncertainty component m(Θ). During aggregation, the global belief assigned to incorrect labels decreases further, while uncertainty mass continues to accumulate. These results suggest that Reliability Calibration weakens erroneous majority reinforcement by shifting overconfident incorrect evidence into uncertainty-aware belief states before consensus aggregation.

Figure 3: Belief mass redistribution after Reliability Calibration and its impact on aggregation. (a) Redistribution for overconfident but incorrect agents. (b) Resulting changes in global belief during aggregation.

Correction Emerges from Trust Evolution. We further analyze how Trust Evolution drives the transition from uncertainty to correct consensus under MI scenarios. We compare the full framework against a variant without Trust Evolution (w/o Trust Evolution) by tracking trust weights and belief mass across debate rounds. As shown in Fig. 4(a) and (b), Reliability Calibration first reallocates overconfident incorrect belief into the uncertainty component m(Θ), delaying premature convergence on erroneous majorities. Trust Evolution then progressively amplifies reliable minority signals, allowing the correct label to eventually dominate the global belief state. In contrast, Fig. 4(c) shows that without Trust Evolution, debate dynamics often stagnate at high uncertainty levels without converging toward the correct label. These results suggest that EviMAD mitigates debate collapse through a two-stage process: Reliability Calibration weakens erroneous majority reinforcement, while Trust Evolution transforms uncertainty into correct consensus.

Figure 4: Dynamics of belief mass and trust evolution on MI subset. All curves are averaged over instances. (a) Trust weight trajectories show the evolution of trust assigned to incorrect majority agents and correct minority agents. (b) Belief mass trajectories show the evolution of the erroneous majority label, correct label, and ignorance mass m(Θ). (c) Belief mass trajectories without Trust Evolution.

4.4 Ablation Study

Table 3: Ablation study of EviMAD components and comparison of alternative fusion strategies. The table reports CSQA, MMLU PM, LogiQA, MMLU FL, TruthfulQA, PHD, Avg. ACC, and the MI subset, and compares the rows for the ablation on framework components (w/o Uncertainty Modeling, w/o Reliability Calibration, w/o Trust Evolution, w/o Dissent Preservation, w/o Referee) with alternative aggregation strategies (Referee-based Reranking, Referee-score-weighted Voting, Reliability-weighted Probability Averaging, Uncertainty-aware Weighted Voting) and the Full Framework.

We conduct ablation studies to assess the contribution of individual components, referee feedback, and DST-based aggregation to mitigating debate collapse. Table 3 shows that the full framework achieves the best performance on both standard benchmarks and the MI subset, with more pronounced improvements on MI cases. Removing Uncertainty Modeling (cf. Sec. 3.2), Reliability Calibration (cf. Sec. 3.3), Trust Evolution, and Dissent Preservation (cf. Sec. 3.5) reduces MI accuracy by 4.37, 3.40, 4.05, and 5.51 percentage points, highlighting the importance of uncertainty representation, evidence discounting, dynamic trust adaptation, and minority evidence preservation. To isolate the referee’s contribution, we remove its feedback from both Reliability Calibration and Dissent Preservation, reducing average accuracy to 83.37% and MI accuracy to 32.74%. However, referee-based reranking and referee-score-weighted voting remain substantially inferior to EviMAD, indicating that referee feedback alone cannot account for its performance gains. Furthermore, replacing Dempster’s combination rule with alternative aggregation strategies (see Appendix B.4) while retaining all other components consistently degrades performance. These results demonstrate the additional contribution of DST-based aggregation beyond referee feedback and highlight the complementary roles of the proposed components in correcting erroneous majority consensus.

4.5 Robustness Analysis

Robustness to Referee Capability. We evaluate the sensitivity of EviMAD to the capability of the independent referee by replacing DeepSeek-V3 with referees of varying scales, ranging from GLM-5-774B (Zeng et al. 2026) to Qwen3-8B. As detailed in Fig. 6 in Appendix C.3, EviMAD maintains strong performance across all evaluator settings and consistently outperforms conventional MAD baselines. On the reasoning-intensive LogiQA benchmark, performance improves progressively with stronger referees, increasing from 77.78% with Qwen3-8B to 82.13% with DeepSeek-V3. In contrast, performance on MMLU-PM remains comparatively stable across referees, varying only from 96.20% to 97.18%. Further analysis of trust evolution and entropy dynamics shows that stronger evaluators further improve trust calibration and consensus refinement.

Robustness Across Model Families and Scales. We further evaluate EviMAD using smaller-scale base models, including Qwen3-8B, Meta-Llama-3.1-8B-Instruct, and DeepSeek-R1-Distill-Qwen-7B (Guo et al. 2025). As reported in Table 8 in Appendix C.4, EviMAD consistently achieves the best or near-best performance across all task categories despite the reduced model capacity. In particular, EviMAD achieves the highest average accuracy of 72.54%, outperforming the strongest baseline by 7.17%. These results indicate that EviMAD generalizes well across different model families and scales.

Effect of Agent Group Size. We additionally investigate the impact of the number of agents N in (3, 6, 9) on both performance and computational efficiency. As shown in Table 9 in Appendix C.5, increasing the number of agents yields limited accuracy gains but substantially increases debate rounds and inference latency. The best trade-off between effectiveness and efficiency is achieved with N = 3, which is therefore adopted as the default setting throughout the paper.

5 Conclusion

In this paper, we propose EviMAD, a training-free multi-agent reasoning framework integrating epistemic uncertainty modeling, reliability calibration, and trust evolution. By preserving uncertainty and amplifying reliable evidence, EviMAD mitigates debate collapse and enables recovery from erroneous majority consensus. Experiments across six benchmarks demonstrate consistent improvements, particularly on MI cases. Future work will address evaluator dependence and explore more scalable, decentralized uncertainty-aware reasoning frameworks.

Acknowledgments

This work has been partially supported by the National Natural Science Foundation of China (Grant Nos. 72231011, 72571278, 72471238 and 72401287), the China Scholarship Council (Grant No. 202506110018) and the Basque Government (Research group funding IT2004-26, and SARETU project KK-2026/00094).
