# 原文存档｜ReBranch: Self-Evolving Agents through Retrospective Branching

> 来源：arXiv 2612.01870　｜　日期：2026-12-01
> 原文链接：https://arxiv.org/abs/2612.01870
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract.

Failed interactions can reveal evidence for revisiting earlier decisions, yet a terminal reward does not specify where to intervene or what action to try. We introduce ReBranch, which turns the agent’s failures into revision tasks: given a completed history, the policy proposes a revision position and a replacement action. Retrospective branching evaluates each proposal through independent execution using the original task reward. Direct trajectories and revision proposals jointly train one policy; branch rewards update proposal tokens, with evaluation continuations excluded from revision loss. The updated policy collects fresh experience and supplies new failures, forming an online self-evolution loop without additional correction annotations during RL. Across WebShop, ALFWorld, and ScienceWorld, ReBranch with Qwen3-4B achieves average success rates of 78.1% under direct execution and 88.3% with one revision, exceeding GRPO by 1.7 and 8.7 percentage points, respectively. The larger advantage appears with revision, which reaches 90.6% success on WebShop and 74.3% on ScienceWorld. On 200 fixed failures, controlled interventions show that concrete replacement actions improve recovery beyond rerunning execution at the same positions. Online feedback analysis shows additional reward contrasts from failed experience; fixed-pool analysis identifies repeatable recoveries, persistent failures, and score regressions.

#### Keywords:

### 1. Introduction

Large language models (LLMs) enable agents to pursue goals through actions and observations (Yao et al., 2023; Zhou et al., 2024b). In interactive tasks, an agent acts before it can fully judge a decision’s consequences. Later observations can expose unsuitable choices or unmet prerequisites, making unsuccessful attempts useful experience for learning. An unsuccessful trajectory may contain useful discoveries as well as mistakes: it can reveal which product lacks a required attribute, which experiment distinguishes competing hypotheses, or where a needed object is located. Learning to use these discoveries is particularly valuable when reaching them requires substantial interaction.

This creates an information gap between acting and reviewing. At execution time, the policy sees a partial history; after failure, it can use later observations to reconsider earlier decisions. Such evidence matters in Web interaction, where navigation reveals information distributed across pages and interface states (Yao et al., 2022; Zhou et al., 2024a; He et al., 2024). Figure 1 illustrates the opportunity: a failed attempt can provide evidence for a better-informed decision at an earlier point.

Figure 1. Learning to revisit earlier decisions.
A failed attempt can reveal evidence unavailable at an earlier choice. ReBranch learns where and what to revise, using branch outcomes as feedback. The updated policy collects fresh experience for subsequent learning.A conceptual motivation illustration. An earlier decision precedes later observations and a failed outcome. A prominent backward arrow links the later evidence to that earlier choice. A reviewing agent considers two coupled questions: where to revisit and what to try. Execution feedback trains that revision proposal and supports a policy update, followed by fresh experience. Outcome symbols are schematic; the new experience carries no guaranteed success.

Agents reuse experience through reflection and memory (Shinn et al., 2023; Zhao et al., 2023b), refinement and self-training (Madaan et al., 2023; Qu et al., 2024; Kumar et al., 2024; Aksitov et al., 2024; Putta et al., 2024), and reinforcement learning (RL) (Zhou et al., 2024c; Feng et al., 2025b). We ask: where should the agent revisit, and what action should it try there? A terminal reward supplies neither correction target. The two decisions are coupled: revisiting an earlier position creates more room to change the outcome but discards more progress, while a later intervention preserves work yet may leave an earlier mistake unresolved. A plausible correction can also fail when followed by further interaction. Proposals must therefore specify both decisions and be evaluated through subsequent execution.

We introduce ReBranch, which turns failed interactions into revision tasks learned alongside direct execution. Given a completed failed history, the policy outputs a revision position and one replacement action. This retrospective revision uses later evidence to propose a concrete change that can be tested in the environment. In the WebShop example, discovering that a product lacks the requested size motivates revisiting the product selection rather than continuing to change its color. The failed history supplies the evidence, and the position–action answer identifies how to act on it.

Retrospective branching connects these decisions to execution feedback. For each proposal, the evaluator restores the selected prefix, executes the replacement, and generates a continuation within the original action horizon. Each candidate has its own restored state, and the original task reward scores its resulting branch. The ReBranch harness inserts the model-selected action; the continuation sees only the restored prefix and new observations. Branch reward trains the proposal tokens, with continuation tokens excluded from revision loss. Multiple proposals to the same failed history can produce different outcomes, including when the source direct rollouts all fail. The agent can thus learn from a comparison among executable alternatives without additional annotations of correction positions or replacement actions during online RL.

One shared policy learns direct execution and revision through group-relative policy optimization (Shao et al., 2024). Within each iteration, it collects direct interactions, constructs revision tasks from their failures, and combines the two tasks’ feedback in one update. The updated policy then collects fresh interactions. As its behavior changes, new failures supply the next revision contexts, keeping these additional learning tasks tied to the difficulties the policy currently encounters. We use self-evolution for this online loop of self-generated experience, executable revision, and shared policy updates. Acting uses the available prefix, and reviewing uses the completed attempt; both capabilities are learned within the same policy.

We evaluate Qwen3-4B on WebShop, ALFWorld, and ScienceWorld, covering Web shopping, household instruction following, and scientific experimentation. WebShop supplies Web interactions for both training and evaluation. We measure direct execution and execution with one revision. This distinguishes the resulting policy’s initial task performance from the additional benefit of revising a failure. One revision adds 7.0 percentage points (pp) on WebShop and 23.7 pp on ScienceWorld; ALFWorld already reaches 100.0% direct success. A controlled study on 200 fixed failures holds the source histories and executor constant, showing that concrete replacement actions improve recovery beyond rerunning execution at the same positions. We also report online task and branch feedback as the failure distribution evolves; fixed-pool controls provide complementary comparisons on identical source histories.

This links learning from failure to decisions that can be executed and evaluated. Our contributions are threefold.

(1) Executable revision as a learning task. We formulate retrospective revision as jointly selecting a position and a replacement action from a completed failed history, turning later observations into evidence for an earlier intervention.

(2) Branch evaluation and shared online learning. We build the ReBranch harness to evaluate proposals through independent execution and train one policy on direct trajectories and proposal-only revision credit, with fresh failures supplying new revision tasks.

(3) Performance and mechanism evidence. We achieve 78.1% average success directly and 88.3% with one revision. Online feedback analysis identifies additional reward contrasts, while fixed-failure controls establish replacement value beyond rerunning at matched positions and support learned position selection.

Figure 2. ReBranch: from failed experience to revision tasks and shared policy updates.
A failed attempt becomes a position–action revision task. Independent branches restore the prefix, replace one action, and continue within the original action horizon. Direct and branch outcomes train action outputs and proposal answers, respectively. The updated policy collects fresh experience, closing the online self-evolution loop. Candidates and outcomes are schematic.A hybrid framework with editable text and diagram structure and clean illustrated agents. A compact editor selects where and what to revise; the evaluator replays, replaces one action, and continues to score it. Later evidence points upward to earlier nodes in the original trajectory. Two proposals branch independently from step two and another from step four. Each has its own restored prefix, one edited action, new interaction, and branch reward. Retained direct feedback and proposal feedback converge on a policy update, followed by a fresh attempt.

### 2. Preliminaries

#### 2.1. Task Definition

Task and interaction.
A task x=(ux,ℳx,Hx,Rx)x=(u_{x},M_{x},H_{x},R_{x}) specifies an instruction, an environment with its initial conditions and action interface, an action horizon, and an outcome function. A language-model agent solves it by choosing action messages ak∼πθ(⋅∣hk)a_{k}_( h_{k}) through the environment interface (Yao et al., 2023). The public context hkh_{k} contains the instruction and preceding actions and observations available to the agent. An action changes environment state eke_{k} and returns ok+1o_{k+1}, extending the next context.

A completed interaction is τ=(h0,a0,o1,…,aT−1,oT)=(h_{0},a_{0},o_{1},,a_{T-1},o_{T}), with T≤HxT≤ H_{x} actions and outcome Rx​(τ)R_{x}(). We call this process direct execution. At position kk, the agent sees only the corresponding prefix; after the attempt, it can also inspect observations acquired later. We use kk for action positions and tt for training iterations.

A common training interface.
A training task q=(cq,𝒴q,ℰq)q=(c_{q},Y_{q},E_{q}) consists of a context, an answer space, and an execution evaluator. For a direct task qxDq_{x}^{D}, the context begins with the goal and initial observation, the answer comprises the agent’s action messages, and the evaluator executes them and returns the original task reward. Observations extend the context as the answer is generated.

From failure to revision task.
From an unsuccessful direct trajectory collected in the current iteration, we derive qx,τRq_{x,}^{R}. Its context is the fixed public record g⁡(x,τ)g(x,) containing the goal, observations, action messages, and step indices. Its revision proposal y=(k,a~)y=(k,{a}) specifies a revision position and a replacement action. Its evaluator applies retrospective branching at that position using the original environment, horizon, and outcome function. The original goal is preserved; the completed history supplies evidence for choosing a new action to try. Private evaluator state and reference answers are outside gg.

#### 2.2. Group Relative Policy Optimization

Relative feedback.
Group Relative Policy Optimization (GRPO) (Shao et al., 2024) samples GqG_{q} answers to a task using behavior policy πθt_{_{t} }. Each answer receives a standardized advantage,

| (1) |
| Aq,i=rq,i−r¯qsq+ϵ,r¯q=1Gq​∑i=1Gqrq,i,A_{q,i}={r_{q,i}-{r}_{q} }{s_{q}+},{r}_{q}={1}{G_{q} }_{i=1}^{G_{q} }r_{q,i}, |
where sqs_{q} is the population standard deviation and ϵ>0>0 stabilizes the denominator. A clipped policy-ratio objective (Schulman et al., 2017) trains the generated tokens, with KL regularization to a fixed reference. Direct answers to the same task form one group; revision proposals to the same fixed history form another. Equal-reward groups have zero task advantage.

### 3. ReBranch

ReBranch turns the current policy’s failed interactions into additional learning tasks. Figure 2 links three operations: construct revision proposals, evaluate them through branching, and jointly update direct execution and revision. Fresh experience under the updated policy closes the self-evolution loop.

#### 3.1. From Failures to Revision Proposals

For an unsuccessful trajectory τ of task xx, collected by πθt_{_{t} }, construct

| (2) |
| qx,τR=(g⁡(x,τ),𝒴x,τR,ℰx,τ,tR).q_{x,}^{R}=(g(x,),Y_{x,}^{R},E_{x,,t}^{R}). |
The policy samples GRG_{R} proposals yi=(ki,a~i)y_{i}=(k_{i},{a}_{i}) independently from this fixed context. Each specifies a revision position and one replacement action in the environment interface. The ReBranch harness exposes stable step indices and the action interface; the model itself selects both outputs. The harness validates and executes proposals without supplying correction labels. Candidates do not see one another’s answers or outcomes.

Why learn a position–action answer?
Later observations may reveal an unsuitable product, an unmet prerequisite, or an unproductive action. The position determines the preserved prefix and intervention state; the replacement determines the departure from it. The objective is a useful intervention, which need not coincide with the earliest erroneous action. The failed history supplies context; the position and action are learned outputs, rewarded through execution without annotated online correction targets.

#### 3.2. Retrospective Branching

Let pkp_{k} be the interaction prefix immediately before action aka_{k}, ending at restorable state zk=(ek,hk)z_{k}=(e_{k},h_{k}). The evaluator restores that state through a snapshot or validated replay, executes a~i{a}_{i}, and samples a continuation under the same collection policy:

| (3) |
| ci c_{i} |
| ∼Rolloutθt⁡(z~ki+1,Hx−ki−1),{Rollout}_{_{t} }({z}_{k_{i}+1};H_{x}-k_{i}-1), |
| τ~i_{i} |
| =pki⊕(a~i,o~ki+1)⊕ci,=p_{k_{i} }({a}_{i},{o}_{k_{i}+1}) c_{i}, |
| riR r_{i}^{R} |
| =Rx​(τ~i).=R_{x}(_{i}). |
Each candidate receives its own restored state. Replay, replacement, and continuation share the original horizon. The proposer sees the complete failed history, including observations after kik_{i}. The continuation sees only the restored causal context, the inserted action, and new observations. Thus later evidence can inform the intervention without exposing the old suffix or rationale to subsequent execution. Task-ending actions are evaluated immediately.

One intervention, evaluated through renewed interaction.
Earlier positions allow longer continuations; later positions preserve more progress. Independent restoration keeps candidates separate, and additional inference and branch interaction are accounted separately.

The reward evaluates the proposal with its continuation under one fixed policy. All completed candidates, including failures, enter the history’s comparison group. Invalid proposals receive zero reward; training groups with unavailable feedback are omitted.

Table 1. Task performance under direct execution and one revision. Both settings report overall success rate (SR, %). WebShop scores are multiplied by 100; ScienceWorld scores retain their original scale. Avg. SR weights the three environments equally. Bold marks the best values within each setting.

| Direct execution |
| Execution + one revision |
| WebShop |
| ScienceWorld |
| ALFWorld |
| Avg. |
| WebShop |
| ScienceWorld |
| ALFWorld |
| Avg. |
| Method |
| SR |
| Score |
| SR |
| Score |
| SR |
| SR |
| SR |
| Score |
| SR |
| Score |
| SR |
| SR |
| Base model |
| Qwen3-4B |
| 7.4 |
| 17.4 |
| 2.4 |
| -6.3 |
| 33.6 |
| 14.5 |
| 13.0 |
| 22.4 |
| 13.1 |
| 5.4 |
| 38.1 |
| 21.4 |
| Prompting and memory methods |
| Mem0 |
| 1.6 |
| 14.6 |
| 5.6 |
| 1.6 |
| 48.5 |
| 18.6 |
| 6.6 |
| 18.9 |
| 20.7 |
| 17.3 |
| 51.5 |
| 26.3 |
| ExpeL |
| 10.8 |
| 22.5 |
| 10.5 |
| 14.0 |
| 58.2 |
| 26.5 |
| 23.2 |
| 33.3 |
| 15.9 |
| 19.2 |
| 65.7 |
| 34.9 |
| MemP |
| 6.0 |
| 16.2 |
| 8.3 |
| 8.6 |
| 54.5 |
| 22.9 |
| 13.6 |
| 23.0 |
| 20.2 |
| 20.5 |
| 59.0 |
| 30.9 |
| SimpleMem |
| 8.2 |
| 25.0 |
| 6.1 |
| 2.9 |
| 45.5 |
| 19.9 |
| 18.2 |
| 33.2 |
| 14.6 |
| 11.6 |
| 53.7 |
| 28.8 |
| SFT checkpoints |
| SFTdirectSFT_{direct} |
| 50.0 |
| 59.2 |
| 26.3 |
| 43.8 |
| 91.0 |
| 55.8 |
| 58.0 |
| 65.7 |
| 32.2 |
| 48.3 |
| 92.5 |
| 60.9 |
| SFTjointSFT_{joint} |
| 47.4 |
| 56.2 |
| 26.4 |
| 45.3 |
| 94.0 |
| 55.9 |
| 53.8 |
| 61.5 |
| 38.2 |
| 54.1 |
| 94.0 |
| 62.0 |
| RL-based methods |
| MemRL |
| 48.2 |
| 58.0 |
| 27.8 |
| 46.2 |
| 94.8 |
| 56.9 |
| 51.8 |
| 60.9 |
| 40.8 |
| 55.9 |
| 94.8 |
| 62.5 |
| EvolveR |
| 52.6 |
| 65.8 |
| 33.1 |
| 49.8 |
| 96.3 |
| 60.7 |
| 61.2 |
| 72.0 |
| 37.1 |
| 52.8 |
| 97.0 |
| 65.1 |
| RLOO |
| 78.4 |
| 88.3 |
| 47.7 |
| 59.7 |
| 98.5 |
| 74.9 |
| 82.2 |
| 90.4 |
| 57.6 |
| 67.4 |
| 99.3 |
| 79.7 |
| GRPO |
| 79.0 |
| 89.2 |
| 50.8 |
| 59.5 |
| 99.3 |
| 76.4 |
| 83.2 |
| 91.4 |
| 55.7 |
| 63.6 |
| 100.0 |
| 79.6 |
| SKILLRL |
| 82.2 |
| 91.2 |
| 51.4 |
| 62.2 |
| 99.3 |
| 77.6 |
| 84.2 |
| 92.2 |
| 59.2 |
| 68.2 |
| 100.0 |
| 81.1 |
| ReBranch |
| 83.6 |
| 92.2 |
| 50.6 |
| 58.0 |
| 100.0 |
| 78.1 |
| 90.6 |
| 95.5 |
| 74.3 |
| 78.2 |
| 100.0 |
| 88.3 |

#### 3.3. Shared Policy Optimization

Let 𝒬tDQ_{t}^{D} and 𝒬tRQ_{t}^{R} contain valid direct and revision task groups. Equation 1 is applied separately to every task. For answer ii, let ℐq,iI_{q,i} contain trainable token positions and ℓq,i,u​(θ)ℓ_{q,i,u}() be the clipped GRPO token loss with KL regularization. The task loss and shared objective are

| (4) |
| ℒq​(θ)=1Gq​∑i=1Gq1|ℐq,i|​∑u∈ℐq,iℓq,i,u​(θ),L_{q}()={1}{G_{q} }_{i=1}^{G_{q} }{1}{|I_{q,i}|}_{uI_{q,i} }ℓ_{q,i,u}(), |
| (5) |
| ℒ⁡(θ)=∑q∈𝒬tDℒq​(θ)+∑q∈𝒬tRℒq​(θ)|𝒬tD|.L()={_{qQ_{t}^{D} }L_{q}()+_{qQ_{t}^{R} }L_{q}()}{|Q_{t}^{D}|}. |
Every retained task has the same coefficient. A full batch of 64 direct and 16 revision tasks gives total loss weights of 11 and 0.250.25; an empty revision sum gives direct-only GRPO.

Separate comparisons, shared parameters.
Direct rollouts compete within their source task; revision proposals compete within one fixed failed history. Keeping these reward groups separate preserves the context of each comparison. Sharing parameters then lets both objectives update the same policy, which is invoked with a prefix for direct execution and a completed history for revision.

For direct tasks, trainable tokens are the new action messages across the interaction. For revision tasks, they are the fresh proposal tokens, including the revision position and replacement action. Recorded history, replay, observations, action copies, and evaluation continuations are masked from revision policy loss and KL. Each direct trajectory retains its original outcome. The continuation is an execution evaluator for the proposal, not a revision training target. Its outcome supplies credit to the joint position–action answer; it does not relabel the original failed trajectory as successful.

(a) Task success during training

(b) Branch success during training

(c) Average evaluation success

Figure 3. Training curves and evaluation performance.
(a,b) Online task and branch success on changing training batches; dark lines show EMA (span 11), and faint lines show recorded values. These track the evolving training distribution; Table 3 complements them with controlled recovery on a fixed failure pool.
(c) Measured average SR: solid bars show direct execution; lighter segments show the gain from one revision. ReBranch improves from 78.1% to 88.3% (+10.2 pp).Three panels in one row. The first two contain experimental training curves for task success and branch success. The third shows measured average success for SFT joint, GRPO, SKILLRL, and ReBranch, with direct execution and the additional gain from one revision stacked in each bar. ReBranch reaches 88.3 percent after revision.

#### 3.4. Online Self-Evolution

At iteration tt, the policy first collects direct task groups, then selects at most one failed history per source task. The revision batch is capped at one quarter of the direct batch. The same policy πθt_{_{t} } generates proposals and all evaluation continuations, staying fixed until collection finishes. Separate task advantages then enter one shared update. Only direct failures supply revision contexts; branch outcomes serve as proposal rewards.

A task source that changes with the policy.
Fresh direct interactions under the updated policy supply the next iteration, so revision tasks follow its current failures. The one-history-per-task rule and revision-batch cap bound this additional workload. Within an iteration, the policy remains fixed to collect comparable proposal outcomes; between iterations, both the policy and its failure distribution can change. A failed history can yield reward contrast among revisions even when its source direct group has none. This repeated task construction, execution feedback, and shared update constitutes the online self-evolution loop.

### 4. Experiments

We report three complementary views: end-task performance, online feedback from evolving policy failures, and controlled recovery on a fixed failure pool. Online curves characterize the learning process; the fixed pool holds histories and the executor constant to examine revision mechanisms.

#### 4.1. Experimental Setup

Datasets.
We use WebShop for shopping (Yao et al., 2022), ScienceWorld for scientific experimentation (Wang et al., 2022), and ALFWorld for household instruction following (Shridhar et al., 2021). Table 2 lists SFT, RL training, and evaluation sizes; validation contains 372 tasks in total. WebShop uses the 1,000-product catalog.

Table 2. Dataset sizes and action horizons (HH). SFT counts sessions before upsampling; RL and evaluation count tasks.

| SFT |
| Environment |
| Direct |
| Revision |
| RL train |
| Eval. |
| HH |
| WebShop |
| 3,646 |
| 1,611 |
| 4,599 |
| 500 |
| 30 |
| ScienceWorld |
| 1,912 |
| 767 |
| 1,402 |
| 1,819 |
| 30 |
| ALFWorld |
| 3,300 |
| 415 |
| 895 |
| 134 |
| 50 |
Baselines.
Table 1 compares the original Qwen3-4B (Qwen Team, 2025); memory methods Mem0, ExpeL, MemP, and SimpleMem (Chhikara et al., 2025; Zhao et al., 2023b; Fang et al., 2025a; Liu et al., 2026); two SFT checkpoints; and RL-based methods RLOO, GRPO, MemRL, EvolveR, and SKILLRL (Ahmadian et al., 2024; Shao et al., 2024; Zhang et al., 2026c; Wu et al., 2025; Xia et al., 2026). SFTdirectSFT_{direct} uses successful direct-execution demonstrations; SFTjointSFT_{joint} additionally includes revision demonstrations. The fixed-failure study also compares single-round Reflexion (Shinn et al., 2023).

Training.
We full-parameter train Qwen3-4B using 8,858 direct and 2,793 revision demonstrations from DeepSeek-V4-Flash (DeepSeek-AI, 2026), with fivefold revision upsampling in joint SFT. SFT uses learning rate 2×10−52× 10^{-5}. GRPO and ReBranch share the SFTjointSFT_{joint} initialization and KL reference. RL uses 108 updates at 10−610^{-6}, 64 direct tasks with eight rollouts each, and up to 16 revision tasks with eight proposals each. We use clip 0.20.2, KL coefficient 0.010.01, one optimization epoch, and 32K context. Training uses verl/FSDP and AdamW (Sheng et al., 2025; Zhao et al., 2023a; Loshchilov and Hutter, 2019), with complete-task success rewards.

Evaluation.
We report complete-task SR, WebShop purchase score as a percentage, and ScienceWorld raw score, including negative values. Avg. SR weights environments equally. Direct execution permits one initial attempt; one-revision SR retains direct successes and adds one revision per failure. The replayed prefix, replacement, and continuation share horizon HH. Fixed-failure recovery uses only the selected failures as its denominator.

(a) Category recovery

(b) Recovery consistency

(c) Changes in task score

Figure 4. Recovery behavior on fixed failures. ReBranch revises 100 fixed SFT217 failures per environment with three seeds. (a) Category recovery and task counts nn; small categories are pooled. Friction, melting, and genetics denote named-surface, known-substance, and unknown-plant tasks. (b) Tasks with zero to three successful attempts. (c) Scores relative to the source failure. These populations differ from the main-table policy’s own failures.Three equal-height serif plots share the training-curve style. Short category labels and a separate task-count column accompany recovery rates; grouped bars compare the environments by recovery consistency and score changes.

#### 4.2. Main Results

Table 1 evaluates direct execution and execution with one revision. We first examine how supervised initialization and online RL contribute to the final performance, then characterize the additional benefit of revision.

SFT establishes an execution foundation.
Successful direct-execution demonstrations raise average SR from the base model’s 14.5% to 55.8% for SFTdirectSFT_{direct} (+41.3 percentage points, pp). Gains span all three environments, establishing a stronger starting policy for subsequent learning from interaction.

Revision demonstrations mainly benefit revision-enabled execution.
Compared with SFTdirectSFT_{direct}, SFTjointSFT_{joint} changes direct average SR only slightly, from 55.8% to 55.9%, while average SR with one revision rises from 60.9% to 62.0% (+1.1 pp). The latter gain is largest in ScienceWorld, at 6.0 pp. Thus the joint demonstrations provide an initial revision capability, while the nearly unchanged direct average shows that exposure to revision examples alone brings little additional direct benefit in this comparison. The subsequent RL stage learns from newly executed proposals and their outcomes.

Online optimization develops both capabilities.
Starting from SFTjointSFT_{joint}, ReBranch raises direct average SR from 55.9% to 78.1% (+22.2 pp) and one-revision SR from 62.0% to 88.3% (+26.3 pp). GRPO shares this initialization and reaches 76.4%/79.6%, whereas ReBranch reaches 78.1%/88.3%. The revision gain within each policy is 10.2 pp for ReBranch versus 3.2 pp for GRPO. The resulting 7.0 pp difference in gains complements the direct-execution improvement: the full online recipe develops a more effective use of the additional revision opportunity. Current-policy failures continually supply new tasks, and branch outcomes evaluate which proposals succeed. This supports the recipe as a way to develop revision beyond SFT initialization; the comparison does not isolate task refresh from RL optimization or branch compute.

Final performance across environments.
ReBranch attains the highest displayed average SR in both settings. Under direct execution, WebShop and ALFWorld reach 83.6% and 100.0%; ScienceWorld reaches 50.6%, compared with SKILLRL’s 51.4%. Its direct average exceeds GRPO by 1.7 pp and SKILLRL by 0.5 pp. With one revision, the average margins widen to 8.7 and 7.2 pp. Table 1 reports point estimates; the direct margins should be read with the environment-specific results.

Table 3. Ablations on fixed failures. Recovery (Rec., %) and mean task score on 100 failed tasks per environment, averaged over three seeds. All conditions use the same frozen executor and 30-action budget. WebShop scores are percentages, matching Table 1; ScienceWorld scores retain their original scale. Bold marks each column’s best value.

| WebShop |
| ScienceWorld |
| Method |
| Rec. |
| Score |
| Rec. |
| Score |
| Retry |
| 14.33 |
| 29.35 |
| 17.00 |
| 33.99 |
| Reflexion |
| 28.67 |
| 39.92 |
| 17.00 |
| 29.61 |
| ReBranch |
| 45.00 |
| 55.99 |
| 32.00 |
| 29.18 |
| w/o action (select pos.) |
| 14.33 |
| 27.31 |
| 7.67 |
| 28.19 |
| w/o action (resample) |
| 18.00 |
| 30.94 |
| 8.33 |
| 31.77 |
| w/o action (keep) |
| 11.00 |
| 25.03 |
| 8.33 |
| 30.16 |
| w/o position & action |
| 6.33 |
| 19.95 |
| 9.33 |
| 32.46 |
| w/o position (random) |
| 24.00 |
| 37.52 |
| 23.33 |
| 28.13 |
| w/o position (first) |
| 22.67 |
| 37.85 |
| 11.00 |
| 25.92 |
Similar direct accuracy can yield different revised outcomes.
ScienceWorld illustrates why the two settings are informative. ReBranch and GRPO both start near 51% direct SR, yet one revision reaches 74.3% and 55.7%, respectively. The 18.6 pp separation after revision is therefore visible even where initial accuracy is similar. This identifies recovery as an important part of the observed advantage; the fixed-failure study below examines the intervention on a common source population.

Revision adds most where direct execution leaves room.
One revision raises WebShop SR from 83.6% to 90.6% (+7.0 pp) and ScienceWorld SR from 50.6% to 74.3% (+23.7 pp). Their scores also rise, from 92.2 to 95.5 and from 58.0 to 78.2. ALFWorld is already at 100.0% direct SR, so the overall 10.2 pp gain comes from the two environments with remaining failures.

Online failures yield new reward contrasts.
Figure 3(a,b) shows rising task and branch success trends during online training on changing batches. Of 1,506 complete revision groups, 648 contain mixed outcomes (43.0%). Among 532 complete pairs whose eight direct rollouts all fail, 109 revision groups (20.5%) nevertheless have mixed outcomes. By Eq. 1, these source groups have zero reward-based advantage, while their revision tasks provide nonzero proposal advantages. Thus the same failed experience can supply an additional optimization signal. These statistics exclude 207 incomplete groups. The curves describe learning on refreshed failures; the fixed-pool study below measures recovery under a common source distribution. Together they characterize online feedback and intervention effectiveness, without isolating the effect of task refresh.

#### 4.3. Revision Mechanism and Recovery

#### 4.3.1. Ablation on a Fixed Failure Set

Figure 5. What a failed attempt reveals.
Later evidence supports an earlier actionable change, whose outcome is verified by execution.
Three recorded cases show the evidence, revision, and outcome; the two WebShop panels share one case.
Step indices are zero-based.Four compact hybrid panels with editable text and frames show three recorded cases. WebShop test 78 links a missing size option to revisiting the first product click, then checking size, color and washability in a successful branch. ScienceWorld test 130 uses later three versus six percent sliding measurements to focus on the higher-friction surface. An ALFWorld case uses a later pickup action to revisit the initial destination, then take, clean and place the pot.

Alongside online feedback, we fix a common failure pool and freeze the executor to compare revision mechanisms without changing the source failures or execution policy. Table 3 tests history-informed restart, replacement content at matched positions, and restrictions on position selection.

A shared setting for recovery.
We select 100 existing SFTjointSFT_{joint} failures each from WebShop and ScienceWorld, stratified by eligible failure categories after identity and context-length checks. Selection precedes recovery evaluation; 20 development tasks per environment remain separate. The executor EE is the source SFT217 checkpoint, and controller CC is the 108-update ReBranch checkpoint. Both use temperature 0.40.4, top-p=1p=1, and remain frozen. Each attempt shares a 30-action horizon across replay, replacement, and continuation. The controller sees the complete failed history and generates at most 4,096 tokens; the executor receives only the replacement and restored causal context. Three seeds across eleven conditions yield 6,600 attempts. Invalid decisions and exhausted replays count as failed recovery.

Does an executable intervention improve recovery?
To compare revision with restarting, Retry resets EE without the old history. To test history-informed restart, single-round Reflexion (Shinn et al., 2023) uses CC to produce a reflection before resetting EE. ReBranch instead chooses a position and replacement, restores the prefix, and continues with EE. Recovery reaches 45.00% in WebShop and 32.00% in ScienceWorld, exceeding Retry by 30.67/15.00 pp and Reflexion by 16.33/15.00 pp, respectively. Because Reflexion also reviews the failed history, this comparison tests executable intervention beyond history-informed restart. The four primary comparisons remain significant after Holm correction (p≤0.00064p≤ 0.00064). Task-cluster intervals for gains over Retry are [23.33,38.33][23.33,38.33] and [7.00,23.33][7.00,23.33] pp, keeping the three seeds together within each task.

Does the replacement add value at the same position?
To separate the proposed action from where execution resumes, w/o action (resample) reuses each task–seed pair’s actual ReBranch position but lets EE generate the action and continuation. w/o action (keep) retains the original action and reruns only the continuation. Both reuse the frozen position without selecting successful proposals. WebShop recovery falls from 45.00% to 18.00%/11.00%; ScienceWorld falls from 32.00% to 8.33%/8.33%. Concrete replacements thus add value beyond action resampling and continuation stochasticity at the same positions. Because the executor and source prefixes are held fixed, these gains show that the proposed intervention can make an existing execution policy more effective at recovering its own failures.

Does choosing where to intervene matter?
To restrict position selection while retaining controller-generated actions, w/o position (random/first) locks the proposal index to a random position or zero. The complete method exceeds locked-random editing by 21.00 pp in WebShop and 8.67 pp in ScienceWorld, with nominal intervals of [14.33,28.00][14.33,28.00] and [3.33,14.33][3.33,14.33] pp; gains over locked-first editing are 22.33/21.00 pp. To examine position selection without a supplied replacement, w/o action (select pos.) lets CC choose the position and EE act; w/o position & action uses a hash-selected position with EE. Their differences are +8.00/−1.67-1.67 pp. Position selection alone is therefore insufficient to explain the gains across both environments; the controls support selecting where and what to change together. Locked controls still differ in action validity: locked-random WebShop editing has 95 invalid decisions, and locked-first ScienceWorld editing has 93 unchanged actions, each out of 300.

Recovery and task score.
WebShop improves both recovery and mean purchase score: ReBranch reaches 55.99%, versus 29.35% for Retry and 39.92% for Reflexion. ScienceWorld gains concern complete-task recovery: its mean raw score is 29.18 versus Retry’s 33.99. The outcome analysis below examines how recovery and partial progress coexist.

Sensitivity and interpretation.
On 86 ScienceWorld tasks with matching Retry reset prompts under all seeds, recovery remains 30.23% for ReBranch, versus 17.05% for Retry and 16.67% for Reflexion. Both checkpoints inherit revision SFT, and CC is familiar with the proposal format; the conclusions concern this frozen model pair. The same-position controls establish the replacement’s value beyond rerunning; locked-position controls support choosing the intervention location. These are inference-time mechanism controls, not ablations of the training loss. Full-history versus prefix-only proposal context is not varied here; the cases illustrate later evidence use without estimating its isolated benefit.

#### 4.3.2. Recovery Outcomes and Interpretation

Figure 4 characterizes recovery on the ablation pool: 100 fixed failures per environment, each attempted under three seeds.

Recovery spans task categories.
WebShop recovers 39.5% of fashion attempts (n=76n=76 tasks) and 69.0% of garden attempts (n=14n=14). ScienceWorld recovery includes named-surface friction (34.7%, n=25n=25), unknown-plant genetics (41.7%, n=8n=8), and unknown-substance conductivity (70.8%, n=8n=8). Recovery spans several categories. Panel (a) pools categories below five tasks; unequal sample sizes make these rates descriptive.

Many recovered tasks succeed repeatedly.
In WebShop, 57 of 100 tasks recover at least once, 48 at least twice, and 30 in all three attempts; ScienceWorld has 42, 30, and 24, respectively (panel b). Thus 84.2%/71.4% of tasks recovered at least once succeed repeatedly. This distinguishes a repeatedly recoverable subset from tasks needing further improvement: 43/58 remain unsuccessful across all three attempts. The counts measure inference-seed consistency.

Recovery also improves average progress.
Relative to the source failures, WebShop’s mean purchase score rises from 18.86% to 55.99%, and ScienceWorld’s raw score rises from 24.37 to 29.18. Scores improve in 51.0%/49.7% of attempts, exceeding the complete-recovery rates of 45.0%/32.0%; some revisions therefore improve partial progress without completing the task. Panel (c) also records lower scores in 5.7%/20.3% of attempts. Together, the outcomes characterize revision as a useful intervention with both complete and partial gains, while leaving room for better preservation of existing progress.

#### 4.3.3. Case Studies

Figure 5 traces three revision proposals to evidence in failed histories and verifies their outcomes through execution. WebShop and ScienceWorld are evaluation cases; ALFWorld is a training case.

WebShop: reject, inspect, verify.
The original curtain listing lacks the requested 52′′×72′′52^× 72^ option. Revisiting the first product click avoids repeating color changes on an unsuitable product. The replacement opens another result; renewed interaction verifies its size, black color, washable feature, and price before purchase. The branch succeeds in seven actions versus the original 27-action failure.

ScienceWorld: interpret measurements.
Later observations show a steel block sliding less on F than D under the same measurement sequence. Replacing step 18 with a focus on F succeeds in 19 actions versus the original 25. The discriminating observations follow the edited position, illustrating what the full-history proposer can use beyond a prefix-only decision.

ALFWorld: reuse a discovered location.
In this training case, a later pickup menu locates the pot on stoveburner 2. Revising the first visit to that location enables taking, cleaning, and placing it in six actions, versus a 50-action failure.

Across these cases, the proposal converts a discovery from the failed attempt into one executable intervention. The continuation then verifies the new choice through interaction: checking product attributes, completing the selected experiment, or manipulating the located object. This separation connects retrospective evidence to a concrete action while leaving the remaining execution responsive to the restored environment.

### 5. Related Work

#### 5.1. Language-Model and Self-Evolving Agents

Language-model agents interact with Web, desktop, and software environments (Zhou et al., 2024a; Xie et al., 2024; Yang et al., 2024; He et al., 2024) through reasoning, actions, and search (Yao et al., 2023; Zhou et al., 2024b; Yu et al., 2025). Trajectory reuse and interaction-based RL improve their policies (Aksitov et al., 2024; Putta et al., 2024; Zhou et al., 2024c; Feng et al., 2025b). Self-evolving agents make experience persist through memory, skills, programs, or parameters (Fang et al., 2025b). These approaches develop reusable context and memory (Zhao et al., 2023b; Fang et al., 2025a; Wang et al., 2024; Zhang et al., 2025b; Chhikara et al., 2025; Liu et al., 2026; Zhang et al., 2026c), skills (Wang et al., 2023; Alzubi et al., 2026), or strategies and code (Zhang et al., 2024a; Hu et al., 2024; Zhang et al., 2024b; Zhang et al., 2025a). Others connect experience to policy learning (Xi et al., 2024; Wu et al., 2025; Xia et al., 2026; Fan et al., 2026; Zhang et al., 2026b), self-edits, or task proposal (Zweiger et al., 2025; Zhao et al., 2025). ReBranch contributes a specific task within this broader agenda: learning executable revisions from current-policy failures.

#### 5.2. Reflection and Retrospective Learning

Refinement, reflection, and debugging reuse critiques or execution observations (Madaan et al., 2023; Shinn et al., 2023; Chen et al., 2024), although intrinsic correction can remain unreliable (Huang et al., 2024). Corrections, repeated attempts, and retrospection provide learning signals (An et al., 2023; Deng et al., 2026; Qu et al., 2024; Kumar et al., 2024; Zhang et al., 2026a).

RetroAct jointly learns planning and verbal reflection for subsequent trials (Feng et al., 2025a), PivotRL learns local actions at informative turns selected from SFT trajectories (Yi et al., 2026), and PivoARL locates an erroneous turn and uses reflection to guide local retry with pivotal credit assignment (Guo et al., 2026). ReBranch jointly outputs a revision position and an executable replacement from a completed failure, evaluates this proposal through independent branching, and applies branch reward only to proposal tokens while excluding continuation tokens from revision loss.

### 6. Limitations

ReBranch requires restorable environments, additional branch interaction, and histories that fit the context window. Branch rewards depend on both proposals and continuations. Training comparisons assess the full recipe without isolating task refresh, RL optimization, extra compute, or transfer between capabilities. Main results lack paired uncertainty estimates. Fixed-failure conclusions concern one controller/executor pair; format familiarity and action validity affect comparisons. Higher recovery need not preserve partial progress or improve mean score. Prefix-only proposal ablations, broader checkpoint generalization, and irreversible environments remain open.

### 7. Conclusion

ReBranch turns failed interactions into revision tasks whose answers are positions and replacement actions, evaluated through retrospective branching. Branch rewards train only proposal tokens, while direct execution and fresh failures complete the shared online learning loop. Across three environments, the resulting policy reaches 78.1% average SR directly and 88.3% with one revision, exceeding GRPO by 1.7 and 8.7 percentage points, respectively. Online failures supply additional reward contrasts, and fixed-pool controls establish replacement value beyond rerunning at matched positions and support position selection. Together, these analyses connect the learning signal to executable intervention, while isolating training-transfer effects remains future work.
