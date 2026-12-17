# 原文存档｜ParetoPush: Expanding the Accuracy–Efficiency Frontier of Search Agents Beyond Their Natural Rollouts

> 来源：arXiv:2612.14034v1（cs.AI）　｜　日期：2026-12-08
> 原文链接：https://arxiv.org/abs/2612.14034
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Search agents must balance answer accuracy against the cost of tool calls. Existing methods optimize this trade-off over the policy’s natural rollouts, treating the frontier of sampled endpoints as the best the policy can reach, and judge each search step only by its correctness or necessity. We instead track how answer reliability changes as tool calls accumulate along a single path, and find that confidence in the gold answer often peaks at an intermediate stop and then declines. Many natural endpoints are thus dominated by an earlier, cheaper, and more reliable stop on the same path, so the policy’s true frontier lies within its paths rather than at their endpoints. Building on this finding, we propose ParetoPush. Its reliability–efficiency rewards use gold-answer confidence to penalize only the calls made after the most reliable stop on each path. Prior work that forces answers on prefixes turns them into rollout-level rewards or a separate stopping controller, neither of which tells the policy where to stop. ParetoPush instead introduces a joint gradient update that distills these earlier stops into the policy at the token level while GRPO reinforces its best natural rollouts. On four multi-hop QA benchmarks, ParetoPush improves accuracy while substantially reducing tool calls, and achieves the highest Pareto hypervolume on every benchmark.

1 Introduction
Figure 1: The frontier lies within the path. Left: Tracking gold-conditioned confidence along a natural rollout reveals that additional tool calls can reduce answer reliability: earlier stops can be both more reliable and cheaper than the natural endpoint. Right: The sampled frontier of on-policy rollouts is not the limit of the model’s capabilities. Prefix-forced candidates, such as the answer at the confidence peak shown on the left, reveal a guided frontier beyond it, exposing additional opportunities for learning more reliable and efficient stopping. All points are illustrative; confidence is a diagnostic score, not a calibrated probability.
Agentic tool use lets language models act beyond their parametric knowledge, and search agents exemplify it by interleaving reasoning with retrieval to gather missing evidence (Jin et al., 2025; Chen et al., 2026a). A central question is how much external information an agent actually needs: too few calls leave the evidence insufficient, while each extra call adds latency and tokens and may introduce noise that misleads the answer.
Existing work addresses this question in two ways. One line frames it as a global accuracy–efficiency trade-off, penalizing tool calls (Wang et al., 2025), learning preferences over sampled trajectories (Chen et al., 2026b), or reinforcing Pareto-optimal rollouts (Li et al., 2026b). Another evaluates individual search steps using the model’s certainty in its search decisions (Wu et al., 2025), an external LLM’s assessment of step necessity (Wu et al., 2026), or the earliest step at which an intermediate answer matches the gold answer (Sun et al., 2026). These criteria assess step necessity or answer correctness, but a correct answer need not be reliable: correctness alone does not capture differences in the model’s confidence in the gold answer across stopping points. Moreover, these methods use their signals to reward the policy’s natural rollouts, leaving potentially better stopping points absent from those samples unexploited. We call the frontier defined by natural endpoints the sampled frontier.
These limitations motivate two questions: does each additional tool call make the answer more reliable, and can better stopping points within the same paths yield teacher trajectories beyond the sampled frontier? To investigate, we force the policy to answer at every tool boundary of its own rollouts and track its confidence in the gold answer. This allows us to identify earlier qualified stops that dominate their natural endpoints and extract the corresponding guided paths as distillation teachers (Figure 1, left).
We find that extra search is not just redundant but often harmful: on more than 60% of trajectories, confidence in the gold answer peaks at an intermediate stop and then declines. Natural rollouts can pass through these more reliable stops without answering there. Collecting these candidates reveals a guided frontier beyond the sampled frontier, offering higher confidence with fewer calls. The gap between the blue sampled frontier and the orange guided frontier in Figure 1 (right) motivates ParetoPush: learning from these guided paths to push the policy’s sampled frontier toward the guided frontier. Across four search agents (§2), 21–29% of natural stops are Pareto-dominated by an earlier stop on the same path, one that is at least as confident with fewer calls, whereas only 5–8% reflect a genuine trade-off. Stopping at the best point in hindsight would raise exact match by 4–14 points while cutting tool calls by 23–29%.
These results indicate that the policy’s reliability–efficiency frontier lies within its paths, not at their endpoints: since extra search often erodes reliability, many intermediate stops are more reliable and cheaper than the natural endpoint, yet the policy never selects them.
In this paper, we propose ParetoPush, which pushes the policy’s sampled frontier toward its guided frontier: it reinforces more reliable and efficient natural rollouts with reliability-aware rewards, and learns guided paths token by token through a joint gradient update.
First, it rewards natural rollouts for being reliable and efficient. The rewards measure reliability by confidence in the gold answer and penalize only calls made after the most reliable stop on the same path, sparing necessary search. Rewards alone, however, reinforce only stops the policy already samples, and optimizing forced paths as rollouts causes format collapse, since they are generated under a stop instruction absent from the natural context.
Second, to learn guided paths, ParetoPush introduces a joint gradient update. It distills each guided path into the policy with a token-level cross-entropy loss, while GRPO (Shao et al., 2024) reinforces the best natural rollouts; both gradients are computed at the same parameters and applied in a single update. GRPO improves what the policy already samples, and distillation teaches the policy to answer, without any instruction, at the stops where forced answers were more reliable. Because the guided paths are re-extracted at every step from the current policy’s rollouts, they improve as the policy improves.
Across four multi-hop QA benchmarks, ParetoPush improves accuracy while substantially reducing tool calls. Relative to the tool-call SFT model it starts from, it raises average accuracy by 5.0 points (47.9%
→
\rightarrow
52.9%) and cuts calls by 21.8% (2.53
→
\rightarrow
1.98). To evaluate the accuracy–efficiency trade-off jointly, we use the Pareto hypervolume (HV), the region of the accuracy–tool-call plane a method dominates relative to a fixed reference point. ParetoPush attains the highest HV on every benchmark, improving the average HV by 32.3% over the SFT model and 21.1% over the strongest method, which shows that it advances accuracy and efficiency together.
Our contributions are as follows:
•	• We find that extra tool calls often lower answer reliability, and that guiding the policy to answer earlier on its own paths reveals a guided frontier beyond the sampled frontier that existing methods optimize.

•	• We design reliability–efficiency rewards that use confidence in the gold answer to penalize only redundant calls on each path.

•	• We propose a joint gradient update that combines token-level cross-entropy distillation on guided paths with GRPO on natural rollouts. ParetoPush achieves the highest hypervolume on all four multi-hop QA benchmarks, improving accuracy while substantially reducing tool calls.

2 Where Agents Should Have Stopped Calling Tools
Our prefix re-answering diagnostic is related to the stopping analyses of Stop-RAG (Park et al., 2025) and Luo (2026), who studies when Search-R1 should stop retrieving. Unlike these analyses, we track how gold-answer confidence changes along a single path and test whether an earlier stop on that path dominates the natural endpoint. We find that extra search is often not just redundant but harmful: agents search past their most reliable stop, sometimes losing a correct answer.
Setup.
For a question
q
q
with gold answer
y
⋆
y^{\star}
, let
τ
=
T
…
T
n
a
\tau=(T_{1},\dots,T_{n},a)
be a natural rollout that makes
n
n
tool calls before its final answer
a
a
, where
T
j
T_{j}
denotes the
j
j
-th tool call together with its observation. Let
τ

≤
k
=
T
…
T
k
\tau_{\leq k}=(T_{1},\dots,T_{k})
be the prefix up to the
k
k
-th call, with
τ

≤
\tau_{\leq 0}
containing only the question. At each boundary
≤
k
≤
n
0\leq k\leq n
, we append a stop instruction
I
stop
I_{\mathrm{stop}}
to
τ

≤
k
\tau_{\leq k}
and let the policy answer, obtaining a forced answer
a
k
a_{k}
. We record its confidence in the gold answer,

c
k
=
π
θ

y
⋆
∣
q
τ

≤
k
I
stop
c_{k}=\pi_{\theta}\bigl(y^{\star}\mid q,\,\tau_{\leq k},\,I_{\mathrm{stop}}\bigr).

The sequence
c
c
…
c
n
c_{0},c_{1},\dots,c_{n}
traces how reliability changes as tool calls accumulate along one path.
Figure 2: Stopping categories across models. Share of eligible natural trajectories that are dominated by an earlier stop (D1: natural answer wrong; D2: natural answer correct), at a genuine trade-off (T), or requiring every call (N); see §2.1 for definitions (
τ
=
\tau=0
). Proportions are over all eligible trajectories, not renormalized over the four categories; error bars are 95% Wilson intervals. Forced-answer gold support at
k
=
n
k=n
serves as the proxy for
c
n
c_{n}
. Hindsight, gold-assisted diagnostic; not an online policy.
2.1 Natural Stops Are Dominated by Earlier Stops on the Same Path
What dominance means.
A natural stop is dominated if the forced answer
a
k
a_{k}
at some earlier prefix is correct at fewer tool calls and with higher confidence (Eq. 1):

∃
k
:
{
k
<
n

c
k
≥
c
n
+
δ

a
k

is correct

\exists\,k:\quad\begin{cases}k<n,\\ c_{k}\geq c_{n}+\delta,\\ a_{k}\text{ is correct},\end{cases}

with
δ
=
\delta=0
. Such a stop is not a trade-off point but simply a late one: the extra calls buy no reliability. Since
k
<
n
k<n
, re-answering at the endpoint never counts as dominance.
Four categories.
Let
𝒦
=
{
k
<
n
:
a
k

is correct
}
\mathcal{K}=\{\,k<n:a_{k}\text{ is correct}\,\}
be the earlier prefixes whose forced answer is correct. Each eligible trajectory falls into at most one of four categories (Figure 2):
•	• D1 (dominated, rescued): a
a

is wrong and 𝒦
≠
∅

\mathcal{K}\neq\emptyset

. The agent had the right answer earlier and searched its way out of it.

•	• D2 (dominated, redundant): a
a

is correct and c
k

≥
c
n

c_{k}\geq c_{n}

for some k
∈
𝒦

k\in\mathcal{K}

. The extra calls add cost but no reliability.

•	• T (genuine trade-off): a
a

is correct, 𝒦
≠
∅

\mathcal{K}\neq\emptyset

, and c
k

<
c
n

c_{k}<c_{n}

for all k
∈
𝒦

k\in\mathcal{K}

. The extra calls buy reliability; only here does a real accuracy–efficiency trade-off exist.

•	• N (necessary search): a
a

is correct and 𝒦
=
∅

\mathcal{K}=\emptyset

. Every call was needed; the natural stop already lies on the frontier.

The remaining trajectories have
a
a
wrong and
𝒦
=
∅
\mathcal{K}=\emptyset
: no earlier stop helps, so we set them aside (50–59% of eligible trajectories across models).
Four categories.
Each eligible trajectory is assigned to at most one of four categories (Figure 2):
•	• D1 (dominated, rescued): a
a

is wrong, 𝒦
≠
∅

\mathcal{K}\neq\emptyset

. The final answer is wrong, but an earlier prefix already reached the right answer.

•	• D2 (dominated, redundant): a
a

is correct, ∃
k

∈
𝒦
:
c
k

≥
c
n

\exists\,k\in\mathcal{K}:c_{k}\geq c_{n}

. The final answer is right, but an earlier prefix is also right with fewer calls and at least as high confidence.

•	• T (genuine trade-off): a
a

is correct, 𝒦
≠
∅

\mathcal{K}\neq\emptyset

, ∀
k

∈
𝒦
:
c
k

<
c
n

\forall\,k\in\mathcal{K}:c_{k}<c_{n}

. An earlier prefix is also right, but the extra calls raise confidence; they buy reliability.

•	• N (necessary search): a
a

is correct, 𝒦
=
∅

\mathcal{K}=\emptyset

. Only the natural endpoint is correct; every call was needed.

D1 and D2 are dominated stops (Eq. 2); only T reflects a real accuracy–efficiency trade-off.
Results.
Extra calls rarely buy reliability. Across four search agents, SAPO (Li et al., 2026a), SearchGym-Instruct (Zhang et al., 2026), Search-R1 (Jin et al., 2025), and Tool-Light (Chen et al., 2026b), 21–29% of eligible natural stops are dominated by an earlier stop on the same path (D1+D2: 21.0%, 24.2%, 23.1%, and 29.0%, respectively), whereas only 5–8% reflect a genuine trade-off (T; Figure 2). Redundant stops alone (D2, 15–26%) outnumber trade-offs by a factor of 2.0–5.5: once the agent already holds a reliable answer, further calls usually add cost without adding reliability.
Extra calls can even cost accuracy. In 3–7% of eligible trajectories (D1), the agent reached the correct answer at an earlier prefix and then searched its way out of it; this is 11–30% of all dominated trajectories.
Reducing calls requires a per-path stop, not a global budget. A global efficiency objective does not fix late stopping: Tool-Light, the only model trained with one, has the largest redundant share (D2, 25.8%) and the smallest trade-off share (T, 4.7%). Its trajectories are shorter, yet it still does not learn where this question’s sufficient stop lies. Uniform cuts would not work either, since necessary search (N) still accounts for 10–19% of eligible trajectories, more than the trade-off share for every model. Together, these results call for an efficiency signal defined relative to the most reliable stop on each path, which penalizes redundant calls while preserving necessary ones.
Figure 3: Natural answers vs. Oracle Best Stop on the same eligible cohorts (definition in §2.2). Left: exact-match accuracy with gains in percentage points. Right: mean tool calls on the selected path with absolute reductions. Accuracy gains include re-answering at
k
=
n
k=n
; call reductions arise only from earlier stops. Selected-path calls are not the cost of the diagnostic itself; the oracle is a hindsight bound, not an online policy.
2.2 Potential Gains from Earlier Stopping: A Hindsight Upper Bound
Oracle Best Stop.
Oracle Best Stop takes the prefixes whose forced answer is correct and whose confidence is no lower than at the endpoint (
c
n
c_{n}
), and stops at the earliest one:

k
⋆
=
min
{
k
:
≤
k
≤
n
a
k
is correct
c
k
≥
c
n
}
k^{\star}=\min\{\,k:0\leq k\leq n,\ a_{k}\text{ is correct},\ c_{k}\geq c_{n}\,\}

Moving the stop alone makes every model more accurate and cheaper.
Compared with the natural endpoints, Oracle Best Stop raises accuracy by 4.2–13.6 pp and cuts tool calls by 23–29% (Figure 3). Exact match increases from 46.7 to 53.9 for SearchGym-Instruct, 34.2 to 47.7 for Search-R1, 46.8 to 51.1 for Tool-Light, and 40.8 to 51.8 for SAPO; mean calls drop, e.g., from 2.75 to 2.08 for SearchGym-Instruct and from 2.38 to 1.68 for Tool-Light. Search-R1, the least accurate model, gains the most accuracy; Tool-Light, already trained for efficiency, gains the least yet still sheds 29% of its calls, consistent with its large D2 share. All call savings come from stopping earlier (
k
⋆
<
n
k^{\star}<n
), which also fixes wrong answers in D1 cases; re-answering at the endpoint (
k
⋆
=
n
k^{\star}=n
) can fix a wrong answer but saves no calls.
Summary.
The analyses above show that extra tool calls are often redundant and sometimes harmful, and Oracle Best Stop shows substantial room to improve both accuracy and efficiency. Realizing it faces two obstacles: the policy must find stops that are both reliable and efficient, which vary by question and never appear at natural endpoints; and it must learn from its best natural rollouts and from guided paths beyond its sampled frontier at the same time. ParetoPush (Section 3) addresses both: it probes prefixes to locate the best stop on each path and rewards rollouts relative to it, and its joint gradient update combines GRPO on natural rollouts with token-level distillation of guided paths without
I
stop
I_{\mathrm{stop}}
3 Method
Section 2 shows that an earlier stop on the same path is often more reliable and cheaper than the natural endpoint. Training a policy to stop there raises two questions: how to define the best stop, since a correct answer is not necessarily a reliable one, and how to learn stops that appear only under
I
stop
I_{\mathrm{stop}}
and lie beyond what GRPO can reach.
ParetoPush addresses both questions in three steps (Figure 4). Prefix probing defines the best stop on each natural rollout as the earliest correct stop that is at least as confident in the gold answer as the natural endpoint, and extracts it as a guided path (§3.1). Reliability–efficiency rewards score each natural rollout against this best stop, penalizing only the calls made after it (§3.2). A joint gradient update then combines GRPO on natural rollouts with token-level distillation of guided paths, so the policy learns from both in a single step (§3.3).

Figure 4: Overview of our training framework. Left: Prefix probing evaluates forced-stop answers at intermediate tool-call depths, distinguishing necessary search from redundant continuation. Middle: Gold-conditioned confidence and prefix-relative efficiency rewards identify reliable, economical stopping points. Right: The natural-rollout policy objective and prefix-forced rollout distillation objective are evaluated at the same parameters
θ
\theta
; their gradients are merged and clipped before a single optimizer step. Forced-stop answers serve as distillation targets rather than additional GRPO rollouts.
3.1 Guided Paths via Prefix Probing
This step extracts a guided path from each natural rollout where one exists: a correct, reliable, and efficient path that stops at the earliest point dominating the natural endpoint.
To find it, we sample natural rollouts (roots) from
π
θ
\pi_{\theta}
for each question and re-answer each root under
I
stop
I_{\mathrm{stop}}
at every boundary
k
k
, as in Section 2, which yields one prefix-forced rollout per boundary. We then score every rollout
i
i
, natural or prefix-forced, by its tool-call count
n
i
n_{i}
, its confidence
c
i
c_{i}
, and a qualified-success indicator
G
i
=
C
i

D
i

F
i

−
H
i
G_{i}=C_{i}D_{i}F_{i}(1-H_{i})
, where
C
i
C_{i}
D
i
D_{i}
F
i
F_{i}
indicate a correct, complete, and format-valid answer and
H
i
H_{i}
a hard failure. With these scores, the guided path is the earliest qualified prefix-forced rollout that satisfies the dominance condition (Eq. 2):

k
^
=
min
{
k
:
≤
k
<
n
G
k
=
c
k
≥
c
n
+
δ
}
\hat{k}=\min\bigl\{\,k:0\leq k<n,\ G_{k}=1,\ c_{k}\geq c_{n}+\delta\,\bigr\}.

Because guided paths are generated under
I
stop
I_{\mathrm{stop}}
, they are kept out of the GRPO group, which contains only natural rollouts. Instead, they serve two roles: their depths define the reference for the efficiency reward (§3.2), and their answers become distillation targets in the joint gradient update (§3.3). This is where we depart from Stop-RAG (Park et al., 2025), which uses similar re-answers to train a separate stopping controller; we use guided paths to train the policy itself.
3.2 Reliability–Efficiency Rewards
This reward scores each natural rollout on whether its answer is reliable and whether its tool calls were needed.
For a natural rollout
i
i

R
i
\displaystyle R_{i}

=
f
i
+
w
C

C
i
+
w
c

c
i
+
w
F

F
i
+
Δ
i
\displaystyle=f_{i}+w_{C}C_{i}+w_{c}\,c_{i}+w_{F}F_{i}+\Delta_{i},

Δ
i
\displaystyle\Delta_{i}

=
α

G
i

e
¯
q
−
e
i
\displaystyle=\alpha\,G_{i}\bigl(\bar{e}_{q}-e_{i}\bigr),

e
i
\displaystyle e_{i}

=
n
i
−
n
i
∗
\displaystyle=n_{i}-n_{i}^{*},

n
i
∗
\displaystyle n_{i}^{*}
=
min
{
n

j
:
j
∈
ℛ
i
G

j
=
\displaystyle=\min\bigl\{\,n_{j}:j\in\mathcal{R}(i),\ G_{j}=1,

n

j
≤
n

i
c

j
≥
c

i
+
δ
}
\displaystyle n_{j}\leq n_{i},\ c_{j}\geq c_{i}+\delta\,\bigr\},

where
f
i
f_{i}
is
for a correct answer and token-level F1 otherwise, and
ℛ
⁡
i
\mathcal{R}(i)
contains
i
i
and the prefix-forced rollouts on its root. The confidence term
w
c

c
i
w_{c}c_{i}
requires a rollout to be reliable as well as correct.
n
i
∗
n_{i}^{*}
is the fewest calls on the same path that already give a comparably reliable answer, so
e
i
e_{i}
counts only the redundant calls. Since
i
∈
ℛ
⁡
i
i\in\mathcal{R}(i)
, necessary search gives
e
i
=
e_{i}=0
and is never penalized.
e
¯
q
\bar{e}_{q}
is the mean redundancy over qualified rollouts of question
q
q
3.3 Joint Gradient Update
We introduce a joint gradient update: distillation supervises guided paths at the token level in the natural context and expands the frontier beyond natural rollouts, while GRPO pulls the policy toward its best natural rollouts, and both gradients are combined at every step (Figure 4, right).
Guided path distillation.
GRPO assigns a single advantage to each rollout, so it cannot tell the policy at which call, or at which token, it should have stopped. Distillation supplies this missing signal. On the prefix
τ

≤
k
^
\tau_{\leq\hat{k}}
, without
I
stop
I_{\mathrm{stop}}
, the policy is trained to produce the guided answer
y
y
token by token:

ℒ
CE
=
−
|
y
|
∑
t
=
|
y
|
log
π
θ
y
t
∣
q
τ

≤
k
^
y

<
t
\mathcal{L}_{\mathrm{CE}}=-\frac{1}{|y|}\sum_{t=1}^{|y|}\log\pi_{\theta}\bigl(y_{t}\mid q,\,\tau_{\leq\hat{k}},\,y_{<t}\bigr).

This gives a dense target exactly at the stop step that GRPO cannot credit, and the policy learns to stop there on its own. Because both the prefix and the target come from the current policy, the supervision stays on-policy, as in on-policy distillation Agarwal et al. (2024), and avoids the distribution shift of imitating external demonstrations.
Joint gradient.
Natural rollouts are optimized with GRPO (Shao et al., 2024) on the rewards of Eq. 5, with a KL penalty toward
π
ref
\pi_{\mathrm{ref}}
, giving
ℒ
RL
\mathcal{L}_{\mathrm{RL}}
. Both losses are differentiated at the same parameters
θ
t
\theta_{t}
and combined before one optimizer step:

g
\displaystyle g

=
∇
θ
ℒ
RL
|
θ
t
+
λ

∇
θ
ℒ
CE
|
θ
t
\displaystyle=\nabla_{\theta}\mathcal{L}_{\mathrm{RL}}\big|_{\theta_{t}}+\lambda\,\nabla_{\theta}\mathcal{L}_{\mathrm{CE}}\big|_{\theta_{t}},

θ
t
+
\displaystyle\theta_{t+1}

=
θ
t
−
η

clip

g
\displaystyle=\theta_{t}-\eta\,\mathrm{clip}(g).

λ
\lambda
is set once before training from the ratio of the two gradient norms. Unlike LUFFY, SRFT, and BRIDGE (Yan et al., 2025; Fu et al., 2026; Chen et al., 2025), which take supervised targets from external demonstrations, our targets come from the policy’s own prefix-forced rollouts.
Figure 5: Frontier discovery and tool usage during training. Left: Per-step counts of correct natural rollouts before filtering (blue), correct natural rollouts retained for training (gray), and distinct prefix-forced paths selected as distillation teachers (orange). Right: Mean tool calls per path for the corresponding populations. Curves show all 120 training steps without smoothing. Correctness follows the training verifier. Path counts are not accuracy rates, because the number of sampled paths varies across steps. Selected prefix-forced paths serve as distillation targets, not as additional GRPO rollouts.
Why the joint update helps.
GRPO advances the sampled frontier by reinforcing the best natural rollouts, but it cannot reach beyond what the policy samples. Distillation supplies the missing points by training the policy to answer at the earlier stops of the guided paths. Because guided paths are regenerated from the current policy and both gradients are applied in the same update, the two frontiers advance together: stronger natural rollouts yield earlier guided paths, and distilling them makes natural rollouts stop earlier (Figure 5). Stability is a second benefit. Reinforcing guided paths as GRPO rollouts breaks the output format, whereas the joint update keeps it intact (Table 1).
Step
GRPO only
Joint gradient update
Table 1: Format pass rate (%) on the validation set during training, with and without the joint gradient update. Each value is computed over 512 rollouts.
4 Experiments
4.1 Setup
Training.
We first fine-tune Qwen2.5-7B-Instruct (Yang et al., 2024) on Tool-Star-SFT-54K (Dong et al., 2026), and refer to the result as Qwen2.5-7B-SFT. Starting from this model, we train ParetoPush with the joint gradient update for 120 steps on the HotpotQA training split used by Search-R1 (Jin et al., 2025). Following Search-R1, the search tool is an E5 dense retriever over the 2018 Wikipedia dump, with at most
N
=
N=5
calls per question.
Evaluation.
We evaluate on 2WikiMultiHopQA (Ho et al., 2020), HotpotQA (Yang et al., 2018), Bamboogle (Press et al., 2023), and MuSiQue (Trivedi et al., 2022), using 200 test questions per benchmark except Bamboogle (125). All results use natural rollouts without
I
stop
I_{\mathrm{stop}}
. We report accuracy (Acc), judged by GPT-5.6-sol as an LLM evaluator that checks whether a prediction is semantically equivalent to the gold answer; the mean number of search calls per question (Calls); and the Pareto hypervolume (HV), which jointly scores accuracy and efficiency (Table 2). All methods, including baselines, are scored with the same judge.
Baselines.
We compare with Qwen2.5-7B-Instruct, Qwen2.5-7B-SFT, and seven RL-trained search agents: Search-R1 (Jin et al., 2025), ReSearch (Chen et al., 2026a), ZeroSearch (Sun et al., 2025), StepSearch (Zheng et al., 2025), Tool-Light (Chen et al., 2026b), AdaSearch (Lin et al., 2026), and SearchGym (Zhang et al., 2026).

2Wiki (200)
HotpotQA (200)
Bamboogle (125)
MuSiQue (200)
Avg.
Model
Acc
↑
\uparrow
Calls
↓
\downarrow
HV
↑
\uparrow
Acc
↑
\uparrow
Calls
↓
\downarrow
HV
↑
\uparrow
Acc
↑
\uparrow
Calls
↓
\downarrow
HV
↑
\uparrow
Acc
↑
\uparrow
Calls
↓
\downarrow
HV
↑
\uparrow
Acc
↑
\uparrow
Calls
↓
\downarrow
HV
↑
\uparrow
Qwen2.5-7B-Instruct
Qwen2.5-7B-SFT
Search-R1
ReSearch
ZeroSearch
StepSearch
Tool-Light
AdaSearch
SearchGym
ParetoPush (ours)
Table 2: Results on four multi-hop QA benchmarks. Acc is the QA score (%), Calls is the mean number of search calls per question, and HV is the Pareto hypervolume
HV
=
Acc
/
×
N
−
Calls
\mathrm{HV}=\mathrm{Acc}/100\times(N-\mathrm{Calls})
, the area dominated by a method relative to the reference point of zero accuracy and the tool-call budget
N
=
N=5
. Bold marks the highest Acc and HV in each column. Parentheses give the number of evaluation examples; Avg. is the unweighted mean over the four benchmarks, with Avg. HV averaged over the per-benchmark values. Baselines are ordered by their first arXiv submission date.
4.2 Main Results
ParetoPush achieves the best accuracy–efficiency trade-off.
Table 2 shows that ParetoPush attains the highest HV on all four benchmarks, with an average of 1.60. Relative to the Qwen2.5-7B-SFT model it starts from, ParetoPush raises average accuracy by 5.0 points (47.9%
→
\rightarrow
52.9%) while cutting tool calls by 21.8% (2.53
→
\rightarrow
1.98), improving average HV by 32.3%. It also exceeds the strongest baseline in average HV, AdaSearch, by 21.1%.
Higher accuracy with fewer calls.
Against baselines that reach high accuracy through extensive search, ParetoPush is more accurate or equally accurate while using far fewer calls. On 2Wiki, it outperforms ReSearch by 6.5 points with 38.7% fewer calls; on MuSiQue, it matches ReSearch with 38.6% fewer calls; on Bamboogle, it exceeds Tool-Light by 0.8 points with 25.7% fewer calls. Averaged over the four benchmarks, it is 2.2 points more accurate than ReSearch with 38.5% fewer calls. Baselines that use fewer calls than ParetoPush, namely ZeroSearch, StepSearch, and AdaSearch, trail it by at least 15 points in average accuracy, so their savings come at a large cost in answers.
5 Related Work
RL-trained search agents.
Reinforcement learning with verifiable rewards trains language models to interleave reasoning with search, as in Search-R1 and ReSearch (Jin et al., 2025; Chen et al., 2026a). ZeroSearch and SearchGym provide simulated search environments (Sun et al., 2025; Zhang et al., 2026), and StepSearch adds step-wise policy optimization (Zheng et al., 2025). These methods learn only from natural endpoints; we additionally evaluate every tool boundary of a rollout.
Accuracy–efficiency trade-off.
OTC-PO (Wang et al., 2025) and CARE-PO (Ye et al., 2026) penalize tool calls, AdaSearch (Lin et al., 2026) learns adaptive search, Tool-Light (Chen et al., 2026b) uses self-evolved preference learning, and Search Wisely (Wu et al., 2025) reduces both over- and under-search via uncertainty. ParetoPO (Li et al., 2026b) reinforces non-dominated trajectories through Pareto-rank advantages. All of them score natural rollouts and can at best reach the sampled frontier; we show that this frontier is incomplete and generate the missing stops during training.
Stopping and evidence sufficiency.
Stop-RAG (Park et al., 2025) re-answers prefixes to train a separate value-based stopping controller, and Luo (2026) study stopping judgments in Search-R1 with state-wise re-answering and a hindsight oracle. SIM-RAG (Yang et al., 2025) and S2G-RAG (Li et al., 2026c) judge whether retrieved evidence suffices. We instead use prefix probes only at training time and distill stopping into the policy itself, with no controller or stop instruction at inference.
Distillation and learning beyond on-policy samples.
Context distillation (Snell et al., 2022) and SDPO (Hübotter et al., 2026) transfer behavior induced by extra context into a student without it. LUFFY (Yan et al., 2025), SRFT (Fu et al., 2026), and BRIDGE (Chen et al., 2025) combine RL with supervised signals from external demonstrations. Our guided paths instead come from the policy’s own prefixes; we remove the stop instruction, distill them token by token, and combine this signal with GRPO (Shao et al., 2024) in a joint gradient update.
6 Conclusion
We showed that the reliability–efficiency frontier of a search agent lies within its paths, not at their endpoints. ParetoPush trains on this finding: its rewards penalize only the calls made after the best stop on each path, and its joint gradient update distills guided paths while GRPO reinforces the best natural rollouts. The policy thus learns where to stop on its own, with no separate controller or stop instruction at inference. Guided paths still require gold answers and a single retrieval tool.