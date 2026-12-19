# 原文存档｜From Sequence to Structure: Relational Uncertainty Propagation for LLM Agents

> 来源：arXiv:2608.16002v1（cs.AI）　｜　日期：2026-08-17
> 原文链接：https://arxiv.org/abs/2608.16002
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Reliable uncertainty quantification (UQ) is essential for deploying large language model (LLM) agents in complex interactive environments. Existing UQ methods largely rely on local signals, such as token probabilities, predictive entropy, or per-step confidence, and therefore overlook the long-range dependencies through which errors accumulate across an execution trajectory. As a result, they may fail to identify agent failures whose causes originate several reasoning or interaction steps before the final answer. We propose RUPA (Relational Uncertainty Propagation for Agents), a trajectory-level UQ framework for LLM agents. RUPA represents an execution history as a directed trajectory graph in which reasoning states, tool interactions, and environment feedback are nodes connected by temporal and semantic dependency edges. It then propagates uncertainty over this graph to capture how execution risk accumulates and transfers across interaction steps. The propagated signal is combined with trajectory-level behavioral features and goal-alignment information to produce a confidence estimate for the full agent trajectory. We evaluate RUPA on representative agent benchmarks, including
τ
\tau
-2, Terminal-Bench-2, and GAIA, using 6 open-source LLMs spanning multiple model families. Experimental results show that RUPA consistently outperforms existing UQ methods by providing more accurate uncertainty estimates, enabling earlier failure detection, and improving uncertainty-guided agent execution across diverse agent tasks. These results demonstrate that explicitly modeling relational dependency is crucial to reliable UQ for long-horizon LLM agents, providing a practical foundation for trustworthy agent execution.
1 Introduction
Large Language Models (LLMs) are rapidly evolving from passive generators into autonomous agents capable of pursuing complex objectives through multi-step reasoning, tool use, and interaction with external environments (Yao et al., 2022; Schick et al., 2023; Liu et al., 2024). Such LLM agents have demonstrated remarkable capabilities in software engineering (Jimenez et al., 2024), web automation (Zhou et al., 2024), scientific discovery (Zhou et al., 2023), and complex decision-making tasks (Mialon et al., 2024). As these systems increasingly perform long-horizon tasks involving tens or even hundreds of reasoning, action, and interaction steps, their reliability has become a critical barrier to real-world deployment (Han et al., 2024; Chen et al., 2025). Unlike traditional text generation, failures in LLM agents rarely originate from a single erroneous prediction. Instead, they emerge from the accumulation and propagation of errors across interdependent reasoning steps, tool executions, and environment interactions. Consequently, accurately estimating execution risk before failures occur has become a fundamental challenge for building reliable autonomous agents (Gawlikowski et al., 2023; Yin et al., 2024).
Uncertainty quantification (UQ) provides a natural solution to this challenge by estimating the reliability of model behavior and enabling downstream strategies such as risk detection, adaptive resampling, self-correction, and decision optimization (Jiang et al., 2021; Kadavath et al., 2022; Lin et al., 2022). However, existing UQ methods are primarily designed for isolated predictions or short-context generation and therefore struggle in long-horizon agent execution. Traditional approaches estimate uncertainty solely from the current model output while largely ignoring risks accumulated throughout the execution history (Manakul et al., 2023; Farquhar et al., 2024; Mao and Venkat, 2026). More recent agent-oriented UQ methods (Han et al., 2024; Zhao et al., 2025; Kirchhof et al., 2025) begin to incorporate historical information, but they typically model agent trajectories as linear sequences and aggregate uncertainty according to temporal distance or semantic similarity. In reality, dependencies between agent steps are inherently relational rather than purely sequential (Jelodar et al., 2026; Zhang et al., 2026a; Sun et al., 2026). An early mistake may have little immediate impact unless it influences subsequent reasoning or tool use, whereas a seemingly small misunderstanding can gradually evolve into catastrophic failure if it continuously affects later decisions. Without explicitly modeling these dependency structures, uncertainty estimators cannot accurately characterize how execution risks evolve throughout an agent trajectory.
In this work, we argue that uncertainty in LLM agents should be viewed as a trajectory-level property that evolves over the relational structure of agent execution, rather than as a sequence of independent confidence estimates. The key challenge is therefore not simply estimating the uncertainty of each individual step, but understanding how uncertainty propagates through dependencies among reasoning states, actions, tool invocations, and environment observations.

Figure 1: Overview of RUPA. The agent trajectory is converted into a directed dependency graph, uncertainty is propagated over historical states, and the propagated risk is combined with local uncertainty to estimate trajectory-level uncertainty.
Motivated by this observation, we propose Relational Uncertainty Propagation for Agents (RUPA), a trajectory-level uncertainty quantification framework for autonomous LLM agents. As shown in Fig 1, rather than representing agent execution as a linear sequence, RUPA automatically models the execution trajectory as a directed relational graph, in which nodes represent different execution events, including reasoning states, tool invocations, user interactions, and environment observations. Edges further capture the dependency relations among these nodes, such as sequential transitions, repeated behaviors, reasoning continuation, feedback dependencies, and goal alignment. Based on this structured representation, the uncertainty of each node is jointly determined by its local uncertainty and the historical uncertainty propagated through the directed graph. Specifically, relation-aware edge weights are automatically determined according to the statistical importance of different dependency types, allowing uncertainty to propagate preferentially along influential execution paths. The propagated historical uncertainty is then integrated with the node’s local uncertainty to estimate its execution risk. Consequently, RUPA captures the realistic evolution of uncertainty during agent execution, where early critical mistakes continue to influence subsequent dependent reasoning and actions, while uncertainty originating from unrelated execution branches is naturally suppressed.
We evaluate RUPA on 3 representative agent benchmarks covering diverse LLM agent scenarios, including
τ
\tau
-2 (Barres et al., 2025), Terminal-Bench-2 (Merrill et al., 2026), and GAIA (Mialon et al., 2024), using 6 open-source LLMs ranging from 26B to 230B parameters. Extensive experiments across multiple evaluation settings consistently demonstrate that, compared with existing UQ methods, RUPA substantially improves uncertainty quantification quality, enabling more effective intervention for high-risk agent execution and stronger downstream task performance. First, RUPA achieves the best uncertainty estimation quality on all benchmarks and model families, improving the average AUROC of MiniMax-M2.7 from 0.694 to 0.718 over the strongest baseline. Second, in prefix-based evaluation, RUPA identifies potential execution failures significantly earlier than existing methods, demonstrating a superior early-risk detection capability. Third, RUPA consistently improves downstream task success rates by selecting lower-risk candidate actions during multi-sample decoding. Extensive ablation studies further show that these improvements primarily originate from relation-aware trajectory graph modeling and uncertainty propagation, highlighting the importance of modeling structural dependencies for reliable uncertainty estimation in autonomous LLM agents.
The main contributions of this work are summarized as11 1 The code is available at https://github.com/icip-cas/RUPA.:
•	• We identify relational dependencies between execution steps as a key source of uncertainty evolution in LLM agents, revealing the limitations of existing uncertainty quantification methods that model agent trajectories as independent predictions or linear sequences.

•	• We propose RUPA, a graph-based uncertainty quantification framework that represents agent execution as a directed relational graph and performs relation-aware uncertainty propagation to estimate execution risk.

•	• Extensive experiments on 3 representative agent benchmarks and 6 LLMs demonstrate that RUPA consistently improves uncertainty estimation quality, early failure detection, and uncertainty-guided agent execution over existing uncertainty quantification methods.

2 Related Works
2.1 Uncertainty Quantification for LLM
Uncertainty quantification (UQ) has become a fundamental component of trustworthy LLMs, aiming to estimate the reliability of model predictions and support downstream tasks (Jiang et al., 2021; Kadavath et al., 2022; Yan et al., 2026). Existing UQ methods for LLMs can be categorized into probability-based, verbalized and sampling-based methods (Yin et al., 2024; Heo et al., 2024).
Probability-based approaches (Kossen et al., 2024) estimate uncertainty directly from model outputs like predictive entropy, sequence generation probability, or related confidence scores derived from the model’s output distribution (Moskvoretskii et al., 2025; Li et al., 2025). Verbalized methods prompt models to explicitly output a confidence score alongside the answer (Lin et al., 2022; Xiong et al., 2023; Yang et al., 2024), offering a flexible and human-interpretable interface (Yoon et al., 2025). Sampling-based methods (Manakul et al., 2023; Farquhar et al., 2024) estimate uncertainty by generating multiple candidate responses and measuring their consistency. They evaluate the agreement among sampled generations to detect hallucinations and factual inconsistencies.
These methods have demonstrated strong performance (Ding et al., 2025; Damani et al., 2025; Ma et al., 2026), but they are primarily designed for single-turn prediction. Consequently, they cannot effectively characterize uncertainty across long-horizon reasoning and interaction trajectories (Oh et al., 2026).
2.2 Uncertainty Quantification for LLM Agents
Agent uncertainty quantification aims to estimate the probability that an entire execution trajectory will successfully accomplish the target task (Kirchhof et al., 2025; Zhang et al., 2026b). Several recent methods extend traditional uncertainty estimation from individual responses to complete agent trajectories, including SAUP (Zhao et al., 2025), Tracer (Tayebati et al., 2026), and UProp (Duan et al., 2025). These methods improve uncertainty estimation compared with conventional approaches and demonstrate the importance of utilizing execution history (Shi et al., 2026).
However, existing agent UQ methods predominantly represent execution trajectories as linear sequences. As a result, the underlying dependency structure among reasoning steps remains largely unexplored. Ignoring these relational dependencies makes it difficult to accurately capture how execution risks accumulate and propagate throughout long-horizon agent trajectories (Li and Cao, 2026).
3 Empirical Analysis of Agent Uncertainty
Domain
Random
Seq. Prob.
Verbalize
Airline
Retail
Table 1: Preliminary AUROC evaluation of traditional UQ methods on
τ
\tau^&#123;2&#125;
agent tasks.

Figure 2: Structural analysis of failure-indicative signals in failed agent trajectories.
We first investigate why uncertainty estimation for agents is fundamentally more challenging than conventional LLM tasks. Through empirical analysis, we show that execution failures are often induced by relational dependencies distributed across the entire trajectory. These observations motivate trajectory-level relational uncertainty modeling for reliable agent uncertainty quantification.
Traditional uncertainty estimation fails on long-horizon agent tasks.
We first evaluate whether UQ methods designed for conventional language generation remain effective in long-horizon agent tasks. Specifically, we conduct a preliminary study on representative
τ
\tau
-2 domains, Airline and Retail, using Qwen3.5-27B model. We compare two widely adopted UQ methods, sequence probability and verbalized confidence, for trajectory-level failure prediction.
As shown in Table 1, both methods perform poorly, with AUROC values close to random guessing across the two domains. For example, on the Airline domain, sequence probability obtains an AUROC of only 0.205, while verbalized confidence reaches 0.485. Similar observations hold for the Retail domain. These results indicate that uncertainty estimated solely from local generation confidence is insufficient for identifying failures in long-horizon agent execution. This suggests that execution failures depend on information beyond the current generation, motivating a closer examination of where failure-indicative uncertainty originates.
Failure signals are distributed over relational trajectory dependencies.
To better understand why traditional uncertainty estimation fails, we analyze where failure-indicative signals emerge within agent trajectories. For each failed trajectory, we compute a step-level risk score and identify the execution step with the highest estimated anomaly. Then we analyze its relative position and dependency relation profile.
As shown in Fig 2, high-risk steps are distributed throughout the execution trajectory rather than concentrating near the final answer, which suggests that failures often originate from intermediate reasoning or interaction steps and gradually propagate to subsequent decisions. Furthermore, the failure step exhibits an average repetition score of 0.981 and a stagnation score of 0.883, while feedback-conflict and correction/retry relations also appear frequently. These patterns indicate that execution failures are associated with relational, structural dependencies among trajectories.
Overall, these observations reveal that uncertainty in agent execution is inherently trajectory-dependent. Consequently, modeling execution trajectories as linear sequences is insufficient to accurately characterize risk evolution. This empirical evidence motivates the graph-based uncertainty propagation framework proposed in the following section.
4 Methods
Motivated by the above insight, we propose Relational Uncertainty Propagation for Agents (RUPA), a relational trajectory-aware UQ framework for LLM agents. Fig 1 presents an overview of RUPA. Given an agent execution trajectory, RUPA converts the execution trajectory into a relational dependency graph. Then it propagates uncertainty through the edges of the graph to capture how execution risks accumulate across reasoning, tool use, and environment interaction. Finally, the propagated structural uncertainty is combined with the local uncertainty of the current reasoning step to produce a trajectory-aware uncertainty estimate.
4.1 Relational Trajectory Graph Construction
To capture the relational trajectory-dependencies in agent uncertainty quantification, RUPA represents each execution prefix as a directed trajectory graph
𝒢
=
𝒱
ℰ
\mathcal&#123;G&#125;=(\mathcal&#123;V&#125;,\mathcal&#123;E&#125;)
. Each node
i
∈
𝒱
i\in\mathcal&#123;V&#125;
corresponds to an execution event, including user instructions, assistant reasoning or actions, tool invocations, and environment observations. Directed edges
e
i
j
∈
ℰ
e_&#123;i,j&#125;\in\mathcal&#123;E&#125;
describe logical dependencies between historical events and the current reasoning step. RUPA constructs only dependency-related edges within a bounded historical context. We consider seven representative relation types:
•	• Sequential: the immediately preceding execution.

•	• Latest: the most recent environment or user instructions.

•	• Repetition: actions exhibiting highly similar reasoning patterns or tool usage.

•	• Progression: reasoning steps extending an existing solution step.

•	• Parallel: alternative reasoning branches under the same task context.

•	• Feedback: feedback to environment observations indicating execution failures or unstable outputs.

•	• Goal Alignment: semantic dependency between the current reasoning step and the original task objective.

The type of the edges is determined by features like embedding distance and matching cues. Together, these relations characterize how execution states interact throughout an agent trajectory, providing a structured representation for uncertainty propagation beyond simple temporal ordering. The detailed edge construction is shown in the Appendix.
4.2 Relation-aware Uncertainty Propagation
Given the trajectory graph
𝒢
\mathcal&#123;G&#125;
, RUPA propagates uncertainty from historical execution states to the current node. Unlike conventional sequential aggregation, RUPA uncertainty propagation is guided by dependency relations in the graph.
In particular, each node holds a local uncertainty
U
t
U_&#123;t&#125;
. For assistant nodes, local uncertainty is computed from predictive entropy. For environment nodes, uncertainty is estimated from observable interaction signals, including execution failures, empty tool responses, and conflicting environment feedback. These uncertainty values serve as the initial risk associated with each graph node.
Since different dependency relations should contribute unequally to possible future failures, RUPA learns a propagation weight for each graph edge, where relation types exhibiting stronger structural variation across trajectories receive larger propagation coefficients. The propagation weight of each edge is then determined by its relation reliability, relation strength, and temporal distance:

w
i

t
=
ρ
τ
i

t

r
~
i

t

δ
age
⁡
i
t
−
w_&#123;it&#125;=\rho_&#123;\tau_&#123;it&#125;&#125;\,\tilde&#123;r&#125;_&#123;it&#125;\,\delta^&#123;\mathrm&#123;age&#125;(i,t)-1&#125;,

where
δ
\delta
is the temporal decay factor. Consequently, structurally important historical dependencies exert greater influence, while obsolete execution states are gradually discounted. Specially, for goal-alignment edge, instead of computing an edge weight, we estimate a goal alignment score:

Q
i

t
=
−
S
⁡
y
t
x
Q_&#123;it&#125;=1-S(y_&#123;t&#125;,x)

where
S
⁡
y
t
x
S(y_&#123;t&#125;,x)
is a similarity function.
Finally, RUPA propagates uncertainty over the trajectory graph to estimate the structural risk of the current reasoning step. The propagated uncertainty is computed by aggregating uncertainty from all dependency-related historical nodes,

G
t
=
∑
i
∈
𝒩
⁡
t
w
i

t

P
i
+
Q
i

t
∑
i
∈
𝒩
⁡
t
w
i

t
+
ϵ
G_&#123;t&#125;=\frac&#123;\sum_&#123;i\in\mathcal&#123;N&#125;(t)&#125;w_&#123;it&#125;(P_&#123;i&#125;+Q_&#123;it&#125;)&#125;&#123;\sum_&#123;i\in\mathcal&#123;N&#125;(t)&#125;w_&#123;it&#125;+\epsilon&#125;,

where
P
i
P_&#123;i&#125;
denotes the propagated uncertainty stored at historical node
i
i
, and
𝒩
⁡
t
\mathcal&#123;N&#125;(t)
denotes the neighboring historical nodes connected to the current step. Besides graph propagation, RUPA also maintains an exponentially decayed uncertainty momentum to preserve long-range execution trends,

m
t
=
∑
k
<
t
γ
t
−
k

P
k
∑
k
<
t
γ
t
−
k
+
ϵ
H
t
=
η
g

G
t
+
η
m

m
t
m_&#123;t&#125;=\frac&#123;\sum_&#123;k<t&#125;\gamma^&#123;t-k&#125;P_&#123;k&#125;&#125;&#123;\sum_&#123;k<t&#125;\gamma^&#123;t-k&#125;+\epsilon&#125;,\qquad H_&#123;t&#125;=\eta_&#123;g&#125;G_&#123;t&#125;+\eta_&#123;m&#125;m_&#123;t&#125;,

where
H
t
H_&#123;t&#125;
denotes the propagated historical uncertainty. This formulation allows uncertainty to accumulate along dependency paths throughout the trajectory, enabling early execution failures to continuously influence subsequent reasoning even when the current generation itself appears confident.
RUPA combines the intrinsic uncertainty of the current generation
U
t
U_&#123;t&#125;
and the structural uncertainty accumulated throughout the history
H
t
H_&#123;t&#125;
by a simple additive formulation:

R
t
=
λ
u

U
t
+
λ
h

H
t
R_&#123;t&#125;=\lambda_&#123;u&#125;U_&#123;t&#125;+\lambda_&#123;h&#125;H_&#123;t&#125;,

The resulting score
R
t
R_&#123;t&#125;
serves as the uncertainty estimate of the current reasoning step and is propagated to subsequent execution states. For complete trajectories, RUPA aggregates the step-level uncertainty scores to obtain a trajectory-level uncertainty estimate, where larger scores indicate a higher probability of task failure.
5 Experiments
In this section, we evaluate RUPA on multi-turn agent tasks. The experiments assess both uncertainty estimation quality and the effect of uncertainty estimates on downstream agent execution.
5.1 Experimental Settings
Datasets. We evaluate all methods on 3 representative agent benchmarks:
τ
\tau
-2, Terminal-Bench-2, and GAIA, covering conversational decision making, terminal-based software engineering, and open-domain complex problem solving. Together, they provide a comprehensive evaluation of UQ methods under different reasoning and interaction patterns.
Baselines. We compare RUPA against five representative uncertainty quantification methods. PE estimates uncertainty using predictive entropy aggregated over the trajectory. SP uses sequence generation probability as a confidence signal. SAUP estimates uncertainty from scene-aware execution risks. Tracer performs trajectory-level UQ by aggregating interaction signals across the execution process. UProp models uncertainty propagation using pointwise mutual information. Together, these baselines cover both conventional token-level uncertainty estimation and recent trajectory-aware agent uncertainty quantification methods. The quality of each UQ method is evaluated with AUROC, AUPRC, and the best F1 score over all decision thresholds.
Models. Experiments are conducted using 6 representative open-source LLMs spanning multiple model families and scales: Qwen3.5-27B, Qwen3.6-35B-A3B, Gemma-4-26B-it, Gemma-4-31B-it, GPT-OSS-120B, and MiniMax-M2.7. These models provide complete reasoning traces and token-level probabilities required by all UQ methods.
Model
Method
Average
τ
\tau
Terminal-Bench
GAIA
AUROC
AUPRC
F1
AUROC
AUPRC
F1
AUROC
AUPRC
F1
AUROC
AUPRC
F1
Qwen3.5-27B
Entropy
Seq-prob
SAUP
Tracer
Uprop
RUPA
Qwen3.6-35B
Entropy
Seq-prob
SAUP
Tracer
Uprop
RUPA
Gemma4-26B
Entropy
Seq-prob
SAUP
Tracer
Uprop
RUPA
Gemma4-31B
Entropy
Seq-prob
SAUP
Tracer
Uprop
RUPA
GPT-oss-120B
Entropy
Seq-prob
SAUP
Tracer
Uprop
RUPA
MiniMax-M2.7
Entropy
Seq-prob
SAUP
Tracer
Uprop
RUPA
Table 2: Uncertainty quantification performance across agent benchmarks. The best result for each model is shown in bold.
5.2 Overall Performance
Table 2 summarizes uncertainty quantification performance across agent tasks and model families. Overall, our proposed RUPA consistently achieves the best uncertainty estimation performance across different model families, demonstrating that explicitly modeling trajectory-level dependency and uncertainty propagation is an effective solution for failure detection in long-horizon agent execution.
Traditional UQ methods struggle in long-horizon, interactive agent environments.
Traditional uncertainty quantification methods, including entropy and sequence probability, consistently underperform across nearly all settings. In particular, on Qwen3.5-27B, Entropy achieves only 0.559 AUROC on average, compared with 0.656 achieved by RUPA. A similar trend can be observed on GPT-OSS-120B, where Entropy obtains only 0.492 AUROC while RUPA improves it to 0.577. These results demonstrate that traditional UQ methods only exploit the confidence of the current generation and ignore dependencies introduced by previous reasoning and environment interactions, making them inadequate for multi-turn agent trajectories.
Sequential agent UQ methods can not fully detect risk propagation in complex step relations.
As shown in Table 2, recent agent-oriented uncertainty quantification methods improve over traditional confidence-based approaches by incorporating sequential execution information while they fail to capture relational structure based risk propagation. For instance, on Qwen3.6-35B, Tracer achieves 0.629 average AUROC, while RUPA further improves it to 0.645. Similarly, on Gemma4-26B, the SAUP baseline reaches 0.761 AUROC, whereas RUPA increases this score to 0.780. The improvement becomes even more evident on
τ
\tau
-2 and Terminal-Bench, where modeling relation-aware uncertainty propagation enables more accurate identification of failures accumulated over long execution trajectories.
RUPA achieves a favorable performance in agent trajectory failure detection.
Across all six evaluated models, RUPA achieves the highest average AUROC, AUPRC, and F1 score while consistently outperforming previous agent UQ approaches on individual benchmarks. In particular, RUPA improves the average AUROC from 0.608 to 0.656 on Qwen3.5-27B, from 0.629 to 0.645 on Qwen3.6-35B, from 0.761 to 0.780 on Gemma4-26B, from 0.842 to 0.861 on Gemma4-31B, and from 0.694 to 0.718 on MiniMax-M2.7. These results demonstrate the effectiveness and strong generalization ability of trajectory graph modeling and relational uncertainty propagation for agent uncertainty estimation.
5.3 Detailed Analysis
RUPA enables earlier failure detection with partial trajectories.
A practical UQ method should identify failure risks before the agent completes its entire execution process. To evaluate this capability, we conduct a prefix-based analysis in which each trajectory is truncated by retaining a fixed percentage or number of reasoning/action steps. Uncertainty estimation is then performed using only the partial trajectory available. Fig 3 demonstrates that RUPA consistently achieves higher uncertainty prediction performance. In particular, the advantage is particularly pronounced when only a small or moderate fraction of the trajectory is observed, which suggests that the propagated uncertainty signals emerge early during agent execution and can be leveraged to anticipate future failures before execution finished.

Figure 3: Prefix-based early failure detection on GAIA and Terminal-Bench with MiniMax-M2.7. Curves report AUROC and AUPRC when each method observes only a fixed percentage or a fixed number of steps from the trajectory prefix.
Model
Method
TB2
GAIA
Qwen3.5-27B
Random
Entropy
SAUP
Tracer
Ours
Gemma4-31B
Random
Entropy
SAUP
Tracer
Ours
GPT-OSS-120B
Random
Entropy
SAUP
Tracer
Ours
MiniMax-M2.7
Random
Entropy
SAUP
Tracer
Ours
Table 3: Uncertainty-guided sampling agent performance.

Figure 4: Entropy-matched analysis of trajectory-graph confidence signals.
RUPA’s uncertainty is able to translate into better agent performance.
To investigate whether improved uncertainty estimation can benefit agent execution, we built a trivial uncertainty-guided agent framework. At each decision step, the agent samples multiple candidate actions and selects the action associated with the lowest predicted uncertainty score. We evaluate this strategy on Terminal-Bench-2 and GAIA. Table 3 shows the final task accuracy, showing that RUPA consistently achieves the strongest downstream performance across all evaluated models and benchmarks. In particular, on Terminal-Bench-2, the accuracy of Qwen3.5-27B improves from 0.105 under random selection to 0.213 when guided by RUPA. Comparable gains are observed on GAIA, where RUPA consistently outperforms entropy-based and agent-specific uncertainty baselines. These results demonstrate that uncertainty estimates produced by RUPA are not only more accurate for failure detection but also actionable for improving agent decision making.
Graph-based trajectory modeling provides complementary uncertainty signals.
To understand whether graph-based trajectory modeling of RUPA provides additional uncertainty information than traditional confidence estimation alone, we compare uncertainty prediction performance under entropy-controlled settings. Specifically, we divide trajectories into bins with similar entropy-based uncertainty scores on GAIA trajectories generated by MiniMax-M2.7 and evaluate whether graph propagation can still distinguish successful and failed executions. Fig 4 shows that graph-based uncertainty remains highly informative even when entropy values are nearly identical. In low-entropy regions (e.g., Q1), conventional probability-based uncertainty estimators achieve AUROC performance of about 0.5 because local token confidence is highly similar across trajectories. In contrast, RUPA still achieves an AUROC of approximately 0.85 and substantially improves AUPRC to around 0.93. These results indicate that problematic dependency structures are sufficient in agent uncertainty propagation. Therefore, explicitly modeling trajectory relations provides complementary information beyond token-level confidence signals.
5.4 Ablation Study
To understand the contribution of each component in RUPA, we conduct ablation studies on the MiniMax-M2.7 model. Table 4 reports the uncertainty estimation performance under different ablation settings.
Method
AUROC
AUPRC
F1
Full RUPA
w/o graph modeling
w/o propagation
w/o 50% graph edges
w/ random graph
Table 4: Ablation study of RUPA on 3 agent task benchmarks.
Table 4 shows that both relational graph modeling and uncertainty propagation contribute substantially to the performance of RUPA. In particular, removing graph modeling leads to the largest performance degradation, reducing AUROC from 0.718 to 0.678 and AUPRC from 0.805 to 0.642, which demonstrates that representing agent trajectories as dependency graphs is essential for capturing failure-indicative structural information beyond local uncertainty estimates. When uncertainty propagation is further removed, performance also drops noticeably, demonstrating that explicitly propagating uncertainty across related execution states is critical for modeling long-range failure accumulation.
Furthermore, replacing the relational graph with a random topology results in a similar performance degradation to removing graph modeling, indicating that the performance gains arise from meaningful dependency structures rather than simply introducing additional graph features.
6 Conclusion
This paper studies uncertainty quantification for long-horizon LLM agents. We argue that uncertainty in agent execution arises from the dependency structure among reasoning steps, tool interactions, and environment feedback, rather than from isolated model predictions.
Motivated by this observation, we propose RUPA, a relation-aware uncertainty quantification framework that represents agent trajectories as dependency graphs and propagates uncertainty along meaningful execution relations to capture the accumulation of failure risks. Extensive experiments demonstrate that RUPA consistently outperforms both conventional uncertainty quantification methods and recent agent-specific baselines. RUPA also enables earlier failure detection and consistently improves downstream uncertainty-guided agent performance, highlighting the practical value of trajectory-aware uncertainty estimation for reliable autonomous agents.