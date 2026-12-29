# 原文存档｜The Cost of Autonomy for AI Agents with Hidden Errors

> 来源：arXiv 2612.45280　｜　日期：2026-12-28
> 原文链接：https://arxiv.org/abs/2612.45280
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

AI agents are starting to make many decisions on their own, such as approving payments or changing bookings, and they often get no sign when a decision is wrong.
We ask how such an agent can act on its own and still guarantee, with high probability, that the total harm of its mistakes stays below a budget at all times.
If the agent faces one kind of decision with a steady error rate, and its reviewers are always right, a single test at the start can be enough.
If its errors can change unpredictably, we prove that even a perfect track record is not enough.
Whatever rule it follows, the agent also needs ongoing random audits and a large enough budget, even if it never makes a mistake.
We prove a lower bound on this budget and give a simple rule that achieves it.
In experiments on real decisions from two AI models, Jev and Kev-9B, a fixed 0.9 confidence threshold never broke a small budget while the tasks stayed easy.
When we switched to harder tasks, it broke that budget in over 90% of runs.
Our rules kept this below 5% by sending more decisions to a reviewer.

#### Keywords:

### 1 Introduction

Consider an agent that handles refund requests for an online store. For each request it asks a decision model
whether the refund complies with the store’s policy. It then either follows the model’s recommendation or escalates the
request to a human reviewer. When it issues a refund, it sees that the refund went through. It does not see whether
the refund was right: a refund that breaks the policy looks like any other unless someone audits it later. The agent is
useful only if it handles most requests alone. It is safe only if the money lost to wrong refunds stays within a
budget that the store accepts.

Table 1: The cost of autonomy at a glance. Valid: St<BtS\_{t}<B\_{t} at all times with probability at least 1−δ1-
(at the horizon for the stable lower bounds). qb=b/hq\_{b}=b/h; ka,δ=⌈log⁡(1/δ)/log⁡(1/(1−a))⌉≈(1/a)​log⁡(1/δ)k\_{a,}=(1/)/(1/(1-a))(1/a)(1/).
†: one class of decisions that the agent cannot tell apart, equal impacts, no audits; escalations are limits of
expected totals for acting on all decisions; “first order”: as δ→0 0 at fixed rates.

| Setting |
| Cost |
| Necessary for every valid controller |
| Attained (proved) |
| Stable world, truthful labels, q<qbq<q\_{b} † (Theorems 1 and 1) |
| escalations |
| at least log(1/δ)/kl(q∥qb)(1/)/kl(q\|q\_{b}); at q=0q=0 this is log⁡(1/δ)/log⁡(1/(1−qb))≤(h/b)​log⁡(1/δ)(1/)/(1/(1-q\_{b}))≤(h/b)(1/) |
| to first order, by test-then-act |
| Checks the environment can foresee, constant BB (Proposition 2) |
| unchecked acts |
| fewer than ⌈B/h⌉ B/h
with probability at least 1−δ1- when no decision is wrong |
| ⌈B/h⌉−1 B/h-1 by the exposure cap, given enough
decisions |
| Errors may fall on acts, constant BB, audit probability at most ω per act (Theorem 2) |
| reserve BB |
| B>h​kω,δB>hk\_{,}, to be sure of beating the exposure cap when no decision is wrong |
| exactly, by the
zero-tolerance guard (Proposition 4), given enough decisions |
| Every decision gets harder, constant BB, chance of a check at most κ (Proposition 3) |
| reserve BB |
| B>h⁡(kκ,δ−1)B>h(k\_{,}-1) |
| within hh, by the zero-tolerance guard |
| Acting on every decision with probability at least 1−α1- in PqsilP\^{sil}\_{q}, q=qb−Δq=q\_{b}- (Proposition 5) |
| initial reserve b0b\_{0} |
| of order h/Δh/ as Δ→0 0 |
| of order h/Δh/, by the exact guard of
Proposition 5(b) |
| Known informative overseer noise, q<qbq<q\_{b} † (Proposition 6) |
| escalations |
| at least log(1/δ)/kl(q~(q)∥q~(qb))(1/)/kl({q}(q)\|{q}(q\_{b})) |
| to first order, by test-then-act |
| Unknown noise, misses at most c¯<1{c}<1, target share ff † (Proposition 7) |
| share ff acted on |
| needs label rate q~​(q)≤(1−c¯)​qb/f{q}(q)≤(1-{c})q\_{b}/f |
| every such ff, including equality, with a known horizon
(Proposition F.1) |
Since September 2026, decision models have been a product category. Jev (TypeSafe AI, 2026), OpenAI’s
Decisions API (OpenAI, 2026) and Microsoft-Decision-1 (Microsoft, 2026) score the answer
options of a typed question quickly, and benchmarks rank them (Artificial Analysis, 2026). Agent
builders have placed them in front of tool calls with fixed thresholds and no guarantee on realized harm
(Shoham et al., 2026; Beno, 2026). In our small-reserve replays, a 0.90.9 threshold broke the budget after every switch to harder tasks; matched replays without a switch stayed within budget. An agent that makes thousands of such
judgments a day must decide when it may act on the model’s probabilities, how much evidence it needs first, and how it
stays safe when its tasks or its model change.

Four features make this question different from models in which each realized loss is observed. First, errors are
hidden: acting does not reveal whether the action was right. Second, evidence must be bought, either by escalating,
which gives up autonomy, or by auditing, which costs review effort. Third, the overseers who supply the labels can err.
Fourth, error rates can change without notice, for example after a model update or when new kinds of requests arrive.
We study the four together, with a requirement on the realized harm at every moment (related work:
Section 7).

A simple design caps the total impact of the actions the agent takes, so that even if every action were wrong the
budget would hold. We call this the exposure cap. It is always safe, but with a per-decision allowance bb and
actions of impact hh its share of acted decisions tends to qb=b/hq\_{b}=b/h, for example 2% when h=50​bh=50b. Beating the cap
reliably requires evidence that some of this exposure will not turn into harm. This paper asks what that evidence costs.

#### The main message.

The answer depends on whether the world can change. In a stable world, autonomy is
earned once: within a class of decisions the agent cannot tell apart, a simple rule, test once, then act,
escalates until the record is good enough and then acts on every later decision, at a cost of about (h/b)​log⁡(1/δ)(h/b)(1/)
escalations when no decision is wrong. After a change, the same rule can break the budget without warning, because the
errors can move to exactly the decisions that it no longer checks. With random secret audits of probability at most
ω per act, a safe agent then needs a budget above h​kω,δ≈(h/ω)​log⁡(1/δ)hk\_{,}(h/)(1/) to be sure of
acting on more decisions than the budget could cover if every action were wrong. It needs this reserve even when
no decision is wrong. When every mistake would cost the same, a simple guard meets this threshold exactly: as long as no
decision is wrong, it acts on every decision once the budget is above the threshold. For $50 refunds, δ=0.05=0.05 and $1 per request, a test that assumes no errors opens after 149 correct
escalations; with a fixed loss budget and 5% audits, the store must allow more than $2,950 before the agent can be
sure of acting on more refunds than that budget could cover. When the overseer errs at unknown rates, some targets
cannot be certified at all. Table 1 lists the costs.

#### What is new.

Our central result is an exact reserve law for agents whose errors are hidden: a lower bound
for every controller with capped random audits, and a guard that meets it when no decision is wrong. It implies that no
pre-deployment evidence reduces the reserve unless it restricts the changes that can happen after deployment. We build
on change-of-measure bounds, Wald’s sequential test, and Ville’s and Bennett’s inequalities; audited release gates
already bound counts of unit-impact errors (Zhu et al., 2026b). Our contributions are:

• 
Stable world: a lower bound on the escalations for full autonomy in one class, and a proof that
test-then-act is valid and attains it to first order as δ→0 0 (Theorems 1 and 1).

• 
Changing world: foreseeable checks cannot justify more unchecked acts than the exposure cap
(Proposition 2); capped random audits need the reserve h​kω,δhk\_{,} to be sure of beating the cap, and a similar threshold
holds, with a constant budget, when every decision gets harder (Theorems 2 and 3).

• 
Guards valid under any change: one meets the reserve threshold exactly; at error rate q<qbq<q\_{b} the initial
reserve for acting on every decision grows like h/(qb−q)h/(q\_{b}-q), necessarily and for a tuned exact guard
(Propositions 4, 3 and 5).

• 
Imperfect overseers can raise the escalation cost, and unknown noise limits which shares of autonomy can
be reached (Propositions 6 and 7).

• 
Experiments on Jev and the open-weight Kev-9B, including a real model update (Section 6).

### 2 Problem Setting

Figure 1: One decision step. When the agent acts, the harm of a wrong action occurs and stays hidden unless a secret
audit coin, drawn after the action, selects it for review. When it escalates, the overseer reveals whether the model was wrong (with truthful labels).

#### Decisions, actions and harm.

Decisions arrive one at a time, t=1,2,…t=1,2,. Before decision tt the agent
sees a context ctc\_{t}, which includes the decision model’s stated confidence, the action type and the action’s
impact ht∈(0,hmax]h\_{t}(0,h_]: the harm that occurs if the agent acts and the action is wrong. The agent either acts
(Dt=1D\_{t}=1) or escalates (Dt=0D\_{t}=0). Let Et∈{0,1}E\_{t}\{0,1\} equal 11 if acting at tt would be wrong. The harm that occurs
and the cumulative harm are

| Xt=ht​Dt​Et,St=∑u≤tXu.X\_{t}=h\_{t}D\_{t}E\_{t}, S\_{t}=\_{u≤ t}X\_{u}. |
Escalations cause no harm: the overseer handles them.

#### Definition 1 (Protocol).

At each tt: (i) the context ctc\_{t}, including hth\_{t}, is revealed; (ii) the controller chooses DtD\_{t} and, if Dt=1D\_{t}=1, an
audit probability ωt∈[0,1]\_{t}[0,1]; (iii) the environment fixes EtE\_{t}; (iv) if Dt=0D\_{t}=0, the overseer reveals EtE\_{t} and
no harm occurs; if Dt=1D\_{t}=1, the harm ht​Eth\_{t}E\_{t} occurs, an audit coin ξt\_{t} with conditional success probability ωt\_{t} is drawn, and EtE\_{t} is revealed if and only if ξt=1\_{t}=1.

#### Assumption 1 (Random secret audits).

Given everything that has happened up to and including step (iii) at time tt, the coin ξt\_{t} equals 11 with
probability ωt\_{t}. Neither the controller nor the environment learns ξt\_{t} before EtE\_{t} is fixed.

A controller chooses (Dt,ωt)(D\_{t},\_{t}) from its own randomness, everything it has observed and the context ctc\_{t}.
It has an audit cap (or floor) ω if ωt≤ω\_{t}≤ (or ωt≥ω\_{t}≥) on every act. An environment chooses the contexts and the errors, possibly at random. It may use everything that
happened before, including errors the agent never saw and the controller’s internal randomness, and the current
ct,Dt,ωtc\_{t},D\_{t},\_{t}, but not the audit coin ξt\_{t}. Two environments recur in the proofs: the all-correct world
P0P\_{0}, in which Et=0E\_{t}=0 for every tt, and the silent-error world PrsilP\^{sil}\_{r}, in which escalated decisions are
always right and each acted decision is wrong with probability rr, independently of the past; both use the same fixed sequence of contexts.

#### The requirement.

A budget is a deterministic nondecreasing sequence Bt>0B\_{t}>0, for example a fixed
total BB or an accruing budget Bt=b0+b​tB\_{t}=b\_{0}+bt with an allowance bb per decision. For a risk level δ∈(0,1)(0,1), a
controller is valid for a class of environments if, for every environment in the class,

| ℙ⁡(St≥Bt​for some ​t≥1)≤δ.{P}(S\_{t}≥ B\_{t}\ for some t≥ 1)≤. |
| (RB) |
Reaching the budget counts as a violation. The guarantee holds at every moment, including moments chosen by looking at
the data, such as the time of an audit.

#### Useful autonomy.

We measure usefulness by the share of decisions the agent acts on. The exposure cap
acts at tt only if the total impact of its acts, including the one at tt, stays below BtB\_{t}. It is valid for every
environment, because even if every act were wrong the harm would stay below the budget. When every impact is hh, it makes at most min⁡{t,⌈Bt/h⌉−1}\{t, B\_{t}/h-1\} acts by time tt. A controller beats the exposure cap by time nn if it acts on at
least ⌈Bn/h⌉ B\_{n}/h of the first nn decisions. Doing so safely requires evidence.

#### Kinds of change.

In a stable world (Section 3) the errors are independent with a fixed rate.
In a changing world (Section 4) the environment may change the errors at any time, and an error may
even depend on whether the agent acts. This is realistic: a model update or a new kind of fraud can concentrate errors on the confident decisions that the agent no longer escalates. A milder change raises the error rate of every decision alike, as when all tasks get harder
(Proposition 3).

#### Scope.

We study feedback-limited workflows, such as refunds and policy exceptions: an action’s execution
may be visible, but whether it was right is not, unless it is escalated or audited. The guards may ignore extra feedback; the information lower bounds assume that an unaudited act gives no other signal. Our theory does not depend on how the model
produces its judgments; we focus on decision models because agents use them for many fast decisions of this kind. We bound realized harm, not its expectation, because error rates differ between deployments: a budget set from the
mean error rate failed in 21–24% of simulated plans on our Jev data (experiment E1, Proposition C.1).

### 3 Earning Autonomy In A Stable World

This section finds how many escalations an agent needs before it can act on most decisions when the error rate does
not change. It also shows that a simple rule meets this cost.

#### Setting.

Every impact equals hh, and the errors are independent, each wrong with an unknown probability
qq. The errors come from the environment’s own randomness, independent of the controller’s. Apart from earlier escalation labels, nothing the agent sees before a decision is informative about its error or about qq; the decisions form one class that the agent
cannot tell apart before acting. There are no audits, so only escalations reveal errors. The horizon is nn and the
budget at the horizon is b​nbn, so the affordable error rate is qb=b/h<1q\_{b}=b/h<1. Write PqP\_{q} and 𝔼q{E}\_{q} for this world, in
which escalated decisions err too. The controller may depend on nn. A sequence of controllers is δ-valid if
supq∈[0,1]Pq​(Sn≥b​n)≤δ\_{q[0,1]}P\_{q}(S\_{n}≥ bn)≤ for every nn; this asks less than (RB). It automates a
fraction f∈(0,1]f(0,1] at qq if, for large nn, it acts on at least about f​nfn decisions with high probability:
Pq​(Nn≥φ​n)→1P\_{q}(N\_{n}≥ n) 1 for every φ<f<f, where NnN\_{n} is the number of acts. Let NescN\_{esc} be the number of escalations among the first nn decisions.

#### Theorem 1 (Escalation lower bound).

In this setting, let f∈(0,1]f(0,1] with qb/f<1q\_{b}/f<1, and let q<qb/fq<q\_{b}/f. For every sequence of controllers that is
δ-valid and automates a fraction ff at qq,

| lim infn→∞𝔼q​[Nesc]≥log⁡(1/δ)kl(q∥qb/f),\_{nfty}{E}\_{q}[N\_{esc}]\ ≥\ {(1/)}{kl(q\|q\_{b}/f)}, |
where kl(x∥y)=xlogxy+(1−x)log1−x1−ykl(x\|y)=x{x}{y}+(1-x){1-x}{1-y}.

Why does this hold? To act on a fraction ff of the decisions, the agent must rule out every error rate above qb/fq\_{b}/f,
because at such a rate acting on that many decisions exceeds the budget. Acted decisions reveal nothing, so the only
evidence comes from escalations. Each escalation contributes kl(q∥q′)kl(q\|q^) nats on average for a rate q′q^ just above qb/fq\_{b}/f. Validity requires about log⁡(1/δ)(1/) nats in total.

#### What this means for a deployment.

With qb=0.02q\_{b}=0.02 (an impact 50 times the allowance per decision), δ=0.05=0.05, q=0q=0 and f=1f=1, the bound
is 148.3 escalations, in expectation and in total, as the horizon grows. At q=0q=0 it equals
log⁡(1/δ)/log⁡(1/(1−qb))≈(h/b)​log⁡(1/δ)(1/)/(1/(1-q\_{b}))(h/b)(1/) for small b/hb/h.

#### Attaining the bound.

For full automation, a simple rule attains Theorem 1 to first order as δ→0 0. Test once, then act
escalates until a sequential test of the escalation labels rejects every error rate at or above qbq\_{b} at level
δ. It then acts on every later decision, with no further escalation. The test is Wald’s one-sided likelihood
ratio test (Wald, 1945), mixed over error rates below qbq\_{b} with weights fixed in advance (Section D.3).

#### Proposition 1 (Test once, then act).

In the setting of Theorem 1, let the budget be Bt=b0+b​tB\_{t}=b\_{0}+bt with b0≥0b\_{0}≥ 0. Test-then-act satisfies
(RB) for every q∈[0,1]q[0,1]. If the mixture is fixed as δ→0 0 and has an atom at 00 and atoms dense in [0,qb)[0,q\_{b}), then for each fixed q<qbq<q\_{b} its expected total number of escalations is (1+o(1))log(1/δ)/kl(q∥qb)(1+o(1))(1/)/kl(q\|q\_{b}), which attains Theorem 1 with f=1f=1 to first order (Propositions D.1 and D.2).

Why is the rule safe if it never checks again? If the error rate is at least qbq\_{b}, the test passes with probability at
most δ, and harm is zero until it passes. If 0<q<qb0<q<q\_{b} and the test passes after mm escalations, a violation needs
the later harm to reach b0+b⁡(m+j)b\_{0}+b(m+j) for some j≥1j≥ 1; this has probability at most e−R​qb​me\^{-Rq\_{b}m}, where R>0R>0 solves
log⁡(1−q+q​eR)=qb​R(1-q+qe\^{R})=q\_{b}R. Passing at mm is at most eR​qb​me\^{Rq\_{b}m} times more likely under qq than under qbq\_{b}. Multiplying
and summing over mm gives at most the chance of ever passing under qbq\_{b}, which is at most δ
(Proposition D.1).

Test-then-act is a certify once, then act rule. Section 4 shows that
such a rule can fail after a change. DAL-F (Section D.2), a baseline that estimates each class’s error rate with a confidence sequence and tracks an upper bound on cumulative harm, is also valid in a stable world.

### 4 Keeping Autonomy When The World Can Change

In a stable world, a clean record is evidence about the next decision. When the world can change, a clean record is no longer evidence about the next decision: the
errors may move to exactly the decisions that the agent now takes autonomously.

#### 4.1 Predictable checks limit unchecked acts

In this subsection only, we drop Assumption 1: the environment may know, before it fixes EtE\_{t}, whether act tt will
be checked. This covers fixed schedules, checks of decisions with observable features, and “certify once,
then act”.

#### Proposition 2 (Predictable checks).

Let every impact equal hh, fix nn, and let m=⌈Bn/h⌉m= B\_{n}/h. Suppose the environment can see, before fixing
EtE\_{t}, whether act tt will be checked. Let NnuN\^{u}\_{n} be the number of unchecked acts among the first nn
decisions in the all-correct world P0P\_{0}. If P0​(Nnu≥m)>δP\_{0}(N\^{u}\_{n}≥ m)>, the controller violates
(RB) under some such environment.

The environment of the proof makes every unchecked act wrong and everything checked right. So, the agent behaves as in
the all-correct world while its harm grows; test-then-act, which stops checking, fails this way on a long enough run.
Earlier work proves this failure against adaptive adversaries and shows that audit draws must stay hidden
(Singh, 2026; Zhu et al., 2026b). Proposition 2 adds the exact threshold when acting reveals nothing: for a constant budget and
enough decisions, the exposure cap makes m−1m-1 unchecked acts.

#### 4.2 The unavoidable reserve

From now on, audits are random and secret (Assumption 1). The next result is the paper’s central lower bound.

#### Theorem 2 (Reserve lower bound).

Let every impact equal hh, let the controller have an audit cap ω∈(0,1)(0,1), and let it satisfy (RB)
under every silent-error world PrsilP\^{sil}\_{r}, r∈[0,1]r[0,1]. Fix nn and let m=⌈Bn/h⌉m= B\_{n}/h. Then

| δ≥(1−ω)m−1−P0​(Nn<m).\ ≥\ (1-)\^{m-1}-P\_{0}(N\_{n}<m). |
In particular, if in the all-correct world the controller acts on at least ⌈Bn/h⌉ B\_{n}/h of the first nn
decisions with probability one, then, with kω,δ=⌈log⁡(1/δ)/log⁡(1/(1−ω))⌉k\_{,}=(1/)/(1/(1-)),

| Bn>h​kω,δ≥1−ωω​h​log⁡(1/δ).B\_{n}\ >\ hk\_{,}\ ≥\ {1-}h(1/). |
To see why, suppose the controller is sure to beat the exposure cap even when nothing is wrong. Run it in the
world where every act it takes is wrong. Each wrong act is audited with conditional probability at most ω, so the
controller passes m−1m-1 acts without any audit with probability at least (1−ω)m−1(1-)\^{m-1}. On that event it sees a
perfect record, behaves as in the all-correct world, and takes the mm-th act, which reaches the budget; so validity needs
(1−ω)m−1≤δ(1-)\^{m-1}≤.

#### What this means for a deployment.

At ω=0.1=0.1 and δ=0.05=0.05, kω,δ=29k\_{,}=29: the budget must exceed 29​h29h. Halving the audit
probability to 0.050.05 about doubles it (kω,δ=59k\_{,}=59). We call BnB\_{n} the agent’s reserve: the budget that must
be in place by the time it is sure to act beyond the exposure cap (for Bn=b0+b​nB\_{n}=b\_{0}+bn the condition is b0+b​n>h​kω,δb\_{0}+bn>hk\_{,}). With a budget that accrues from zero at bb per
decision, no valid controller can be sure of beating the exposure cap before decision (h/b)​kω,δ≈(h/(b​ω))​log⁡(1/δ)(h/b)k\_{,}(h/(b))(1/).

Figure 2: The reserve threshold (δ=0.05=0.05). At or below the blue curve, no valid controller with audit cap ω
can be sure of beating the exposure cap when no decision is wrong (Theorem 2); above it, the zero-tolerance guard
acts on that path (Proposition 4). Orange: the audit guard’s empty-record bound U∅/hU_/h; its gate needs one more
unit. Inset (experiment E4): violation frequency of stop-on-detection rules with budget j+0.5j+0.5 when every act is wrong, against
j/kω,δj/k\_{,}.

#### When every decision gets harder.

Theorem 2 uses worlds in which only acted decisions err, so
escalations reveal nothing. If every decision gets harder, escalations reveal errors too, so we count escalations and
audits alike as checks, made with probability at most κ.

#### Proposition 3 (Every decision gets harder).

Let every impact be hh and the budget a constant BB. For a fixed s≥0s≥ 0, suppose no decision is wrong through ss, and every later decision is wrong with probability
r∈(0,1]r(0,1], independently of the controller and the audits. If a controller satisfies (RB) in this world and,
in the all-correct world, escalates or audits each decision t>st>s with conditional probability at most κ<1<1 given
what it has observed, then B>h⁡(kκ,δ−1)B>h(k\_{,}-1). For B>h​kκ,δB>hk\_{,}, the zero-tolerance guard of
Proposition 4 with audit probability κ meets this constraint and is valid under any change
(Propositions E.3 and E.2).

#### 4.3 Guards that keep the budget

The first guard shows that Theorem 2 is exact when no decision is wrong.

#### Proposition 4 (Zero-tolerance guard).

Let 0<ω<10<<1 and ht≤hmaxh\_{t}≤ h_. Consider the controller that audits every act with probability at least ω and
acts at tt if and only if (i) no audit so far has revealed an error and (ii) hmax​kω,δ<Bth_k\_{,}<B\_{t}. It satisfies (RB)
for every environment. In the all-correct world it acts on every decision tt with Bt>hmax​kω,δB\_{t}>h_k\_{,}.

The guard exceeds the budget only if its first kω,δk\_{,} wrong acts all escape the audits, which has probability at most
(1−ω)kω,δ≤δ(1-)\^{k\_{,} }≤. With constant impacts it meets Theorem 2 exactly in the all-correct world. But it
stops for good at the first audited error. The next guard keeps acting through errors that its budget can absorb.

Let ψ⁡(x)=ex−1−x(x)=e\^{x}-1-x. For a controller with audit floor ω>0>0 (we set ωt=1\_{t}=1 when Dt=0D\_{t}=0), define the
inverse-probability estimate of the harm done so far and a variance factor,

| S^t=∑u≤thu​Du​ξu​Euωu,v⁡(λ)=(1−ω)​ψ​(λ​hmax)ω​hmax.{S}\_{t}=\_{u≤ t}{h\_{u}D\_{u}\_{u}E\_{u} }{\_{u} }, v()={(1-)( h_)}{_}. |
S^t{S}\_{t} uses only audited acts, whose errors are revealed.

#### Theorem 3 (Audit guard).

Assume Definitions 1 and 1, impacts ht≤hmaxh\_{t}≤ h_ known before acting, and an audit floor ω>0>0. Let
Λ be a finite nonempty set of values λ>0>0 with λ>v⁡(λ)>v(), and let wλ>0w_>0 with
∑λ∈Λwλ≤1_w_≤ 1, both fixed in advance. Let

| Ut=minλ∈Λ⁡λ​S^t+log⁡(1/(wλ​δ))λ−v⁡(λ).U\_{t}=\_{ {S}\_{t}+(1/(w_))}{-v()}. |
Then ℙ⁡(St≥Ut​ for some ​t≥0)≤δ{P}(S\_{t}≥ U\_{t} for some t≥ 0)≤ for every environment. Consequently, every controller that acts
at tt only if Ut−1+ht≤BtU\_{t-1}+h\_{t}≤ B\_{t} satisfies (RB) for every environment, whatever rule it uses to choose among
the decisions that this gate permits.

Weighting each audited act by one over its audit probability makes the error St−S^tS\_{t}-{S}\_{t} mean zero at each fixed time,
and Bennett’s inequality controls it uniformly in time. So UtU\_{t} bounds the realized harm at all times, for every error
sequence, including errors that react to the agent’s choices, and the gate can wrap any decision rule
(Algorithm 1). Bounds of this kind exist in self-bounded form for one λ
(Zhu et al., 2026b, Prop. 3); Theorem 3 gives the impact-weighted form and uses it as a gate before each act.

#### The exact guard.

On a clean record, the audit guard’s bound UtU\_{t} with 12 tuning values is
3.5–3.7 times the threshold of Theorem 2 at the audit rates of experiment E4 (Figure 2). The exact guard replaces
Bennett’s inequality by an exact computation for the audit coin (Section E.7). For equal impacts and one tuning
value u>0u>0, its bound on the harm is Wt=h⁡(log⁡(1/δ)+u​Ct)/g⁡(u)W\_{t}=h((1/)+uC\_{t})/g(u), where CtC\_{t} counts the errors that audits have revealed
and g⁡(u)=−log⁡(1−ω+ω​e−u)g(u)=-(1-+ e\^{-u}). It may act when Wt−1W\_{t-1}, rounded up to a multiple of hh, is below BtB\_{t}. For large uu it opens on a clean record when Bt>h​kω,δB\_{t}>hk\_{,} (or Bt>h⁡(kω,δ+1)B\_{t}>h(k\_{,}+1) when
log⁡(1/δ)/log⁡(1/(1−ω))(1/)/(1/(1-)) is an integer), and it can act again after an audited error when the budget permits
(Corollary E.6; comparison with UtU\_{t}: Proposition E.6). We feature the audit guard because the
exact mixture, which combines 12 values of uu, missed a rule for counting violations. We fixed this before experiment E10.

#### Positive error rates.

When acts err at a rate qq below the affordable rate qbq\_{b}, acting on every decision
needs a larger reserve, which grows as qq approaches qbq\_{b}.

#### Proposition 5 (Positive error rates).

Fix h>0h>0, qb∈(0,1)q\_{b}(0,1) and ω,δ,α∈(0,1),,(0,1) with α+δ<1+<1. Let every impact be hh,
Bt=b0+b​tB\_{t}=b\_{0}+bt, and q=qb−Δ≥0q=q\_{b}-≥ 0 with Δ>0>0. In PqsilP\^{sil}\_{q}: (a) every controller that satisfies (RB) and, for every nn, acts on all of the first nn
decisions with probability at least 1−α1- needs b0≥(1+o⁡(1))​h​qb​(1−qb)​log⁡(1/(α+δ))/(2​Δ)b\_{0}≥(1+o(1))hq\_{b}(1-q\_{b})(1/(+))/(2) as
Δ→0 0; (b) the exact guard with one tuning value u=d​Δu=d, for a fixed d∈(0,min⁡{1,1/(2​qb)}]d(0,\{1,1/(2q\_{b})\}], auditing each act with
probability ω and acting exactly when Wt−1+h≤BtW\_{t-1}+h≤ B\_{t}, does so whenever b0≥C​h/Δb\_{0}≥ Ch/, with CC
depending only on ω,δ,α,d,,,d (Propositions E.12 and E.11).

The guard of (b) stays valid under any change. So the necessary and the sufficient initial reserve for uninterrupted
action both grow like h/(qb−q)h/(q\_{b}-q); their constants differ (Section E.8).

### 5 When The Overseer Errs

Real overseers miss errors and raise false alarms. This section shows what that costs in the stable world of
Section 3. When the agent escalates
decision tt, the overseer returns a label YtY\_{t} instead of EtE\_{t}. Using a fresh noise draw, independent of the errors, the controller and the audits, it misses an error
with probability cc (for example, when it shares the model’s blind spot) and raises a false alarm on a correct
decision with probability η (for example, when an answer key is wrong). The agent then sees “wrong” labels at the
rate

| q~​(q)=q⁡(1−c)+(1−q)​η=η+q⁡(1−c−η).{q}(q)=q(1-c)+(1-q)=+q(1-c-). |
The overseer is informative if η<1−c<1-c, so that q~{q} increases with qq. Escalations still cause
no harm; only their labels can err.

#### Proposition 6 (Known noise).

In the setting of Theorem 1, let labels come from an informative overseer with known cc and η. Let
f∈(0,1]f(0,1] with qb/f<1q\_{b}/f<1, and let q<qb/fq<q\_{b}/f. For every sequence of controllers that is δ-valid (for these c,ηc,
and every q∈[0,1]q[0,1]) and automates a fraction ff at qq,

| lim infn→∞𝔼q​[Nesc]≥log⁡(1/δ)kl(q~(q)∥q~(qb/f)).\_{nfty}{E}\_{q}[N\_{esc}]\ ≥\ {(1/)}{kl({q}(q)\|{q}(q\_{b}/f))}. |
Noise never lowers this bound, because the labels are a garbled version of the errors. The cost can be large: at q=0q=0
and f=1f=1 the bound is at least 2​(1−qb)​η​log⁡(1/δ)/qb22(1-q\_{b})(1/)/q\_{b}\^{2} for every informative overseer, while the noiseless bound is at most
log⁡(1/δ)/qb(1/)/q\_{b}. At qb=0.005q\_{b}=0.005 and δ=0.05=0.05, a false-alarm and miss rate of 0.0050.005 each raises the bound from
598 to 1,969 escalations. For f=1f=1 and fixed q<qbq<q\_{b}, test-then-act with threshold q~​(qb){q}(q\_{b}) and the prior of Proposition 1 attains this
bound to first order as δ→0 0 (Corollary D.2).

When the overseer’s error rates are not known, earning autonomy can become impossible. Suppose it is known only
that c≤c¯c≤{c} and η≤η¯≤, and call a controller δ-valid for this class if it is δ-valid for every
such (c,η)(c,).

#### Proposition 7 (Unknown noise).

Let f∈(0,1]f(0,1] with qb/f<1q\_{b}/f<1 and δ<1<1. Let the true world be (q,c,η)(q,c,) with c≤c¯c≤{c} and η≤η¯≤, and
let x=q~​(q)x={q}(q) be its rate of “wrong” labels. If c¯=1{c}=1, or if c¯<1{c}<1 and x>(1−c¯)​qb/fx>(1-{c})q\_{b}/f, then no
sequence of controllers that is δ-valid for the class automates a fraction ff at (q,c,η)(q,c,), however many
decisions it escalates.

The reason is that a second world in the class, with an error rate above qb/fq\_{b}/f and an overseer that never raises
false alarms, produces labels with the same law, so a controller that automates ff in the true world also does so in
the second world, where it breaks the budget. So with a never-missing overseer, a model cannot be certified to an error rate below the overseer’s false-alarm
rate if that rate may be zero. For c¯<1{c}<1 the threshold is exact: with a known horizon, a rule that explores and then commits reaches ff whenever
x≤(1−c¯)​qb/fx≤(1-{c})q\_{b}/f, including equality (Proposition F.1). For f=1f=1 and fixed x<(1−c¯)​qbx<(1-{c})q\_{b},
test-then-act attains the limiting cost log(1/δ)/kl(x∥(1−c¯)qb)(1/)/kl(x\|(1-{c})q\_{b}) to first order as δ→0 0
(Corollary D.3); at equality the expected number of escalations must grow with the horizon.

#### Noisy audits.

Theorem 2 still holds under the independent label noise above. If each wrong act is
reported with conditional probability at least ωt​(1−c¯)\_{t}(1-{c}) for a known c¯<1{c}<1, the audit and zero-tolerance
guards stay valid when every report counts as an error and the floor ω⁡(1−c¯)(1-{c}) replaces ω
(Proposition F.3).

### 6 Experiments

The experiments measure what the guarantees cost on real model outputs, whose errors share causes and whose labels
contain mistakes, and whether the predictions of Sections 3, 4 and 5 survive these departures
from the theory’s assumptions. Table 2 lists selected predictions, each fixed before its run, with their
outcomes; earlier Jev runs informed the design of E8. Violation frequencies are pooled within a setting over replay
orders of these deployments, not over new deployments. Experiments E1 to E13 are described in Appendices G and H.

#### Data and protocol.

We replay 335,042 decisions of Jev 1.13 (September 2026) on 31 public benchmarks
(Deußer et al., 2026). The error of each decision is its disagreement with the benchmark’s answer key, and a
deployment is one task (or one output head of a task). We repeated the real-data parts of E1 to E3 and E8 with
the open-weight Kev-9B (Palmer, 2026), under a protocol fixed before its outputs were seen. Unless stated
otherwise, every impact is h=1h=1, b=0.02b=0.02 (qb=0.02q\_{b}=0.02, so the exposure cap acts on about 2% of decisions),
δ=0.05=0.05 and ω=0.05=0.05.

Figure 3: The reserve sweep (E10) on the 12 easy-to-hard pairs of real Jev decisions. Left and centre:
share of decisions acted on against the initial reserve b0b\_{0}, with the change and on the matched controls. Right:
violation frequency with the change; dotted: δ=0.05=0.05. Every guard stays within δ, and none acts less as the reserve grows; the threshold rule acts on many decisions but breaks the budget at small reserves.

Table 2: Selected predictions and outcomes. Held: the stated prediction was met in the tested settings. Full
criteria and other outcomes are in Appendix G.

| Exp. |
| Prediction |
| Outcome |
| E2, E11 |
| test-then-act near the bound; below DAL-F |
| held |
| E3 |
| scheduled checks miss the adversary; random ones do not |
| held |
| E8 |
| at b0=2b\_{0}=2, rules without random checks violate more after the switch |
| held; Kev: all but one |
| E10 |
| automation does not fall as the reserve grows; validity checks pass |
| held |
| E13 |
| audits that grow with impact raise the exact guard’s automation |
| held |
| E4, E5, E7 |
| the threshold kω,δk\_{,} appears; the reserve grows near qbq\_{b} |
| held |
| E9 |
| DAL-F tracks the noise bound; the second world of Proposition 7 breaks the budget |
| held; side tests: one inconclusive, one not held |
| E12 |
| a rerun of one E9 cell is within 2 s.e. of its exact mean |
| not held |

#### 6.1 Earning autonomy

In controlled classes with independent errors (E2, E11), test-then-act with a point mass at the true rate needs
0.99–1.04 times the bound of Theorem 1; the mixture, which does not know qq, needs 1.08–1.31 times,
and DAL-F needs 1.84–2.71 times. No run of test-then-act violated the budget. On 18 settings of
11 real classes (confidence bins), where a check finds no sign that the exact confidence predicts the
error, the mixture needs 1.13–1.26 times the bound; these rows lie outside the i.i.d. theorem.

#### 6.2 After a change

#### Controlled streams (E3).

The world is all-correct until a switch; then an adversary makes every act wrong
except those it expects to be checked. In this construction, a guard that checks every twentieth act violated in
100% of replays and its checks never saw an error, as in the proof of Proposition 2. With random secret
checks at the same rate, no controller violated in more than 0.1% of replays.

#### Real decisions (E8).

An easy-to-hard stream of 6,000 decisions takes its first half from a deployment
where the model’s confident decisions are rarely wrong and its second half from one where they are often wrong
(12 pairs). Its matched control is identical up to the change and has no change afterwards. The
tasks were chosen by their recorded error rates, so on Jev this is an exploratory stress test. The 7 rules without random checks include thresholds (Wu and Lim, 2026), Learn-then-Test
(Messoudi and Mansar, 2026) and a conformal gate (Kourtis and Xilouris, 2026) (Section G.5); we measure them
against our budget, not against their own guarantees. At b0=2b\_{0}=2, each of them violated more often after the switch than on its control (Figure G.1):
the conformal gate in 100% of replays against 0%, and Learn-then-Test in
89% against none. No valid controller violated in more than 2.4% of replays in any setting; at this reserve the audit guard
acts only where the exposure cap would, so its safety costs autonomy. On Kev-9B, every rule that we could test except threshold 0.990.99 also violated more often after the switch. In a real switch from Kev v2 back to v1, the
certify-once rule’s acts erred at 2.4% (from 0.42%), above its 2% target, though without a violation
(Section G.6).

#### 6.3 The reserve in practice

#### Reserve sweep (E10).

On the same streams we vary the initial reserve b0b\_{0} and run the guards side by side,
together with a single-λ gate adapted from Blindfold (Zhu et al., 2026b) (Section G.9). On both stream types, mean automation rose with the reserve for
every valid controller except the zero-tolerance guard, which is flat from b0=60b\_{0}=60, and all stayed within δ
(Figure 3; largest pooled violation frequency 2.67%). The exact guards open far below the audit
guard: at b0=160b\_{0}=160 on the changing streams the exact mixture acts on 50% of decisions, against
8%. The Blindfold adaptation and the exact mixture tie at b0=2b\_{0}=2; the mixture acts more at 60
and 100, the adaptation more from 160 up, and we specified no ranking. A threshold of 0.90.9 acts on
78% of decisions but violates in 75% of the changing replays at b0=60b\_{0}=60.

#### Unequal impacts (E13).

With impact 10 on a random 10% of decisions, audits that grow with the impact (Remark E.17) raise
the exact guard’s automation from 61% to 66% at b0=1200b\_{0}=1200, at similar audit
effort (Section G.9).

#### 6.4 Imperfect oversight

In E9(a), rerun in E11, the overseer’s error rates are known (q=0q=0, equal rates of misses and false alarms).
Test-then-act needs 1.15–1.62 times the bound of Proposition 6, and DAL-F 2.2–3.0 times. E9(b) runs the
two worlds behind Proposition 7. In the true world the model never errs, but the overseer raises false alarms at rate
η. In the second world the model errs at rate η and the overseer is perfect. The escalation labels look the same, so a
controller cannot tell the worlds apart. DAL-F, told that the false-alarm rate is η, never violated in the true world and
violated in 200/200 runs of the second at each η≥1.5​qb≥ 1.5q\_{b} (Figure G.2).
One side test was inconclusive (E9.b3) and one did not hold at the pre-set horizon (E9.c5). E12 missed its
criterion: a fresh rerun of the E9(a) cell with the lowest earlier ratio gave 2,265.7 against the exact 2,307.75
(z=−2.10z=-2.10); pooled with exploratory reruns, 2,306.7 (Section G.9).

### 7 Related Work

#### Gates and the cost of labels.

Many selective prediction rules (Chow, 1970; Geifman and El-Yaniv, 2017), Learn-then-Test
(Angelopoulos et al., 2025) and gates for decision models (Messoudi and Mansar, 2026; Kourtis and Xilouris, 2026; Wu and Lim, 2026)
use a fixed or once-calibrated rule. Feedback only through
abstention appears in KWIK learning (Li et al., 2008) and online selective classification (Gangrade et al., 2021),
with apple tasting as the mirror case (Grant and Leslie, 2021; Raman et al., 2024).
Deferral costs (Saketos et al., 2026) and change-of-measure label-cost bounds
(Kaufmann et al., 2016; Khosravi and Huo, 2026; Mondal et al., 2026) are the closest relatives of Theorem 1.
Test-then-act builds on Wald’s test (Wald, 1945); agent reliability certificates (Bhardwaj et al., 2026)
also stop checking once they pass, and conservative bandits (Wu et al., 2016) build a budget before taking risk.
Proposition 1 adds that the budget earned while escalating protects an unobserved run of acts of any length.

#### Random checks, change and overseers.

Inverse-probability confidence sequences (Howard et al., 2021; Ham et al., 2023), random checks of
accepted outputs (Kiyani et al., 2026; Gibbs et al., 2026), Gangrade et al. (2021, Lemma 11) and Blindfold (Zhu et al., 2026b) underlie Theorem 3. Certify-then-act rules fail against adaptive adversaries (Singh, 2026); Drift2Act
(Lamaakal et al., 2026) audits at random under drift; JASCO audits a stronger judge’s acceptances around Jev and
bounds a ratio of expected errors asymptotically under i.i.d. sampling (Liu et al., 2026). We give the reserve that a per-act audit cap requires and a zero-tolerance guard that attains it when no decision is
wrong. Limits of noisy labels and repeated verification are known for evaluation
(Dorner et al., 2025; Chen et al., 2026; Han, 2026; Iyengar, 2026).

### 8 Limitations And Conclusion

The escalation bounds assume equal impacts and no audits and hold within one class; Theorem 2 assumes equal
impacts, and Proposition 3 a constant budget. The guards assume known impacts, and we treat escalation as
harmless. Our evidence is from replays and controlled streams, not a live agent.

In sum, a stable class needs finitely many escalations in expectation for full autonomy. Under change, with capped audits, beating the exposure cap with certainty needs a reserve of about
(h/ω)​log⁡(1/δ)(h/)(1/).

### Impact Statement

This paper studies when an AI agent may act without human review while keeping the harm of its mistakes within a
budget. Its results can help builders of agents decide how many decisions to escalate, how often to audit and how much
reserve to hold, and they show that common practices, such as certifying a threshold once and then trusting it, can
fail without warning after a change. The guarantees hold only under the stated assumptions; in particular, they assume
known impacts and audits that miss errors no more often than stated. A deployment that violates these assumptions may be less safe than the numbers
suggest. The decision-model responses used in our replays are for research use only and are not redistributed.

### AI Disclosure Statement

The authors used generative AI tools during the research and preparation of this paper. The authors formulated the
research problem and model, developed the original research ideas, and derived the initial mathematical results. Claude
and ChatGPT were used to assist in refining and improving the mathematical results and arguments, conducting literature
searches, developing experimental code, and drafting, editing, and proofreading the manuscript. The authors
independently verified all mathematical results, proofs, citations, references, experimental code, and findings. The
authors also reviewed and substantially rewrote the AI-generated material. The authors take full responsibility for the
originality, accuracy, correctness, and integrity of the entire paper.
