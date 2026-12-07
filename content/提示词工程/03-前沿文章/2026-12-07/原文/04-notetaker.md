# 原文存档｜Learning to Learn Experiential Knowledge

> 来源：arXiv（University of Washington / Allen Institute for AI 等）　｜　日期：2026-12-03（arXiv 提交）
> 原文链接：https://arxiv.org/abs/2612.06319
> 说明：本文件为原文存档（arXiv HTML 清洗；行内公式按 alttext 以 $...$ 保留），供与中文译文对照。

---

### Abstract

Language models remain limited at improving across a stream of tasks by learning from experience.
We study experiential knowledge accumulation: converting earlier task trajectories into reusable knowledge in free-form text that improves performance on later tasks.
Although memory harnesses and workflows are effective, they are insufficient alone: models often fail to abstract rules or procedures that are salient for reuse, and instead record task-specific details that do not generalize to future tasks.
We therefore propose to learn the memory update policy from rollout task sequences, using a minimal harness that leaves the model free to decide what to retain.
Our method, NoteTaker, trains a notebook model that rewrites a persistent notebook after each task, in two stages: SFT on teacher-generated notebook updates, followed by RL on short task streams, where each update receives credit only from the rewards of subsequent tasks it can influence.
On 40-task streams from AppWorld, ALFWorld, and MiniGrid, with Qwen3.5-9B solving the tasks, our trained 9B notebook model raises average held-out success from 33.6 to 53.8, outperforming prior memory harnesses paired with the untrained model, as well as several much larger notebook models.
These gains also transfer to held-out tools and environments, to trajectories from other task models, to streams longer than those seen in training, and to other benchmarks in most cases.
Our analysis shows that our causal accumulated reward learns more efficiently than the trajectory-outcome and next-task rewards used in prior work, since knowledge often pays off several tasks later.

††footnotetext:

NoteTaker project repo: https://github.com/chentong0/notetaker

Figure 1: Experiential knowledge accumulation over a task stream.
(A) The minimal memory harness used in this study. Before each task, the task model reads a persistent notebook; afterward, the notebook model rewrites the notebook based on the trajectory and reward.
(B) A typical failure mode: the notebook model summarizes individual tasks instead of distilling generalizable rules that transfer to future tasks.
(C) This work focuses on improving the notebook model. We report test success averaged over the three benchmarks, with Qwen3.5-9B as the task model.

### 1 Introduction

Language model agents can solve individual tasks, but they remain far behind humans at improving across a stream of tasks by learning from experience. (Wang et al., 2025a).
We study experiential knowledge accumulation: converting earlier task trajectories into reusable, free-form textual knowledge that improves performance on later tasks.
A simple and widely used form of such knowledge is a persistent in-context notebook that a model reads before each task and rewrites after it (Figure 1(A)), so the knowledge is accumulated in token space rather than in model weights.

Prior work builds memory harnesses around prompted models, with hand-designed rules for what to extract from a trajectory, how to represent it, and when to update it (Zhao et al., 2024; Suzgun et al., 2026; Zhang et al., 2026d).
We find that such harnesses are bounded by the capability of the model that writes the notebook (Figure 1(C)).
The bottleneck is therefore the notebook model’s ability to abstract reusable knowledge, such as general rules and procedures, from trajectories rather than summarize task-specific details (Figure 1(B)).

Training this capability is difficult for two reasons.
First, the value of a notebook update is revealed only through later tasks, whereas assigning credit from a single outcome reward to each notebook update remains difficult (Sutton, 1984; Pignatelli et al., 2024; Feng et al., 2025).
Second, streams can be very long at deployment, which makes full-stream RL rollouts prohibitively expensive (Fu et al., 2025; Lu et al., 2026).
We propose NoteTaker, which trains the notebook model while keeping the task model frozen, so that gains come from better notebook updates and the trained notebook model can serve other task models.
NoteTaker first applies SFT on teacher-generated notebook updates to teach basic behaviors for abstracting and organizing experience.
It then applies RL on short task-stream segments, which avoids full-stream rollouts, and credits each update only with the rewards of the subsequent tasks it can influence, which addresses delayed credit.

We evaluate NoteTaker on three benchmarks that require different forms of reusable knowledge, namely API usage in AppWorld (Trivedi et al., 2024), household procedures in ALFWorld (Shridhar et al., 2021), and navigation strategies in MiniGrid (Chevalier-Boisvert et al., 2023), with size-matched Qwen3.5-4B and 9B task and notebook models.
With the same minimal harness and the Qwen3.5-9B task model, the trained notebook model raises average held-out success from 33.6 to 53.8, above GPT-5.6-Sol (51.4) and approaching Fable-5.1 (61.7) as notebook models (Figure 1(C)).
On AppWorld, it reaches 34.0 on Test-Normal and 25.8 on Test-Challenge, whose applications and APIs are absent from training, compared with 23.0 on Test-Challenge for Fable-5.1.
RL improves over SFT in every held-out setting, and crediting each update with the rewards of subsequent tasks outperforms a trajectory-level outcome reward.
Although RL uses eight-task segments with a single task model, the trained notebook model remains effective over 40-task streams, transfers to other task models, and in most cases also improves on benchmarks it was not trained on.

In summary, our contributions are:

•

We show that memory harnesses are bounded by the notebook model: weak models can use high-quality notebooks but cannot write them, and harness design alone does not close this gap.

•

We propose NoteTaker, which trains a notebook model with teacher SFT followed by RL on short task-stream segments with causal credit assignment, improving over SFT across three benchmarks and two model sizes.

•

We demonstrate generalization beyond the training conditions: from short to long streams, from training tasks to held-out tasks and applications, to other task models, and across benchmarks.

More broadly, our workflow provides a foundation for training agents that operate over task streams to learn from prior experience, including settings with alternative knowledge representations or jointly trained task models.

### 2 Related Work

### Continual Learning Agents.

Continual learning traditionally studies how models improve over sequences of tasks through parameter updates while retaining previously acquired capabilities (Parisi et al., 2019; Kirkpatrick et al., 2017; Luo et al., 2025).
Recent work extends this objective to language-model agents and evaluates whether experience from earlier tasks improves performance on later tasks (Wu et al., 2024; Zheng et al., 2025; Shu et al., 2026; Asawa et al., 2026).
We study the same cross-task objective, but accumulate experience in token space rather than modifying model parameters (Zweiger et al., 2025) during a task stream.
The model weights remain fixed within each task stream while task trajectories are converted into textual knowledge carried across tasks in a persistent notebook.

### External Memory and Context Engineering.

Prior work enables agents to carry information across interactions through two broad mechanisms.
External-memory systems store structured records in databases and provide operations for adding, updating, deleting, and retrieving them (Park et al., 2023; Packer et al., 2023; Xu et al., 2025; Chhikara et al., 2025); CoALA frames such memory modules conceptually (Sumers et al., 2024), and long-term memory benchmarks evaluate them (Maharana et al., 2024; Wu et al., 2025).
Context-engineering systems instead encode experience as textual artifacts, including verbal feedback, skills, workflows, playbooks, guidelines, manuals, and persistent documents (Shinn et al., 2023; Wang et al., 2024; Majumder et al., 2024; Zhao et al., 2024; Wang et al., 2025c; Fu et al., 2024; Chen et al., 2024; Fang et al., 2026; Suzgun et al., 2026; Zhang et al., 2026d).
Even when revision is automated, the memory representation and update interface are generally specified through prompts, fixed operation vocabularies, or hand-designed retention rules (Kang et al., 2026; Chhikara et al., 2025; Zhang et al., 2026d; Zhou et al., 2026a), and even frameworks that evolve the memory architecture itself rely on LLM-driven redesign rather than training (Zhang et al., 2026b).
Moreover, repeatedly rewriting a textual memory with an untrained LLM can make it less useful over time (Zhang et al., 2026a).
Different from these methods, we train models over task streams to abstract experience into reusable knowledge and learn the update policy directly from downstream task performance.

### Reinforcement Learning for External Memory.

RL has been used to replace hand-written memory-update rules, but most prior work optimizes memory within a single task, either by updating external records for downstream question answering (Yan et al., 2026; Wang et al., 2025b; Yu et al., 2026b; Huo et al., 2026; Zhang et al., 2026c) or by rewriting context before the task produces its final outcome (Yu et al., 2026a; Zhou et al., 2026b; Zhang et al., 2026e; Li et al., 2026a; Yi et al., 2026; Lu et al., 2026; Li et al., 2026b).
More closely related, several methods train memory update models over task streams but differ in how they assign task rewards to memory updates.
Some broadcast a single outcome reward to every update (Ouyang et al., 2026), while others credit an update using only the next task (Cai et al., 2026) or a selected pair of tasks (Wang et al., 2026).
MemoPilot (Cai et al., 2026) trains a memory writer for a frozen reader in repeated games against a fixed opponent, where an update can pay off in the next game. In our task streams, knowledge often pays off several tasks later, and next-task credit underperforms crediting all later tasks (Section A.3).
The closest work is the concurrent CoD framework (Chen et al., 2026), which focuses on RL training for long-lifecycle agents.
Our focus is complementary: we treat experiential knowledge accumulation as a distinct learning problem, freezing the task model and training a separate notebook model.
This separation attributes performance gains to the notebook rather than to improved task solving, and we show that the learned update policy generalizes to trajectories from other task models.

### 3 Method: NoteTaker

### 3.1 Task Formulation

We study how experiential knowledge accumulates over long streams of tasks. Our goal is a notebook model that converts task trajectories into reusable knowledge, so that task models perform better on future tasks.
A task stream is a sequence of $n$ tasks $(t^\{(0)\},ldots,t^\{(n-1)\})$ that share reusable information. For task $k$ , a task model interacts with an environment and produces a trajectory $tau^\{(k)\}=(o^\{(k)\}_\{1\},a^\{(k)\}_\{1\},ldots,a^\{(k)\}_\{H_\{k\}\},o^\{(k)\}_\{H_\{k\}+1\})$ and reward $r^\{(k)\}$ .
We treat post-task feedback as part of the terminal environment observation $o^\{(k)\}_\{H_\{k\}+1\}$ and hence as part of $tau^\{(k)\}$ . Section C.1 describes the feedback for each benchmark, and Section A.4 evaluates success/failure-only feedback.
Although each task can be solved independently, our objective is to use experience from earlier tasks to improve performance on later ones.

A persistent text notebook carries information across tasks. Before task $k$ , the frozen task model reads notebook $m^\{(k)\}$ , starting from an empty $m^\{(0)\}$ . After task $k$ ends, the notebook model produces the complete revised notebook for the next task:

$hat\{m\}^\{(k+1)\}simpi_\{theta\}(cdotmid m^\{(k)\},tau^\{(k)\}),qquad m^\{(k+1)\}=mathcal\{C\}(hat\{m\}^\{(k+1)\}).$

(1)

The transition $mathcal\{C\}$ enforces the fixed notebook budget. Because $m^\{(k+1)\}$ is written after $r^\{(k)\}$ is observed, it can affect only task $k+1$ and later tasks. The notebook is the only communication channel between tasks, and we train only $pi_\{theta\}$ while keeping the task model frozen. Figure 1 illustrates this causal boundary.

### 3.2 Teacher Supervision for Initialization

Small base models often struggle to turn raw task trajectories into reusable notebook content. We therefore initialize the notebook model with supervised examples from a stronger teacher, following the standard supervised cold-start stage before group-relative RL (Guo et al., 2025). We collect task-model trajectories on training task streams. After each task, the teacher maps the previous notebook and completed trajectory to a revised notebook. Each such rewrite provides a supervised example for the student notebook model, and the resulting checkpoint initializes RL. Without this initialization, most rollout groups provide no learning signal at the start of RL (Figure 5). Section B gives the teacher, data, and optimization details.

### 3.3 Short-Stream RL with Causal Credit

Our goal is to maximize the frozen task model’s average reward over a long task stream. Direct optimization requires expensive full-stream rollouts, so NoteTaker instead trains on short segments. Each training group begins with an empty notebook and an ordered sequence of $K+1$ tasks $(t^\{(0)\},ldots,t^\{(K)\})$ . We sample $G$ independent rollouts that share this initial notebook and task sequence. In rollout $g$ , the task model first solves $t^\{(0)\}$ and produces $tau_\{g\}^\{(0)\}$ . At each position $k=1,ldots,K$ , the notebook model rewrites the notebook from $(m_\{g\}^\{(k-1)\},tau_\{g\}^\{(k-1)\})$ , after which the task model completes $t^\{(k)\}$ and receives reward $r_\{g\}^\{(k)\}$ . Thus, each rollout contains $K$ notebook updates and the $K$ downstream rewards that can evaluate them. Sharing the task sequence aligns rewards by position, while independent sampling produces different notebooks and outcomes.

Figure 2: NoteTaker trains a notebook model on short segments of task streams (B) for deployment on long task streams (A). Each notebook update receives credit only from rewards on tasks it can influence, shown here for $m_\{2\}$ .

### Position-Matched Causal Advantages

A trajectory-level estimator averages the rewards in a rollout and assigns the same return to every notebook update. Instead, we compare rewards across rollouts at the same task position and propagate only causally subsequent rewards to each update. Specifically, we compute a position-matched leave-one-out residual (Ahmadian et al., 2024) and its causal suffix return:

$tilde\{r\}_\{g\}^\{(k)\}=r_\{g\}^\{(k)\}-frac\{1\}\{G-1\}sum_\{hneq g\}r_\{h\}^\{(k)\},qquad R_\{g\}^\{(k)\}=sum_\{ell=k\}^\{K\}tilde\{r\}_\{g\}^\{(ell)\}.$

(2)

Position matching controls for differences in task difficulty, and the suffix ensures that an update receives credit only from rewards it could influence. This adapts the inner-group estimator of Feng et al. (2025) by using position within the task stream as the shared anchor, so the free-form notebook states need not repeat.

Let $sigma_\{R\}$ denote the pooled standard deviation of $R_\{g\}^\{(k)\}$ across all rollouts and task positions, computed with divisor $K(G-1)$ . A single shared normalizer preserves the relative magnitude of returns across positions. Let $x_\{g\}^\{(k)\}=(m_\{g\}^\{(k-1)\},tau_\{g\}^\{(k-1)\})$ be the notebook-model input, $y_\{g,t\}^\{(k)\}$ its $t$ -th output token, and $T_\{g\}^\{(k)\}$ its output length. We define the normalized advantage and token-level importance ratio together:

$A_\{g\}^\{(k)\}=frac\{R_\{g\}^\{(k)\}\}\{sigma_\{R\}+epsilon\},qquadrho_\{g,t\}^\{(k)\}(theta)=frac\{pi_\{theta\}(y_\{g,t\}^\{(k)\}mid x_\{g\}^\{(k)\},y_\{g,

(3)

We optimize the notebook model with the following clipped group-relative policy objective (Schulman et al., 2017; Shao et al., 2024):

$mathcal\{J\}(theta)=frac\{1\}\{N\}sum_\{g=1\}^\{G\}sum_\{k=1\}^\{K\}sum_\{t=1\}^\{T_\{g\}^\{(k)\}\}minleft(rho_\{g,t\}^\{(k)\}(theta)A_\{g\}^\{(k)\},operatorname\{clip\}left(rho_\{g,t\}^\{(k)\}(theta),1-epsilon_\{mathrm\{clip\}\},1+epsilon_\{mathrm\{clip\}\}right)A_\{g\}^\{(k)\}right),$

(4)

where $N=sum_\{g,k\}T_\{g\}^\{(k)\}$ and $epsilon_\{mathrm\{clip\}\}$ is the clipping threshold. The same update-level advantage $A_\{g\}^\{(k)\}$ is assigned to every token in a notebook update, so no learned value model is required.

### 4 Experimental Setup

### 4.1 Datasets and Evaluation Pipeline

We evaluate three types of agentic tasks: tool use in AppWorld (Trivedi et al., 2024), embodied household instruction following in ALFWorld (Shridhar et al., 2021), and grid-world navigation and control in MiniGrid (Chevalier-Boisvert et al., 2019; Chevalier-Boisvert et al., 2023). Although each task can be solved independently, tasks within a stream share environment rules, compositional skills, and planning strategies that can be reused across tasks.

For each benchmark, we construct task streams with 40 tasks for evaluation. We illustrate two types of generalization. First, we use the same tasks as training but different order, named as Train. Second, we use a different set of tasks from the test split of each of the benchmark (which typically contains different set of tools and environment), named as Test.
In AppWorld, Test (N) contains same applications and APIs but different tasks (normal), whereas Test (C) introduces unseen applications and more complex multi-application tasks (challenge).

The task model interacts with the environment over multiple turns, after which the notebook model read the whole task history and rewrite the notebook.
The task model and notebook model can be same model or different models. This design aims to give flexibility on model selection and to study the gain from improving memory component alone.
Every stream starts with an empty notebook and follows a fixed task order. We score each task by binary success and report the mean across the stream.

### 4.2 Baselines

We evaluate our method under two different settings.
First, we compare our method with those prompting method with model fixed.
As a starting point, we evaluate each task standalone without a notebook, denoted No Memory.
To compare memory harnesses, we run Agent Working Memory (AWM) (Wang et al., 2025c), ReasoningBank (Ouyang et al., 2025), and Agentic Context Engineering (ACE) (Zhang et al., 2026d) with the Qwen3.5-4B and Qwen3.5-9B model.
We include the prompt we used in our method, named it as Minimal as it is only a single prompt with no explicit instruction of what to abstract from trajectory.

Secondly, we evaluate two proprietary notebook models, GPT-5.6-Sol and Fable-5.1.
We also evaluate an open-weight model, Kimi-K2.6, which also serves as the teacher in our training.

### 4.3 Training Details

For each benchmark (Appworld, ALFWorld, MiniGrid), and model size (4B and 9B), we train a separate notebook model initialized from either Qwen3.5-4B or Qwen3.5-9B.
The task models remain frozen.
We first supervise finetune each notebook model using Kimi-K2.6. We then apply NoteTaker’s RL stage using segments of $K=8$ notebook updates. Every stream in RL rollout starts from an empty notebook. More training details about optimization and inference settings are provided in Section B.

Table 1:
Memory harnesses are bounded by the capability of the notebook model.
Task success rate (%) on training and held-out task streams.
The last row keeps our minimal harness and replaces the notebook model with our fine-tuned NoteTaker model.
For AppWorld, N and C denote Test-Normal and Test-Challenge.
The Average columns average the per-benchmark scores, first averaging the two AppWorld test splits.

AppWorld
ALFWorld
MiniGrid
Average

Memory harness
Notebook model
Train
Test (N)
Test (C)
Train
Test
Train
Test
Train
Test

Qwen3.5-4B

No memory
–
0.0
0.0
0.0
68.1
40.7
30.2
19.1
32.8
19.9

AWM
Qwen3.5-4B
0.0
0.0
0.0
76.2
47.4
31.5
18.6
35.9
22.0

ReasoningBank
Qwen3.5-4B
0.0
0.0
0.0
69.4
47.5
29.4
15.6
32.9
21.0

ACE
Qwen3.5-4B
0.5
0.0
0.0
75.8
42.6
36.6
20.3
37.7
21.0

Minimal
Qwen3.5-4B
0.0
0.0
0.2
81.2
56.2
38.0
28.8
39.8
28.4

Minimal
+ NoteTaker
34.0
22.5
11.5
90.6
82.4
55.5
40.9
60.0
46.8

Qwen3.5-9B

No memory
–
0.8
1.0
0.2
88.1
50.7
47.1
34.9
45.3
28.7

AWM
Qwen3.5-9B
0.5
0.8
0.2
91.9
68.8
44.2
27.0
45.5
32.1

ReasoningBank
Qwen3.5-9B
0.2
0.5
0.0
89.4
67.1
49.8
42.2
46.5
36.5

ACE
Qwen3.5-9B
2.8
2.2
0.8
86.0
62.8
48.8
39.3
45.9
34.5

Minimal
Qwen3.5-9B
0.0
3.2
0.0
90.6
65.6
48.0
33.6
46.2
33.6

Minimal
+ NoteTaker
41.0
34.0
25.8
95.0
87.6
59.8
44.0
65.3
53.8

### 5 Results

### 5.1 Learning Memory Update Policy over Manual Designed Rules

### Memory Harnesses are Bounded by the Capability of the Notebook Model

Table 1 fixes the notebook model to the Qwen3.5 base models and varies only the memory harness.
We find all the memory harnesses are helpful on the average task reward, improving the average test score by +1.1 to +8.5 on 4B and +3.4 to +7.8 on 9B.
However, we find those prior memory harneses, Agent Workflow Memory (AWM), ReasoningBank, and Agentic Context Engineering (ACE) stay close to zero on every AppWorld split.
Also, we fine the performance of minimal harness used in our method is also weak on the base model.
This observation motivate us to train the model to improve the memory update capability.

### Learning memory update rules outperforms memory harness baselines.

Those prior harness typically include some human-designed rules for memory updates, such as some human design aspects to extract, identify whether each item is helpful or not. We also provide some exemplar in the instruction.
While our work aim to learn those update rules by model itself from the signal from the later task in the stream.

As shown in Table 1, NoteTaker outperforms all baselines for model sizes on every task split.
These results suggest that learning an update policy over task streams provides benefits beyond careful context design.

### 5.2 NoteTaker Enables Models to Accumulate Experiential Knowledge

### Small models can use experiential knowledge but struggle to produce it.

Table 1 and Table 2 reveal a substantial gap between the task model’s ability to use experiential knowledge and the notebook model’s ability to produce it.
With the same Qwen3.5-9B task model, solving tasks without a notebook yields success rates of 1.0 on AppWorld Test-Normal and 0.2 on Test-Challenge.
Using the base Qwen3.5-9B as the notebook model provides little benefit, reaching 3.2 and 0.0, whereas replacing it with Fable-5.1 raises performance to 36.5 and 23.0.
The task model can therefore exploit high-quality experiential knowledge, even when its untrained counterpart cannot reliably extract that knowledge from previous trajectories.

### NoteTaker substantially improves trained notebook models.

Supervised initialization with Kimi-K2.6 raises the 9B notebook model from 3.2 to 19.5 on Test-Normal and from 0.0 to 2.2 on Test-Challenge, but leaves substantial room for improvement.
Adding NoteTaker’s RL stage improves every held-out result over SFT by +5.3 to +23.6 and produces the strongest trained Qwen notebook model in every evaluation setting.
On AppWorld, the 9B model reaches 34.0 on Test-Normal and 25.8 on Test-Challenge, approaching Fable-5.1 on Test-Normal and exceeding it on Test-Challenge.
The same improvement over SFT appears for both model sizes on ALFWorld and MiniGrid, showing that the benefit is not specific to tool-use tasks.
Relative to Fable-5.1, training narrows the gap in average held-out success from 24.2 to 5.8 for the 4B notebook model and from 28.1 to 7.9 for the 9B notebook model, and NoteTaker exceeds GPT-5.6-Sol and its Kimi-K2.6 teacher at both sizes (Table 2).

Table 2:
NoteTaker enables models to accumulate experiential knowledge.
Task success rate (%) on training and held-out task streams. All rows use our minimal notebook harness and vary only the notebook model.
For AppWorld, N and C denote Test-Normal and Test-Challenge.
The Average columns average the per-benchmark scores, first averaging the two AppWorld test splits.

AppWorld
ALFWorld
MiniGrid
Average

Notebook model
Train
Test (N)
Test (C)
Train
Test
Train
Test
Train
Test

Qwen3.5-4B

GPT-5.6-Sol
24.2
18.0
10.8
90.6
78.1
54.5
34.5
56.5
42.3

Fable-5.1
28.2
18.5
16.8
95.6
90.9
64.2
49.4
62.7
52.6

Kimi-K2.6 (SFT teacher)
13.8
9.2
8.5
83.9
79.6
82.2
31.5
60.0
40.0

Qwen3.5-4B
0.0
0.0
0.2
81.2
56.2
38.0
28.8
39.8
28.4

+ SFT
15.2
5.2
4.5
87.5
77.1
42.9
30.1
48.6
37.4

+ SFT + RL (NoteTaker)
34.0
22.5
11.5
90.6
82.4
55.5
40.9
60.0
46.8

Qwen3.5-9B

GPT-5.6-Sol
34.2
24.2
19.5
91.9
85.3
61.2
47.0
62.5
51.4

Fable-5.1
45.2
36.5
23.0
96.9
95.7
71.0
59.5
71.0
61.7

Kimi-K2.6 (SFT teacher)
33.2
24.8
10.2
88.9
64.4
90.5
68.5
70.9
50.1

Qwen3.5-9B
0.0
3.2
0.0
90.6
65.6
48.0
33.6
46.2
33.6

+ SFT
13.8
19.5
2.2
94.4
79.4
51.0
36.1
53.1
42.1

+ SFT + RL (NoteTaker)
41.0
34.0
25.8
95.0
87.6
59.8
44.0
65.3
53.8

### 5.3 Notebook Models Generalize Beyond Training Conditions

### The notebook model transfers to other task models.

Each notebook model is trained with a single frozen, size-matched task model. Figure 3(b) shows that its improvement over SFT persists when it instead processes trajectories produced by the larger Qwen3.5-27B task model: success increases from 38.9 to 47.7 for the 4B notebook model and from 42.9 to 56.6 for the 9B notebook model. This transfer indicates that NoteTaker learns to extract reusable experiential knowledge rather than adapting only to the trajectory style of its training task model.
In most cases, a notebook model trained on one benchmark also improves over the untrained base model on the other two benchmarks (Figure 3(a)).

### the learned policy shows some transferability as well.

Figure 3(a) evaluate the notebook model on all of the three datasets. We train the notebook model with SFT or SFT+RL on one of the three datasets (shown in x axis). We find that the seen cases have a clear improvement as we shown in Table 2. However, we find that training on other datasets can also bring benefits as well. for example, on ALFWorld, we find the SFT on AppWorld or MiniGrid also bring imporvement of +2.9 to +4.4, and doing RL on those datasets bring a total improvement of +7.6 to +9.7. This showing our training not only memorize one dataset but can learn generalizable rules. We speculate training on more diverse datasets in the training can bring better generalization and leave as future work.

Figure 3:
NoteTaker notebook models generalize beyond their RL training conditions.
(a) Task success rate of 9B notebook models trained on each benchmark and evaluated on all three, with the 9B task model. Shading marks the training benchmark.
(b) On AppWorld, task success rate of the 4B and 9B notebook models with each task model, one subfigure per task model.
Shading marks the task model each notebook model was trained with, and Base is the untrained notebook model.

### 6 Analysis

We next analyze how credit assignment and rollout length affect RL and how different notebook models organize retained experiential knowledge.

### 6.1 Effects of Credit Assignment and Rollout Length

### Causal accumulated rewards improve credit assignment.

We compare the causal accumulated reward used in NoteTaker with two baselines: a trajectory-level outcome reward and a next-task reward (Cai et al., 2026).
Recall that each group contains $G$ rollouts, and $r_\{g\}^\{(ell)\}$ denotes the reward of rollout $g$ at task position $ell$ .
Let $tilde\{r\}_\{g\}^\{(ell)\}=r_\{g\}^\{(ell)\}-frac\{1\}\{G-1\}sum_\{hneq g\}r_\{h\}^\{(ell)\}$ be this reward minus the mean reward of the other rollouts at the same position.
Let $bar\{r\}_\{g\}$ be the mean reward of rollout $g$ over its tasks, and let $bar\{r\}=frac\{1\}\{G\}sum_\{h\}bar\{r\}_\{h\}$ be the mean over all rollouts in the group.
For the notebook update at position $k$ , the trajectory-level outcome reward is $bar\{r\}_\{g\}-bar\{r\}$ , the next-task reward is $tilde\{r\}_\{g\}^\{(k)\}$ , and our causal accumulated reward is $sum_\{ellgeq k\}tilde\{r\}_\{g\}^\{(ell)\}$ .
All three methods compute the advantage from these quantities, with no further discounting or accumulation.
Figure 4(a) shows that the three methods perform similarly early in training but diverge at later checkpoints for both model sizes.
Compared with the outcome reward, the causal accumulated reward improves performance from 12.3 to 14.5 for the 4B model and from 20.8 to 24.6 for the 9B model.
The outcome reward credits each notebook update with rewards from earlier tasks, which that update could not have affected.
The causal accumulated reward also outperforms the next-task reward.
We speculate that knowledge written to the notebook for one task is often reused several tasks later in the stream.
An accumulated reward captures these longer-range dependencies, while the next-task reward does not.

### Rollout length presents a tradeoff.

We study how does the number of tasks in the streams used in the RL training influence the resulting model.
We next vary the number of consecutive notebook updates in each AppWorld training rollout, using $Kin\{4,8,16\}$ , and keep the compute matched (i.e., the number of rollouts).
Figure 4(b) shows that training with $K=16$ progresses more slowly than with the shorter horizons.
We see two likely reasons.
First, under a fixed compute budget, longer streams yield fewer gradient updates.
Second, the averaged reward includes many later steps where the notebook has already saturated, which dilutes the signal for improving the notebook right away.
We do not expect any single $K$ to be optimal.
A smaller $K$ lowers the cost of sequential rollouts, but it may miss longer-horizon effects and estimates notebook quality from too few downstream rewards.
A larger $K$ gives a longer evaluation horizon, but it makes data collection more sequential and refreshes the policy less often.

(a) Credit assignment

(b) Rollout length $K$

Figure 4:
Credit assignment and rollout length affect RL effectiveness on AppWorld.
(a) Training stream success and held-out task success rate during training with causal accumulated rewards, a trajectory-level outcome reward, or next-task credit, for the first training seed.
(b) Held-out task success rate for rollout lengths $Kin\{4,8,16\}$ at matched numbers of sampled training tasks.
Training curves are smoothed, and dots on the held-out curves mark evaluated checkpoints.

### 6.2 SFT Initialization Makes RL More Effective

We find that SFT is an effective way to teach memory-update behaviors and provides a strong cold start for RL.
To test this, we run RL on AppWorld directly from the base model, skipping the SFT stage.
As Figure 5(a) shows, without SFT the stream outcome reward stays close to zero, and a large share of rollout groups have no reward variance (i.e., at a given stream position, every rollout either succeeds or fails).
These groups give no learning signal, so training is slow, and the base-initialized run stays behind the SFT-initialized run for the entire compute budget.
Figure 5(b) reports held-out test performance.
RL improves performance from both starting points, but the SFT-initialized run reaches higher success than the run that starts from the base model.

(a) Training signal

(b) Held-out success

Figure 5:
SFT initialization makes RL effective.
(a) Training stream success and the share of rollout groups in which every rollout receives the same reward (zero-gradient groups) during RL that starts from the SFT checkpoint or directly from the base model, with otherwise identical settings.
(b) Held-out AppWorld task success at RL checkpoints, starting from step 0.

### 6.3 What Knowledge Do Notebook Models Retain?

### A taxonomy of knowledge organization.

We manually check the final notebooks from five notebook models (Base, SFT, SFT+RL, GPT-5.6-Sol, and Fable-5.1) on ten task streams from the test split from each of AppWorld, MiniGrid, and ALFWorld, holding the Qwen3.5-9B task model fixed.
We define five categories that describe how notebooks organize retained experiential knowledge (see Figure 6).
A task-specific record stores information about one task without generalizing it to other tasks.
An environment hypothesis stores an observation or guess about the environment that may apply across tasks but does not tell the agent which actions to take.
Rule-based guidance stores general instructions about which actions the agent should take or avoid.
Procedure-based guidance stores an action sequence, high-level plan, or reusable template for completing a task.
Case-grounded guidance stores previous task examples alongside guidance so the agent can reuse earlier behavior or judge how reliable the guidance is.
Each notebook receives every applicable category tag rather than being forced into a single category.

### Different notebook models favor different forms of organization.

Across the 30 notebooks per model, GPT-5.6-Sol almost always writes rule-based (30/30) and procedure-based guidance (28/30) but never case-grounded guidance (0/30).
Fable-5.1, in contrast, consistently writes case-grounded (30/30) and procedure-based guidance (30/30) but includes rule-based guidance less often (12/30).
Thus, even strong models differ markedly in how they organize experiential knowledge.
Compared with SFT alone on the same task orders, SFT+RL increases the presence of procedure-based guidance from 19/30 to 27/30 and rule-based guidance from 26/30 to 29/30, while case-grounded guidance remains absent (0/30).
This suggests that RL rarely introduces new forms of organization. Instead, it strengthens existing forms that better serve future tasks.
Section D shows example notebooks from the five notebook models on the three benchmarks.

Figure 6:
Five categories for organizing retained experiential knowledge.
Each card shows a verbatim notebook excerpt illustrating one category.
Categories can co-occur within a notebook and are not specific to any notebook model or benchmark.

### 7 Conclusion

We establish experiential-knowledge accumulation as a distinct, trainable capability by freezing the task model and training only the notebook model.
Small models can use strong notebooks but do not reliably create them without explicit training: NoteTaker combines SFT for reusable abstraction with RL for downstream utility, closing much of the gap to larger frontier models.
Its update policies, trained on eight-task continuations, remain effective over 40-task streams and transfer to other task models.
These results show that effective experiential learning depends not only on scale, but on learning what knowledge to retain.

Training a separate notebook model isolates knowledge abstraction from task solving and allows the trained model to serve other task models.
Future work includes a unified model that both solves tasks and maintains its notebook, joint training of the task and notebook models, joint training across benchmarks, which the partial cross-benchmark transfer suggests is promising, and other teachers for initialization.

### Acknowledgment

We thank Rulin Shao, Zhiyuan Zeng, Hamish Ivison, Dean Light, Tianhua Tao, Victoria Graf, and Yijia Xiao, Mickel Liu, Jacqueline He, and Oscar Yinn for valuable discussions throughout the project. We are grateful to Pang Wei Koh for insightful feedback on this work, and to Xinran Zhao and Sherry Tongshuang Wu for their suggestions on the visualization and representation.
