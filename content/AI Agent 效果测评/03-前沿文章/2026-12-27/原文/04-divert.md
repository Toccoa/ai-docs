# 原文存档｜Efficient Agent Evaluation via Diversity-Guided User Simulation

> 来源：arXiv:2604.21480v1（cs.CL）　｜　日期：2026-04-23
> 原文链接：https://arxiv.org/abs/2604.21480
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Large language models (LLMs) are increasingly deployed as customer-facing agents, yet evaluating their reliability remains challenging due to stochastic, multi-turn interactions. Current evaluation protocols rely on linear Monte Carlo rollouts of complete agent–user conversations to estimate success. However, this approach is computationally inefficient, requiring re-processing identical conversation prefixes, and often fails to expose deep failure modes hidden behind rare user behaviors. In this work, we introduce DIVERT (Diversity-Induced EValuation via branching of Trajectories), an efficient, snapshot-based, coverage-guided user simulation framework for systematic exploration of diverse agent–user interactions. DIVERT snapshots the full agent–environment state at critical junctions and resumes execution from these points. By reusing shared conversation prefixes, it avoids regenerating identical early turns, reducing token cost. From each junction, it branches with targeted, diversity-inducing user responses, enabling directed exploration of alternative user responses. As a result, the evaluation is steered toward unexplored semantic paths and rare interaction states efficiently. Empirical experiments show that our framework both improves failure discovery efficiency compared to standard linear rollout protocols.

Figure 1: Standard Rollout Evaluation vs. DIVERT. Left: Conventional evaluation repeatedly rolls out full conversations from the beginning, often producing low-impact interactions and failing to explore deeper failure modes. Right: Our snapshot-based evaluation framework stores intermediate conversation states and branches at critical junctions with directed, diverse user responses, enabling more efficient exploration and improved discovery of failures (a full example is provided in Appendix A).
1 Introduction
Large language models (LLMs) are increasingly deployed as customer-facing agents that interact with users over multiple turns while invoking external tools and APIs Luo et al. (2025). Evaluating such agents is fundamentally different from single-turn LLM evaluation: behavior emerges from long interaction histories, stochastic decisions, compounding errors, and high evaluation cost Yehudai et al. (2025); Bandel et al. (2026). As a result, agent behavior is probabilistic: both the agent’s decisions and the user’s responses may vary across runs, even under identical initial conditions Ma et al. (2026).
Consequently, meaningful evaluation requires multiple executions of the conversation between the agent under test and a user simulator. Repeated runs serve two distinct purposes. First, they expose user-side diversity: different user behaviors or responses can lead the agent down qualitatively different conversation paths, revealing how robustly the agent handles variation in interaction. Second, they test agent-side consistency: an agent that succeeds only intermittently on the same task is fundamentally unreliable in deployment. To capture these effects, recent benchmarks such as
τ
\tau
-bench Yao et al. (2024) adopt interactive evaluation protocols that execute full conversations and report aggregate success metrics over multiple trials.
However, the dominant evaluation paradigm remains linear Monte Carlo rollout from the initial state, i.e., repeatedly sampling independent stochastic trajectories from identical initial conditions to estimate success Liu et al. (2023); Zhou et al. (2023b). This approach is not always optimal in practice. First, repeated rollouts are wasteful: they regenerate nearly identical early prefixes, such as routine logins or basic diagnostic questions, incurring unnecessary token cost Kapoor et al. (2024). Second, because these prefixes are only semantically similar rather than token-identical, they limit KV-cache reuse Kwon et al. (2023). Appendix E.1 quantifies exact shared-prefix overlap as a proxy for this structural opportunity. Third, it provides limited coverage: standard user simulators favor high-probability, cooperative behaviors, making it unlikely to expose failures that arise only after rare user responses (Nakash et al., 2025a). As agents scale to longer horizons and more realistic service domains, these inefficiencies become a bottleneck.
A key observation motivates our work: while current evaluations are linear, agent trajectories are inherently tree-structured. Many conversations share long prefixes and diverge only at a small number of critical interaction points. Restarting evaluation from the root discards this structure, preventing systematic exploration once a fragile or promising state is reached.
We propose a snapshot-based, coverage-directed user simulation framework that explicitly exploits this tree structure. Instead of repeatedly restarting from the initial state, we snapshot the full agent–environment state at critical junctions and branch evaluation from these points. A targeted divergence mechanism generates semantically distinct but intent-consistent user responses, steering the agent toward unexplored continuations and deep failure modes. Our results demonstrate that coverage-guided, snapshot-based evaluation is a more cost-effective and informative alternative to conventional linear rollouts for evaluating customer-facing LLM agents.
2 Related Work
Agent Evaluation Benchmarks.
General agent benchmarks such as AgentBench Liu et al. (2023), GAIA2 Mialon et al. (2023), and WebArena Zhou et al. (2023b) assess agents’ reasoning, tool use, and web interaction across diverse tasks and environments. For customer-facing settings with explicit policy-adherence requirements,
τ
\tau
-bench Yao et al. (2024) and
τ
\tau^&#123;2&#125;
-bench Barres et al. (2025) model realistic service domains (e.g., airline, retail, telecom), incorporating tools, policies, and LLM-based user simulators.
User Simulation.
The robustness of agent evaluation relies heavily on the User Simulator. While early simulators relied on rigid agenda-based rules Sekulić et al. (2024), recent advancements utilize LLMs to generate diverse interactions. A key limitation of standard LLM-based simulators is "benevolence bias", i.e., their tendency to be overly cooperative and thus unrepresentative of realistic user behavior. Recent work Kour et al. (2025); Shim et al. (2025); Nakash et al. (2025a) addresses this by introducing "Non-Collaborative User Simulators" that model adversarial behaviors such as malicious intent, emotional manipulation, and insistence. Complementary work studies adversarial perturbations at the agent or tool level, such as prompt injection Debenedetti et al. (2024); Nakash et al. (2025b), but does not explicitly target systematic, coverage-oriented variation during evaluation. DIVERT is orthogonal to this choice of user strategy: rather than proposing a specific cooperative or adversarial simulator, it provides a branching evaluation structure that can incorporate benign, adversarial, or red-teaming user policies.
Evaluation Efficiency.
A current limitation of these benchmarks is that they rely almost exclusively on restart-from-root Monte Carlo rollouts to estimate capability and reliability Barres et al. (2025); Hariri et al. (2025). This leads to substantial redundancy in early conversation prefixes, poor coverage of deep interaction failures, and significant computational and economic inefficiency. Recent “Cost-of-Pass” analyses Erol et al. (2025); Mialon et al. (2023); Wang et al. (2025) show that achieving reliable statistics often requires prohibitive token budgets due to repeated regeneration of identical prefixes.
While tree-based methods such as Monte Carlo Tree Search (MCTS) are emerging in agent training, planning, and reasoning Zhou et al. (2023a); Yao et al. (2023); Tang et al. (2026), current evaluation frameworks lack a corresponding branching mechanism and rely on linear restart sampling.
3 Method
Algorithm 1 DIVERT Pipeline
1: Task set
𝒯
\mathcal&#123;T&#125;
, agent model
M
agent
M_&#123;\text&#123;agent&#125;&#125;
, user model
M
user
M_&#123;\text&#123;user&#125;&#125;
, #rollouts per task
R
R
, #branches per task
B
B
, #candidate generations
K
K
2:
𝒟
=
∅
\mathcal&#123;D&#125;\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;=&#125;&#125;\emptyset
3: for
T
∈
𝒯
T\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;\in&#125;&#125;\mathcal&#123;T&#125;
:
4:
𝒟
∪
⁣
=
Rollout

T
M
user
M
agent
R
\mathcal&#123;D&#125;\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;\cup=&#125;&#125;&#123;\color[rgb]&#123;0,0.3984,0.8008&#125;\text&#123;Rollout&#125;&#125;(T,M_&#123;\text&#123;user&#125;&#125;,M_&#123;\text&#123;agent&#125;&#125;,R)
5:   for
s
=

…

B
s\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;=&#125;&#125;1\dots B
:
6:
τ
∼
𝒟
\tau\sim\mathcal&#123;D&#125;
7:
j
=
JunctionChooser

τ
j\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;=&#125;&#125;&#123;\color[rgb]&#123;0,0.3984,0.8008&#125;\text&#123;JunctionChooser&#125;&#125;(\tau)
8:
⊳
\triangleright
Directed generation of alternative user responses
9:    for
k
=

…

K
k\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;=&#125;&#125;1\dots K
:
10:
u
k
=
DirectedUserGen

τ
j
u_&#123;k&#125;\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;=&#125;&#125;&#123;\color[rgb]&#123;0,0.3984,0.8008&#125;\text&#123;DirectedUserGen&#125;&#125;(\tau,j)
11:
d
k
=
−
Sim

u
k
u
j
d_&#123;k&#125;\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;=&#125;&#125;1-&#123;\color[rgb]&#123;0,0.3984,0.8008&#125;\text&#123;Sim&#125;&#125;(u_&#123;k&#125;,u_&#123;j&#125;)

12:
k
⋆
=
argmax
k

d
k
k^&#123;\star&#125;\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;=&#125;&#125;&#123;\color[rgb]&#123;0,0.3984,0.8008&#125;\text&#123;argmax&#125;&#125;_&#123;k&#125;\;d_&#123;k&#125;
13:
u
⋆
=
u
k
⋆
u^&#123;\star&#125;\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;=&#125;&#125;u_&#123;k^&#123;\star&#125;&#125;
14:
⊳
\triangleright
Resume simulation from junction j
15:
τ
′
=
Resume

τ
j
u
⋆
\tau^&#123;\prime&#125;\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;=&#125;&#125;&#123;\color[rgb]&#123;0,0.3984,0.8008&#125;\text&#123;Resume&#125;&#125;(\tau,j,u^&#123;\star&#125;)
16:
𝒟
∪
⁣
=
&#123;
τ
′
&#125;
\mathcal&#123;D&#125;\mathrel&#123;&#123;\color[rgb]&#123;0.5,0,0.5&#125;\cup=&#125;&#125;\&#123;\tau^&#123;\prime&#125;\&#125;

We present an efficient, coverage-guided evaluation pipeline for interactive agents. Our method replaces repeated rollouts from the root with branching from critical mid-trajectory states, enabling efficient and diverse exploration of agent behavior.
3.1 Overview of the DIVERT Pipeline
DIVERT evaluates interactive agents by resuming execution from intermediate states rather than repeatedly restarting from the initial state. We select an existing trajectory, then we identify critical "junction points" - interaction states where alternative behaviors are likely to emerge. At each junction, we use a pre-saved snapshot of the complete execution state, including the agent context, environment state, and conversation history. The simulation then proceeds by restoring these snapshots and continuing execution from them. Each continuation introduces controlled user divergence, allowing us to explore plausible alternative interaction paths branching from the same prefix. This process enables systematic coverage of under-explored behaviors while avoiding the cost of full linear rollouts from the beginning of the trajectory. Branching is applied iteratively across multiple evaluation rounds: after each resumed execution, the resulting trajectories become eligible for further resumption, subject to a configurable iteration budget. This process progressively expands evaluation coverage toward under-explored regions of the interaction space. The pipeline consists of four stages: (i) initial rollout and state caching (snapshot), (ii) junction selection, (iii) diversity-guided user response generation, and (iv) snapshot-based resumption and execution. The number of resumed executions spawned from each trajectory (number of branches) is treated as a hyperparameter.
3.2 Junction Selection
Given a trajectory, we use an LLM-based junction chooser to identify the critical point at which an alternative user response is likely to alter downstream agent behavior. The junction chooser receives as input the full trajectory, including user messages, agent responses, and tool calls, serialized into a structured prompt. It outputs (i) the index of the user turn to modify and (ii) a brief justification for why changing this turn should induce maximal behavioral change while preserving intent. Token usage for this step is tracked separately. Junction selection is performed independently for each branching attempt, allowing different counterfactual pivots to be selected across repetitions. This process enables targeted branching at semantically meaningful decision points, rather than arbitrary or uniformly sampled turns. Additional implementation details, hyperparameters, and prompt templates are provided in Appendix B.2.
While trajectory sampling can be implemented in various ways in practice (Step 5 in Alg. 1), here we employ a round-robin approach to avoid introducing bias toward failed trajectories.
3.3 Diversity-Guided Directed User Response Generation
At the selected junction, we generate a small set of alternative user responses. Let
k
k
denote the number of candidate responses, fixed to
k
=
k=3
in all experiments. Candidate generation is conditioned on the full conversation context up to the junction, the task purpose, and the user backstory. The prompt explicitly instructs the model to preserve the original task intent while inducing meaningful semantic variation relative to the original user response. To maximize coverage, we select the candidate that is maximally dissimilar to the original user response according to cosine similarity in a shared embedding space. Responses are embedded using the sentence-transformers model, with embeddings normalized prior to similarity computation. The candidate with the lowest cosine similarity to the original response is selected. Exact prompt templates, model and selection details are provided in Appendix B.3.
To prevent drift from the original task objective, candidate generation is explicitly conditioned on the scenario’s user backstory and evaluation purpose. We further verify intent preservation via an offline, post-hoc LLM-as-a-judge analysis comparing original and branched user messages against the task purpose (this check is not used during generation and does not affect evaluation cost). On the Airline domain (over 700 trajectories), branched messages exhibit a lower intent-miss rate than the original simulator outputs (25.27% vs. 28.12%), indicating that directed generation does not degrade alignment and in fact slightly improves it. Full details are provided in Appendix F.
3.4 Snapshot-Based Branching and Execution
Snapshots are taken before each user turn and include the full conversation history, agent state, tool environment state, simulator context, and the original random seed. Once a junction is selected and a divergent user response is chosen, we reload the cached execution state corresponding to the step immediately preceding the selected user turn and resume the interaction from that point.
By reusing cached prefixes, branching avoids re-generating identical early turns and significantly reduces token consumption. It also preserves exact prefixes before branching, creating potential for KV-cache reuse under compatible serving systems; we quantify this shared-prefix structure in Appendix E.1. The agent is then re-executed forward under identical conditions, with only the modified user input changed, until termination criteria are reached.
This mechanism allows multiple alternative futures to be explored efficiently from a single trajectory prefix. Technical details of state serialization, caching, and replay are described in Appendix B.
3.5 Controlling Coverage and Cost
The number of branches per trajectory is controlled by the branch-number parameter. Increasing the number of branches increases coverage by exploring more alternative interaction paths (and generating more trajectories), at the cost of additional tokens. Token usage for junction selection and directed user generation is tracked separately and is negligible relative to agent token cost (0.2%–0.08% of the total evaluation cost when assessing a SOTA frontier agent using GPT-OSS-120B as the evaluation framework; Appendix E. Importantly, even after accounting for this overhead, DIVERT yields a net reduction in total tokens compared to a full linear rollout, saving both agent tokens and evaluation-side tokens per trajectory.
4 Experimental Setup
We evaluate DIVERT by comparing it to standard linear rollout evaluation under identical agent, environment, and token-budget conditions.

Figure 2: Errors Discovery Rate. Number of failed trajectories per 100K agent tokens for GPT-OSS-120B and Gemini-2.5-Flash across increasing branch budgets. The notation
+
K
8&#123;+&#125;K
denotes 8 full rollouts with
K
K
additional mid-trajectory branches using DIVERT. The dashed horizontal line marks the corresponding baseline, namely linear rollout using the same total number of trajectories without branching.
4.1 Benchmarks
We conduct experiments on the
τ
\tau
-bench collection Yao et al. (2024), which evaluates user-facing LLM agents in realistic, multi-turn tasks, on three
τ
\tau
-bench domains: Airline, Retail, and Telecom. Each domain comprises a fixed set of tasks. Every task specifies an initial user intent, available tools, and an executable success predicate. Together, these define the seed from which the multi-turn interaction between the user simulator and the agent unfolds.
Note that defining new tasks in this setting is non-trivial, as each task requires a fully aligned backend setup, including tools, policies, gold success criteria, consistent database entries, and a coherent user story. Consequently, evaluation protocols in
τ
\tau
-bench and similar benchmarks rely on repeated executions of the same task with stochastic agent and user behavior rather than continuously introducing new tasks.
Models
We report main results using OpenAI GPT-OSS-120B Agarwal et al. (2025) and Gemini-2.5-Flash Google DeepMind (2025), two instruction-tuned LLMs that differ in provider, architecture, and deployment setting. In all setups, models are evaluated with GPT-OSS-120B serving as the user simulator, chosen for its favorable cost–performance tradeoff, except in the heterogeneous setup where we explicitly vary the agent and simulator models (Appendix D.2).
All comparisons between linear rollouts and DIVERT use identical decoding settings within each model configuration. Full generation and decoding parameters are provided in Appendix G.
Evaluation Metrics.
We report two primary metrics that jointly capture efficiency and coverage.
Errors per 100K Tokens (Efficiency) measures the number of failed trajectories normalized by the total number of tokens generated by the agent (per 100K), reflecting the efficiency with which an evaluation method uncovers failures relative to the generated tokens. We use token counts because they provide a reproducible, infrastructure-agnostic efficiency signal that is comparable across both API-based and self-hosted deployments, unlike wall-clock time or system-level measurements. Task Failure Count (Coverage) measures the number of unique tasks for which at least one failure is observed, capturing coverage across the benchmark and quantifying how many distinct tasks the evaluation method is able to break.
Together, these metrics capture both efficient failure discovery and the ability to expand coverage to new, previously unseen task-level failures.
We keep the proprietary-model evaluation budget bounded because large-scale repeated
τ
\tau
-bench runs across all three domains are expensive to reproduce.
5 Results
RO
Branches
Err/100K
↑
\uparrow
Fail C.
↑
\uparrow
T
↓
\downarrow
388K
658K
1.0M
1.3M
1.4M
715K
985K
1.4M
1.6M
1.9M
1.1M
1.4M
1.7M
2.0M
2.3M
Table 1: Varying rollouts and branches configurations on Airline domain (GPT-OSS-120B). RO, Err/100K, Fail C., and T denote Rollouts, Errors found per 100K tokens, Task Failure Count, and Total Tokens, respectively. Increasing branches consistently improves failure discovery efficiency (Err/100k) and coverage unique failure count.
Figure 3: Task Failure Counts across Domains. Heatmaps show the number of tasks with at least one failure (out of
N
N
) as a function of number of branches (x-axis) and rollout iterations (y-axis) with GPT-OSS-120B as agent. The vertical black line separates the baseline setting (left, no branches) from branch-based evaluation (right). Failure coverage increases with additional branches.
5.1 Errors Discovery Rate (Efficiency)
Figure 2 reports the number of agents’ failures discovered per 100K agent tokens under an increasing number of branches, comparing standard linear rollouts with our branch-based evaluation.
Across all three domains and both GPT-OSS-120B and Gemini-2.5-Flash, our branch-based evaluation is consistently more token-efficient than full rollouts. Even a single branch (8+1) consistently improves failure discovery per token, indicating that reusing shared prefixes and selectively branching from mid-trajectory states reallocates computation toward higher-leverage execution paths rather than redundant regeneration.
Efficiency gains grow monotonically with additional branches. The Full table with extended branch and rollout configurations results are reported in Appendix D. Overall, these results demonstrate that snapshot-based, coverage-guided user simulation provides a strictly more efficient evaluation regime. Table 1 shows that, under a fixed trajectory budget, reallocating trials from restart-from-root rollouts to snapshot-based branches consistently improves both failure discovery efficiency and task-level coverage.
5.2 Task Failure Count (Coverage)
While error discovery rate captures evaluation efficiency, we next analyze coverage: how many distinct tasks exhibit at least one failure, and whether directed, diversity-guided user responses uncover of additional failure points along agent trajectories.
Figure 3 shows that increasing the number of branches substantially improves task-level failure coverage across all domains. For a fixed number of trajectories, using DIVERT with increasing number of branches consistently exposes failures in more tasks compared to standard rollouts, indicating broader exploration.
The heatmaps further reveal a clear saturation effect with respect to rollout iterations: increasing the number of rollouts alone yields diminishing gains in coverage, while increasing the branch budget unlocks new failing tasks. This contrast highlights that many failure modes are not addressed by repeated restarts, but require directed branching from the original conversations.
Together with the efficiency results, these findings show that DIVERT not only discovers failures faster, but also expands coverage to a wider set of tasks, yielding a more informative evaluation.
Analysis
Most Dis.
2nd Dis.
3rd Dis.
N
Candidate
Trajectory
Table 2: Diversity selection validation. Mean similarity averaged across all domains; lower values indicate greater divergence. Full per-domain results are provided in Tables 9 and 10.
5.3 Diversity Selection Validation (Coverage)
We further validate that the diversity-selection step produces meaningful variation at both the candidate and trajectory levels. First, at the candidate level, we compare each generated response candidate with the original user utterance. As summarized in Table 2, across 4,500 candidates, the most dissimilar candidate has substantially lower similarity to the original utterance than the second and third candidates, with the same ordering observed in all domains.
Second, at the trajectory level, we continue each candidate from the same junction and compare the resulting conversation suffix with the original suffix. Across 1,200 continuations, lower-similarity candidates also produce more divergent downstream trajectories. This shows that DIVERT’s diversity criterion is not only local to the next user utterance, but translates into meaningfully different conversations; full per-domain results are provided in Appendix D.3.
Variant
Errors/100K
↑
\uparrow
Fail. C
↑
\uparrow
Baseline (Full Rollouts)
Base + JC
Base + JC + DG
Base + JC + DG + DC
Table 3: Ablation over linear rollouts (GPT-OSS-120B). Results are averaged across domains under a fixed 12-trajectory budget (12 full rollouts for baseline; 8 rollouts + 4 splits for our method). JC: junction chooser; DG: directed user generation; DC: diverse response selection.
5.4 Ablation Study
To demonstrate the importance of each component in DIVERT, we ran a series of ablation evaluations (see Table 3). We ablate DIVERT by incrementally adding its core components on top of standard linear rollouts (Table 3). Using only the junction chooser (JC) starts new evaluation conversations from critical points of existing trajectories, without the directed user generation part, namely the user continues naturally from a chosen point in the conversation. This naturally reduces evaluation cost, leading to higher errors per 100K tokens; however, because exploration is limited to continuations of previously observed prefixes, this setting presents a reduced ability to uncover failures in new tasks compared to full rollouts (Task Failure Count). Adding directed user generation (DG) substantially improves both error discovery and task-level failure coverage by actively steering exploration toward unexplored behaviors, as seen in Table 3. Finally, diverse response selection (DC) provides additional gains by mitigating responses that might have come out too similar to the original evaluation that was running. Overall, while JC alone primarily improves efficiency by avoiding full trajectory regeneration, effective failure discovery requires targeted and diverse user perturbations.
6 Conclusions
Our work is motivated by the observation that not all dialogue turns equally influence downstream agent behavior. In many interactive settings, early prefixes, such as greetings, authentication, or static context, have little impact on later decisions. Repeatedly regenerating these low-impact turns, therefore, wastes tokens.
DIVERT reuses shared prefixes across rollouts and reallocates computation to branch at behaviorally salient decision points, where agent actions meaningfully diverge. By resuming from these pivotal mid-trajectory states, evaluation achieves broader behavioral coverage without increasing overall cost.
Future work includes extending branching beyond user turns to tool outputs and environment dynamics, enabling dynamic task variation and richer counterfactual evaluation. Another direction is to replace the current LLM-based junction chooser and cosine-similarity diversity selection with alternative signals, such as similarity or perplexity-based junction selection and diversity metrics beyond cosine similarity.
Acknowledgments
We thank Jonathan Benayahu for his early feedback and contributions during the ideation of this work. We are grateful to Ella Rabinovich and Boaz Carmeli for their helpful comments during the writing process. We also thank the anonymous reviewers for their constructive feedback, which helped improve this paper.
