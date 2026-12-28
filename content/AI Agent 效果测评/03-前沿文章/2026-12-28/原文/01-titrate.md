# 原文存档｜Titrate: Evaluating LLM Agents with Fewer Executions

> 来源：arXiv:2612.40453v1（cs.AI）　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.40453
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

How many more tasks we ought to run in evaluating a large language model agent depends, among other things, on what we mean by an accurate score. On SWE-bench Verified one can be off by twenty successes and still be within four percentage points of the full score. On CORE-bench Hard an error of two successes is already too large. We give the evaluator a choice of tolerance, in points, and let the number of tasks vary. Our procedure, Titrate, selects tasks successively. To decide when to stop we replay the procedure on earlier agents for which we know the answers to all the tasks, and use the errors we made on these agents to calibrate our predictions. There are relatively few such agents. We regularize the task parameters and give an alternative, randomized procedure which can dispense with the historical records altogether. A separate conformal version gives a formal risk bound. In comparisons with six baselines on six benchmarks, the largest reduction in mean absolute error over an adaptive baseline at equal budget was 30%. At a tolerance of four points we aimed for 95% coverage and obtained 91–97% across benchmarks on random splits, compared with as little as 73% for the strongest adaptive baseline. Where the benchmark calls for several attempts per task, we make one complete pass and decide which tasks warrant another attempt. This took about 20% fewer runs than repeating the tasks uniformly for much the same error.

1 Introduction
Of the 445 runs prescribed for an evaluation on Terminal-Bench 2.0 (The Terminal-Bench Team, 2025), only 89 are needed to try the agent on every task. One might reasonably ask, having got this far, whether it is worth making the remaining 356 runs. Much depends on what one proposes to do with the score. A change of a few points may be of little consequence in screening a large number of proposed modifications to an agent. It may quite reverse one’s decision as to which of two modifications to retain. Even given an allowance, say four points either way, it is far from clear how to go about dispensing with runs. Should we omit some tasks altogether, try each of the 89 just once, or make all five attempts on some tasks and fewer on others?
Questions of this sort arise quite naturally in tuning the harness of a large language model (LLM) agent. In the case of SWE-bench (Jimenez et al., 2023), the agent is given a GitHub issue to resolve. There may be a considerable amount of interaction with the environment in the course of arriving at a patch (Yang et al., 2024; Wang et al., 2025). All this work goes into obtaining a single binary observation, namely whether the agent resolved the issue. Much the same consideration applies to other benchmarks on which an agent has to carry out a task to completion (Yao et al., 2024; Siegel et al., 2024; The Terminal-Bench Team, 2025). To put a figure on the expense, the OpenHands team quotes $760 to $935 and over a day of sequential machine time for one pass over SWE-bench Verified (The OpenHands Team, 2026). In an automated search over harnesses, or where the agent itself proposes successive modifications, we would incur this expense for each candidate evaluated in full, including those subsequently discarded.
We shall take the full score as given, in the sense that it is the score specified by the benchmark, and try to estimate it to within a prescribed tolerance with as few executions as possible. For the time being suppose that, as in much of the work on efficient evaluation of LLMs (Polo et al., 2024; Kipnis et al., 2024; Hofmann et al., 2025; Li et al., 2025b), there is a single response to each question.
There is a curious difficulty with applying a subset method here. We are usually asked to supply the very quantity we wish to find out, viz., the number of tasks to run (Polo et al., 2024; Kipnis et al., 2024; Duan et al., 2026). A fraction such as a fifth of the benchmark would appear to put different benchmarks on a comparable footing. Yet at this fraction, even with our own choice of tasks, we got within four points for 95% of agents on SWE-bench Lite and only 41% on
τ
\tau
-bench airline (Table 3). Nor does a stopping criterion on the precision with which one has estimated an agent’s ability, as in Atlas (Li et al., 2025b), tell us directly how far off we are in points.
The distinction is of some practical importance when the data on which we base our choice of tasks are scanty. Atlas, for instance, has the benefit of results on 3,467 to 4,680 LLMs (Li et al., 2025b). The corresponding numbers in our study range from 22 to 174 agents. By chance alone a task may discriminate very well amongst a few agents. The better it appears to discriminate, the more likely an adaptive procedure is to pick it.
Our procedure, Titrate, makes use of a simple circumstance. For each of the earlier agents we can work out, at any stage of an abbreviated evaluation, just how much error we would have made had we stopped there. We regularize the task parameters, replay the choice of successive tasks on these agents and use the errors so obtained to calibrate a stopping rule. For ranking several agents we can also use the replays to settle on a common number of tasks in advance.
We can now return to the 356 runs left over in our example. An agent may fail on a second attempt at a task it has just solved (Mustahsan et al., 2025). It is the average over the prescribed attempts that enters the score. Having tried every task once, we give preference to those for which a further observation would, in expectation, remove most of the uncertainty in the score. To our knowledge the allocation of repeat attempts has not previously been considered in sequential methods for efficient agent benchmarking.
We make the following contributions.
•	• We give a procedure for choosing how many tasks to administer for a specified score tolerance and, where appropriate, which tasks to repeat.

•	• We give a randomized alternative that uses the agent’s own results to assess error when earlier agents are scarce or unrepresentative. A conformal alternative (Angelopoulos et al., 2024) bounds the probability of exceeding the tolerance for agents from the same population.

•	• We compare Titrate with six baselines on six benchmarks. At equal budgets the largest reduction in score error relative to the adaptive baselines Fluid (Hofmann et al., 2025) and Atlas was 30%. At four points the observed coverage on random splits ranged from 91% to 97% (target 95%), falling as low as 73% for Atlas. With repeat attempts we saved about 20% of the runs for much the same error as uniform rerunning.

2 Background and Related Work
Item response theory and adaptive testing.
It is worth spelling out what is being estimated in a computerized adaptive test (CAT), since we shall use much of the machinery of such tests for a somewhat different purpose. In the terminology of item response theory (IRT) our tasks are items. Let
θ
i
\theta_&#123;i&#125;
denote the ability of the
i
i
th agent. In the two-parameter logistic (2PL) model (Lord, 1980; Embretson and Reise, 2000), item
j
j
has difficulty
b
j
b_&#123;j&#125;
and discrimination
a
j
>
a_&#123;j&#125;>0
. At ability
θ
\theta
the probability of a correct response and the Fisher information about
θ
\theta
furnished by that response are, respectively,

p
j

θ
=
sigmoid
⁡
a
j

θ
−
b
j
I
j

θ
=
a
j

p
j

θ

−
p
j

θ
p_&#123;j&#125;(\theta)=\operatorname&#123;sigmoid&#125;\!\left(a_&#123;j&#125;(\theta-b_&#123;j&#125;)\right),\qquad I_&#123;j&#125;(\theta)=a_&#123;j&#125;^&#123;2&#125;\,p_&#123;j&#125;(\theta)\bigl(1-p_&#123;j&#125;(\theta)\bigr).

One fits the item parameters once, using agents for which the entire record is available. In administering the test one takes these estimates as given, presents the unused item for which
I
j

θ
^
i
I_&#123;j&#125;(\hat&#123;\theta&#125;_&#123;i&#125;)
is greatest, revises
θ
^
i
\hat&#123;\theta&#125;_&#123;i&#125;
in the light of the response, and so on (Wainer et al., 2000). If
Q
i
Q_&#123;i&#125;
is the set of items administered, a usual prescription is to continue until
∑
j
∈
Q
i
I
j
θ
^
i
−
/
\bigl(\sum_&#123;j\in Q_&#123;i&#125;&#125;I_&#123;j&#125;(\hat&#123;\theta&#125;_&#123;i&#125;)\bigr)^&#123;-1/2&#125;
is sufficiently small. Small in what units? The expression is a standard error for
θ
^
i
\hat&#123;\theta&#125;_&#123;i&#125;
. Even if we could take the item parameters as known, we should still have to translate a specification in points on a particular benchmark into one on the ability scale (Appendix A).
Efficient benchmarking.
For some purposes one would prefer to administer exactly the same short test to everybody. tinyBenchmarks and metabench (Polo et al., 2024; Kipnis et al., 2024) seek a representative subset for this purpose. A particularly simple prescription is to keep items of intermediate difficulty as judged by past pass rates (Ndzomga, 2026). Fixed items serve a somewhat different purpose in Growing Pains (Habba et al., 2026), where they anchor the calibration of new datasets across hundreds of models.
It is quite possible to let the identity of every item but the first depend on the responses and still to specify the length of the test beforehand. Thus in reading results on adaptive selection it matters how the authors arrived at the lengths reported. Fluid (Hofmann et al., 2025) varies the number of items from 10 to 500. The main comparison in PTA-IRT (Duan et al., 2026) is at a tenth of the bank. Both Fluid and Atlas (Li et al., 2025b) select items as the test proceeds and consider stopping on the standard error discussed above. For the choice of item one can even estimate difficulty from the wording of the task, as in Truong et al. (2025).
Why bother with a response model at all if it is the pass rate we want? One can draw tasks at random and continue until an interval for the pass rate is sufficiently narrow (Wang and others, 2025; Zhou et al., 2026; Hsu and Shekhar, 2026; Arviv et al., 2026). This has the considerable attraction of requiring no past responses. To get some idea of the cost, we replayed the tasks in uniform random order, allowing four points of error. On SWE-bench Verified a betting confidence sequence for sampling without replacement took 420 tasks out of 500. Even reading a fixed-sample interval repeatedly, with no allowance for the repeated looks, took 250. Our corresponding figure using past responses was 112. On CORE-bench Hard the three figures were much closer, 42, 41 and 30 out of 45. We use a regularized IRT fit to choose tasks and allocate repeat attempts, and calibrate the error of the score estimate itself.
Agent-specific information.
There is other information one might use in addition to the responses. Agent Psychometrics (Ge et al., 2026) relates success to task features and to components of ability associated with the model and scaffold. In PTA-IRT (Duan et al., 2026), earlier trajectories enter both the choice of a training subset and the estimation of ability.
3 Method
Suppose for the moment that we have seen an agent solve 30 of the 50 tasks we have given it. On a test of 500 tasks we know the contribution of these successes to the final score exactly, namely
/
30/500
. The difficulty is what to put down for the other 450 tasks. In particular, if we chose the 50 with some care, we can hardly assume that the agent would solve the remaining tasks in the same proportion.
Write
N
N
for the number of tasks. By a run we mean one attempt at one task, with outcome
Y
i

j
∈
&#123;
&#125;
Y_&#123;ij&#125;\in\&#123;0,1\&#125;
for agent
i
i
on task
j
j
. With one run per task, as in our main protocol, the quantity we wish to estimate is

s
i
=
N

∑
j
=
N
Y
i

j
s_&#123;i&#125;=\frac&#123;1&#125;&#123;N&#125;\sum_&#123;j=1&#125;^&#123;N&#125;Y_&#123;ij&#125;.

Where the instructions call for
T
i

j
T_&#123;ij&#125;
attempts, let
Y
i

j

r
Y_&#123;ijr&#125;
be the outcome on attempt
r
r
. We must average within a task before averaging over tasks, since otherwise tasks with more attempts would count for more. Thus we have

s
i
=
N

∑
j
=
N
T
i

j

∑
r
=
T
i

j
Y
i

j

r
Y
i

j

r
∈
&#123;
&#125;
s_&#123;i&#125;=\frac&#123;1&#125;&#123;N&#125;\sum_&#123;j=1&#125;^&#123;N&#125;\frac&#123;1&#125;&#123;T_&#123;ij&#125;&#125;\sum_&#123;r=1&#125;^&#123;T_&#123;ij&#125;&#125;Y_&#123;ijr&#125;,\qquad Y_&#123;ijr&#125;\in\&#123;0,1\&#125;.

We deal first with
T
i

j
=
T_&#123;ij&#125;=1
, for which
Y
i

j
=
Y
i

j

Y_&#123;ij&#125;=Y_&#123;ij1&#125;
and Equation 2 applies. We return to
T
i

j
>
T_&#123;ij&#125;>1
in Section 3.5.
For a specified
ε
\varepsilon
we want
|
s
^
i
−
s
i
|
≤
ε
|\hat&#123;s&#125;_&#123;i&#125;-s_&#123;i&#125;|\leq\varepsilon
at as little expense in runs as possible. We shall distinguish the test agent, for which we pay for each outcome we request, from the historical agents, for which we already have complete records. The latter serve twice, once to estimate the difficulty
b
j
b_&#123;j&#125;
and discrimination
a
j
a_&#123;j&#125;
in Equation 1, and again to assess the errors we are likely to make if we stop early.
3.1 Overview
Figure 1 shows what happens between two successive runs. Having revised our estimate of the score in the light of the last answer, we need an estimate of its error in points. We adjust the model’s prediction of this error by what we have learnt from the historical agents. Unless the adjusted figure is small enough or we have exhausted the allowance of tasks, we pick another task. Two agents need not get as far as one another in the test.
We use the same fitted task parameters for two rather different decisions, where to spend another attempt (Section 3.5) and how many tasks to allow each member of a group we wish to rank (Section 3.6). Each has its own criterion.
Figure 1: Titrate overview. (A) Training fits the task parameters and calibrates the stopping rule on historical agents. (B, C) Evaluation selects and runs tasks until the calibrated error is within
ε
\varepsilon
, and reruns tasks when a benchmark requires repeated attempts.
3.2 Regularized task parameters
Observe the square on
a
j
a_&#123;j&#125;
in Equation 1. With few agents it is quite possible for a task to separate them well by accident. An unduly large estimate of
a
j
a_&#123;j&#125;
then makes this very task attractive to a procedure looking for information (van der Linden and Glas, 2000). In fitting the 2PL we therefore confine
a
j
a_&#123;j&#125;
to
[
]
[0.4,2.5]
and charge a penalty
λ

∑
j
a
j
−
\lambda\sum_&#123;j&#125;(a_&#123;j&#125;-1)^&#123;2&#125;
for departures from unity. How far to pull the estimates back towards one we decide by varying
λ
\lambda
on a validation set drawn from the historical agents.
3.3 Task selection and score estimation
Starting with a normal prior fitted on the historical agents, we revise the distribution of
θ
i
\theta_&#123;i&#125;
after each response. At its current mean
θ
^
i
\hat&#123;\theta&#125;_&#123;i&#125;
we look for the unused task with the greatest
I
j

θ
^
i
I_&#123;j&#125;(\hat&#123;\theta&#125;_&#123;i&#125;)
. If we have so far administered the tasks in
Q
i
Q_&#123;i&#125;
, our estimate is

s
^
i
=
N

∑
j
∈
Q
i
Y
i

j

+
∑
j
∉
Q
i
p
j

θ
^
i
\hat&#123;s&#125;_&#123;i&#125;=\frac&#123;1&#125;&#123;N&#125;\Bigl(\sum_&#123;j\in Q_&#123;i&#125;&#125;Y_&#123;ij1&#125;+\sum_&#123;j\notin Q_&#123;i&#125;&#125;p_&#123;j&#125;(\hat&#123;\theta&#125;_&#123;i&#125;)\Bigr).

In our example, suppose the second sum comes to 250. We would report
+
/
=
(30+250)/500=56\%
, whereas extrapolating the observed proportion
/
30/50
would give 60%. Notice that however poor the fit, the model gets no say in the first sum. Algorithm 1 in Appendix A gives the procedure in full.
3.4 Calibrated stopping rule
For the purpose of deciding whether to go on, merely putting the posterior mean into Equation 4 will not do. There is uncertainty both about the mean number of further successes and about the outcomes at a given mean. Integrating over ability to allow for both, we obtain the following prediction of absolute error after
K
K
tasks,
u
i

K
=
/
π

SD
post
⁡
s
^
i
u_&#123;i&#125;(K)=\sqrt&#123;2/\pi&#125;\,\operatorname&#123;SD&#125;_&#123;\mathrm&#123;post&#125;&#125;(\hat&#123;s&#125;_&#123;i&#125;)
. Here
SD
post
\operatorname&#123;SD&#125;_&#123;\mathrm&#123;post&#125;&#125;
is the posterior standard deviation of the score, and
/
π
\sqrt&#123;2/\pi&#125;
converts it into the mean absolute error of a normal variable. It assumes known task parameters and can understate the error.
We can check the prediction before using it. On each internal division of the historical agents we fit on one part and administer the test to the other, revealing one response at a time. Since we know how each of these agents actually scored, we can enter alongside each
u
u
the error
e
=
|
s
^
i
−
s
i
|
e=|\hat&#123;s&#125;_&#123;i&#125;-s_&#123;i&#125;|
we would have made at that point. Sort these pairs on
u
u
and group them into ten bins. For target coverage
−
α
1-\alpha
, take the
−
α
(1-\alpha)
-quantile of the ratios
e
/
u
e/u
in the appropriate bin as our factor
c
−
α

u
c_&#123;1-\alpha&#125;(u)
. We stop at the first
K
K
for which

c
−
α

u
i

K

u
i

K
≤
ε
c_&#123;1-\alpha&#125;\bigl(u_&#123;i&#125;(K)\bigr)\,u_&#123;i&#125;(K)\leq\varepsilon.

For example, at four points (
ε
=
\varepsilon=0.04
on our
[
]
[0,1]
scale), an error prediction of one point will do even if we have to treble it. There is a proviso. We go no further than
K
max
=
min
⁡
N
K_&#123;\max&#125;=\min(N,200)
and count the agent at
K
max
K_&#123;\max&#125;
even if Equation 5 still fails there. At the stopping times selected in replay we also keep the errors with their signs. We subtract their mean from the score we report.
By coverage we mean the proportion of agents for which
|
s
^
i
−
s
i
|
≤
ε
|\hat&#123;s&#125;_&#123;i&#125;-s_&#123;i&#125;|\leq\varepsilon
. We put
α
=
\alpha=0.05
in this default rule. How near we come to 95% is an empirical matter, depending in particular on how well the earlier agents represent the new ones. No assurance about an individual agent follows.
There are two respects in which one might find this arrangement unsatisfactory.
One may have little reason to trust the earlier records. In the randomized variant we can check our predictions against the agent actually under test. We draw from the unused tasks, favouring those about which we are least certain but giving each a positive chance. We correct the score with the errors we observe, weighting by the reciprocal of the probability of selection. Both the variability of the corrected estimates and the model estimate of variance enter the stopping criterion.
Alternatively, even with representative agents one may require a bound on risk. In the conformal variant we substitute a single
c
c
, chosen by conformal risk control (Angelopoulos et al., 2024), for the ten factors. For a new draw from the same population the probability of missing by more than
ε
\varepsilon
is then at most
α
\alpha
. We pay for this assurance in extra tasks (Appendix C.1.2).
3.5 Extension to repeated attempts
Suppose now that we have gone once through the list of tasks. We call this a pass. For Equation 3 we may still have most of the runs ahead of us. In our usual arrangement we make this first pass as a matter of course and decide how to distribute the remaining attempts.
A fresh start on a task need not imply that we know nothing about the outcome. An otherwise able agent may, for instance, be unable to use a particular tool. Each time we reset the agent and its environment we leave this disability intact. We take the attempts to be independent given the unknown chance
p
i

j
p_&#123;ij&#125;
of success, allowing for departures from the 2PL prediction by an agent–task effect
δ
i

j
\delta_&#123;ij&#125;

logit
p
i

j
=
a
j
θ
i
−
b
j
+
δ
i

j
δ
i

j
∼
𝒩
σ
j
Y
i

j

r
∣
p
i

j
∼
Bernoulli
p
i

j
\operatorname&#123;logit&#125;p_&#123;ij&#125;=a_&#123;j&#125;(\theta_&#123;i&#125;-b_&#123;j&#125;)+\delta_&#123;ij&#125;,\quad\delta_&#123;ij&#125;\sim\mathcal&#123;N&#125;(0,\sigma_&#123;j&#125;^&#123;2&#125;),\quad Y_&#123;ijr&#125;\mid p_&#123;ij&#125;\sim\operatorname&#123;Bernoulli&#125;(p_&#123;ij&#125;).

We estimate
σ
j
\sigma_&#123;j&#125;
from earlier attempts. There is just one
δ
i

j
\delta_&#123;ij&#125;
for all attempts by
i
i
at
j
j
. Thus after a failure we revise downwards our estimate of
p
i

j
p_&#123;ij&#125;
for the next attempt, even though nothing in the conduct of that attempt has changed.
With
p
¯
=
𝔼
⁡
[
p
i

j
]
\bar&#123;p&#125;=\mathbb&#123;E&#125;[p_&#123;ij&#125;]
and
ρ
=
Var
⁡
p
i

j
/
[
p
¯

−
p
¯
]
\rho=\mathrm&#123;Var&#125;(p_&#123;ij&#125;)/[\bar&#123;p&#125;(1-\bar&#123;p&#125;)]
, the variance of the average of
R
R
attempts is

Var
⁡
Y
¯
i

j
=
p
¯

−
p
¯
R

&#123;
+
R
−

ρ
&#125;
\mathrm&#123;Var&#125;(\bar&#123;Y&#125;_&#123;ij&#125;)=\frac&#123;\bar&#123;p&#125;(1-\bar&#123;p&#125;)&#125;&#123;R&#125;\&#123;1+(R-1)\rho\&#125;.

Letting
R
R
increase indefinitely would still leave us with
Var
⁡
p
i

j
\mathrm&#123;Var&#125;(p_&#123;ij&#125;)
in this prediction. How much we stand to gain by trying again consequently depends on the uncertainty about the pair.
Allocating reruns.
After one run on every task, we estimate the score from observed successes and posterior predictions for all remaining attempts. Let
V
i

j
V_&#123;ij&#125;
be the variance of an agent–task pair’s contribution to that score and
V
i

j
y
V_&#123;ij&#125;^&#123;(y)&#125;
its variance after observing one further outcome
y
y
. The expected reduction is

g
i

j
=
V
i

j
−
[
p
^
i

j

V
i

j
+
−
p
^
i

j

V
i

j
]
g_&#123;ij&#125;=V_&#123;ij&#125;-\bigl[\hat&#123;p&#125;_&#123;ij&#125;V_&#123;ij&#125;^&#123;(1)&#125;+(1-\hat&#123;p&#125;_&#123;ij&#125;)V_&#123;ij&#125;^&#123;(0)&#125;\bigr].

Here
p
^
i

j
\hat&#123;p&#125;_&#123;ij&#125;
is the predicted probability that the next attempt succeeds. The criterion
g
i

j
g_&#123;ij&#125;
is computed for each pair separately, under the joint posterior of the ability and the pair effect. It ignores the covariance that the shared ability creates between pairs, so it approximates the reduction in the variance of the whole score. We allocate batches of reruns to tasks with the largest
g
i

j
g_&#123;ij&#125;
. Tables 5 and 6 fix the run budget in advance. A tolerance-based rerun rule is evaluated in Appendix C.2.2. Every method’s budget includes the first pass. The criterion does not depend on the first pass, because Equation 8 is also defined for a pair that has not been run. When a first pass is not required, we apply it to all agent–task pairs, and one budget covers both.
3.6 Extension to ranking a group of agents
If several versions of an agent are up for selection, or a batch of submissions is to be placed on a leaderboard, it may suffice to get their order right. We then settle on a common number
K
∗
K^&#123;*&#125;
of tasks before seeing a single response from the group. To see how large to make it, compare the variance
V
V
of historical abilities with the variance
v
⁡
K
v(K)
of an ability estimate based on
K
K
tasks. For the latter we replay the test on the historical agents and average the reciprocals of the accumulated Fisher information. A Gaussian approximation gives the following prediction
τ
^

K
\widehat&#123;\tau&#125;(K)
of Kendall’s
τ
\tau
with the true order and hence our group-budget rule,

τ
^

K
=
π

arcsin
⁡
V
V
+
v
⁡
K
+
d
K
∗
=
min
⁡
&#123;
K
≥
:
τ
^

K
−
m
q

K
≥
τ
∗
&#125;
\widehat&#123;\tau&#125;(K)=\frac&#123;2&#125;&#123;\pi&#125;\arcsin\sqrt&#123;\frac&#123;V&#125;&#123;V+v(K)&#125;&#125;+d,\qquad K^&#123;*&#125;=\min\&#123;K\geq 4:\widehat&#123;\tau&#125;(K)-m_&#123;q&#125;(K)\geq\tau^&#123;*&#125;\&#125;,

where we ask for correlation
τ
∗
\tau^&#123;*&#125;
and allow at least four tasks. We correct the approximation by the offset
d
d
measured on replay at the full length of the test. To allow for overprediction we subtract
m
q

K
m_&#123;q&#125;(K)
, the
q
q
-quantile of the excess of predicted over observed correlation on internal historical splits. Only the number
K
∗
K^&#123;*&#125;
is common to the group. We choose the tasks adaptively for each agent and order the agents by posterior mean ability (Appendix C.4).
4 Experimental Setup
One can leave out a row or a column of a table of agents by tasks. It is important here that we left out rows. We wished to find out how well we could score an agent we had never seen on tasks about which we already knew something. On Toolathlon, for example, this left us with 16 complete records from which to learn and six agents to score. We made 30 random divisions on each benchmark in the proportions 75% and 25%, using each division for all the methods.
Table 1 gives particulars of the data, taken from the public leaderboards and the collections of responses available to us (Kapoor and others, 2025; Ge et al., 2026). We have two sets of repair problems (SWE-bench Verified and Lite), one of scientific reproduction problems (CORE-bench Hard), two involving the use of tools (
τ
\tau
-bench airline and Toolathlon), and one of terminal tasks (Terminal-Bench 2.0) (Jimenez et al., 2023; Siegel et al., 2024; Yao et al., 2024; Li et al., 2025a; The Terminal-Bench Team, 2025).
Benchmark
Domain
Agents
Tasks
Attempts per task
Runs per evaluation
SWE-bench Verified
code repair
SWE-bench Lite
code repair
CORE-bench Hard
scientific reproduction
τ
\tau
-bench airline
tool use
Terminal-Bench 2.0
terminal tasks
Toolathlon
tool use
Table 1: Evaluation datasets. Runs per evaluation is what the official protocol spends on one agent.
For a given division we could ask how far out we were on average, how often we were out by more than the allowance, or how nearly we got the agents in the right order. For the first we took absolute differences in percentage points from the full pass rates and averaged them (MAE). For the second we allowed four, three and two points in turn, aiming to be within the allowance 95% of the time. For the third we computed Kendall’s
τ
\tau
on the held-out rows, taking the order by full score as given.
We used the authors’ implementations of tinyBenchmarks, Fluid, Atlas and PTA-IRT (Polo et al., 2024; Hofmann et al., 2025; Li et al., 2025b; Duan et al., 2026). Two further comparisons use the same subset for every test agent in a split. In one we followed classical test theory (CTT), retaining the tasks most highly correlated with the earlier agents’ full scores. In the other we retained tasks with intermediate pass rates (Ndzomga, 2026). Appendix B.2 details how we obtained a prediction of the full pass rate from each baseline.
There is a small trap in comparing costs. Selecting one Terminal-Bench 2.0 task in Table 2 entitles a method to see the outcome of a vote. Selecting it in Table 5 entitles it to see just one attempt. The distinction applies equally to Toolathlon. In either case we judge the answer against Equation 3.
•	• When choosing tasks (Tables 2, 3, 4 and 7), choosing one task incurs the cost of all its recorded attempts. We took the majority vote on that task for every method including our own, with one exception. The random subset in Table 3 gets the average of all its attempts.

•	• When choosing runs (Table 5), we allowed each method one attempt on every task before allocating the remaining runs. We used precisely the same score estimator for Titrate and for uniform rerunning, so that any difference between the two is due to where the runs went. A third method makes the allocation as in Titrate but fits a binomial 2PL omitting δ
i

j

\delta_&#123;ij&#125;

in Equation 6. In Table 6 we removed the requirement of a first pass and charged all attempts to a single budget (Section 5.2).

For the bootstrap we kept the results on any one division together in drawing a resample (2,000 resamples in the main comparisons). The intervals are unadjusted except for the fixed-budget comparisons of score error with Atlas and random subsets, where we used Holm’s correction (Appendix B.2). For details of the construction of the data and the implementations see Appendix B, and for the choice of penalty see Appendix D.6.
5 Results
5.1 Estimating one agent’s score
Had we known beforehand how many tasks we were going to use on average, we could have given every agent just that number and done about as well. This is the comparison between met and fixed in Table 2. There is a small difference in scoring here, since only the former includes the correction for stopping bias. The point of the rule is that we did not have to supply this number. We supplied an allowance of four, three or two percentage points.
Take four points. We got within this allowance for 91–97% of the agents, using about a fifth of Verified and of Lite, 45% of Toolathlon and fully 67–82% of the three smaller tests. On CORE-bench Hard a single answer is worth 2.22 points, on
τ
\tau
-bench airline two points. We can thus afford a discrepancy of less than two answers on the former and just two on the latter, as against twenty on Verified.

ε
=
\varepsilon=4
points
ε
=
\varepsilon=3
points
ε
=
\varepsilon=2
points
Benchmark (tasks)
tasks
met
fixed
tasks
met
fixed
tasks
met
fixed
Verified (500)
Lite (300)
CORE (45)
τ
\tau
-bench (50)
TB 2.0 (89)
all
Toolathlon (108)
Table 2: The stopping rule at three tolerances
ε
\varepsilon
. Tasks is the mean number of tasks at stopping, and met is the share of test agents whose error is within
ε
\varepsilon
(target 0.95). Fixed is the share within
ε
\varepsilon
if every agent instead ran this mean number of tasks, and all means that the whole benchmark is run. On Terminal-Bench 2.0 at two points, every agent runs all tasks. The estimate is then the majority-label pass rate, while the reference averages attempts, so only about 0.6 of agents fall within two points. An agent that reaches
K
max
=
min
⁡
N
K_&#123;\max&#125;=\min(N,200)
without meeting Equation 5 is counted at
K
max
K_&#123;\max&#125;
. On Verified this happens to 2%, 54% and 85% of test agents at four, three and two points, and on Lite to 5% at two points. Met subtracts a stopping-bias correction estimated on historical agents, and fixed does not.

A fifth of the tasks
Atlas’s rule
Titrate’s rule
Benchmark (tasks)
tasks
random
Titrate
tasks
met
tasks
random
met
Verified (500)
Lite (300)
CORE (45)
τ
\tau
-bench (50)
TB 2.0 (89)
Toolathlon (108)
Table 3: Three ways to set the number of tasks at a four-point tolerance: a fixed fifth of the tasks, Atlas’s stopping rule, and Titrate’s stopping rule. Entries other than task counts are the share of test agents within four points of their full-benchmark score, and bold marks the highest share in each row. Random is a uniform random subset of the same size, scored by the pass rate of all attempts it ran.
How much of this result could we have obtained merely by drawing more tasks at random? In Table 3, a random fifth of the tasks sufficed for 26–67% of agents. Choosing the fifth ourselves raised the range to 41–95%. Even allowing the random draw as many tasks as our stopping rule used gave 55–91%, against our 91–97%. The one tie, at 91% on Terminal-Bench 2.0, deserves mention. The random draw had the benefit of the average of all attempts on the tasks it drew, whereas we worked with the majority vote.
For Atlas we took the most stringent standard error in its paper, stopping below 0.1. On Verified we spent more tasks than Atlas and got more agents within tolerance. Elsewhere we spent fewer for much the same or better coverage.
If we are to spend a fifth of the tasks in any event, the largest advantage over the adaptive methods occurs on Lite (Table 4). The errors in points were 1.56 for Titrate, 2.23 for Atlas and 2.05 for Fluid, reductions of 30% and 24%, respectively. Our mean error at this budget was lower than that of each of the six baselines on all six tests.

Verified (100)
Lite (60)
CORE (9)
τ
\tau
-bench (10)
TB 2.0 (18)
Toolathlon (22)
Method
MAE
τ
\tau
MAE
τ
\tau
MAE
τ
\tau
MAE
τ
\tau
MAE
τ
\tau
MAE
τ
\tau
tinyBenchmarks
3.13†
0.908†
3.09†
0.857†
8.89†
0.622†
9.55†
0.525†
5.33†
0.834†
6.83†
0.660†
CTT subset
2.70†
0.915†
3.10†
0.868†
5.78†
0.692†
4.58†
0.845†
3.91†
0.747†
Mid-range subset
4.08†
0.914†
2.62†
0.898†
6.36†
0.726†
5.50†
0.816†
3.33†
PTA-IRT
2.47†
0.905†
3.09†
0.849†
8.51†
0.665†
7.26†
4.55†
0.868†
6.80†
0.745†
Fluid
1.89†
0.918†
2.05†
0.887†
5.88†
7.00†
0.538†
0.896†
3.50†
0.719†
Atlas
2.00†
0.920†
2.23†
0.885†
7.91†
0.547†
4.01†
0.723†
Titrate
Table 4: Score error and ranking quality at a fifth of the benchmark, with task counts in parentheses. MAE is in percentage points and
τ
\tau
is the Kendall correlation among test agents, averaged over 30 splits. Bold marks the best value in each column, and †/∗ mark values significantly worse/better than Titrate. Marks on Atlas’s score error on the four single-attempt benchmarks are Holm-adjusted (Appendix B.2), and all other marks are unadjusted 95% paired bootstrap intervals. Atlas’s fit failed on 2 of the 30
τ
\tau
-bench splits. Its
τ
\tau
-bench entries average the other 28, and its paired tests use those 28.
5.2 Deciding which tasks to run again
One way of reading Table 5 is to ask how many of the 267 runs spent on three passes of Terminal-Bench 2.0 we could have spared. At 214 runs we were already down to 0.81 points of error, compared with 0.87 for the three uniform passes. The saving is about 20%. On Toolathlon the corresponding comparison is 216 runs against 270, with errors of 0.55 and 0.56 points. At each budget tabulated we also obtained the least error when comparing like numbers of runs. For the 14 models for which we have public cost records on Toolathlon, we estimate a saving of 25.4% in dollars (Appendix C.2.3).

TB 2.0 (89 tasks, 445 runs in full)
Toolathlon (108 tasks, 324 runs in full)
Total runs per agent
Uniform rerunning
Binomial 2PL
Titrate
Table 5: Score error after rerunning selected tasks. Every method runs each task once and then reruns tasks, and each column is the total number of runs per agent. Entries are MAE in percentage points, averaged over 30 splits. Uniform rerunning and Titrate use the same score estimator. The binomial-2PL row allocates and estimates with its own model, which treats attempts as independent, so its error differs already after the first pass.
We have so far insisted on seeing every task once. In Table 6 we let a second attempt at one task compete with a first attempt at another for the same run (Section 3.5). All three rows aim at the average over all attempts. Uniform passes takes tasks in random order on successive passes and averages what it sees. Both versions of Titrate use Equation 8 and predict the outcomes left unseen. To obtain the row without reruns we simply struck each task off the list upon first using it.
Up to about half a pass it made little difference whether we struck the task off or left it on. Thereafter it paid to leave it on (Appendix C.2.4). With reruns allowed we did better than uniform passes at every budget on both tests. On Terminal-Bench 2.0, for instance, 67 runs gave an error of 1.87 points, against 2.18 for a complete pass of 89.

Terminal-Bench 2.0 (89 tasks)
Toolathlon (108 tasks)
Total runs per agent
Uniform passes
Titrate without reruns
Titrate with reruns
Table 6: One run budget for choosing tasks and reruns. Each column is a total number of runs per agent, and entries are MAE in percentage points over 30 splits. Bold marks the lowest error in each column, and a dash marks a budget that needs reruns.
5.3 Ranking a group of agents
Benchmark
Target
Fluid
Atlas
Titrate
SWE-bench Verified
τ
≥
\tau\geq 0.9
±
\pm
±
\pm
14†
±
\pm

τ
≥
\tau\geq 0.95
±
\pm
24†
±
\pm
20†
±
\pm
SWE-bench Lite
τ
≥
\tau\geq 0.9
±
\pm
17†
±
\pm
15†
±
\pm

τ
≥
\tau\geq 0.95
±
\pm
23†
±
\pm
22†
±
\pm
CORE-bench Hard
τ
≥
\tau\geq 0.9
±
\pm
±
\pm
±
\pm

τ
≥
\tau\geq 0.95
±
\pm
1†
±
\pm
2†
±
\pm
τ
\tau
-bench airline
τ
≥
\tau\geq 0.9
±
\pm
2†
±
\pm
2†
±
\pm

τ
≥
\tau\geq 0.95
±
\pm
1†
±
\pm
1†
±
\pm
Terminal-Bench 2.0
τ
≥
\tau\geq 0.9
±
\pm
3†
±
\pm
±
\pm

τ
≥
\tau\geq 0.95
51 [46, n.r.]
n.r.
67 [48, n.r.]
Table 7: Tasks per test agent to reach a target Kendall
τ
\tau
with the order by full-benchmark score. Here
±
\pm
or brackets give the 95% interval over splits. Bold marks the fewest tasks, n.r. means not reached on the whole benchmark, and † means that Titrate needs significantly fewer tasks. Atlas’s
τ
\tau
-bench curve averages the 28 splits on which its fit succeeded.
We can answer the question of how many tasks to give a group either before or after observing the results. Table 7 does the latter. At each task count we ordered the agents by each method’s predicted full pass rate and compared this order with that by actual score. Reading along to the first count for which the average Kendall
τ
\tau
over 30 splits attained the specified value, we found Titrate required the fewest tasks in 9 of 10 cases.
For a decision in advance we had to rely on the historical agents alone (Section 3.6). Taking the 0.98 quantile for the margin
m
q
m_&#123;q&#125;
q
=
q=0.98
), we met the target on average in 93% of the splits (Appendix C.1.4).
5.4 Evaluating agents that differ from the historical ones
A random division can put quite recent submissions on both sides of the divide. In practice, of course, we cannot use tomorrow’s submissions to calibrate today’s test. We therefore compared the default rule with the randomized one of Section 3.4, which can estimate error from the responses of the agent at hand even if there are few earlier agents to go on. We made six cuts by date, using the earliest 50–75% for training and the next 25% for testing. Separately we reserved the best quarter by full score and drew 90% of the remainder for training on each of 30 repetitions.

Default rule
Randomized variant
Benchmark (tasks)
Test agents
Coverage
Tasks
Coverage
Tasks
Verified (500)
Later submissions
Verified (500)
Strongest quarter
Lite (300)
Later submissions
Lite (300)
Strongest quarter
CORE (45)
Strongest quarter
τ
\tau
-bench (50)
Strongest quarter
Table 8: The default rule and the randomized variant when test agents differ from the historical agents. Coverage is the share of test agents within four percentage points of the full score, with a target of 95%. Tasks is the mean number of tasks run.
On the later Verified submissions the default rule used 61 tasks on average. It got within four points for only 85% of agents (Table 8). We could get back to the intended 95% by randomizing, at the cost of running 129 tasks. On Lite we obtained 88% with the default rule on later submissions and only 82% on the best quarter.
On both SWE-bench tests randomization gave close to 95% in either arrangement, using more tasks but still well short of a full pass. We would have gained little by making the same change on the two small tests. The default already met the target, whereas with randomization we achieved 90.6% on CORE and used all 50 tasks on
τ
\tau
-bench. There are, after all, only about two tasks in our entire allowance here (Section 5.1). On Terminal-Bench 2.0 we drew individual attempts. With 148–157 of the 445 runs we came a little short at 92.5–93.4%.
Finally we withheld even the earlier responses on Verified and Lite (Appendix D.5). With nothing to go on but the new agent’s record, the randomized procedure used 250 tasks out of 500 on Verified and 184 out of 300 on Lite, for 95% and 96% coverage respectively.
6 Analysis
On
τ
\tau
-bench with ten tasks our correlation with the final order was 0.617 (last column of Table D.1). How much of this figure would we have lost by borrowing the estimate of ability from Fluid? Very little, as it turns out, just 0.006. Had we borrowed the task parameters instead we should have lost 0.101. We have deliberately picked the column in which both differences were greatest. In one instance, Terminal-Bench 2.0 with nine tasks, we should even have gained 0.003 by the latter substitution. Subject to this qualification we attribute most of the improvement to regularizing the task parameters.
It is tempting to read Appendix C.1.3 as saying that we could get by with 15 to 20 earlier agents. This would be a fair reading for predicting scores on Verified, Lite and Terminal-Bench, where we lost little in accuracy by so restricting the fit. But we told the procedure in advance to run a tenth of the tasks. How many agents we should need if we also left it to decide when to stop remains open.
7 Limitations
There is a difficulty with relying on early submissions to tell us how accurately we shall score later ones. The sort of agent for which we most want a new evaluation may be poorly represented amongst those we have already evaluated. We fell short of the nominal coverage in just this circumstance (Section 5.4). Randomization helped on SWE-bench, though it carries no coverage guarantee. We have no general answer as to how many agents one needs for calibration.
There is also rather little room for economy on a benchmark of fewer than 100 tasks, each of which accounts for more than a point (Appendix C.4). Our estimate of a saving of about 20% from allocating repeat attempts comes from just two benchmarks, Terminal-Bench 2.0 and Toolathlon. On Terminal-Bench 2.1 and 4.0 we had only 16 and 13 historical agents, respectively. Here the advantage over uniform rerunning was unreliable (Table C.7). Judged against an independent reference we did no better there than simply making one complete pass at the same cost in runs (Appendix D.3).
A run is a convenient but variable unit of expense. For the 35 SWE-bench Verified submissions for which we examined costs with a common scaffold, the 18% of tasks run accounted for 22% of the bill (Appendix D.4). Finally, all our errors are relative to the score the benchmark would have assigned. How well that score predicts performance in use is outside the scope of this study.
8 Conclusion
In retrospect we could have specified a fifth of the tasks on either SWE-bench dataset and done reasonably well at four points. Had we made the same prescription for
τ
\tau
-bench airline we should have missed by more than four points for well over half the agents. What we gained by using Titrate was a way of working out how much of each test to give, starting with the four points. On random splits we got within this allowance for 91–97% of agents across the six tests.
We would attach some importance to the qualification about random splits. Where the later or the better agents were set aside for testing, we could still get close to 95% coverage on both SWE-bench datasets by drawing tasks at random with unequal probabilities and estimating the error from the new agent’s own record. There is a further choice to be made on Terminal-Bench 2.0 and Toolathlon, even if one insists on trying every task. By exercising some choice as to which to try again we saved roughly one execution in five for much the same accuracy as repeating them uniformly.

Reproducibility statement
The material at https://github.com/JundaHe/titrate-replication includes, besides the code, the actual files from which we made the tables. We include the response matrices as well, since it is rather easy, starting with the same public records, to arrive at a different matrix (see Appendix B.3). For anyone wishing to repeat the comparisons, two details matter in particular. We used the same division of agents for the methods being compared, and modified the released implementations as described in Appendix B.2.
Ethics statement
We used published records of agent evaluations throughout. No human subjects or private data were involved. A possible misuse of our figures would be to take the number of tasks we saved on one set of agents as licence to omit as many on the next. For this reason we give the errors and the frequency with which we met the stated tolerance, including instances in which the calibration failed to transfer.