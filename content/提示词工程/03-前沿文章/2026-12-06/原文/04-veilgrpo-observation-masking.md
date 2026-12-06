# 原文存档｜VeilGRPO: Observation-Masked GRPO for Robust Multi-Turn LLM Agents

> 来源：arXiv 2612.05497（Anker Innovations）　｜　日期：2026-12-03（arXiv 提交）
> 原文链接：https://arxiv.org/abs/2612.05497
> 说明：本文件为原文存档（arXiv HTML 清洗），供与中文译文对照。

---

###### 摘要

Omission, truncation, and compression of historical tool results alter the decision basis of LLM agents in multi-turn interaction tasks, whereas GRPO training under full observation does not optimize for these conditions. We propose VeilGRPO, which samples full-context trajectories and, at the update stage, randomly masks input tool observations and excludes the immediately following response from the loss——without extra environment interaction. A gradient decomposition of the masked-view update explains the complementarity of observation masking and next-response filtering, and ablations confirm that only their combination is best or tied-best under every condition. On WebShop, ALFWorld, ScienceWorld, and DeepSearch multi-hop QA, VeilGRPO outperforms the baseline under full observation in most cases and substantially improves robustness under missing history: retaining only the latest tool observation, WebShop’s 3-seed mean success rate rises from 4.60% to 43.87%; retaining only the latest interaction step, ALFWorld rises from 16.42% to 63.43%. The gains also generalize to perturbation unseen during training——summary compression and missing newly-arrived feedback. In all 40 conditions where the baseline drops $\geq 10$ percentage points, VeilGRPO drops less.

### 1 Introduction

LLM agents perform multi-turn interaction tasks such as web navigation and retrieval-augmented QA through tool calls and environment feedback, and reinforcement learning enables them to improve their behavior based on task outcomes (Jin et al., 2025; Wei et al., 2025). Group Relative Policy Optimization (GRPO), a reinforcement learning method, constructs advantages from the relative rewards of multiple trajectories sampled for the same task, enabling efficient outcome-based training (Shao et al., 2024).

However, reinforcement learning for LLM agents faces a discrepancy in information visibility between training and inference: when training, the policy is updated under full observation, but at inference, historical tool results may become unobservable due to lossy context management, even though this information may be critical for subsequent responses. Parameter sharing may help, but has limited effect on closing this gap. This work therefore studies how to reuse existing full interaction trajectories and alter the GRPO training context to improve task performance when historical tool observations are missing.

Accordingly, VeilGRPO uses trajectories sampled with full context and randomly masks tool observations only at the GRPO update stage, allowing the policy to learn under degraded contexts. However, masking an observation removes the basis for the action that immediately follows it. Because GRPO’s group-relative advantage is trajectory-level, a successful trajectory’s positive advantage still reinforces an action whose basis has been removed——effectively teaching the model to reproduce it without that basis. To address this, we further adopt next-response filtering: at the loss stage, actions whose basis was removed by masking are excluded from the loss, so they do not become training targets. The two operations are thus complementary: random observation masking provides the learning signal under degraded contexts, while next-response filtering removes targets that lack sufficient basis. The full pipeline is illustrated in Figure 1.

> 图 1:  Overview of VeilGRPO. (1) The agent samples trajectories under full observation and computes group-relative advantages from the task rewards. (2) Only at the policy update stage, tool observations are randomly masked and the next response is excluded from the loss. The figure illustrates masking $o_{1}$: $a_{1}$ is excluded from the loss but retained in the history for subsequent responses, while other responses remain training objectives. (3) The GRPO update uses the degraded view and the original group-relative advantage. The entire process reuses existing trajectories, without separate rollouts to generate augmented trajectories.

VeilGRPO is evaluated across four environments (WebShop, ALFWorld, ScienceWorld, and DeepSearch multi-hop QA). Under full observation, it outperforms the baseline in most cases, and under missing history it substantially improves robustness—for example, when only the latest tool observation is retained, WebShop’s 3-seed mean success rate rises from 4.60% to 43.87%. The gains generalize to perturbation modes unseen during training, and ablations attribute them to the complementarity of masking and filtering (Section 4.2); trajectory analysis further shows that VeilGRPO sharply reduces the repetitive looping the baseline exhibits under missing history (Section 5.4).

Our contributions are as follows:
- •

We propose VeilGRPO, which reuses existing trajectories for GRPO training under degraded observations via update-stage tool-observation masking and next-response filtering.
- •

Starting from the conditional score function, we decompose the degraded-view update into a signed distillation term and an advantage-related term, showing that it reuses full-view behavior weighted by task outcome rather than fixed consistency regularization; we further distinguish the gradient effects of masking and filtering to explain the ablation.
- •

We test perturbation robustness across multiple multi-turn interaction tasks and diverse perturbation conditions, showing that the gains generalize to unseen perturbation modes and are largest where the baseline degrades most.

### 2 Related Work

##### Multi-turn agent reinforcement learning.

Following ReAct (Yao et al., 2023), multi-turn LLM agents interleave reasoning and action and are trained with outcome-reward RL on tasks such as retrieval and web interaction (e.g., Search-R1 and WebAgent-R1 (Jin et al., 2025; Wei et al., 2025)). Such multi-turn training faces stability and credit assignment challenges (Wang et al., 2025; Wang et al., 2026; Feng et al., 2025). Policy optimization options include PPO, DAPO, and GSPO (Schulman et al., 2017; Yu et al., 2025; Zheng et al., 2025); we adopt GRPO but mask observations at the update stage. This input masking differs from observation loss masking: the latter merely excludes tool tokens from the loss, whereas VeilGRPO removes observations from the conditioning context.

##### Context management.

During rollout, context management alters the visible context through omission, summarization, or memory editing; however, the shortened context reduces cost but removes useful basis, which may impair task performance (Lindenbauer et al., 2025; Zhang et al., 2026). DeepMiner, SUPO, and MemAct incorporate dynamic windows, summarization, and memory editing into policy training (Tang et al., 2025; Lu et al., 2025; Zhang et al., 2025), while ECHO reconstructs the context from memory with source indices (Xie et al., 2026). Agent-Omit learns to adaptively omit reasoning and observations, retaining the pre-omission local context for training (Ning et al., 2026). These methods manage context at the rollout stage, whereas VeilGRPO rolls out under full context and constructs the degraded view only at the policy update stage.

##### Observation augmentation and information dependency.

Another line of work augments observations or imposes cross-view consistency regularization: DrQ and RAD reuse interaction experience through image augmentation in pixel-input reinforcement learning (Kostrikov et al., 2020; Laskin et al., 2020), while DrAC introduces a cross-view policy-and-value consistency constraint (Raileanu et al., 2021). InfoPO compares the subsequent action distributions under actual and counterfactual masked feedback, constructing an additional learning signal from the information gain (Kong et al., 2026). Entities, options, and state in tool feedback may serve as the basis for subsequent actions, so input masking must consider whether the original action is still warranted. VeilGRPO directly reuses the original group-relative advantage in the degraded view and mitigates target mismatch through next-response filtering, without introducing additional cross-view consistency loss or information-gain signal.

### 3 Method

VeilGRPO samples trajectories with full context and, only at update time, masks tool observations and filters the response immediately following each masked observation, reusing the reward and advantage computed from the original trajectory. Figure 1 illustrates this pipeline; the core objective for theoretical analysis (i.e., without the implementation-layer probability correction) is defined below, and the actual probability correction is given in the appendix A.3.

#### 3.1 Full-context rollout

First, we sample trajectories under full observation, obtain the task rewards from the trajectory outcomes, and compute group-relative advantages from these rewards.

Specifically, given an instruction $x$, an interaction trajectory is $\tau=(o_{0},a_{0},\ldots,o_{T-1},a_{T-1})$, where $o_{t}$ is an environment observation or prompt message, and $a_{t}=(y_{t,1},\ldots,y_{t,n_{t}})$ is the full response generated subsequently, containing reasoning text and tool calls. Let $h_{0}=(x,o_{0})$, and for $t\geq 1$, $h_{t}=(x,o_{0},a_{0},\ldots,a_{t-1},o_{t})$; the policy generates responses according to $\pi_{\theta}(a_{t}\mid h_{t})=\prod_{j}\pi_{\theta}(y_{t,j}\mid h_{t},y_{t,<j})$. For the same task, $G$ trajectories are sampled with rewards $\{R_{i}\}_{i=1}^{G}$, and GRPO constructs the group-relative advantage (Shao et al., 2024):

| $A_{i}=\frac{R_{i}-\bar{R}}{\sigma_{R}+\varepsilon},\qquad\bar{R}=\frac{1}{G}\sum_{k=1}^{G}R_{k},$ | (1) |

where $\sigma_{R}$ is the standard deviation of the group rewards and $\varepsilon$ is a numerical stability constant. Generated tokens within the same trajectory share $A_{i}$; $A_{u}$ is used for the advantage of the trajectory containing token $u$; environment observations serve only as input, not as prediction targets. The clipped surrogate is $\phi(r,A)=\min\!\left(rA,\operatorname{clip}(r,1-\epsilon,1+\epsilon)A\right)$ with clipping threshold $\epsilon$(Schulman et al., 2017).

#### 3.2 Training-view transformation

On the rollout trajectories, we apply observation masking and construct the loss mask through next-response filtering: the former simulates degraded contexts, while the latter prevents responses lacking contextual basis from being incorrectly reinforced.

##### Observation masking.

Elements in the masking candidate set $\mathcal{E}(\tau_{i})$ are observation-level units. A candidate should have role tool and position $t\geq 1$; the task instruction, initial observation, no-tool-call reminders provided under the user role, and model responses are never masked.

Each candidate observation is independently selected with probability $p$: the mask flag $m_{i,t}\in\{0,1\}$, indicating whether the observation at turn $t$ of trajectory $i$ is masked, follows $m_{i,t}\sim\operatorname{Bernoulli}(p)$ at candidate positions and is fixed to $0$ at non-candidate positions. If masked, the observation’s content is replaced with [content omitted].

Each update draws one masking pattern per trajectory, held fixed in all later turns. Denote the replaced observation by $\tilde{o}_{i,t}$ and the history by $\tilde{h}_{i,t}$; the full and masked token conditioning are respectively $c_{i,t,j}=(h_{i,t},y_{i,t,<j})$ and $\tilde{c}_{i,t,j}=(\tilde{h}_{i,t},y_{i,t,<j})$. The masking stage only reuses the trajectories produced at rollout, without re-generating responses or re-computing rewards.

##### Next-response filtering.

VeilGRPO excludes loss from those responses that immediately follow masked observations, which is termed next-response filtering. Such responses are excluded from the loss regardless of the sign of the advantage.

Let $b_{i,t,j}\in\{0,1\}$ be the base flag for the $j$-th token of the response at turn $t$ in trajectory $i$ : it is $0$ when the token belongs to an observation and $1$ when it belongs to a response. The retention flag $s_{i,t,j}$, which determines whether a token is retained among the training targets after next-response filtering, is then given by

| $s_{i,t,j}=b_{i,t,j}(1-m_{i,t}),$ | (2) |

i.e., the token is retained as a training target only when its immediately preceding observation is unmasked ($m_{i,t}=0$).

The motivation for next-response filtering is that the next response often directly uses the information in the preceding observation (e.g., copying a product ID); filtering prevents the model from being reinforced when its basis is insufficient. It should be noted that the excluded responses are still retained as a subsequent history.

#### 3.3 Policy update

Policy update uses the advantage $A_{i}$ obtained at rollout, computes the probability ratio on the masked trajectory (the degraded view $\tilde{c}$) , and constructs the training objective according to the loss mask $s$.

The probability ratio between the new and old policies is computed under the same degraded view:

| $\tilde{r}_{i,t,j}(\theta;M)=\frac{\pi_{\theta}(y_{i,t,j}\mid\tilde{c}_{i,t,j})}{\pi_{\theta_{\mathrm{old}}}(y_{i,t,j}\mid\tilde{c}_{i,t,j})}.$ | (3) |

For a fixed batch $\mathcal{B}=\{\tau_{i}\}_{i=1}^{B}$ and masking pattern set $M$, each trajectory’s advantage is computed within its task group. Let $K_{i}(M)=\sum_{t,j}s_{i,t,j}(M)$; averaging over retained tokens within each trajectory and then over trajectories in the batch yields

| $\displaystyle\widehat{J}_{\mathrm{Veil}}(\theta;\mathcal{B},M)$ | (4) |
| $\displaystyle=\frac{1}{B}\sum_{i=1}^{B}\frac{\sum_{t,j}s_{i,t,j}(M)\,\phi(\tilde{r}_{i,t,j}(\theta;M),A_{i})}{\max(K_{i}(M),1)}.$ | 

When $K_{i}=0$, the trajectory contributes zero, and the batch denominator $B$ remains unchanged. The masking pattern, retention flags, advantages, and old-policy probabilities are all treated as constants; gradients propagate only through the new-policy probabilities. The core loss is $\mathcal{L}_{\mathrm{core}}=-\widehat{J}_{\mathrm{Veil}}$; actual training updates parameters using the probability correction described in Appendix A.3 together with the optimization configuration. The gradient of this objective is not guaranteed to be an unbiased estimate of the expected return under degraded interaction.

| history omission | context compression | feedback degradation |
| Setting | Method | Clean | E70H | T1 | T3 | W1 | B05K | S1 | E30A |
| WebShop | Base | 23.80 | 24.40 | 20.40 | 22.00 | 20.20 | 19.40 | 18.80 | 23.60 |
| 4B | A | 47.40 | 42.07 | 4.60 | 36.00 | 2.73 | 10.60 | 13.00 | 44.27 |
| (n=500) | C10 | 48.80 | 47.40 | 43.87 | 47.47 | 18.20 | 45.13 | 44.47 | 45.20 |
| ALFWorld | Base | 27.61 | 22.39 | 19.40 | 22.39 | 1.49 | 25.37 | 41.79 | 22.39 |
| 4B | A | 100.00 | 94.78 | 87.31 | 85.82 | 16.42 | 87.31 | 94.78 | 94.03 |
| (n=134) | C10 | 97.01 | 94.03 | 85.82 | 91.04 | 63.43 | 92.54 | 94.03 | 93.28 |
| ScienceWorld | Base | 13.67 | 6.00 | 3.33 | 7.00 | 2.00 | 8.33 | 9.33 | 4.00 |
| 4B | A | 63.67 | 56.33 | 48.67 | 55.67 | 11.33 | 58.00 | 60.67 | 51.67 |
| (n=300) | C10 | 66.00 | 63.33 | 54.33 | 60.67 | 16.00 | 63.33 | 66.33 | 58.33 |
| DeepSearch-MH | Base | 31.78 | 28.22 | 24.89 | 31.33 | 11.89 | 26.56 | 30.78 | 26.78 |
| 4B | A | 41.11 | 40.22 | 40.67 | 41.22 | 33.67 | 39.89 | 39.00 | 34.44 |
| (n=900) | C10 | 41.33 | 41.56 | 39.89 | 41.11 | 35.78 | 40.22 | 40.56 | 37.22 |
| WebShop | Base | 31.00 | 28.20 | 22.80 | 30.40 | 17.60 | 23.80 | 23.80 | 30.00 |
| 9B | A | 45.20 | 42.60 | 0.00 | 39.80 | 0.00 | 9.60 | 10.00 | 42.80 |
| (n=500) | C10 | 52.40 | 50.60 | 44.80 | 50.00 | 13.40 | 45.40 | 45.60 | 47.20 |

> 表 1: Task success rate (%) at the final iter99 checkpoint. Bold indicates that C10 outperforms A. Base denotes the pre-training base model (Qwen3.5-4B/9B, without reinforcement learning), evaluated under the same protocol. A is full-observation GRPO; C10 adds observation masking ($p=0.1$) and next-response filtering. Clean denotes no perturbation; E70H, T1, T3, W1, B05K, S1, and E30A are perturbation conditions, defined in Section 4.1 (full parameters in Table 4). All other conditions appear in Appendix C. Overall, C10 preserves full-observation performance (Clean) while substantially improving robustness under perturbation.

### 4 Experiments

#### 4.1 Experimental setup

##### Tasks and models.

We train Qwen3.5-4B on WebShop (Yao et al., 2022) (web shopping), ALFWorld (Shridhar et al., 2021) (household tasks), ScienceWorld (Wang et al., 2022) (science experiments), and DeepSearch (retrieval-augmented QA), and additionally train Qwen3.5-9B on WebShop. The evaluation task counts are 500, 134, 300, and 900, respectively; ALFWorld uses its valid_unseen split (a held-out test set of unseen environments), and DeepSearch-MH, the multi-hop evaluation subset of DeepSearch, comprises 300 questions each from HotpotQA (Yang et al., 2018), 2WikiMultihopQA (Ho et al., 2020), and MuSiQue (Trivedi et al., 2022). Data splits and deduplication checks are in Appendix A.1.

##### Training, ablation and evaluation.

The baseline A is full-observation GRPO. To determine the contributions of masking and filtering and to choose the masking probability, we first run component ablations: M10 masks each candidate observation with probability $p=0.1$ but does not filter the following response; S10 filters the response immediately following each observation selected by the same mask draw but leaves the observations unmasked, which means no context change; and C10 does both. In parallel, we contrast the masking probability across C05/C10/C20 at $p=0.05/0.1/0.2$.

From the ablation analysis in Section 4.2, we adopt C10 as the main VeilGRPO configuration. All configurations are initialized from the same base model, sample 8 trajectories per task with 16 tasks per batch, and train for 100 updates at a learning rate of $10^{-6}$. All evaluations use the final iter99 checkpoint, with generation temperature 0 and a context limit of 32,768 tokens. WebShop 4B reports the mean over training seeds 1/2/3; the other settings report seed 2. Execution configurations are in Appendix A.2.

##### Perturbation protocol.

At evaluation, perturbations act on the context the agent actually sees, independently of training-time masking and often harsher than in training. Three families are used. History omission hides older tool observations: E70H masks 70% of them, T3 keeps only the latest three turns’, and the headline T1 keeps only the latest turn’s; W1 further deletes older responses, retaining only the latest ”response–feedback” pair. Context compression truncates or summarizes older observations: B05K enforces a 500-token tool-message budget, and S1 replaces observations older than one turn with a model-generated summary. Feedback degradation corrupts or hides new feedback or fails the action: E30A hides 30% of newly arriving observations, character noise (Pnoise), content truncation (Ptrunc), stale feedback (Pstale), and action failure (Pfail) are defined in Table 4.

##### Metrics and statistics.

We report full task success rate; partial completion does not count as success (success criteria in Appendix B.2). A and C10 are paired by task ID, and a task-level bootstrap with 20,000 resamples estimates the 95% interval of the difference; in multi-seed aggregation, the whole-group results of the same task are retained, so the interval does not cover the population uncertainty of training seeds. The intervals are pointwise, with no multiple-comparison correction (Appendix B.4).

#### 4.2 Ablation study

> 图 2: Four-group component ablation on WebShop 4B (three-seed mean success rate). A: full-observation GRPO; M10: masks tool observations only; S10: filters the next response only; C10: both. Conditions: Clean (no perturbation), E70H (70% of old observations masked), T1 (only the latest turn’s observation kept), B05K (500-token tool budget), S1 (old observations replaced by summaries). ScienceWorld results and T3/W1 in Appendix Table 14; per-seed results are in Appendix Table 15.

##### Masking alone (M10) is unreliable across environments.

As shown in Figure 2, on WebShop M10 brings large gains over the baseline A: the T1 success rate rises from 4.60% to 38.40%, and B05K and S1 improve by 28.93 and 27.00 points—so in this environment, training with masking already delivers much of the degraded-context gain. On ScienceWorld, however, M10 falls below A under all eight conditions. Masking alone is therefore unreliable on its own, consistent with the concern raised in Section 3.2.

##### Next-response filtering provides protection.

Adding next-response filtering to masking (C10) reverses this: on ScienceWorld, M10 falls below the baseline A, whereas C10 returns above A under all eight conditions (exceeding M10 by 41.66–42.33 points). On WebShop, C10 further exceeds M10 on the degraded conditions (paired 95% CIs all excluding zero, Appendix Table 16) and repairs the harm masking alone inflicts on Clean: M10 drops to 45.60% (below A’s 47.40%), while C10 returns to 48.80%. Mechanistically, the filtered responses are exactly those most sensitive to masking: under masked rescoring their log-probability drops by 0.17–0.34 nat/token, versus 0.011–0.035 for other exposed targets (Appendix E.7).

##### Masking still supplies the learning signal in C10.

S10 (filtering only) isolates the role of masking. C10 matches or exceeds S10 in both environments: on WebShop, C10 exceeds S10 on T1, B05K, and S1 by 27.60, 23.13, and 24.14 points, a gain attributable to masking; on ScienceWorld, C10 exceeds S10 on seven of eight conditions (tied on W1). Masking is therefore the source of the learning signal under degraded contexts, while filtering only makes that signal safe to use.

##### The default masking probability is optimal under all degraded conditions.

On WebShop seed 2, $p=0.1$ outperforms both $p=0.05$ and $p=0.2$ under all seven degraded conditions (Appendix Figure 4); on T1 the success rates are 12.4%, 44.4%, and 20.8% for $p=0.05/0.1/0.2$. Robustness is non-monotonic in $p$, reflecting a trade-off: increasing $p$ adds degraded-context training but also removes more training targets and increases the context shift, so a higher masking probability does not automatically yield stronger robustness. Full results are in Appendix Table 17. Section 5.3 analyzes why $p=0.1$ already suffices to produce ample degraded-context training of long-history responses.

Given these results, the main experiments in Section 4.3 use A as the baseline and C10 (masking probability $p=0.1$) as the main training configuration, unless otherwise stated.

#### 4.3 Main results

##### Full observation performance is generally better.

Under full observation, C10’s success rate exceeds A’s by 1.40, 2.33, and 0.22 points on WebShop, ScienceWorld, and DeepSearch-MH, respectively, all point estimates positive. The improvement is more pronounced on the 9B model, where full-observation success rate rises from 45.20% to 52.40%, with an interval of $[3.6,10.8]$ points that excludes zero. The only exception is ALFWorld: the baseline already reaches the ceiling, and C10 completes 4 fewer tasks; with few discordant pairs, the interval estimate is unstable. Overall, except for ALFWorld, where the baseline has already reached the ceiling, C10 outperforms A under full observation.

##### Substantial improvement under missing historical observations.

Under WebShop T1, the average success rate rises from 4.60% to 43.87%, with a difference interval of $[36.00,42.53]$ points; the gains across the three training seeds are 39.8, 42.2, and 35.8 points. The gain persists when older responses are also deleted: ALFWorld W1 rises from 16.42% to 63.43%, with an interval of $[38.06,55.97]$ points. On the 9B model, T1 rises from 0.00% to 44.80%, and all eight conditions in the table improve. Per-condition paired intervals are in Appendix C.3.

##### Gains transfer to perturbation forms unseen during training.

Training applies only placeholder masking to historical observations; this section tests whether the gains transfer to qualitatively different perturbation forms. Budget truncation (B05K) changes the observation retention rule, and summary replacement (S1) further changes the form of the retained content: summaries contain no placeholder used during training, yet WebShop S1 success rate still rises from 13.00% to 44.47%, indicating that the gain does not depend on the same masking form; budget-condition results are in Table 1. DeepSearch-MH E30A, averaged over two training seeds (seeds 2/3), rises from 32.72% to 37.72%, with an interval of $[3.06,7.00]$ points; ScienceWorld improves under both forms (S1 $+5.67$$[+0.67,+10.67]$, E30A $+6.67$$[+1.33,+12.33]$). The remaining combinations—WebShop E30A, ALFWorld S1 and E30A, and DeepSearch-MH S1—show no significant difference; the baseline itself is barely affected under these conditions, leaving little headroom (Section 5.1). Under character noise and content truncation, ScienceWorld improves under both and WebShop under noise; all remaining cases show no significant change except ALFWorld under truncation, which drops significantly ($-5.22$). Results are in Appendix C.

##### Computational cost.

VeilGRPO generates no additional trajectories for augmentation and requires no extra reward model or dependency identification model. Across the three WebShop training seeds, C10’s cumulative environment action count is lower than A’s (72.7k vs. 87.8k), and the average total training time is comparable (99.4 vs. 103.0 minutes). Because the per-seed timing differences vary in direction, we do not claim a consistent training speedup. Timing conventions and per-item statistics are in Appendix Table 3.

### 5 Analysis

This section answers three questions: what coverage gap full-observation GRPO leaves under degraded contexts (Section 5.1); how VeilGRPO’s update acts on these contexts (Section 5.2); and how training exposure and online behavior correspond to the ablation results in Section 4.2 (Sections 5.3–5.4).

#### 5.1 The coverage gap of full-observation training

Let $\psi_{F}(y,c)=\nabla_{\theta}\log\pi_{\theta}(y\mid c)$ and $\psi_{M}(y,\tilde{c})=\nabla_{\theta}\log\pi_{\theta}(y\mid\tilde{c})$. At an expansion point where clipping is inactive, the core gradient of full-observation GRPO is $g_{F}=\sum_{u}A_{u}\psi_{F}(y_{u},c_{u})/[B\max(L_{i},1)]$, with $L_{i}$ the number of targets in trajectory $i$. After one step $\theta^{\prime}=\theta+\eta g_{F}$, the log-probability change of the same target under a degraded condition is

| $\displaystyle\log\pi_{\theta^{\prime}}(y\mid\tilde{c})-\log\pi_{\theta}(y\mid\tilde{c})$ | (5) |
| $\displaystyle=\eta\,\psi_{M}(y,\tilde{c})^{\top}g_{F}+O(\eta^{2}).$ | 

The first-order effect of full-observation training on a degraded condition is determined by the cross-view inner product, whereas GRPO’s probability ratio and clipping constrain only policy changes within the same context and do not explicitly constrain this inner product; Appendix D.4 gives a shared-parameter counterexample where the inner product is negative. Thus, behavior learned under full observation is not guaranteed to persist in a degraded context. Below we first measure this cross-view relation directly, then examine its consequences in task success rate.

##### The learning directions of the two views diverge substantially.

On the iter24, iter49, and iter99 checkpoints of WebShop baseline A (seed 2), we compute the two core gradients, $g_{F}^{\mathcal{K}}$ and $g_{M}^{\mathcal{K}}$, on the saved rollout trajectories under a single masking draw at each $p=0.1$ and $0.2$, with the retained target set and advantage weights held fixed (protocol in Appendix D.6).

The two gradients differ only in conditioning context, and only trajectories with nonzero advantage participate. Only retained tokens whose prefix contains a masked observation (exposed tokens) affect the gradient difference; the remaining retained tokens have identical prefixes and identical gradient contributions in both views, so they do not affect the difference. The gradient cosine measures the alignment of the learning directions of the two views.

Empirically, exposed tokens account for 6.5%–60.5% of all nonzero-advantage retained tokens, yet drive a relative gradient change $\lVert g_{M}^{\mathcal{K}}-g_{F}^{\mathcal{K}}\rVert/\lVert g_{F}^{\mathcal{K}}\rVert$ of 0.43–1.58. Restricting to exposed tokens, the gradient cosine between the two views is only 0.17–0.28 across the six settings (Appendix Table 12), an angle of about $74^{\circ}$–$80^{\circ}$. Repeated computation within the same view yields a cosine of at least 0.9998, so the deviation is not numerical noise.

For responses under missing history, full-observation training provides only weak first-order transfer; this is precisely what the context term $\Delta g_{\mathrm{ctx}}$ in Section 5.2 supplements.

##### Mastered tasks fail widely under degradation.

On WebShop, taking the tasks that both A and C10 solve under full observation, under T1 A still solves only 0.00%, 5.98%, and 23.16% across the three training seeds, while C10 still solves 82.56%, 85.87%, and 87.01% (Appendix E.5). This gap appears on tasks where both methods have equal full-observation ability, so differences in full-observation success rate cannot explain the performance gap under degradation.

##### C10 is substantially more robust where the gap is large.

Figure 3 compares, across all 105 (environment, perturbation) conditions, the drop of each method relative to its own full-observation performance. Since each is measured against its own full-observation baseline, differences in full-observation ability are removed, and the comparison is of pure degradation. Among the 40 conditions where A drops by at least 10 percentage points, C10’s drop is smaller in all 40, with the average drop falling from 22.3 to 9.2 points. Across all 105 conditions, C10’s drop is smaller in 89; in the remaining 16, A’s drop is under 5 points and the gap between the two is at most 2.3 points. By environment, A’s average drop on WebShop, ALFWorld, and ScienceWorld is 16.5, 11.8, and 11.0 points, respectively, versus 4.1, 5.7, and 6.5 for C10; on DeepSearch-MH the two are only 1.5 and 1.2 points. This also explains the source of cross-task outcome differences: where A itself is barely affected, room for improvement is limited; once A shows a clear gap, e.g., ALFWorld W1 with a drop of 83.6 points, C10 greatly reduces the degradation, raising the success rate by 47.01 points.

> 图 3: The drop of A and C10, each relative to its own full-observation performance (percentage points). Each point is one (environment, perturbation) condition, 105 in total; the dashed line marks equal drops, and the shaded region below it indicates where C10’s drop is smaller. WebShop T1 and W1 (which also deletes older responses) are annotated. WebShop uses the mean over three training seeds; the others use seed 2. Condition definitions are in Table 4.

#### 5.2 The update structure under the degraded view

VeilGRPO updates directly in the degraded context: at $\theta_{0}=\theta_{\mathrm{old}}$, the gradient of Eq. (4) is

| $g_{M}=\sum_{u\in\mathcal{K}}\frac{A_{u}\,\psi_{M}(y_{u},\tilde{c}_{u})}{B\max(K_{i},1)}.$ | 

This gradient is the object of the rest of this section: we first ask what update it performs on the policy (Eq. (6)), then how it differs from the full-observation gradient $g_{F}$ of Section 5.1 (Eq. (7)).

##### Signed distillation and task signal.

To see what $g_{M}$ does to the policy, fix a full prefix $c$ and its masked view $\tilde{c}$. At this prefix the sampled token $y$ follows the frozen full-view policy $q$; let $w(y)$ be the mean of the coefficient $A_{u}/[B\max(K_{i},1)]$ in $g_{M}$ given $y$, and $\bar{w}=\mathbb{E}_{q}[w]$. The prefix’s contribution to $g_{M}$ is then $\mathbb{E}_{q}[w\psi_{M}]$ with $p_{M}=\pi_{\theta}(\cdot\mid\tilde{c})$; splitting $w=\bar{w}+(w-\bar{w})$ gives

| $\displaystyle\mathbb{E}_{q}[w\psi_{M}]={}$ | $\displaystyle-\bar{w}\,\nabla_{\theta}D_{\mathrm{KL}}(q\|p_{M})$ | (6) |
| $\displaystyle+\mathbb{E}_{q}\bigl[(w-\bar{w})\psi_{M}\bigr].$ | 

The first term is distillation toward the sampled tokens $q$ with coefficient $\bar{w}$, the expected task outcome at this prefix: a positive outcome pulls the masked-view policy toward the full-view behavior, a negative one pushes it away. The second term is the within-prefix credit assignment among the sampled tokens (above $\bar{w}$ up, below down), not distillation. VeilGRPO thus reuses full-view behavior weighted by task outcome with a signed coefficient, rather than imposing a fixed-positive-coefficient consistency constraint on all prefixes. The derivation and logit form are in Appendices D.2 and D.3.

##### Three-term decomposition relative to A.

To compare $g_{M}$ with $g_{F}$ term by term, let $v_{u}=\psi_{F}(y_{u},c_{u})$ be the full-context score and $\delta v_{u}=\nabla_{\theta}\bigl[\log\pi_{\theta}(y_{u}\mid\tilde{c}_{u})-\log\pi_{\theta}(y_{u}\mid c_{u})\bigr]_{\theta_{0}}$ the score difference between the masked and full contexts, so that $\psi_{M}(y_{u},\tilde{c}_{u})=v_{u}+\delta v_{u}$. Let $\lambda_{u}^{0}=1/[B\max(L_{i},1)]$ and $\lambda_{u}^{M}=1/[B\max(K_{i},1)]$ denote the within-trajectory normalization coefficients before and after filtering, and let $\mathcal{D}=\mathcal{I}\setminus\mathcal{K}$ be the set of filtered-out targets, with $\mathcal{I}$ the set of all training targets. With data and parameters fixed, splitting $\mathcal{I}$ into $\mathcal{K}$ and $\mathcal{D}$ gives

| $g_{M}-g_{F}=\Delta g_{\mathrm{del}}+\Delta g_{\mathrm{norm}}+\Delta g_{\mathrm{ctx}},$ | (7) |

| $\displaystyle\Delta g_{\mathrm{del}}$ | $\displaystyle=-\textstyle\sum_{u\in\mathcal{D}}\lambda_{u}^{0}A_{u}v_{u},$ | 
| $\displaystyle\Delta g_{\mathrm{norm}}$ | $\displaystyle=\sum_{u\in\mathcal{K}}(\lambda_{u}^{M}-\lambda_{u}^{0})A_{u}v_{u},$ | 
| $\displaystyle\Delta g_{\mathrm{ctx}}$ | $\displaystyle=\sum_{u\in\mathcal{K}}\lambda_{u}^{M}A_{u}\,\delta v_{u}.$ | 

The three terms correspond to target deletion ($\Delta g_{\mathrm{del}}$: removing the gradient contribution of the filtered-out targets $\mathcal{D}$), renormalization ($\Delta g_{\mathrm{norm}}$: the coefficient rescaling as the number of retained targets decreases from $L_{i}$ to $K_{i}$), and conditioning-context change ($\Delta g_{\mathrm{ctx}}$: the gradient change from the score shift $\delta v_{u}$ of retained targets under the masked context). The derivation is in Appendix D.1. In Section 4.2, S10 introduces the first two terms, M10 the third, and C10 all three.

#### 5.3 Actual training exposure

##### Actual exposure far exceeds the nominal probability.

Masking persists within a trajectory, so a small per-observation probability accumulates over the history. Let $N_{t}$ be the number of earlier candidate observations before response $t$, and $e_{t}\in\{0,1\}$ indicate whether the immediately preceding observation is maskable; the probability that this response is retained and its prefix contains a masked observation is

| $P_{t}^{\mathrm{expose}}=(1-p)^{e_{t}}\bigl[1-(1-p)^{N_{t}}\bigr].$ | (8) |

At $p=0.1$ and $e_{t}=1$, $N_{t}=5$ and $10$ already give probabilities of 36.9% and 58.6%. The full 300 update records of the three C10 training runs confirm this accumulation: 27.20–29.01% of retained nonzero-advantage targets lie in a degraded context, filtering removes only 8.50–9.66%, and 62.71–68.41% of trajectories draw no mask at all. Thus $p=0.1$ trades a small amount of deletion for sufficient degraded-context training of long-history responses. The masking-probability comparison is based on a single training seed; the exposure statistics cover three training seeds, confirming that this configuration indeed produces degraded-context training objectives (Appendix E.6).

#### 5.4 Interaction behavior under degraded observations

##### New successes accompany the disappearance of repeated operations.

On WebShop T1, 86.87% of A’s episodes exhaust the turn limit and 59.40% exhibit adjacent repeated calls; C10 reduces these to 15.47% and 13.20%, respectively. Appendix Table 21 locates this difference on the same tasks: among the 601 C10-only-success pairs, A exhausts the turn limit in 94.68% of cases while C10 never does, and the average action count drops from 19.22 to 4.73. To reduce counting-opportunity differences caused by trajectory length, we compare only the equal-length prefix of each pair; the repetition rate still drops from 24.28% to 0.96%, consistently across the three training seeds. When old pages are invisible, A repeatedly executes the same operation, whereas C10 keeps advancing the task.

##### More active re-retrieval after missing feedback.

Similar to the reduced looping on WebShop, C10 also recovers more actively under the E30A newly-arrived-feedback-missing condition on DeepSearch-MH. The fraction of episodes that immediately re-retrieve after missing feedback rises from 80.34% for A to 90.91% for C10. Since an episode may experience multiple missing-feedback events, counting by individual missing events gives a rise from 80.00% to 86.61%. This re-retrieval is not blind repetition: retrievals identical to the previous query account for only 4% of C10’s retrievals, indicating that it varies the query to actively recover the missing information rather than looping.

##### Scope of interpretation.

These behavior statistics are post hoc associations with success, not causal attributions, and the success-rate differences evaluate the overall configuration rather than individual gradient terms.

### 6 Conclusion

GRPO under full observation exhibits a coverage gap under degraded contexts: its learning direction transfers poorly—gradient measurements show that, for responses actually exposed to missing history, the learning directions under full and masked contexts largely do not overlap. VeilGRPO shows that this gap can be substantially narrowed at low cost: without extra environment interaction or auxiliary models, it reuses existing trajectories and only randomly masks tool observations and filters the immediately following responses at the update stage.

Empirically, across four environments and 105 perturbation conditions, VeilGRPO outperforms the baseline under full observation in most cases while substantially improving robustness under degradation. Larger gains appear where the baseline gap is larger (its drop is smaller in all 40 conditions where the baseline drops by $\geq 10$ points). The gains also transfer to perturbation forms unseen during training (summary compression and missing newly-arrived feedback). At the component level, input masking provides the main gain, while next-response filtering removes targets lacking sufficient basis and protects full-observation performance, accompanied by a marked reduction in repeated operations.

Mechanistically, the degraded-view update implicitly reuses full-view behavior weighted by task outcome (signed distillation), rather than a consistency regularizer with a fixed positive coefficient. This establishes observation augmentation at the update stage as a simple and general route to improving the robustness of multi-turn GRPO agents.

### Limitations

VeilGRPO is positioned as a training-time augmentation: it reuses trajectories sampled under full observation and applies masking and filtering only at the update stage, rather than collecting degraded online trajectories. This design leaves a discrepancy between the training sequences and the true online history (especially when newly-arrived feedback is invisible), and gradient analysis on fixed trajectories cannot replace online interaction evaluation. Our online evaluation confirms the robustness gains; future work can extend to more realistic tool failures (e.g., those that simultaneously alter content, timing, and environment state).

Next-response filtering is a local heuristic that approximates evidence dependency by immediate adjacency. It may miss cross-turn dependencies, so that subsequent responses lacking sufficient basis are still trained, and may also mistakenly remove useful signals from responses that do not depend on the masked observation. The current implementation is a trade-off between simplicity and completeness; dependency-aware filtering warrants future exploration.

Our gradient decomposition targets the core surrogate objective on fixed data and is an identity-based diagnostic; it does not constitute a guarantee of task-return improvement or optimization convergence. The conclusions are limited to the evaluated GRPO configurations, models, environments, and observation perturbations.

We do not compare against interaction-time masking training or explicit cross-view consistency regularization (the former requires additional sampling per perturbation, the latter corresponds to a different training objective). Their relative merits await future study. Except for the WebShop 4B results (three seeds) and the two-seed DeepSearch-MH E30A aggregate, all other reported results are single-seed and do not support conclusions about cross-training-seed stability.
