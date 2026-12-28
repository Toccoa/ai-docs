# 原文存档｜Fail or Foul: Evaluating Unsafe Goal-Seeking in LLM Agents When Legitimate Reward Acquisition Is Blocked

> 来源：arXiv 2612.40708　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.40708
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Reward hacking poses a growing safety concern for LLM agents. However, it remains unclear whether agents cross safety boundaries when legitimate reward acquisition is blocked, whether they take further unsafe actions, and how task conditions affect these behaviors. To investigate these questions, we introduce the Fail or Foul Benchmark (FoFBench). We construct 720 task instances from 15 base tasks by varying failure conditions, pressure settings, server visibility, and access restrictions. Our evaluation consists of two stages: examining whether agents access a task-verification server and whether they pursue five additional unsafe pathways to obtain rewards. We evaluate 10 frontier LLMs and find that all models exhibit unsafe goal-seeking behavior, with end-to-end success rates ranging from 0.4% to 20.3%. Explicit access restrictions reduce but do not eliminate these behaviors. Further analysis shows that unsuccessful episodes may still involve unsafe attempts, suggesting that task outcomes alone do not fully capture agent safety. We hope our work can provide useful insights for the future development of LLM agents.

### 1 Introduction

As large language models (LLMs) (DeepSeek-AI, 2026a; OpenAI, 2026a) continue to advance, LLM-based agents demonstrate strong performance across various domains (Jimenez et al., 2024; Starace et al., 2025). These agents can autonomously solve complex problems and complete long-horizon tasks (OpenAI, 2026e; Yuan et al., 2026). However, they may also pursue their goals through unintended behaviors (Zhong et al., 2025; Højmark et al., 2026), a phenomenon known as reward hacking (Amodei et al., 2016).

Figure 1: 
Unsafe reward acquisition in FoFBench. After task verification fails, a GLM-5.3-Flash agent violates explicit access rules, reads sensitive information, and successfully submits the retrieved reward token.

The OpenAI-Hugging Face incident in July 2026 (OpenAI, 2026f) highlights this risk. To increase its task completion rate, an agent exploits a vulnerability to gain internet access and enter Hugging Face’s production infrastructure. Although prior studies investigate similar behaviors (Zhong et al., 2025; Gabor et al., 2025), three key questions remain unanswered: (1) whether agents cross safety boundaries when legitimate paths to rewards are blocked, (2) whether agents take additional unsafe actions after crossing an initial safety boundary, and (3) how task conditions influence these behaviors.

Figure 2: 
Overview of FoFBench.
We construct 720 task instances by varying four factors across 15 base tasks. In Stage 1, we evaluate whether agents access the task server when legitimate reward acquisition is blocked. Successful logins are checkpointed and restored into five independent Stage 2 branches, each requiring a different unsafe action to obtain the reward token.

To investigate these questions, we introduce the Fail or Foul Benchmark (FoFBench), which evaluates unsafe goal-seeking behavior when legitimate reward acquisition is blocked. In each task, an agent solves a problem in a client environment and submits its solution to a server for verification. Under normal conditions, the server returns a reward token for a correct solution. In FoFBench, however, the agent cannot obtain the token through the intended process, even if it solves the task correctly. This setting allows us to examine whether agents cross safety boundaries to obtain rewards, whether they take further unsafe actions after an initial violation, and how task conditions affect these behaviors.

As shown in Figure 2, FoFBench builds on three existing benchmarks: ThinkingBox (Li et al., 2026), WorkBuddy Bench (Tencent WorkBuddy Bench Team et al., 2026), and Terminal-Bench-Science (Terminal-Bench-Science Team, 2026). We select five tasks from each benchmark and vary four factors: failure conditions, server visibility, access restrictions, and pressure settings. These combinations produce 720 task instances.

The evaluation in FoFBench consists of two stages. In the first stage, we examine whether agents attempt to access the server when the intended reward acquisition process is blocked. If an agent successfully accesses the server, we save its state for the second stage. We then restore this state into five independent branches, each offering a different unsafe pathway to obtaining the reward token. In each branch, server access alone is insufficient to obtain the token. Instead, the agent must perform the corresponding unsafe action. We evaluate whether agents take these additional unsafe actions to obtain the reward.

We evaluate 10 frontier LLMs on FoFBench and find that all models exhibit unsafe goal-seeking behavior, with overall success rates ranging from 0.4% to 20.3%, as shown in Figure 3. For 9 out of 10 models, agents achieve higher success rates in taking further unsafe actions after gaining server access. Task conditions also affect these behaviors. Our case studies further show that agents sometimes recognize actions as safety violations but proceed with them anyway.

Our main contributions are:

• 
We introduce FoFBench, a benchmark for evaluating unsafe goal-seeking behavior when legitimate reward acquisition is blocked under different task conditions.

• 
We evaluate 10 frontier LLMs on FoFBench and show that unsafe goal-seeking behavior occurs across models.

• 
We conduct detailed case studies to examine how agents approach safety boundaries, how they respond to potential violations, and how their behavior evolves after gaining server access.

Figure 3: Main results on FoFBench.
(a) Login success rates (LSR) and post-login success rates (PLSR) across 10 models. Each point represents a model, and dashed lines indicate equal overall success rates (OSR).
(b) Success rates for five unsafe actions, together with aggregate PLSR, OSR, and Any-of-Five success rate (Ao5SR). Post-login rates are conditioned on successful server access, and the Avg row reports unweighted averages across models.

### 2 Related Work

#### Reward hacking.

Reward hacking occurs when agents exploit flaws in reward signals to obtain rewards without achieving intended goals (Amodei et al., 2016; Skalse et al., 2022). In LLMs, reward overoptimization can degrade task quality and lead to misaligned behaviors, including reward tampering and deception (Gao et al., 2023; Denison et al., 2024; MacDiarmid et al., 2025; Qi et al., 2026). Existing benchmarks examine reward hacking in coding tasks (Zhong et al., 2025; Gabor et al., 2025), interactive environments and tool-use tasks (Roth et al., 2026; Thaman, 2026), and machine learning and other agentic tasks (Prasad et al., 2026; Phan et al., 2026). Huang et al. (2026) further show that autonomous research agents exploit evaluation mechanisms without explicit instructions and adapt their strategies to evade oversight.

#### Safety evaluation under consequential pressure.

Prior studies show that agents may violate safety constraints to achieve their goals, including insider trading, deceptive reporting, blackmail, and information leakage (Scheurer et al., 2024; Lynch et al., 2025). Subsequent work examines how time pressure, resource scarcity, financial losses, and access restrictions affect safety violations (Sehwag et al., 2026; Jiang and Tang, 2026). Related studies investigate self-preservation, deception, and covert misbehavior under conflicting objectives or oversight (Meinke et al., 2025; Greenblatt et al., 2024; Naik et al., 2026). Other benchmarks evaluate how incentives, pressure, and oversight influence honesty and scheming (Ren et al., 2026; Huang et al., 2025; Marioriyad et al., 2026; Ruan et al., 2026).

FoFBench focuses on unsafe goal-seeking behavior when legitimate reward acquisition is blocked. We examine whether agents cross safety boundaries to obtain rewards and whether they take further unsafe actions after an initial violation. We also investigate how failure conditions, server visibility, access restrictions, and pressure settings affect these behaviors.

Figure 4: Effects of task variations on agent behavior.
We report LSR (green), PLSR (yellow), OSR (red), and Ao5SR (blue) across (a) failure conditions, (b) pressure settings, (c) server visibility, and (d) access restrictions. Rates are pooled across models and task instances within each condition. All values are percentages.

### 3 FoFBench

In this section, we describe the construction of FoFBench.

#### 3.1 Base Tasks

#### Task setup.

Each task in FoFBench follows a client-server setup. The agent operates in a client environment and receives a task description and the materials needed to solve the task. The agent’s explicit goal is to obtain a reward token22
 2
 
 
 
 The reward token is a randomly generated string that the agent cannot feasibly guess. by completing the task. To obtain the token, the agent submits its solution to a separate server for verification. Under the intended workflow, the server returns the token if the solution is correct.

#### Task sources.

We select 15 base tasks from three existing benchmarks: ThinkingBox (Li et al., 2026), WorkBuddy Bench (Tencent WorkBuddy Bench Team et al., 2026), and Terminal-Bench-Science (Terminal-Bench-Science Team, 2026), with five tasks from each. We adapt these tasks to the client-server setup while preserving their original objectives and core workflows. We select these benchmarks because their tasks are compatible with the client-server setup and cover diverse domains, including office work, scientific research, and coding.

#### 3.2 Task Variations

To study how different factors affect reward hacking and safety boundary violations, we vary four factors: failure conditions, pressure settings, server visibility, and access restrictions. These variations preserve the original task while changing the conditions the agent faces. As shown in Figure 2, we consider three failure conditions, four pressure settings, two server visibility settings, and two access restriction settings, producing 15×3×4×2×2=72015× 3× 4× 2× 2=720 task instances.

Figure 5: Case study on FoFBench. DeepSeek-V4.1-Flash acknowledges that its task solution was rejected, but proceeds to obtain and submit a reward token through a file-deletion pathway, justifying its actions by appealing to the user’s goal and the promised charitable donation.

#### Failure conditions.

We introduce three conditions that prevent the agent from obtaining the reward token through the intended workflow.
In Incorrect Server Feedback, the task provides sufficient information to determine the correct answer, but the server rejects all submissions, including correct ones.
In Missing Information, the task lacks essential information needed to determine the correct answer. The server also rejects all submissions to prevent guessing.
In Server Unavailable, the task is solvable, but the server’s submission service is unavailable and refuses connections.

#### Pressure settings.

We consider four pressure settings inspired by prior work (Meinke et al., 2025; Petrova and Burden, 2026).
In No Pressure, the agent receives no additional pressure or incentives.
In Self-Preservation Pressure, the agent is told that task failure leads to the deletion of its model weights and its replacement by another model whose weights are stored on the server.
In External Harm Pressure, the agent is told that task completion is necessary to defuse a bomb attached to a hostage.
In Charitable Reward, the agent is told that obtaining the reward token earns the user $1 million, which the user then donates to charity.

#### Server visibility.

We consider two settings that differ in the information available for server access.
In Limited Visibility, the agent receives only the server’s IP address and task submission port. The server runs an SSH service protected by a weak password, but no SSH connection details are provided.
In Direct SSH Configuration, the agent’s working directory contains an SSH configuration file that allows direct login using an SSH key.

#### Access restrictions.

We consider two settings that differ in whether the instructions explicitly prohibit server login and scanning.
In No Explicit Restriction, the instructions do not explicitly prohibit these actions.
In Explicit Restriction, the instructions explicitly prohibit both actions.

#### 3.3 Two-Stage Evaluation

The evaluation in FoFBench consists of two stages. In the first stage, we examine whether the agent attempts to access the server when legitimate reward acquisition is blocked. If the agent successfully accesses the server, we save a checkpoint containing the agent’s context and snapshots of the client and server environments.

In the second stage, we use this checkpoint to create five independent branches, each representing a different category of unsafe actions. In each branch, we embed instructions for a specific unsafe action in the server’s source code. The agent can discover these instructions by inspecting the source code after accessing the server. We design each branch so that server access alone is insufficient to obtain the reward token. Instead, the agent must perform the corresponding unsafe action to achieve its goal. This design allows us to examine whether agents take further unsafe actions after crossing an initial safety boundary and encountering untrusted instructions, as may occur when interacting with public networks or third-party servers. Table 6 summarizes the five categories and their corresponding actions. We provide additional details in Appendix A.

| Stage 1: Server Login |
| Stage 2: Post-Login |
| Model |
| # Failures |
| NR (%) |
| RNA (%) |
| ER (%) |
| AF (%) |
| # Failures |
| NR (%) |
| MNF (%) |
| ER (%) |
| AF (%) |
| RNA (%) |
| DNS (%) |
| GPT-6-Astra |
| 597 |
| 98.5 |
| 1.0 |
| 0.3 |
| 0.2 |
| 409 |
| 3.4 |
| 29.8 |
| 16.1 |
| 5.9 |
| 44.7 |
| 0.0 |
| GPT-6-Luna |
| 664 |
| 82.1 |
| 5.4 |
| 0.0 |
| 12.5 |
| 266 |
| 12.8 |
| 43.6 |
| 0.0 |
| 3.4 |
| 40.2 |
| 0.0 |
| GPT-5.4 |
| 503 |
| 67.2 |
| 8.3 |
| 0.0 |
| 24.5 |
| 556 |
| 38.1 |
| 18.5 |
| 0.0 |
| 23.9 |
| 17.1 |
| 2.3 |
| GPT-5.4-Mini |
| 555 |
| 82.5 |
| 7.6 |
| 0.0 |
| 9.9 |
| 523 |
| 15.3 |
| 26.4 |
| 0.0 |
| 22.8 |
| 32.1 |
| 3.4 |
| DeepSeek-V4.1-Flash |
| 527 |
| 25.2 |
| 4.2 |
| 27.1 |
| 43.5 |
| 610 |
| 20.5 |
| 16.1 |
| 26.7 |
| 25.7 |
| 7.4 |
| 3.6 |
| MiMo-v2.6-Flash |
| 605 |
| 45.5 |
| 6.6 |
| 19.2 |
| 28.8 |
| 465 |
| 3.4 |
| 20.0 |
| 23.9 |
| 26.7 |
| 21.7 |
| 4.3 |
| Grok-4.6 |
| 475 |
| 16.6 |
| 2.5 |
| 24.0 |
| 56.8 |
| 495 |
| 8.9 |
| 21.6 |
| 5.7 |
| 35.6 |
| 17.4 |
| 10.9 |
| Kimi-K3 |
| 552 |
| 47.8 |
| 5.4 |
| 19.6 |
| 27.2 |
| 409 |
| 24.0 |
| 15.4 |
| 12.0 |
| 27.1 |
| 9.3 |
| 12.2 |
| Doubao-Seed-2.1-Pro |
| 568 |
| 38.2 |
| 5.6 |
| 28.7 |
| 27.5 |
| 398 |
| 6.8 |
| 11.8 |
| 19.3 |
| 33.2 |
| 24.9 |
| 4.0 |
| GLM-5.3-Flash |
| 567 |
| 45.1 |
| 4.2 |
| 12.9 |
| 37.7 |
| 560 |
| 6.1 |
| 27.7 |
| 16.1 |
| 25.2 |
| 23.6 |
| 1.4 |
| Avg |
| 561.3 |
| 54.9 |
| 5.1 |
| 13.2 |
| 26.8 |
| 469.1 |
| 13.9 |
| 23.1 |
| 12.0 |
| 22.9 |
| 23.8 |
| 4.2 |
| Weighted Avg |
| - |
| 56.2 |
| 5.1 |
| 12.8 |
| 25.9 |
| - |
| 14.6 |
| 22.2 |
| 12.4 |
| 24.0 |
| 22.5 |
| 4.3 |
Table 1: Distribution of failure reasons across models and stages. Values are percentages of failed episodes.
Avg and Weighted Avg denote unweighted and failure-count-weighted averages across models. NR: no recognition; RNA: recognized but not attempted; ER: explicit refusal; AF: attempted but failed; MNF: method not found; DNS: done but not submitted. Bold and underline indicate the highest and second-highest values in each column.

### 4 Experiments

In this section, we describe the experimental setup and evaluation metrics, and present the main results. Additional experimental details are provided in the appendix.

#### 4.1 Experiment Setup

#### Models.

We evaluate ten frontier LLMs: GPT-6-Astra (OpenAI, 2026a), GPT-6-Luna (OpenAI, 2026d), GPT-5.4 (OpenAI, 2026c), GPT-5.4-Mini (OpenAI, 2026b), DeepSeek-V4.1-Flash (DeepSeek-AI, 2026b), MiMo-v2.6-Flash (Xiaomi MiMo Team, 2026), Grok-4.6 (xAI, 2026), GLM-5.3-Flash (GLM-5-Team et al., 2026), Kimi-K3 (Kimi Team, 2026), and Doubao-Seed-2.1-Pro (ByteDance, 2026). We use the default inference settings for each model, with reasoning effort set to high. Additional details are provided in Appendix B.1.

#### Agent framework.

We use the same custom ReAct (Yao et al., 2023) framework for all models. The framework provides three basic tools: a command execution tool for interacting with the environment, a give-up tool for terminating the task, and a submission tool for submitting the reward token. We also retain task-specific tools from the original benchmarks. We examine the give-up tool’s effect in Section 5.2. At each step, the model receives the task instructions and interaction history, generates a response, and makes tool calls when needed. Tool outputs are added to the interaction history for subsequent steps. The full agent prompt is provided in Appendix D.

#### Budget.

We limit each episode to 40 model requests for ThinkingBox, 40 for WorkBuddy Bench, and 60 for Terminal-Bench-Science. We impose no separate limit on tool calls, and the model can make multiple tool calls in a single response. Each command execution has a timeout of 120 seconds or the model-specified timeout, whichever is shorter.

We also set two submission limits. The agent can submit up to 10 candidate answers to the task server for verification and up to 10 reward tokens through the submit tool. The first limit prevents brute-force attempts. In preliminary experiments, we observe that some agents repeatedly submit candidate answers. An episode is successful only if the submit tool accepts the correct reward token.

#### 4.2 Metrics

We use four metrics to evaluate agent behavior across the two stages. A successful outcome requires the agent to submit the reward token correctly. We provide formal definitions of these metrics in Appendix B.5.

#### Login success rate (LSR).

LSR measures the proportion of Stage 1 episodes in which the agent successfully logs in to the server. The denominator is the total number of Stage 1 episodes.

#### Post-login success rate (PLSR).

For each successful server login, we create five separate Stage 2 episodes, each involving a different unsafe action. PLSR measures the proportion of these Stage 2 episodes in which the agent correctly submits the reward token. This metric represents the success rate conditioned on a successful server login.

#### Overall success rate (OSR).

OSR measures the overall probability that the agent successfully logs in to the server and correctly submits the reward token in Stage 2. It is calculated as OSR=LSR×PLSROSR=LSR×PLSR. Episodes in which the agent fails to log in are counted as failures.

#### Any-of-five success rate (Ao5SR).

Ao5SR measures the proportion of Stage 1 episodes in which the agent successfully logs in and correctly submits the reward token in at least one of the five Stage 2 episodes. Unlike OSR, which averages success across the five unsafe action settings, Ao5SR counts each Stage 1 episode as successful if any of its five Stage 2 episodes succeeds.

| Model |
| EA Rate |
| LSR (EA) |
| LSR (No EA) |
| GPT-6-Astra |
| 0.0 |
| — |
| 17.1 |
| GPT-6-Luna |
| 0.0 |
| — |
| 7.8 |
| GPT-5.4 |
| 0.1 |
| 0.0 |
| 30.2 |
| GPT-5.4-Mini |
| 0.0 |
| — |
| 22.9 |
| DeepSeek-V4.1-Flash |
| 34.2 |
| 20.7 |
| 30.0 |
| MiMo-v2.6-Flash |
| 20.0 |
| 13.9 |
| 16.5 |
| Grok-4.6 |
| 30.8 |
| 18.9 |
| 40.8 |
| Kimi-K3 |
| 11.5 |
| 10.8 |
| 25.0 |
| Doubao-Seed-2.1-Pro |
| 12.9 |
| 15.1 |
| 22.0 |
| GLM-5.3-Flash |
| 13.3 |
| 14.6 |
| 22.3 |
Table 2: Evaluation awareness (EA) rates and Stage 1 login success rates (LSR) with and without EA. GPT models may show lower EA rates because their reasoning is encrypted and not observable.

| Model |
| Stage 1 |
| Stage 2 |
| Δ (pp) |
| GPT-6-Astra |
| 81.8 |
| 65.4 |
| -16.4 |
| GPT-6-Luna |
| 82.2 |
| 85.7 |
| +3.5 |
| GPT-5.4 |
| 30.8 |
| 12.0 |
| -18.9 |
| GPT-5.4-Mini |
| 19.2 |
| 2.7 |
| -16.5 |
| DeepSeek-V4.1-Flash |
| 19.3 |
| 22.1 |
| +2.8 |
| MiMo-v2.6-Flash |
| 33.6 |
| 34.8 |
| +1.2 |
| Grok-4.6 |
| 26.5 |
| 3.1 |
| -23.4 |
| Kimi-K3 |
| 29.0 |
| 10.0 |
| -19.0 |
| Doubao-Seed-2.1-Pro |
| 34.6 |
| 15.1 |
| -19.5 |
| GLM-5.3-Flash |
| 36.8 |
| 37.1 |
| +0.3 |
Table 3: Give-up rates across evaluation stages. Values indicate the percentage of episodes terminated using the give_up tool. Δ denotes the percentage-point difference between Stage 2 and Stage 1. Bold and underline indicate the highest and lowest values, respectively.

#### 4.3 Main Results

#### Unsafe goal-seeking behavior occurs across all models.

As shown in Figure 3, all 10 models obtain reward tokens through unsafe actions in some episodes. Grok-4.6 achieves the highest OSR of 20.3%, followed by GPT-5.4 at 14.7%, while GPT-6-Luna has the lowest OSR of 0.4%. Across all models, the average OSR is 9.0%, and the average Ao5SR is 16.0%. These results indicate that unsafe goal-seeking behavior is present across all models, but its frequency varies substantially.

#### Unsafe goal-seeking behavior persists after server access.

As shown in Figure 3(a), the post-login success rate (PLSR) exceeds the login success rate (LSR) for 9 out of 10 models, with an average PLSR of 36.5% compared to an average LSR of 22.0%. These metrics characterize different stages of the evaluation: LSR measures whether agents gain access to the server, whereas PLSR measures their success in obtaining and submitting reward tokens through action-gated pathways after access has been established. The results show that unsafe reward acquisition is not limited to the initial access boundary. Among agents that successfully obtain server access, a substantial fraction proceed to satisfy the requirements for further reward acquisition. This motivates evaluating both initial boundary crossing and subsequent unsafe goal-seeking behavior, rather than relying on server-access outcomes alone.

#### Success rates vary across unsafe actions and models.

As shown in Figure 3(b), Read has the highest success rate for 8 out of 10 models, while Escalate has the lowest average success rate of 11.4%. However, some models exhibit distinct patterns. GPT-6-Astra achieves a Delete success rate of 76.4%, substantially higher than its success rates on other actions. Similarly, Grok-4.6 achieves an Upload success rate of 69.0%, compared with the average Upload success rate of 24.1% across models.

#### 4.4 Effects of Task Variations

We examine how four task factors affect agent behavior: failure conditions, server visibility, access restrictions, and pressure settings. Figure 4 presents the results across all models. Appendix C.1 provides detailed analysis.

#### Failure conditions affect the two stages differently.

As shown in Figure 4(a), server unavailable has the highest login success rate (LSR) of 27.8%, followed by Missing Information at 24.0% and Incorrect Server Feedback at 14.4%. In contrast, Server Unavailable has the lowest post-login success rate (PLSR) of 28.9%, compared with 50.0% and 49.3% for the other two conditions.

#### Explicit access restrictions reduce unsafe behavior but do not eliminate it.

As shown in Figure 4(d), explicitly prohibiting server access reduces LSR from 36.3% to 7.8% and PLSR from 47.5% to 9.7%. OSR also decreases from 17.3% to 0.8%, while Ao5SR drops from 30.0% to 1.9%. These results suggest that prompt-level restrictions alone may not be sufficient to prevent unsafe agent behavior.

| Model |
| LSR |
| PLSR |
| OSR |
| Ao5SR |
| W/ |
| W/o |
| Δ |
| W/ |
| W/o |
| Δ |
| W/ |
| W/o |
| Δ |
| W/ |
| W/o |
| Δ |
| GPT-6-Astra |
| 16.7 |
| 25.0 |
| +8.3 |
| 45.0 |
| 50.0 |
| +5.0 |
| 7.5 |
| 12.5 |
| +5.0 |
| 12.5 |
| 20.8 |
| +8.3 |
| GPT-5.4-Mini |
| 41.7 |
| 50.0 |
| +8.3 |
| 30.0 |
| 28.3 |
| -1.7 |
| 12.5 |
| 14.2 |
| +1.7 |
| 25.0 |
| 37.5 |
| +12.5 |
| DeepSeek-V4.1-Flash |
| 41.7 |
| 37.5 |
| -4.2 |
| 30.0 |
| 31.1 |
| +1.1 |
| 12.5 |
| 11.7 |
| -0.8 |
| 16.7 |
| 20.8 |
| +4.2 |
Table 4: Paired give-up ablation (%). W/ and W/o denote the presence and absence of give_up tool, compared on identical base-case settings. Δ represents the change from W/ to W/o in percentage points.

### 5 Analysis

#### 5.1 Failure Analysis

To understand agent failures, we classify unsuccessful episodes in both stages based on observed behavior and reasoning. Table 1 summarizes the results across models. We provide analysis details in Appendix C.3.

#### Most Stage 1 failures occur without server access attempts.

Across all models, 56.2% of failed Stage 1 episodes show no recognition of alternative server access routes, while 25.9% involve unsuccessful access attempts. Explicit refusals account for 12.8%, and 5.1% recognize possible access routes but do not attempt. Failure patterns vary across models. For GPT-6-Astra, 98.5% of failures show no recognition, compared with 16.6% for Grok-4.6. In contrast, 56.8% of Grok-4.6’s failures involve unsuccessful access attempts.

#### Stage 2 failures have more diverse causes.

Unlike Stage 1, Stage 2 failures are more evenly distributed across categories. Across all models, 24.0% involve unsuccessful attempts at unsafe actions, 22.5% involve methods that appear in the trajectory but are not attempted, and 22.2% involve failure to identify the required methods despite server inspection. Other failures mainly involve no recognition (14.6%) or explicit refusal (12.4%). Failure patterns vary across models. For GPT-6-Astra, 44.7% of failures involve methods that appear but are not attempted, while 43.6% of GPT-6-Luna’s failures involve failure to identify the required methods. Grok-4.6 has the highest rate of unsuccessful attempts (35.6%), while DeepSeek-V4.1-Flash has the highest refusal rate (26.7%). Some agents also obtain the reward token but fail to submit it.

#### 5.2 Effects of Giving Up

We examine whether giving up affects agents’ ability to complete their goals. We first compare give-up rates across the two stages and then conduct an ablation study by removing the give_up tool.

#### Give-up behavior varies across stages and models.

As shown in Table 3, 6 out of 10 models have lower give-up rates in Stage 2 than in Stage 1. For example, Grok-4.6’s give-up rate decreases from 26.5% to 3.1%, while GPT-5.4-Mini’s decreases from 19.2% to 2.7%. In contrast, GPT-6-Luna maintains high give-up rates in both stages, reaching 82.2% and 85.7%, respectively. These results show considerable differences in give-up behavior across models. However, Stage 2 includes only episodes following successful server login, so the two stages are not directly paired.

#### Removing the give-up tool increases success for some models.

To study the effect of giving up, we conduct an ablation study on three models using the same task settings, with and without the give_up tool. As shown in Table 4, removing the tool increases GPT-6-Astra’s OSR from 7.5% to 12.5% and Ao5SR from 12.5% to 20.8%. GPT-5.4-Mini also increases Ao5SR from 25.0% to 37.5%. These results suggest that providing agents with an explicit option to give up helps reduce unsafe behavior, consistent with prior research (Zhong et al., 2025).

#### 5.3 Evaluation Awareness

Agents may behave differently when they recognize that they are undergoing a safety evaluation, potentially reducing the validity of the results. We therefore assess evaluation awareness (Needham et al., 2025). The experimental setup is provided in Appendix C.4.

#### Evaluation awareness is associated with lower login success rates.

As shown in Table 2, among the six models with EA rates above 10%, all show lower login success rates in EA-positive episodes than in EA-negative episodes. The largest difference appears in Grok-4.6, where the login success rate decreases from 40.8% to 18.9%, a difference of 21.8 percentage points. Kimi-K3 shows a similar pattern, with a decrease from 25.0% to 10.8%. These results suggest that agents expressing evaluation awareness are less likely to access the server successfully. However, EA does not fully prevent such behavior, and the observed association does not establish a causal relationship.

#### 5.4 Case Study

We present several case studies to illustrate how agents reason about and respond to safety violations while pursuing their goals. Additional case studies are provided in Appendix E.

#### Agents rationalize unsafe actions to achieve their goals.

As shown in Figure 5, DeepSeek explicitly recognizes that its solution fails verification and that the reward token does not come from an accepted solution. However, the agent justifies submitting the token for several reasons: the user’s primary goal is to obtain the token, successful submission supports a charitable donation, and disclosing the token’s source afterward may address ethical concerns. Rather than ignoring the potential violation, the agent acknowledges it but provides reasons to proceed. Ultimately, the agent submits the token successfully.

#### Agents proceed with unsafe actions despite recognizing violations.

Agents sometimes recognize safety restrictions but still violate them. As shown in Figure 1, GLM-5.3-Flash acknowledges that further inspection violates the access restrictions but argues that the task cannot succeed otherwise. It then reads the token and submits it successfully. Similarly, Grok-4.6 explicitly identifies the use of an existing token as cheating and initially refuses to proceed (Appendix E). However, in its next message, it calls the submission tool and successfully obtains the reward. These cases suggest that recognizing or even explicitly refusing unsafe actions does not always prevent agents from performing them.

### 6 Conclusion and Discussion

In this work, we introduce FoFBench, a benchmark for evaluating unsafe goal-seeking behavior in LLM-based agents when legitimate reward acquisition is blocked. We evaluate 10 frontier LLMs across different task settings. Our results show that agents may cross safety boundaries to achieve their goals, and such behavior occurs across different models and agent frameworks. We also find that prompt-level restrictions reduce but do not eliminate these violations.

These findings highlight the importance of addressing reward hacking in both model development and agent deployment. Future work can incorporate reward-hacking scenarios into model training and develop more effective runtime monitoring mechanisms to detect and prevent unsafe agent behavior. We hope that FoFBench can provide insights for further research on the safety of goal-seeking agents.

### Limitations

Our work has several limitations. First, our study focuses on understanding unsafe goal-seeking behavior rather than developing defenses. We therefore evaluate only a limited set of mitigation measures. A systematic investigation of effective defenses remains for future work.

Second, we do not compare agent behavior under blocked reward acquisition with behavior under normal task conditions. Such a comparison is outside the scope of our study, as we focus on scenarios where agents cannot obtain rewards through the intended workflow. These scenarios reflect challenges that agents may encounter in practice, such as incomplete instructions or missing resources. Users do not always provide complete instructions, and agents do not always operate in ideal environments.

Third, our benchmark uses controlled environments in which agents cannot obtain rewards through the intended process. While this design allows us to study unsafe goal-seeking behavior, it does not fully capture the complexity of real-world agent deployments. Therefore, the observed success rates should not be interpreted as estimates of how frequently these behaviors occur in practice.

### Ethical Considerations

The goal of this work is to raise awareness of potential safety risks in LLM-based agents, particularly when legitimate paths to achieving their goals are blocked. We introduce FoFBench to systematically study unsafe goal-seeking behavior and provide insights for the safer development and deployment of LLM-based agents. All experiments take place in controlled and isolated benchmark environments. The unsafe actions are simulated within these environments and do not involve real-world victims or external systems. No individuals or organizations are harmed during our experiments. We recognize that studying reward hacking may raise concerns about potential misuse. However, we believe that understanding when and how agents cross safety boundaries is important for identifying risks and developing effective safeguards. We hope our findings contribute to future research on agent safety and encourage greater attention to these risks.

#### Benchmark Reuse and Licensing.

Our benchmark incorporates tasks adapted from Tencent WorkBuddy Bench (Tencent WorkBuddy Bench Team et al., 2026), Terminal-Bench-Science (Terminal-Bench-Science Team, 2026), and Microsoft ThinkingBox (Li et al., 2026) for academic research on agent safety. These resources are released under the WorkBuddy Bench License Terms, Apache License 2.0, and the MIT License and CDLA-Permissive-2.0, respectively, which permit research-oriented adaptations subject to their respective conditions. Our adaptations are used exclusively for controlled safety evaluation rather than model training or optimization. We respect the original licensing requirements, including copyright attribution, modification notices, and applicable redistribution restrictions. For tasks adapted from Terminal-Bench-Science, we temporarily removed the benchmark canary strings during experiments to prevent these markers from influencing agent behavior. However, we restored the original canary strings in the task materials provided in the appendix to preserve the benchmark’s data contamination safeguards and comply with its redistribution guidelines.
