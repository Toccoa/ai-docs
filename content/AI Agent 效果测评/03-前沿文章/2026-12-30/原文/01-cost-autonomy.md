# 原文存档｜The Cost of Autonomy for AI Agents with Hidden Errors

> 来源：arXiv:2612.45280v1（cs.AI）　｜　日期：2026-12-28
> 原文链接：https://arxiv.org/abs/2612.45280
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

AI agents are starting to make many decisions on their own, such as approving payments or changing bookings, and they often get no sign when a decision is wrong. We ask how such an agent can act on its own and still guarantee, with high probability, that the total harm of its mistakes stays below a budget at all times. If the agent faces one kind of decision with a steady error rate, and its reviewers are always right, a single test at the start can be enough. If its errors can change unpredictably, we prove that even a perfect track record is not enough. Whatever rule it follows, the agent also needs ongoing random audits and a large enough budget, even if it never makes a mistake. We prove a lower bound on this budget and give a simple rule that achieves it. In experiments on real decisions from two AI models, Jev and Kev-9B, a fixed 0.9 confidence threshold never broke a small budget while the tasks stayed easy. When we switched to harder tasks, it broke that budget in over 90% of runs. Our rules kept this below 5% by sending more decisions to a reviewer.
Keywords:
AI agents, decision models, safe autonomy, escalation, auditing, sequential testing
1 Introduction
Consider an agent that handles refund requests for an online store. For each request it asks a decision model whether the refund complies with the store’s policy. It then either follows the model’s recommendation or escalates the request to a human reviewer. When it issues a refund, it sees that the refund went through. It does not see whether the refund was right: a refund that breaks the policy looks like any other unless someone audits it later. The agent is useful only if it handles most requests alone. It is safe only if the money lost to wrong refunds stays within a budget that the store accepts.
Table 1: The cost of autonomy at a glance. Valid:
S
t
<
B
t
S_{t}<B_{t}
at all times with probability at least
−
δ
1-\delta
(at the horizon for the stable lower bounds).
q
b
=
b
/
h
q_{b}=b/h
;
k
a
δ
=
⌈
log
⁡
/
δ
/
log
⁡
/
−
a
⌉
≈
/
a

log
⁡
/
δ
k_{a,\delta}=\lceil\log(1/\delta)/\log(1/(1-a))\rceil\approx(1/a)\log(1/\delta)
†
\dagger
: one class of decisions that the agent cannot tell apart, equal impacts, no audits; escalations are limits of expected totals for acting on all decisions; “first order”: as
δ
→
\delta\to 0
at fixed rates.
Setting
Cost
Necessary for every valid controller
Attained (proved)
Stable world, truthful labels,
q
<
q
b
q<q_{b}
† (Theorems 1 and 1)
escalations
at least
log
/
δ
/
kl
q
∥
q
b
\log(1/\delta)/\mathrm{kl}(q\|q_{b})
; at
q
=
q=0
this is
log
⁡
/
δ
/
log
⁡
/
−
q
b
≤
h
/
b

log
⁡
/
δ
\log(1/\delta)/\log(1/(1-q_{b}))\leq(h/b)\log(1/\delta)
to first order, by test-then-act
Checks the environment can foresee, constant
B
B
(Proposition 2)
unchecked acts
fewer than
⌈
B
/
h
⌉
\lceil B/h\rceil
with probability at least
−
δ
1-\delta
when no decision is wrong
⌈
B
/
h
⌉
−
\lceil B/h\rceil-1
by the exposure cap, given enough decisions
Errors may fall on acts, constant
B
B
, audit probability at most
ω
\omega
per act (Theorem 2)
reserve
B
B
B
>
h

k
ω
δ
B>h\,k_{\omega,\delta}
, to be sure of beating the exposure cap when no decision is wrong
exactly, by the zero-tolerance guard (Proposition 4), given enough decisions
Every decision gets harder, constant
B
B
, chance of a check at most
κ
\kappa
(Proposition 3)
reserve
B
B
B
>
h
⁡
k
κ
δ
−
B>h(k_{\kappa,\delta}-1)
within
h
h
, by the zero-tolerance guard
Acting on every decision with probability at least
−
α
1-\alpha
in
P
q
sil
P^{\mathrm{sil}}_{q}
q
=
q
b
−
Δ
q=q_{b}-\Delta
(Proposition 5)
initial reserve
b
b_{0}
of order
h
/
Δ
h/\Delta
as
Δ
→
\Delta\to 0
of order
h
/
Δ
h/\Delta
, by the exact guard of Proposition 5(b)
Known informative overseer noise,
q
<
q
b
q<q_{b}
† (Proposition 6)
escalations
at least
log
/
δ
/
kl
q
~
q
∥
q
~
q
b
\log(1/\delta)/\mathrm{kl}(\tilde{q}(q)\|\tilde{q}(q_{b}))
to first order, by test-then-act
Unknown noise, misses at most
c
¯
<
\bar{c}<1
, target share
f
f
† (Proposition 7)
share
f
f
acted on
needs label rate
q
~

q
≤
−
c
¯

q
b
/
f
\tilde{q}(q)\leq(1-\bar{c})q_{b}/f
every such
f
f
, including equality, with a known horizon (Proposition F.1)
Since September 2026, decision models have been a product category. Jev (TypeSafe AI, 2026), OpenAI’s Decisions API (OpenAI, 2026) and Microsoft-Decision-1 (Microsoft, 2026) score the answer options of a typed question quickly, and benchmarks rank them (Artificial Analysis, 2026). Agent builders have placed them in front of tool calls with fixed thresholds and no guarantee on realized harm (Shoham et al., 2026; Beno, 2026). In our small-reserve replays, a
threshold broke the budget after every switch to harder tasks; matched replays without a switch stayed within budget. An agent that makes thousands of such judgments a day must decide when it may act on the model’s probabilities, how much evidence it needs first, and how it stays safe when its tasks or its model change.
Four features make this question different from models in which each realized loss is observed. First, errors are hidden: acting does not reveal whether the action was right. Second, evidence must be bought, either by escalating, which gives up autonomy, or by auditing, which costs review effort. Third, the overseers who supply the labels can err. Fourth, error rates can change without notice, for example after a model update or when new kinds of requests arrive. We study the four together, with a requirement on the realized harm at every moment (related work: Section 7).
A simple design caps the total impact of the actions the agent takes, so that even if every action were wrong the budget would hold. We call this the exposure cap. It is always safe, but with a per-decision allowance
b
b
and actions of impact
h
h
its share of acted decisions tends to
q
b
=
b
/
h
q_{b}=b/h
, for example 2% when
h
=

b
h=50b
. Beating the cap reliably requires evidence that some of this exposure will not turn into harm. This paper asks what that evidence costs.
The main message.
The answer depends on whether the world can change. In a stable world, autonomy is earned once: within a class of decisions the agent cannot tell apart, a simple rule, test once, then act, escalates until the record is good enough and then acts on every later decision, at a cost of about
h
/
b

log
⁡
/
δ
(h/b)\log(1/\delta)
escalations when no decision is wrong. After a change, the same rule can break the budget without warning, because the errors can move to exactly the decisions that it no longer checks. With random secret audits of probability at most
ω
\omega
per act, a safe agent then needs a budget above
h

k
ω
δ
≈
h
/
ω

log
⁡
/
δ
h\,k_{\omega,\delta}\approx(h/\omega)\log(1/\delta)
to be sure of acting on more decisions than the budget could cover if every action were wrong. It needs this reserve even when no decision is wrong. When every mistake would cost the same, a simple guard meets this threshold exactly: as long as no decision is wrong, it acts on every decision once the budget is above the threshold. For $50 refunds,
δ
=
\delta=0.05
and $1 per request, a test that assumes no errors opens after 149 correct escalations; with a fixed loss budget and 5% audits, the store must allow more than $2,950 before the agent can be sure of acting on more refunds than that budget could cover. When the overseer errs at unknown rates, some targets cannot be certified at all. Table 1 lists the costs.
What is new.
Our central result is an exact reserve law for agents whose errors are hidden: a lower bound for every controller with capped random audits, and a guard that meets it when no decision is wrong. It implies that no pre-deployment evidence reduces the reserve unless it restricts the changes that can happen after deployment. We build on change-of-measure bounds, Wald’s sequential test, and Ville’s and Bennett’s inequalities; audited release gates already bound counts of unit-impact errors (Zhu et al., 2026b). Our contributions are:
•	• Stable world: a lower bound on the escalations for full autonomy in one class, and a proof that test-then-act is valid and attains it to first order as δ
→

\delta\to 0

(Theorems 1 and 1).

•	• Changing world: foreseeable checks cannot justify more unchecked acts than the exposure cap (Proposition 2); capped random audits need the reserve h

k
ω
δ

h\,k_{\omega,\delta}

to be sure of beating the cap, and a similar threshold holds, with a constant budget, when every decision gets harder (Theorems 2 and 3).

•	• Guards valid under any change: one meets the reserve threshold exactly; at error rate q
<
q
b

q<q_{b}

the initial reserve for acting on every decision grows like h
/
q
b

−
q

h/(q_{b}-q)

, necessarily and for a tuned exact guard (Propositions 4, 3 and 5).

•	• Imperfect overseers can raise the escalation cost, and unknown noise limits which shares of autonomy can be reached (Propositions 6 and 7).

•	• Experiments on Jev and the open-weight Kev-9B, including a real model update (Section 6).

2 Problem Setting
context
c
t
c_{t}
impact
h
t
h_{t}
act or
escalate?
act: harm
h
t

E
t
h_{t}E_{t}
occurs, unseen
escalate: overseer
reveals
E
t
E_{t}
audit coin
ξ
t
∼
Bern
⁡
ω
t
\xi_{t}\sim\mathrm{Bern}(\omega_{t})
E
t
E_{t}
revealed
only if
ξ
t
=
\xi_{t}=1
Figure 1: One decision step. When the agent acts, the harm of a wrong action occurs and stays hidden unless a secret audit coin, drawn after the action, selects it for review. When it escalates, the overseer reveals whether the model was wrong (with truthful labels).
Decisions, actions and harm.
Decisions arrive one at a time,
t
=
…
t=1,2,\dots
. Before decision
t
t
the agent sees a context
c
t
c_{t}
, which includes the decision model’s stated confidence, the action type and the action’s impact
h
t
∈
h
max
]
h_{t}\in(0,h_{\max}]
: the harm that occurs if the agent acts and the action is wrong. The agent either acts (
D
t
=
D_{t}=1
) or escalates (
D
t
=
D_{t}=0
). Let
E
t
∈
{
}
E_{t}\in\{0,1\}
equal
if acting at
t
t
would be wrong. The harm that occurs and the cumulative harm are

X
t
=
h
t

D
t

E
t
S
t
=
∑
u
≤
t
X
u
X_{t}=h_{t}D_{t}E_{t},\qquad S_{t}=\sum_{u\leq t}X_{u}.

Escalations cause no harm: the overseer handles them.
Definition 1 (Protocol).
At each
t
t
: (i) the context
c
t
c_{t}
, including
h
t
h_{t}
, is revealed; (ii) the controller chooses
D
t
D_{t}
and, if
D
t
=
D_{t}=1
, an audit probability
ω
t
∈
[
]
\omega_{t}\in[0,1]
; (iii) the environment fixes
E
t
E_{t}
; (iv) if
D
t
=
D_{t}=0
, the overseer reveals
E
t
E_{t}
and no harm occurs; if
D
t
=
D_{t}=1
, the harm
h
t

E
t
h_{t}E_{t}
occurs, an audit coin
ξ
t
\xi_{t}
with conditional success probability
ω
t
\omega_{t}
is drawn, and
E
t
E_{t}
is revealed if and only if
ξ
t
=
\xi_{t}=1
Assumption 1 (Random secret audits).
Given everything that has happened up to and including step (iii) at time
t
t
, the coin
ξ
t
\xi_{t}
equals
with probability
ω
t
\omega_{t}
. Neither the controller nor the environment learns
ξ
t
\xi_{t}
before
E
t
E_{t}
is fixed.
A controller chooses
D
t
ω
t
(D_{t},\omega_{t})
from its own randomness, everything it has observed and the context
c
t
c_{t}
. It has an audit cap (or floor)
ω
\omega
if
ω
t
≤
ω
\omega_{t}\leq\omega
(or
ω
t
≥
ω
\omega_{t}\geq\omega
) on every act. An environment chooses the contexts and the errors, possibly at random. It may use everything that happened before, including errors the agent never saw and the controller’s internal randomness, and the current
c
t
D
t
ω
t
c_{t},D_{t},\omega_{t}
, but not the audit coin
ξ
t
\xi_{t}
. Two environments recur in the proofs: the all-correct world
P
P_{0}
, in which
E
t
=
E_{t}=0
for every
t
t
, and the silent-error world
P
r
sil
P^{\mathrm{sil}}_{r}
, in which escalated decisions are always right and each acted decision is wrong with probability
r
r
, independently of the past; both use the same fixed sequence of contexts.
The requirement.
A budget is a deterministic nondecreasing sequence
B
t
>
B_{t}>0
, for example a fixed total
B
B
or an accruing budget
B
t
=
b
+
b

t
B_{t}=b_{0}+bt
with an allowance
b
b
per decision. For a risk level
δ
∈
\delta\in(0,1)
, a controller is valid for a class of environments if, for every environment in the class,

ℙ
⁡
S
t
≥
B
t

for some

t
≥
≤
δ
\mathbb{P}\big(S_{t}\geq B_{t}\ \text{for some }t\geq 1\big)\leq\delta.

(RB)
Reaching the budget counts as a violation. The guarantee holds at every moment, including moments chosen by looking at the data, such as the time of an audit.
Useful autonomy.
We measure usefulness by the share of decisions the agent acts on. The exposure cap acts at
t
t
only if the total impact of its acts, including the one at
t
t
, stays below
B
t
B_{t}
. It is valid for every environment, because even if every act were wrong the harm would stay below the budget. When every impact is
h
h
, it makes at most
min
⁡
{
t
⌈
B
t
/
h
⌉
−
}
\min\{t,\lceil B_{t}/h\rceil-1\}
acts by time
t
t
. A controller beats the exposure cap by time
n
n
if it acts on at least
⌈
B
n
/
h
⌉
\lceil B_{n}/h\rceil
of the first
n
n
decisions. Doing so safely requires evidence.
Kinds of change.
In a stable world (Section 3) the errors are independent with a fixed rate. In a changing world (Section 4) the environment may change the errors at any time, and an error may even depend on whether the agent acts. This is realistic: a model update or a new kind of fraud can concentrate errors on the confident decisions that the agent no longer escalates. A milder change raises the error rate of every decision alike, as when all tasks get harder (Proposition 3).
Scope.
We study feedback-limited workflows, such as refunds and policy exceptions: an action’s execution may be visible, but whether it was right is not, unless it is escalated or audited. The guards may ignore extra feedback; the information lower bounds assume that an unaudited act gives no other signal. Our theory does not depend on how the model produces its judgments; we focus on decision models because agents use them for many fast decisions of this kind. We bound realized harm, not its expectation, because error rates differ between deployments: a budget set from the mean error rate failed in 21–24% of simulated plans on our Jev data (experiment E1, Proposition C.1).
3 Earning Autonomy In A Stable World
This section finds how many escalations an agent needs before it can act on most decisions when the error rate does not change. It also shows that a simple rule meets this cost.
Setting.
Every impact equals
h
h
, and the errors are independent, each wrong with an unknown probability
q
q
. The errors come from the environment’s own randomness, independent of the controller’s. Apart from earlier escalation labels, nothing the agent sees before a decision is informative about its error or about
q
q
; the decisions form one class that the agent cannot tell apart before acting. There are no audits, so only escalations reveal errors. The horizon is
n
n
and the budget at the horizon is
b

n
bn
, so the affordable error rate is
q
b
=
b
/
h
<
q_{b}=b/h<1
. Write
P
q
P_{q}
and
𝔼
q
\mathbb{E}_{q}
for this world, in which escalated decisions err too. The controller may depend on
n
n
. A sequence of controllers is
δ
\delta
-valid if
sup
q
∈
[
]
P
q

S
n
≥
b

n
≤
δ
\sup_{q\in[0,1]}P_{q}(S_{n}\geq bn)\leq\delta
for every
n
n
; this asks less than (RB). It automates a fraction
f
∈
]
f\in(0,1]
at
q
q
if, for large
n
n
, it acts on at least about
f

n
fn
decisions with high probability:
P
q

N
n
≥
φ

n
→
P_{q}(N_{n}\geq\varphi n)\to 1
for every
φ
<
f
\varphi<f
, where
N
n
N_{n}
is the number of acts. Let
N
esc
N_{\mathrm{esc}}
be the number of escalations among the first
n
n
decisions.
Theorem 1 (Escalation lower bound).
In this setting, let
f
∈
]
f\in(0,1]
with
q
b
/
f
<
q_{b}/f<1
, and let
q
<
q
b
/
f
q<q_{b}/f
. For every sequence of controllers that is
δ
\delta
-valid and automates a fraction
f
f
at
q
q

lim inf
n
→
∞
𝔼
q

[
N
esc
]
≥
log
⁡
/
δ
kl
q
∥
q

b
/
f
\liminf_{n\to\infty}\mathbb{E}_{q}[N_{\mathrm{esc}}]\ \geq\ \frac{\log(1/\delta)}{\mathrm{kl}(q\,\|\,q_{b}/f)},

where
kl
x
∥
y
=
x
log
x
y
+
−
x
log
−
x
−
y
\mathrm{kl}(x\|y)=x\log\frac{x}{y}+(1-x)\log\frac{1-x}{1-y}
Why does this hold? To act on a fraction
f
f
of the decisions, the agent must rule out every error rate above
q
b
/
f
q_{b}/f
, because at such a rate acting on that many decisions exceeds the budget. Acted decisions reveal nothing, so the only evidence comes from escalations. Each escalation contributes
kl
q
∥
q
′
\mathrm{kl}(q\|q^{\prime})
nats on average for a rate
q
′
q^{\prime}
just above
q
b
/
f
q_{b}/f
. Validity requires about
log
⁡
/
δ
\log(1/\delta)
nats in total.
What this means for a deployment.
With
q
b
=
q_{b}=0.02
(an impact 50 times the allowance per decision),
δ
=
\delta=0.05
q
=
q=0
and
f
=
f=1
, the bound is 148.3 escalations, in expectation and in total, as the horizon grows. At
q
=
q=0
it equals
log
⁡
/
δ
/
log
⁡
/
−
q
b
≈
h
/
b

log
⁡
/
δ
\log(1/\delta)/\log(1/(1-q_{b}))\approx(h/b)\log(1/\delta)
for small
b
/
h
b/h
Attaining the bound.
For full automation, a simple rule attains Theorem 1 to first order as
δ
→
\delta\to 0
. Test once, then act escalates until a sequential test of the escalation labels rejects every error rate at or above
q
b
q_{b}
at level
δ
\delta
. It then acts on every later decision, with no further escalation. The test is Wald’s one-sided likelihood ratio test (Wald, 1945), mixed over error rates below
q
b
q_{b}
with weights fixed in advance (Section D.3).
Proposition 1 (Test once, then act).
In the setting of Theorem 1, let the budget be
B
t
=
b
+
b

t
B_{t}=b_{0}+bt
with
b
≥
b_{0}\geq 0
. Test-then-act satisfies (RB) for every
q
∈
[
]
q\in[0,1]
. If the mixture is fixed as
δ
→
\delta\to 0
and has an atom at
and atoms dense in
[
q
b
[0,q_{b})
, then for each fixed
q
<
q
b
q<q_{b}
its expected total number of escalations is
+
o
log
/
δ
/
kl
q
∥
q
b
(1+o(1))\log(1/\delta)/\mathrm{kl}(q\|q_{b})
, which attains Theorem 1 with
f
=
f=1
to first order (Propositions D.1 and D.2).
Why is the rule safe if it never checks again? If the error rate is at least
q
b
q_{b}
, the test passes with probability at most
δ
\delta
, and harm is zero until it passes. If
<
q
<
q
b
0<q<q_{b}
and the test passes after
m
m
escalations, a violation needs the later harm to reach
b
+
b
⁡
m
+
j
b_{0}+b(m+j)
for some
j
≥
j\geq 1
; this has probability at most
e
−
R

q
b

m
e^{-Rq_{b}m}
, where
R
>
R>0
solves
log
⁡
−
q
+
q

e
R
=
q
b

R
\log(1-q+qe^{R})=q_{b}R
. Passing at
m
m
is at most
e
R

q
b

m
e^{Rq_{b}m}
times more likely under
q
q
than under
q
b
q_{b}
. Multiplying and summing over
m
m
gives at most the chance of ever passing under
q
b
q_{b}
, which is at most
δ
\delta
(Proposition D.1).
Test-then-act is a certify once, then act rule. Section 4 shows that such a rule can fail after a change. DAL-F (Section D.2), a baseline that estimates each class’s error rate with a confidence sequence and tracks an upper bound on cumulative harm, is also valid in a stable world.
4 Keeping Autonomy When The World Can Change
In a stable world, a clean record is evidence about the next decision. When the world can change, a clean record is no longer evidence about the next decision: the errors may move to exactly the decisions that the agent now takes autonomously.
4.1 Predictable checks limit unchecked acts
In this subsection only, we drop Assumption 1: the environment may know, before it fixes
E
t
E_{t}
, whether act
t
t
will be checked. This covers fixed schedules, checks of decisions with observable features, and “certify once, then act”.
Proposition 2 (Predictable checks).
Let every impact equal
h
h
, fix
n
n
, and let
m
=
⌈
B
n
/
h
⌉
m=\lceil B_{n}/h\rceil
. Suppose the environment can see, before fixing
E
t
E_{t}
, whether act
t
t
will be checked. Let
N
n
u
N^{\mathrm{u}}_{n}
be the number of unchecked acts among the first
n
n
decisions in the all-correct world
P
P_{0}
. If
P

N
n
u
≥
m
>
δ
P_{0}(N^{\mathrm{u}}_{n}\geq m)>\delta
, the controller violates (RB) under some such environment.
The environment of the proof makes every unchecked act wrong and everything checked right. So, the agent behaves as in the all-correct world while its harm grows; test-then-act, which stops checking, fails this way on a long enough run. Earlier work proves this failure against adaptive adversaries and shows that audit draws must stay hidden (Singh, 2026; Zhu et al., 2026b). Proposition 2 adds the exact threshold when acting reveals nothing: for a constant budget and enough decisions, the exposure cap makes
m
−
m-1
unchecked acts.
4.2 The unavoidable reserve
From now on, audits are random and secret (Assumption 1). The next result is the paper’s central lower bound.
Theorem 2 (Reserve lower bound).
Let every impact equal
h
h
, let the controller have an audit cap
ω
∈
\omega\in(0,1)
, and let it satisfy (RB) under every silent-error world
P
r
sil
P^{\mathrm{sil}}_{r}
r
∈
[
]
r\in[0,1]
. Fix
n
n
and let
m
=
⌈
B
n
/
h
⌉
m=\lceil B_{n}/h\rceil
. Then

δ
≥
−
ω
m
−
−
P

N
n
<
m
\delta\ \geq\ (1-\omega)^{m-1}-P_{0}\big(N_{n}<m\big).

In particular, if in the all-correct world the controller acts on at least
⌈
B
n
/
h
⌉
\lceil B_{n}/h\rceil
of the first
n
n
decisions with probability one, then, with
k
ω
δ
=
⌈
log
⁡
/
δ
/
log
⁡
/
−
ω
⌉
k_{\omega,\delta}=\lceil\log(1/\delta)/\log(1/(1-\omega))\rceil

B
n
>
h

k
ω
δ
≥
−
ω
ω

h

log
⁡
/
δ
B_{n}\ >\ h\,k_{\omega,\delta}\ \geq\ \frac{1-\omega}{\omega}\,h\log(1/\delta).

To see why, suppose the controller is sure to beat the exposure cap even when nothing is wrong. Run it in the world where every act it takes is wrong. Each wrong act is audited with conditional probability at most
ω
\omega
, so the controller passes
m
−
m-1
acts without any audit with probability at least
−
ω
m
−
(1-\omega)^{m-1}
. On that event it sees a perfect record, behaves as in the all-correct world, and takes the
m
m
-th act, which reaches the budget; so validity needs
−
ω
m
−
≤
δ
(1-\omega)^{m-1}\leq\delta
What this means for a deployment.
At
ω
=
\omega=0.1
and
δ
=
\delta=0.05
k
ω
δ
=
k_{\omega,\delta}=29
: the budget must exceed

h
29h
. Halving the audit probability to
about doubles it (
k
ω
δ
=
k_{\omega,\delta}=59
). We call
B
n
B_{n}
the agent’s reserve: the budget that must be in place by the time it is sure to act beyond the exposure cap (for
B
n
=
b
+
b

n
B_{n}=b_{0}+bn
the condition is
b
+
b

n
>
h

k
ω
δ
b_{0}+bn>hk_{\omega,\delta}
). With a budget that accrues from zero at
b
b
per decision, no valid controller can be sure of beating the exposure cap before decision
h
/
b

k
ω
δ
≈
h
/
b

ω

log
⁡
/
δ
(h/b)k_{\omega,\delta}\approx(h/(b\omega))\log(1/\delta)
Figure 2: The reserve threshold (
δ
=
\delta=0.05
). At or below the blue curve, no valid controller with audit cap
ω
\omega
can be sure of beating the exposure cap when no decision is wrong (Theorem 2); above it, the zero-tolerance guard acts on that path (Proposition 4). Orange: the audit guard’s empty-record bound
U
∅
/
h
U_{\varnothing}/h
; its gate needs one more unit. Inset (experiment E4): violation frequency of stop-on-detection rules with budget
j
+
j+0.5
when every act is wrong, against
j
/
k
ω
δ
j/k_{\omega,\delta}
When every decision gets harder.
Theorem 2 uses worlds in which only acted decisions err, so escalations reveal nothing. If every decision gets harder, escalations reveal errors too, so we count escalations and audits alike as checks, made with probability at most
κ
\kappa
Proposition 3 (Every decision gets harder).
Let every impact be
h
h
and the budget a constant
B
B
. For a fixed
s
≥
s\geq 0
, suppose no decision is wrong through
s
s
, and every later decision is wrong with probability
r
∈
]
r\in(0,1]
, independently of the controller and the audits. If a controller satisfies (RB) in this world and, in the all-correct world, escalates or audits each decision
t
>
s
t>s
with conditional probability at most
κ
<
\kappa<1
given what it has observed, then
B
>
h
⁡
k
κ
δ
−
B>h(k_{\kappa,\delta}-1)
. For
B
>
h

k
κ
δ
B>h\,k_{\kappa,\delta}
, the zero-tolerance guard of Proposition 4 with audit probability
κ
\kappa
meets this constraint and is valid under any change (Propositions E.3 and E.2).
4.3 Guards that keep the budget
The first guard shows that Theorem 2 is exact when no decision is wrong.
Proposition 4 (Zero-tolerance guard).
Let
<
ω
<
0<\omega<1
and
h
t
≤
h
max
h_{t}\leq h_{\max}
. Consider the controller that audits every act with probability at least
ω
\omega
and acts at
t
t
if and only if (i) no audit so far has revealed an error and (ii)
h
max

k
ω
δ
<
B
t
h_{\max}k_{\omega,\delta}<B_{t}
. It satisfies (RB) for every environment. In the all-correct world it acts on every decision
t
t
with
B
t
>
h
max

k
ω
δ
B_{t}>h_{\max}k_{\omega,\delta}
The guard exceeds the budget only if its first
k
ω
δ
k_{\omega,\delta}
wrong acts all escape the audits, which has probability at most
−
ω
k
ω
δ
≤
δ
(1-\omega)^{k_{\omega,\delta}}\leq\delta
. With constant impacts it meets Theorem 2 exactly in the all-correct world. But it stops for good at the first audited error. The next guard keeps acting through errors that its budget can absorb.
Let
ψ
⁡
x
=
e
x
−
−
x
\psi(x)=e^{x}-1-x
. For a controller with audit floor
ω
>
\omega>0
(we set
ω
t
=
\omega_{t}=1
when
D
t
=
D_{t}=0
), define the inverse-probability estimate of the harm done so far and a variance factor,

S
^
t
=
∑
u
≤
t
h
u

D
u

ξ
u

E
u
ω
u
v
⁡
λ
=
−
ω

ψ

λ

h
max
ω

h
max
\hat{S}_{t}=\sum_{u\leq t}\frac{h_{u}D_{u}\xi_{u}E_{u}}{\omega_{u}},\qquad v(\lambda)=\frac{(1-\omega)\,\psi(\lambda h_{\max})}{\omega\,h_{\max}}.

S
^
t
\hat{S}_{t}
uses only audited acts, whose errors are revealed.
Theorem 3 (Audit guard).
Assume Definitions 1 and 1, impacts
h
t
≤
h
max
h_{t}\leq h_{\max}
known before acting, and an audit floor
ω
>
\omega>0
. Let
Λ
\Lambda
be a finite nonempty set of values
λ
>
\lambda>0
with
λ
>
v
⁡
λ
\lambda>v(\lambda)
, and let
w
λ
>
w_{\lambda}>0
with
∑
λ
∈
Λ
w
λ
≤
\sum_{\lambda\in\Lambda}w_{\lambda}\leq 1
, both fixed in advance. Let

U
t
=
min
λ
∈
Λ
⁡
λ

S
^
t
+
log
⁡
/
w
λ

δ
λ
−
v
⁡
λ
U_{t}=\min_{\lambda\in\Lambda}\frac{\lambda\hat{S}_{t}+\log\big(1/(w_{\lambda}\delta)\big)}{\lambda-v(\lambda)}.

Then
ℙ
⁡
S
t
≥
U
t

for some

t
≥
≤
δ
\mathbb{P}(S_{t}\geq U_{t}\text{ for some }t\geq 0)\leq\delta
for every environment. Consequently, every controller that acts at
t
t
only if
U
t
−
+
h
t
≤
B
t
U_{t-1}+h_{t}\leq B_{t}
satisfies (RB) for every environment, whatever rule it uses to choose among the decisions that this gate permits.
Weighting each audited act by one over its audit probability makes the error
S
t
−
S
^
t
S_{t}-\hat{S}_{t}
mean zero at each fixed time, and Bennett’s inequality controls it uniformly in time. So
U
t
U_{t}
bounds the realized harm at all times, for every error sequence, including errors that react to the agent’s choices, and the gate can wrap any decision rule (Algorithm 1). Bounds of this kind exist in self-bounded form for one
λ
\lambda
(Zhu et al., 2026b, Prop. 3); Theorem 3 gives the impact-weighted form and uses it as a gate before each act.
The exact guard.
On a clean record, the audit guard’s bound
U
t
U_{t}
with 12 tuning values is 3.5–3.7 times the threshold of Theorem 2 at the audit rates of experiment E4 (Figure 2). The exact guard replaces Bennett’s inequality by an exact computation for the audit coin (Section E.7). For equal impacts and one tuning value
u
>
u>0
, its bound on the harm is
W
t
=
h
⁡
log
⁡
/
δ
+
u

C
t
/
g
⁡
u
W_{t}=h(\log(1/\delta)+u\,C_{t})/g(u)
, where
C
t
C_{t}
counts the errors that audits have revealed and
g
⁡
u
=
−
log
⁡
−
ω
+
ω

e
−
u
g(u)=-\log(1-\omega+\omega e^{-u})
. It may act when
W
t
−
W_{t-1}
, rounded up to a multiple of
h
h
, is below
B
t
B_{t}
. For large
u
u
it opens on a clean record when
B
t
>
h

k
ω
δ
B_{t}>hk_{\omega,\delta}
(or
B
t
>
h
⁡
k
ω
δ
+
B_{t}>h(k_{\omega,\delta}+1)
when
log
⁡
/
δ
/
log
⁡
/
−
ω
\log(1/\delta)/\log(1/(1-\omega))
is an integer), and it can act again after an audited error when the budget permits (Corollary E.6; comparison with
U
t
U_{t}
: Proposition E.6). We feature the audit guard because the exact mixture, which combines 12 values of
u
u
, missed a rule for counting violations. We fixed this before experiment E10.
Positive error rates.
When acts err at a rate
q
q
below the affordable rate
q
b
q_{b}
, acting on every decision needs a larger reserve, which grows as
q
q
approaches
q
b
q_{b}
Proposition 5 (Positive error rates).
Fix
h
>
h>0
q
b
∈
q_{b}\in(0,1)
and
ω
δ
α
∈
\omega,\delta,\alpha\in(0,1)
with
α
+
δ
<
\alpha+\delta<1
. Let every impact be
h
h
B
t
=
b
+
b

t
B_{t}=b_{0}+bt
, and
q
=
q
b
−
Δ
≥
q=q_{b}-\Delta\geq 0
with
Δ
>
\Delta>0
. In
P
q
sil
P^{\mathrm{sil}}_{q}
: (a) every controller that satisfies (RB) and, for every
n
n
, acts on all of the first
n
n
decisions with probability at least
−
α
1-\alpha
needs
b
≥
+
o
⁡

h

q
b

−
q
b

log
⁡
/
α
+
δ
/

Δ
b_{0}\geq(1+o(1))\,h\,q_{b}(1-q_{b})\log(1/(\alpha+\delta))/(2\Delta)
as
Δ
→
\Delta\to 0
; (b) the exact guard with one tuning value
u
=
d

Δ
u=d\Delta
, for a fixed
d
∈
min
⁡
{
/

q
b
}
]
d\in(0,\min\{1,1/(2q_{b})\}]
, auditing each act with probability
ω
\omega
and acting exactly when
W
t
−
+
h
≤
B
t
W_{t-1}+h\leq B_{t}
, does so whenever
b
≥
C

h
/
Δ
b_{0}\geq Ch/\Delta
, with
C
C
depending only on
ω
δ
α
d
\omega,\delta,\alpha,d
(Propositions E.12 and E.11).
The guard of (b) stays valid under any change. So the necessary and the sufficient initial reserve for uninterrupted action both grow like
h
/
q
b
−
q
h/(q_{b}-q)
; their constants differ (Section E.8).
5 When The Overseer Errs
Real overseers miss errors and raise false alarms. This section shows what that costs in the stable world of Section 3. When the agent escalates decision
t
t
, the overseer returns a label
Y
t
Y_{t}
instead of
E
t
E_{t}
. Using a fresh noise draw, independent of the errors, the controller and the audits, it misses an error with probability
c
c
(for example, when it shares the model’s blind spot) and raises a false alarm on a correct decision with probability
η
\eta
(for example, when an answer key is wrong). The agent then sees “wrong” labels at the rate

q
~

q
=
q
⁡
−
c
+
−
q

η
=
η
+
q
⁡
−
c
−
η
\tilde{q}(q)=q(1-c)+(1-q)\eta=\eta+q(1-c-\eta).

The overseer is informative if
η
<
−
c
\eta<1-c
, so that
q
~
\tilde{q}
increases with
q
q
. Escalations still cause no harm; only their labels can err.
Proposition 6 (Known noise).
In the setting of Theorem 1, let labels come from an informative overseer with known
c
c
and
η
\eta
. Let
f
∈
]
f\in(0,1]
with
q
b
/
f
<
q_{b}/f<1
, and let
q
<
q
b
/
f
q<q_{b}/f
. For every sequence of controllers that is
δ
\delta
-valid (for these
c
η
c,\eta
and every
q
∈
[
]
q\in[0,1]
) and automates a fraction
f
f
at
q
q

lim inf
n
→
∞
𝔼
q

[
N
esc
]
≥
log
⁡
/
δ
kl
q
~
q
∥
q
~
q

b
/
f
\liminf_{n\to\infty}\mathbb{E}_{q}[N_{\mathrm{esc}}]\ \geq\ \frac{\log(1/\delta)}{\mathrm{kl}\big(\tilde{q}(q)\,\|\,\tilde{q}(q_{b}/f)\big)}.

Noise never lowers this bound, because the labels are a garbled version of the errors. The cost can be large: at
q
=
q=0
and
f
=
f=1
the bound is at least

−
q
b

η

log
⁡
/
δ
/
q
b
2(1-q_{b})\eta\log(1/\delta)/q_{b}^{2}
for every informative overseer, while the noiseless bound is at most
log
⁡
/
δ
/
q
b
\log(1/\delta)/q_{b}
. At
q
b
=
q_{b}=0.005
and
δ
=
\delta=0.05
, a false-alarm and miss rate of
each raises the bound from 598 to 1,969 escalations. For
f
=
f=1
and fixed
q
<
q
b
q<q_{b}
, test-then-act with threshold
q
~

q
b
\tilde{q}(q_{b})
and the prior of Proposition 1 attains this bound to first order as
δ
→
\delta\to 0
(Corollary D.2).
When the overseer’s error rates are not known, earning autonomy can become impossible. Suppose it is known only that
c
≤
c
¯
c\leq\bar{c}
and
η
≤
η
¯
\eta\leq\bar{\eta}
, and call a controller
δ
\delta
-valid for this class if it is
δ
\delta
-valid for every such
c
η
(c,\eta)
Proposition 7 (Unknown noise).
Let
f
∈
]
f\in(0,1]
with
q
b
/
f
<
q_{b}/f<1
and
δ
<
\delta<1
. Let the true world be
q
c
η
(q,c,\eta)
with
c
≤
c
¯
c\leq\bar{c}
and
η
≤
η
¯
\eta\leq\bar{\eta}
, and let
x
=
q
~

q
x=\tilde{q}(q)
be its rate of “wrong” labels. If
c
¯
=
\bar{c}=1
, or if
c
¯
<
\bar{c}<1
and
x
>
−
c
¯

q
b
/
f
x>(1-\bar{c})\,q_{b}/f
, then no sequence of controllers that is
δ
\delta
-valid for the class automates a fraction
f
f
at
q
c
η
(q,c,\eta)
, however many decisions it escalates.
The reason is that a second world in the class, with an error rate above
q
b
/
f
q_{b}/f
and an overseer that never raises false alarms, produces labels with the same law, so a controller that automates
f
f
in the true world also does so in the second world, where it breaks the budget. So with a never-missing overseer, a model cannot be certified to an error rate below the overseer’s false-alarm rate if that rate may be zero. For
c
¯
<
\bar{c}<1
the threshold is exact: with a known horizon, a rule that explores and then commits reaches
f
f
whenever
x
≤
−
c
¯

q
b
/
f
x\leq(1-\bar{c})q_{b}/f
, including equality (Proposition F.1). For
f
=
f=1
and fixed
x
<
−
c
¯

q
b
x<(1-\bar{c})q_{b}
, test-then-act attains the limiting cost
log
/
δ
/
kl
x
∥
−
c
¯
q
b
\log(1/\delta)/\mathrm{kl}(x\|(1-\bar{c})q_{b})
to first order as
δ
→
\delta\to 0
(Corollary D.3); at equality the expected number of escalations must grow with the horizon.
Noisy audits.
Theorem 2 still holds under the independent label noise above. If each wrong act is reported with conditional probability at least
ω
t

−
c
¯
\omega_{t}(1-\bar{c})
for a known
c
¯
<
\bar{c}<1
, the audit and zero-tolerance guards stay valid when every report counts as an error and the floor
ω
⁡
−
c
¯
\omega(1-\bar{c})
replaces
ω
\omega
(Proposition F.3).
6 Experiments
The experiments measure what the guarantees cost on real model outputs, whose errors share causes and whose labels contain mistakes, and whether the predictions of Sections 3, 4 and 5 survive these departures from the theory’s assumptions. Table 2 lists selected predictions, each fixed before its run, with their outcomes; earlier Jev runs informed the design of E8. Violation frequencies are pooled within a setting over replay orders of these deployments, not over new deployments. Experiments E1 to E13 are described in Appendices G and H.
Data and protocol.
We replay 335,042 decisions of Jev 1.13 (September 2026) on 31 public benchmarks (Deußer et al., 2026). The error of each decision is its disagreement with the benchmark’s answer key, and a deployment is one task (or one output head of a task). We repeated the real-data parts of E1 to E3 and E8 with the open-weight Kev-9B (Palmer, 2026), under a protocol fixed before its outputs were seen. Unless stated otherwise, every impact is
h
=
h=1
b
=
b=0.02
q
b
=
q_{b}=0.02
, so the exposure cap acts on about 2% of decisions),
δ
=
\delta=0.05
and
ω
=
\omega=0.05
Figure 3: The reserve sweep (E10) on the 12 easy-to-hard pairs of real Jev decisions. Left and centre: share of decisions acted on against the initial reserve
b
b_{0}
, with the change and on the matched controls. Right: violation frequency with the change; dotted:
δ
=
\delta=0.05
. Every guard stays within
δ
\delta
, and none acts less as the reserve grows; the threshold rule acts on many decisions but breaks the budget at small reserves.
Table 2: Selected predictions and outcomes. Held: the stated prediction was met in the tested settings. Full criteria and other outcomes are in Appendix G.
Exp.
Prediction
Outcome
E2, E11
test-then-act near the bound; below DAL-F
held
E3
scheduled checks miss the adversary; random ones do not
held
E8
at
b
=
b_{0}=2
, rules without random checks violate more after the switch
held; Kev: all but one
E10
automation does not fall as the reserve grows; validity checks pass
held
E13
audits that grow with impact raise the exact guard’s automation
held
E4, E5, E7
the threshold
k
ω
δ
k_{\omega,\delta}
appears; the reserve grows near
q
b
q_{b}
held
E9
DAL-F tracks the noise bound; the second world of Proposition 7 breaks the budget
held; side tests: one inconclusive, one not held
E12
a rerun of one E9 cell is within 2 s.e. of its exact mean
not held
6.1 Earning autonomy
In controlled classes with independent errors (E2, E11), test-then-act with a point mass at the true rate needs 0.99–1.04 times the bound of Theorem 1; the mixture, which does not know
q
q
, needs 1.08–1.31 times, and DAL-F needs 1.84–2.71 times. No run of test-then-act violated the budget. On 18 settings of 11 real classes (confidence bins), where a check finds no sign that the exact confidence predicts the error, the mixture needs 1.13–1.26 times the bound; these rows lie outside the i.i.d. theorem.
6.2 After a change
Controlled streams (E3).
The world is all-correct until a switch; then an adversary makes every act wrong except those it expects to be checked. In this construction, a guard that checks every twentieth act violated in 100% of replays and its checks never saw an error, as in the proof of Proposition 2. With random secret checks at the same rate, no controller violated in more than 0.1% of replays.
Real decisions (E8).
An easy-to-hard stream of 6,000 decisions takes its first half from a deployment where the model’s confident decisions are rarely wrong and its second half from one where they are often wrong (12 pairs). Its matched control is identical up to the change and has no change afterwards. The tasks were chosen by their recorded error rates, so on Jev this is an exploratory stress test. The 7 rules without random checks include thresholds (Wu and Lim, 2026), Learn-then-Test (Messoudi and Mansar, 2026) and a conformal gate (Kourtis and Xilouris, 2026) (Section G.5); we measure them against our budget, not against their own guarantees. At
b
=
b_{0}=2
, each of them violated more often after the switch than on its control (Figure G.1): the conformal gate in 100% of replays against 0%, and Learn-then-Test in 89% against none. No valid controller violated in more than 2.4% of replays in any setting; at this reserve the audit guard acts only where the exposure cap would, so its safety costs autonomy. On Kev-9B, every rule that we could test except threshold
also violated more often after the switch. In a real switch from Kev v2 back to v1, the certify-once rule’s acts erred at 2.4% (from 0.42%), above its 2% target, though without a violation (Section G.6).
6.3 The reserve in practice
Reserve sweep (E10).
On the same streams we vary the initial reserve
b
b_{0}
and run the guards side by side, together with a single-
λ
\lambda
gate adapted from Blindfold (Zhu et al., 2026b) (Section G.9). On both stream types, mean automation rose with the reserve for every valid controller except the zero-tolerance guard, which is flat from
b
=
b_{0}=60
, and all stayed within
δ
\delta
(Figure 3; largest pooled violation frequency 2.67%). The exact guards open far below the audit guard: at
b
=
b_{0}=160
on the changing streams the exact mixture acts on 50% of decisions, against 8%. The Blindfold adaptation and the exact mixture tie at
b
=
b_{0}=2
; the mixture acts more at 60 and 100, the adaptation more from 160 up, and we specified no ranking. A threshold of
acts on 78% of decisions but violates in 75% of the changing replays at
b
=
b_{0}=60
Unequal impacts (E13).
With impact 10 on a random 10% of decisions, audits that grow with the impact (Remark E.17) raise the exact guard’s automation from 61% to 66% at
b
=
b_{0}=1200
, at similar audit effort (Section G.9).
6.4 Imperfect oversight
In E9(a), rerun in E11, the overseer’s error rates are known (
q
=
q=0
, equal rates of misses and false alarms). Test-then-act needs 1.15–1.62 times the bound of Proposition 6, and DAL-F 2.2–3.0 times. E9(b) runs the two worlds behind Proposition 7. In the true world the model never errs, but the overseer raises false alarms at rate
η
\eta
. In the second world the model errs at rate
η
\eta
and the overseer is perfect. The escalation labels look the same, so a controller cannot tell the worlds apart. DAL-F, told that the false-alarm rate is
η
\eta
, never violated in the true world and violated in 200/200 runs of the second at each
η
≥

q
b
\eta\geq 1.5\,q_{b}
(Figure G.2). One side test was inconclusive (E9.b3) and one did not hold at the pre-set horizon (E9.c5). E12 missed its criterion: a fresh rerun of the E9(a) cell with the lowest earlier ratio gave 2,265.7 against the exact 2,307.75 (
z
=
−
z=-2.10
); pooled with exploratory reruns, 2,306.7 (Section G.9).
7 Related Work
Gates and the cost of labels.
Many selective prediction rules (Chow, 1970; Geifman and El-Yaniv, 2017), Learn-then-Test (Angelopoulos et al., 2025) and gates for decision models (Messoudi and Mansar, 2026; Kourtis and Xilouris, 2026; Wu and Lim, 2026) use a fixed or once-calibrated rule. Feedback only through abstention appears in KWIK learning (Li et al., 2008) and online selective classification (Gangrade et al., 2021), with apple tasting as the mirror case (Grant and Leslie, 2021; Raman et al., 2024). Deferral costs (Saketos et al., 2026) and change-of-measure label-cost bounds (Kaufmann et al., 2016; Khosravi and Huo, 2026; Mondal et al., 2026) are the closest relatives of Theorem 1. Test-then-act builds on Wald’s test (Wald, 1945); agent reliability certificates (Bhardwaj et al., 2026) also stop checking once they pass, and conservative bandits (Wu et al., 2016) build a budget before taking risk. Proposition 1 adds that the budget earned while escalating protects an unobserved run of acts of any length.
Random checks, change and overseers.
Inverse-probability confidence sequences (Howard et al., 2021; Ham et al., 2023), random checks of accepted outputs (Kiyani et al., 2026; Gibbs et al., 2026), Gangrade et al. (2021, Lemma 11) and Blindfold (Zhu et al., 2026b) underlie Theorem 3. Certify-then-act rules fail against adaptive adversaries (Singh, 2026); Drift2Act (Lamaakal et al., 2026) audits at random under drift; JASCO audits a stronger judge’s acceptances around Jev and bounds a ratio of expected errors asymptotically under i.i.d. sampling (Liu et al., 2026). We give the reserve that a per-act audit cap requires and a zero-tolerance guard that attains it when no decision is wrong. Limits of noisy labels and repeated verification are known for evaluation (Dorner et al., 2025; Chen et al., 2026; Han, 2026; Iyengar, 2026).
8 Limitations And Conclusion
The escalation bounds assume equal impacts and no audits and hold within one class; Theorem 2 assumes equal impacts, and Proposition 3 a constant budget. The guards assume known impacts, and we treat escalation as harmless. Our evidence is from replays and controlled streams, not a live agent.
In sum, a stable class needs finitely many escalations in expectation for full autonomy. Under change, with capped audits, beating the exposure cap with certainty needs a reserve of about
h
/
ω

log
⁡
/
δ
(h/\omega)\log(1/\delta)
Impact Statement
This paper studies when an AI agent may act without human review while keeping the harm of its mistakes within a budget. Its results can help builders of agents decide how many decisions to escalate, how often to audit and how much reserve to hold, and they show that common practices, such as certifying a threshold once and then trusting it, can fail without warning after a change. The guarantees hold only under the stated assumptions; in particular, they assume known impacts and audits that miss errors no more often than stated. A deployment that violates these assumptions may be less safe than the numbers suggest. The decision-model responses used in our replays are for research use only and are not redistributed.
AI Disclosure Statement
The authors used generative AI tools during the research and preparation of this paper. The authors formulated the research problem and model, developed the original research ideas, and derived the initial mathematical results. Claude and ChatGPT were used to assist in refining and improving the mathematical results and arguments, conducting literature searches, developing experimental code, and drafting, editing, and proofreading the manuscript. The authors independently verified all mathematical results, proofs, citations, references, experimental code, and findings. The authors also reviewed and substantially rewrote the AI-generated material. The authors take full responsibility for the originality, accuracy, correctness, and integrity of the entire paper.