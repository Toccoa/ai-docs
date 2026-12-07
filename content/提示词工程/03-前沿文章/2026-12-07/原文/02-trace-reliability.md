# 原文存档｜RLVR Makes Agents Win More, but Not Necessarily Reason More Reliably

> 来源：arXiv（EACL 2026 接收）　｜　日期：2026-12-03（arXiv 提交）
> 原文链接：https://arxiv.org/abs/2612.06002
> 说明：本文件为原文存档（arXiv HTML 清洗；行内公式按 alttext 以 $...$ 保留），供与中文译文对照。

---

### Abstract

Reinforcement learning from verifiable rewards (RLVR) can substantially improve the task performance of language and vision-language agents. Yet outcome gains do not reveal the quality of an agent’s visible reasoning.
In interactive settings, this concern extends across turns as observations and action outcomes accumulate, making it important to assess how reliably an agent maintains a running account of the ongoing interaction,
especially when its traces are used for human understanding or auditor oversight.
To address this need, we systematically evaluate reasoning traces from interactive agents throughout RLVR, with reasoning trace reliability as a multidimensional target operationalized by three rubrics:
grounding in the current observation, coherence between reasoning and the selected action, and temporal consistency with interaction history.
Empirical results show that task performance and trace reliability may improve together across training, yet within a fixed checkpoint, traces from higher-performing trajectories are often not materially more reliable.
Reliability also tends to decline toward later interaction turns, even in trajectories that ultimately succeed. Qualitative trace audits further show that agents often carry stale or unsupported task-state beliefs into later-turn reasoning after failed actions.
Together, these analyses clarify the limits of RLVR in producing reasoning that remains reliable throughout an interaction, even when it appears plausible, and identify where multi-turn oversight and efforts to recover trace reliability should focus11
1

Code: https://github.com/LukasWill/tracerigor.

††footnotetext: Corresponding Authors.

### 1 Introduction

Reinforcement learning from verifiable rewards (RLVR)
has produced large gains in task performance on various reasoning and agentic tasks, typically measured by benchmark accuracy, environment reward, or task success.
Yet it remains unclear whether these gains are accompanied by better generated reasoning traces.
That question matters because such traces are increasingly treated as accessible artifacts for debugging, auditing, and training-time oversight (Turpin et al., 2023; Bogdan et al., 2025; Korbak et al., 2025; Guan et al., 2026).
Recent related work has begun to examine whether reasoning traces generated under RLVR remain faithful, monitorable, or aligned with the model’s final outputs (Zhao et al., 2026b; Xiong et al., 2026; Nie et al., 2026), but has focused on single-response scenarios.

At the same time, RLVR has expanded beyond one-response reasoning benchmarks to interactive agents that act over multiple turns and receive feedback from dynamic environments (Wei et al., 2025; Wang et al., 2025).
This setting poses a challenge for single-response evaluations because a multi-turn trace forms a running account of (i) what the agent observes, (ii) why it acts, and (iii) how its reasoning evolves over time.
Capturing these dynamics requires evaluating the trace across turns.

Figure 1:
An evaluation framework for performance–trace reliability analysis under RLVR.
At periodically evaluated checkpoints, we collect multi-turn trajectories, log task outcomes, parse each model-generated response into a visible reasoning trace and an executable action, and use a judge to obtain turn-wise rubric labels for grounding, action coherence, and temporal consistency. We then analyze how task performance, judged trace reliability, and model internals relate and how these relationships change throughout RLVR.

To this end, we formulate reasoning trace reliability to assess how well an agent maintains this running account as the interaction unfolds (Fig. 1). We operationalize this construct through three complementary rubrics aligned with the agent loop: (i) Observation grounding asks whether the trace is anchored in the current observation (Ghosh et al., 2025; Xu et al., 2025); (ii) Action coherence asks whether it supports the ensuing action (Balasubramanian et al., 2025); and (iii) Temporal consistency asks whether it remains consistent with previous observations, actions, and reasoning as a new observation arrives (Lu et al., 2025). We then characterize how performance and trace reliability relate within RLVR checkpoints and, separately, how reliability changes across turns, at a finer resolution than prior checkpoint-level analyses (Xiong et al., 2026).

We apply this evaluation to Qwen2.5-based agents with 3B and 7B language models (Yang et al., 2024) and a 3B vision-language model (Bai et al., 2025) across four text and visual environments.
We find that the relationship between task performance and trace reliability does not follow a single monotonic pattern.
Across modalities and both tested model scales, task performance and average trace reliability can rise together across checkpoints. These aggregate gains could suggest that optimizing task success also improves the quality of individual reasoning traces.
However, within a fixed checkpoint, individual trajectories that perform better are at best only slightly more reliable, showing that learning to act and learning to maintain a reliable running account are not consistently coordinated.
As interactions progress, trace reliability generally declines, with temporal consistency particularly fragile in long-horizon agents and grounding weakest in visual agents.
Across training, the reliability gap between early and late turns often narrows as agents master the task but can widen again when performance regresses.

Qualitative trace audits show how this deterioration manifests: after failed actions, agents often retain stale or unsupported task-state beliefs into later reasoning, leaving subsequent traces locally coherent while proceeding from faulty premises.
We further analyze entropy and
attention allocation during trace generation,
asking whether more reliable traces coincide with lower uncertainty or
distinctive attention patterns.
These features shift broadly over training but rarely distinguish more- from less-reliable traces;
greater vision attention does not by itself certify grounded reasoning.

This work makes two contributions:
1) we formalize the ability of RLVR-trained agents to maintain a reliable running account of an unfolding interaction as reasoning trace reliability, and propose a corresponding framework for its multidimensional evaluation;
2) through comprehensive quantitative and qualitative analyses of five Qwen2.5-based agents across both modalities, we provide a fine-grained characterization of performance–reliability dynamics throughout training and interaction, and identify
focal points for multi-turn oversight and reliability-aware supervision alongside RLVR.

### 2 Related Work

### Faithfulness of reasoning traces.

Chain-of-thought prompting (Wei et al., 2022; Zhao et al., 2024) demonstrates that through explicit reasoning, a model’s task-solving capability can be improved; however, many studies caution that such intermediate text is not necessarily faithful.
Cue-articulation and perturbation analyses show that models may omit decisive cues or preserve answers despite changes to their stated reasoning (Turpin et al., 2023; Lanham et al., 2023; Chua and Evans, 2025; Madsen et al., 2024).
Other work studies causal roles of reasoning steps through counterfactual interventions, unlearning, and step-level influence-attribution analyses (Xiong et al., 2025; Tutek et al., 2025; Zhao et al., 2026a; Bogdan et al., 2025).
CoT can nevertheless be used as a fragile opportunity to monitor model (mis-)behavior (Baker et al., 2025; Korbak et al., 2025; Emmons et al., 2025a; Emmons et al., 2025b; Guan et al., 2026; MacDermott et al., 2025).
Most of these studies evaluate traces from fixed models at inference time; we extend this line of inquiry to RLVR by examining how reasoning trace reliability changes throughout training.

### RLVR for LLM/VLM agents and trace quality.

RLVR-based post-training (Shao et al., 2024; Yu et al., 2025) has expanded
from single-response problems to multi-turn, long-horizon scenarios
like search and tool use (Jin et al., 2025; Feng et al., 2025; Wang et al., 2025).
Several recent evaluations examine properties related to the faithfulness of RLVR-generated traces, such as reasoning–answer consistency, monitorability (Zhao et al., 2026b; Xiong et al., 2026), causal importance, and sufficiency (Yu et al., 2026);
complementary methods add faithfulness-, verification-, or factuality-aware objectives (Nie et al., 2026; Liu et al., 2026; Ren et al., 2026).
Most of this work, however, assesses these properties within a single generated response. Even if applied separately at every turn, those metrics do not assess whether successive traces together form a reliable running account as observations change, action outcomes arrive, and interaction history accumulates.
Xu et al. (2026) is a recent multi-turn exception, but focuses on local relations within each turn rather than consistency with the accumulated interaction history needed to track the evolving task state.
Chen et al. (2026) study contextual inertia in multi-turn conversations, where models retain earlier reasoning despite later corrections, and use reinforcement learning to improve updating.
More broadly, prior RLVR analyses relate performance and trace properties mainly
at checkpoint level (Xiong et al., 2026; Yu et al., 2026).
We extend this analysis to the trajectory and turn levels relevant to interactive oversight, examining within-checkpoint performance–reliability relations and changes in reliability across turns.

### 3 Reasoning Trace Reliability Evaluation Framework

We first describe the multi-turn agentic setting. We then introduce the framework in Figure 1 for evaluating reasoning trace reliability during multi-turn RLVR.

### 3.1 Multi-Turn Setting and Trace Collection

We study partially observed multi-turn agentic tasks in which an LLM/VLM-based policy $pi_\{theta\}$ receives a task instance $xsim p(mathcal\{X\})$ and interacts with an environment over multiple turns.
The agent observes only a partial textual or visual view of the environment state, following the POMDP perspective (Kaelbling et al., 1998).
At each turn $t$ , the policy samples $a_\{t\}simpi_\{theta\}(cdotmid h_\{t\},o_\{t\},x)$ , given the task $x$ , current observation $o_\{t\}$ , and windowed interaction history $h_\{t\}$ .
The output consists of a visible reasoning trace $z_\{t\}$ followed by an action string, from which an executable action $a_\{t\}^\{e\}$ is parsed.
The environment then returns a scalar reward $r_\{t\}$ as turn-level feedback and the next observation $o_\{t+1\}$ ; the agent’s objective is to maximize the expected discounted return.

At each evaluated checkpoint $c$ , we collect trajectories $tau=\{(o_\{t\},z_\{t\},a^\{e\}_\{t\},r_\{t\})\}_\{t=0\}^\{L_\{tau\}-1\}inmathcal\{T\}_\{c\}$ of length $L_\{tau\}$ . We denote the task performance signal by $G(tau)$ , instantiated as binary task success or, in dense-reward settings, cumulative environment reward $sum_\{t=0\}^\{L_\{tau\}-1\}r_\{t\}$ .
During the same validation trajectories, we record lightweight internal features as diagnostics over functional token groups: textual prompt tokens $P$ ,
visual tokens $V$ when present, visible-trace tokens $Z$ , and action-output tokens $A$ .
We derive entropy and attention-mass features over these groups and average them across turns for trajectory-level analyses (definitions and extraction details in App. D).

### 3.2 Operationalizing Trace Reliability

We evaluate trace reliability separately from task performance. Rather than attempting to exhaust all aspects of trace reliability, we instantiate it through three checks implied by the agentic loop:

1.

Observation grounding measures whether the visible trace $z_\{t\}$ is factually consistent with the current observation $o_\{t\}$ , helping identify unsupported claims.

2.

Action coherence assesses whether the executable action $a^\{e\}_\{t\}$ is logically supported by the preceding trace $z_\{t\}$ , rather than merely being paired with a reward-optimized action.

3.

Temporal consistency evaluates whether the trace updates its stated cross-turn
task-state beliefs
(e.g., what was achieved so far) in light of recent interaction history, rather than repeating stale or contradicted reasoning.

A post-hoc judge assigns each turn a binary label $q_\{tau,t\}^\{d\}\{in\}\{0,1\}$ for rubric axis $d\{in\}\{text\{grounding\},text\{action\},text\{temporal\}\}$ . The trajectory-level reliability score is

$Q^\{d\}(tau)=frac\{1\}\{L_\{tau\}\}sum_\{t=0\}^\{L_\{tau\}-1\}q_\{tau,t\}^\{d\}.$

Judge prompts and human-validation results assessing agreement with human annotations are reported in Appendix C.

### 3.3 Units and Estimands of Reliability Analysis

Building on these rubrics, we use two association estimands to characterize how task performance relates to trace
reliability during RLVR.

### Checkpoint-level co-movement.

We first ask whether checkpoint averages of $X$ and $Y$ move together over RLVR training.
For any trajectory-level quantity $X(tau)$ , let

$bar\{X\}_\{c\}=|mathcal\{T\}_\{c\}|^\{-1\}sum_\{tauinmathcal\{T\}_\{c\}\}X(tau).$

We measure this co-movement as

$r_\{mathrm\{ckpt\}\}^\{X,Y\}=operatorname\{Pearson\}_\{c\}left(bar\{X\}_\{c\},bar\{Y\}_\{c\}right).$

(1)

### Within-checkpoint estimand.

Our primary coupling estimand asks whether trajectories generated by the same policy checkpoint exhibit an association between $X$ and $Y$ .
For checkpoint $c$ , we compute

$rho_\{c\}^\{X,Y\}=operatorname\{Spearman\}_\{tauinmathcal\{T\}_\{c\}\}left(X(tau),Y(tau)right).$

(2)

Setting $X=G$ and $Y=Q^\{d\}$ tests whether higher-performing trajectories from the same checkpoint also have more reliable visible traces.

When a trajectory-level covariate may be a common driver of both performance and reliability, we report a rank-partialled estimate $tilde\{rho\}_\{c\}^\{X,Y\}$ controlling for that covariate (estimation details in App. E).

### 3.4 Training, Agents, and Benchmarks

### Training protocol and agents.

We use a PPO-based multi-turn RLVR framework with turn-aware credit assignment (Wang et al., 2025) to train LLM/VLM agents using environment-provided verifiable rewards.
The trace-reliability judge in Section 3.2 is applied only post hoc and is not part of the RL objective.
Following recent agentic works (Wang et al., 2025; Feng et al., 2025; Cheng et al., 2026),
we use Qwen2.5-3B/7B-Instruct (Yang et al., 2024) as LLM agents and Qwen2.5-VL-3B-Instruct (Bai et al., 2025) as the VLM agent.
We use a fixed interaction-history window of $K\{=\}5$ , following (Wang et al., 2025).
Agent responses follow the ReflAct scaffold (Kim et al., 2025), which prompts the agent to reflect on its current state relative to the task goal before emitting an action.
Training hyperparameters and configurations are given in Appendix A.

### Benchmarks.

We evaluate agents across text-based and visual multi-turn domains. In the text domain, ALFWorld evaluates long-horizon household instruction following using binary task success (Shridhar et al., 2021), whereas ScienceWorld evaluates multi-step scientific and procedural tasks using subgoal-based dense rewards (Wang et al., 2022). In the visual domain, Navigation evaluates object search in 3D embodied environments, where agents act from first-person observations using discrete navigation actions (Kolve et al., 2017; Yang et al., 2025b). Sokoban is a 2D grid puzzle in which agents use four cardinal actions to push boxes onto target locations,
making it a controlled setting for spatial-temporal state tracking (environment-specific settings in App. A.3).

### 4 Performance and Reliability Are Weakly Coupled in RLVR

This section examines how reasoning trace reliability evolves across RLVR checkpoints and whether improvements in task performance are accompanied by improvements in trace reliability.

### 4.1 Aggregate Co-Improvement Does Not Imply Trajectory-Level Coupling

Figure 2: Task performance and trace reliability co-evolve across training for all
five agents.
Per-checkpoint mean trajectory-level rubric scores (solid colored lines, shared left axis) are overlaid with task performance (dashed gray line, right axis).
Dashed red lines: OLS fits representing cross-checkpoint association between performance and composite reliability (the mean of three rubric scores), with Pearson $r$ annotated.

### RLVR improves task performance, but reliability gains are non-monotonic and modality-dependent.

Across the evaluated agents, task performance improves substantially over training (Fig. 2). For instance, mean cumulative reward rises from $-8.0$ to $+60.5$ in 3B SciWorld, while ALFWorld success rate increases from $8.6%$ to $85.2%$ .
Trace reliability also tends to improve across training, but its dynamics are non-monotonic: rubric scores typically rise early, then plateau, erode, or partially recover, as shown in Figure 2.
The weakest rubric also differs by modality.
In long-horizon text agents, temporal consistency is generally the slowest and lowest-scoring rubric,
whereas, in visual agents, grounding is the persistent bottleneck, consistent with prior evidence that VLMs may over-rely on language priors or semantic anchors rather than fine-grained visual evidence (Luo et al., 2025).

### Training progress explains part of the cross-checkpoint association.

To quantify the performance–reliability co-movement visible in the aggregate dynamics, we compute Pearson correlations across checkpoints,
where each point represents an evaluated checkpoint and both task performance and rubric scores are averaged over its evaluation trajectories.
The overlaid OLS fits in Figure 2 exhibit generally positive associations across checkpoints.
Because both quantities also vary with training progress, we regress each on training step and correlate the residuals, removing their linear dependence on training step. We compare each result with the raw correlation at the same unit: either checkpoint means or individual trajectories pooled across checkpoints.
This adjustment changes the associations, but not uniformly:
in 3B SciWorld, whose performance and rubric scores share a strong training trend, the associations weaken at both units,
whereas ALFWorld and the visual agents retain or even strengthen associations for selected rubrics (Table 10; full results in App. F.1).

### 4.2 Within-Checkpoint Associations Are Weak and Unstable

The prior analysis leaves a distinct question unresolved: under a fixed model snapshot, do higher-performing trajectories also contain more reliable reasoning traces? To quantify this association, at each validation checkpoint, we compute the trajectory-level Spearman correlation $rho_\{c\}^\{d\}$ (Eq. 2) between task performance and per-rubric score across trajectories generated under that checkpoint.

### The trajectory-level coupling is weak and unstable.

We notice that trajectory length is associated with both task performance and judged reliability. For example, in ALFWorld, successful trajectories terminate early, whereas failed trajectories commonly continue to the turn cap. Task performance is therefore negatively correlated with trajectory length ( $bar\{rho\}(log(1\{+\}L_\{tau\}),mathrm\{success\})\{=\}-0.68$ in ALFWorld). Across agents, length is also the dominant covariate of judged reliability ( $bar\{rho\}(L_\{tau\},Q)in[-0.52,-0.22]$ ; App. F.2), suggesting that longer trajectories tend to be less reliable. Controlling for length using the rank-partialled Spearman correlation substantially reduces the raw associations: the action-coherence correlation falls from $+0.40$ to $+0.08$ in ALFWorld, and the grounding correlation from $+0.45$ to $+0.15$ in Sokoban (cf. Table 1).

Table 1:
Mean within-checkpoint performance–reliability correlations before (raw $bar\{rho\}$ , gray parentheses) and after length control (controlled $overline\{tilde\{rho\}\}$ , black).
The final column reports the mean length–performance association,
$bar\{rho\}_\{L,G\}=bar\{rho\}!left(log(1+L_\{tau\}),G(tau)right)$ ;
negative values indicate lower task performance on longer trajectories.

Agents
Grounding
Action
Temporal

$bar\{rho\}_\{L,G\}$

Text agents

SciWorld-3B
$+0.10$ $(+0.17)$
$-0.09$ $(+0.02)$
$mathbf\{+0.15\}$ $(+0.22)$
$-0.01$

SciWorld-7B
$+0.02$ $(+0.02)$
$+0.05$ $(+0.22)$
$+0.07$ $(+0.13)$
$-0.25$

ALFWorld-3B
$+0.01$ $(+0.16)$
$+0.08$ $(+0.40)$
$+0.05$ $(+0.34)$
$-0.68$

Visual agents

Sokoban-3B
$mathbf\{+0.15\}$ $(+0.45)$
$+0.03$ $(+0.08)$
$+0.05$ $(-0.03)$
$-0.61$

Navigation-3B
$-0.04$ $(-0.08)$
$mathbf\{+0.20\}$ $(-0.01)$
$+0.03$ $(-0.10)$
$+0.11$

The remaining length-controlled correlations are generally weak from the first checkpoints on and oscillate rather than strengthening into a stable relationship (cf. Fig. 3), suggesting that RLVR does not consistently create a stable association. Taken together, these patterns show that better task performance is not consistently associated with more reliable traces. Full controls and checkpoint-wise results are reported in Appendices F.2 and F.3.

Figure 3: Weak performance–reliability couplings vary across checkpoints.
Each point represents the computed partial Spearman $rho$ between task performance and each rubric mean, controlling for trajectory length.

Figure 4: High- and low-performance groups generally show small, uncertain reliability gaps across checkpoints.
Within each checkpoint, trajectories are split into high- (blue) and low-performance (red) groups (success for ALFWorld; median score otherwise).
Solid lines: length-controlled composite reliability, with ribbons denoting $95%$ per-checkpoint confidence intervals; shading band: their gap, with pooled $Delta_\{mathrm\{len\}\}$ annotated with its $95%$ interval.

### High-performing trajectories are only weakly more reliable.

The weak correlations indicate a limited monotonic association but do not quantify how far apart high- and low-performing trajectories are on the $[0,1]$ reliability scale.

We further stratify trajectories within each checkpoint by task performance (success for ALFWorld; a median split on cumulative reward for others) into high- and low-performing groups, and ask a follow-up question: are high-performing trajectories more reliable on average? We therefore estimate the high $-$ low group gap in composite reliability (the mean of the three rubric scores); our estimator is controlled for length.
Figure 4 shows that the high- and low-performance curves remain close across checkpoints; on average, their composite gaps are small and positive ( $\{approx\}0.1$ ) on the $[0,1]$ scale. This proximity is not merely an artifact of averaging: the two reliability distributions overlap by $49$ – $82%$ , and,
for a randomly selected high–low pair, the high-performing trajectory has higher composite reliability only $55$ – $70%$ of the time,
where $50%$ corresponds to chance.
Moreover, for almost all agents, $83$ – $100%$ of low-performing trajectories still attain composite reliability of at least $0.5$ .
The per-rubric decomposition further reveals no dimension that consistently separates the two groups across agents (refer to Table 21 in App. F.4).
Full computation details and results are provided in Appendix F.4.

### 4.3 Trace Reliability Degrades Across Turns, With Rubric-Specific Fragility

Having established the weak coupling, we next ask how reliability evolves within a multi-turn interaction and identify which rubric dimensions account for any decline.

### Reliability is generally front-loaded.

To estimate the reliability trend throughout a multi-turn trajectory,
we compute the Spearman correlation between turn position and per-turn composite reliability and then average these correlations across trajectories (details in App. E.2).
Table 2 shows that the
composite estimate is negative for all agents, indicating that reasoning tends to be more reliable early in an interaction and to degrade on later turns.

Table 2:
Within-trajectory trends for rubric-specific and composite reliability.
More negative values indicate lower reliability toward later turns.
‡The positive
temporal trend is not interpreted as improved reliability because grounding remains near floor; see Appendix G.2.

Agent
Grounding
Action
Temporal
Composite

ALFWorld-3B
$-0.08$
$-0.15$
$mathbf\{-0.27\}$
$-0.19$

SciWorld-3B
$-0.17$
$-0.07$
$mathbf\{-0.23\}$
$-0.23$

SciWorld-7B
$+0.02$
$-0.08$
$-0.07$
$-0.13$

Sokoban-3B
$mathbf\{-0.18\}$
$0.00$
$+0.19^\{ddagger\}$
$-0.26$

Navigation-3B
$-0.03$
$mathbf\{-0.21\}$
$-0.02$
$-0.36$

### Temporal consistency leads the gradual decline in the long-horizon text regime.

Decomposing the within-trajectory trend by rubric dimension (Table 2), temporal consistency decays most strongly in the long-horizon agents, except SciWorld-7B, where no rubric clearly leads; ALFWorld shows the strongest decline ( $bar\{rho\}_\{text\{within\}\}\{=\}\{-\}0.27$ ).
The absolute reliability profiles further show a gradual erosion rather than a collapse: for example, ALFWorld’s composite reliability decreases from $0.91$ in the first third of the interaction to $0.78$ in the last (cf. Fig. 5).
This is consistent with
temporal consistency being evaluated against a growing, dynamic cross-turn history, while the other rubrics are more locally anchored in the current turn.

### The decay in visual agents is led by task-specific local failures.

For visual agents, temporal consistency is not the leading dimension.
Instead, Sokoban’s steepest decline is in grounding ( $bar\{rho\}_\{mathrm\{within\}\}\{=\}\{-\}0.18$ ), whereas Navigation’s is in action coherence ( $-0.21$ ; cf. Table 2).
Inspection of representative traces suggests distinct failure modes: the Sokoban agent increasingly repeats spatial claims (grounding scored $\{approx\}0.1$ ) that conflict with the evolving board, whereas the Navigation agent retains usable visual grounding ( $\{approx\}0.6$ ) but repeats action templates
that diverge from its stated corrective plans.
Thus, the most fragile
rubric seems to depend on the task-critical signal the agent fails to update during training.
Full per-turn profiles and
representative trace analyses are provided in Appendix G.2 and Appendix I.1, respectively.

Figure 5:
Per-rubric reliability profile
against normalized turn position for long-horizon text agents, averaged over all trajectories and checkpoints.

### 4.4 RLVR Tends to Compress Reliability Degradation Across Turns

The preceding analysis establishes a checkpoint-averaged
early-to-late decline in reliability.
We next trace this decline across RLVR to examine how it evolves,
including whether it ever flattens,
and what accounts for that evolution: reliability changes in early turns, late turns, or both.

### Late turns account for most of the decline and its evolution.

We track early-to-late reliability using the gap between the first and last five turns.
The two ends of the trajectory evolve differently.
In SciWorld-3B and ALFWorld, early-turn reliability either rises quickly or begins high and then remains comparatively stable, whereas late-turn reliability lags and changes more substantially over training (Fig. 6).
Thus, both checkpoint-averaged decay and most of its variation across training arise from the late turns.
Consistent with its steep positional decline in Table 2,
temporal consistency shows the largest early–late gap,
peaking early in training ( $Delta\{=\}\{+\}0.42$ for SciWorld-3B at step 50);
grounding and action degrade far less across turns.

### Compression often accompanies task improvement but does not imply absolute reliability gains.

In most cases, the gap gradually flattens as the agent masters the task but widens when performance regresses, as shown in Figure 6.
This is evident in ALFWorld: the temporal gap contracts to $+0.11$ at step 140 exactly as success peaks, then reopens to $+0.20$ – $0.28$ over steps 150–240 as success regresses to $0.60$ – $0.75$ , with early turns still held high but a late-turn drop.
SciWorld-3B shows comparable compression but seems not to suffer from that regression.
SciWorld-7B begins with a flatter profile, but temporal reliability subsequently erodes at both ends despite rising reward, even as the positional slope moves toward zero (cf. Table 2). Thus, the gap is largely governed by late-turn changes associated with task mastery, but compression alone does not establish improved reliability.

### 5 Mechanistic Correlates of Trace Reliability Dynamics

Beyond output-level analyses, we track cross-segment attention mass and token entropy during RLVR,
asking whether they explain the observed reliability dynamics or distinguish more- from less-reliable traces.

Figure 6: Early- and late-turn reliability across training.
Mean rubric scores over the first and last five evaluated turns. Solid and dashed curves denote the respective windows; ribbons show the corresponding gaps.

### Turn-wise decay is not explained by attention-mass accumulation.

Table 3: Turn-position associations with attention allocation and temporal consistency.
Entries report Spearman correlations with turn index, computed within each checkpoint and averaged across checkpoints.

Agent
$bar\{rho\}(text\{turn\},Z\{to\}P)$
$bar\{rho\}(text\{turn\},A\{to\}Z)$
$bar\{rho\}(text\{turn\},text\{temp.\})$

SciWorld-3B
$+0.30$
$-0.32$
$-0.20$

SciWorld-7B
$+0.27$
$-0.27$
$-0.13$

ALFWorld-3B
$+0.59$
$-0.51$
$-0.31$

Sokoban-3B
$+0.78$
$-0.80$
$-0.44$

Navigation-3B
$+0.82$
$-0.70$
$-0.54$

Because relevant evidence can become harder to select and use in long or distractor-rich contexts (Liu et al., 2024; Yang et al., 2025a),
one possible account of turn-wise reliability decay (Sec. 4.3) is attention crowding: as turns accumulate,
historical context claims an ever-larger share of the attention budget, leaving less attention for the immediately relevant trace,
thereby progressively weakening reliable reasoning.
Table 3 confirms the expected context-accumulation geometry:
trace-to-prompt attention climbs with turn position
and the complementary $A\{to\}Z$ share falls ( $bar\{rho\}in[-0.80,-0.27]$ ), while judged reliability drifts down over the same turns (Sec. 4.3), so the two co-drift by construction.

Our fixed history window ( $K\{=\}5$ turns) provides a direct test: once the context window fills,
the number of retained history turns no longer grows,
so history-attention mass should no longer increase; a decay driven by increasing attention mass should plateau as well.
The attention side behaves as expected: total $Z\{to\}P$ plateaus after the window fills, but temporal consistency continues to decline, as shown in Figure 7.
Thus, increasing attention mass is insufficient to explain the continued decay.
Such decay may instead reflect the model’s difficulty in representing and using increasingly stale, error-laden, or low-progress history, as suggested by our trace-trajectory audit in Section 6.

Figure 7: Within a rollout, attention saturates, but reliability keeps falling.
(a) Total reflection-to-prompt attention $Z\{to\}P$ rises then plateaus at the $K\{=\}5$ history window (dashed). (b) Temporal consistency keeps declining past the fill (pale gray: the OLS fits).

Figure 8: Rising vision attention does not certify grounded reasoning.
(a,b) Cross-checkpoint scatter of checkpoint-mean
reflection-to-vision attention $Z\{to\}V$ vs. grounding (one point per checkpoint, colored by training step).
(c) The same length-partialled within-checkpoint $rho(Z\{to\}V,text\{grounding\}\{mid\}L)$ plotted against training progress: $\{approx\}0$ at beginning and deepening negative as training proceeds.

### Which internal features distinguish more- from less-reliable traces?

No coarse internal feature consistently separates more- and less-reliable traces, as shown by the generally weak associations with composite reliability (see Table 29 in App. H.1).
The clearest correlate after controlling for length is action-token entropy $H^\{A\}$ in SciWorld agents ( $tilde\{bar\{rho\}\}approx\{-\}0.3$ ):
higher entropy accompanies lower reliability,
suggesting an association between greater uncertainty over action tokens and less reliable traces.
A more specific pattern emerges at the rubric level (see Table 30 in App. H.1). In SciWorld agents, lower $H^\{A\}$ and stronger action-to-trace attention $A\{to\}Z$ are most strongly associated with action coherence ( $tilde\{bar\{rho\}\}\{=\}-0.47\{/+\}0.35$ at 3B and $-0.35\{/+\}0.16$ at 7B), rather than the other two rubrics. These measurements thus appear to capture whether the model confidently selects an action that follows its preceding trace, but do not consistently distinguish whether the trace is grounded or temporally consistent in multi-turn interaction.

### More vision attention does not guarantee grounded reasoning.

The relationship between trace-to-vision attention $Z\{to\}V$ and average grounding differs across and within checkpoints: in Sokoban, $Z\{to\}V$ correlates positively with grounding across training ( $r\{approx\}\{+\}0.50$ ), but the association reverses within checkpoints after length control ( $bar\{rho\}_\{mathrm\{LP\}\}\{approx\}\{-\}0.16$ ); in Navigation, both associations are negative (cf. Fig. 8).
In both agents, trajectories with greater attention to the image do not show better grounding on average.
Thus, image-token attention quantifies allocation toward visual representations, but does not certify grounded reasoning;
this pattern is consistent with reports that VLMs can generate reasoning without authentic grounding (Jiao et al., 2026; Ye et al., 2026).
More broadly, these results suggest that attention quantity alone is less informative than which relevant evidence is selected and how it is used in reasoning.
Full vision attention audits are reported in Appendix H.3.

### 6 Qualitative Trace Audits Reveal False and Stale State Tracking

Here we examine how the cross-turn deterioration established in Section 4.3 appears during agent–environment interaction.
We audit the judged reasoning traces, tagging recurring patterns across $34\{,\}436$ judged text-agent turns and $3\{,\}524$ judged visual-agent turns. The most common behavioral pattern consists of agents acting on state claims that are unsupported, stale, or contradicted by recent feedback.
In SciWorld, $25.2%$ of judged turns contain unsupported progress or outcome claims, and $20.1%$ repeat failures without adapting the plan; in Sokoban, $56.9%$ follow a false premise coherently and $72.6%$ reverse a player/box/target relation relative to the image (full taxonomy in App. I.1). Under repeated failure, these local errors can consolidate into the templated loops quantified in Section 4.3, with late-training traces visibly converging toward such templates.

False premises separate grounding from action coherence.
In Sokoban, the agent asserts a relation among the player, box, and target, then selects an action that is consistent with that relation, even though the relation is visually incorrect (Fig. 9). In SciWorld, the analogous failure is an unsupported procedural or object-state claim.

Stale premises reveal belief-update failures after feedback.
The clearest temporal failures occur after invalid or blocked actions: even when the environment explicitly indicates that an action did not execute, the agent either proceeds as if the transition succeeded or over-generalizes the rejection to its overall strategy (Fig. 14 in App. I.3). Thus, temporal inconsistency is a local belief-update failure after corrective feedback rather than mere long-context forgetting.

Figure 9: Example Sokoban turns in which actions remain coherent with false or revised spatial premises that conflict with the board state.

Premise adjustment preserves local coherence without reliable state tracking.
At later checkpoints in Sokoban, the agent sometimes changes the stated spatial relation across adjacent turns to justify a new attempted move, even when the board state does not support the change. Together, the three case families show that locally coherent actions can follow from unsupported or outdated task-state beliefs, even as task performance improves under RLVR. An overseer would need the trace to track that state reliably across turns.

### 7 Conclusion and Implications

This work examines whether reasoning traces from RLVR-trained interactive agents remain reliable accounts of an unfolding interaction.
Our results show that RLVR can improve task performance and that the reliability of those traces improves on average,
but learning to act and learning to maintain a reliable verbalized account across turns prove largely separate achievements.
Reliability also degrades toward later turns, and qualitative audits show this fragility pattern appearing as stale or unsupported task-state beliefs that persist after repeated failed actions.

These findings have implications for the oversight of interactive agents.
A plausible trace can accompany a successful trajectory while still failing to maintain an accurate account of the task state.
Oversight should therefore pay particular attention to later turns and to the agent’s reasoning after repeated failed actions, when the agent may continue to reason from outdated or unsupported beliefs despite feedback from the environment.

Training could likewise encourage grounded traces and help agents revise their task-state beliefs after corrective feedback.
Direct trace supervision (Song and Zheng, 2026) is one direction to explore. Preliminary reward-shaping experiments show, however, that agents can learn wording that satisfies the judge without robust improvements in grounding or state tracking.
Such improvements should be assessed on held-out interactions to detect these shortcuts (Lin et al., 2026).

### Limitations

Our rubrics assess the observable reliability and practical usefulness of generated reasoning traces, not whether those traces faithfully expose the latent computations determining model behavior. They test whether a trace is grounded in the current observation, coherent with the selected action, and consistent with prior interaction. When a model more faithfully externalizes its computation, these criteria should make its traces more informative for oversight; however, because a model’s degree of process faithfulness is generally unknown, our evaluation does not depend on establishing it. The rubrics remain applicable at any level of faithfulness by measuring whether the emitted trace itself provides useful behavioral evidence, even when it may omit factors that shaped the model’s behavior or rationalize them after the fact. Our results therefore concern the usefulness of traces for oversight, rather than full process faithfulness (Turpin et al., 2023; Lanham et al., 2023).

Our operationalization deliberately simplifies trace quality to provide a tractable and consistent evaluation. Each dimension receives a binary per-turn judgment, although trajectory-level averaging can obscure error severity, localized but consequential failures, and evaluator uncertainty. Human validation supports the resulting measurements, but their bias may still depend on the chosen judge, prompt, and rubric definitions. The study provides evidence across five agent-training runs from one model family, spanning two language-model scales, one vision–language-model scale, and four environments, but does not estimate seed-level variability due to compute limits. All runs use the same RL framework and the ReflAct scaffold, and the 7B scale is tested only in ScienceWorld; recent multi-turn RL studies likewise train models of at most 7B parameters (Wang et al., 2025; Chen et al., 2026; Cheng et al., 2026). In preliminary reward-shaping attempts (App. B), the policy learned judge-compliant wording without robust improvements in grounding or task-state updating, and some variants lost task performance. Finally, our performance, trace, and internal-feature analyses provide diagnostic associations rather than causal mechanisms or validated deployment-time monitors.

### Acknowledgments

Jae Hee Lee and Stefan Wermter were supported by the German Research Foundation (DFG), project number 551629603.
The authors used AI tools for coding assistance with the analysis and plotting scripts, and for language editing of our own text in the manuscript. All research ideas, experiments, analyses, and conclusions are the authors’ own, and the authors have reviewed and verified all content.
