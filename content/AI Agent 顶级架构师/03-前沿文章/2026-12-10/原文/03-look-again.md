# 原文存档｜When to Look Again: Learning Observation Boundaries for Efficient Computer-Use Agents

> 来源：arXiv 2612.12163　｜　日期：2026-12-07
> 原文链接：https://arxiv.org/abs/2612.12163
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Computer-use agents (CUAs) often execute one GUI operation per model call, repeatedly processing a new screenshot and a growing interaction history.
However, a single observation can suffice to plan several consecutive operations.
For example, an agent can click a visible search field, type a known query, and press Enter in a single response without observing again.
An agent must therefore decide when it can continue acting and when it needs to look again, a decision we formulate as learning observation boundaries.
Existing training GUI trajectories do not indicate which operations can be grouped, and simply merging adjacent steps may force the agent to act before receiving the feedback it needs.
To address this, we introduce BoundaryTrace, which converts single-operation demonstrations into multi-operation supervision, using step-traced evidence to identify which operations can be grouped without a new observation and recording why each chunk ends.
The target model rewrites these chunks in its own style and is fine-tuned on the rewrites to learn when to observe again.
We then refine this policy through cost-aware reinforcement learning in interactive rollouts, with a reward that encourages fewer model calls while charging for every tool dispatch.
On OSWorld, the resulting LookAgain-CUA raises strict task success over the base model from 48.2% to 55.0% while making 31% fewer model calls at 46% lower inference cost.

### 1 Introduction

Figure 1: 
Observation boundaries in the GUI search task “Open the q3 report.” (a) Observing before every operation is reliable but redundant. (b) Selecting a result before viewing the results page requires guessing. (c) Grouping the search operations and observing before selection completes the task in two model calls.

Computer-use agents (CUAs) carry out natural-language instructions by interacting with graphical user interfaces (GUIs) through mouse and keyboard actions (Xie et al., 2024; Qin et al., 2025; Wang et al., 2025; Lu et al., 2026).
At each model call (one decision of the agent), a screenshot-based CUA uses the instruction, interaction history, and current screenshot to generate GUI operations for an executor to carry out before the next observation.
Running this loop one operation per call is costly: every operation requires its own new screenshot and model call, and because each call reprocesses the growing interaction history, cumulative input grows superlinearly with the number of calls (Figure 2(b)).
Although the interaction loop allows multiple operations per call, the open-weight agents we examine rarely use this capability.
On a subset of 50 OSWorld tasks, Qwen3.5-27B (Qwen Team, 2026), OpenCUA-32B (Wang et al., 2025), and EvoCUA-32B (Xue et al., 2026) execute multiple operations in only 2.43%, 2.91%, and 6.06% of their calls under their original prompts, and these rates remain low even when they are explicitly prompted to execute several operations per response (Figure 2(a)).

However, not every GUI operation requires a new screenshot.
An agent can continue acting when its next operation is already determined by the task and the information it has observed.
For example, in the search task in Figure 1, the initial screenshot and task instruction determine three operations: clicking the visible search field, typing the report name, and pressing Enter.
The agent can issue all three operations in one response, then observe the search results before deciding which one to select.
An observation boundary occurs when the agent ends a response and receives a new screenshot.
A boundary can be removed when the operations after it are already determined by information available at the start of the response.
In the same 50 Qwen3.5-27B trajectories, 35.4% of eligible observation boundaries meet this criterion, and removing them without changing the executed operations would reduce model calls by 32.7% and input tokens by 42.2%.

Realizing these potential savings requires learning which observation boundaries can be removed.
Existing computer-use datasets, such as AgentNet (Wang et al., 2025), record one operation per step and do not indicate which operations could have been decided from an earlier screenshot.
Simply merging adjacent successful steps is unreliable: in Figure 1(b), merging the result-selection step with the preceding search operations would force the agent to choose a result before seeing the results page.
Reliable supervision must therefore justify each operation in a multi-operation chunk with information available when the chunk starts, and record why the chunk ends.

(a) Multi-operation calls are rare

| Agent |
| Prompt |
| 𝐒𝐑SR (%) |
| Ops/call |
| Chunk (%) |
| Qwen3.5-27B |
| Original |
| 46.046.0 |
| 1.031.03 |
| 2.432.43 |
| Guided |
| 48.0↑2.048.0_{ {[rgb]{0.4336,0.4883,0.3125}2.0} } |
| 1.05↑0.021.05_{ {[rgb]{0.4336,0.4883,0.3125}0.02} } |
| 5.19↑2.765.19_{ {[rgb]{0.4336,0.4883,0.3125}2.76} } |
| OpenCUA-32B |
| Original |
| 24.024.0 |
| 1.011.01 |
| 2.912.91 |
| Guided |
| 24.0±0.024.0_{ {[rgb]{0.45,0.45,0.45}0.0} } |
| 1.04↑0.021.04_{ {[rgb]{0.4336,0.4883,0.3125}0.02} } |
| 3.86↑0.953.86_{ {[rgb]{0.4336,0.4883,0.3125}0.95} } |
| EvoCUA-32B |
| Original |
| 50.050.0 |
| 1.061.06 |
| 6.066.06 |
| Guided |
| 34.0↓16.034.0_{ {[rgb]{0.7539,0.2227,0.168}16.0} } |
| 1.07↑0.021.07_{ {[rgb]{0.4336,0.4883,0.3125}0.02} } |
| 7.27↑1.217.27_{ {[rgb]{0.4336,0.4883,0.3125}1.21} } |
(b) Input grows with model calls

(c) Removable boundaries

Figure 2: Motivation study on a 50-task OSWorld subset.
(a) Strict success, complete operations per call, and chunk ratio of three agents with their original prompts and with the guided prompt.
(b) Cumulative input tokens versus model calls for Qwen3.5-27B before and after offline boundary removal.
(c) Removable-boundary fractions and potential input-token reductions, grouped by the operation following each boundary.

To build such supervision, we introduce BoundaryTrace, an evidence-grounded observation-boundary construction pipeline that converts single-operation demonstrations into multi-operation chunk targets.
BoundaryTrace groups consecutive operations only when information available before execution justifies them, and records why each chunk ends.
Each operation is linked to its supporting evidence and to the source of that evidence, either a demonstration step or the task instruction.
This step-traced evidence lets programmatic checks reject claims that cite screenshots unavailable to the agent.

The BoundaryTrace chunks specify which operations to execute and where to stop, but their reasoning style comes from the construction models rather than the target model.
Moreover, training a capable agent on another model’s demonstrations can impair its existing skills. For example, one epoch on AgentNet reduces the OSWorld success rate of UI-TARS-7B from 26.3% to about 10% (Jung et al., 2026).
We therefore let the target model rewrite each chunk in its own style and format while preserving the demonstrated operations and the reason for stopping.
Supervised fine-tuning (SFT) on these rewrites yields BoundaryTrace-SFT, which is trained to decide when to continue within a response and when to stop for a new observation.

While this supervision teaches the agent where to place observation boundaries, it does not expose the agent to the consequences of its own boundary decisions.
We therefore refine BoundaryTrace-SFT through interactive reinforcement learning (RL) to obtain LookAgain-CUA (hereafter LookAgain).
Task rewards alone, however, do not distinguish between equally successful trajectories that require different numbers of observations.
We address this with a cost-aware reward that penalizes model calls and tool dispatches, with both penalties weighted by the task score.
The call penalty favors removing redundant observations, the dispatch penalty discourages padding responses with unnecessary operations, and the score weighting discourages sacrificing task success merely to save calls.

In summary, our contributions are as follows:

1. 
Evidence-grounded observation-boundary supervision.
We formulate observation-boundary learning through pre-execution support and introduce BoundaryTrace, which constructs multi-operation supervision from single-operation demonstrations by justifying each removed boundary with step-traced evidence and recording why each chunk ends.

2. 
Learning when to observe again.
We use self-refined SFT to teach the target model when to continue acting within a response and refine this policy through cost-aware RL.
The reward encourages fewer model calls while charging for every tool dispatch, with both terms weighted by the task score.

3. 
Observation-efficient computer-use agent.
On OSWorld, LookAgain-CUA raises strict success over the base model from 48.20% to 55.03% while making 31.3% fewer model calls at 45.9% lower inference cost.
Dispatches per task barely change, indicating that the savings come from fewer observations.

### 2 Related Work

#### Acting with adaptive observation.

Deciding when to observe again has been studied in sequential decision-making.
For example, hierarchical policies and temporal abstractions allow agents to execute multiple actions between decisions (Sutton et al., 1999; Biedenkapp et al., 2021).
In robotics, action chunking has been explored through action-sequence prediction (Zhao et al., 2023), bidirectional decoding (Liu et al., 2025), adaptive chunk lengths at inference time (Liang et al., 2026; Xu et al., 2026), and reinforcement learning over chunked action spaces (Li et al., 2025).
Another line of work studies when agents should obtain new observations, particularly when observations are costly (Heemels et al., 2012; Nam et al., 2021; Holt et al., 2023; Zhou et al., 2024a).
Closer to our setting, SPACE learns variable-length chunks for language agents using skills induced from successful trajectories in ALFWorld and ScienceWorld (Yang et al., 2026).
We instead construct boundary supervision from single-operation GUI demonstrations and justify each grouped operation with information available before execution.

#### Multi-action computer-use agents.

Several CUAs execute multiple GUI operations per model call, and they differ in how they decide where a response ends.
The simplest strategies, such as fixed routines or operation caps, can reduce calls but do not explicitly account for when new observations are needed.
Programmatic approaches such as ActionEngine instead rely on reusable application knowledge to execute longer workflows with fewer model calls (Zhong et al., 2026).
Other approaches allow batching when actions are independent of environment feedback (Zhou et al., 2026) or when runtime checks confirm that actions can proceed (Zhang et al., 2025).
Action grouping can also emerge from task-reward RL under a limited budget of model calls (Wang et al., 2026).
On the data side, OSWorld-Human annotates which human actions can be grouped to measure execution efficiency (Abhyankar et al., 2025), and OpenCUA aligns each demonstrated operation with the last visually distinct observation before it, although its agent typically executes one operation per call (Wang et al., 2025).
We instead train the agent to place its own observation boundaries, first from evidence-grounded supervision and then with cost-aware RL.

### 3 Observation Boundaries

#### 3.1 Problem setting

An agent solves a task gg in an environment that it observes only through screenshots.
At its jj-th model call, the policy conditions on Ij=(g,hj,oj)I_{j}=(g,h_{j},o_{j}), where hjh_{j} is the retained history of earlier observations and actions, and ojo_{j} is the current screenshot, which we call the START of the response.
Each call generates one response containing reasoning followed by tool calls.
Let Uj=(uj,1,…,uj,Kj)U_{j}=(u_{j,1},,u_{j,K_{j} }) denote the Kj≥0K_{j}≥ 0 complete GUI operations actually executed from that response; we call UjU_{j} a chunk.
The executor runs these operations in order without returning intermediate observations to the policy.
After a nonterminal response, the agent receives a new screenshot for its next call, creating an observation boundary.
Removing a boundary allows the operations on its two sides to be grouped into one response.
An operation is expressed as one or more tool calls. For example, a drag may consist of a mouse move followed by a drag tool call. Each tool call actually sent to the executor and the environment is a tool dispatch, or dispatch for short.
To measure efficiency, we count model calls MM and dispatches L=∑jkjL=_{j}k_{j}, where kj≥Kjk_{j}≥ K_{j} is the number of dispatches after call jj.
Each episode is limited to MmaxM_ model calls and LmaxL_ dispatches.

#### 3.2 When can an agent keep acting?

Suppose the executor is about to run uj,ru_{j,r}, the rr-th operation of a chunk.
The policy has seen nothing new since ojo_{j}, so the information it may rely on is

| ℰj,r=ℰ(Ij)∪{justified deterministiceffects of uj,1:r−1},{split}E_{j,r}=&E(I_{j})\{justified deterministic\\
& of u_{j,1:r-1}\},{split} |
| (1) |
where ℰ⁡(Ij)E(I_{j}) contains the facts established by the task, the history, and START.
A deterministic effect is one that follows from the same information, such as the keyboard focus that a click gives to a text field visible at START.
By contrast, later screenshots and results that have not yet been displayed are not part of this evidence.
Every fact in ℰj,rE_{j,r} thus has a source available before uj,ru_{j,r} executes: the task, a step in hjh_{j}, START, or an earlier operation of the chunk.
An operation has pre-execution support when this evidence suffices to decide it, and an agent may continue acting only while its operations have such support.

#### Definition 1 (Supported chunk).

A chunk UjU_{j} is supported at IjI_{j} if, for every r≤Kjr≤ K_{j}, the evidence ℰj,rE_{j,r} establishes that
(i) uj,ru_{j,r} serves the task, with its target, material values, and exact parameters justified by ℰj,rE_{j,r};
(ii) the preconditions of uj,ru_{j,r} hold when it executes after uj,1:r−1u_{j,1:r-1};
(iii) the decision to execute uj,ru_{j,r}, with exactly these arguments, would be the same under every plausible task-relevant outcome of uj,1:r−1u_{j,1:r-1}; and
(iv) uj,ru_{j,r} does not read, cover, replace, or discard an output of uj,1:r−1u_{j,1:r-1} that the task still needs.
A chunk that ends by terminating the episode as a success must in addition establish from this evidence that the task is complete.

Because the conditions are checked one position at a time, the supported prefixes of a continuation are nested, so the agent must place an observation boundary before the first operation that violates any of (i)–(iv).
In Figure 1, for example, the first three operations form a supported chunk, whereas selecting a result violates (i), because its target appears only in a later screenshot.
Condition (iii) further separates support from mere executability: if clicking Save may or may not open a format dialog, pressing Enter next is executable in either case but appropriate in only one.

#### 3.3 Why are observation boundaries hard to learn?

Two obstacles make observation boundaries hard to learn: hindsight supervision can rely on information unavailable to the policy, and task rewards do not directly favor fewer observations. These two obstacles motivate evidence-grounded supervision and cost-aware RL, respectively.

#### Supervision must not rely on future observations.

If two states compatible with IjI_{j} require incompatible next operations, no open-loop policy can act correctly in both, and extra reasoning cannot replace the missing observation (Section C.1).
A successful demonstration alone therefore does not establish support.
Moreover, when a labeler chooses targets using future screens o+o^{+}, inputs that are indistinguishable at IjI_{j} can receive different future-conditioned targets, and a student that sees only IjI_{j} learns a mixture of them.
When the correct continuation depends on o+o^{+}, this information gap can make the student less successful than the labeler even if it continues as often.
This mixture of incompatible future-conditioned continuations illustrates the imitation gap that arises when learning from a privileged teacher (Weihs et al., 2021; Swamy et al., 2022).
In contrast, if the target is a function of IjI_{j}, the cross-entropy optimum of an unrestricted student recovers it exactly.
Justifying each removed boundary from IjI_{j} makes the supervision consistent with the information available to the student.

#### Task rewards do not directly favor fewer observations.

If regrouping the same executed operations leaves the environment outcome unchanged, the task reward is unchanged (Section C.2).
A finite budget of MmaxM_ model calls can indirectly encourage batching when the budget would otherwise be exhausted, as observed in CUA-Gym (Wang et al., 2026).
Below that limit, however, equally successful execution schedules receive the same task reward regardless of their call counts.
Learning efficient boundaries therefore requires an explicit signal that rewards merging operations into fewer responses, together with a charge on every dispatch so that the policy cannot collect this reward by padding its responses with unnecessary operations.

### 4 Learning Observation Boundaries

Figure 3: Training pipeline, shown on the task of Figure 1. (1) BoundaryTrace converts a demonstration into a chunk target whose operations cite pre-execution evidence, plus a stop record. (2) The target model rewrites the chunk for SFT without seeing the demonstrated tool calls. (3) Cost-aware RL charges q​aqa per call and q​bqb per dispatch.

Figure 3 outlines the method and training pipeline.
BoundaryTrace first converts single-operation demonstrations into evidence-grounded chunk targets (Section 4.1).
The target model then rewrites these targets for supervised fine-tuning (Section 4.2), after which cost-aware RL refines its boundary decisions in interaction (Section 4.3).

#### 4.1 BoundaryTrace: evidence-grounded boundary decisions from demonstrations

BoundaryTrace keeps the demonstrator’s actions as recorded and changes only which observation boundaries remain.
Specifically, it parses completed demonstrations (Wang et al., 2025) into a fixed action sequence, decides for every boundary between steps whether it can be removed, and compiles the result into chunk targets.
A boundary is removed only when a checkable justification exists.

#### Why a boundary can be removed.

Every action inside a candidate chunk is bound to its own evidence claims, which establish conditions (i)–(iv) of Definition 1 for that action.
Each claim states one checkable fact and identifies both the operation it supports and its source: the START screenshot of the chunk’s first step ss, a step completed before ss, or an earlier action in the chunk whose deterministic effect it uses. Facts given by the task carry no step index. These links trace each removed boundary to the screenshots and operations that justify it.
In the search example of Figure 1, for instance, the claim that the search field is visible cites the START screenshot, the claim about the query text cites the task, and the claim that the field has keyboard focus when typing begins cites the click of step 1.
Selecting a result, by contrast, would need a fact from the screenshot after step 3, which no claim may cite.
For each boundary that the chunk removes, a transition proof then explains why the next action needs no new observation.

#### Why a chunk should end.

Every chunk closes with a stop record explaining why it ends.
In an observation stop, for example, the next action needs a task-relevant fact that only a new screenshot can provide, such as a search result or an unknown dialog.
A chunk can also end with a supported termination or at the end of the demonstration.

#### Evidence constraints and verification.

While building evidence, BoundaryTrace sees the whole demonstration: a later screenshot can reveal, for example, that a click opened a menu whose contents determined the next choice.
However, such evidence can only justify retaining a boundary, while removing one must be justified from START.
Programmatic checks enforce the permitted scope and temporal order of evidence citations by comparing each cited step with the chunk’s START and the supported operation.
The Evidence Adjudicator separately assesses whether the cited evidence supports each claim.
Together, these checks are designed to filter out continuations that rely on unseen feedback.

#### Chunk target construction pipeline.

Four language-model roles, each producing only natural language, work with a deterministic program to build the supervision (Figure 3).
First, the Boundary Verifier (P1) assesses whether each boundary between adjacent eligible steps can be removed.
The Span Proposer (P2) then proposes longer chunks and re-evaluates their support from each chunk’s own START, because an approval made at one START does not carry over to a chunk that starts earlier.
Next, the Evidence Adjudicator (P3) accepts or rejects every candidate, claim by claim, after which the program checks every citation and selects a non-overlapping set of accepted chunks.
Finally, the Plan Renderer (P4) writes each target’s Thought and Action from its evidence and stop record, without seeing any later screenshot, and a semantic guard checks the output.
Appendix A gives the full construction procedure, and Table 5 summarizes the resulting supervision.

#### 4.2 Self-refined SFT: learning when to look again with aligned supervision

BoundaryTrace fixes the plan of each chunk: which operations it contains, in what order, and where the response ends.
Its text, however, is written by the Plan Renderer, whose reasoning style may differ from that of the target model.
To reduce this stylistic mismatch, we ask the target model to rewrite the supervision while preserving each chunk’s operations and stopping point.

We provide the target model, Qwen3.5-27B (Qwen Team, 2026), with the trajectory prefix up to START and a planning note containing BoundaryTrace’s Thought and Action, including the stopping rationale.
Without access to the demonstrated tool calls, the model then generates the reasoning and tool calls for the entire chunk in its own style.
An alignment check retains a rewrite only if it matches the demonstrated operations one to one, in the same order and with the same material arguments, such as typed text and keyboard inputs.
Finally, SFT on the retained rewrites yields BoundaryTrace-SFT, which is trained to decide when to keep acting on the current screenshot and when to request the next one.

#### 4.3 Cost-aware RL: refining boundary decisions through interaction

RL starts from BoundaryTrace-SFT and refines its boundary decisions through interactive rollouts.
These rollouts expose the policy to states resulting from its own actions and to the consequences of acting with or without a new observation.
The reward is computed only from the task score and exact episode counts, so it can be verified.

#### Rewarding merges without unnecessary dispatches.

Let q∈[0,1]q[0,1] be the valid task score and S=𝟏[q≥τs]S=1[q≥_{s}] indicate strict success.
For an episode with MM model calls and L=∑jkjL=_{j}k_{j} dispatches, let B=∑jmax⁡(kj−1,0)B=_{j}(k_{j}-1,0) be the merge surplus, that is, the dispatches beyond the first in each response, and let EE be the number of calls that dispatch nothing.
The episode reward is

| R=q+κ​S+q​a​(B−E)−q⁡(a+b)​L,R=q+ S+qa(B-E)-q(a+b)L, |
| (2) |
where a,b>0a,b>0 and κ​S S is a bonus for strict success, specified below.
The first efficiency term credits merging, while the second charges every dispatch. At a fixed task score, merging two nonempty responses leaves LL unchanged, raises BB by one, and increases the reward by q​aqa. Appending an unnecessary dispatch to a nonempty response raises both BB and LL by one, lowering the reward by q​bqb.
Subtracting EE ensures that a call that dispatches nothing incurs the same call charge q​aqa as any other call.

#### Equivalent call and dispatch costs.

Every nonempty call contains one initial dispatch, so L=(M−E)+BL=(M-E)+B, that is, B−E=L−MB-E=L-M, and Eq. 2 takes the equivalent form

| R=q+κ​S−q⁡(a​M+b​L).R=q+ S-q(aM+bL). |
| (3) |
At a fixed task score qq, each model call incurs a penalty of q​aqa and each dispatch a penalty of q​bqb.
We therefore call aa the call price and bb the dispatch price.
Our implementation uses the equivalent form R=q+κ​S−q⁡(α​M+β​L)+q​γ​(B−E)R=q+ S-q( M+ L)+q(B-E), with a call charge α, a dispatch charge β, and a merge bonus γ. This form recovers Eq. 3 with a=α+γa=+ and b=β−γb=-.
We set aa well above bb, so that the reward mainly targets redundant observations.

#### Score weighting and success bonus.

All efficiency terms are scaled by the score, much as length penalties for reasoning models are applied only to correct answers (Arora and Zanette, 2025; Yuan et al., 2026).
A zero-score episode incurs no efficiency penalty, so stopping early does not improve its reward.
The success bonus equals the largest charge the caps allow, κ=Pmax=a​Mmax+b​Lmax=P_=aM_+bL_, so that every valid strict success outranks every valid failure.

### 5 Experimental Setup

#### Models and training setting.

Except for the motivation study, all experiments use Qwen3.5-27B (Qwen Team, 2026).
Supervised training uses LlamaFactory (Zheng et al., 2024) with LoRA adapters (Hu et al., 2022), and BoundaryTrace-SFT is trained on the 34,291 self-refined targets of Table 5.
RL uses GRPO (Shao et al., 2024) under the CUA-Gym training protocol (Wang et al., 2026), implemented with verl (Sheng et al., 2025).
All RL runs share the same task-sampling protocol, group size, caps, and update budget.

#### Environments and evaluation.

For RL, we sample CUA-Gym desktop tasks from a verified set whose environment setups and evaluators pass executable checks.
These tasks run in Ubuntu virtual machines.
Besides the caps MmaxM_ and LmaxL_, each model call is limited to TmaxT_ output tokens.
We evaluate each system on the same fixed manifest of 361 OSWorld tasks (Xie et al., 2024), which excludes only the eight tasks that require a Google Drive setup, under a shared execution protocol with temperature 0.6 and top-pp 0.95.
All metrics in the main experiments are arithmetic means across three evaluation runs per system.
Section D.1 reports their standard deviations and the confidence intervals.

| Accuracy |
| Calls and execution |
| Tokens (K) |
| Cost |
| SFT data |
| RL |
| 𝐒𝐑SR (%) ↑ |
| 𝐐𝐑QR (%) ↑ |
| Calls ↓ |
| 𝑳{L} ↓ |
| Chunk (%) ↑ |
| Ops/call ↑ |
| In ↓ |
| Out ↓ |
| USD ↓ |
| none |
| none |
| 48.20 |
| 49.73 |
| 24.01 |
| 25.90 |
| 4.19 |
| 1.13 |
| 759.11 |
| 9.00 |
| 0.1621 |
| RtaskR_{task} |
| 51.16 |
| 52.55 |
| 21.80 |
| 23.28 |
| 2.58 |
| 1.10 |
| 660.32 |
| 8.34 |
| 0.1418 |
| RR |
| 51.80 |
| 53.62 |
| 22.02 |
| 23.43 |
| 2.02 |
| 1.13 |
| 672.64 |
| 8.53 |
| 0.1445 |
| Original |
| none |
| 43.95 |
| 45.14 |
| 20.20 |
| 21.80 |
| 4.71 |
| 1.12 |
| 615.32 |
| 8.70 |
| 0.1336 |
| RtaskR_{task} |
| 50.60 |
| 52.19 |
| 19.95 |
| 21.52 |
| 2.78 |
| 1.14 |
| 582.74 |
| 8.25 |
| 0.1265 |
| RR |
| 48.94 |
| 50.60 |
| 19.07 |
| 20.42 |
| 2.55 |
| 1.15 |
| 547.95 |
| 7.79 |
| 0.1190 |
| BoundaryTrace |
| none |
| 47.00 |
| 48.55 |
| 14.75 |
| 27.86 |
| 66.67 |
| 1.99 |
| 349.99 |
| 4.32 |
| 0.0750 |
| RtaskR_{task} |
| 55.12 |
| 57.00 |
| 18.66 |
| 24.76 |
| 26.36 |
| 1.37 |
| 504.88 |
| 6.21 |
| 0.1082 |
| 𝑹⋆{R}^ (Ours) |
| 55.03 |
| 57.37 |
| 16.49 |
| 25.00 |
| 39.74 |
| 1.63 |
| 405.12 |
| 5.54 |
| 0.0877 |
Table 1: Main OSWorld results for Qwen3.5-27B across three SFT initializations and three RL settings. All metrics are per-task means over three evaluation runs, and Table 11 gives their standard deviations. ⋆ marks LookAgain-CUA.

#### Compared systems.

The main grid (Table 1) crosses three initializations with three training conditions.
The initializations are Base ; Origin-SFT , trained on the original single-operation AgentNet trajectories; and BoundaryTrace-SFT , trained on self-refined BoundaryTrace supervision.
Each is evaluated without RL, after task-reward RL (RtaskR_{task}), and after cost-aware RL (the full reward RR).
The two RL runs from Base are Task-RL and Cost-RL , and cost-aware RL from BoundaryTrace-SFT yields LookAgain .
Comparisons across initializations assess the effects of different supervision recipes, while comparisons within each initialization assess the effects of the RL objective under matched training settings.
Beyond the grid, we compare LookAgain with two training-free baselines built on Base (Section D.2) and evaluate Base and LookAgain on WebArena-Verified (El hattami et al., 2025) without further training (Section D.4).

#### Self-refinement ablation.

Table 2 isolates the contribution of expressing BoundaryTrace supervision in the target model’s own style: both conditions fine-tune the same base model on the same BoundaryTrace chunk plans.
The unrefined condition pairs the Thought and Action generated by the Plan Renderer with the demonstrated tool calls, whereas the self-refined condition trains on the target model’s rewrites, which preserve the same operations, their order and material arguments, and the chunk boundaries.

Figure 4: Strict success against model calls (a) and inference cost (b) per task on OSWorld. The curve traces cost-aware RL from BoundaryTrace-SFT with both prices scaled by 0.5, 1 (LookAgain-CUA), 2, and 4; RcallR_{call} and RdispatchR_{dispatch} are the partial rewards of Table 3. Base, Task-RL, and Cost-RL use no BoundaryTrace supervision.

#### Reward ablations.

From BoundaryTrace-SFT we also run RL with two partial rewards, each described by its call price and dispatch price (a,b)(a,b) in Eq. 3.
Rcall=q+κ​S−q​a​MR_{call}=q+ S-qaM prices only model calls: it keeps the call price aa but makes extra dispatches free (b=0b=0), testing whether rewarding merges alone invites padding.
Conversely, RdispatchR_{dispatch} keeps the dispatch price bb but lowers the call price from aa to γ: it removes the explicit per-call charge (α=0=0) but retains the merge bonus γ, which acts as a small call price.
This variant tests how much of the savings depends on a large call price.
Together with the task reward of CUA-Gym, Rtask=qR_{task}=q, and the full reward RR, they form the reward ablation (Table 3).
To trace the trade-off between success and cost, we further run cost-aware RL from BoundaryTrace-SFT with both prices scaled by 0.5, 2, and 4, that is, at (a/2,b/2)(a/2,b/2), (2​a,2​b)(2a,2b), and (4​a,4​b)(4a,4b), with κ recomputed from the scaled prices in each run.

#### Metrics.

Quality is measured by the strict success rate (SRSR), the share of valid runs with S=1S=1 averaged over tasks, and by the quality rate (QRQR), the mean evaluator score, which also credits partially completed tasks.
For efficiency we report model calls MM, tool dispatches LL, the chunk ratio (the share of calls that execute at least two complete operations), and operations per call.
We also report input and output tokens and estimated inference cost, computed using the same Qwen3.5-27B token prices for all systems (Table 9).

### 6 Results

We organize the results around three questions: how LookAgain affects task success and efficiency (RQ1), and what BoundaryTrace supervision (RQ2) and the cost-aware reward (RQ3) each contribute.

#### 6.1 RQ1: How does LookAgain affect task success and efficiency?

LookAgain is more successful than Base and observes far less often (Table 1).
Strict success rises from 48.20% to 55.03%, a gain of 6.83 points, while model calls fall by 31.3% and inference cost by 45.9%.
The savings come from fewer observations rather than shorter trajectories: LookAgain executes about as many dispatches per task as Base (25.00 vs. 25.90) but groups them, so that 39.74% of its calls execute at least two operations, against 4.19% for Base.
Input tokens fall even more than calls, by 46.6%, because each removed call eliminates its own request and also shortens the history that every later request resends (Figure 2(b)).

The advantage persists against the four stronger systems trained with RL but without BoundaryTrace supervision, although the margin in success narrows.
LookAgain exceeds them by 3.2 to 6.1 points of strict success at 26% to 39% lower cost, and in both panels of Figure 4 it lies above and to the left of Base, Task-RL, and Cost-RL.

The efficiency gains hold across applications and transfer to a second benchmark.
LookAgain costs less than Base in all ten OSWorld domains and is also more successful in eight (Section D.3).
On WebArena-Verified, without further training, it makes 35.7% fewer calls at 51.3% lower cost and raises strict success from 25.94% to 28.31% (Section D.4).

#### 6.2 RQ2: What does BoundaryTrace supervision contribute?

On OSWorld, only systems trained on BoundaryTrace targets learn to group operations, doing so in 26% to 67% of their calls.
Every other system executes at least two operations in fewer than 5% of its calls, whether Base is prompted with Definition 1, offered fixed multi-operation routines (Section D.2), trained with RL under either reward, or fine-tuned on the original demonstrations with or without RL (Table 1).
RL even lowers the chunk ratios of Base and Origin-SFT, to between 2.02% and 2.78%, so within our budget of 50 updates it does not discover grouping on its own.
Without BoundaryTrace supervision, calls therefore fall only when dispatches do: Origin-SFT with cost-aware RL makes 20.6% fewer calls than Base by executing 21.2% fewer dispatches.

| SFT targets |
| 𝐒𝐑SR ↑ |
| 𝐐𝐑QR ↑ |
| Calls ↓ |
| Chunk ↑ |
| 𝑳{L} ↓ |
| Self-refined |
| 47.00 |
| 48.55 |
| 14.75 |
| 66.67 |
| 27.86 |
| Unrefined |
| 36.75 |
| 37.50 |
| 20.93 |
| 29.53 |
| 27.63 |
Table 2: Self-refinement ablation on OSWorld (SFT only, same base model and BoundaryTrace chunk plans). Targets come from the Plan Renderer (Unrefined) or the target model’s aligned rewrites (Self-refined). SRSR, QRQR, and chunk ratio are percentages.

| Accuracy |
| Calls and execution |
| Tokens (K) |
| Cost |
| Reward |
| (𝒂,𝒃){(a,b)} |
| 𝐒𝐑SR (%) ↑ |
| 𝐐𝐑QR (%) ↑ |
| Calls ↓ |
| 𝑳{L} ↓ |
| Chunk (%) ↑ |
| Ops/call ↑ |
| In ↓ |
| Out ↓ |
| USD ↓ |
| RtaskR_{task} |
| (0,0)(0,0) |
| 55.12 |
| 57.00 |
| 18.66 |
| 24.76 |
| 26.36 |
| 1.37 |
| 504.88 |
| 6.21 |
| 0.1082 |
| RcallR_{call} |
| (a,0)(a,0) |
| 54.57 |
| 56.32 |
| 16.62 |
| 24.99 |
| 36.03 |
| 1.54 |
| 425.75 |
| 6.09 |
| 0.0925 |
| RdispatchR_{dispatch} |
| (γ,b)(,b) |
| 55.22 |
| 57.21 |
| 18.29 |
| 24.93 |
| 27.79 |
| 1.51 |
| 489.01 |
| 6.48 |
| 0.1055 |
| 𝑹⋆{R}^ |
| (a,b)(a,b) |
| 55.03 |
| 57.37 |
| 16.49 |
| 25.00 |
| 39.74 |
| 1.63 |
| 405.12 |
| 5.54 |
| 0.0877 |
| RR |
| (a/2,b/2)(a/2,b/2) |
| 55.31 |
| 57.40 |
| 17.39 |
| 24.96 |
| 31.21 |
| 1.48 |
| 417.71 |
| 5.85 |
| 0.0906 |
| RR |
| (2​a,2​b)(2a,2b) |
| 51.34 |
| 53.23 |
| 15.93 |
| 23.96 |
| 32.68 |
| 1.55 |
| 392.18 |
| 5.91 |
| 0.0857 |
| RR |
| (4​a,4​b)(4a,4b) |
| 49.31 |
| 51.00 |
| 15.07 |
| 24.97 |
| 42.56 |
| 1.68 |
| 356.55 |
| 5.57 |
| 0.0782 |
Table 3: Reward ablation (top) and price sweep (bottom) for RL from BoundaryTrace-SFT on OSWorld. (a,b)(a,b) are the call and dispatch prices of Eq. 3, and γ=a/33=a/33 is the merge bonus. The sweep scales both prices of RR with corresponding κ for each setting. ⋆ marks LookAgain-CUA.

BoundaryTrace supervision helps both before and after RL.
Before RL, BoundaryTrace-SFT already makes 38.6% fewer calls than Base at less than half its cost while nearly matching its strict success (47.00% vs. 48.20%), whereas SFT on the original single-operation demonstrations lowers strict success to 43.95% without enabling grouping.
After RL, BoundaryTrace-SFT is the most successful initialization under both rewards; under the task reward, for example, it reaches 55.12% against 51.16% from Base.

The success of BoundaryTrace-SFT relies on self-refinement (Table 2).
With the BoundaryTrace chunk plans held fixed, training on the target model’s own rewrites instead of the Plan Renderer’s text raises strict success from 36.75% to 47.00%, more than doubles the chunk ratio, and cuts calls by 29.5% with nearly the same number of dispatches.

#### 6.3 RQ3: What does the cost-aware reward contribute?

The cost-aware reward determines how much of the grouping learned from BoundaryTrace supervision survives RL.
From BoundaryTrace-SFT, both rewards raise strict success by about 8 points, to 55.12% under the task reward and 55.03% under the cost-aware reward.
The task reward, however, lowers the chunk ratio from 66.67% to 26.36%, whereas the cost-aware reward lowers it only to 39.74%.
At similar success, the cost-aware reward therefore makes 11.6% fewer calls (16.49 vs. 18.66) at 18.9% lower cost.

These savings stem mainly from the call price (Table 3).
The two rewards with the full call price aa, RcallR_{call} and RR, make about 16.5 calls per task with chunk ratios of 36% to 40%, whereas RtaskR_{task}, which has no call price, and RdispatchR_{dispatch}, whose call price is only γ=a/33=a/33, make about 18.5 calls with chunk ratios of 26% to 28%.
Strict success (54.57% to 55.22%) and dispatches (24.76 to 25.00) barely differ across the four rewards.
In particular, removing the dispatch price causes no padding at these prices and this training budget: RcallR_{call} executes no more dispatches than RR (24.99 vs. 25.00).

Scaling both prices traces a trade-off between success and efficiency (Figure 4).
From half to four times the default prices, calls per task fall from 17.39 to 15.07 and cost from $0.0906 to $0.0782.
Strict success stays near 55% up to the default prices but drops to 51.34% and 49.31% at two and four times, making the default the largest tested scale without a loss of success.
Even at four times, strict success remains 1.11 points above Base with 37.2% fewer calls.

### 7 Conclusion

To act efficiently, a computer-use agent should decide not only what to do next but also when it needs another observation.
We formulate this decision as learning observation boundaries and ground it in pre-execution support.
For supervision, BoundaryTrace infers boundaries from single-operation demonstrations, justifying every removed boundary with step-traced evidence available before execution and recording why every chunk ends.
Self-refined SFT then teaches the target model to place these boundaries itself, and cost-aware RL further refines them in interactive rollouts with a reward that credits merging and charges for every dispatch.
On OSWorld, LookAgain raises strict success over the base model from 48.20% to 55.03% with 31.3% fewer model calls and 45.9% lower inference cost, and it matches the success of task-reward RL from the same initialization with 11.6% fewer calls.

### Limitations

#### Scope.

We study screenshot-based agents on desktop tasks, with one transfer evaluation on browser tasks.
Whether the learned observation boundaries transfer to mobile agents, or to agents that observe structured state such as accessibility trees, therefore remains untested.

#### Model scale.

All trained systems in this paper are based on Qwen3.5-27B.
Because of compute cost, we have not run end-to-end supervised fine-tuning or interactive reinforcement learning on much larger agents.

### Ethical Considerations

#### Data.

Our work builds on AgentNet demonstrations, CUA-Gym tasks, and the OSWorld benchmark.
Their screenshots, task descriptions, and typed text can contain personal information, and our training targets keep every typed literal of the demonstrations verbatim.

#### Open-loop execution and misuse.

An agent that executes several operations without looking can cause unintended effects before it observes them, and some effects cannot be undone.
To limit this risk, our experiments execute actions only inside virtual machines provisioned for the benchmark tasks.
In deployment, an agent should keep consequential operations behind an observation and, where appropriate, behind human authorization.
