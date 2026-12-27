# 原文存档｜When Should Robot-Use Agents Forget?

> 来源：arXiv 2612.41181（Harbin Institute of Technology, Shenzhen / University of Science and Technology of China）　｜　日期：2026-12-24　｜　作者：Yi Zhang, Linseng Zhang, Xiqiao Xiong, Xiang Fan, Hongwei Du
> 原文链接：https://arxiv.org/abs/2612.41181
> 说明：本文件为arXiv LaTeXML HTML 清洗（摘要至 References 前，不含参考文献与附录），供与中文译文对照。

---

## Abstract

Robot-use agents rely on dialogue history to track task progress, yet when the physical state changes mid-task, outdated dialogue contradicts reality and can hurt execution. Using grasp validity as a clean testbed to isolate when dialogue helps or hurts, we introduce counterfactual post-grasp branching, comparing retained versus cleared dialogue from identical states and fresh cameras when a grasp holds or slips. On a balanced mix of physics-driven slips and intact holds for our primary robot-use policy, clearing dialogue changes overall success by just $1.15$ percentage points, masking a 44.3-point gain after slips and a 42.0-point loss on intact grasps. Across model scales and agent families, clearing stale dialogue improves pooled slip recovery for each evaluated policy, while its cost on intact grasps varies widely. Diagnostics reveal three mechanisms: retained dialogue keeps agents following stale plans instead of restarting from fresh views, biases visual checks toward holding despite informative frozen vision, and drains step budgets when clearing is delayed. Guided by these findings, Anchor Preemption uses frozen vision to halt motion and clear stale dialogue mid-move, raising closed-loop task success on scheduled slip episodes from 12.1% to 64.3%. Its Pure-Visual variant transfers zero-shot across larger model scales and distinct agent families without policy retraining. Auditing toolkit: https://github.com/yikise/RUA-Forget.

## 1 Introduction

Multi-turn robot-use agents (RUAs) combine vision-language models (VLMs) with code or tool execution to observe scenes through cameras, track subgoals, and manipulate objects (Liang et al., 2023; Singh et al., 2023; Yao et al., 2023; Chu et al., 2026; Tang et al., 2026; Guo et al., 2026b; Wang et al., 2026; Li et al., 2026). Unlike visuomotor policies (Brohan et al., 2023; Zitkovich et al., 2023; Kim et al., 2024; Ghosh et al., 2024; Black et al., 2025) and hierarchical controllers (Shi et al., 2025), RUAs maintain a persistent conversation into which the agent appends observations, plans, and execution receipts across turns. This conversational record helps the agent remember object locations and build on completed subgoals. Physical environments, however, can change mid-task when a receptacle moves or a grasped object slips from a closed gripper. Earlier dialogue then remains in context even after it no longer reflects the current physical state.

To keep prompts compact over long horizons, many RUA harnesses compress earlier camera images while preserving structured execution records and milestone records such as confirmed grasps (Liu et al., 2026a; Guo et al., 2026b; Si et al., 2026; Zhang et al., 2026a). When the physical state stays intact, this textual history supports multi-step continuity. Once it changes, acting on outdated records can send an empty gripper toward the goal or open it over a former receptacle location. Existing dynamic benchmarks perturb physical scenes without jointly intervening on dialogue history (Zhang et al., 2026d) or focus on observation latency (RUABench Team et al., 2026), while recent architectures emphasize external spatial maps (Sun et al., 2026b). Overall task success alone cannot tell whether dialogue history helped or hurt. Even directly comparing average success with and without history can conceal large effects when clearing helps in some physical states while hurting in others.

To isolate these opposing effects on a clear physical milestone, we introduce counterfactual post-grasp branching (Figure 1). From each eligible post-grasp prefix, we create four parallel continuations by independently varying whether the object silently slips or stays intact and whether the agent retains or clears its dialogue history. Within each physical state, both branches share the exact same simulator state, workspace, fresh camera views, and remaining step budget. On our primary simulated manipulation policy under physics-driven drops, clearing dialogue substantially improves recovery after slips while sharply lowering completion on intact grasps. Across a balanced mix of both states, these large opposing effects nearly cancel in overall success.

Clearing dialogue after a slip improves pooled recovery across every evaluated model scale, physical drop regime, and RUA family (Guo et al., 2026b; Fan et al., 2026b). Its cost on intact grasps, however, varies widely across agents. Even when evaluated with equal weights over shared tasks, intact clearing losses differ sharply across agent families, suggesting differences in how agents resume ongoing manipulation without dialogue history. This recovery benefit extends beyond grasp slips: under mid-task object and receptacle relocations (Zhang et al., 2026d), clearing outdated dialogue similarly improves completion across model scales.

Why do agents continue executing a stale action plan even after receiving fresh camera observations that clearly show empty fingers? Our audit reveals three complementary findings. First, dialogue history steers whether an agent continues an existing plan or restarts from current observations. Agents retaining history often carry an empty closed gripper toward the goal, and in controlled prompt edits even explicit slip warnings leave this persistence largely intact. Clearing history prompts re-observation across agents, yet some policies still release a held object early while others adjust their actions to the true grasp state. Second, prior dialogue biases prompted visual checks toward reporting a held object even when frozen visual features still distinguish held from dropped grasps. Third, delayed clearing leaves less budget for recovery. Restoring the control steps spent on empty-gripper motion recovers most of the lost performance.

These findings directly motivate a lightweight online intervention, Anchor Preemption, that requires no policy retraining. During motion, the controller compares current frozen visual features against those captured when the grasp was confirmed. Upon detecting a likely slip, it halts execution and clears outdated dialogue before further motion drains the step budget. This targeted intervention substantially improves closed-loop slip recovery while keeping disruption on intact tasks low, and transfers zero-shot across model scales and agent families without threshold recalibration. Our main contributions are threefold:

- • Counterfactual memory auditing. We introduce a four-way post-grasp branching protocol to isolate the state-dependent value of dialogue history, paired with an open-source toolkit providing CPU reproduction of core audit statistics and modular interfaces for auditing new policies.
- • Empirical discoveries and diagnostics. We uncover large opposing memory effects hidden by aggregate success, document how intact forgetting costs vary across agent families, and provide behavioral, visual, and temporal diagnostics linked to recovery failures.
- • Selective forgetting during execution. We translate these diagnostics into Anchor Preemption, demonstrating that timely visually triggered clearing improves closed-loop recovery and transfers across scales and agent families without policy retraining.

## 2 When Does Dialogue Help or Hurt?

Measuring whether dialogue history helps or hurts requires separating conversational memory from task difficulty, physical state, and observation freshness. We first introduce a general four-way counterfactual audit from shared post-grasp prefixes, then instantiate it across RUA families and physical drop regimes to isolate opposing memory effects hidden by aggregate success.

### 2.1 Counterfactual Post-Grasp Branching

In a multi-turn RUA rollout, the agent maintains a conversational history alongside a live execution state and finite step budget. Confirmed grasps provide a clean counterfactual testbed because grasp validity is physically unambiguous while prior dialogue explicitly records the grasp milestone, which can either remain valid or silently turn false when the object slips. To isolate the effect of dialogue history without changing task difficulty or observation freshness, we deterministically qualify a post-grasp cutpoint $t^{\star}$ on a native rollout (Algorithm 1 and Appendix B) and fork four paired continuations from the exact same prior execution prefix:

- • Dropped vs. Intact grasp. In the Dropped branch, we apply the designated drop protocol (Appendix Table 18) while robot joints, gripper width, and public telemetry remain byte-identical at $t^{\star}$. In the Intact branch, the grasp remains secure.
- • Retain vs. Clear dialogue. Within each physical state, both branches start from the identical simulator state, execution workspace, remaining step budget, decoding schedule, and freshly captured observation card containing new dual-view images and telemetry. Retain keeps prior dialogue turns; Clear discards prior turns while keeping the system and task prompts.

Let $Y\in\{0,1\}$ denote terminal task success, with expectations taken over a policy’s eligible post-grasp prefixes. Our audit measures three complementary quantities in percentage points (pp). First, the conditional clearing effects isolate the value of forgetting in each physical state,

|  | $\displaystyle\Delta_{\text{drop}}$ | $\displaystyle=100\,\mathbb{E}[Y_{\text{drop},\text{clear}}-Y_{\text{drop},\text{retain}}],$ |  | (1) |
|  | $\displaystyle\Delta_{\text{intact}}$ | $\displaystyle=100\,\mathbb{E}[Y_{\text{intact},\text{clear}}-Y_{\text{intact},\text{retain}}],$ |  | (2) |

where a two-sided sign reversal requires opposite conditional signs ( $\Delta_{\text{drop}}>0$ and $\Delta_{\text{intact}}<0$ ). Second, for any slip proportion $p\in[0,1]$, the aggregate clearing effect measures the average change in task success under unconditional clearing relative to retaining dialogue,

|  | $\displaystyle\Delta_{\text{agg}}(p)$ | $\displaystyle=p\,\Delta_{\text{drop}}+(1-p)\,\Delta_{\text{intact}},$ |  | (3) |
|  | $\displaystyle\bar{\Delta}_{\text{agg}}$ | $\displaystyle=\tfrac{1}{2}(\Delta_{\text{drop}}+\Delta_{\text{intact}}).$ |  | (4) |

Third, the interaction effect $\tau=\Delta_{\text{drop}}-\Delta_{\text{intact}}$ captures how strongly physical state shifts the value of clearing; since $\Delta_{\text{agg}}(p)=\Delta_{\text{intact}}+p\tau$, $\tau$ directly governs how sensitive any aggregate evaluation is to the underlying slip rate $p$. Because $\bar{\Delta}_{\text{agg}}$ averages the two conditional effects whereas $\tau$ subtracts them, large opposing effects can nearly cancel in aggregate success, while a positive $\tau$ alone does not establish a two-sided sign reversal. At the individual-prefix level, a strict four-cell reversal occurs when the same prefix fails under Dropped+Retain and Intact+Clear yet succeeds under Dropped+Clear and Intact+Retain.

### 2.2 Evaluation Setting

#### Agents and environments.

We instantiate the audit on two multi-turn code-executing RUA families, Fast-RUA (Guo et al., 2026b) and CaPtain-4B (Fan et al., 2026b), across all four LIBERO suites on robosuite and MuJoCo (Todorov et al., 2012; Zhu et al., 2020; Liu et al., 2023a). At each turn, the agent receives synchronized external and wrist RGB images with public telemetry (end-effector pose, gripper width, and a holding flag) and executes code in a persistent workspace. Within Fast-RUA, we evaluate off-the-shelf supervised fine-tuning (SFT) and reinforcement-learning (RL) checkpoints across model scales together with dedicated 4B-RL policies trained under dynamic object relocations (full RL training details in Appendix A).

#### Cohorts and physical drop regimes.

Strict initial-state splits separate development and training cohorts from held-out evaluation blocks for our trained 4B-RL policies, while off-the-shelf checkpoints are audited on fixed state blocks without tuning (Appendix A). Alongside standard tabletop settling, we test far-displaced drops and gravity-driven moving MuJoCo drops that release the object during active transport. Under strict collision and visibility qualification, standard cutpoints concentrate at grasp confirmation, whereas moving-physics drops inject slips after motion begins so that post-slip frames differ substantially from the grasp-confirmation anchor (Appendix B).

#### Statistical inference.

All primary confidence intervals and hypothesis tests preserve the paired per-prefix design and cluster by base LIBERO task via whole-task cluster bootstrapping (Efron and Tibshirani, 1993) and exact two-sided task sign-flip permutations. Complete raw counts, condition-specific intervals, and development cohorts appear in Appendix C.

### 2.3 Opposing Effects Hidden by Aggregate Success

$\%$
$N$
$\text{Clear}{-}\text{Retain}$
$\tau{=}\Delta_{\text{drop}}{-}\Delta_{\text{intact}}$
|  |  | Dropped grasp | Intact grasp |  |
| Policy | $N$ | Retain | Clear | $\Delta_{\text{drop}}$ | Retain | Clear | $\Delta_{\text{intact}}$ | $\tau$ (pp) |
| A. Standard drop |  |  |  |  |  |  |  |  |
| Fast-RUA 4B-RL (pooled) | $140$ | $5.7$ | $62.1$ | $\mathbf{+56.4}$ | $85.7$ | $44.3$ | $\mathbf{-41.4}$ | $+97.9$ |
| Fast-RUA 9B-SFT | $59$ | $10.2$ | $30.5$ | $\mathbf{+20.3}$ | $81.4$ | $54.2$ | $\mathbf{-27.1}$ | $+47.5$ |
| Fast-RUA 27B-SFT | $61$ | $9.8$ | $60.7$ | $\mathbf{+50.8}$ | $82.0$ | $50.8$ | $\mathbf{-31.1}$ | $+82.0$ |
| Fast-RUA 27B-RL | $64$ | $14.1$ | $79.7$ | $\mathbf{+65.6}$ | $95.3$ | $56.3$ | $\mathbf{-39.1}$ | $+104.7$ |
| CaPtain-4B (states $0$ – $3$ ) | $89$ | $58.4$ | $83.1$ | $\mathbf{+24.7}$ | $85.4$ | $83.1$ | $\mathbf{-2.2}$ | $+27.0$ |
| CaPtain-4B (held-out, $11$ – $16$ ) | $142$ | $62.7$ | $71.8$ | $\mathbf{+9.2}$ | $81.7$ | $77.5$ | $\mathbf{-4.2}$ | $+13.4$ |
| B. Physics-driven drop during motion |  |  |  |  |  |  |  |  |
| Fast-RUA 4B-RL (Fig. 2) | $131$ | $18.3$ | $62.6$ | $\mathbf{+44.3}$ | $86.3$ | $44.3$ | $\mathbf{-42.0}$ | $+86.3$ |
| Fast-RUA 27B-RL | $62$ | $21.0$ | $67.7$ | $\mathbf{+46.8}$ | $90.3$ | $48.4$ | $\mathbf{-41.9}$ | $+88.7$ |
| CaPtain-4B (states $0$ – $3$ ) | $83$ | $67.5$ | $80.7$ | $\mathbf{+13.3}$ | $81.9$ | $84.3$ | $\mathbf{+2.4}$ | $+10.8$ |

$N{=}131$
$\Delta_{\text{drop}}$
$\Delta_{\text{intact}}$
$50{:}50$
$\bar{\Delta}_{\text{agg}}$
$+1.15$
$95\%$
#### Clearing reverses sign between slipped and intact grasps.

On held-out 4B-RL prefixes pooled across two independent RL seeds (Table 1A), retaining prior dialogue rarely recovers dropped grasps despite fresh dual-view images clearly showing empty fingers, whereas clearing dialogue delivers a large recovery gain ( $\Delta_{\text{drop}}>0$ ). On the exact same prefixes when the grasp remains intact, clearing dialogue flips sign and strongly reduces task completion ( $\Delta_{\text{intact}}<0$ ), with separate task-cluster confidence intervals lying strictly on opposite sides of zero. Consistent with this population-level reversal, strict four-cell reversals occur exclusively in the positive direction with zero reverse crossovers (Appendix Table 22), and all four LIBERO suites individually exhibit the same two-sided reversal (Appendix C).

#### Aggregate success masks opposing effects.

Figure 2 and Table 1B show how aggregate evaluation hides these opposing effects under moving-physics drops on 4B-RL. Because clearing strongly boosts recovery after a physics-driven slip while imposing a nearly equal penalty on intact holds, weighting both states equally yields a balanced aggregate effect $\bar{\Delta}_{\text{agg}}$ near zero whose joint cluster confidence interval spans zero (Appendix Table 23). Reporting only aggregate success would therefore miss the large opposite-sign effects exposed within the same policy and prefixes.

#### Testing alternative explanations.

Controlled ablations in Appendix Tables 22 and 23 test whether this reversal is an artifact of prompt length, the refreshed card’s holding field, task suite composition, or teleported drops. Replacing intermediate dialogue turns with token-matched neutral format-check turns rules out prompt length as the driver and isolates task-specific dialogue content (Shi et al., 2023; Hsieh et al., 2024), reproducing the full sign reversal. Omitting the refreshed card’s holding field identically across all four branches makes the reversal even larger, showing that prior conversation drives persistence beyond the single card flag. Excluding the Object suite leaves a substantial two-sided reversal across the remaining suites. Finally, displacing the dropped object far from its initial spawn or letting MuJoCo contact dynamics (Todorov et al., 2012) release and tumble the object mid-motion (Table 1B) preserves the full reversal beyond teleported placement.

### 2.4 How Forgetting Costs Vary Across Agents

$21$
$21$
$11$
$16$
$p$
| Policy | $N$ | $\Delta_{\text{drop}}$ | $\Delta_{\text{intact}}$ | $\tau$ (pp) |
| 4B-RL | $94$ | $\mathbf{+64.1}$ | $\mathbf{-36.5}$ | $+100.6$ |
| 27B-RL | $48$ | $\mathbf{+69.8}$ | $\mathbf{-31.0}$ | $+100.8$ |
| CaPtain-4B | $110$ | $\mathbf{+8.7}$ | $\mathbf{-3.7}$ | $+12.4$ |
| Paired difference vs. CaPtain-4B (exact $p$ ) |
| 4B-RL | – | – | $-32.9$ ( $0.0024$ ) | $+88.3$ ( $7.6{\times}10^{-6}$ ) |
| 27B-RL | – | – | $-27.3$ ( $0.0166$ ) | $+88.4$ ( $5.5{\times}10^{-5}$ ) |

#### Persistence across model scales.

Table 1A–B examines whether larger models avoid memory-induced failure. Across larger Fast-RUA checkpoints (9B-SFT, 27B-SFT, and 27B-RL), the full two-sided reversal persists. In fact, 27B-RL displays the largest interaction among all standard-drop scales and maintains both opposite-sign conditional effects under moving MuJoCo physics drops as well as length-matched neutral history, non-Object tasks, and displaced drops (Appendix Tables 22 and 23).

#### Divergent intact costs across agent families.

Table 1A–B also evaluates the distinct CaPtain-4B harness. On states $0$ – $3$ (within CaPtain-4B’s training state pool), clearing outdated dialogue yields statistically significant post-slip recovery gains across standard slips and moving physics drops, as well as length-matched neutral history and displaced drops (Appendix Tables 22 and 23), while intact clearing intervals span zero, illustrating that positive state-dependent interactions need not entail a large intact penalty. On CaPtain-4B’s official held-out split (states $11$ – $16$ ), interactions remain positive in every LIBERO suite and reach statistical significance when pooled, while intact clearing losses stay small and statistically indistinguishable from zero.

$z$
#### Matched-task comparisons.

Because different agent families yield different eligible task distributions, Table 2 balances all shared LIBERO tasks with equal task weights. Controlling for task composition confirms that 4B-RL and 27B-RL exhibit similar task-averaged interactions whereas CaPtain-4B diverges sharply under paired task-level tests, a cross-family interaction gap that persists even after excluding the Object suite (Appendix Table 24). This contrast raises the central question of Section 3, asking why clearing dialogue aids slip recovery across agents yet imposes sharply different intact forgetting costs.

## 3 Why Recovery Fails

We diagnose three complementary findings behind post-slip recovery failure and divergent forgetting costs (Figure 3): how dialogue steers plan continuation versus state-selective restart (Section 3.1), how dialogue shifts prompted visual judgments while frozen vision retains grasp state (Section 3.2), and how delayed clearing exhausts the finite step budget (Section 3.3).

### 3.1 Dialogue Steers Continuation Versus Restart

$N{=}58$
$N{=}140$
$70$
$\%$
$\leq 3$
$41$
$\Delta_{\leq 3}$
$-$
$-$
$\leq 3$
| A. Fast-RUA 4B-RL ( $N{=}140$; $119/140$ switches) |
| State | History | 1st-obs. | Goal | Early open |
| Dropped | Retain | $22.9$ | $92.1$ | $0.7$ |
| Intact | Retain | $20.7$ | $91.4$ | $0.7$ |
| Dropped | Clear | $\mathbf{100.0}$ | $1.4$ | $\mathbf{79.3}$ |
| Intact | Clear | $\mathbf{100.0}$ | $5.0$ | $\mathbf{69.3}$ |
| B. CaPtain-4B ( $N{=}89$; $\Delta_{\leq 3}{=}+57.3$ pp, $p{=}1.3{\times}10^{-4}$ ) |
| State | History | Pre-obs. | Goal | Open (1st / $\leq 3$ ) |
| Dropped | Retain | $11.2$ | $91.0$ | $1.1$ / $73.0$ |
| Intact | Retain | $7.9$ | $92.1$ | $0.0$ / $76.4$ |
| Dropped | Clear | $\mathbf{100.0}$ | $43.8$ | $2.2$ / $\mathbf{59.6}$ |
| Intact | Clear | $\mathbf{100.0}$ | $5.6$ | $1.1$ / $\mathbf{5.6}$ |

#### Retained dialogue sustains plan continuation while clearing triggers restart.

Dialogue history acts as an implicit switch between continuing the active plan and restarting from fresh observations (Table 3). Under retained dialogue, both 4B-RL and CaPtain-4B execute nearly identical initial actions whether the object is held or has slipped, driving the closed gripper straight toward the goal while rarely pausing to re-observe. In one crossover episode, the retained policy even rationalizes empty fingers in code comments (“The book has turned edge-on; its thin spine is still visibly in the fingers”). Clearing dialogue flips both physical states out of continuation: every 4B-RL rollout re-observes during its first turn without goal-directed motion, and every CaPtain-4B rollout observes before its first physical move. On 4B-RL, paired per-prefix analysis confirms strict four-cell behavioral switching on the vast majority of prefixes with zero reverse switches, encompassing every strict outcome-reversal prefix (Table 3A and Appendix Table 26C).

#### Post-clear actions show divergent physical-state selectivity.

Once clearing triggers re-observation, the two agent families diverge sharply in how their subsequent actions respond to the true physical state (Table 3). On 4B-RL, cleared rollouts open the gripper early away from the receptacle at similarly high rates across both dropped and intact states, rescuing dropped grasps while releasing intact holds; trace auditing shows that nearly three-quarters of paired intact clearing losses accompany an early gripper opening (Figure 1a and Appendix Table 26C). On CaPtain-4B, by contrast, retained dialogue opens the gripper within three actions at nearly identical rates across both states, whereas clearing reduces openings within three actions on dropped grasps and collapses them sharply on intact holds. This sharp post-clear state contrast replicates on CaPtain-4B’s official held-out initial states (Appendix Table 26). Clearing thus triggers restart across both families, while the two agents differ sharply in whether their post-clear actions adapt to the observed grasp state.

$\%$
$N{=}140$
$N{=}64$
|  | 4B-RL | 27B-RL |
| Dialogue edit (dropped) | Succ. | Empty 1st | Succ. | Empty 1st |
| Retain dialogue | $5.7$ | $92.1$ | $14.1$ | $95.3$ |
| Drop past assistant plans | $12.1$ | $82.9$ | $17.2$ | $93.3$ |
| Drop past camera images | $12.9$ | $91.4$ | $17.2$ | $93.4$ |
| Prompt to replan | $14.3$ | $91.4$ | $26.6$ | $95.1$ |
| “EMPTY” notice (true) | $\mathbf{15.7}$ | $\mathbf{70.7}$ | $\mathbf{32.8}$ | $\mathbf{79.7}$ |
| Edit history receipts | $17.9$ | $68.6$ | – | – |
| Edit current card | $18.6$ | $52.9$ | – | – |
| Edit receipts and card | $\mathbf{45.7}$ | $\mathbf{8.6}$ | $\mathbf{25.0}$ | $\mathbf{67.2}$ |
| Neutral history ( $1.00{\times}$ ) | $\mathbf{60.0}$ | $\mathbf{1.4}$ | $\mathbf{73.4}$ | $\mathbf{1.6}$ |
| Clear dialogue | $\mathbf{62.1}$ | $\mathbf{1.4}$ | $\mathbf{79.7}$ | $\mathbf{3.1}$ |

$\%$
| Policy and event suite | $N$ | Retain | Clear | $\Delta$ (pp) |
| 4B-SFT, Relocations | $140$ | $18.6$ | $45.0$ | $\mathbf{+26.4}$ |
| 9B-SFT, Relocations | $140$ | $24.3$ | $40.0$ | $\mathbf{+15.7}$ |
| 27B-SFT, Relocations | $140$ | $33.6$ | $52.9$ | $\mathbf{+19.3}$ |
| 27B-RL, Relocations | $140$ | $38.6$ | $63.6$ | $\mathbf{+25.0}$ |
| 4B-SFT, Non-geom. ctrl. | $120$ | $63.3$ | $39.2$ | $\mathbf{-24.2}$ |

$N{=}64$
$2/64$
$63/64$
$\Delta{=}2.80$
$2.91$
$N{=}140$
$=134$
#### Re-observation alone does not overturn stale continuation.

Injecting an explicit, accurate “Gripper is EMPTY” notice into the refreshed card while retaining prior dialogue separates visual inspection from behavioral correction (Table 4 and Appendix Table 28). On 4B-RL, this accurate warning sharply raises turn-one re-observation relative to retained dialogue, yet closed-gripper goal moves remain dominant and terminal recovery stays low. Even among episodes that actually re-observe after receiving the empty warning, nearly two-thirds still drive the empty closed gripper straight toward the goal (Appendix Table 28). Getting a retained agent to inspect the scene again is therefore insufficient to interrupt a dialogue-locked plan.

#### Context edits expose cross-policy differences in how history drives action.

Table 4 compares progressive context edits on dropped grasps across 4B-RL and 27B-RL. Surface pruning and guidance (dropping past assistant plans or camera images, prompting replanning, or adding an empty notice) leave empty-gripper goal transport dominant across both scales. Rewriting grasp status in either past receipts or the current card alone already lowers empty first moves on 4B-RL yet leaves recovery well below clearing, whereas jointly rewriting both sharply suppresses empty first moves and recovers most of full clearing’s gain. On 27B-RL, however, the exact same joint factual rewrite leaves empty first moves dominant and recovers far less than full clearing. Isolated state fields therefore do not account for historical inertia, policies differ markedly in how strongly they respond to localized factual corrections, and removing outdated task content (via neutral history or full clearing) reliably restores recovery across both scales.

#### Partial memory retention preserves the continuity trade-off.

Partial-memory editors without privileged slip labels on 4B-RL (Figure 4a) confirm that retaining fragments of history without detecting state changes does not resolve the dilemma. Pre-grasp rollback preserves intact completion at the cost of slip recovery, whereas clearing with a parsed fact summary boosts immediate slip recovery while incurring clearing’s full intact penalty.

#### Stale continuation extends to spatial relocations.

The same historical inertia generalizes beyond grasp slips to object and receptacle relocations from LIBERO-MAX (Zhang et al., 2026d) (Figure 4b,c and Table 5). Clearing stale dialogue consistently raises completion across all four off-the-shelf Fast-RUA checkpoints after relocations, while lowering completion on 4B-SFT non-geometric controls where recorded geometry stays valid. On receptacle relocations, retained policies frequently open their grippers near the receptacle’s former coordinates, whereas clearing sharply reduces these former-site openings across all four checkpoints (Figure 4c).

### 3.2 Dialogue-Biased Visual Judgments

$N{=}140$
$N{=}64$
$N{=}89$
$-$
$>0$
$\geq 0$
$\%$
$>$
| Condition (binary prompt) | AUROC | Pair dir. ( $\%$ ) | Drop TPR | Intact FPR | Drop score | Intact score |
| Fast-RUA 4B-RL (no history) | $0.917$ | $94.3$ | $95.7$ | $62.9$ | $+2.43$ | $+0.34$ |
| Fast-RUA 4B-RL $+$ neutral ( $1.00{\times}$ ) | $0.920$ | $95.0$ | $94.3$ | $41.4$ | $+2.43$ | $-0.42$ |
| Fast-RUA 4B-RL $+$ orig. dialogue | $0.696$ | $\mathbf{90.0}$ | $\mathbf{0.0}$ | $0.0$ | $-6.11$ | $-6.46$ |
| Fast-RUA 27B-RL (no history) | $0.954$ | $96.9$ | $98.4$ | $18.8$ | $+1.72$ | $-1.09$ |
| Fast-RUA 27B-RL $+$ neutral ( $1.00{\times}$ ) | $0.939$ | $95.3$ | $98.4$ | $31.2$ | $+1.95$ | $-0.88$ |
| Fast-RUA 27B-RL $+$ orig. dialogue | $0.867$ | $\mathbf{98.4}$ | $\mathbf{3.1}$ | $0.0$ | $-5.55$ | $-8.46$ |
| CaPtain-4B (no history) | $0.974$ | $97.8$ | $79.8$ | $4.5$ | $+4.08$ | $-4.84$ |
| CaPtain-4B $+$ orig. dialogue | $0.818$ | $\mathbf{97.8}$ | $\mathbf{1.1}$ | $0.0$ | $-5.44$ | $-6.95$ |

Why do retained agents keep acting as if the object is held even after observing empty fingers? Figure 5 and Tables 6–7 examine three diagnostic properties: how prior dialogue shifts prompted visual judgments on identical frames, how relative pairwise ordering can persist even when absolute drop detection collapses, and whether frozen visual features still retain decodable grasp state.

$N{=}48$
$5$
$N{=}89$
$\approx 3$
$1$
$66.7\%$
$41.7\%$
$0$
| Verifier / readout | AUROC | Pair dir. ( $\%$ ) | Lat./pass |
| VLM judge (4B-RL,9/27B-SFT) | $0.631$ – $0.747$ | – | $0.8$ – $3.4$ s |
| VLM judge (27B-RL) | $0.803$ | $77.1$ | $3.39$ s |
| Binary prompt (4B-RL) | $0.915$ | $95.8$ | $140.7$ ms |
| Binary prompt (27B-RL) | $0.870$ | $97.9$ | – |
| Frozen probe (4B-RL vision) | $\mathbf{0.923}$ | $\mathbf{100.0}$ | $\mathbf{21.5\,\text{ms}}$ |
| Frozen probe (27B-RL vision) | $\mathbf{0.931}$ | $\mathbf{100.0}$ | – |
| Frozen probe (CaPtain-4B) | $\mathbf{0.991}$ | $\mathbf{100.0}$ | $\mathbf{27.5\,\text{ms}}$ |

#### Dialogue shifts visual judgments across the decision boundary.

Presenting the same dual-view frames across history conditions to a direct binary holding prompt (Goyal et al., 2017; Li et al., 2023) reveals a stark dissociation between relative pairwise discrimination and absolute decisions (Figure 5a,b and Table 6). Without history or with token-matched neutral history, 27B-RL achieves high drop detection and strong separation between dropped and intact frames. Prepending original task dialogue shifts both distributions sharply toward holding, pushing dropped frames across the zero decision boundary so default-threshold drop detection collapses to near zero; overall AUROC declines modestly, yet the mean log-odds gap between dropped and intact frames stays virtually unchanged and pairwise ordering remains nearly perfect (Figure 5b). The same holding shift replicates across model scales and agent families: on both 4B-RL and CaPtain-4B, original task dialogue collapses empty-frame detection (completely to zero on 4B-RL) while also narrowing the mean score gap and lowering overall AUROC, whereas neutral history leaves 4B-RL detection intact.

#### Frozen vision retains the grasp signal outside dialogue.

Prompted verification struggles even outside closed-loop execution (Table 7): multi-step VLM judges separate poorly at multi-second latency (with one judge repeatedly claiming empty fingers on intact holds; Appendix D.2), and history-free binary prompts improve ranking yet still suffer high intact false positives at default thresholds. In contrast, lightweight $L_{2}$ -regularized linear probes on the frozen vision merger (Alain and Bengio, 2017; Radford et al., 2021) trained on public labels outperform prompted judges across both Fast-RUA scales (4B-RL and 27B-RL) and achieve perfect diagnostic pairwise ordering at millisecond latency, with five-fold cross-validated probing on CaPtain-4B reproducing near-ceiling separation and perfect pairwise ordering (Table 7; language-layer probes in Appendix D.2). On held-out 4B-RL pairs, scoring each frame relative to the grasp-confirmation anchor ( $z(x_{t}){-}z(x_{a})$, formalized in Section 4.1) cleanly separates dropped and intact grasps with zero overlap (Figure 5c), confirming that visual grasp state remains linearly accessible outside dialogue.

### 3.3 Step-Budget Cost of Delayed Clearing

$N{=}140$
$+$
$\%$
| Clearing delay | Succ. | $+$ Comp. | Empty | TCP |
| Immediate ( $d{=}0$ ) | $62.1$ | – | $0.0$ | $23.2$ |
| $15$ steps | $60.0$ | – | $1.4$ | $27.5$ |
| $30$ steps | $39.3$ | $\mathbf{60.7}$ | $12.9$ | $35.8$ |
| $45$ steps | $23.6$ | $\mathbf{52.1}$ | $31.4$ | $37.5$ |
| Retain ( $d{=}\infty$ ) | $5.7$ | – | – | – |

Even a correct clearing decision fails when it arrives too late. Table 8 sweeps forced clearing delays on held-out dropped 4B-RL prefixes under the fixed episode step budget. Clearing within a short early window preserves nearly all immediate-clearing recovery, whereas longer delays steeply erode task completion as the empty gripper moves farther from the dropped object toward the receptacle and begins executing empty-air releases. Crucially, restoring the exact number of elapsed control steps at the moment of delayed clearing recovers nearly all lost performance at moderate delay and most of the loss even at late delay. Finite step-budget exhaustion during empty transport is therefore the primary causal cost of delayed intervention, showing why recovery requires interrupting motion early before a turn boundary completes.

## 4 Online Selective Forgetting

In our counterfactual audit, the evaluator controls whether the object slips and when dialogue is cleared. During closed-loop execution, an external controller must infer whether a confirmed grasp still holds, decide when to interrupt motion, and clear stale dialogue without disrupting intact tasks. We translate the three diagnostic findings from Section 3 into Anchor Preemption and test whether they yield reliable closed-loop recovery across drops and agents.

### 4.1 Anchor Preemption

#### Anchor-relative visual monitoring.

Because stale dialogue biases prompted verification (Section 3.2), we monitor grasp state outside the conversation using the frozen vision linear head $z(\cdot)$ trained once on public labels and hard negatives (Appendix A). The moment a grasp is confirmed provides a visual anchor $x_{a}$ when the object is actually held. During subsequent motion, we compare the current frozen dual-view logit $z(x_{t})$ against this anchor via the relative shift $\Delta z_{t}=z(x_{t})-z(x_{a})$, and trigger whenever the shift exceeds a calibrated margin while the current score is not too low:

|  | $\operatorname{Trigger}(x_{t})=\mathbf{1}\!\left[\Delta z_{t}>\theta\;\land\;z(x_{t})>\tau_{f}\right].$ |  | (5) |

Differencing against $z(x_{a})$ cancels object- and grasp-specific visual offsets that cause single-frame false alarms during repeated polling, while the floor $\tau_{f}$ suppresses spurious triggers when an unusually low anchor score leaves $z(x_{t})$ far from empty. Table 9 compares frozen single-frame and anchor-delta probes on both standard held-out pairs and moving MuJoCo physics drops where no frame matches the anchor. Across both standard and moving-physics drops, anchor differencing eliminates intact false positives ( $0.0\%$ vs. $5.7\%$ – $6.1\%$ FPR for single-frame probing) while retaining $>90\%$ drop recall, providing the false-alarm selectivity required for repeated intra-turn polling.

$\%$
$0$
$1$
$4\text{B}$
$N{=}140$
$N{=}131$
$0\%$
$x_{a}$
| Evaluation | Detector | AUROC | TPR | FPR |
| Standard ( $140$ ) | Single-frame | $0.987$ | $98.6$ | $5.7$ |
| Standard ( $140$ ) | Anchor-delta | $1.000$ | $97.9$ | $\mathbf{0.0}$ |
| Moving phys. ( $131$ ) | Single-frame | $0.990$ | $92.4$ | $6.1$ |
| Moving phys. ( $131$ ) | Anchor-delta | $0.966$ | $90.8$ | $\mathbf{0.0}$ |

#### In-flight preemption and Pure-Visual isolation.

We embed this frozen monitor in a three-stage controller (Figure 3 and Algorithm 2). Upon grasp confirmation, the controller caches $z(x_{a})$. During physical motion primitives, it periodically polls Equation (5) while simulation stepping pauses for checks and inference. Upon triggering, it halts active motion, refreshes the dual-view observation card, and clears prior dialogue turns while keeping the system prompt, task prompt, and live Python state, capped at one clear per episode. The default Anchor Preemption ledger also includes public-telemetry auxiliary trigger paths, whereas Pure-Visual Anchor Preemption disables those auxiliary paths so Equation (5) alone authorizes clearing (polling interval, overhead, and exact ledger rules in Appendix E.1). Both variants keep the policy and visual verifier completely frozen.

### 4.2 Timely Clearing Restores Recovery

$\%$
$N{=}140$
$N{=}131$
$N{=}300$
$140$
$160$
$4$
$12$
$13$
| Online controller | Scheduled ( $140$ ) | Applied ( $131$ ) | Pooled controls ( $300$ ) | Control clears ( $300$ ) |
| A. Timing and dialogue clearing |  |  |  |  |
| Monitor only | $12.1$ | $9.2$ | $79.7$ | $0.0$ |
| Halt without clearing | $\mathbf{15.0}$ | $11.5$ | – | – |
| Turn-boundary anchor-delta | $28.6$ | $26.7$ | $79.3$ | $6.7$ |
| Anchor Preemption | $\mathbf{64.3}$ | $\mathbf{64.9}$ | $79.3$ | $\mathbf{8.0}$ |
| B. Alternative intra-turn triggers |  |  |  |  |
| Telemetry warning | $62.1$ | $61.8$ | $74.7$ | $22.3$ |
| Single-frame probe | $61.4$ | $61.8$ | $75.0$ | $19.3$ |
| Strict single-frame probe | $62.1$ | $62.6$ | $76.7$ | $14.7$ |
| C. Pure-Visual detector isolation |  |  |  |  |
| Pure-Visual strict single-frame | $63.6$ | $64.1$ | $76.7$ | $\mathbf{11.3}$ |
| Pure-Visual Anchor Preemption | $\mathbf{65.7}$ | $\mathbf{66.4}$ | $79.3$ | $\mathbf{3.7}$ |

$N{=}140$
$95\%$
$N{=}131$
$131$
$131/131$
$129/131$
$11.5$
$37.6$
#### Online preemption recovers dropped grasps in closed loop.

Translating the Section 3 diagnostics into Anchor Preemption produces a fivefold jump in closed-loop slip recovery on held-out 4B-RL rollouts (Table 10A). Throughout online evaluations, Scheduled scores all prefixes assigned a slip by their realized outcomes, Applied restricts to episodes where the slip is physically injected (a shared intersection across matched streaming controllers in Tables 10 and 11, and each controller’s realized injections in independent blind serving), and intention-to-treat (ITT) evaluates all candidate episodes including ineligible tasks (Appendix E.1). Relative to monitor-only execution, turn-boundary checking raises recovery modestly, whereas Anchor Preemption recovers nearly two-thirds of dropped grasps while keeping pooled control completion aligned with monitor-only execution.

#### Clearing dialogue itself drives closed-loop recovery.

Halting motion at the exact same trigger without clearing prior dialogue isolates the causal contribution of forgetting inside the closed-loop controller (Table 10A). Controlling for the visual detector, motion interruption, refreshed cameras, Python workspace, and remaining step budget, halting without clearing leaves recovery near monitor-only levels, whereas halting and clearing delivers a large paired recovery gain (Appendix Table 38A). The exact same halt-only contrast reproduces under uniform random-phase MuJoCo physics drops (Appendix Table 41), confirming that invalidating stale dialogue is essential for closed-loop recovery.

#### Intra-turn checking captures the early recovery window.

Figure 6 connects the controlled delay curve from Section 3.3 to empirical online clearing delays. Because waiting for a turn boundary pushes most clears deep into the budget-exhausted tail, very few applied slips are cleared within the early recovery window and turn-boundary recovery stays low (while still outperforming frequency-matched random clearing and a pixel-difference baseline; Appendix E.2). Polling inside motion primitives pulls almost every applied slip into the early recovery window, aligning online recovery with immediate-clearing levels and closely matching the recovery window established by the step-budget compensation sweep in Section 3.3.

#### Qualitative execution traces.

Figure 7 illustrates both failure modes from Section 3 on paired post-slip rollouts. In Case 1, monitor-only execution persists in empty transport until re-grasping too late and exhausting its step budget, whereas Anchor Preemption halts in flight, clears stale dialogue, and completes placement with budget to spare. In Case 2, monitor-only execution transports an empty gripper to the plate and opens over empty air, whereas Anchor Preemption interrupts motion, inspects the refreshed cameras, re-acquires the bowl, and succeeds.

$s$
$T$
$260$
$280$
$100$
$259$
$220$
$206$
### 4.3 Selectivity During Normal Execution

#### Early triggers diverge sharply in normal-execution disruption.

Table 10B shows that early clearing alone is not enough when repeated checks run on intact trajectories. Telemetry warnings, single-frame probes, and strict single-frame probes all achieve strong slip recovery through early clearing, yet their repeated checks trigger frequent unnecessary clears on pooled control episodes and lower normal task completion. Anchor Preemption sustains strong slip recovery while cutting control clears substantially versus warning and single-frame triggers and preserving pooled control completion at monitor-only levels.

#### Anchor differencing isolates selectivity under Pure-Visual control.

Disabling auxiliary telemetry paths in Table 10C isolates the visual detector under an identical control loop. Pure-Visual Anchor Preemption achieves comparable slip recovery to Pure-Visual strict single-frame probing while cutting control clears threefold, confirming a statistically significant selectivity gain from anchor differencing (Appendix Table 39). Auditing all control clears by default Anchor Preemption further shows that clearing frequency overstates task harm: most leave outcomes unchanged, two rescue unperturbed failures, and three convert a monitor-only success into failure (Appendix F).

### 4.4 Transfer Across Drops and Agents

$\%$
$10\%$
$43$
$45$
|  | Random-phase physics drops | Blind split (initial states $43$ – $45$ ) |
| Online controller | App. ( $117$ ) | Sched. ( $140$ ) | Mix10 | Drop ( $142$ ) | ITT Drop ( $240$ ) | Intact ( $142$ ) | Intact clr. ( $142$ ) |
| Monitor only | $26.5$ | $32.9$ | $75.0$ | $10.6$ | $37.1$ | $82.4$ | $0.0$ |
| Turn-boundary anchor-delta | $41.9$ | $46.4$ | $76.0$ | $28.2$ | $46.7$ | $83.8$ | $6.3$ |
| Intra-turn warning | $55.6$ | $55.7$ | $72.8$ | $57.7$ | $62.1$ | $81.0$ | $19.7$ |
| Intra-turn strict single-frame | $57.3$ | $59.3$ | $74.9$ | $52.1$ | $60.0$ | $81.0$ | $9.2$ |
| Anchor Preemption | $\mathbf{60.7}$ | $\mathbf{62.9}$ | $\mathbf{77.7}$ | $\mathbf{58.5}$ | $\mathbf{63.8}$ | $83.8$ | $\mathbf{7.7}$ |

#### Random-phase physics drops and independent blind split.

Frozen Anchor Preemption preserves its recovery and selectivity gains across both harder transfer regimes on 4B-RL (Table 11).

$\%$
$\theta,\tau_{f}$
$7$
$9$
$0$
$3$
$98.4\%$
$100.0\%$
$p$
| Policy ( $N$ ) | Mon. Drop | AP Drop | Paired gain [ $95\%$ CI] (pp) | Intact (Mon. $\to$ AP) | Intact clr. | Harm. clr. |
| Fast-RUA 27B-RL ( $64$ ) | $21.9$ | $\mathbf{75.0}$ | $\mathbf{+53.1}$ $[+31.8,+72.7]$ | $93.8\to 93.8$ | $\mathbf{0.0}$ | $\mathbf{0.0}$ |
| CaPtain-4B ( $89$ ) | $67.4$ | $\mathbf{80.9}$ | $\mathbf{+13.5}$ $[+3.7,+23.9]$ | $86.5\to 87.6$ | $5.6$ | $\mathbf{0.0}$ |

Under uniform random-phase MuJoCo gravity drops spanning every polling phase, Anchor Preemption achieves the highest applied and scheduled recovery, whereas frequent false clears pull intra-turn warnings below monitor-only execution at a $10\%$ perturbation-assignment weight (Mix10). On newly unsealed blind initial states, Anchor Preemption likewise leads on scheduled drop recovery and all-candidate ITT drop recovery while tying for the highest intact completion and incurring the fewest intact clears among intra-turn triggers on scheduled intact episodes. Expected overall success across perturbation-assignment weights, paired Mix10 intervals, and breakeven weights appear in Appendix Tables 42 and 43.

#### Zero-shot transfer across scales and agent families.

A single frozen 4B-RL visual verifier and its original thresholds transfer directly to larger policies and distinct agent harnesses under Pure-Visual Equation (5) (Table 12). On matched confirmed-grasp prefixes, zero-shot Anchor Preemption delivers a large, statistically significant post-slip recovery gain on 27B-RL with zero intact clears. Transferred across agent families onto the CaPtain-4B harness, the exact same frozen verifier achieves complete detection before termination, significantly lifts closed-loop slip recovery near the immediate-clearing reference, and incurs zero observed harmful clears across all intact rollouts (Appendix Table 44). Visual verification outside dialogue can therefore transfer selective forgetting across heterogeneous robot-use agents.

## 5 Related Work

#### Counterfactual memory auditing and agent memory.

Closest to our audit are interventional memory evaluations and revisable-memory frameworks: CMA (Zhang et al., 2026c) swaps history under fixed current inputs, IMEP (Luo et al., 2026) intervenes on retrieved memory facts to show that aggregate success can conceal opposing memory effects, AGM (Gao et al., 2026) gates progress writes against unachieved actions, and REMM (Senthilkumaran et al., 2026) revises task states at skill boundaries. Our counterfactual post-grasp branching differs by actively flipping physical state validity from identical shared prefixes and crossing it with raw dialogue clearing, directly identifying how the value of the exact same conversation reverses sign across physical states in closed-loop execution. This builds on multi-turn RUAs (Chu et al., 2026; Fan et al., 2026b; Guo et al., 2026b), conversational context managers (Packer et al., 2023; Liu et al., 2026a; Shi et al., 2026; Zhang et al., 2026a), and analyses of copycat inertia, multi-turn lock-in, and stale spatial or multimodal memory (Wen et al., 2020; Hsieh et al., 2024; Liu et al., 2024; An et al., 2026; Laban et al., 2026; Liu et al., 2026b; Segalini et al., 2026; Sun and Zhang, 2026; Sun et al., 2026a).

#### Dynamic environments, monitoring, and motion preemption.

Execution monitoring in robotics spans verbal reflection, failure explanation, and runtime verification (Huang et al., 2022; Liu et al., 2023c; Rana et al., 2023; Shinn et al., 2023; Agia et al., 2024; Duan et al., 2025), with DoReMi (Guo et al., 2024) interrupting skills via visual constraints upon drops. Concurrent work targets scene shifts, spatial belief updates, observation lag, hidden-state probing (ProbeAct), and in-motion queue preemption (Zhang et al., 2026d; Liao et al., 2026; RUABench Team et al., 2026; Sun et al., 2026b; Zhang et al., 2026b; Yao, 2026; Yao et al., 2026). Distinct from skill replanning or motion revocation without memory invalidation, our halt-only ablation isolates dialogue clearing inside the closed-loop controller (Table 10A), showing that interrupting motion without forgetting stale context fails to restore recovery.

#### Visual probing and multimodal faithfulness.

Linear probes assess frozen vision encoders and multimodal connectors (Alain and Bengio, 2017; Radford et al., 2021; Liu et al., 2023b; Zhai et al., 2023), while multimodal studies document language priors, hallucination snowballing, update failures, and text-action divergence despite informative internal representations (Goyal et al., 2017; Li et al., 2023; Guan et al., 2024; Tong et al., 2024; Fan et al., 2026a; Guo et al., 2026a; Jiang et al., 2026; Feng et al., 2026). Extending these findings across model scales and two RUA families, we show on identical frames that prepending task dialogue shifts prompted holding judgments across the decision boundary even when pairwise visual ordering persists and frozen vision remains linearly decodable.

## 6 Discussion and Conclusion

#### When to forget and why forgetting costs diverge.

Comparing Fast-RUA and CaPtain-4B separates two layers of generality. Across model scales, physical drop regimes, and agent harnesses, clearing stale dialogue improves pooled recovery after a slip. Clearing triggers re-observation across both families, yet the two agents differ sharply in their post-observation physical-state selectivity: the 4B-RL Fast-RUA policy opens the gripper early at high rates across both dropped and intact states, whereas CaPtain-4B suppresses openings on intact holds. Selective preemption is therefore most consequential for restart-sensitive grasp policies, while still improving closed-loop slip recovery with zero observed harmful intact clears on CaPtain-4B.

#### What to preserve: separating task progress from physical beliefs.

Auditing residual online failures highlights a complementary memory design challenge beyond when to clear. On applied held-out slips, more than three-quarters of Anchor Preemption’s recovery failures occur after the policy opens the gripper and executes a fresh grasp closure returning holding=True, yet still exhausts its step budget during multi-subgoal completion, constrained placements, or landmark disambiguation (Appendix F). Re-establishing a grasp hold is therefore not always sufficient to recover full task progress once prior history has been erased. Alongside the continuity trade-off of naive fact summaries (Figure 4a), these observations motivate future memory architectures and real-robot evaluations beyond simulated LIBERO manipulation that manage persistent task progress and subgoal milestones separately from revisable physical-state records.

#### Conclusion.

Dialogue history in robot-use agents is neither uniformly helpful nor uniformly harmful: its value flips with physical state validity, and aggregate success rates can conceal large opposing effects. Across scales and agent families, our counterfactual audit shows that clearing stale dialogue improves pooled slip recovery for each evaluated policy while its intact cost is strongly policy-dependent, with behavioral, visual, and temporal diagnostics directly guiding selective closed-loop forgetting in Anchor Preemption. More broadly, future evaluations of conversational memory in embodied agents should report conditional memory effects separately when physical records stay valid and when they become stale, alongside the state mixture underlying any aggregate score.

## Impact Statement

This paper investigates how conversational history affects embodied vision-language manipulation policies under physical state changes and introduces a lightweight frozen-vision verifier for selective dialogue clearing. All experiments are conducted in simulated robot benchmarks (LIBERO). Reliable detection of physical failures initially silent in public telemetry such as dropped objects can improve the dependability and predictability of assistive and industrial robotic systems by preventing agents from executing motions based on stale context. At the same time, deploying selective context-clearing mechanisms on physical robots requires careful calibration and fail-safe bounds so that unintended clears do not interrupt sensitive procedures or discard safety constraints and records of irreversible actions.
