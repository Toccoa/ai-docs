# 原文存档｜Selection, Not Compression: Adaptive Context Management for Embodied Agents in Long-Horizon Manipulation

> 来源：arXiv 2612.39037（Tsinghua University / AGIBOT / Zhejiang University / Sun Yat-sen University / Peking University / Shanghai Jiao Tong University / Striding AI）　｜　日期：2026-12-23　｜　作者：Jiaji Rao, Shengbang Liu, Yixian Zhang, Xinyu Shi, Chang Ge, Yuyang Yan, Yufan Chen, Zhilong Wan, Wenbo Li, Wenhao Tang, Yang Zhao, Gongyue Teng, Feng Gao, Ziyu Xiong, Guanghui Ren, Maoqing Yao, Yu Wang, Wenbo Ding, Chao Yu
> 原文链接：https://arxiv.org/abs/2612.39037
> 说明：本文件为 arXiv LaTeXML HTML 清洗（正文、图注、表格文字与公式均保留，截止到参考文献之前，不含参考文献列表；图注以引用块保留，公式转为 LaTeX，表格转为 Markdown 表格文字），供与中文译文对照。

---

## Selection, Not Compression: Adaptive Context Management for Embodied Agents in Long-Horizon Manipulation

###### Abstract

Embodied agents powered by foundation models have become a mainstream paradigm for generalizable robotic manipulation. However, long-horizon manipulation accumulates redundant multimodal context, causing prohibitive token costs, high latency, and degraded task performance. Existing context management methods for LLM agents rely on compression to preserve broad history for open-ended future requests. In contrast, embodied agents execute a fixed physical task requiring only sparse task-critical cues, for which summarization incurs unnecessary latency and information distortion. To this end, we introduce Selective Key Information Management (SKIM), an adaptive framework that constructs compact decision states for frozen embodied agents. Rather than compressing full trajectories, SKIM independently scores visual observations, textual plans, action feedback, and experience memory to select key records via cumulative score coverage thresholds. Beyond a training-free core, a lightweight reinforcement learning policy further adjusts these thresholds at each step across tasks and critical execution stages. Empirically, SKIM reduces input tokens by 53.0% and latency by 24.4% while improving average success rates by 8.3 percentage points on long-horizon simulation tasks, and raises real-world average success from 58.3% to 71.7% with 73.0% fewer input tokens and 55.0% lower latency, demonstrating efficient and scalable long-horizon manipulation.

†
†
aftertitle:
Fig. 1:
Overview of SKIM.
SKIM places selected multimodal history after a stable prefix to form a compact decision state. Record counts are illustrative. The plots show mean input tokens and latency for Arrange Objects (Hard) under the settings in Sec.
IV-A
.

## I Introduction

Embodied agents powered by foundation models have emerged as a promising paradigm for generalizable robotic manipulation[14,25], combining multimodal reasoning with execution feedback[32,41]. These agents coordinate low-level policies through a high-level planner[13,55], issue motion commands directly[7,17], or generate executable control programs[26,5]. However, as manipulation horizons extend, accumulating multi-view observations, textual plans, action feedback, and experience memory leads to rapid context growth[23], increasing token costs[42,43]and inference latency[19]while potentially diluting decision-relevant signals with outdated or redundant history[12,24]. In dynamic scenes, inference delays can cause agents to miss the window for action[54].

A straightforward approach is to adopt context management methods from general LLM agents[45,20,53], yet this can introduce an objective mismatch (Fig.2). General LLM agents serving open-ended user intents may need to preserve broad history for unforeseen future requests[50], favoring compression or summarization[46,51]. When embodied agents execute a fixed physical task under near-Markovian dynamics, completed subtasks are largely reflected in the current scene, leaving sparse historical cues relevant to occluded object states[12], task-stage disambiguation[56,52], cumulative task progress[30], and prior failures[15,31]. Directly applying LLM compression here can incur extra summarization latency[20]and obscure decision-relevant details[49], including fine-grained visual cues[44], motivating selective context retention.

> 图注：Fig. 2:Different objectives for context management.In VQA (top), open-ended queries make text summaries lossy for unforeseen details. In contrast, robotic manipulation (bottom) follows a fixed goal, where retaining a sparse earlier frame recovers occluded object locations missed by summaries.

Our key insight is that, for fixed manipulation tasks under near-Markovian dynamics, intact current observations can be complemented by sparse, modality-selective historical cues to form a compact decision state for a frozen embodied agent. Organizing this context behind a stable prefix also supports KV cache reuse. Realizing this design faces three coupled challenges. First, visual observations, textual plans, action feedback, and experience memory may remain useful over different timescales[48,23], while useful evidence may concentrate in a single step[56]or span multi-step recoveries[31], limiting sliding-window or fixed-count heuristics[43]. Second, naive dynamic pruning can change input prefixes across steps and invalidate subsequent KV cache entries[6], keeping token savings from translating fully into wall-clock speedups. Third, retention demands vary across tasks and execution stages[8,56], so a static rule may be poorly suited to both routine execution and critical recovery.

Building on these insights, we propose Selective Key Information Management (SKIM), an adaptive context selection framework that constructs compact decision states for frozen embodied agents (Figs.and3). Specifically, rather than compressing full trajectories, SKIM independently scores historical records within each modality by task relevance, novelty, state transitions, and critical events, then retains the minimal top-ranked subset reaching a cumulative coverage threshold. To translate token savings into wall-clock speedups, SKIM employs a cache-aware prefix layout that anchors static instructions and tool definitions ahead of dynamic history to sustain prefix KV cache reuse, while compactly serializing retained records with preserved temporal ordering and intact call-result pairings to maintain execution coherence. We further instantiate two complementary variants:SKIM-Zeroprovides a training-free, plug-and-play core with preset thresholds, whereas SKIM-Adapttrains a lightweight stage-aware policy with success-gated efficiency rewards to adjust thresholds per step.

> 图注：Fig. 3:SKIM framework.At each step, (a) Select retains key multimodal history via modality-specific coverage thresholds, (b) Render places retained records behind a stable KV cache prefix for the frozen agent, and (c) thresholds are set by preset values (SKIM-Zero) or a learned policy (SKIM-Adapt).

For evaluation, we assess SKIM across Policy Orchestration, Agent-as-Policy, and Code-as-Policy paradigms on LIBERO-PRO[58], RoboCasa365[34], and three real-world robotic platforms (Dual-Franka, YAM, and AGIBOT G2). Relative to the Full History baseline, SKIM reduces input tokens by 53.0% and latency by 24.4% while raising average success rates by 8.3 percentage points on long-horizon simulation tasks, and boosts real-world average success from 58.3% to 71.7% with 73.0% fewer input tokens and 55.0% lower latency. In controlled simulation comparisons, SKIM further outperforms Sliding Window and Agent Self-Summarization in both task success and wall-clock latency.

Our main contributions are summarized as follows:

- •We propose SKIM, a selective context management framework that constructs compact decision states for frozen embodied agents by retaining task-critical historical records. Its training-free core,SKIM-Zero, combines modality-specific coverage selection with a cache-aware prefix layout to support prefix KV cache reuse and maintain execution coherence.
- •We introduce SKIM-Adapt, a lightweight stage-aware policy trained with success-gated efficiency rewards that dynamically adjusts coverage thresholds per step to accommodate varying retention demands across tasks and execution stages.
- •We conduct extensive evaluations across three embodied agent paradigms, two simulation benchmarks, and three real-world robotic platforms. Controlled baseline comparisons, adaptation studies, and component ablations quantify SKIM’s effects on task success, cumulative input tokens, and wall-clock latency.

## II Related Work

Agent architectures for robotic manipulation.In Policy Orchestration, a high-level planner decomposes instructions into skills or subgoals[41,9,13]and uses affordance estimates[16]or execution feedback[15,55]to select low-level policies. Agent-as-Policy frameworks place multimodal agents directly in the control loop to query observations, issue motion commands, and adapt to execution outcomes[7,17,3]. Code-as-Policy methods generate executable programs that call perception and control functions[26,5,27]and revise actions upon failure[42,31,40]. Across these paradigms, passing the full interaction history to each decision causes inputs to grow with the episode[42,23], increasing inference cost[19]and making relevant evidence harder to identify[12,24,29]. SKIM provides an architecture-agnostic context management layer that constructs compact decision states for frozen embodied agents across all three paradigms.

Context management for agents.Prior work addresses context growth through prompt compression[19], memory management[35,53], and trajectory summarization[20,51]. At the token level, prompt compression removes low-salience text tokens[18,19,36]. At the trajectory level, memory-tiered systems move historical records between external and working memory[35], while summarization and folding methods condense earlier interactions[51]or completed branches[45,47]into compact text. For multimodal histories, MeMento compresses past observations into a fixed set of memory tokens[24], whereas VERA retains original images to preserve fine-grained visual evidence[44]. In robotics, memory mechanisms combine recent video with textual memory[48], retrieve perceptual and semantic features[39], or retain keyframes across subtasks[43,56]. Text summaries require additional generation time[20], can omit decision-relevant details such as an occluded object’s last known position[12,44], and may limit prefix cache reuse when revised[6]. SKIM instead keeps the current observation intact and selects historical records relevant to the next action, arranging the retained context behind a stable prefix.

> TABLE I:Simulation results on LIBERO-PRO and RoboCasa365.We report the change in success rate ($\Delta$ , in percentage points;redfor gains,bluefor drops, and grayfor ties) and the percentage of input tokens and latency saved by SKIM-Zero relative to Full History, computed from unrounded values.

|  |  | Success rate (%) ↑ \uparrow | Input tokens (k) ↓ \downarrow | Latency (s) ↓ \downarrow |
|---|---|---|---|---|---|---|---|---|---|---|
| Suite | Paradigm | Full History | SKIM-Zero | Δ \Delta (pp) | Full History | SKIM-Zero | Saved (%) | Full History | SKIM-Zero | Saved (%) |
| (a) LIBERO-PRO |
| Object | Policy Orch. | 100.00 | 98.33 | − - 1.67 | 395.85 | 228.95 | 42.16 | 164.63 | 139.66 | 15.17 |
| Agent-as-Policy | 100.00 | 100.00 | 0.00 | 390.60 | 234.41 | 39.99 | 115.77 | 99.94 | 13.67 |
| Code-as-Policy | 100.00 | 100.00 | 0.00 | 182.67 | 137.14 | 24.93 | 153.86 | 135.40 | 12.00 |
| Spatial | Policy Orch. | 93.33 | 85.00 | − - 8.33 | 410.11 | 228.14 | 44.37 | 161.45 | 141.44 | 12.39 |
| Agent-as-Policy | 100.00 | 96.67 | − - 3.33 | 838.16 | 391.96 | 53.24 | 232.68 | 180.44 | 22.45 |
| Code-as-Policy | 95.00 | 91.67 | − - 3.33 | 197.76 | 152.94 | 22.66 | 155.50 | 149.58 | 3.81 |
| Goal | Policy Orch. | 80.00 | 80.00 | 0.00 | 280.01 | 171.75 | 38.66 | 131.34 | 113.38 | 13.67 |
| Agent-as-Policy | 93.33 | 95.00 | + + 1.67 | 599.33 | 333.14 | 44.41 | 136.82 | 128.77 | 5.88 |
| Code-as-Policy | 81.67 | 78.33 | − - 3.33 | 214.59 | 153.12 | 28.64 | 177.87 | 156.39 | 12.08 |
| LIBERO-10 | Policy Orch. | 61.67 | 73.33 | + + 11.67 | 819.57 | 370.14 | 54.84 | 299.06 | 218.07 | 27.08 |
| Agent-as-Policy | 80.00 | 80.00 | 0.00 | 1276.13 | 472.46 | 62.98 | 252.34 | 178.16 | 29.40 |
| Code-as-Policy | 51.67 | 65.00 | + + 13.33 | 424.43 | 249.88 | 41.13 | 271.01 | 225.51 | 16.79 |
| (b) RoboCasa365 |
| Atomic | Policy Orch. | 73.89 | 72.22 | − - 1.67 | 128.56 | 108.81 | 15.36 | 103.82 | 95.90 | 7.63 |
| Agent-as-Policy | 20.00 | 22.22 | + + 2.22 | 586.86 | 416.86 | 28.97 | 210.45 | 185.08 | 12.06 |
| Code-as-Policy | 73.33 | 77.78 | + + 4.44 | 120.12 | 100.61 | 16.24 | 125.48 | 104.42 | 16.78 |
| Composite-seen | Policy Orch. | 21.25 | 21.25 | 0.00 | 299.48 | 226.22 | 24.46 | 226.17 | 189.11 | 16.39 |
| Agent-as-Policy | 6.25 | 6.25 | 0.00 | 1058.19 | 721.64 | 31.80 | 371.42 | 353.58 | 4.80 |
| Code-as-Policy | 37.50 | 35.00 | − - 2.50 | 294.15 | 116.22 | 60.49 | 310.68 | 155.60 | 49.91 |

> 图注：Fig. 4:Qualitative visualization of SKIM context selection.Across long-horizon (a) simulation and (b) real-world manipulation, SKIM drops redundant multimodal history while retaining task-critical visual observations, textual plans, and action feedback to form compact decision states for the frozen agent’s next action.

## III Method

As shown in Fig.3, we formulate selective context control in Sec.III-A, introduce the training-free SKIM-Zero in Sec.III-B, and present the adaptive threshold policy SKIM-Adapt in Sec.III-C.

### III-A Problem Formulation

We consider a frozen embodied agent $\pi_{\mathrm{agent}}$ executing a fixed long-horizon manipulation task under near-Markovian dynamics, aiming to reduce cumulative input tokens $N$ and wall-clock latency $D$ while preserving or improving task success. At step $t$ , the agent directly receives the intact current observation $o_{t}$ , while SKIM maintains an external history $H_{t}=\bigcup_{m\in\{I,T,A,M\}}H_{t}^{m}$ across four channels: visual observations $H_{t}^{I}$ , textual plans $H_{t}^{T}$ , action feedback $H_{t}^{A}$ , and experience memory $H_{t}^{M}$ . Let $\mathcal{S}$ denote the stable prefix comprising static instructions, tool definitions, and the task goal $g$ . Building on context-managed agent formulations[53,45,20], rather than compressing trajectories into lossy summaries, SKIM factors context construction into non-destructive selection $\widetilde{H}_{t}=\operatorname{Select}(H_{t};\boldsymbol{\rho}_{t})$ governed by modality coverage thresholds $\boldsymbol{\rho}_{t}=(\rho_{t}^{I},\rho_{t}^{T},\rho_{t}^{A},\rho_{t}^{M})\in[0,1]^{4}$ , where $\rho_{t}^{m}=1$ retains channel $m$ in full, and cache-aware prefix layout $C_{t}^{\mathrm{SKIM}}=\operatorname{Render}(\mathcal{S},\widetilde{H}_{t},o_{t})$ . Conditioned on $C_{t}^{\mathrm{SKIM}}$ , the frozen agent samples $a_{t}\sim\pi_{\mathrm{agent}}(\cdot\mid C_{t}^{\mathrm{SKIM}})$ ; after execution,$o_{t}$ and feedback $f_{t}$ are appended to $H_{t}$ to form $H_{t+1}$ , while $o_{t+1}$ serves as the next current observation. Because SKIM acts solely on the input context without modifying $\pi_{\mathrm{agent}}$ , this formulation applies uniformly across Policy Orchestration, Agent-as-Policy, and Code-as-Policy agents.

### III-B SKIM-Zero

Record scoring.Because visual observations, textual plans, action feedback, and experience memory differ in redundancy and temporal decay, SKIM scores records independently within each channel $H_{t}^{m}$ . At step $t$ , each chronologically stored record $H_{t}^{m}[i]$ , indexed by $i\in\{1,\dots,|H_{t}^{m}|\}$ , is evaluated by normalized signals in $[0,1]$ capturing task relevance $R_{i}^{m}$ , novelty $V_{i}^{m}$ , state transitions $\Delta_{i}$ , and critical events $E_{i}^{m}$ :

|  | w i I \displaystyle w_{i}^{I} | = ( R i I + V i I ) / 2 , \displaystyle=(R_{i}^{I}+V_{i}^{I})/2, | w i A \displaystyle w_{i}^{A} | = ( Δ i + E i A ) / 2 , \displaystyle=(\Delta_{i}+E_{i}^{A})/2, |  | (1) |
|---|---|---|---|---|---|---|
|  | w i T \displaystyle w_{i}^{T} | = ( R i T + E i T + R i T ​ V i T ) / 3 , \displaystyle=(R_{i}^{T}+E_{i}^{T}+R_{i}^{T}V_{i}^{T})/3, | w i M \displaystyle w_{i}^{M} | = R i M . \displaystyle=R_{i}^{M}. |  |

Specifically, task relevance computes text-embedding similarity:$R_{i}^{I}$ and $R_{i}^{T}$ compare an image’s associated command or a textual plan against goal $g$ , while $R_{i}^{M}$ compares each memory entry against the latest plan. To suppress redundant history[2], visual novelty $V_{i}^{I}$ measures dissimilarity to preceding same-camera frames, while textual novelty is $V_{i}^{T}=1-\max_{1\leq j<i}\operatorname{sim}(H_{t}^{T}[i],H_{t}^{T}[j])$ under normalized similarity $\operatorname{sim}\in[0,1]$ ; gating $V_{i}^{T}$ by $R_{i}^{T}$ prevents irrelevant plans from scoring high merely for being novel. Finally,$E_{i}^{T}$ marks plans linked to consequential outcomes in $H_{t}^{A}$ ,$\Delta_{i}$ measures command and state changes relative to $H_{t}^{A}[i{-}1]$ , and $E_{i}^{A}$ flags failures or outcome transitions.

Coverage selection.Task-critical evidence may concentrate in a single step or span multi-step recoveries, making fixed-count or sliding-window truncation suboptimal. SKIM therefore retains the smallest top-ranked subset reaching cumulative coverage $\rho_{t}^{m}$ in each channel of size $n=|H_{t}^{m}|$ . Letting $\sigma_{t}^{m}(j)$ index the $j$ -th highest-scoring record, for $0<\rho_{t}^{m}<1$ with $\sum_{i=1}^{n}w_{i}^{m}>0$ , the cutoff $k_{t}^{m}$ is

|  | k t m = min ⁡ { 1 ≤ k ≤ n \| ∑ j = 1 k w σ t m ​ ( j ) m ≥ ρ t m ​ ∑ i = 1 n w i m } , k_{t}^{m}=\min\Bigl\{1\leq k\leq n\;\Big\|\;\sum_{j=1}^{k}w_{\sigma_{t}^{m}(j)}^{m}\geq\rho_{t}^{m}\sum_{i=1}^{n}w_{i}^{m}\Bigr\}, |  | (2) |
|---|---|---|---|---|---|

yielding the sparse retained history $\widetilde{H}_{t}=\operatorname{Select}(H_{t};\boldsymbol{\rho}_{t})$ without deleting entries from $H_{t}$ . Ties are broken in favor of more recent records; we set $k_{t}^{m}=0$ when $H_{t}^{m}$ is empty or $\rho_{t}^{m}=0$ , and $k_{t}^{m}=n$ when $\rho_{t}^{m}=1$ . Scoring and boundary-case details are provided in AppendixA.1.

Prefix layout.Dynamic pruning can shift input prefixes across steps and invalidate KV caches[57,6], preventing token savings from yielding wall-clock speedups. To preserve prefix reuse,$\operatorname{Render}(\mathcal{S},\widetilde{H}_{t},o_{t})$ orders the context as $C_{t}^{\mathrm{SKIM}}=\mathcal{S}\oplus\widetilde{H}_{t}\oplus o_{t}$ , where $\oplus$ denotes ordered concatenation: retained experience memory is anchored immediately after $\mathcal{S}$ ahead of evolving interaction history, while $o_{t}$ and immediate failure feedback are appended at the tail. Alongside prefix anchoring,$\operatorname{Render}$ removes redundant metadata and formatting overhead while preserving chronological order and call-result pairings for execution coherence. With preset thresholds $\boldsymbol{\rho}_{t}$ , these stages form our training-free core SKIM-Zero. Additional serialization details are provided in AppendixA.2.

### III-C SKIM-Adapt

Adaptive policy.The key visual cue may shift from a part’s location on approach to its motion during manipulation[4]. While preset thresholds in SKIM-Zero keep target coverage static across routine steps and critical recoveries, SKIM-Adapt learns a lightweight policy to adjust $\boldsymbol{\rho}_{t}$ per step. Before each planning step, SKIM-Adapt encodes the current history $H_{t}$ , previous thresholds $\boldsymbol{\rho}_{t-1}$ , and recent selection statistics into a normalized state vector $\widetilde{z}_{t}$ . A lightweight MLP policy $\operatorname{Actor}_{\theta}$ maps $\widetilde{z}_{t}$ to the step-$t$ dynamic-channel thresholds $(\rho_{t}^{I},\rho_{t}^{T},\rho_{t}^{A})=\operatorname{Actor}_{\theta}(\widetilde{z}_{t})$ . We set the memory threshold $\rho_{t}^{M}$ separately. The four thresholds drive $\operatorname{Select}$ and $\operatorname{Render}$ to construct $C_{t}^{\mathrm{SKIM}}$ .

Reward and optimization.Because each threshold decision couples immediate token cost with downstream completion, SKIM-Adapt evaluates a trajectory $\tau$ using an episode-level reward $R(\tau)$ upon termination, with zero intermediate rewards. Given fixed task-specific reference costs $N_{\mathrm{ref}}$ and $D_{\mathrm{ref}}$ and the clipping operator $c(x)=\operatorname{clip}(x,-1,1)$ , we define

|  | R ⁡ ( τ ) = { 1 + 0.4 ​ c ​ ( 1 − N / N ref ) + 0.4 ​ c ​ ( 1 − D / D ref ) , if successful , 0 , otherwise . R(\tau)=\begin{cases}\begin{aligned} 1&+0.4\,c(1-N/N_{\mathrm{ref}})\\ &+0.4\,c(1-D/D_{\mathrm{ref}}),\end{aligned}&\text{if successful},\\ 0,&\text{otherwise}.\end{cases} |  | (3) |
|---|---|---|---|

Gating efficiency bonuses on task success prevents collapse to aggressive pruning that sacrifices completion, while rewarding lower token and latency costs on successful episodes. We first pretrain a critic from historical trajectories and then optimize $\theta$ with Soft Actor-Critic (SAC)[10]on a target task configuration while keeping $\pi_{\mathrm{agent}}$ frozen;$\theta$ is held fixed during evaluation. State and SAC training details are provided in AppendixB.

## IV Experiments

### IV-A Experimental Setup

> 图注：Fig. 5:Context-management strategies on LIBERO-PRO.(a) Success rate. (b) Input tokens and wall-clock latency.

We evaluate SKIM in simulation on four LIBERO-PRO[58,28]suites (Object, Spatial, Goal, and LIBERO-10, covering Task and Swap variants) and two RoboCasa365[34,33]suites (Atomic and Composite-seen), and conduct paired real-world evaluations on Dual-Franka, YAM, and AGIBOT G2. Fig.4illustrates the context SKIM retains in simulation and on real robots. Across all three frozen embodied agent paradigms, every method uses the same HTTP-based Responses API interface as OpenAI Codex[1], ensuring consistent communication settings.

For SKIM-Zero, we set $\rho^{I}=\rho^{T}=\rho^{A}=0.10$ in simulation and $0.01$ on real robots (with $\rho^{M}=1.00$ fixed), comparing primarily against Full History as well as Sliding Window[44]and Agent Self-Summarization[51,35]. For SKIM-Adapt, we train on a single LIBERO-10 task and compare against preset SKIM-Zero at $\rho_{\mathrm{low}}=0.01$ and $\rho_{\mathrm{high}}=0.20$ across $(I,T,A)$ with $\rho^{M}=1.00$ fixed. We report success rate over all valid episodes, and average input tokens $N$ and latency $D$ over matched successful episodes. Evaluation protocols are detailed in AppendixC.1.

### IV-B Simulation Experiments

As shown in TableI, SKIM-Zero reduces input tokens and wall-clock latency across all three agent paradigms. Specifically, on long-horizon LIBERO-10, SKIM-Zero achieves an average input-token reduction of 53.0% and a latency reduction of 24.4% while improving the average success rate by 8.3 percentage points. On RoboCasa365, the average input-token reduction increases from 20.2% on Atomic to 38.9% on Composite-seen.

These results reveal a clear horizon-dependent regime shift governed by what SKIM-Zero retains versus prunes. In shorter-horizon suites such as LIBERO-PRO Object and RoboCasa365 Atomic, trajectories contain limited redundant history, so Full History exhibits minimal signal dilution and SKIM-Zero primarily yields efficiency gains. As horizons extend on LIBERO-10 and RoboCasa365 Composite-seen, however, repetitive same-camera observations and routine action feedback accumulate rapidly. By scoring each channel independently via Eq. (1), SKIM-Zero discards these redundant records while retaining sparse task-critical cues, such as visual observations right after an object placement or container state change, action feedback recording a failed grasp or subtask completion, and textual plans marking transitions between subtasks. Complementing the intact current observation $o_{t}$ with these retained records forms a compact decision state that mitigates long-horizon signal dilution, accounting for both the steeper input-token reduction on Composite-seen, from 20.2% on Atomic to 38.9%, and the 8.3 percentage-point success-rate gain on LIBERO-10, including gains of 11.67 and 13.33 percentage points under Policy Orchestration and Code-as-Policy.

Across 16 controlled LIBERO-PRO configurations under Policy Orchestration (Fig.5), SKIM-Zero further achieves an 87.5% success rate, surpassing Sliding Window, Agent Self-Summarization, and Full History by 6.3 to 25.0 percentage points while reducing input tokens by up to 40.8% and latency by over 45% relative to both context baselines. By selectively retaining relevant records behind a stable prefix, SKIM-Zero avoids the cue loss and prefix shifts of sliding windows as well as the generation overhead and spatial distortion of self-summarization. Simulation configurations and sample sizes are detailed in AppendixC.2.

### IV-C Real-World Experiments

> 图注：Fig. 6:Real-world results.We compare SKIM-Zero against Full History in six real-world task settings across three robot platforms: Clear Workspace and Arrange Objects are performed on Dual-Franka, Organize Tabletop on AGIBOT G2, and Sort Bottles on YAM.

As presented in Fig.6, SKIM-Zero matches or surpasses Full History on all six tasks across Dual-Franka, YAM, and AGIBOT G2, improving the average success rate from 58.3% to 71.7%, with mean per-task reductions of 73.0% in input tokens and 55.0% in wall-clock latency. On the longest-horizon task, Arrange Objects (Hard) with 12 objects on Dual-Franka, SKIM-Zero reduces mean input tokens from 18.54 million to 4.33 million (76.6%) and mean wall-clock latency from 3,101.33 s to 1,370.43 s (55.8%) relative to Full History. In a separate analysis of three requests on this task, payloads exceeded 128 MB before selection and shrank by approximately 97.7% after selection.

Compared with simulation, real-world manipulation amplifies both context redundancy and the impact of selective context retention. In multi-object tasks such as Arrange Objects and Organize Tabletop, continuous multi-view streams rapidly inflate context with near-static observations of already-completed subtasks, compounding signal dilution, latency, and payload overhead. Under near-Markovian physical dynamics, completed placements are largely reflected in $o_{t}$ ; SKIM-Zero therefore retains only sparse historical cues behind a stable prefix $\mathcal{S}$ , including earlier visual observations exposing occluded object states, failure-related action feedback, and key textual plans for task-stage disambiguation. Eliminating dense visual redundancy simultaneously accounts for the 97.7% payload reduction and 55.0% latency reduction while keeping the frozen agent focused on decision-relevant signals, driving the real-world success-rate improvement from 58.3% to 71.7%. Additional real-world platform and task details are provided in AppendixC.3.

### IV-D Learning Adaptive Retention

We train SKIM-Adapt on LIBERO-10 Task 2 and evaluate the frozen policy on the training task and nine unseen tasks. As shown in Fig.7, the three learned dynamic-channel thresholds $(\rho_{t}^{I},\rho_{t}^{T},\rho_{t}^{A})$ diverge from a common initial value of $0.20$ (with $\rho_{t}^{M}=1.00$ fixed). After 80 actor updates, the mean threshold falls to $0.159$ for visual observations but rises to $0.296$ for textual plans and $0.253$ for action feedback; we use Actor 80 for both ID and OOD evaluations.

> 图注：Fig. 7:SKIM-Adapt training on LIBERO-10 Task 2.Curves show the mean coverage threshold for each modality over 120 actor updates.

> TABLE II:Adaptive retention on LIBERO-10.We report success rate, input tokens and latency on (a) the training task (Task 2) and (b) nine unseen tasks. Best results are in bold.

|  | (a) In-distribution | (b) Out-of-distribution |
|---|---|---|---|---|---|---|
| Method | Success y (%) ↑ \uparrow | Tokens y (k) ↓ \downarrow | Latency (s) ↓ \downarrow | Success y (%) ↑ \uparrow | Tokens y (k) ↓ \downarrow | Latency (s) ↓ \downarrow |
| SKIM-Zero ( ρ low \rho_{\mathrm{low}} ) | 66.67 | 306.37 | 216.23 | 55.56 | 251.90 | 261.24 |
| SKIM-Zero ( ρ high \rho_{\mathrm{high}} ) | 100.00 | 331.57 | 234.13 | 66.67 | 287.96 | 250.25 |
| SKIM-Adapt | 100.00 | 277.54 | 174.34 | 62.96 | 255.54 | 241.91 |

As shown in TableII(a), SKIM-Adapt outperforms both preset thresholds in-distribution, matching the 100.0% success rate of $\rho_{\mathrm{high}}$ while reducing input tokens by 16.3% and latency by 25.5%, and surpassing $\rho_{\mathrm{low}}$ by 33.3 percentage points. Across the nine unseen out-of-distribution tasks (TableII(b)), it achieves the lowest latency at 241.9 s while improving the success rate by 7.4 percentage points over $\rho_{\mathrm{low}}$ and reducing input tokens by 11.3% relative to $\rho_{\mathrm{high}}$ . These results show that a lightweight adaptive policy generalizes beyond its training task. Additional details are provided in AppendixC.4.

### IV-E Ablation Study

Across 15 LIBERO-PRO configurations (Fig.8), visual selection provides the largest efficiency gain among the modality-specific selectors: compared with w/o image, SKIM-Zero reduces input tokens by 60.8% and wall-clock latency by 36.6%, whereas disabling text or action selection incurs less overhead. Meanwhile, the w/o cache variant issues more model requests, increasing cumulative tokens and latency; SKIM-Zero reduces wall-clock latency by 40.5% relative to it. Together, these ablations show the complementary benefits of modality-specific selection and cache-aware prefix layout. Additional ablation and KV cache details are provided in AppendicesC.5andC.6.

> 图注：Fig. 8:SKIM-Zero ablations on LIBERO-PRO.(a) Success rate. (b) Input tokens and wall-clock latency. Disabling a modality selector retains its full history. w/o cache changes the prefix layout while keeping provider caching enabled.

## V Conclusion

We presented SKIM, a selective context management framework for frozen embodied agents in long-horizon manipulation. By pairing modality-specific coverage selection with a cache-aware prefix layout and adaptive threshold control, SKIM forms compact decision states that sustain KV cache reuse without compression. Simulation and real-world evaluations confirm consistent token and latency reductions alongside higher manipulation success. As for limitations, our current evaluation assumes fixed task goals on tabletop platforms. Our future work is to verify whether selective retention holds under mid-execution goal shifts and broader embodiments.

Selection, Not Compression: Adaptive Context Management for Embodied Agents in Long-Horizon Manipulation

Supplementary Material

We provide additional implementation details of SKIM-Zero, the policy architecture and training procedure of SKIM-Adapt, and detailed experimental settings. The supplementary material is organized as follows.

•Appendix A.Implementation Details of SKIM-Zero

–A.1 Record Scoring and Coverage Selection

–A.2 Compact Serialization

•Appendix B.SKIM-Adapt Policy and Training

–B.1 State Representation

–B.2 SAC-Based Policy Optimization

–B.3 Training Procedure

•Appendix C.Additional Evaluation Settings

–C.1 Evaluation and Statistical Protocol

–C.2 Simulation Settings

–C.3 Real-World Experimental Settings

–C.4 Adaptive Retention Settings

–C.5 Component Ablation Settings

–C.6 Prefix KV Cache Reuse

## Appendix AImplementation Details of SKIM-Zero

### A.1 Record Scoring and Coverage Selection

Task relevance.We compute $R_{i}^{I}$ ,$R_{i}^{T}$ , and $R_{i}^{M}$ using the reference texts defined in Sec.III-B. We mean-pool the output of paraphrase-multilingual-MiniLM-L12-v2[37]to obtain 384-dimensional embeddings, normalize them, and clip their cosine similarity to $[0,1]$ . An empty record or reference scores zero. We use the same encoder and similarity measure for textual novelty and instruction-text differences. For image and text relevance, we append stage information only when explicitly provided. For $R_{i}^{M}$ , we use the latest available Stage: …; Next: …description, falling back to the latest plan and then to the task goal $g$ .

Novelty.For $V_{i}^{I}$ , we use preceding frames from the same camera as references. Each image is converted to grayscale and resized to $9\times 8$ ; horizontal comparisons between neighboring pixels produce a 64-bit difference hash[22]. We compute its Hamming distance to each reference hash, divide by 64, and take the minimum. Textual novelty $V_{i}^{T}$ is one minus the maximum similarity of the current plan to preceding textual plans. Both novelty scores are computed before selection. If no preceding reference exists, the corresponding novelty is zero.

Critical events.$E_{i}^{T}$ indicates an explicit reference to tool feedback reporting success, failure, or errors.$E_{i}^{A}$ captures execution failures, terminal events, and changes in execution outcomes or gripper/holding state. Each indicator is one when a corresponding event is present and zero otherwise.

State transitions.We compare each action/state record with its predecessor. If both commands are present and their types differ, the command change is one. Otherwise, we average differences over comparable fields. Boolean and categorical differences are zero for a match and one otherwise. For instructions we use one minus embedding similarity. For numeric fields we divide the absolute difference by the specified range width and clip the result to one. State change averages the available mean field and orientation differences. We compare Boolean and numeric state fields, excluding descriptive strings. For valid end-effector quaternions, we divide the rotation angle by $\pi$ and treat opposite signs as equivalent. We omit missing comparisons and numeric fields without specified ranges. We average the available command and state changes to obtain $\Delta_{i}$ , setting $\Delta_{i}=0$ if neither is available, including at the first step.

Selection boundary cases.For each modality $m$ , the coverage threshold satisfies $\rho_{t}^{m}\in[0,1]$ . If $H_{t}^{m}$ is empty or $\rho_{t}^{m}=0$ , no records are retained. Setting $\rho_{t}^{m}=1$ retains all records, including those with zero scores. Ties are broken in favor of more recent records. When $0<\rho_{t}^{m}<1$ and the total score is zero, we retain the entire channel for visual observations, textual plans, or action feedback. Under the same conditions, we retain no experience memory blocks unless the task is unobserved or execution-error recovery is active.

### A.2 Compact Serialization

The compact rendering described in Sec.III-Bis implemented through field-level filtering and deduplication of the selected records in $\widetilde{H}_{t}$ . First, action/state records are reduced to execution outcomes, error information, task-progress and termination flags, and relevant state fields, including end-effector poses and gripper states. Next, information already represented by the associated tool call is removed from the result: a repeated command is omitted when its action name and arguments match the call, and repeated instruction text or execution parameters are omitted when their values match the command input. Execution-time metadata, diagnostic threshold fields, redundant output wrappers, and empty or image-omission placeholders are then removed. Finally, the remaining structured content is serialized as compact JSON without unnecessary whitespace.

To preserve execution dependencies (Sec.III-B), we keep each tool call linked to its result by the original call identifier and preserve their order. If we retain an image without its action/state record, we keep its environment-step and camera identifiers. When the cleanup conditions hold, we remove completed calls and their results together if no result content remains.

## Appendix BSKIM-Adapt Policy and Training

### B.1 State Representation

The SKIM-Adapt policy $\mathrm{Actor}_{\theta}$ in Sec.III-Ctakes the normalized state vector $\widetilde{z}_{t}$ as input, whose unnormalized components $z_{t}$ are listed in TableIII. Current-history features are available before selecting $\boldsymbol{\rho}_{t}$ , whereas selection feedback and score summaries come from the preceding completed selection. We extract task-phase and recovery indicators by applying predefined text-matching rules to the Stageand Nextfields in prior agent plans and to feedback from completed tool calls, with recovery signals taking precedence over ordinary phase indicators; all features of $z_{t}$ use only records available before the current request.

> TABLE III:State features for SKIM-Adapt.The table lists the main components of the unnormalized state vector $z_{t}$ .

| Feature Group | Description |
|---|---|
| History size | Record counts, newly added records, and selectable records in each modality |
| Selection feedback | Previous thresholds 𝝆 t − 1 \boldsymbol{\rho}_{t-1} , retained fractions, and achieved score coverage |
| Score summaries | Means of available relevance, novelty, event, and score values from the preceding selection |
| Execution and stage cues | Task-phase indicators, recovery intent/status, and available motion or progress cues |
| Availability | Indicators and missing-value fractions distinguishing unavailable evidence from observed zero values |

These features are then normalized to form the state vector $\widetilde{z}_{t}$ . Count features first undergo a $\log(1+x)$ transformation, and missing summaries are filled with zero alongside availability information. Each coordinate is subsequently centered by its training-set mean and divided by its training-set standard deviation, lower-bounded by one. The normalization statistics remain fixed during subsequent learning and evaluation.

### B.2 SAC-Based Policy Optimization

Given $\widetilde{z}_{t}$ , we use Soft Actor-Critic (SAC)[10,11]to train the SKIM-Adapt policy $\mathrm{Actor}_{\theta}$ introduced in Sec.III-C. During training, its learned thresholds follow a stochastic policy $\pi_{\theta}(\boldsymbol{\rho}_{t}\mid\widetilde{z}_{t})$ . The actor predicts a Gaussian mean with learnable diagonal standard deviations; samples are transformed by a sigmoid and scaled to the allowed threshold interval. Here $\boldsymbol{\rho}_{t}=(\rho_{t}^{I},\rho_{t}^{T},\rho_{t}^{A})$ denotes the three learned dynamic-channel thresholds. We set the memory threshold $\rho_{t}^{M}$ separately (TableXII). Policy log densities include the corresponding transformation correction.

To evaluate these threshold choices, SAC maintains two critics,$Q_{\psi_{1}}$ and $Q_{\psi_{2}}$ , which receive the normalized state vector $\widetilde{z}_{t}$ and the coverage threshold vector $\boldsymbol{\rho}_{t}$ . Completed trajectories supply transitions to a replay buffer $\mathcal{D}$ . Using the terminal reward assignment in Eq. (3) and an undiscounted return, the critic target is

|  | y t = r t + ( 1 − d t ) [ \displaystyle y_{t}=r_{t}+(1-d_{t})\Big[ | min j ∈ { 1 , 2 } ⁡ Q ψ ¯ j ​ ( z ~ t + 1 , 𝝆 ′ ) \displaystyle\min_{j\in\{1,2\}}Q_{\bar{\psi}_{j}}(\widetilde{z}_{t+1},\boldsymbol{\rho}^{\prime}) |  | (4) |
|---|---|---|---|---|
|  |  | − α log π θ ( 𝝆 ′ ∣ z ~ t + 1 ) ] . \displaystyle-\alpha\log\pi_{\theta}(\boldsymbol{\rho}^{\prime}\mid\widetilde{z}_{t+1})\Big]. |  |

Here,$r_{t}$ is the immediate reward,$d_{t}$ indicates termination,$\boldsymbol{\rho}^{\prime}\sim\pi_{\theta}(\cdot\mid\widetilde{z}_{t+1})$ ,$Q_{\bar{\psi}_{j}}$ are target critics, and $\alpha$ controls entropy regularization. The critics minimize squared prediction error against $y_{t}$ , and their target networks are updated by Polyak averaging. Using the resulting value estimates, the actor minimizes

|  | ℒ actor = 𝔼 z ~ t ∼ 𝒟 𝝆 t ∼ π θ ( ⋅ ∣ z ~ t ) [ \displaystyle\mathcal{L}_{\mathrm{actor}}=\mathbb{E}_{\begin{subarray}{c}\widetilde{z}_{t}\sim\mathcal{D}\\ \boldsymbol{\rho}_{t}\sim\pi_{\theta}(\cdot\mid\widetilde{z}_{t})\end{subarray}}\Big[ | α ​ log ⁡ π θ ​ ( 𝝆 t ∣ z ~ t ) \displaystyle\alpha\log\pi_{\theta}(\boldsymbol{\rho}_{t}\mid\widetilde{z}_{t}) |  | (5) |
|---|---|---|---|---|
|  |  | − min j ∈ { 1 , 2 } Q ψ j ( z ~ t , 𝝆 t ) ] . \displaystyle-\min_{j\in\{1,2\}}Q_{\psi_{j}}(\widetilde{z}_{t},\boldsymbol{\rho}_{t})\Big]. |  |

Features sampled from $\mathcal{D}$ are normalized before use. This objective balances estimated value against policy entropy. During actor updates, critic parameters remain fixed while gradients propagate through their threshold inputs.

### B.3 Training Procedure

The above objectives are applied in stages to implement the policy-learning procedure in Sec.III-C. First, historical execution transitions initialize the two critics using the temporal-difference target $y_{t}$ , while the actor remains fixed. The actor is then optimized using $\mathcal{L}_{\mathrm{actor}}$ ; actor-only updates keep the critics fixed. During joint online learning, completed target-task trajectories are added to replay for further critic and actor updates. For the ID/OOD evaluation in TableII(a–b), we freeze the policy after training. The policy continues to generate coverage thresholds from the normalized state vector $\widetilde{z}_{t}$ at each step, but its parameters are not updated during the reported evaluation runs.

> TABLE IV:Evaluation and statistical protocol.The inclusion and pairing rules apply to the metrics in Sec.IV-A.

| Item | Statistical Protocol |
|---|---|
| Paired execution and inclusion | Full History and SKIM-Zero form a comparison pair under the same task configuration and initial conditions. Simulation runs with the same seed are launched concurrently and executed in parallel; real-world runs are tested sequentially after restoring the same initial scene and robot posture. Canceled, unstarted, and preflight-failed records are not counted as executed episodes; failures after task execution begins are retained |
| Success rate | For each method, SR is the number of successful episodes divided by the number of valid episodes. Success follows the actual environment or task-execution verdict, rather than model-generated summaries. A subsequent program error does not reverse an established success, and missing token usage does not exclude an episode from SR |
| Latency comparison | We compare wall-clock latency D D over matched successful episodes, i.e., pairs in which both Full History and SKIM-Zero succeed. If only one method succeeds, both episodes contribute to SR but are excluded from the latency comparison |
| Input-token comparison | For matched successful episodes, we require complete usage records for every model request in both runs. Input tokens N N are summed over all requests, including cached inputs but excluding outputs. Missing usage in either run excludes the pair from the input-token comparison but not from the latency comparison. If missing records recur frequently, we rerun Full History and SKIM-Zero as a pair |
| Means and sample counts | We identify eligible pairs separately for latency and input tokens. For each metric, we compute the means for Full History and SKIM-Zero over the same set of pairs |
| Token and latency reductions | For each metric X ∈ { N , D } X\in\{N,D\} , the reduction is Red . = ( 1 − X ¯ SKIM ​ - ​ Zero X ¯ Full ​ History ) × 100 % \mathrm{Red.}=\left(1-\frac{\bar{X}_{\mathrm{SKIM\text{-}Zero}}}{\bar{X}_{\mathrm{Full\ History}}}\right)\times 100\% . Here X ¯ \bar{X} denotes the mean over eligible pairs. A positive value indicates a lower mean for SKIM-Zero |

> TABLE V:Simulation configurations for TableI.Counts apply to each of the three paradigms, with 60 pairs per LIBERO-PRO suite.

| Benchmark | Seeds | Pairs / Paradigm |
|---|---|---|
| LIBERO-PRO | 0–2 | 240 |
| RoboCasa365 Atomic | 1–10 | 180 |
| RoboCasa365 Composite-seen | 1–5 | 80 |

## Appendix CAdditional Evaluation Settings

In evaluations that use experience memory, we construct it from prior execution records, fix it before evaluation, and retain the same task memory across the compared methods. Given its low token cost, we use $\rho^{M}=1.00$ in these experiments to retain experience memory in full.

### C.1 Evaluation and Statistical Protocol

As detailed in TableIV, success rates in Sec.IV-Ainclude all valid episodes, whereas input tokens and wall-clock latency are compared only over matched successes so that stopping early on a failed task cannot appear to improve efficiency. For TableII, all three configurations must succeed on the same task and seed for a cost comparison, yielding 6 episodes across configurations in (a) and 39 in (b). For Fig.8, the reference set comprises tasks where both Full History and SKIM-Zero succeed; failures count toward success rates only.

> TABLE VI:LIBERO-PRO success counts and sample sizes.Each method runs 60 episodes per suite (seeds 0–2). Each valid pair contributes one episode per method to the means in TableI.

|  |  | Successes / Valid | Valid Pairs |
|---|---|---|---|---|---|
| Suite | Paradigm | Full History | SKIM- Zero | Input Tokens | Latency |
| Object | Policy Orch. | 60/60 | 59/60 | 57 | 59 |
| Agent-as-Policy | 60/60 | 60/60 | 59 | 60 |
| Code-as-Policy | 60/60 | 60/60 | 60 | 60 |
| Spatial | Policy Orch. | 56/60 | 51/60 | 50 | 50 |
| Agent-as-Policy | 60/60 | 58/60 | 56 | 58 |
| Code-as-Policy | 57/60 | 55/60 | 53 | 54 |
| Goal | Policy Orch. | 48/60 | 48/60 | 43 | 44 |
| Agent-as-Policy | 56/60 | 57/60 | 53 | 55 |
| Code-as-Policy | 49/60 | 47/60 | 40 | 41 |
| LIBERO-10 | Policy Orch. | 37/60 | 44/60 | 29 | 31 |
| Agent-as-Policy | 48/60 | 48/60 | 43 | 44 |
| Code-as-Policy | 31/60 | 39/60 | 26 | 28 |

> TABLE VII:RoboCasa365 success counts and sample sizes.Valid pairs are counted separately for input tokens and latency.

|  |  | Successes / Valid | Valid Pairs |
|---|---|---|---|---|---|
| Suite | Paradigm | Full History | SKIM- Zero | Input Tokens | Latency |
| Atomic | Policy Orch. | 133/180 | 130/180 | 120 | 120 |
| Agent-as-Policy | 36/180 | 40/180 | 19 | 19 |
| Code-as-Policy | 132/180 | 140/180 | 109 | 118 |
| Composite- seen | Policy Orch. | 17/80 | 17/80 | 17 | 17 |
| Agent-as-Policy | 5/80 | 5/80 | 5 | 5 |
| Code-as-Policy | 30/80 | 28/80 | 15 | 15 |

> TABLE VIII:Simulation evaluation limits.Policy Orchestration, Agent-as-Policy, and Code-as-Policy share the limits shown for each benchmark. For Code-as-Policy, a turn is one Python cell.

| Benchmark | Timeout (s) | Max Turns |
|---|---|---|
| LIBERO-PRO | 700 | 60 |
| RoboCasa365 Atomic | 1,800 | 120 |
| RoboCasa365 Composite-seen | 3,600 | 240 |

### C.2 Simulation Settings

For TableI, SKIM-Zero uses a coverage threshold of 0.10 for visual observations, textual plans, and action feedback. We evaluate both Task and Swap variants (IDs 0–9) in all four LIBERO-PRO suites (Object, Spatial, Goal, and LIBERO-10), and all 18 Atomic and 16 Composite-seen tasks in the RoboCasa365 Target50 evaluation set. Across paradigms, we use Harness-VLA[55]for Policy Orchestration, GPT as Policy[7]for Agent-as-Policy, and PyRUA[42]for Code-as-Policy; Harness-VLA uses the RLinf-Pi05-LIBERO-130-fullshot-SFTcheckpoint[38]for LIBERO-PRO and rldx-1-ft-rc365[21]for RoboCasa365.

Each pair consists of one Full History run and one SKIM-Zero run, with planned task–seed coverage before validity and joint-success filtering summarized in TableV. LIBERO-PRO coverage follows the combinations of task IDs, variants, and seeds, while RoboCasa365 spans $18\times 10=180$ Atomic and $16\times 5=80$ Composite-seen pairs per agent. SR denominators count valid episodes, whereas cost sample sizes follow the matched-success eligibility rules; TablesVIandVIIreport the resulting effective sample sizes for TableI. Planner timeouts and turn limits (max_turns) are summarized in TableVIII, where a PyRUA turn counts one Python cell that can execute multiple robot actions.

Context-management baselines.TableIXcompares strategies with the same request interface and tool formatting. We measure full-episode latency in Fig.5following the full-episode timing protocol in Sec.IV-A. Sliding Window and Agent Self-Summarization preserve protected content and reduce older history in complete interaction groups. Both strategies use an estimate of the input size to enforce the 64k budget. To measure actual cost, we sum the input tokens reported by the provider across all requests, including any additional summarization calls. We also include the time spent waiting for these calls in the full-episode latency.

> TABLE IX:Context-management baselines for Fig.5.Evaluated under Policy Orchestration on 16 LIBERO-PRO Task/Swap configurations (zero-indexed Tasks 2 and 3 per suite, seed 0).

| Strategy | Setting |
|---|---|
| Full History | Uses the entire interaction history without selective retention. Request-processing interface and tool formatting are identical across methods |
| Sliding Window | Uses a 64k-token estimated budget. After preserving protected content, retains complete interaction groups from newest to oldest within budget (no extra model call) |
| Agent Self-Summarization | Uses a 64k-token estimated budget (max 512 summary tokens). Preserves recent raw interactions and replaces older eligible groups with summaries (including images) generated by the same planner until the budget is met |
| SKIM-Zero | Uses coverage threshold 0.10 for visual observations, textual plans, and action feedback ( ρ M = 1.00 \rho^{M}=1.00 ) |

> TABLE X:Real-world platform configurations.Time and model HTTP request limits apply to each episode.

| Platform | Paradigm | Time Limit (s) | HTTP Req. Limit |
|---|---|---|---|
| Dual-Franka | Policy Orch., Agent-as-Policy | 7,200 | 200 |
| YAM | Agent-as-Policy | 7,200 | 200 |
| AGIBOT G2 | Agent-as-Policy | 7,200 | 200 |

> TABLE XI:Real-world task settings.

| Platform and Paradigm | Task | Task Setting |
|---|---|---|
| Dual-Franka / Policy Orchestration | Clear Workspace (Easy) | The agent autonomously identifies objects absent from the SFT dataset used to train the deployed VLA and moves them into the designated plate |
| Dual-Franka / Policy Orchestration | Clear Workspace (Hard) | The agent first moves the identified OOD objects into the designated plate, then assists the VLA in completing tabletop organization |
| Dual-Franka / Agent-as-Policy | Arrange Objects (Easy) | The agent places six randomly selected items, such as biscuits, into the box on the table. Once selected, the object set remains fixed across all runs of this task |
| Dual-Franka / Agent-as-Policy | Arrange Objects (Hard) | The agent places twelve randomly selected items into the box on the table. Once selected, the object set remains fixed across all runs of this task |
| AGIBOT G2 / Agent-as-Policy | Organize Tabletop | The agent places pens into the pen holder and tissues into the trash bin, then closes the laptop lid and sets the pen holder upright |
| YAM / Agent-as-Policy | Sort Bottles | The agent sorts two bottles into two categories, labeled and unlabeled, and places them into their respective designated bags |

### C.3 Real-World Experimental Settings

TablesXandXIfollow the agent groupings in Fig.6. We run 3 trials per method (Full History and SKIM-Zero) for Sort Bottles on YAM and 10 trials per method for each of the other five task settings, using a SKIM-Zero coverage threshold of 0.01 for visual observations, textual plans, and action feedback. In Clear Workspace, out-of-distribution (OOD) objects are absent from the supervised fine-tuning dataset of the deployed VLA.

For each task, the object configuration and initial arrangement remain fixed across both methods and all repeated trials; before each run, objects are manually restored to this fixed layout and the robot is programmatically returned to a fixed initial posture, with Full History and SKIM-Zero tested sequentially and no human object movement during execution. All three real-world platforms provide one main and two wrist camera views (shared between the agent and VLA where applicable), and Dual-Franka is a custom-built dual-arm system equipped with Robotiq grippers and Intel RealSense D435 cameras. Task completion criteria are established before evaluation and remain unchanged across all runs: the agent first reports whether the task is complete, after which a human evaluator determines the final outcome against the predefined requirements, and statistics use this human-adjudicated outcome rather than the agent’s claim alone.

Request-body size measurement.The request-body sizes reported in the main paper are estimated from the paired pre-selection and post-selection audit records of the same model request. For this analysis, we use three successful runs of Arrange Objects (Hard) with twelve objects. From each run, we take the last request initiated before the operator’s success verdict. Since audit files replace inline images with byte counts and hashes, we reconstruct the Base64-encoded image lengths and combine them with the remaining compact UTF-8 JSON content. The estimates include encoded images and use decimal megabytes ($1\,\mathrm{MB}=10^{6}$ bytes), before HTTP compression. Across the three requests, the estimated sizes decrease from 128.55–138.27 MB to 2.96–3.25 MB, approximately 97.7%. This is a within-request comparison before and after selection, rather than a comparison between separate Full History and SKIM-Zero runs.

### C.4 Adaptive Retention Settings

ID/OOD evaluation.For TableII(a–b), we train SKIM-Adapt on LIBERO-10 Task 2 using seeds 0–2. Task 2 is the in-distribution task. We evaluate the frozen policy on the other nine tasks (IDs 0, 1, and 3–9) using seeds 0–2 for each task. This yields $9\times 3=27$ out-of-distribution task–seed pairs per method.

Training and evaluation settings.TableXIIlists the ID/OOD settings for TableII. For SAC training, we use historical trajectories from LIBERO-10 Task 2 collected with fixed thresholds and channel-specific variations. We first fit the two critics with the actor fixed, then optimize the actor using the critics’ value estimates. During online execution, we add new trajectories to replay to update both actor and critics.

> TABLE XII:SKIM-Adapt training and evaluation settings for TableII.

| Item | Setting |
|---|---|
| (a) Task Setup |
| Paradigm | Agent-as-Policy |
| Training Task | LIBERO-10 Task 2 |
| Evaluation Tasks | LIBERO-10 Task 2 and nine unseen tasks |
| (b) SAC Hyperparameters |
| Initial Actor Thresholds | 0.20 for ( I , T , A ) (I,T,A) |
| Memory Threshold | ρ M = 1.00 \rho^{M}=1.00 |
| Actor / Critic LR | 3 × 10 − 4 3\times 10^{-4} / 3 × 10 − 4 3\times 10^{-4} |
| Batch Size | 64 |
| Entropy Coefficient α \alpha | 0.00533142 (fixed) |
| Target Soft Update | 0.005 |
| (c) Evaluation Protocol |
| Compared Methods | SKIM-Zero ( ρ low , ρ high \rho_{\mathrm{low}},\rho_{\mathrm{high}} ), SKIM-Adapt |
| Fixed Thresholds | ρ low = 0.01 \rho_{\mathrm{low}}=0.01 , ρ high = 0.20 \rho_{\mathrm{high}}=0.20 for ( I , T , A ) (I,T,A) |
| Evaluation Runs | Seeds 0, 1, and 2 per task and method |

### C.5 Component Ablation Settings

We compare six configurations in Fig.8to isolate the effects of modality-specific coverage selection and cache-aware prefix layout (Sec.IV-E). All share the same paradigm, tasks (zero-indexed Tasks 2 and 3 from each suite, except Spatial Task which uses only Task 3), and thresholds (TableXIII). TableXIVsummarizes the complete-history baseline (Full History), SKIM-Zero, and four ablations, while TableXVreports success counts and effective sample sizes: each modality ablation retains all records in one channel while preserving selection in the other two and keeping the cache-aware prefix layout, whereas the w/o cache ablation changes only the prefix layout.

> TABLE XIII:Component ablation settings.All variants in Fig.8share these settings.

| Item | Setting |
|---|---|
| Paradigm | Agent-as-Policy |
| Tasks | 15 LIBERO-PRO task configurations covering Task and Swap variants of Object, Spatial, Goal, and LIBERO-10 |
| Coverage Thresholds | 0.10 for each enabled dynamic channel ( I , T , A ) (I,T,A) ; ρ M = 1.00 \rho^{M}=1.00 |
| Runs | One run per task and configuration (seed 0) |

> TABLE XIV:Component ablation variants.

| Configuration | Setting |
|---|---|
| Full History | Retains all visual observations, textual plans, and action feedback |
| w/o image | Uses SKIM-Zero but retains all visual observations |
| w/o text | Uses SKIM-Zero but retains all textual plans |
| w/o action | Uses SKIM-Zero but retains all action feedback |
| w/o cache | Keeps SKIM-Zero selection but places fixed rules, initial task, and experience memory after interaction history |
| SKIM-Zero | Uses modality-specific coverage selection and the cache-aware prefix layout |

> TABLE XV:Component ablation results.Success counts and effective sample sizes for Fig.8.

| Configuration | SR (%) ↑ \uparrow | Successes / Trials | Token Samples | Latency Samples |
|---|---|---|---|---|
| Full History | 86.67 | 13/15 | 13/15 | 13/15 |
| w/o image | 86.67 | 13/15 | 13/15 | 13/15 |
| w/o text | 93.33 | 14/15 | 13/15 | 13/15 |
| w/o action | 100.00 | 15/15 | 13/15 | 13/15 |
| w/o cache | 93.33 | 14/15 | 13/15 | 13/15 |
| SKIM-Zero | 100.00 | 15/15 | 13/15 | 13/15 |

Both prefix layouts place retained images in a reference region and leave identifiers at the original positions to link images to interactions; for the same input, SKIM-Zero and w/o cache share identical selections, message contents, counts, and roles, with any protocol-level tool declarations remaining at the start of the input. Both layouts use provider-side caching with a distinct, fixed key per episode, but SKIM-Zero places fixed content first whereas in w/o cache the first change in the history ends the shared prefix, preventing KV cache reuse for any fixed content that follows[1]. In closed-loop rollouts, this reordered prompt also induces more model requests, explaining the higher cumulative tokens and latency of w/o cache in Fig.8(b).

### C.6 Prefix KV Cache Reuse

Experimental setup.We replay three fixed inputs from a recorded execution trajectory using GPT-6 Astra with low reasoning effort. For each input in TableXVI, we send an initial request. We repeat that request twice for the first input and once for each of the other two inputs. We keep the request content and generation settings fixed within each group and do not execute generated tool calls. In table order, the three groups have fixed output lengths of 5, 38, and 95 tokens, respectively. The token-level cache hit rate is the fraction of input tokens the provider reports as cached. We measure model-request latency at the client from request initiation to the end of the response stream.

> TABLE XVI:Prefix KV cache reuse for identical inputs.Arrows show the change from the first request to subsequent requests. Subsequent latencies are averaged within each group and reductions are computed from unrounded values.

| Input Tokens | Cache Hit Rate (%) ↑ \uparrow | Req. Latency (s) ↓ \downarrow | Latency Saved (%) ↑ \uparrow |
|---|---|---|---|
| 15,647 | 0 → 99.80 0\rightarrow\mathbf{99.80} | 14.36 → 11.44 14.36\rightarrow\mathbf{11.44} | 20.30 |
| 6,780 | 0 → 98.17 0\rightarrow\mathbf{98.17} | 8.29 → 4.41 \phantom{0}8.29\rightarrow\mathbf{\phantom{0}4.41} | 46.72 |
| 17,327 | 0 → 98.99 0\rightarrow\mathbf{98.99} | 16.65 → 8.74 16.65\rightarrow\mathbf{\phantom{0}8.74} | 47.49 |

Results.All initial requests report zero cached input tokens. Subsequent identical requests achieve cache hit rates of 98.17–99.80% and reduce mean model-request latency by 20.3–47.5% relative to their respective initial requests.
