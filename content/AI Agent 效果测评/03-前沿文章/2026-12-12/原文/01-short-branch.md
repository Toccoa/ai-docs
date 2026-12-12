# 原文存档｜Short Branching: Revealing Early Resolvability in Software Engineering Agents

> 来源：arXiv:2612.08921v1（cs.SE）　｜　日期：2026-12-05
> 原文链接：https://arxiv.org/abs/2612.08921
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Software engineering agents incur additional costs as exploration continues, but further exploration does not always lead to better outcomes. We introduce short branching, a diagnostic method that samples short, edit-only continuations from intermediate states without further code inspection or testing. We analyze 444 rollouts on 111 SWE-rebench issues using mini-SWE-agent with GPT-5.6 Sol, Gemini 3.8 Flash, and DeepSeek V4 Flash, and Codex with GPT-5.6 Sol. In 54.6% of the 251 resolved rollouts, short branching reveals resolving paths shorter than the path to the first resolving base patch. Among 193 rollouts that end unresolved, 13 previously contained a resolving patch. Short branching finds resolving patches in 19 additional rollouts that never produced one. Through case studies, we categorize behaviors associated with delayed resolution and missed resolving opportunities, including repeated inspection, editing mistakes, and tests that miss issue requirements. Short branching reveals opportunities to improve the efficiency of software engineering agents and enables a more detailed and systematic analysis of how resolving opportunities are missed.

1 Introduction
?
Earlier state
?
Earlier state
Could the issue have been resolved earlier?
Was there an earlier opportunity to resolve it?
Resolved
!
Unresolved
Figure 1: Final outcomes leave earlier resolving opportunities unknown. Solid roads show the agent’s actual execution, ending in a resolving patch (flag) or an unresolved outcome (barrier). Dashed paths ending in question marks ask whether the information available at an earlier state could support producing a resolving patch. Road lengths are schematic.
Figure 2: Short branching reveals shorter resolving paths and additional resolved issues. ◆ shows the mean full base rollout length and final resolution rate.
○
\bigcirc
uses the shortest resolving branch path in each rollout. Path length counts both the base turns before branching and the branch turns to a resolving patch. Rollouts without a resolving branch contribute their full base length to the mean. M and C denote mini-SWE-agent and Codex.
Running a software engineering agent for longer incurs additional cost, but does not guarantee that the issue will be resolved (Gao and Peng, 2026). Extended exploration may also lengthen and pollute the context with irrelevant information, potentially degrading the performance (Shi et al., 2023; Liu et al., 2024). We ask whether resolved rollouts could have reached a resolving patch sooner, and whether unresolved rollouts had earlier opportunities to resolve the issue (Figure 1).
Evaluating the final patch does not answer these questions. Benchmarks such as SWE-bench evaluate only the final submitted patch (Jimenez et al., 2024). One possible approach is to evaluate intermediate states of the rollout. However, these evaluations consider the patches the agent actually produced, not whether the agent could have resolved the issue by producing a patch at a given state.
We introduce short branching to test whether an intermediate state supports a resolving patch without further exploration. We call the agent’s original execution the base rollout. At each state of the base rollout, we start short branches from copies of the repository state and interaction history. We call each starting state a branch point. In each branch, the same model attempts to resolve the issue by editing files without inspecting additional code or running tests. We evaluate their patches with the benchmark verifier. A resolving branch patch shows that the issue could be resolved from that branch point.
Short branching reveals both shorter resolving paths and resolving patches absent from the base rollout. We study 444 base rollouts on 111 issues from SWE-rebench-07-2026 using mini-SWE-agent with GPT-5.6 Sol, Gemini 3.8 Flash, and DeepSeek V4 Flash, and Codex with GPT-5.6 Sol, all with knowledge cutoffs or release dates before the benchmark snapshot date (Table 1). In all 251 resolved rollouts, the shortest resolving branch path is shorter than the full base rollout. These paths average 45.0% of the full base rollout length (Figure 2). In 137 of these rollouts, the branch path is also shorter than the path to the first resolving base patch. Among the 193 unresolved rollouts, short branching finds resolving patches in 19 rollouts whose base rollouts never produce one. Case studies across both groups reveal repeated inspection, editing mistakes, and local tests that miss issue requirements.
Short branching provides a way to study both efficiency and failure in software engineering agents. In resolved rollouts, it identifies shorter resolving paths and helps organize the analysis of additional work before resolution. In unresolved rollouts, it distinguishes losing an existing resolving patch from failing to produce one despite an observed resolving branch. These comparisons guide a more detailed and systematic analysis of the actions through which agents delay resolution or miss resolving opportunities.
2 Related Work
Software Engineering Agents and Evaluation.
Existing evaluations measure the outcomes and progress of the executions an agent follows. SWE-bench evaluates issue resolution through tests (Jimenez et al., 2024). SWE-agent studies interfaces for repository interaction, while Agentless uses a fixed sequence of localization, patch generation, and validation (Yang et al., 2024; Xia et al., 2025). AgentBoard extends evaluation beyond final outcomes by measuring incremental progress in multi-turn interactions (Ma et al., 2024). Our study asks whether resolved rollouts could have reached a resolving patch sooner, and whether rollouts that end unresolved contained earlier opportunities to resolve the issue.
Intermediate-State Assessment and Branching.
Sampled continuations can assess an intermediate state by showing which outcomes are reachable from it. Math-Shepherd uses the existence or fraction of correct continuations to construct process supervision for mathematical reasoning (Wang et al., 2024). LATS and SWE-Search use branching and feedback to guide tree search (Zhou et al., 2024; Antoniades et al., 2025). We use short, edit-only continuations as retrospective diagnostic probes of resolving opportunities along the original rollout.
Agent Termination.
Early agent termination methods control turn budgets or use prior experience to stop patch generation and selection (Gao and Peng, 2026; Guo et al., 2026). Other work studies exit instructions and completion verification for embodied agents (Lu et al., 2025). CaRT evaluates intermediate prefixes and learns stopping decisions from counterfactual examples (Liu et al., 2025). Our focus is diagnostic: we compare patches already present in a rollout with resolving patches found through edit-only continuations. This comparison distinguishes delayed patch generation from losing a resolving patch or failing to produce one despite an observed resolving continuation.
3 Short Branching
We introduce short branching, which samples short, edit-only continuations from intermediate states. We restrict these continuations to file edits so that the agent attempts a patch without gathering additional information.

s
t
s_{t}

π
edit
B
\pi_{\mathrm{edit}},B

Δ
t
n
′
\Delta^{\prime}_{t,n}

Δ
t
′
\Delta^{\prime}_{t,2}

Δ
t
′
\Delta^{\prime}_{t,1}

f
f

y
t
y_{t,1}

y
t
y_{t,2}

y
t
n
y_{t,n}

s
t
+
s_{t+1}

π
edit
B
\pi_{\mathrm{edit}},B

Δ
t
+
n
′
\Delta^{\prime}_{t+1,n}

Δ
t
+
′
\Delta^{\prime}_{t+1,2}

Δ
t
+
′
\Delta^{\prime}_{t+1,1}

f
f

y
t
+
y_{t+1,1}

y
t
+
y_{t+1,2}

y
t
+
n
y_{t+1,n}

π
agent
\pi_{\mathrm{agent}}
a
t
+
a_{t+1}

s
t
+
s_{t+2}

π
edit
B
\pi_{\mathrm{edit}},B

Δ
t
+
n
′
\Delta^{\prime}_{t+2,n}

Δ
t
+
′
\Delta^{\prime}_{t+2,2}

Δ
t
+
′
\Delta^{\prime}_{t+2,1}

f
f

y
t
+
y_{t+2,1}

y
t
+
y_{t+2,2}

y
t
+
n
y_{t+2,n}

π
agent
\pi_{\mathrm{agent}}
a
t
+
a_{t+2}
⋯
\cdots
⋯
\cdots

Δ
T
\Delta_{T}
- result.update(
-   override)
+ for k, v in \
+   override.items():
+   result[k] = v
return result
- result = base.copy()
- result.update(
-   override)
+ result = {
+   **base,
+   **override}
return result
- result = base.copy()
- result.update(
-   override)
+ result = (base
+   | override)
return result
Figure 3: Short branching from base states. Each state yields
n
n
edit-only branches with budget
B
B
each (orange), while the base rollout (blue) continues to its final patch
Δ
T
\Delta_{T}
. Stacked cards show sampled patches
Δ
t
′
Δ
t
′
…
Δ
t
n
′
\Delta^{\prime}_{t,1},\Delta^{\prime}_{t,2},\ldots,\Delta^{\prime}_{t,n}
; each is evaluated separately to obtain
y
t
i
=
f
⁡
x
Δ
t
i
′
y_{t,i}=f(x,\Delta^{\prime}_{t,i})
3.1 Problem Formulation
We model the agent’s execution as an episodic Markov decision process (MDP),
ℳ
=
𝒮
𝒜
P
f
d
\mathcal{M}=(\mathcal{S},\mathcal{A},P,f,d_{0})
. Here,
𝒮
\mathcal{S}
is the state space,
𝒜
\mathcal{A}
is the action space,
P
P
is the transition kernel,
f
f
is the benchmark verifier, and
d
d_{0}
is the initial-state distribution over issues and repositories. For issue
x
x
, the state is
s
t
=
x
c
t
h
t
s_{t}=(x,c_{t},h_{t})
, where
c
t
c_{t}
is the repository state and
h
t
h_{t}
is the interaction history. A turn consists of one model response and its associated tool results. An action
a
t
∈
𝒜
a_{t}\in\mathcal{A}
is the model response, including any tool calls it contains. The transition executes these calls, updates the repository, and appends the response and tool results to the interaction history. We index
s
t
s_{t}
by the number of turns already completed, so the initial state is
s
s_{0}
A base rollout is the trajectory generated by the agent policy
π
agent
\pi_{\mathrm{agent}}
from the initial state to termination. A base state is any state along this trajectory. Starting from
s
∼
d
s_{0}\sim d_{0}
, the policy samples
a
t
∼
π
agent
⋅
∣
s
t
−
a_{t}\sim\pi_{\mathrm{agent}}(\cdot\mid s_{t-1})
. The resulting trajectory is
τ
=
s
a
s
…
a
T
s
T
\tau=(s_{0},a_{1},s_{1},\ldots,a_{T},s_{T})
, where
T
T
is the number of turns until the agent terminates or reaches the maximum turn limit. We use a naive probing method that extracts
Δ
t
\Delta_{t}
, the repository diff relative to the initial repository state, for each state
s
t
∈
τ
s_{t}\in\tau
. The verifier returns
f
⁡
x
Δ
t
∈
{
}
f(x,\Delta_{t})\in\{0,1\}
. A patch is a resolving patch if it passes the benchmark verifier,
f
⁡
x
Δ
t
=
f(x,\Delta_{t})=1
. The base rollout is resolved if
f
⁡
x
Δ
T
=
f(x,\Delta_{T})=1
and unresolved otherwise.
3.2 Short Branching
After each recorded base turn
t
t
, we sample
n
n
short branches from the base state
s
t
s_{t}
to test whether the agent can resolve the issue using the information available at that state (Figure 3). We call
s
t
s_{t}
the branch point. Each branch starts from a separate copy of the repository state and interaction history at the branch point. The branch policy
π
edit
\pi_{\mathrm{edit}}
uses the same model as
π
agent
\pi_{\mathrm{agent}}
, with tools restricted to file edits. Each branch receives a budget of
B
B
turns. If an edit fails, the model can use the error message to retry within this budget. The branch ends when the first file edit completes without error or the budget is exhausted. Let
Δ
t
i
′
\Delta^{\prime}_{t,i}
denote the repository diff at the end of branch
i
i
, relative to the initial repository. We evaluate this final patch to obtain the branch outcome
y
t
i
=
f
⁡
x
Δ
t
i
′
y_{t,i}=f(x,\Delta^{\prime}_{t,i})
. A branch is resolved if
y
t
i
=
y_{t,i}=1
and unresolved otherwise. A resolved branch may retain a resolving patch inherited from the base state. Branch edits and messages do not alter the base rollout.
Reliability measures how consistently sampled branches resolve the issue from the same branch point. We calculate it as the fraction of the
n
n
branches that resolve the issue within budget
B
B
:

ρ
n
B

s
t
=
n

∑
i
=
n
y
t
i
\rho_{n,B}(s_{t})=\frac{1}{n}\sum_{i=1}^{n}y_{t,i},

which was not available through the naive probing method.
3.3 Resolving Paths
We compare resolving path lengths to determine whether branching reaches a resolving patch in fewer turns than the base rollout. All path lengths count turns from the initial repository. We write
ρ
⁡
s
t
\rho(s_{t})
for
ρ
n
B

s
t
\rho_{n,B}(s_{t})
. The length to the first resolving base patch, identified by the naive probing method, is
t
base
=
min
t
⁡
{
t
∣
f
⁡
x
Δ
t
=
}
t_{\mathrm{base}}=\min_{t}\{\,t\mid f(x,\Delta_{t})=1\,\}
. For a branch point with
ρ
⁡
s
t
>
\rho(s_{t})>0
, let
j
⁡
s
t
j(s_{t})
be the number of turns executed by the shortest resolved branch from
s
t
s_{t}
, with
≤
j
⁡
s
t
≤
B
1\leq j(s_{t})\leq B
. The length of the shortest resolving branch path is
t
branch
=
min
t
⁡
{
t
+
j
⁡
s
t
∣
ρ
⁡
s
t
>
}
t_{\mathrm{branch}}=\min_{t}\{\,t+j(s_{t})\mid\rho(s_{t})>0\,\}
. The earliest branch point with a resolved branch is
t
root
=
min
t
⁡
{
t
∣
ρ
⁡
s
t
>
}
t_{\mathrm{root}}=\min_{t}\{\,t\mid\rho(s_{t})>0\,\}
. For a reliability threshold
q
q
t
branch
t_{\mathrm{branch}}
uses the condition
ρ
⁡
s
t
≥
q
\rho(s_{t})\geq q
in place of
ρ
⁡
s
t
>
\rho(s_{t})>0
4 Experiments
We evaluate four agents: mini-SWE-agent with GPT-5.6 Sol, Gemini 3.8 Flash, and DeepSeek V4 Flash, and Codex with GPT-5.6 Sol (Table 1). Each base rollout has a budget of 250 turns. We sample
n
=
n=4
short branches at each recorded base state, with a budget of
B
=
B=4
turns per branch. Appendices A–C detail the dataset, model settings, runtime environment, implementations, and sampling and evaluation rules.

Reasoning
Mean
Range
Agent / Model
Date
effort
turns
(turns)
mini-SWE-agent

GPT-5.6 Sol
Feb. 2026
Medium
[9, 56]
Gemini 3.8 Flash
March 2026
Medium
[27, 250]
DeepSeek V4 Flash
April 2026
High
[7, 250]
Codex

GPT-5.6 Sol
Feb. 2026
Medium
[9, 83]
Table 1: Agent and model settings and recorded base rollout lengths across 111 issues per agent. Dates indicate the knowledge cutoff date for GPT-5.6 Sol and Gemini 3.8 Flash and the release date for DeepSeek V4 Flash.
4.1 Shorter Paths in Resolved Rollouts
Of the 444 base rollouts, 251 terminate with a resolving patch. This subsection analyzes these 251 resolved rollouts.
4.1.1 Branches Reach Resolving Patches Earlier
All 251 resolved rollouts have a resolving branch path shorter than the base rollout:
t
branch
<
T
t_{\mathrm{branch}}<T
. In 137 of these rollouts (54.6%), the shortest resolving branch path is also shorter than the path to the first resolving base patch:
t
branch
<
t
base
t_{\mathrm{branch}}<t_{\mathrm{base}}
Across all resolved rollouts, the shortest resolving branch path length averages 45.0% of the full base rollout length, measured by
t
branch
/
T
t_{\mathrm{branch}}/T
. The corresponding ratio for the path to the first resolving base patch,
t
base
/
T
t_{\mathrm{base}}/T
, averages 54.0%. Table 2 reports the branch path lengths by agent, together with turn counts and variation.
Short branching reveals that all resolved rollouts have a resolving branch path shorter than the full base rollout. In 54.6% of resolved rollouts, the shortest resolving branch path is also shorter than the path to the first resolving base patch. These shorter paths are visualized in Figure 2. Section 4.1.4 examines what the base agent does in the remaining turns after the earliest branch point with a resolved branch.
Figure 4: Resolving branch path lengths in the 251 resolved rollouts. Horizontal lines span the full base rollout from 0 to 100%; ◆ marks its full length.
○
\bigcirc
□
\Box
▽
\triangledown
, and show the mean shortest resolving branch path lengths at reliability thresholds of
, and
, respectively. Branch lengths include both the base prefix and branch turns. Each length is expressed as a percentage of its rollout’s
T
T
before averaging.
Agent / Model
Rollouts
t
branch
t_{\mathrm{branch}}
(turns)
t
branch
/
T
t_{\mathrm{branch}}/T
mini-SWE-agent

GPT-5.6 Sol
±
10.11\pm 5.58
±
48.4\pm 14.4
Gemini 3.8 Flash
±
76.81\pm 54.71
±
47.1\pm 25.9
DeepSeek V4 Flash
±
38.03\pm 30.31
±
41.9\pm 25.6
Codex

GPT-5.6 Sol
±
9.93\pm 8.14
±
41.5\pm 17.1
Overall
±
34.06\pm 43.72
±
45.0\pm 21.2
Table 2: Shortest resolving branch path lengths
t
branch
t_{\mathrm{branch}}
in the 251 resolved rollouts, as mean
±
\pm
population standard deviation. The branch threshold requires at least one resolved branch per branch point. Path lengths include the base prefix and branch turns. Normalized lengths
t
branch
/
T
t_{\mathrm{branch}}/T
are expressed as percentages before averaging.
4.1.2 Shorter Paths under Higher Reliability Requirements
We examine whether shorter resolving paths remain when multiple branches from the same branch point resolve the issue. Requiring more resolved branches reduces reliance on a single successful sample. A reliability threshold of
requires at least one of the 4 sampled branches to resolve. Thresholds of
, and
require at least two, three, and four resolved branches, respectively. For each threshold
q
q
, we compute
t
branch
t_{\mathrm{branch}}
with its condition replaced by
ρ
⁡
s
t
≥
q
\rho(s_{t})\geq q
All 251 resolved rollouts retain a resolving branch path shorter than
T
T
even at a reliability threshold of
. The mean normalized shortest resolving branch path length,
t
branch
/
T
t_{\mathrm{branch}}/T
, increases from 45.0% at a threshold of
to 54.3% at a threshold of
. The existence of shorter resolving paths therefore does not rely on a single successful sample at a branch point. Figure 4 shows all thresholds.
The average difference from the first resolving base patch nearly disappears at a threshold of
. The mean
t
branch
/
T
t_{\mathrm{branch}}/T
of 54.3% is close to the mean
t
base
/
T
t_{\mathrm{base}}/T
of 54.0%. For mini-SWE-agent with GPT-5.6 Sol, the mean
t
branch
/
T
t_{\mathrm{branch}}/T
exceeds the mean
t
base
/
T
t_{\mathrm{base}}/T
: 55.0% versus 51.2%. Appendix C.5 gives the selection rule and numerical values.
4.1.3 Reliability over Rollout Progress
Resolved branches become more common as base rollouts progress. Mean reliability rises from 0.043 in the first quarter to 0.919 in the final quarter. Figure 5 shows the trend by agent. This analysis includes branch points whose inherited patches already resolve the issue. The increase therefore combines producing new resolving patches with preserving existing ones.
Individual rollouts can still lose reliability between adjacent states. Across all adjacent-state pairs, 7.16% show an increase and 5.24% show a decrease. The remaining pairs are unchanged. With 4 branches per state, changes can reflect both sampling variation and changes in the inherited state.
The Promptfoo case illustrates how reliability reflects changes in the repository state caused by the base rollout. In DeepSeek V4 Flash’s rollout on Promptfoo-9313, a faulty sed command produces 18 copies of a declaration. Reliability drops from 0.75 before the edit to 0 afterward. This drop shows that reliability captures the increased difficulty of producing a resolving patch from the damaged state. Appendix E.4 documents the edit and subsequent recovery.
Figure 5: Mean reliability across 20 intervals of base rollout progress in the 251 resolved rollouts. States are averaged within each rollout, and then contributing rollouts receive equal weight. Shading shows
±
\pm 1
standard error across rollout means. Short rollouts can have no recorded state in an interval and are omitted there. The GPT-5.6 Sol agents therefore contribute 30–64 (M) and 40–74 (C) rollouts per interval; Gemini 3.8 Flash and DeepSeek V4 Flash contribute 74 and 39, respectively. M and C denote mini-SWE-agent and Codex.
4.1.4 Base Action After a Resolving Branch Appears
Read/search is the most common base action after the earliest branch point with a resolved branch. Across the resolved rollouts, it appears in an average of 49.5% of subsequent turns (Figure 6a). For a branch point
s
t
s_{t}
, we analyze base turns
t
+
…
T
t+1,\ldots,T
; the turn that produced
s
t
s_{t}
is excluded. The labels describe tool operations and a turn can receive multiple labels, so the shares need not sum to one. Codex is an exception: read/search (27.9%), validation (29.2%), and other (29.9%) are similar.
To examine these actions in more detail, we divide the remaining base turns into two intervals at the first resolving base patch. This comparison uses the 160 resolved rollouts whose earliest branch point with a resolved branch precedes the first resolving base patch:
t
root
<
t
base
t_{\mathrm{root}}<t_{\mathrm{base}}
. Read/search accounts for a larger mean share of turns before the first resolving base patch (70.7%) than afterward (43.7%). Validation and review become more common afterward (Figure 6b). Appendix D specifies the action labels, interval boundaries, and aggregation rules.
Figure 6: Base action after the earliest branch point with a resolved branch. (a) Mean shares of subsequent turns in all 251 resolved rollouts. (b) Shares before and after the first resolving base patch in the 160 rollouts whose branch point occurs earlier. The turn producing that patch belongs to the before interval. Rollouts receive equal weight, and action labels can overlap. Actions are ordered by descending share in (a).
Case studies illustrate what the base agent does between the earliest branch point with a resolved branch and the first resolving base patch. In DeepSeek V4 Flash’s verl-6506 rollout, a branch from state
s
s_{11}
resolves the issue in one turn. However, the base agent expresses uncertainty about tensor dimensions in its reasoning. It then rereads code and runs small experiments. The base agent eventually produces its first resolving patch at turn 19. Although the additional experiments provide useful evidence, the resolved branch shows that a resolving patch could be produced without them.
Repeated inspection and edit recovery also occupy this interval. In Coral-1186, all four branches from state 27 resolve the issue. At turn 27, the base agent states that it will implement the fix but only reads code. It continues inspecting code through turn 30, then transforms text without saving it to the source at turn 31 and produces its first resolving patch at turn 32. In Promptfoo-9313, the editing mistake described in Section 4.1.3 requires backup restoration and file reconstruction. The base rollout first resolves the issue at turn 39. Appendices E.5, E.6, and E.4 describe these cases in more detail.
4.2 Resolving Patches in Unresolved Rollouts
Of the 444 base rollouts, 193 terminate without a resolving patch. This subsection analyzes these 193 unresolved rollouts.
4.2.1 Earlier Base Patches and Additional Branch Patches
Unresolved rollouts conceal two kinds of resolving paths. Among the unresolved rollouts, 13 previously contained a resolving base patch. Later changes leave them unresolved at termination. Short branching finds resolving patches in 19 additional rollouts whose base rollouts contain none.
All 32 of these unresolved rollouts (16.6%) have a resolving branch path shorter than the full base rollout:
t
branch
<
T
t_{\mathrm{branch}}<T
. Their shortest resolving branch paths average 47.5% of the full base rollout length, measured by
t
branch
/
T
t_{\mathrm{branch}}/T
(Table 3). For the 13 rollouts with a resolving base patch, the mean
t
base
/
T
t_{\mathrm{base}}/T
is 51.7%.
Short branching enables a more detailed analysis of failed rollouts by identifying resolving paths that the base rollout never took. It distinguishes rollouts that lost an existing resolving patch from those that never produced one despite having a resolving branch. This distinction guides the following case studies of how these opportunities were lost.
Agent / Model
Rollouts
t
branch
t_{\mathrm{branch}}
(turns)
t
branch
/
T
t_{\mathrm{branch}}/T
mini-SWE-agent

GPT-5.6 Sol
±
12.20\pm 2.79
±
42.3\pm 9.5
Gemini 3.8 Flash
±
78.45\pm 57.15
±
58.5\pm 27.8
DeepSeek V4 Flash
±
49.62\pm 40.23
±
47.6\pm 28.5
Codex

GPT-5.6 Sol
±
5.33\pm 0.94
±
15.2\pm 1.5
Overall
±
49.53\pm 49.70
±
47.5\pm 27.4
Table 3: Resolving path lengths within unresolved rollouts, as mean
±
\pm
population standard deviation. Each row includes only the
n
n
rollouts with a resolved branch. In the pooled results, branch lengths describe 32 rollouts. Branch path lengths include branch turns.
4.2.2 Resolved Branches Occur at Few Branch Points with Lower Reliability
Resolved branches are observed at few branch points in unresolved rollouts. Among the 32 rollouts with a resolved branch, the mean share of branch points with
ρ
>
\rho>0
is 10.1%, with a median of 4.3%. In 9 rollouts, only one branch point has a resolved branch. Pooling all recorded states across all 193 unresolved rollouts, 98.5% have no resolved branch.
At branch points with an unresolved base patch and at least one resolved branch, reliability is lower in rollouts that ultimately remain unresolved. Mean reliability is 0.387 across 28 unresolved rollouts, compared with 0.590 across 164 resolved rollouts (Figure 7).
Figure 7: Mean reliability by final base rollout outcome. Only branch points with an unresolved base patch and at least one resolved branch are included. Reliability is averaged within each rollout, then across rollouts with equal weight.
n
n
denotes the number of rollouts with qualifying branch points.
4.2.3 Continued Action and Incomplete Local Validation
To understand how these resolving opportunities are lost, we examine the subsequent base actions in the two groups of unresolved rollouts. The 13 rollouts with an earlier resolving base patch continue for an average of 42 turns after that patch. Read/search appears in 48.1% of subsequent turns on average. For the 19 rollouts with resolving patches only in branches, read/search appears in 64.6% of turns after the earliest branch point with a resolved branch. Figure 8 shows the action distributions for these two groups.
Figure 8: Base actions in two disjoint groups of unresolved rollouts, pooled across all four agents. (a) Turns after the first resolving base patch in 13 rollouts. (b) Turns after the earliest branch point with a resolved branch in 19 rollouts that never have a resolving base patch. Bars show mean within-rollout shares through termination, with equal weight per rollout. Starting turns are excluded, and labels can overlap. Action order matches Figure 6a.

Per branch
Per base turn
Agent / Model
Turns
Input tokens
Output tokens
Input tokens
Output tokens
mini-SWE-agent

GPT-5.6 Sol
Gemini 3.8 Flash
DeepSeek V4 Flash
Codex

GPT-5.6 Sol
Overall
Table 4: Mean recorded turns and token use across all 444 base rollouts and their branches. Per-branch values count the full branch continuation, including unresolved branches. Per-base-turn values count one recorded base response and its tool results. Input tokens include the history supplied to each model call.
Continued revision can introduce mistakes after a resolving base patch has been produced. In GPT-5.6 Sol’s Ironclaw-3735 rollout with mini-SWE-agent, removing an adapter at turn 16 leaves stale field references. The agent repairs them at turn 17, but a validation change at turn 21 returns Blank where the verifier expects InvalidId. This change leaves the patch unresolved through termination. Appendix E.7 separates this terminal regression from the recovered field error; the agent’s stated compatibility and validation goals do not establish unnecessary hesitation as their cause.
Uncertainty and repeated inspection also occur in rollouts with resolving patches only in branches. In DeepSeek V4 Flash’s Lexical-8676 rollout, a branch from state 54 resolves the issue, but the next base turn expresses uncertainty about whether to break or return from the decorator-handling path and rereads that code. In its MikroORM-7799 rollout, the base agent repeatedly announces an edit but continues reading; the turn 57 read repeats a subset of code already read at turn 54. Both base rollouts remain unresolved throughout. Appendices E.8 and E.9 document the reasoning, commands, and resolving branch patches, while distinguishing these behaviors from demonstrated causes of final failure.
In rollouts with resolving patches only in branches, the base agent can miss the solution by narrowing both its patch and its tests to part of the requirement. In DeepSeek V4 Flash’s MikroORM-7799 rollout, a branch resolves the snapshot-metadata issue using the existing full-snapshot path. The base agent instead patches column comments, and its self-authored test checks only a single column’s comment. Its local tests pass, but no base patch resolves the issue.
Another mistake is encoding the same incorrect requirement in both the implementation and its tests. In DeepSeek V4 Flash’s Hermes Desktop-249 rollout, the base patch excludes quotes from YAML source spans that should include them. Its tests accept this behavior, and the rollout terminates unresolved. A resolving branch returns spans that include the quotes. Appendices E.9 and E.10 describe these cases in more detail.
4.3 Execution Cost and Limitations of Short Branching
We examine the cost of short branching and the resolving paths its constraints may leave unexplored.
Execution Cost.
Short branches are brief individually, but probing every branch point requires additional model calls. A branch averages 1.78 recorded turns. Counting input and output together, a full branch uses 1.70 times as many recorded tokens as one base turn (Table 4). We sample 4 branches at every branch point. The complete analysis therefore executes 136,220 branches across 444 base rollouts. Appendix C.1 details token accounting and aggregate costs, and Appendix A describes the experimental infrastructure.
Limitations.
Stopping after the first completed file operation can prevent a branch from finishing its intended change. In DeepSeek V4 Flash’s DeepAgents-3866 rollout, the fix must prevent executor cleanup from blocking a timed call. Some branches stop after declaring an executor without connecting it to the call; another stops after writing only a reproducer. These incomplete patches show how short branching can miss resolving paths that require multiple completed edits. Appendix E.3 shows the corresponding patches.
5 Conclusion
Short branching reveals opportunities to improve the efficiency of software engineering agents and enables a more detailed and systematic analysis of how they miss opportunities to resolve an issue.
All 251 resolved rollouts have a resolving branch path shorter than the full base rollout. The shortest resolving branch paths average 45.0% of the full base rollout length. In 54.6% of resolved rollouts, these paths are also shorter than the path to the first resolving base patch. These results show that the agents could produce resolving patches in fewer turns than their recorded executions. We categorize the additional work in resolved rollouts into uncertainty-driven exploration, repeated inspection before editing, and recovery from editing mistakes.
Comparing base and branch patches distinguishes two ways in which unresolved rollouts miss resolving opportunities. Among the 193 unresolved rollouts, 13 lose a resolving base patch, while short branching finds resolving patches in 19 additional rollouts whose base rollouts never produce one. This distinction guides the analysis of subsequent base actions. In unresolved rollouts, our case studies examine mistakes introduced by continued revision, fixes and tests that cover only part of the requirement, and tests that reinforce an incorrect interpretation of the requirement.
Limitations
We did not evaluate an online policy using short branching or actual execution cost savings. Short branching is a retrospective analysis method and does not implement a policy for deciding when to branch, which patch to select, or when to terminate the base rollout. The reported lengths of the shortest resolving branch paths are obtained by retrospectively selecting among observed resolved branches. These lengths include the turns executed along the selected paths, but exclude the full cost of executing and evaluating multiple branches to discover and select those paths.
Measured reliability and the lengths of the shortest resolving branch paths depend on a finite sample of branches. We generate 4 branches from each state with a budget of at most 4 turns per branch and measure reliability as the fraction that resolve the issue. Zero resolved branches do not establish that no resolving path exists from that state, while all 4 branches resolving the issue does not establish that the true resolution probability is one. Finite sampling may miss an earlier branch point with a resolved branch or a shorter resolving branch path.
Short branching may miss resolving paths that require further exploration or multiple edits. Branches cannot perform additional inspection or testing and terminate immediately after the first edit or write operation completes without error, so an implementation may remain incomplete if the model intended to make changes over multiple turns.
Passing the benchmark does not guarantee complete satisfaction of the issue requirements or code quality. In this study, issue resolution is determined by the issue-specific benchmark verifier. Even after a patch passes the verifier, other defects may remain or maintainability may be inadequate, so further testing and review can remain valuable after the first resolving patch. Our comparisons therefore do not establish that all subsequent base-rollout actions are unnecessary.
We did not evaluate generalization to other experimental conditions or the stability of results across repeated runs. Our experiments covered 111 issues from one SWE-rebench snapshot and 4 agents built on 3 backbone models, with one base rollout for each combination of issue and agent. We have not verified whether the same results hold for other issue distributions, models, or agent scaffolds. Furthermore, results conditioned on resolved base rollouts, including normalized path lengths and reliability trends, apply only to that cohort.
Ethical Considerations
Our study is intended to support retrospective diagnosis of software-engineering agent rollouts. Using early resolvability to justify premature termination or reduced validation could allow undetected defects and vulnerabilities to persist in deployed software. Deployment decisions should therefore include issue-appropriate testing and human review. Short branching also consumes computational resources through additional model inference and benchmark evaluation. Our measurements do not establish reductions in total energy use or environmental impact.
Acknowledgments
This work was supported by Institute of Information & communications Technology Planning & Evaluation (IITP) and the National Research Foundation of Korea (NRF) grant, funded by the Korea government (MSIT) (RS-2019-II191906, Artificial Intelligence Graduate School Program (POSTECH) (5%); RS-2024-00457882, National AI Research Lab Project (10%); No. RS-2024-00509258 and No. RS-2024-00469482, Global AI Frontier Lab (40%); RS-2025-00560062 (30%); RS-2026-25531812, Safety Shielding (10%); RS-2026-25616313, Star Fellowship (5%)).