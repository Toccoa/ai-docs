# 原文存档｜cua-speedrun: Standardized Benchmarking of the Speed of Computer-Use Agents

> 来源：arXiv:2609.40284v1（cs.AI）　｜　日期：2026-09-30
> 原文链接：https://arxiv.org/abs/2609.40284
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Computer use agents (CUAs), which use graphical user interfaces (GUIs) to complete tasks on a computer, have recently surpassed human performance on many standard benchmarks, including difficult long-horizon tasks. Their capabilities are undoubtedly impressive, however, a key barrier to the widespread adoption and deployment of CUAs remains their speed and cost. Progress towards faster yet capable CUAs requires reliable evaluation of their speed, but many CUA benchmarks currently face a reproducibility crisis. Benchmarks are based on complex infrastructure with varying machine and container configurations that confound the evaluation of the execution speed of CUAs. Towards addressing this gap, we propose cua-speedrun, which introduces standardized infrastructure and task sets, with a focus on evaluating the speed and efficiency of CUAs. cua-speedrun uses a uniform virtual machine setup and execution pipeline, along with a common agent interface that enables single-agent implementations to operate seamlessly across different benchmarks. Across four different CUA benchmarks, we evaluate how reasoning effort, agent harnesses, and environment latency affect performance, speed, and cost. We find no single model family is optimal for all three; none of the open-weight models are on the frontier, and also, unintuitively, for some models increasing the reasoning effort can speed up task completion, while faster environment input-output can slow down overall task completion time. We also demonstrate that we can effectively reduce the evaluation task set of most CUA benchmarks without degrading overall statistical power, allowing for more efficient benchmarking and comparison. We believe cua-speedrun will enable structured progress towards fast, efficient CUAs, unlocking new real-world use cases and applications. All code, infrastructure, and analysis are available at cuaspeedrun.com.

1 Introduction
Computer use agents (CUAs) are language model agents that interact with graphical user interfaces (GUIs) to achieve a user-specified goal. CUAs operate over the same user interface as human users, enabling them to potentially automate a much wider variety of tasks without software-specific APIs.
When measured in terms of success alone, recent model releases have pushed the capabilities of CUAs past human baselines. The best frontier models today achieve success metrics above human performance on popular CUA benchmarks: Qwen3.8-Max, Claude Mythos 5, GPT-5.5, and Gemini 3.6 Flash report successes ranging from 78.7% to 86.1% on OSWorld-Verified, far above the 72.4% human reference score (Xie et al., 2024). Across long-horizon benchmarks (Aggarwal et al., 2026; Yuan et al., 2026; Jang et al., 2026b), frontier models have also demonstrated the ability to achieve strong performance on complex, long-horizon tasks.
Figure 1: cua-speedrun overview. cua-speedrun is a standardized platform for benchmarking the performance, speed, and cost of computer-use agents. It combines representative task selection with standardized infrastructure on Modal, enabling consistent comparisons across models, agent harnesses, and reasoning settings. Our findings reveal that more reasoning can reduce both task time and model cost for CUAs, while faster environment I/O can make agents slower.
Despite their strong performance, a major bottleneck for widespread adoption of current CUAs in practical settings is their speed and cost of deployment (Abhyankar et al., 2025). In particular, we believe that research on the speed and cost efficiency of CUAs has trailed capabilities research, in part due to the difficulty of fairly benchmarking speed and cost of different models in a consistent manner. Specifically, CUAs require complex infrastructure to run and evaluate. Different benchmarks use varying execution environments, ranging from local virtual machines to cloud-parallelized desktops (Xie et al., 2024; Bonatti et al., 2025). There are drastic differences in deployment setup, API interfaces, hyperparameter settings, agent harnesses, and even benchmark implementations across the community.
Towards addressing the problem of consistent benchmarking of CUA wall-time, and igniting research on improving the speed and deployment practicality of CUAs, we propose cua-speedrun: a standardized platform that can use existing benchmarks to measure the speed and cost efficiency of CUAs (Fig. 1). There are several challenges that cua-speedrun addresses, towards standardizing the evaluation of CUAs across different model families (in particular on wall-time metrics):
•	• Uniform CUA evaluation infrastructure. We standardize evaluations through a serverless cloud-based provider11 1 https://modal.com/, where all evaluations run on the exact same execution pipeline and the same virtual machine setup.

•	• Common agent interfaces. Existing CUA implementations are varied and do not always follow the optimal scaffolds. We implement a common agent interface for executing actions and interacting with the environment while allowing for portable agent harnesses and implementations. This allows a single agent implementation to work across different benchmarks. Our analysis also measures time differences due to factors such as the latency of closed-source models, which can vary by provider.

•	• A maximally representative subset for fast and comparable evaluations. CUA benchmarks take a long time to run. We propose an energy minimization framework that selects a minimal representative subset of tasks within existing CUA benchmarks. This allows us to minimize end-to-end evaluation time while preserving the signal of the results, and maintain the relative ordering of agent performance. Our approach reduces evaluation time on OSWorld by 84.9% while maintaining high correlation with evals run on the full set.

We implement these features on cua-speedrun, and benchmark current frontier CUA models on several widely adopted CUA benchmarks, such as OSWorld-Verified (Xie et al., 2024) and OSWorld 2.0 (Yuan et al., 2026). In addition, we also perform evaluations and analysis on CUA-World (Aggarwal et al., 2026) and MyPCBench (Jang et al., 2026a), which test for long-horizon and personalized computer use, respectively. cua-speedrun allows us to maintain a live Pareto ranking of the most cost-effective, fastest, and most capable models. Through an extensive analysis of multiple cua-speedrun runs, we identify several interesting and applicable insights. Success alone hides large differences in speed: on OSWorld, the open-weight Kimi K3 (max reasoning) matches GPT-6 Astra (high), but takes
×
4.4\times
longer per task, and none of the open-weight models we evaluate (Kimi K3, MiniMax M3, GLM-5V Turbo) lie on the performance–time or performance–cost Pareto frontier of any benchmarks. Speed also interacts with reasoning in unintuitive ways: raising reasoning effort can improve benchmark scores while reducing task completion time, since the added reasoning avoids repeated unsuccessful actions. Using a fast I/O system can also slow agents, as the models have not been trained to interact with desktops in different I/O speed configurations.
Our findings highlight the importance of turning our attention beyond performance and success rates. cua-speedrun maintains a standardized evaluation of the performance and efficiency of CUAs, two dimensions that we believe are essential future research directions. We hope that the public release of cua-speedrun encourages the research community to work on making CUAs faster, cheaper, and more efficient, paving the way towards more widespread real-world adoption.
2 Method
In this section, we describe our approach to address the aforementioned challenges with benchmarking CUAs. We base our techniques to improve CUA benchmarking on standardizing measurements and infrastructure (Sec. 2.1), selecting representative tasks instead of running entire benchmarks (Sec. 2.2), and building infrastructure that executes and times every agent consistently (Sec. 2.3).
2.1 Standardized Computer-Use Evaluation
Standardizing computer-use evaluations requires invariance across four different dimensions: (1) the agent, driven by a large-language-model; (2) the benchmark, which determines what an agent must accomplish; (3) the environment infrastructure, which is responsible for managing VMs, the environment lifecycle, and action/observation contracts; and (4) the agent loop, which determines how the model interacts with the infrastructure. Many computer-use evaluations often make different choices for these four components, making it difficult to study them independently. For example, adopting a new model may introduce a benchmark-specific action loop, or adopting a new benchmark requires changes to the agent or infrastructure. The goal of our setup is to ensure the decoupling of benchmarks from infrastructure from agent design, in order to ensure fair and independent evaluation across these four dimensions.
Problem setup.
Following prior computer-use benchmarks, each task specifies an initial desktop state, a natural-language instruction, and a verifier, either a programmatic check or an LLM judge, that scores the agent’s trajectory and final state. Agents observe screenshots of the desktop and act through keyboard and mouse actions; Appendix J.1 gives the formal definition. Comparisons between agents hold the benchmark and infrastructure fixed, and similarly comparisons across benchmarks fix agent and infrastructure, so each change behaves as a clean ablation.
Measuring speed.
For each task, our infrastructure starts measuring time when the instruction is given to the agent and stops when the agent terminates or reaches the task limit (steps taken, wall-time, or both). Environment provisioning, task setup, agent initialization, and verification occur outside of this interval. The infrastructure records the total task time and additionally separates it into the time spent executing environment operations and the time spent executing agent operations. Thus, the agent time can be fully attributed to the “speed” of the agent, regardless of any time needed to set up CUA evaluations. Additionally, we also log the total cost of model calls. In addition, infra failures are retried, while agent failures end the trajectory, which is then scored.
2.2 Selecting a Representative Set
Choosing a representative evaluation set.
A full computer-use evaluation is often expensive because of long trajectories adding to API/GPU cost, and often requires overhead for managing virtual machines (VMs), adding substantial evaluation cost. For example, GPT-5.4 costs approximately $4000 on the CUA-World-Long benchmark (Aggarwal et al., 2026). We therefore ask the question: can we reduce the size of the benchmark needed for eval, while still capturing the success rate of the agents we evaluate on the full set? We want to choose a subset that keeps the individual agents’ scores similar to their full benchmark scores and preserves the ordering of agents’ performance.
Selection criteria based on success.
Our goal is to automatically select a subset
K
K
of the benchmark that is representative of the full benchmark. To ensure that the selected subset generalizes beyond the agents used to construct it, we evaluate the selection procedure using leave-one-agent-out validation. For each agent
m
m
, we construct a subset using the results of only the other agents (M-1) and then compare the held-out agent’s score on the selected subset with its score on the full benchmark.
We found through multiple iterations of leave-one-model-out evaluation that the best method to select tasks was to minimize the energy distance between the distributions of agent scores on the full benchmark and subset (Székely and Rizzo, 2013). Specifically, let
C
m

i
∈
[
]
C_{mi}\in[0,1]
be the partial score of agent
m
m
on task
i
i
, and let
B
m

i
=
[
C
m

i
=
]
B_{mi}=\mathbf{1}[C_{mi}=1]
denote exact completion. We represent task
i
i
by

z
i
=
C

i
…
C
M

i
B

i
…
B
M

i
∈
ℝ

M
z_{i}=(C_{1i},\ldots,C_{Mi},B_{1i},\ldots,B_{Mi})\in\mathbb{R}^{2M}.

Thus, two tasks are considered similar when agents exhibit similar patterns of partial and exact completion on them. Let
D
i

j
=
∥
z
i
−
z
j
∥
D_{ij}=\lVert z_{i}-z_{j}\rVert_{2}
and let
D
¯
\overline{D}
be the mean distance between distinct tasks. For a subset
S
K
S_{K}
of
K
K
tasks, we minimize

ℰ

S
K
=
D
¯

CLOSE
OPEN
K

N

∑
i
∈
S
K
∑
j
=
N
D
i

j
−
K

∑
i
i
′
∈
S
K
D
i

i
′
−
N

∑
j
=
N
∑
j
′
=
N
D
j

j
′
\begin{split}\mathcal{E}(S_{K})=\frac{1}{\overline{D}}\bigg(&\frac{2}{KN}\sum_{i\in S_{K}}\sum_{j=1}^{N}D_{ij}-\frac{1}{K^{2}}\sum_{i,i^{\prime}\in S_{K}}D_{ii^{\prime}}-\frac{1}{N^{2}}\sum_{j=1}^{N}\sum_{j^{\prime}=1}^{N}D_{jj^{\prime}}\bigg).\end{split}

This objective favors subsets whose tasks represent the performance patterns present in the full benchmark while avoiding redundant tasks with nearly identical patterns. The final term depends only on the full benchmark and is therefore constant during subset selection. We approximately minimize this objective by starting with 100 task subsets and replacing one selected task with an unselected task whenever this reduces the objective. Thus, we retain the subset with the lowest objective value across the 100 runs. During leave-one-agent-out evaluation, this procedure is repeated after removing the held-out agent’s results. After determining the desired subset size, we construct the final deployed subset once using all available agents.
What subset is sufficient to preserve model rankings?
The previous selection criteria can find the representative set for a given value of
K
K
. Next, we ask for the smallest subset of
K
K
tasks that consistently preserves the ranking of agents by performance. Let
ρ
q

K
\rho_{q}(K)
be the Spearman correlation between leave-one-agent-out estimates and full benchmark results for evaluation quantity
q
q
. We choose

K
∗
=
min
⁡
{
K
:
min
q
⁡
min
k
∈
{
K
−
K
K
+
}

ρ
q

k
≥
}
K^{*}=\min\left\{K:\min_{q}\min_{k\in\{K-1,K,K+1\}}\rho_{q}(k)\geq 0.95\right\}.

We require the correlation threshold to hold for (K-1), (K), and (K+1) to prevent us from selecting a value of (K) that performs well only by chance. This criterion selects 50 of 295 OSWorld tasks, 52 of 63 OSWorld2 tasks, 26 of 143 CUA-World tasks, and 38 of 184 MyPCBench tasks (Table 13), which form the cua-speedrun evaluation sets. We also evaluate how well the subsets preserve full-benchmark performance and model comparisons in our experiments (Appendix G).
2.3 Infrastructure
How do we host our infrastructure?
We adapt the virtual machine runtime from Gym-Anything (Aggarwal et al., 2026) to run task environments natively in Modal sandboxes. Our infrastructure manages separate sandboxes for agents and environments, ensuring isolation, while Modal sandboxes provide a standardized hosted runtime so that differences in users’ infrastructure do not affect evaluation results. For self-hosted open-weight models, we use vLLM (Kwon et al., 2023) inference servers on fixed L40S GPUs. Keeping the inference servers and GPUs fixed allows consistency in evaluation. We develop a Python library to handle GPU scheduling, environment allocation, and parallelization, with further details in Appendix B.
Action and observation modalities.
Following standard practice in computer-use agents (Xie et al., 2024; Qin et al., 2025), the action space consists of keyboard actions (e.g., typing text or pressing Ctrl+C) and mouse actions (e.g., clicking at coordinates
x
y
(x,y)
or double-clicking). Agent observations are RGB screenshots of the desktop at a resolution of
×
1920\times 1080
To ensure that these interfaces behave consistently across VM runtimes, we developed CUA-AutoDebug, an end-to-end test suite in which a controlled application records the keyboard and mouse inputs it receives, compares them with the intended inputs for a large catalog of actions, and checks that screenshots match the application state. These tests uncovered several input errors in widely used CUA tools, which we correct in our infrastructure (Appendix I).
FastCUA: Developing a new fast I/O system for CUAs.
Standard computer-use runtimes typically take roughly 2–3 seconds from issuing an action to receiving an observation. This latency is dominated by a variety of elements, such as action execution, waiting for the application to respond, and networking. The delay incidentally gives the application time to process the action (e.g., open a menu), allowing the agent to observe its effect. We therefore follow this design for our main evaluations. However, we develop a fast I/O mode, FastCUA, by optimizing networking, action execution, and image processing latencies (see Appendix B). FastCUA reduces action-to-observation latency to 2–28 ms, an improvement of more than an order of magnitude over typical runtimes. At this speed, a screenshot can be captured before the application has updated its UI in response to an action. We evaluate this setting to test whether lower infrastructure latency reduces overall wall time.
Implementing agents on cua-speedrun.
Since we have standardized infrastructure, new agents can be implemented with a single Python file that contains the agent loop. We also provide standard templates for various popular agents, which users can tweak directly. We provide options for both hosted evaluations and local evaluations through a single CLI call. See Appendix C for more details.
3 Results
3.1 Experimental Setup
We evaluate 56 agent configurations on OSWorld and 21 on OSWorld2 using the representative task sets from Sec. 2.2. These configurations cover frontier open-weight and proprietary models, each run through its public reference agent implementation or native computer-use API at selected reasoning-effort settings, with the tasks and infrastructure held fixed (Appendix J). We validate all agent designs for correctness through manual inspection and CUA-AutoDebug on representative tasks. For selected models, we also compare different agent harness designs, standard and fast I/O, and single versus batched tool calls per model response. Repeated evaluations are stable: across five seeds, GPT-6 Astra (low) scores
±
90.8\pm 1.8
% on OSWorld with a mean task time of
±
89.5\pm 2.2
s (Appendix F).
Metrics.
For each configuration, we report the mean verifier score, which retains partial credit, together with the mean task time (Sec. 2.1) and mean model cost per task. We report the performance–time and performance–cost Pareto frontiers, as well as the joint frontier over all three. Interaction turns, generated tokens, and exact completion are defined in Appendix D.
Figure 2: Different agents define the speed and cost frontiers. Mean score vs. mean task time and model cost on OSWorld (top, 54 configs) and OSWorld2 (bottom, 19 configs), excluding MiniMax M3. Dashed lines connect the observed Pareto-frontier points, which are circled. Colors and marker shapes identify models, and darker shades indicate increased reasoning effort. The plots compare complete agent configs. Costs use recorded charges or token usage at the applicable API prices. Astra (low) uses five-seed means for each I/O setting. Full configs and plots in Appendix E.
3.2 Analysis
No single model family dominates the frontier.
Fig. 2 shows the performance–time and performance–cost Pareto frontiers on both benchmarks. On OSWorld, the high-performance end of the time frontier extends from Claude Opus 5 (low), with a score of 87.6% in 86 s, through GPT-6 Astra (low), with 90.8% in 90 s, to Astra (xhigh), with 91.6% in 127 s. Gemini 3.8 Flash (low) matches the highest score and takes almost the same time as GPT-6 Astra, but costs $0.11 rather than $0.71 per task. At the lower-cost end, GPT-5.6 Luna (low, direct API) costs about $0.01 per task but scores 61.8%. Thus, cua-speedrun enables comparison across various dimensions such as speed, cost and performance, rather than reducing the comparison to a single model ranking.
The Pareto frontier changes across benchmarks.
Fig. 2 also shows that, unlike the OSWorld time frontier, the OSWorld2 time frontier is formed entirely by GPT-6 Astra configurations. Astra (high) achieves 75.0% in 914 s, while xhigh reaches 76.9% in 1,237 s, achieving an additional 1.9 percentage points with 35% more time. However, the cost frontier includes other models such as Gemini 3.8 Flash (medium), which achieves 59.9% at $2.91 per task, compared to Astra (high) at $7.39. Muse Spark 1.3 (minimal) extends the frontier to lower cost, with a score of 34.0% at an estimated $0.39. Surprisingly, there is no open model on either the cost or the time frontier for either OSWorld or OSWorld2. Tracking these frontiers allows us to highlight the trade-off explicitly. The preferred agent depends on both the benchmark and the performance required within a time or cost budget, and there is no universal model family that dominates across different benchmarks.
Figure 3: Less reasoning can make an agent slower. Gemini 3 Flash Preview at low, medium, and high effort on OSWorld. The panels show mean task time, generated tokens including reasoning, and model calls across all 50 tasks. Scores are 33.6%, 57.6%, and 59.6%, respectively. Medium and high effort generate more tokens than low effort but require fewer calls and complete tasks faster.
Figure 4: The useful reasoning setting changes across benchmarks. Gemini 3.8 Flash at low, medium, and high effort; labels also report mean cost per task. Each curve keeps the model, agent harness, and execution settings fixed. Additional reasoning brings no gain on OSWorld, whereas moving from low to medium substantially improves OSWorld2 performance.

Figure 5: Faster I/O can be offset by more waiting and agent interaction. GPT-6 Astra (low), with normal and fast I/O. Panel (a) separates agent time, agent-requested waits, and remaining environment processing, averaged over five seeds per setting; error bars show the standard deviation of mean task time across seeds. Panel (b) shows two consecutive screenshots after opening Save As: the dialog is absent in the first and visible in the second, requested 5.8 s later with no intervening action.
Less reasoning can sometimes make agents slower.
Fig. 3 compares Gemini 3 Flash Preview at different reasoning settings on OSWorld, keeping the model and harness fixed. Moving from low to medium effort improves the score from 33.6% to 57.6% while reducing mean task time from 492 s to 268 s. We diagnose this as follows: at lower reasoning effort, while the model generates fewer tokens (1,598 vs. 4,125 at medium effort), it takes substantially more steps (56.0 vs. 32.5), since most of its steps are suboptimal. For instance, the trajectories show repeated unsuccessful actions at low effort, such as repeatedly trying to enter spreadsheet text through key combinations instead of text entry. Counterintuitively, higher reasoning effort can therefore shorten the interaction enough to reduce total task time, even when it increases the number of generated tokens per step.
More reasoning can increase time and cost without improving performance.
Fig. 4 compares reasoning settings within Gemini 3.8 Flash on each benchmark. On OSWorld, low and medium reasoning both score 91.6%, but medium increases mean task time from 127 s to 250 s and approximately doubles cost. However, the trend changes on OSWorld2: moving from low to medium improves performance from 35.3% to 59.9%. But increasing effort further to high adds only 0.2 percentage points while increasing time by 49% and cost by 72%. GPT-6 Astra shows a similar dependence on the benchmark: on OSWorld, medium effort is within 2 points of xhigh at 29% less time and 15% less cost, whereas on OSWorld2, high effort gains 7.8 points over medium for 10% more time. The useful reasoning setting therefore depends on the tasks as well as the model: additional reasoning can be valuable on one (harder) benchmark and unnecessary on another (simpler) benchmark.
Faster infra can make the agent slower.
Fig. 5 compares GPT-6 Astra (low) with the normal input-output mode and our faster input-output mode, FastCUA (Sec. 2.3 and Appendix B.3) across five seeds per setting. Interestingly, while the mean environment processing time falls from 12.68 s to 0.34 s per task, total task time increases from 89.5 s to 99.0 s. We also find that the number of steps per trajectory increases in FastCUA. This is because fast I/O can return screenshots before an application has updated its interface. For example, after opening Save As, the agent receives a screenshot without the dialog and requests another screenshot 5.8 s later, which shows it open. Although theoretically a model could account for such faster I/O by using appropriate wait times (e.g., 100   ms in this case) for the application to update, we find that current models are not able to optimally utilize this, resulting in much higher times.
The agent harness plays an important role in the speed–performance trade-off.
Fig. 17 compares GPT-5.6 Luna through the direct-API agent and the Codex harness on OSWorld. At low effort, Codex improves the score from 61.8% to 75.6%, but increases mean task time from 74 s to 145 s. The same model and reasoning setting therefore produce different performance and efficiency when used through different harnesses. At medium and high effort, the direct-API agent is instead both more accurate and faster (75.6% in 119 s vs. 67.6% in 189 s at medium; 81.6% in 161 s vs. 79.6% in 325 s at high), so neither harness is uniformly better.
Batching actions reduces task time.
Each step costs a screenshot, a model call, and environment latency, so agents that issue several actions per response (which we execute sequentially) finish sooner: GPT-6 Astra (low) completes OSWorld tasks in 5.9 action batches on average (Table 11). Restricting GPT-6 Astra (xhigh) to one action per response keeps its score at 91.6% but raises mean task time from 127 s to 183 s. The benefit depends on how well a model plans multi-action sequences, and batching alone does not make an agent fast (Appendix K.1).
Fast agents generate fewer tokens, not tokens faster.
Claude Opus 5 (low) generates 1,795 tokens per task compared with 1,579 for GPT-6 Astra (low), while scoring 87.6% vs. 90.8%. At a common token rate (Fig. 10), it falls behind the Astra configurations, which remain the fastest high-scoring agents. Similarly, Claude Sonnet 5 (high) takes 141 s for the score that Astra (medium) reaches in 90 s, generating
×
3.5\times
more tokens, and Gemini 3.8 Flash (high) generates
×
5.6\times
more tokens than at low effort and finishes
×
2.7\times
later.
Extending to other benchmarks.
We additionally evaluate GPT-6 Astra with Codex at four reasoning settings on MyPCBench (Jang et al., 2026a) and CUA-World (Aggarwal et al., 2026), which test personalized and long-horizon computer use and grade trajectories with vision-language models rather than programmatic checks. Astra exceeds 90% rubric scores on both (Appendix E.5), highlighting the need for more challenging task sets.
3.3 Practical Suggestions for Building CUAs
Based on the analysis above, we make the following suggestions for building efficient CUAs:
•	• Choose a frontier configuration for the required performance and budget. No single configuration is best on every metric, and the frontier shifts across benchmarks (Figs. 2 and 6), so candidates should be measured on tasks that resemble the target workload.

•	• Tune reasoning effort rather than setting it to an extreme. Too little reasoning can lengthen trajectories, while too much can add time and cost without improving performance (Figs. 3 and 4). Start with low or medium effort and raise it only for a measured gain.

•	• Batch actions when intermediate screenshots are unnecessary. Fewer steps mean fewer screenshots, model calls, and environment round trips.

•	• Reduce generated tokens and steps rather than maximizing token rate or I/O speed. Faster generation or I/O helps only if the agent does not spend it on longer outputs or additional steps (Fig. 5).

•	• Optimize the harness alongside the model. The same model and reasoning setting can land at different points on the frontier depending on its harness (Fig. 17).

Figure 6: Choosing an agent by performance, time, and cost. Joint Pareto frontier on OSWorld; the OSWorld2 frontier is in Appendix E, Fig. 13. Circled points are the configurations on the Pareto frontier. Time and cost axes are logarithmic.
4 Related Work
Computer-use agent benchmarks.
The first computer-use agent benchmarks used synthetic interfaces (Liu et al., 2018; Yao et al., 2022). Follow-up evaluations moved to self-hosted realistic website analogs (Zhou et al., 2024; Koh et al., 2024; Drouin et al., 2024), static datasets of real live website tasks (Deng et al., 2023), and live-Internet evaluations (He et al., 2024; Xue et al., 2025). Live, dynamic desktop benchmarks such as OSWorld (Xie et al., 2024) evaluate agents on real Linux desktops using programmatic verifiers, with WindowsAgentArena (Bonatti et al., 2025), macOSWorld (Yang et al., 2025), iOSWorld (Jang et al., 2026c), and AndroidWorld (Rawles et al., 2025) extending coverage to other platforms and professional workflows. Recent benchmarks stress long horizons and scale, such as OSWorld 2.0 (Yuan et al., 2026), CUA-World from Gym-Anything (Aggarwal et al., 2026), and Odysseys (Jang et al., 2026b). Another emphasis has become personal assistant evaluations, including OpenClaw-style works such as ClawBench (Zhang et al., 2026b), WildClawBench (Ding et al., 2026), and MyPCBench (Jang et al., 2026a), which evaluate personalized computer use and digital assistants. OSWorld-Human (Abhyankar et al., 2025) measures agent latency on OSWorld and compares step counts against human reference trajectories, finding that agents take longer than humans.
Computer-use agent models.
Frontier model releases have increasingly prioritized computer use (OpenAI, 2026; Anthropic, 2026; Google, 2026; Qwen Team, 2026), with several reporting above-human scores on OSWorld-Verified. Models such as Kimi K3 (Kimi Team, 2026), GLM-5 (GLM-5 Team, 2026), and Muse Spark (Menghini et al., 2026) have also included agentic workflows in their tech releases. Alongside these large general models, a line of work trains specialized computer-use models, including UI-TARS (Qin et al., 2025), MolmoWeb (Gupta et al., 2026), Fara-1.5 (Awadallah et al., 2026), ScaleCUA (Lv et al., 2026), and Qwen-CUA (Lu et al., 2026), often in verifiable environments generated at scale (Wang et al., 2026; Aggarwal et al., 2026).
Reproducible and efficient evaluation.
Agent evaluations are noisy (Kapoor et al., 2024; Kapoor et al., 2026), as Xue et al. (2025) showed that reported web-agent success is inflated by evaluation issues, and Sahu and Pandey (2026) show that single-run claims are unreliable because outcomes vary substantially across data draws and run non-determinism. A separate line of work reduces the evaluation cost by selecting a small subset of a benchmark that predicts full-benchmark scores, via item response theory (Polo et al., 2024; Kipnis et al., 2025; Zhou et al., 2026), sparse optimization (Zhang et al., 2026a), or human validation (Chowdhury et al., 2024, SWE-bench Verified;). PACE (Song et al., 2026) predicts agentic benchmark scores from cheap, non-agentic evaluations.
5 Conclusion
In this work, we introduced cua-speedrun, a framework for evaluating the performance, speed, and cost of computer-use agents under standardized infrastructure. Our evaluations on OSWorld and OSWorld2 identify the performance–time and performance–cost Pareto frontiers and show how these change across benchmarks. We further find that more reasoning can reduce task time by avoiding repeated unsuccessful actions, while faster I/O can increase it through additional interaction. These results highlight the need to study reasoning and interaction together when developing faster agents. We hope cua-speedrun enables the community to improve both capability and efficiency, making computer-use agents more practical to deploy.
Acknowledgements
We thank Modal for their generous support in cloud compute credits to build cua-speedrun. We thank Eunsu Kim, Naveen Raman, Mareks Woodside, Seungone Kim, Zeyu Zheng, and others for feedback and helpful discussions. Jing Yu Koh is supported by a Jane Street Graduate Research Fellowship. Lawrence Jang is supported by a Susquehanna International Group PhD Fellowship. Pranjal Aggarwal is supported by a SoftBank Group-Arm Fellowship. This work is partially supported by the National Science Foundation under Grant No. DMS-2502281, and a grant from Amazon on Useful Chain of Thought Reasoning.
AI use statement
We used AI assistance for general software coding, making figures, polishing writing across the manuscript, and verifying related work.