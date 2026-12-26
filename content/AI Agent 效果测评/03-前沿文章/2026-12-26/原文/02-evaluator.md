# 原文存档｜E-valuator: Reliable Agent Verifiers with Sequential Hypothesis Testing

> 来源：arXiv:2512.03109v2（cs.AI）　｜　日期：2025-12-02
> 原文链接：https://arxiv.org/abs/2512.03109
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Agentic AI systems execute a sequence of actions, such as reasoning, coding or tool calls, in response to user prompts. To evaluate the success of their trajectories, researchers have developed verifiers, such as process-reward models, to score the quality of each action in an agent’s trajectory. Although these heuristic scores can be informative, there are no guarantees of correctness when used to decide whether an agent will yield a successful output. Here, we introduce e-valuator, a method to convert any black-box verifier score into a decision rule with provable control of false alarm rates. We frame the problem of distinguishing a successful trajectory—that is, a sequence of actions that will lead to a correct response to the user’s prompt—from an unsuccessful trajectory as a sequential hypothesis testing problem. E-valuator develops a sequential hypothesis test that remains valid at every step of an agent’s trajectory, enabling online monitoring of agents. Empirically, we demonstrate that e-valuator provides greater statistical power and better false alarm rate control than other strategies across six datasets and three agents. We additionally show that e-valuator can quickly terminate unsuccessful trajectories to save tokens. Together, e-valuator provides a lightweight framework that converts verifier heuristics into decision rules with statistical guarantees, enabling the deployment of reliable agents.
1 Introduction
Agents are black-box systems that autonomously perform tasks by executing a sequence of actions, called a trajectory. The actions may include interacting with an external environment through tool calls, writing code, or steps of logical reasoning. In this work, we use agents to specifically denote large language model (LLM)-based systems that respond to user requests; more broadly, the agent can refer to robotic agents that execute physical tasks through sequences of mechanical actions [1] or game-playing agents that play games through sequences of game-legal actions [2, 3]. Agents have wide applications, and have delivered promising results across diverse domains, including identifying drug candidates to target diseases [4, 5], mining spatial transcriptomic datasets [6, 7], and verifying scientific hypotheses [8].
Nonetheless, agents make mistakes, and it is important to be able to detect these [9]. To this end, verifier models have been developed to numerically score each action in an agent’s trajectory. These scores are typically used as a proxy for the probability that the trajectory will successfully produce a correct final output. Example verifiers include judge LLMs, which provide a score (as text output) after each step [10], and process-reward models, which are finetuned to give a prediction of whether each step in a trajectory is “correct” or “incorrect” [11, 12, 13]. These verifiers’ scores can then be used to identify unsuccessful trajectories, as those that will produce an incorrect final output.
A key limitation of verifiers to date is that when their scores are used to decide whether to flag a trajectory as incorrect, there are no guarantees on the resulting probability of error of this downstream decision. Rigorous guarantees may become particularly critical when agents are deployed in high-stakes settings with real-world implications, such as autonomous labs [14], gene editing [15], or hospital operations [16]. In particular, we focus on guaranteeing control over the false alarm rate, or the probability of incorrectly flagging a successful trajectory as unsuccessful, as a way of ensuring that any alarms are statistically trustworthy.
Even if verifier scores satisfy popular notions of probabilistic “correctness,” such as marginal calibration [17], such notions do not provide guarantees on the false alarm rate. Furthermore, each action in a trajectory costs time and resources, and trajectories can be long. We therefore want to detect that a trajectory will be unsuccessful early on—ideally, after as few actions as possible—instead of having to incur the costs of rolling out the full trajectory before making the decision. These desiderata necessitate continuously assessing the verifier score (e.g., after each action), a sequential testing problem that exacerbates the false alarm issues of naive approaches, particularly since the length of the complete trajectory is not known in advance.
Fine-tuning or building better verifiers does not directly provide error guarantees. Furthermore, fine-tuning verifiers requires sufficient compute as well as white-box access to the verifier (and possibly the agent) weights. Even with sufficient compute and access to the verifier weights, it may be impractical to obtain sufficient data appropriate for fine-tuning verifiers: one needs a “correctness” label for every action in every trajectory [13].

Figure 1: E-valuator overview. E-valuator works in three steps. First, we collect a small calibration set of trajectories, verifier scores, and labels. Second, we learn the density ratios
M
^
t
\hat{M}_{t}
at each timestep
t
t
. Third, we find a decision threshold that controls the false alarm rate with high probability. Using this threshold, unsuccessful trajectories (red) are rejected at a higher rate than successful ones (green).
To tackle these challenges, we introduce e-valuator, a lightweight statistical wrapper that converts scores from any black-box verifier into a decision rule for detecting unsuccessful agent trajectories, with guarantees on the false alarm rate (see Figure  1). To do so, we first frame the problem as a hypothesis test. We assume that the sequence of verifier scores is drawn from one distribution,
p
p_{1}
, for successful trajectories (i.e., those that will produce a correct final output), and another distribution,
p
p_{0}
, for unsuccessful trajectories. Given a new trajectory, the problem then reduces to deciding, after as few actions as possible, whether the verifier score sequence is drawn from
p
p_{1}
or
p
p_{0}
In designing this hypothesis test, we make two contributions. First, we provide a probably-approximately-correct (PAC) thresholding procedure that controls the false alarm rate with high probability for any sequential scoring process, using a small calibration set. Second, we draw on prior work in sequential hypothesis testing and e-processes [18, 19] to construct a specific sequential process atop the black-box verifier scores—the density ratios between
p
p_{1}
and
p
p_{0}
for the partial trajectories at each step—that is log-optimal, meaning it accumulates evidence against unsuccessful trajectories as fast as possible. In practice,
p
p_{1}
and
p
p_{0}
are not known, so we learn a model of this ratio from the calibration set and account for potential estimation error via our PAC thresholding procedure.
The density ratio construction in our second contribution draws on e-values and sequential hypothesis testing. E-values are an alternative to
p
p
-values that are particularly useful in settings where one wants to run a sequence of hypothesis tests (e.g., “is this ongoing trajectory successful?”) but might not know the number of tests beforehand or may want a cumulative metric of evidence over time. In our setting, for instance, trajectories are of variable length, and a practitioner may wish to either terminate unpromising trajectories as soon as possible or continually track a metric of reliability.
Importantly, e-valuator complements any future improvements to verifiers: while it guarantees control of the false alarm rate for any agent and verifier (with respect to a calibration set), deploying it with better verifiers will tend to yield decision rules with higher power—that is, higher rates of correctly flagging unsuccessful trajectories. E-valuator requires minimal compute and can run on a standard laptop.
Empirically, across six datasets and three agents, e-valuator provided better false alarm rate control and statistical power than other baselines, such as a raw, calibrated, or PAC thresholded verifier alone. We also show that e-valuator terminates unsuccessful trajectories earlier than these baselines, which enables more favorable tradeoffs between token usage and accuracy. For instance, e-valuator recovers up to 90% of an agent’s original accuracy with just 80% of the tokens on one dataset tested.
2 Methods
2.1 Problem Setting
Given a user prompt, denoted
o
o_{0}
, the agent executes a sequence of
T
∈
ℕ
+
T\in\mathbb{N}_{+}
actions,
a
…
a
T
(a_{1},\ldots,a_{T})
, where
ℕ
+
:=
{
…
}
\mathbb{N}_{+}:=\{1,2,...\}
and
T
T
is a random variable depending on both the prompt and the agent’s internal randomness. Associated with each action,
a
t
a_{t}
, is an observation,
o
t
o_{t}
, which captures the environment state after the action is executed (e.g., if
a
t
a_{t}
performs some intermediary arithmetic calculation,
o
t
o_{t}
could contain the calculated value). The actions and observations together form the trajectory at each step
t
t
H
t
=
o
a
…
a
t
o
t
H_{t}=(o_{0},a_{1},\ldots,a_{t},o_{t})
. After each step
t
t
, a black-box verifier model
v
v
takes as input the trajectory
H
t
H_{t}
and provides a score,
S
t
=
v
⁡
H
t
S_{t}=v(H_{t})
, which serves as a heuristic evaluation of the quality of the trajectory thus far. Typically,
S
t
∈
[
]
S_{t}\in[0,1]
, although e-valuator supports score values of any type. The verifier scores form a sequence
𝐒
=
S
…
S
T
\mathbf{S}=(S_{1},\ldots,S_{T})
, and we denote
𝐒
[
:
t
]
=
S
…
S
t
\mathbf{S}_{[1:t]}=(S_{1},\ldots,S_{t})
. A complete trajectory
H
T
H_{T}
is associated with a binary label,
Y
∈
{
}
Y\in\{0,1\}
, of whether the final output,
o
T
o_{T}
, is correct
Y
=
(Y=1)
or not
Y
=
(Y=0)
. We call trajectories where
Y
=
Y=1
successful trajectories and those with
Y
=
Y=0
unsuccessful trajectories.
2.2 Evaluation via hypothesis testing
Sequential hypothesis test. Given a new score sequence,
𝐒
\mathbf{S}
, our goal is to determine whether the agent’s trajectory will produce a correct (
Y
=
Y=1
) or incorrect (
Y
=
Y=0
) final output. We formalize this goal as a hypothesis test. Let
P
P_{1}
and
P
P_{0}
denote the distributions of score sequences conditioned on correct and incorrect final outputs, respectively, with corresponding densities
p
p_{1}
and
p
p_{0}
. That is,
p

𝐒
=
p
⁡
𝐒
∣
Y
=
p_{1}(\mathbf{S})=p(\mathbf{S}\mid Y=1)
and
p

𝐒
=
p
⁡
𝐒
∣
Y
=
p_{0}(\mathbf{S})=p(\mathbf{S}\mid Y=0)
Assuming
P
≠
P
P_{1}\neq P_{0}
11 1 If
P
=
P
P_{1}=P_{0}
, the score sequences would be identically distributed regardless of whether the trajectory is successful or not, meaning the verifier scores carry no information about correctness. In this case, no test based on the scores can do better than random guessing., we test between a “null” hypothesis,
ℋ
N
\mathcal{H}_{N}
, and an “alternative” hypothesis,
ℋ
A
\mathcal{H}_{A}
:

ℋ
N
\displaystyle\mathcal{H}_{N}

:
𝐒
∼
P

(the final output is correct)
\displaystyle:\mathbf{S}\sim P_{1}\;\;\;\text{(the final output is correct)}

ℋ
A
\displaystyle\mathcal{H}_{A}

:
𝐒
∼
P

(the final output is incorrect).
\displaystyle:\mathbf{S}\sim P_{0}\;\;\;\text{(the final output is incorrect).}

Note that
P
P_{1}
and
P
P_{0}
generally encode complex dependencies between the scores over time. That is, black-box verifier scores are generally not independent samples from a fixed distribution at every step, or otherwise amenable to convenient assumptions.
We construct a sequential test between
ℋ
N
\mathcal{H}_{N}
and
ℋ
A
\mathcal{H}_{A}
that can be run at each step
t
t
, using only
𝐒

[
:
t
]
\mathbf{S}_{[1:t]}
, the scores based only on the agent’s trajectory up to step
t
t
. Specifically, we construct a sequence of test statistics,
M
t
t
=
T
(M_{t})_{t=1}^{T}
where
M
t
M_{t}
is the output of a real-valued function of
𝐒

[
:
t
]
\mathbf{S}_{[1:t]}
, and a real-valued decision threshold,
c
α
c_{\alpha}
, given a user-specified error level,
α
∈
\alpha\in(0,1)
False alarm rate control. For
t
=
…
t=1,2,\ldots
, if
M
t
>
c
α
M_{t}>c_{\alpha}
, we reject
ℋ
N
\mathcal{H}_{N}
. If we reach
t
=
T
t=T
, the end of the agent’s trajectory, without rejecting
ℋ
N
\mathcal{H}_{N}
, then we accept
ℋ
N
\mathcal{H}_{N}
. Our primary goal in designing this sequence
M
t
t
=
T
(M_{t})_{t=1}^{T}
and selecting the threshold
c
α
c_{\alpha}
is to control the false alarm rate. We define false alarm rate (FAR) control as22 2 One could instead control the missed detection rate, i.e., the probability of failing to flag an unsuccessful trajectory as unsuccessful. In this case, one would swap
ℋ
N
\mathcal{H}_{N}
and
ℋ
A
\mathcal{H}_{A}
and apply the same techniques. We leave the choice of which error rate to control to the user.

Pr
ℋ
N
[
∃
t
∈
[
T
]
:
M
t
>
c
α
]
≤
α
\text{Pr}_{\mathcal{H}_{N}}[\exists\ t\in[T]:M_{t}>c_{\alpha}]\leq\alpha

where
T
T
, the length of the complete trajectory, is also random, and
[
T
]
:=
{
…
T
}
[T]:=\{1,\ldots,T\}
. In words, the false alarm rate, or the rate at which we reject successful trajectories, is guaranteed to be at most
α
\alpha
. Notice that the probability under consideration is that
M
t
M_{t}
ever surpasses
c
α
c_{\alpha}
—equivalently, that we ever reject the null hypothesis,
ℋ
N
\mathcal{H}_{N}
—regardless of
T
T
, the total number of actions the agent takes (which varies from trajectory to trajectory).
Of course, controlling the false alarm rate alone is insufficient; the trivial decision rule that never rejects has a false alarm rate of zero. Indeed, the choice of
M
t
t
=
T
(M_{t})_{t=1}^{T}
determines how quickly the test accumulates evidence against the null (
ℋ
N
\mathcal{H}_{N}
) when the trajectory is unsuccessful (
ℋ
A
\mathcal{H}_{A}
). We will return to the choice of
M
t
t
=
T
(M_{t})_{t=1}^{T}
in Section 2.4.
Concretely, our method randomly splits our calibration data,
𝒟
cal
\mathcal{D}_{\text{cal}}
, into disjoint sets,
𝒟
DRE
\mathcal{D}_{\text{DRE}}
and
𝒟
threshold
\mathcal{D}_{\text{threshold}}
, such that
𝒟
cal
=
𝒟
DRE
∪
𝒟
threshold
\mathcal{D}_{\text{cal}}=\mathcal{D}_{\text{DRE}}\cup\mathcal{D}_{\text{threshold}}
. We design the scoring process,
M
t
t
=
T
(M_{t})_{t=1}^{T}
, based on
𝒟
DRE
\mathcal{D}_{\text{DRE}}
(Section 2.4), and select the decision threshold,
c
α
c_{\alpha}
, using
𝒟
threshold
\mathcal{D}_{\text{threshold}}
(Section 2.3).
2.3 False alarm rate control via PAC thresholding
Algorithm 1 Probably-approximately-correct (PAC) threshold.
1:  Inputs: error level
δ
∈
[
]
\delta\in[0,1]
; quantile level
α
∈
[
]
\alpha\in[0,1]
; calibration data
𝒟
threshold
\mathcal{D}_{\text{threshold}}
; functions that score the process at each step
t
t
{
f
t
}
\{f_{t}\}
2:  Output: decision threshold
c
α
c_{\alpha}
that achieves FAR control with high probability.
3:
n
←
|
{
𝐒
Y
∈
𝒟
threshold
:
Y
=
}
|
n\leftarrow|\{(\mathbf{S},Y)\in\mathcal{D}_{\text{threshold}}:Y=1\}|
4:  if
−
α
n
>
δ
(1-\alpha)^{n}>\delta
then
5:
c
α
←
∞
c_{\alpha}\leftarrow\infty
⊳
\triangleright
Too few calibration samples for given
α
δ
\alpha,\delta
6:   return
c
α
c_{\alpha}
7:  end if
8:  for
𝐒
i
Y
i
∈
𝒟
threshold
(\mathbf{S}^{(i)},Y^{(i)})\in\mathcal{D}_{\text{threshold}}
such that
Y
i
=
Y^{(i)}=1
do
9:
M
…
M
T
←
f
𝐒
[
:
]
i
…
f
T
𝐒
[
:
T
]
i
M_{1},\ldots,M_{T}\leftarrow f_{1}(\mathbf{S}_{[1:1]}^{(i)}),\ldots,f_{T}(\mathbf{S}_{[1:T]}^{(i)})
10:
M
i
←
max
t
⁡
M
t
M^{(i)}\leftarrow\max_{t}M_{t}
⊳
\triangleright
Maximum for
i
i
-th null sample
11:  end for
12:  Sort
M
…
M
n
M^{(1)},\ldots,M^{(n)}
in ascending order,
M
≤
⋯
≤
M
n
M_{(1)}\leq\cdots\leq M_{(n)}
⊳
\triangleright
Break ties by flipping fair coin
13:
k
←
min
{
j
∈
[
n
]
:
Pr
[
Bin
n
−
α
≥
j
]
≤
δ
}
k\leftarrow\min\{j\in[n]:\Pr[\text{Bin}(n,1-\alpha)\geq j]\leq\delta\}
⊳
\triangleright
Find index using Binomial tail bound
14:
c
α
←
M
k
c_{\alpha}\leftarrow M_{(k)}
In this section, we provide a procedure that controls the FAR (Eq. 1) for any process
M
t
t
=
T
(M_{t})_{t=1}^{T}
. In particular, let
f
t
t
=
T
(f_{t})_{t=1}^{T}
be a sequence of functions where
f
t
:
ℝ
t
→
ℝ
f_{t}:\mathbb{R}^{t}\rightarrow\mathbb{R}
takes as input the (partial) sequence
𝐒

[
:
t
]
∈
ℝ

t
\mathbf{S}_{[1:t]}\in\mathbb{R}^{t}
and returns
M
t
∈
ℝ
M_{t}\in\mathbb{R}
(e.g.,
f
t
f_{t}
could be the identity function,
M
t
=
f
t
𝐒
[
:
t
]
=
S
t
M_{t}=f_{t}(\mathbf{S}_{[1:t]})=S_{t}
). We will return to the design of
f
t
t
=
T
(f_{t})_{t=1}^{T}
in Section 2.4.
Our goal is to find a threshold
c
α
c_{\alpha}
for any
α
∈
\alpha\in(0,1)
, such that
Pr
ℋ
N
[
∃
t
∈
[
T
]
:
M
t
>
c
α
]
≤
α
\text{Pr}_{\mathcal{H}_{N}}[\exists\ t\in[T]:M_{t}>c_{\alpha}]\leq\alpha
. Note that rejecting
ℋ
N
\mathcal{H}_{N}
if the process
M
t
M_{t}
ever surpasses
c
α
c_{\alpha}
is equivalent to rejecting
ℋ
N
\mathcal{H}_{N}
if
max
t
⁡
M
t
>
c
α
\max_{t}M_{t}>c_{\alpha}
. Thus, it suffices to set
c
α
c_{\alpha}
to the
−
α
(1-\alpha)
quantile of the distribution of
max
t
⁡
M
t
\max_{t}M_{t}
under the null.
Accordingly, to set
c
α
c_{\alpha}
, we focus on successful trajectories corresponding to
ℋ
N
\mathcal{H}_{N}
. For each
i
i
th trajectory in the threshold calibration set
𝒟
threshold
\mathcal{D}_{\text{threshold}}
, we record the maximum
M
t
M_{t}
over all steps,
M
i
=
max

{
M
i
…
M
T
i
}
M^{(i)}=\text{max}\{M_{1}^{(i)},\ldots,M_{T}^{(i)}\}
. This maximum value,
M
i
M^{(i)}
, is a sample from the null distribution. Given these samples, we construct
q
^
−
α
\hat{q}_{1-\alpha}
, a high-probability upper bound on the
−
α
(1-\alpha)
-quantile of the null distribution (Alg. 1). We refer to this procedure as probably-approximately-correct (PAC) thresholding. In particular, with probability at least
−
δ
1-\delta
for any user-specified
δ
\delta
(“probably”), the procedure controls the false alarm rate under a user-specified
α
\alpha
(“approximately correct”).
Proposition 1 (PAC thresholding).
Let
{
M
t
}
t
∈
ℕ
+
\{M_{t}\}_{t\in\mathbb{N}_{+}}
denote any scoring process where
M
t
=
f
t
𝐒
[
:
t
]
M_{t}=f_{t}(\mathbf{S}_{[1:t]})
for a sequence of (deterministic) functions
f
t
t
∈
ℕ
+
(f_{t})_{t\in\mathbb{N}_{+}}
and
M
t
∈
ℝ
M_{t}\in\mathbb{R}
. For fixed error level
δ
∈
\delta\in(0,1)
and quantile level
α
∈
\alpha\in(0,1)
, let
c
α
c_{\alpha}
be the output of Algorithm 1. Then,

Pr
𝒟
c

a

l
Pr
ℋ
N
∃
t
∈
[
T
]
:
M
t
>
c
α
∣
𝒟
cal
≤
α
≥
−
δ
\displaystyle\text{Pr}_{\mathcal{D}_{cal}}\left(\text{Pr}_{\mathcal{H}_{N}}\left(\exists\ t\in[T]:M_{t}>c_{\alpha}\mid\mathcal{D}_{\text{cal}}\right)\leq\alpha\right)\geq 1-\delta.

See Appendix 8.1.1 for the proof. The thresholding step in Algorithm 1 is similar to conformal procedures [20, 21]: a distribution-free quantile estimated from order statistics of a calibration set, with the index chosen via a binomial tail bound. We apply it to the maximum of a sequentially-computed scoring process
M
t
t
=
T
(M_{t})_{t=1}^{T}
, which is what yields FAR control over a random-length trajectory.
Finally, observe that Proposition 1 involves two error parameters:
α
\alpha
(the quantile level) and
δ
\delta
(the probability of FAR miscalibration). By a union bound, the marginal false alarm rate satisfies
Pr
ℋ
N
[
∃
t
∈
[
T
]
:
M
t
>
c
α
]
≤
α
+
δ
\Pr_{\mathcal{H}_{N}}[\exists\,t\in[T]:M_{t}>c_{\alpha}]\leq\alpha+\delta
. Thus, to control the marginal false alarm rate at a desired level
α
\alpha_{0}
, one can choose any
α
\alpha
and
δ
\delta
such that
α
+
δ
≤
α
\alpha+\delta\leq\alpha_{0}
. Additionally, the choice of
α
\alpha
and
δ
\delta
is constrained by the number of samples with
Y
=
Y=1
the calibration set, denoted
n
n
(see L3-6 of 1). If
n
n
is too small, the algorithm returns
c
α
=
∞
c_{\alpha}=\infty
and the procedure never rejects (trivially controlling FAR but obtaining zero power). This occurs when
n
<
log
⁡
δ
/
log
⁡
−
α
n<\log\delta/\log(1-\alpha)
(see Appendix 8.1.1 for details). Thus, we recommend setting
α
δ
\alpha,\delta
such that
n
≥
⌈
log
⁡
δ
/
log
⁡
−
α
⌉
n\geq\lceil\log\delta/\log(1-\alpha)\rceil
2.4 Designing a (log-)optimal test statistic
Although Proposition 1 controls the false alarm rate with high probability for any function
f
t
t
∈
ℕ
+
(f_{t})_{t\in\mathbb{N}_{+}}
, it does not guide which functions we should use. Our test rejects a trajectory when
M
t
M_{t}
first exceeds
c
α
c_{\alpha}
. Thus, an ideal
f
t
t
∈
ℕ
+
(f_{t})_{t\in\mathbb{N}_{+}}
will have
M
t
M_{t}
grow rapidly under
ℋ
A
\mathcal{H}_{A}
(when the trajectory is unsuccessful).
E-processes. To do so, we draw from e-processes [18], a framework for sequential hypothesis testing that enables principled construction of
f
t
t
∈
ℕ
(f_{t})_{t\in\mathbb{N}}
and additional theoretical guarantees. An e-process for
ℋ
N
\mathcal{H}_{N}
is a non-negative stochastic process,
E
t
t
(E_{t})_{t}
, such that each
E
t
E_{t}
is an e-value for
ℋ
N
\mathcal{H}_{N}
—that is,
𝔼
ℋ
N

[
E
t
]
≤
\mathbb{E}_{\mathcal{H}_{N}}[E_{t}]\leq 1
—and there exists a test martingale for
ℋ
N
\mathcal{H}_{N}
M
t
t
(M_{t})_{t}
, such that
E
t
≤
M
t
E_{t}\leq M_{t}
always. A test martingale for
ℋ
N
\mathcal{H}_{N}
is a sequence,
M
t
t
(M_{t})_{t}
, that satisfies: (a) Non-negativity and unit mean:
M
t
M_{t}
is non-negative for all
t
t
and
E
ℋ
N

[
M
]
≤
E_{\mathcal{H}_{N}}[M_{0}]\leq 1
. (b) Martingale.
M
t
t
(M_{t})_{t}
is a martingale for
ℋ
N
\mathcal{H}_{N}
. For all
t
t
𝔼
ℋ
N
[
M
t
∣
M
…
M
t
−
]
=
M
t
−
\mathbb{E}_{\mathcal{H}_{N}}[M_{t}\mid M_{0},\ldots,M_{t-1}]=M_{t-1}
. Note that any test martingale is an e-process, but that e-processes are a broader class of processes (not just test martingales).
E-processes are particularly useful as their concentration behavior can be exploited to provide direct FAR control. In particular, when
M
t
t
=
∞
(M_{t})_{t=1}^{\infty}
is an exact e-process, Ville’s inequality [22] gives a distribution-free and time-uniform threshold:
Pr
ℋ
N
[
∃
t
∈
ℕ
+
:
M
t
≥
/
α
]
≤
α
\text{Pr}_{\mathcal{H}_{N}}[\exists\ t\in\mathbb{N}_{+}:M_{t}\geq 1/\alpha]\leq\alpha
. That is, setting
c
α
=
/
α
c_{\alpha}=1/\alpha
achieves FAR control without any calibration data when
M
t
t
=
∞
(M_{t})_{t=1}^{\infty}
is an exact e-process.
Density ratio is log-optimal. The density ratio process provides a natural test martingale for our setting. In particular, we use the ratio between the alternative density,
p
p_{0}
, and null density,
p
p_{1}
at each step
t
t
. Specifically, set
M
=
M_{0}=1
, and, for each step
t
∈
[
T
]
t\in[T]

M
t
\displaystyle M_{t}
=
f
t
𝐒
[
:
t
]
=
p

𝐒

[
:
t
]
p

𝐒

[
:
t
]
\displaystyle=f_{t}(\mathbf{S}_{[1:t]})=\frac{p_{0}(\mathbf{S}_{[1:t]})}{p_{1}(\mathbf{S}_{[1:t]})}.

It turns out that under
ℋ
A
\mathcal{H}_{A}
, the density ratio process is log-optimal, meaning it grows the fastest (in expectation, log-scaled) over time among all e-processes. That is, if
M

t
=
p

𝐒

[
:
t
]
p

𝐒

[
:
t
]
M_{t}=\frac{p_{0}(\mathbf{S}_{[1:t]})}{p_{1}(\mathbf{S}_{[1:t]})}
denotes the density ratio process, then for any other e-process
M
t
′
t
=
T
(M_{t}^{\prime})_{t=0}^{T}
and stopping time
τ
\tau
E
ℋ
A

[
log
⁡
M
τ
]
≥
E
ℋ
A

[
log
⁡
M
τ
′
]
E_{\mathcal{H}_{A}}[\log M_{\tau}]\geq E_{\mathcal{H}_{A}}[\log M_{\tau}^{\prime}]
. See Appendix 8.1.3 for a formal statement and proof of this. Log-optimality is analogous to being the “most powerful” test statistic in non-sequential hypothesis testing: intuitively,
M
t
M_{t}
will tend to surpass the decision threshold, and correspondingly enable detection of unsuccessful trajectories earlier than other e-processes.
In practice, the forms of
p
p_{1}
and
p
p_{0}
are typically not known. Prior to deployment, the method we propose, e-valuator, therefore has a calibration phase in which it uses a split of the calibration data,
𝒟
DRE
\mathcal{D}_{\text{DRE}}
, to learn a model of the density ratio,
M
^
t
𝐒
[
:
t
]
≈
p

𝐒

[
:
t
]
p

𝐒

[
:
t
]
\hat{M}_{t}(\mathbf{S}_{[1:t]})\approx\frac{p_{0}(\mathbf{S}_{[1:t]})}{p_{1}(\mathbf{S}_{[1:t]})}
, for each step
t
t
. Indeed, even if one cannot exactly evaluate the true densities, one can learn the density ratios and approximate the log-optimal tests, as is done in prior works [23]. We expand on the density ratio estimation below.
2.5 Density ratio estimation
To estimate our density ratios, we use classifier-based density ratio estimation. In particular, observe the following equality by Bayes’ rule [24, 25]:

M
t
=
f
t
𝐒
[
:
t
]
=
p

𝐒

[
:
t
]
p

𝐒

[
:
t
]
=
p
Y
=
|
𝐒

[
:
t
]
p
Y
=
|
𝐒

[
:
t
]
⋅
p
⁡
Y
=
p
⁡
Y
=
\displaystyle M_{t}=f_{t}(\mathbf{S}_{[1:t]})=\frac{p_{0}(\mathbf{S}_{[1:t]})}{p_{1}(\mathbf{S}_{[1:t]})}=\frac{p(Y=0|\mathbf{S}_{[1:t]})}{p(Y=1|\mathbf{S}_{[1:t]})}\cdot\frac{p(Y=1)}{p(Y=0)}.

Thus, for each time step
t
t
, we train a classifier,
g
^
t
\hat{g}_{t}
, which takes
𝐒

[
:
t
]
\mathbf{S}_{[1:t]}
as input and provides an estimate of
p
Y
=
|
𝐒
[
:
t
]
p(Y=1|\mathbf{S}_{[1:t]})
. We also form an estimate,
π
^
\hat{\pi}_{1}
, of the class probability
p
⁡
Y
=
p(Y=1)
from the calibration set. We plug these two estimates into Eq. (3) to form the following estimated density ratio at step
t
t
:

M
t
\displaystyle M_{t}
=
f
^
t
𝐒
[
:
t
]
=
−
g
^

t
𝐒

[
:
t
]
g
^

t
𝐒

[
:
t
]
⏟
classifier-based estimate
⋅
π
^
−
π
^
⏟
prior odds estimate
\displaystyle=\hat{f}_{t}(\mathbf{S}_{[1:t]})=\underbrace{\frac{1-\hat{g}_{t}(\mathbf{S}_{[1:t]})}{\hat{g}_{t}(\mathbf{S}_{[1:t]})}}_{\text{classifier-based estimate}}\cdot\underbrace{\frac{\hat{\pi}_{1}}{1-\hat{\pi}_{1}}}_{\text{prior odds estimate}}

We then select the threshold
c
α
c_{\alpha}
using the procedure in Proposition 1, which applies to any scoring process with i.i.d. trajectories from the null available in the calibration set. In our experiments, we used simple logistic regression for the classifier at each step,
g
^
t
\hat{g}_{t}
, and found that estimated density ratios learned from a few hundred calibration points empirically achieved both false alarm rate control and superior power to alternative methods (see Appendix 8.2.3).
3 Related Work
Verifiers and PRMs. As e-valuator is a statistical wrapper for any verifier, our work is relevant to prior work on building better verifiers. These verifiers are often trained as models that estimate a reward (e.g., correctness) after each step in an agent’s action sequence. Among these, process-reward models (PRMs) are finetuned using agent trajectories where each step is labeled as correct or not [26, 27, 28]. Some prior works also calibrate existing PRMs [29, 30], although calibration alone is insufficient to control false alarm rates. Training PRMs can be expensive, as it requires (a) access to human-annotated process labels [13] and (b) finetuning existing LLMs [27]. Alternative verifiers include LLM-as-a-judge [31] and outcome reward models, which only provide a label for the entire trajectory [32]. There are also several benchmarks to compare verifiers [33, 12].
Sequential hypothesis testing and e-values. E-valuator directly builds on prior work in e-values, which have useful properties for sequential hypothesis testing [18, 34, 35]. E-values provide anytime validity over a (potentially infinite) sequence of tests [36, 37, 38, 39]. They have found applications in many settings, including A/B testing [40], changepoint detection [41, 42], and others [43, 8, 44].
Hypothesis testing for AI monitoring. Some prior works build hypothesis tests to monitor AI deployments, albeit in different contexts. Vovk et al. [45] propose using conformal test martingales (CTMs) for continual monitoring of AI deployments, and Prinster et al. [46] develop weighted CTMs to enable test-time adaptation and analyze the cause of degradation. Safe anytime-valid testing has also been applied to track the risk of deployed models Podkopaev and Ramdas [47] and sequentially test if a classifier is fair [48], among other applications [49, 50, 51]. [52] applies classifier two-sample tests [53] to detect covariate shifts. More broadly, several works model class-conditional densities of classifier scores and the corresponding density ratios for evaluation [54, 55, 56, 57].
Statistical guarantees on LLM outputs. Another line of work tries to add formal statistical controls to LLMs. Conformal prediction methods [58] quantify uncertainty in individual predictions while providing finite-sample and black-box guarantees in those uncertainties. Conformal prediction has been applied to resample LLM generations until a minimum quality requirement is satisfied [59]. These ideas have been further applied to control the factuality of LLM outputs [60, 61, 62]. More recently, Wu et al. [63] applies the learn-then-test framework [64] to calibrate a stopping rule for LLM reasoning traces, using white-box access to the LLM’s internal logits.
4 Experiments
To empirically validate e-valuator, we compare it to other baseline methods along three axes: (1) false alarm rate control: “does e-valuator maintain the false alarm rate below the desired level,
α
\alpha
?” (2) power: “how often does e-valuator reject unsuccessful trajectories?” and (3) token savings: “among unsuccessful trajectories, how quickly does e-valuator reject, and (relatedly) how many tokens do we save via early rejection?” These are common hypothesis testing metrics that matter in practice: a user would like to catch as many unsuccessful trajectories as possible, and catch them early enough to save compute. Log-optimality (Section  2.4) suggests that the density ratio statistic should accumulate evidence against
ℋ
A
\mathcal{H}_{A}
quickly, which should manifest empirically as both higher power (more total rejections) and shorter run lengths under
ℋ
A
\mathcal{H}_{A}
(earlier rejections). We conducted our experiments across six datasets and tasks using three different agent-verifier combinations, each in a different setting.
Agents and verifiers. We conduct experiments on two tool-calling agents, Aviary [65] and Octotools [66], and one step-by-step reasoning model, Claude Sonnet 4. For Aviary and Octotools, we use Claude Haiku 3.5 as the verifier, asking after each tool call for a text-based probability that the trajectory thus far is successful. For the reasoning model, we use a popular pretrained process-reward model [27], which provides a logit-based probability that each step in a reasoning trace is correct.
Datasets. We experiment on six datasets across two domains: (1) mathematical reasoning (GSM8k [67], MATH [68], and AIME [69]), and (2) question-answering (HotpotQA [70], MedQA [71], and MMLU-Pro [72]). We present results from all datasets except GSM8k and AIME in the main section, and provide the GSM8k and AIME results in Appendix 8.2. Results for each dataset are from one agent-verifier combination. A full description of the dataset, agent, and verifier combinations is available in Appendix 8.3. Our verifiers span a wide range of quality (Appendix table  2).
Baselines We compare against four baselines inspired by sequential hypothesis testing and calibration.
1	1. The raw verifier uses the scores from the verifier without modification. The verifier provides some prediction of Pr

Y
=

|
H
t

\text{Pr}(Y=1|H_{t})

, the probability that the agent will produce a successful output, given the trajectory H
t

H_{t}

thus far. For a user-specified false positive rate α
\alpha

, we reject a trajectory if the score S
t

S_{t}

ever drops below α
\alpha

2	2. The calibrated verifier uses the same verifier but recalibrates the scores S
t

S_{t}

using the calibration set 𝒟
c

a

l

\mathcal{D}_{cal}

. Specifically, we use isotonic regression to learn a [
]

[0,1]

-valued transformation of the score, S
′

=
f
^

S

∈
[

]

S^{\prime}=\hat{f}(S)\in[0,1]

, that achieves calibration: Pr

Y
=

|
S
′

=
S
′

\text{Pr}(Y=1|S^{\prime})=S^{\prime}

. As with the raw verifier, for a user-specified false positive rate α
\alpha

, we reject a trajectory if the score S
t

S_{t}

ever drops below α
\alpha

3	3. Like e-valuator, the PAC verifier uses the procedure from Algorithm 1, setting f
t

𝐒
[
:
t
]

=
−
S
t

f_{t}(\mathbf{S}_{[1:t]})=1-S_{t}

to account for the fact that smaller S
t

S_{t}

from the verifier indicate “worse” trajectories. We then find c
α

c_{\alpha}

with Algorithm 1 and use it as the threshold for rejection.

4	4. Randomized Ville utilizes a modern variant of Ville’s inequality [73] to set the rejection threshold c
α

c_{\alpha}

. Specifically, the threshold is 1
/
α

1/\alpha

at all steps except the final step, where we threshold at Z
/
α

Z/\alpha

(with Z
∼
Unif

Z\sim\text{Unif}(0,1)

), allowing for more rejections at the end of a trajectory. We provide full details in Appendix 8.1.5. As with the standard Ville threshold, this procedure guarantees false-alarm-rate control only on exact test martingales; when the density ratios are estimated, false alarm rate control may not hold.

We compare these baselines to e-valuator, in which we choose the threshold using the procedure in Proposition  1. To meet a user-specified false alarm rate
α
\alpha
, we set
α
′
=
⋅
α
\alpha^{\prime}=0.9\cdot\alpha
and
δ
=
⋅
α
\delta=0.1\cdot\alpha
so that
α
′
+
δ
=
α
\alpha^{\prime}+\delta=\alpha
. We use the same
α
′
δ
\alpha^{\prime},\delta
split for the PAC verifier.
For the results presented in the main section, we use an 80/20 split of test/calibration data: we calibrate our method (and baselines) on 20% of the data and test on 80%. We compare other splits of the calibration set in Appendix 8.2.3 and find that a few hundred calibration trajectories is sufficient to achieve good false alarm rate control and power. We visualize the
M
t
M_{t}
sequences for both successful and unsuccessful trajectories in Appendix 8.2. Finally, we also ablate the density ratio estimator in Appendix 8.2.4.
Figure 2: E-valuator controls the false alarm rate and achieves higher power than alternative methods. Violations of the false alarm rate control are marked with an X. Randomized Ville, the raw verifier, and the calibrated verifier occasionally provide comparable power, at the cost of inflating the false alarm rate. The PAC verifier successfully controls the false alarm rate but has consistently worse power than e-valuator across the three datasets. All plots show the 95% CI over 50 random splits of each dataset.
4.1 E-valuator provides better false alarm rate control than alternative methods
We begin by analyzing the empirical false alarm rate achieved by e-valuator and the competing baselines. Given a particular user-specified
α
\alpha
, the false alarm rate, or the rate at which we flag successful (“null”) trajectories as unsuccessful (“alternative”), should be no greater than
α
\alpha
E-valuator empirically controls the false alarm rate across all choices of
α
\alpha
and all datasets (Figure 2, top). The raw verifier sometimes achieves empirical false alarm rates less than the desired
α
\alpha
(MedQA) but not always (HotpotQA, for
α
>
\alpha>0.4
). The calibrated verifier, which applies isotonic regression to the raw verifier scores
S
t
S_{t}
and then uses the same threshold
c
α
=
α
c_{\alpha}=\alpha
on the recalibrated scores, does not achieve false alarm rates less than
α
\alpha
either. Although calibration procedures such as isotonic regression aim to achieve
E

Y
|
S
=
S
\text{E}(Y|S)=S
, this property does not have any direct implications on the false alarm rate. Furthermore, even if this property held at each timestep, it does not allow us to reason about the false alarm rate in the sequential hypothesis setting (see Appendix 8.1 for further discussion).
Similarly, randomized Ville successfully controls the false alarm rate on one dataset (MedQA) but not others (HotpotQA, MATH). The false alarm rate violations are likely due to density ratio estimation error, as randomized Ville controls the false alarm rate only for exact test martingales, not necessarily approximate ones. The PAC verifier (an application of Algorithm 1 to the raw verifier scores) is indeed able to control the false alarm rate, as expected. However, it suffers in power, as we discuss below.
4.2 E-valuator provides enhanced power over alternative methods
Next we analyze the empirical power across the same datasets and tasks (Figure 2, bottom). That is, power is the rate at which unsuccessful trajectories (“alternative”) are indeed flagged as unsuccessful. Across all datasets and all
α
\alpha
s, e-valuator achieves the highest power among methods that achieve empirical false alarm rates less than
α
\alpha
In those instances where the competing methods provide better power, it is at the cost of an inflated false alarm rate. For instance, in HotpotQA, at
α
=
\alpha=0.4
, the raw verifier provides a power of 0.84 but inflates the false alarm rate to 0.60. Similarly, randomized Ville has a power of 0.84 at the cost of a false alarm rate of 0.41.
In contrast, e-valuator provides a power of 0.78 and controls the false alarm rate at 0.31. The PAC verifier successfully controls the false alarm rate (0.12) at the cost of substantially less power (0.36). The PAC verifier results confirm that PAC thresholding alone (without the density ratio statistic) is insufficient: it controls FAR but achieves lower power, demonstrating that log-optimality is useful for detecting unsuccessful trajectories effectively. These findings hold true across datasets. Similar plots comparing false alarm rate control and power are available in Appendix 8.2 for the MMLU-Pro, AIME, and GSM8k datasets.
Figure 3: E-valuator terminates unsuccessful trajectories earlier, providing better token-accuracy tradeoff. (Top) Average run length under
ℋ
A
\mathcal{H}_{A}
↓
\downarrow
better): e-valuator rejects unsuccessful trajectories in fewer steps (on average) than competing methods. (Bottom) By terminating unsuccessful trajectories earlier, e-valuator recovers a larger fraction of the original accuracy (dashed line) for a given token budget. Results shown on MATH and MMLU-Pro. False alarm rate violations are marked with an X.
4.3 E-valuator terminates unsuccessful trajectories earlier and recovers a larger fraction of original accuracy under a limited token budget
Finally, we evaluate how quickly each method detects unsuccessful trajectories. Whereas power compares the rate at which unsuccessful trajectories are rejected (at any point), in this section we compare how early each method rejects, as measured by the average run length, or average number of steps it takes to reject a trajectory, under
ℋ
A
\mathcal{H}_{A}
. This is practically important: every additional step of an unsuccessful trajectory wastes tokens/compute.
E-valuator is able to detect unsuccessful trajectories earlier (Fig 3, row 1). For instance, at
α
=
\alpha=0.3
on the MATH dataset, e-valuator detects unsuccessful trajectories within 5.5 steps on average, whereas all competing baselines reject after at least 6.8 steps on average. Although the calibrated verifier achieves better average run length at
α
=
\alpha=0.5
on MATH, it fails to control the false alarm rate (Fig. 2). Similar to power, the PAC verifier terminates unsuccessful trajectories later than e-valuator, further confirming that the density ratio statistic (not just the PAC threshold alone) is important.
This results in a better tradeoff between token usage and accuracy (Fig 3, row 2). We count the number of tokens that are saved (i.e., how many tokens would have otherwise been generated if the trajectory weren’t terminated) and compare that to the total accuracy on the dataset. Note that using the full token budget is the “maximal” accuracy achievable, as this would entail never terminating any trajectory.
Comparing e-valuator to the verifier in terms of tokens saved versus total accuracy, we find that e-valuator outperforms all competing baselines in recovering accuracy with fewer tokens. For instance, on the MATH dataset, e-valuator achieved 49% total accuracy (86% of the original accuracy of 57%) using 84% of the original 381,804 tokens. By contrast, the raw, calibrated, and PAC verifiers each require more than 98% of the original token count to recover comparable accuracy. Similarly, on the MMLU-Pro dataset, e-valuator achieved 53% of the total accuracy using just 282,316 tokens, whereas the raw, calibrated, and PAC verifiers each require more than 300,000 tokens.
5 Discussion
In this paper, we introduced e-valuator, a method to improve any agent verifier model using sequential hypothesis testing. We convert the problem of detecting whether a trajectory is “successful” or not into a hypothesis testing problem, where we distinguish between verifier scores generated from the “successful” versus the “unsuccessful” distribution. We introduce a PAC procedure to control the false alarm rate even with estimated density ratios.
There are promising directions for future work. First, one can relax certain assumptions to avoid estimating the full joint density at each time
t
t
, such as assuming the verifier scores are i.i.d. across steps, which would allow universal inference algorithms [74] to construct exact e-processes from estimated density ratios. Second, one could use e-valuator for more nuanced test-time scaling strategies than the ones explored here, such as resampling bad trajectories. Finally, e-valuator can be used for other applications, such as early detection of unsafe or harmful trajectories.
6 Code and Data
Code is released on GitHub at https://github.com/shuvom-s/e-valuator and additionally as a Python package, e-valuator, available on PyPi at https://pypi.org/project/e-valuator/.
7 Acknowledgments
We thank Ian Waudby-Smith, Kexin Huang, Divya Shanmugam, Kyunghyun Cho, Manish Raghavan, the Recht Lab, Sidhika Balachandar, and Chang Ma for helpful feedback and discussions. This work was done while S.S. and D.P. were interns at Genentech.