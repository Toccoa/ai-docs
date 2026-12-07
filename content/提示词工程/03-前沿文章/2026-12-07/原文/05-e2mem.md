# 原文存档｜E2Mem: Learning to Evolve Agentic Memory Efficiently via Reasoning within Semantic Boundaries

> 来源：arXiv（香港科技大学）　｜　日期：2026-12-03（arXiv 提交）
> 原文链接：https://arxiv.org/abs/2612.05645
> 说明：本文件为原文存档（arXiv HTML 清洗；行内公式按 alttext 以 $...$ 保留），供与中文译文对照。

---

### Abstract

Memory-augmented LLM agents leverage historical experiences and contextual knowledge to support robust long-horizon reasoning and interactions. However, existing RL-based memory agents face critical bottlenecks: memory construction often operates on pre-defined structures and isolated sentences or fixed-length chunks, ignoring cross-turn semantic dependencies and leading to severe redundancy and fragmentation.
To address these issues, we propose E2Mem, an efficient evolution paradigm for agentic memory via Reasoning within Semantic Boundaries.
E2Mem redefines the basic memory unit from isolated chunks to segments partitioned by semantic boundaries, ensuring semantic continuity and preserving information integrity during memory construction.
Building upon these semantic boundaries, we introduce a reasoning-driven memory construction mechanism that empowers agents to autonomously explore optimal memory construction strategies, replacing rigid pre-defined constraints.
Finally, reinforcement learning (RL) is integrated to enhance the agent’s memory refinement capabilities.
Experimental results on the LongMemEval benchmark demonstrate that E2Mem achieves a 2.7 $times$ context compression ratio, substantially reducing memory cost while still outperforming strong baselines in accuracy (i.e., 4.1% $sim$ 47.0% gains).

### 1 Introduction

Large Language Models (LLMs) have achieved remarkable success in many tasks, but their consistency in long-horizon interactions is bottlenecked by fixed context windows and the “lost-in-the-middle” problem Guo et al. (2025); Liu et al. (2024). To address this, researchers rely on explicit memory mechanisms—external modules storing historical information Maharana et al. (2024); Packer et al. (2023)—enabling agents to maintain persistent states and accumulate experiences.

Current memory agents typically organize information via heuristic rules over turn-level or fixed-length chunks Chhikara et al. (2025). Recently, frameworks like Memory-R1, MemAgent, and Mem- $alpha$ Wang et al. (2025); Yan et al. (2025) introduced multi-turn Reinforcement Learning (RL) to automate memory management. While RL outperforms pure heuristics, existing methods still suffer from fundamental limitations in granularity and structural design.

Figure 1: Comparison of memory construction paradigms. Existing methods rely on rigid boundaries such as (a) Turn-level or (b) Fixed-length segmentation, which ignore natural semantic boundaries, leading to redundancy and semantic discontinuity. In contrast, (c) E2Mem introduces Semantic Boundary-aware Segmentation, which dynamically aligns memory within complete semantic episodes, preserving the logical continuity of interactions while generating concise memory.

Specifically, constructing memory at fixed granularities ignores natural semantic boundaries (Fig. 1), disrupting conversational continuity. Forcing an RL agent to operate on these fragmented, truncated blocks yields noisy observation states, leading to two major issues: (1) Inefficiency and redundancy, as agents are forced to generate overlapping entries for disjointed pieces of the same topic, and (2) Logical disconnection, where cross-turn causal links are broken. Furthermore, existing works often confine agents to pre-designed schemas (e.g., Profile, Facts, Episode), preventing them from autonomously evolving memory structures to fit varying scenarios.

Inspired by cognitive science, we argue that memory units should align with human-intuitive episodes to maintain semantic continuity, rather than being arbitrarily sliced Zacks and Swallow (2007); Xu et al. (2021). Moreover, representations should emerge through interaction, optimized end-to-end via task feedback Hu et al. (2025). Therefore, we shift from rigid partitioning to dynamic semantic boundaries, formulating memory curation as a self-reasoning sub-task. Grounded in this continuous, high-fidelity space, our RL agent efficiently learns a “think-then-memorize” policy to autonomously decide what to retain and compress.

In this paper, we introduce E2Mem (Efficient Evolving Memory), featuring three core components:
(1) Lightweight Semantic Boundary-aware Segmentation: We change the memory unit from rigid chunks to semantically continuous episodes. Instead of computationally heavy LLM-based parsing, we employ a lightweight similarity heuristic to demarcate boundaries. This maximizes efficiency while providing a sufficiently continuous semantic space for the RL agent.
(2) Reasoning-driven Memory Construction: We replace rigid schemas with an autonomous reasoning mechanism, enabling the agent to freely determine memory structures without predefined constraints.
(3) Bi-level RL Optimization: We optimize memory construction via multi-turn GRPO. To overcome the sparsity and query-bias of QA-based outcome rewards, we introduce dense, turn-level rewards focusing on compression efficiency and quality, drastically accelerating convergence and ensuring robust generalization.
Our main contributions are summarized as follows:

•

We propose E2Mem, a novel framework integrating semantic boundary-aware segmentation with a “think-then-memorize” paradigm. This empowers agents to autonomously distill information into compact, high-quality representations within continuous semantic spaces.

•

We introduce multi-turn RL optimization via a bi-level reward design, combining sparse outcome signals with dense, query-agnostic turn-level rewards (balancing quality and efficiency) to overcome reward sparsity and prevent overfitting.

•

Empirical results on LongMemEval benchmark demonstrates that E2Mem achieves up to 2.7 $times$ compression, significantly reducing management costs while outperforming strong baselines in accuracy by 4.1% $sim$ 47.0%.

Figure 2: Overview of the E2Mem framework. It consists of three modules: (1) Phase 1: Semantic Boundary-aware memory segmentation partitions dialogue history into semantic segments; (2) Phase 2: Reasoning-driven memory generation generates memory triplets (Summary, Tags, Content) via “Think-then-Memorize”; and (3) Phase 3: Topic-triggered memory updating uses topic-triggered memory merging to perform on-demand updates.

### 2 Related Works

### 2.1 Heuristic Design for Agentic Memory Systems

A series of works construct agentic memory systems using heuristic rules and predefined architectures. Mem0 Chhikara et al. (2025), Zep Rasmussen et al. (2025) and MIRIX Wang and Chen (2025) employ fixed templates and retrieval pipelines, while MemGPT Packer et al. (2023) and MemoryOS Kang et al. (2025) control memory eviction through LRU policies or heuristic scores. To enhance structural reasoning, A-Mem Xu et al. (2025), G-Memory Zhang et al. (2025a) and SGMem Wu et al. (2025) organize memory into explicit graph structures. While these methods offer systematic advantages, their memory granularity, structural forms, and update strategies are mostly static and manually designed, lacking the ability to adaptively evolve based on task requirements and environmental feedback.

### 2.2 RL-Optimized Memory Agents

Distinct from heuristic systems, RL-optimized agents explicitly model memory management as a sequential decision-making problem. MemAgent Yu et al. (2025) and MEM1 Zhou et al. (2025) learn to generate summaries to control context length, while Memory-R1 Yan et al. (2025), Mem- $alpha$ Wang et al. (2025), and Memory-as-Action Zhang et al. (2025b) incorporate operations (updating, appending, discarding) into a unified action space optimized by task rewards. However, most existing approaches still rely on predefined memory representations and fixed granularity. This constrains the exploration space for RL, making it difficult for agents to learn how to generalize and summarize memories in an efficient manner.

### 2.3 Dynamic Context Segmentation

In response to "semantic fragmentation," recent works explore dynamic context segmentation. SeCom Pan et al. (2025) proves that segment-level units outperform traditional granularities, while LightMem Fang et al. (2025), EM-LLM Fountas et al. (2024) and Nemori Nan et al. (2025) propose dynamic segmentation based on attention, similarity, or surprise metrics. Although recognizing the significance of dynamic segmentation, they are still confined to heuristic processing pipeline designs, falling short of leveraging RL to further refine memory representations. Moreover, unlike methods relying on expensive LLM calls for fine-grained topic parsing, we argue that a roughly complete semantic boundary is enough for agents to learn continuous representations. We therefore utilize a lightweight similarity metric to define semantic boundaries, ensuring maximum efficiency.

### 3 E2Mem Framework

This section details the architecture and workflow of E2Mem. As shown in Fig. 2, the memory evolution contains three phases: Semantic boundary-aware memory segmentation, Reasoning-driven memory generation, and Topic-triggered memory updating.

We consider a memory construction task where an agent processes a long-horizon dialogue between a user and an assistant. The dialogue history is represented as $mathcal\{D\}=\{(u_\{1\},v_\{1\}),(u_\{2\},v_\{2\}),dots,(u_\{T\},v_\{T\})\}$ , where $u_\{t\}$ denotes the user input and $v_\{t\}$ is the assistant’s response. The objective of E2Mem is to transform the long-horizon dialogue $mathcal\{D\}$ into a compact memory bank $mathcal\{M\}$ .

### 3.1 Semantic Boundary-aware Segmentation

To overcome the semantic fragmentation caused by fixed chunking, we partition the raw dialogue sequence $mathcal\{D\}$ into a set of semantically coherent segments $\{S_\{1\},S_\{2\},dots,S_\{T\}\}$ . Unlike LightMem Fang et al. (2025) and SeCom Pan et al. (2025) which use powerful LLMs to detect topic boundaries for higher precision. However, in long-horizon interactions, invoking LLMs for step-by-step boundary detection introduces prohibitive computational costs. To maximize efficiency, we deliberately choose the lightweight cosine-similarity metric. This simple heuristic provides a rough but semantically continuous block. The inevitable minor noises or imprecise boundaries from this lightweight approach are seamlessly handled by our downstream RL-driven reasoning agent, which learns to autonomously filter irrelevancies. Thus, E2Mem achieves optimal memory quality without paying the extra costs at the segmentation stage.

Specifically, for the $i$ -th dialogue turn, we compute the cosine similarity of its embedding vector $mathrm\{sim\}(e_\{i\},e_\{i-1\})$ . A boundary is defined when the semantic similarity drops below a pre-defined threshold. Importantly, threshold selection critically impacts segmentation quality. However, since semantic similarity between dialogue turns varies greatly across datasets, manually presetting a static threshold is often sub-optimal and complicated. Therefore, we utilize an automated search strategy to dynamically determine the optimal threshold per dialogue, as detailed in Appendix A.

This process ensures that each segment $S_\{t\}$ is semantically self-contained and independent.

### 3.2 Reasoning-driven Memory Generation

After receiving a segment $S_\{t\}$ , E2Mem will extract critical information using a two-stage “think-then-memorize” mechanism. This prompts the agent to anticipate the future utility of the context and organize memory for high-fidelity compression. Together with our Bi-level Reward Design in Section 4.2, this proactive reasoning prevents the agent from overfitting to narrowly query-specific details. The generation process can be formalized as:

$(p_\{t\},m_\{t\})=mathrm\{LLM\}_\{agent\}(S_\{t\}).$

(1)

### Planning Phase (Thinking):

The agent first generates a reasoning trajectory $p_\{t\}$ to determine the organizational structure of the content (e.g., single vs. multiple items, token budget allocation, and information retention strategy).

### Generation Phase (Memorizing):

Guided by the planning trajectory $p_\{t\}$ , E2Mem outputs a structured triplet $m_\{t\}=langle s_\{t\},g_\{t\},c_\{t\}rangle$ :

•

Semantic Summary ( $s_\{t\}$ ): A concise description of the core content within $S_\{t\}$ .

•

Tag List ( $g_\{t\}$ ): A set of keywords reflecting the topic category (e.g., “User Preference”, “Travel”).

•

Memory Content ( $c_\{t\}=\{c^\{i\}_\{t\}\}^\{N_\{t\}\}_\{i=1\}$ ): The well-organized memory content (list), which contains $N_\{t\}(N_\{t\}geq 1)$ distinct items.

Unlike traditional fixed memory structures, $c_\{t\}=\{c^\{i\}_\{t\}\}^\{N_\{t\}\}_\{i=1\}$ employs a flexible format that allows for multiple distinct memory items, adaptively organized by agent. This unconstrained format empowers the agent to construct memories in a concise and efficient manner through autonomous reasoning. Additionally, $s_\{t\}$ and $g_\{t\}$ capture topic-related metadata, which facilitate subsequent topic-triggered memory updates. Finally, the memory bank stores each memory item alongside its corresponding embedding, denoted as $mathcal\{M\}_\{t\}=\{c^\{i\}_\{t\},mathbf\{e\}^\{i\}_\{t\}\}^\{N_\{t\}\}_\{i=1\}$ .

### 3.3 Topic-triggered Memory Updating

To maintain the consistency and reduce the redundancy of the memory bank $mathcal\{M\}_\{t\}$ , the newly generated memory $m_\{t\}$ cannot be simply appended. Instead, it undergoes a similarity match against existing segments $\{m_\{1\},dots,m_\{n\}\}$ . We define a retrieval function to find the segments that need to be updated by computing the semantic correlation:

$mathrm\{score\}(m_\{t\},m_\{i\})=mathrm\{sim\}\{(s_\{t\},g_\{t\}),(s_\{i\},g_\{i\})\},$

(2)

where the function $mathrm\{sim\}(x,y)$ calculates the cosine similarity between the embedding vectors of $x$ and $y$ . Specifically, the semantic similarity between segments is computed based on the embeddings of their respective summaries $s_\{t\}$ and tags $g_\{t\}$ . If $mathrm\{score\}>tau_\{merge\}$ (where $tau_\{merge\}$ is the evolution threshold), a Merge-update is triggered. The agent synthesizes the retrieved memory contents $c_\{old\}$ with the new entry’s contents $c_\{t\}$ to generate evolved memory content:

$c_\{new\}=mathrm\{LLM\}_\{agent\}(c_\{old\},c_\{t\}).$

(3)

The generated $c_\{new\}$ is then re-summarized with the updated memory contents to replace the original $m_\{old\}$ . If $mathrm\{score\}leqtau_\{merge\}$ , $m_\{t\}$ is treated as a new independent memory, the memory content will be directly appended to $mathcal\{M\}_\{t\}$ . This mechanism simulates the human cognitive process of memory consolidation, realizing on-demand information evolution.

### 4 Learning to memorize: End-to-end RL Optimization

While the E2Mem framework (Section 3) defines the mechanisms for semantic boundary-aware memory segmentation and evolution, the optimal strategy for organizing memory remains challenging, i.e., determining what to retain and how to summarize. We formulate the entire optimizing process of memory construction and utilization as a multi-turn RL. To address the challenge of reward sparsity inherent in long-horizon reasoning, we propose a Bi-level Reward Design. Furthermore, we employ the multi-turn Group Relative Policy Optimization (GRPO) Shao et al. (2024) to optimize the agent in an end-to-end manner.

Figure 3: Illustration of the bi-level reward design for end-to-end multi-turn RL optimization of E2Mem.

### 4.1 Problem Formulation

At turn $t$ , the agent receives the current semantic boundary-aware memory segment $S_\{t\}$ as inputs and execute an action $a_\{t\}=(p_\{t\},m_\{t\})$ , where $p_\{t\}$ represents the reasoning trajectory and $m_\{t\}$ represents the generated memory content. Unlike prior works that limit the action space to discrete choices (e.g., add/delete) Wang et al. (2025); Yan et al. (2025), E2Mem optimizes the complete reasoning chain.

### 4.2 Bi-level Reward Design

Relying solely on a final outcome reward yields a sparse reward signal, which is insufficient for guiding the agent through complex memory construction. We introduce a dense reward structure combining sample-level and turn-level reward signals, thereby enabling more expressive memory synthesis and finer-grained control over the information flow within the memory bank.

### Sample-level Outcome Reward ( $r^\{out\}$ ):

As shown in Fig. 3, the sample-level outcome reward is determined by evaluating the final memory through question-answering performance. We evaluate the agent’s final answer $hat\{y\}$ against the ground truth $y^\{*\}$ through the exact-match (EM) signals:

$r^\{mathrm\{out\}\}=mathrm\{EM\}(hat\{y\},y^\{*\}).$

(4)

It is worth noting that while our final evaluation employs an LLM-as-a-judge to align with existing methods, we deliberately utilize the stricter EM signal during training. This deterministic signal effectively prevents RL agents from reward hacking.

### Turn-level Process Reward ( $r_\{t\}^\{mathrm\{turn\}\}$ ):

To provide immediate feedback on memory quality, we define a dense reward for each turn $t$ . As shown in Fig. 3, we evaluate the quality and efficiency of each turn’s generated memory and then provide immediate rewards:

$r_\{t\}^\{mathrm\{turn\}\}=alphacdot r_\{t\}^\{mathrm\{quality\}\}+betacdot r_\{t\}^\{mathrm\{eff\}\},$

(5)

where $alpha,betain[0,1]$ balances quality and efficiency of memory construction. To enhance the overall performance and responsiveness of the agent’s retrieval mechanism, we utilize both the quality and efficiency of memory extraction as the primary reward signals.

•

Memory Quality Reward ( $r_\{t\}^\{mathrm\{quality\}\}$ ): This term measures whether the generated memory $m_\{t\}$ sufficiently covers the critical information in the raw context segment $mathcal\{S\}_\{t\}$ (corresponding to $S_\{t\}$ ). We employ an external LLM as a judge to compute a coverage score:

$r_\{t\}^\{mathrm\{quality\}\}=mathrm\{Score\}_\{mathrm\{LLM\}\}(m_\{t\},mathcal\{S\}_\{t\}).$

(6)

Here, the external judging LLM will compare the extracted memory contents and the raw context, then give a overall score in terms of completeness, consistency and conciseness.

•

Token Efficiency Reward ( $r_\{t\}^\{mathrm\{eff\}\}$ ): To penalize redundancy, we define an efficiency metric based on the compression ratio:

$r_\{t\}^\{mathrm\{eff\}\}=1-frac\{sum_\{i=N\}^\{T\}mathrm\{len\}(c^\{i\}_\{t\})\}\{mathrm\{len\}(mathcal\{S\}_\{t\})\},$

(7)

where $r_\{t\}^\{mathrm\{eff\}\}$ approaches one when the memory is concise and becomes non-positive if the memory fails to compress the input, effectively punishing verbose memory contents.

Table 1: Comparison of performance and efficiency among E2Mem and other methods based on Qwen3-4B. Values in () denote the compression ratio relative to the raw context. Bold denotes the best result, underline the second-best. (*The memory tokens is fixed up to 1024 tokens in MemAgent.)

Method
Acc. (%)

Input Tokens (k/sample)

Output Tokens (k/sample)

Mem. Tokens (k/sample)

Agent Calls
(#/sample)

FullText
60.6

-

-

116.7

-

Naive RAG
60.4

-

-

116.7

-

LightMem
71.6

121.7

24.7

18.5 (-84.2%)

177.8

A-Mem
74.1

1070.2

145.3

108.6 (-8.5%)

989.3

MemAgent-7B
31.2

134.2

19.2

1.02*

23.1

Mem- $alpha$ -4B
41.2

125.1

81.6

40.2 (-65.6%)

247.0

E2Mem w/o RL
77.7

133.5

57.4

44.7 (-61.7%)

49.2

E2Mem-4B w/ RL
78.2

131.4

56.3

42.1 (-63.9%)

54.7

### 4.3 End-to-End Optimization via Multi-turn GRPO

The overall reward for a trajectory $tau$ is defined as the sum of outcome reward and the average turn-level rewards:

$R(tau)=r^\{mathrm\{out\}\}+frac\{1\}\{T\}sum_\{t=1\}^\{T\}r_\{t\}^\{mathrm\{turn\}\}.$

(8)

Our objective is to maximize the expected rewards $J(theta)=mathbb\{E\}_\{tausimpi_\{theta\}\}[R(tau)]$ . We adopt multi-turn GRPO to optimize this objective efficiently. For each sample, we sample a group of $G$ trajectories $\{tau_\{1\},dots,tau_\{G\}\}$ from the current policy $pi_\{theta_\{mathrm\{old\}\}\}$ . The baseline for the advantage function is estimated using the group mean, reducing variance.

The advantage $A_\{i,t\}$ for the $t$ -th step of the $i$ -th sampled trajectory is computed as:

$A_\{i,t\}=frac\{R(tau_\{i\})-mu_\{mathrm\{group\}\}\}\{sigma_\{mathrm\{group\}\}+epsilon\},$

(9)

where $mu_\{mathrm\{group\}\}$ and $sigma_\{mathrm\{group\}\}$ are the mean and standard deviation of the returns $\{R(tau_\{1\}),dots,R(tau_\{G\})\}$ .

The policy update objective is formulated as:

$displaystylemathcal\{L\}_\{mathrm\{GRPO\}\}(theta)=$
$displaystylemathbb\{E\}_\{Ssim P(S),\{tau_\{i\}\}simpi_\{theta_\{mathrm\{old\}\}\}\}biggl[frac\{1\}\{G\}sum_\{i=1\}^\{G\}sum_\{t=1\}^\{T_\{i\}\}$

(10)

$displaystyleminbigl(rho_\{i,t\}A_\{i,t\},$

$displaystylemathrm\{clip\}(rho_\{i,t\},1-epsilon,1+epsilon)A_\{i,t\}bigr)biggr]$

$displaystyle-betamathbb\{D\}_\{mathrm\{KL\}\}(pi_\{theta\}|pi_\{mathrm\{ref\}\}),$

where $rho_\{i,t\}=frac\{pi_\{theta\}(a_\{i,t\}|s_\{i,t\})\}\{pi_\{theta_\{mathrm\{old\}\}\}(a_\{i,t\}|s_\{i,t\})\}$ is the probability ratio, and $mathbb\{D\}_\{mathrm\{KL\}\}$ is the KL-divergence regularization term to ensure stable policy updates.

Through this end-to-end optimization, the E2Mem agent learns to balance the trade-off between information retention (Quality) and storage cost (Efficiency) within continuous semantic space.

### 5 Experiments

### 5.1 Experimental Setup

We evaluate E2Mem on the LongMemEval Wu et al. (2024) benchmark for long-horizon consistency. The RL-optimized E2Mem utilizes the open-source Qwen3-4B models trained via GRPO, while a training-free variant leverages closed-source LLMs (GPT-4o-mini, Gemini-2.0-Flash). We compare our approach against heuristic-based (LightMem and A-Mem) and RL-based (Mem- $alpha$ and MemAgent) baselines. The evaluations focus on both effectiveness (Accuracy) and efficiency (Total I/O Tokens, Memory Tokens, and Agent Calls). Exhaustive experimental details, including dataset statistics, training hyperparameters, and baseline settings, are deferred to Appendix B.

### 5.2 Main Results

We evaluate the effectiveness of E2Mem across open-weight models, focusing on the trade-off between retrieval accuracy and memory management efficiency (the evaluation across closed-source models is detailed in Appendix C). The comparative results are summarized in Tab. 1.

### Performance-Efficiency Trade-off.

E2Mem demonstrates a superior balance between computational cost and task performance. Compared to baseline A-Mem, which operates at a fine granularity, E2Mem dramatically reduces the overhead—cutting Total I/O Tokens and Agent Calls by $10 \times$ to $20 \times$ , while simultaneously reducing the stored memory tokens by more than half.
Since LightMem preprocesses the input tokens by LLMLingua’s token reduction and MemAgent aggressively reduces the output tokens by scratchy summary, they sacrifice the integrity of memory in exchange for ultimate compression. In contrast, E2Mem maintains semantic integrity through semantic boundary-aware segmentation, thereby achieving a significantly more favorable trade-off. Furthermore, thanks to the on-demand nature of our topic-triggered updating mechanism, E2Mem minimizes the number of Agent Calls, ensuring that the overall runtime cost remains low without incurring significant latency.

(a) Acc vs. # of Agent Calls

(b) Acc vs. Memory Tokens

Figure 4: Comparison of memory construction across different granularities. Note that the Y-axis for Turn-level is truncated due to its extreme scale.

### Effectiveness of RL Optimization.

The impact of Reinforcement Learning is substantial. As evidenced by the results on Qwen3-4B, the RL-optimized E2Mem exhibits a significant performance boost. It not only outperforms all heuristic baselines by a large margin but also surpasses the performance of the closed-source variant (w/o RL). Remarkably, this accuracy gain is achieved alongside a massive reduction in storage cost—lowering memory tokens by over 60% compared to the heuristic initialization. This confirms that the agent successfully learns to filter noise and distill core information through our bi-level reward signals. Notably, as illustrated in Appendix B, the average context length of the training set (LongMemEval-Oracle) is only $1/25$ of that in the evaluation dataset. This implies that the rollout during training involve only a few reasoning turns, whereas the inference process during evaluation extends to 30 $sim$ 50 turns. E2Mem’s ability to sustain high performance despite this disparity highlights the significant scalability and length generalization of the proposed RL training paradigm.

### 5.3 Ablation Studies

### Fixed Memory Granularity vs. Semantic Boundary-aware Segmentation

To investigate the impact of memory granularity on the efficiency and effectiveness of memory construction, we conduct a comparative analysis between traditional fixed-granularity methods and E2Mem’s semantic boundary-aware segmentation. We compare three granularities: (1) Turn-level, which treats each dialogue turn as a memory unit; (2) Chunk-level, which uses fixed-length segments (2048 tokens); and (3) Semantic Boundary-aware (E2Mem), which dynamically determines boundaries based on semantic coherence. The results are illustrated in Fig. 4. As shown in the experimental results, Turn-level approach suffers from extreme computational costs. While the Chunk-level approach significantly reduces the number of agent calls and memory footprint by aggregating content, it still relies on rigid boundaries that may split a single semantic event into different blocks. In contrast, our Semantic Boundary-aware segmentation achieves the highest efficiency and also achieves a substantial boost in performance. This improvement can be attributed to the fact that semantic boundary-aware units align with the natural semantic structure of human discourse. By providing semantically continuous context, E2Mem reduces the “noise” caused by cross-boundary fragmentation, allowing the RL policy to learn more effective summarization strategies within a stable and high-level action space. To further qualitatively analyze the effectiveness of semantic boundary-aware segmentation, we visualized cases from the LongMemEval dataset in Appendix D to compare the different memory constructions among the compared methods.

Table 2: Comparison of different semantic segmentation on E2Mem performance. Memory compression ratio (CR) = Memory Tokens / Raw Context Tokens.

Method
Acc $uparrow$ (%)
CR $downarrow$ (%)

LLM-parsed
78.6 (+0.4)
34.81

Attention-based
77.9 (-0.3)
36.62

Cos-sim (Ours)
78.2
36.07

### Impact of Different Semantic Segmentation Methods.

As discussed in Section 3.1, we employ a simple, lightweight semantic similarity metric to detect semantic boundaries. Because the segments serve primarily to provide a reasonably intact semantic substrate for the RL agent to explore, highly complex and computationally expensive segmentation methods are essentially unnecessary.
To validate this design, we evaluate the performance of E2Mem trained on data partitioned by various semantic segmentation strategies. As shown in Table 2, in addition to our cosine similarity metric, we implement the Attention-based segmentation from LightMem and the LLM-parsed method from SeCom for comparison.
The results indicate that the LLM-parsed method performs fine-grained boundary detection, yields the best training performance. However, this approach requires invoking an external LLM at each turn to determine boundaries, introducing a massive computational overhead, which completely outweighs the marginal performance gains achieved. Consequently, our lightweight cosine similarity metric proves to be the optimal configuration for E2Mem, elegantly balancing robust semantic continuity with operational efficiency.

Table 3: Comparison of memory representation formats.

Method
Acc $uparrow$ (%)
CR $downarrow$ (%)

Mem- $alpha$
71.6
55.21

E2Mem w/ Format
72.8
48.62

E2Mem (Ours)
78.2
36.07

### Fixed Memory Format vs. Reasoning-driven Memory Generation

We evaluate the impact of memory representation formats on agent performance. Most existing memory agents, such as Mem- $alpha$ , constrain the action space to a pre-defined schema (i.e., core, semantic and episode memory). To isolate the benefits of E2Mem’s reasoning-driven generation, we compare: (1) the baseline Mem- $alpha$ ; (2) E2Mem w/ Format (using Mem- $alpha$ ’s Format); and (3) E2Mem. As shown in Tab. 3, E2Mem outperforms other methods on accuracy while simultaneously achieving the highest memory token compression. This demonstrates that rigid, human-designed schemas often act as a "bottleneck" for RL agents, limiting their ability to capture semantic information. By allowing the agent to first explore the reasoning trajectory (the “think-then-memorize” paradigm), E2Mem can adaptively determine which information is critical for long-term retention. Moreover, we also visualized cases from the LongMemEval dataset in Appendix D to further qualitatively analyze the effectiveness of reasoning-driven memory generation.

### Analysis of Reward Function in RL: Impact of Dense Rewards.

To validate the effectiveness of our bi-level reward design, we conduct an ablation study on hyperparameters $alpha$ (quality weight) and $beta$ (efficiency weight). As shown in Tab. 4, relying solely on the sparse outcome reward ( $r^\{mathrm\{out\}\}$ only) yields sub-optimal performance, as agent struggles to learn complex memory strategies without immediate feedback. Introducing turn-level rewards significantly alters the agent’s behavior. Adding the efficiency term ( $beta=0.05$ ) effectively penalizes redundancy, reducing the compression ratio from 41.09% to 32.74%, though with only a marginal gain in accuracy. Conversely, incorporating the quality term ( $alpha=0.1$ ) encourages the agent to retain more information, boosting accuracy to 77.8%.

### Analysis of Reward Function in RL: Balancing Quality and Efficiency.

The default setting of E2Mem ( $alpha=0.1,beta=0.05$ ) achieves the optimal trade-off. By jointly optimizing for both objectives, the agent learns to identify high-value information while discarding noise. This configuration achieves a high accuracy comparable to the quality-heavy setting, while maintaining a compact memory footprint. Heavily weighting quality ( $alpha=0.5$ ) yields diminishing returns, improving accuracy by only 0.2% while significantly increasing storage costs. On the other hand, prioritizing efficiency ( $beta=0.1$ ) leads to aggressive compression but results in a notable performance drop (74.6% Acc), indicating that critical information was discarded. These results confirm that our default parameter selection robustly balances the dual goals of long-term memory: maximizing information retention while minimizing storage overhead.

Table 4: Ablation study on reward function hyperparameters. We analyze the quality and efficiency weight $alpha$ , $beta$ on model performance. Bold denotes the best result, underline the second-best.

Config
$mathbf\{alpha\}$
$mathbf\{beta\}$
Acc $uparrow$ (%)
CR $downarrow$ (%)

$r^\{mathrm\{out\}\}$ only
0
0
72.6
41.09

+ $r_\{t\}^\{mathrm\{eff\}\}$
0
0.05
73.2
32.74

+ $r_\{t\}^\{mathrm\{quality\}\}$
0.1
0
77.8
49.57

E2Mem
0.1
0.05
78.2
36.07

Higher $mathbf\{alpha\}$
0.5
0.05
78.4
45.77

Higher $mathbf\{beta\}$
0.1
0.10
74.6
27.34

### 6 Conclusion

In this work, we introduce E2Mem, a novel framework that redefines agentic memory by shifting from rigid partitioning to a flexible, reasoning-driven paradigm. By integrating Semantic Boundary-aware Memory Segmentation with multi-turn RL optimization, E2Mem empowers agents to autonomously determine optimal retention strategies via a “think-then-memorize” process within continuous semantic spaces. Empirical results on LongMemEval demonstrate a superior performance-efficiency trade-off, surpassing baselines by 4.1% $sim$ 47.0% in accuracy while achieving a 2.7 $times$ context compression. Ultimately, our findings highlight the importance of aligning RL with semantic continuity, suggesting that future agentic memory should evolve from static construction into dynamic, semantically aware cognitive processes.

### Limitations

### Efficient and Accurate Dynamic Segmentation.

In our current E2Mem framework, we deliberately employ a lightweight cosine similarity metric to delineate semantic boundaries, effectively avoiding the massive computational overhead of LLM-based parsing. However, while this heuristic ensures efficiency and provides a reasonably intact substrate for RL optimization, it remains relatively coarse. In highly interleaved or implicit conversations, simple embedding similarity might fail to capture nuanced semantic shifts, leading to suboptimal segment boundaries. Although utilizing powerful LLMs for boundary detection yields better accuracy (as shown in our ablation study), it is inefficient in practice. Thus, developing more efficient yet accurate dynamic segmentation methods—such as training dedicated lightweight boundary-detection encoders or introducing adaptive thresholding mechanisms—will be an important direction for improving E2Mem in the future.

### Evaluation Beyond Dialog Tasks.

Although we have conducted extensive experiments on long-horizon memory benchmarks like LongMemEval, our evaluation is primarily focused on multi-turn conversational tasks. Agentic memory, however, is equally crucial in non-dialogue scenarios, such as autonomous web browsing, continuous coding agents, and embodied control environments. In these tasks, the definition of a “semantic boundary” might not rely solely on textual topics, but rather on environmental state changes, sub-goal transitions, or multimodal visual cues. It remains to be investigated how well the “think-then-memorize” paradigm and our RL-driven memory evolution strategies transfer to these non-dialogue agentic workflows. Therefore, extending our evaluation to broader, multimodal agentic tasks will be a key focus of our future work.

### Evaluation on Larger Scale Models.

Our experiments only adopt memory agent models with 4B size (e.g., Qwen3-4B for RL optimization ). However, due to limitations in computational resources, we have not explored end-to-end multi-turn RL training on larger-scale frontier models, such as Qwen3-32B or Qwen3-72B. Executing GRPO rollouts and policy updates on large models across long-horizon trajectories is extremely time- and resource-consuming. Nonetheless, we believe that our core insights—the necessity of aligning memory reasoning with semantic boundaries and the effectiveness of RL-driven evolution—are model-agnostic and exist across all intelligent agents. We plan to extend our training and evaluation to larger scale models in the future, potentially leveraging parameter-efficient RL tuning techniques.
