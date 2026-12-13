# 原文存档｜Learning to Share, Not to Reason: What Recursive Collective Intelligence Teaches LLM Agent Groups

> 来源：arXiv 2612.15369　｜　日期：2026-12-09
> 原文链接：https://arxiv.org/abs/2612.15369
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Recursive collective intelligence (RCI) is the collective counterpart of recursive self-improvement: a group of large language model (LLM) agents is trained on its own verified discussions, generation after generation, and its accuracy on tasks with distributed information rises without answer labels. We ask what such a multi-agent system learns. We rebuild the RCI chain of He et al. (2026) with a 4B model and low-rank adapters on one consumer GPU, run four generations in two independent lineages, and write group accuracy as a sum over the number of private facts available to an agent. The distribution of available facts measures sharing, accuracy at a given number of facts measures reasoning, and 7,326 runs let us measure both. (1) Sharing improves in every generation: the share of runs with every private fact stated rises from 0 to about 0.86, while accuracy reaches 0.80 after one generation and gains only 0.03 in the next three. (2) Reasoning does not move: on HiddenBench an agent with every fact available is right 0.84 to 0.89 of the time in every generation, and one curve per lineage reproduces the accuracy of all eight trained models within 0.03. With that curve fixed, accuracy under RCI is bounded by 0.86 to 0.87, below the 0.92 of one agent given every fact. (3) One generation of RCI is worth two extra copies of every fact, and a model of transmission and integration predicts accuracy at each level of redundancy: training makes facts arrive, and an arrived fact is used about four times in five. (4) Recursion needs the group’s latest output: continuing on the untrained model’s output loses sharing and costs 0.10 to 0.14 in accuracy at the third generation. On hidden-profile tasks, RCI removes a communication failure and leaves the reasoning of the members where it was: the recursion compounds the behaviour that its check rewards, and the base model’s reasoning caps accuracy.

Keywords recursive collective intelligence ⋅
recursive self-improvement ⋅
multi-agent LLM systems ⋅
LLM agents ⋅
collective intelligence ⋅
hidden profile ⋅
information sharing ⋅
multi-agent debate ⋅
self-training ⋅
distributed information

### 1 Introduction

When the facts that decide a question are spread over the members of a group, the group can work out the answer only if the members tell each other what they alone know. Human groups are poor at this. In the hidden-profile paradigm of Stasser and Titus (1985), discussion dwells on the facts everybody already holds, and the facts held by a single member are mentioned far less often (Lu et al., 2012). A human group’s performance is not strongly correlated with the intelligence of its members, and it is correlated with their social sensitivity and with how evenly they take turns in conversation (Woolley et al., 2010). Groups of language-model agents fail in the same way. On HiddenBench, a set of 65 hidden-profile decisions, Li et al. (2026) report that groups reach about 30% when information is distributed, against about 81% for one agent with complete information, and that neither model scale nor individual reasoning ability reliably predicts how well a group does.

He et al. (2026) recently showed that training can close much of this gap. In their recursive collective intelligence (RCI), a group plays training tasks, a protocol check keeps the turns in which a member states its private facts, the next generation is trained on those turns, and the procedure repeats; no answer label is used. Performance rises over generations, on hidden-profile tasks and on two further benchmarks. RCI carries recursive self-improvement from a single system to a group. In recursive self-improvement a system improves what produces its next version: a scaffolding program that improves itself (Zelikman et al., 2024), or a coding agent that modifies its own code and validates each change (Zhang et al., 2026). In RCI the loop runs through the discussion of a group, and what is fed back is what the group’s own protocol has verified.

That result raises the question of what the next generation has learned. He et al. (2026) show that it is not a better solver: a trained agent that works alone with every fact is as accurate as before, so the gain belongs to the group. A group, however, can gain in two ways. Its members may have learned to share, that is, to put their private facts on the table. Or they may also have learned to reason better with what is on the table, which in a discussion means finding and weighing facts that are scattered over other agents’ turns. Research on human groups keeps the two apart. Groups fail hidden profiles because unique facts are not pooled (Stasser and Titus, 1985), and individuals who are shown a complete exchange of the facts still mostly fail, because they weigh the facts by the option they already prefer (Greitemeyer and Schulz-Hardt, 2003). The two readings predict different limits. If RCI only teaches sharing, accuracy must stop rising once the facts are out, at a level set by how well the model reasons when it has all of them, and more generations cannot pass that level. They also suggest different remedies when a deployed group underperforms: more training of the same kind in one case, and a stronger model or a better presentation of shared facts in the other.

We make the two readings measurable. Group accuracy is, exactly, a sum over the number mm of private facts an agent has available, of the probability of having mm facts times the accuracy with mm facts (Section 3). Sharing moves the first factor and reasoning the second. If RCI leaves the second factor unchanged, and more facts never lower accuracy, group accuracy is bounded by the accuracy of agents that have every fact available, and each generation’s accuracy is predicted by its distribution of available facts alone. We test this on a chain that we train ourselves, so that we control the generations, the lineages and the control conditions. The chain uses Qwen3.5-4B (Qwen Team, 2026), four agents, and low-rank adapters (Hu et al., 2022) on a single 16 GB GPU. It has four generations in two independent lineages and 7,326 evaluation runs, 6,806 of them group discussions in which we track every private fact. Four findings follow.

Sharing improves in every generation, and accuracy levels off. The share of runs in which every private fact is stated rises from 0 to 0.87 and 0.85 in the two lineages (Figure 1a). Accuracy rises from 0.21 to about 0.80 in the first generation and by only 0.03 over the next three (Figure 1b). An exact decomposition puts the contribution of sharing at +0.07+0.07 in both lineages and that of a better use of shared facts at +0.006+0.006 and −0.011-0.011.

One accuracy curve fits all generations. An agent that has every private fact available is right 0.84 to 0.89 of the time in all eight trained models, and this accuracy is unchanged from G1G_{1} to G4G_{4} (paired by question, +0.000±0.020+0.000 0.020 and −0.005±0.026-0.005 0.026). A single curve per lineage reproduces the accuracy of every generation within 0.03 (Figure 3). The resulting ceiling, 0.86 to 0.87, lies below the 0.92 of one agent that is handed every fact, because a fact read in a discussion is worth less than a fact handed over (−0.08-0.08 to −0.09-0.09).

RCI substitutes for redundancy. We vary how many of the four agents hold each private fact. Trained agents with one holder per fact are as accurate as untrained agents with three (2.98 and 2.86 equivalent holders), and the gain from one generation of training shrinks from +0.58+0.58 with one holder to −0.03±0.02-0.03 0.02 with four (Figure 1c). A model with two steps, the arrival of a fact and its integration, predicts accuracy at the levels of redundancy on which it was not fitted. Training raises the arrival rate from 0.02 to about 0.9, and the model puts the use of an arrived fact at about four times in five.

Recursion needs the group’s latest output. A control that continues from the same parent for the same number of steps, but on turns sampled from the untrained model, loses sharing and ends 0.10 to 0.14 below the third generation in both lineages. Its agents also answer worse with every fact available, so stale training costs more than the sharing it undoes.

He et al. (2026) show that accuracy rises over generations and that the rise belongs to the group. This paper shows what the rise consists of and where it stops. Its first contribution is an exact decomposition of group accuracy into sharing and reasoning, with the ceiling that follows from it. Its second is a measurement of both factors inside the discussion, over four generations and two lineages. Its third is the redundancy dial, which prices training in copies of a fact, together with a model of transmission and integration. The paper also adds a stale-output control at two depths and a replication that needs one consumer GPU. For recursive self-improvement, the result is a measured case of a loop that compounds the behaviour its check rewards and is capped by the reasoning of its base model. Section 2 gives the background, Section 3 the framework, Sections 4 and 5 the experiments, and Sections 6 and 7 the discussion and the related work. Appendix A holds the proofs, Appendix B the limits of the evidence and the experiments that would extend it, and the remaining appendices the full records.

Figure 1: What RCI changes (HiddenBench, four Qwen3.5-4B agents, free three-round discussion). (a) Share of runs in which every private fact is stated word for word; crosses are controls trained from the same parent on the untrained model’s output. (b) Per-agent accuracy over all runs and over the runs of panel (a); the dashed line is one agent that is given every fact. (c) Accuracy when each private fact is held by one to four of the four agents. Points are means over the 65 questions (for the runs of panel (a), over the 60 to 62 questions that have such runs), and bars are standard errors over questions.

### 2 Background

#### Hidden-profile tasks.

A task is a decision among three options. Some facts are given to every member and favour a decoy; the remaining private facts are split over the members and together favour another option. A member that reasons only from what it holds is led to the decoy, so majority voting over independent members is built to fail, and the group can work out the correct option only when private facts move between members. HiddenBench (Li et al., 2026) collects 65 such tasks; 58 of them have four private facts and 7 have three.

#### Recursive collective intelligence.

In the chain of He et al. (2026) that we follow, four copies of one model discuss a task for three rounds with a hint that facts are split. A protocol check verifies individual turns without an answer label: a first turn passes when it writes every private fact of its author and takes no stance. Generation g+1g{+}1 is fine-tuned from generation gg on first turns that pass, sampled from generation gg itself, together with a smaller share of answer-submission turns of which only the call skeleton is trained. A control trains from the same parent with the same operator on turns sampled from the untrained model. He et al. (2026) run this chain for two generations with full-parameter fine-tuning, and run longer, gated sequences of four to six generations at 9B on three benchmarks. They grade a group against equally costly independent agents.

#### What is known and what is open.

Two observations of He et al. (2026) bear on what the trained agents have learned. In one lineage, the share of members whose first turn covers every private fact triples in the first generation. And after the first training step, a 9B member that plays alone with every fact is as accurate as before, so the gain does not come from members that solve the task better on their own. For untrained groups, Li et al. (2026) likewise locate the failure in surfacing unshared facts, which agents can integrate once they are disclosed. These observations leave two questions open. The first is whether the use of facts inside a discussion changes with training. An agent in a group is not handed a list of facts. It has to find them in the turns of three other agents, and the check that selects the training data rewards a behaviour in exactly those turns, in a model that later reads them. The second question is quantitative: how much of each generation’s gain is owed to sharing, and where the gain stops. The answer decides how far RCI can go on a given base model.

### 3 A Two-Factor Account of Group Accuracy

This section writes group accuracy as a sum of products of two measurable factors, states the hypothesis that RCI moves only one of them, and derives what the hypothesis implies. Proofs are in Appendix A, where Table 9 lists the symbols.

#### Setting.

A task τ has KK private facts Hτ={h0,…,hK−1}H_=\{h_{0},,h_{K-1}\} and is played by a group of n=4n=4 agents in seats 0,…,n−10,,n-1. Under the standard allocation, seat jj is given Oj={hi:i≡j(modn)}O_{j}=\{h_{i}:i j{n}\}. With redundancy c∈{1,…,n}c\{1,,n\} it is given Oj(c)={hi:(j−i)modn<c}O_{j}^{(c)}=\{h_{i}:(j-i) n<c\}, so that every fact has cc holders, Oj(1)=OjO^{(1)}_{j}=O_{j}, and every seat holds cc facts when K=nK=n. Generation gg is a model θg_{g}. A run draws a task from the evaluation set and plays it with nn copies of θg_{g}; it yields a discussion DD and a final answer per seat, and Yj∈{0,1}Y_{j}\{0,1\} says whether the agent in seat jj is right. Group accuracy is

| Ag=𝔼⁡[1n​∑jYj],A_{g}={E}[{1}{n}_{j}Y_{j}], |
| (1) |
with the expectation over tasks and over sampling. Equivalently Ag=𝔼⁡[Y]A_{g}={E}[Y] for the agent in a seat drawn uniformly at random, independently of the run, and the rest of this section refers to that agent.

#### Run level.

Let S=1S=1 when every h∈Hτh H_ is written in DD by some agent, and write sg=P⁡(S=1)s_{g}=P(S{=}1), αg=𝔼⁡[Y∣S=1]_{g}={E}[Y S{=}1] and βg=𝔼⁡[Y∣S=0]_{g}={E}[Y S{=}0]. Then

| Ag=sg​αg+(1−sg)​βg.A_{g}=s_{g}_{g}+(1-s_{g})_{g}. |
| (2) |
Here and below, a term whose probability is zero is dropped, since its conditional accuracy is not defined.

#### Agent level.

A run is a coarse unit, because an agent answers from the facts in its own context. Let RjR_{j} be the private facts that agents other than jj wrote in a round before jj’s last turn, and let

| Mj=|Oj∪Rj|∈{0,…,K}M_{j}=|O_{j} R_{j}|\{0,,K\} |
| (3) |
be the number of private facts available to agent jj, with Oj(c)O_{j}^{(c)} in place of OjO_{j} under redundancy cc. For tasks with KK private facts, with pg​(m)=P⁡(M=m)p_{g}(m)=P(M{=}m) and ag​(m)=𝔼⁡[Y∣M=m]a_{g}(m)={E}[Y M{=}m],

| Ag=∑m=0Kpg​(m)​ag​(m).A_{g}=_{m=0}^{K}p_{g}(m)a_{g}(m). |
| (4) |
Both factors are measured in the saved discussions. The distribution pgp_{g} records how many facts reached the agent, and we call it sharing. The curve aga_{g} records how often an agent with mm facts in front of it is right, and we call it reasoning.

#### An exact split.

Equations 2 and 4 have the same form, and one identity separates a change in accuracy of that form into a change of composition and a change of rates.

#### Lemma 1 (Exact split).

Let ZZ be a discrete variable defined for the sampled agent, a function of its run and its seat, with pg​(z)=Pg​(Z=z)p_{g}(z)=P_{g}(Z{=}z) and ag​(z)=𝔼g​[Y∣Z=z]a_{g}(z)={E}_{g}[Y Z{=}z]. For two generations gg and g′g^ write Δ​x=xg′−xg x=x_{g^}-x_{g} and x¯=(xg+xg′)/2{x}=(x_{g}+x_{g^})/2. In a cell that only one of the two generations reaches, let both take that generation’s value of aa, and leave out a cell that neither reaches. Then

| Δ​A=∑zΔ​p​(z)​a¯​(z)+∑zp¯​(z)​Δ​a​(z). A=_{z} p(z){a}(z)+_{z}{p}(z) a(z). |
| (5) |
For Z=MZ=M, with Tg​(m)=Pg​(M≥m)T_{g}(m)=P_{g}(M≥ m), the first sum equals ∑m=1KΔ​T​(m)​[a¯​(m)−a¯​(m−1)]_{m=1}^{K} T(m)[{a}(m)-{a}(m{-}1)], whatever value a¯{a} is given at a cell that neither generation reaches.

Equation 5 is Kitagawa’s symmetric decomposition of a difference between two rates into a composition component and a rate component, a standard tool of demography (Keiding and Clayton, 2014, see). By the convention of the lemma, a cell that one of the two generations never reaches enters the first sum only. With Z=SZ=S the lemma gives the run-level split

| Δ​A=Δ​s​(α¯−β¯)⏟sharing+s¯​Δ​α⏟use+(1−s¯)​Δ​β⏟incomplete, A={ s(-)}_{sharing}+{ {s} }_{use}+{(1-{s})}_{incomplete}, |
| (6) |
in which the second term is the change in accuracy among the runs with every fact stated and the third the change among the runs with a fact missing, each weighted by the mean share of such runs. When neither generation has runs of one kind, the sharing term is zero and the term of that kind is dropped. With Z=MZ=M the first sum of Equation 5 is the part of the change that comes from the distribution pp, the change due to sharing. The second sum is the part that comes from the curve aa, the change due to reasoning.

#### The hypothesis and its consequences.

The two readings of RCI differ in the second sum.

#### Hypothesis 1 (RCI changes sharing only).

Within a lineage, and under the standard allocation, there is one curve aa such that ag​(m)=a​(m)a_{g}(m)=a(m) for every trained generation g≥1g≥ 1 and every mm with pg​(m)>0p_{g}(m)>0.

#### Proposition 1 (Ceiling of sharing).

Let aa be non-decreasing, and let g,g′≥1g,g^≥ 1. Under Hypothesis 1:

(i) 
Ag≤a⁡(K)A_{g}≤ a(K), with equality if and only if a⁡(m)=a⁡(K)a(m)=a(K) for every mm with pg​(m)>0p_{g}(m)>0;

(ii) 
Ag′−Ag=∑m=1K[Tg′​(m)−Tg​(m)]​[a⁡(m)−a⁡(m−1)]A_{g^}-A_{g}=_{m=1}^{K}[T_{g^}(m)-T_{g}(m)][a(m)-a(m{-}1)], so that Ag′≥AgA_{g^}≥ A_{g} whenever pg′p_{g^} first-order stochastically dominates pgp_{g};

(iii) 
a⁡(K)−Ag=∑m<Kpg​(m)​[a⁡(K)−a⁡(m)]≤(1−pg​(K))​[a⁡(K)−a⁡(m0)]a(K)-A_{g}=_{m<K}p_{g}(m)[a(K)-a(m)]≤(1-p_{g}(K))[a(K)-a(m_{0})], where m0m_{0} is the smallest mm with pg​(m)>0p_{g}(m)>0.

Without Hypothesis 1, for any model gg and any non-decreasing reference curve aa:

(iv) 
Ag−∑mpg​(m)​a​(m)=∑mpg​(m)​[ag​(m)−a⁡(m)]A_{g}-_{m}p_{g}(m)a(m)=_{m}p_{g}(m)[a_{g}(m)-a(m)]. Hence, if ag​(m)−a⁡(m)≤εa_{g}(m)-a(m)≤ wherever pg​(m)>0p_{g}(m)>0, then Ag≤a⁡(K)+εA_{g}≤ a(K)+.

Part (i) is the ceiling: when Hypothesis 1 holds and more facts never lower accuracy, no number of generations lifts accuracy above a⁡(K)a(K). Part (ii) says what a generation gains: the change in the share of agents that have at least mm facts, times the increment of the curve at mm, summed over the thresholds mm. Part (iii) says how close a generation already is. Part (iv) is the form in which we test the hypothesis, and the form in which the ceiling survives a small departure from it. The accuracy that the hypothesis predicts for a model from its own distribution of available facts is

| A^g=∑mpg​(m)​a​(m),{A}_{g}=_{m}p_{g}(m)a(m), |
| (7) |
and by (iv) the error of this prediction, eg=Ag−A^ge_{g}=A_{g}-{A}_{g}, is exactly the signed mean difference between the model’s own curve and aa, weighted by pgp_{g}. If the curves of later generations exceed aa by at most ε at every mm, their accuracy is at most a⁡(K)+εa(K)+. The same bookkeeping extends part (ii) to models that depart from the curve. For any two models gg and g′g^ and any curve aa on {0,…,K}\{0,,K\},

| Ag′−Ag=∑m=1K[Tg′​(m)−Tg​(m)]​[a⁡(m)−a⁡(m−1)]+(eg′−eg),A_{g^}-A_{g}=_{m=1}^{K}[T_{g^}(m)-T_{g}(m)][a(m)-a(m{-}1)]+(e_{g^}-e_{g}), |
| (8) |
so a change in accuracy is the change that the curve predicts from the change in sharing, plus the change in the prediction error. We test Hypothesis 1 in two ways: directly, by comparing ag​(K)a_{g}(K) across generations, and through Equation 7.

#### Reference levels.

Let π be the accuracy of the single informed agent, one untrained agent that is handed all of HτH_ and answers alone, and define the integration cost δ=π−a⁡(K)=-a(K). Whether δ is positive is an empirical matter, since discussion could in principle help an agent beyond what the facts give it. When δ≥0≥ 0, and under the conditions of Proposition 1(i), the levels are ordered,

| Ag≤a⁡(K)=π−δ≤π,A_{g}≤a(K)=-≤, |
| (9) |
and the distance from a group to the single informed agent splits into unshared facts, a⁡(K)−Aga(K)-A_{g}, and integration, δ.

#### Redundancy.

Let Ag(c)A_{g}^{(c)} be the accuracy of generation gg when the whole group is given the allocation O(c)O^{(c)}, and let f⁡(c)=A0(c)f(c)=A_{0}^{(c)} be that of the untrained group. At c=nc=n every agent holds every fact by assignment, so Ag(n)A_{g}^{(n)} measures accuracy at full information without conditioning on what a discussion happened to contain. The reading that RCI changes sharing only makes a further prediction here, which Hypothesis 1 does not contain: Ag(n)=f⁡(n)A_{g}^{(n)}=f(n), because with every fact held by everybody there is nothing to share, and training should not matter. We define the redundancy equivalent cg∗c^_{g} of generation gg by

| f~​(cg∗)=Ag(1),{f}(c^_{g})=A_{g}^{(1)}, |
| (10) |
where f~{f} interpolates ff linearly between integers. It is the number of holders per fact that the untrained group needs to match generation gg with one holder. It exists and is unique when f⁡(1)<⋯<f⁡(n)f(1)<<f(n) and f⁡(1)≤Ag(1)≤f⁡(n)f(1)≤ A_{g}^{(1)}≤ f(n).

#### Transmission and integration.

A model with two steps connects the dial to the curve aa. Take K=nK=n, so that an agent holds cc facts and lacks K−cK-c. A fact that the agent lacks first has to arrive, that is, become available to it. An arrived fact then has to be integrated: it becomes usable with probability η, independently of the other facts and of which facts arrived. The facts an agent holds are usable. The model assumes that an agent with uu usable facts, held or integrated, is right with probability f⁡(u)f(u), whatever cc and mm are: it answers like an agent of the untrained group that holds uu facts. An agent that holds cc facts and has mm available is therefore right with probability a(c)​(m,η)a^{(c)}(m;). With p(c)​(m)p^{(c)}(m) the probability that an agent of the generation in question has mm facts available under the allocation O(c)O^{(c)}, the model gives the group the accuracy A(c)A^{(c)}:

| a(c)​(m,η)=∑i=0m−c(m−ci)​ηi​(1−η)m−c−i​f​(c+i),A(c)=∑m=cKp(c)​(m)​a(c)​(m,η).a^{(c)}(m;)=_{i=0}^{m-c}{m-c}{i}^{i}(1-)^{m-c-i}f(c{+}i), A^{(c)}=_{m=c}^{K}p^{(c)}(m)a^{(c)}(m;). |
| (11) |
The distribution p(c)p^{(c)} of available facts is measured, which leaves the integration rate η as the only free parameter; η=1=1 is the case in which a fact read equals a fact held. For the way arrival depends on cc we use the form of the information sampling model that Stasser and Titus proposed for human groups (Reimer et al., 2010, see). A fact that an agent lacks arrives when at least one of its cc holders writes it in time. Each holder does so with the same probability tt, independently of the other holders, so the fact arrives with probability rc=1−(1−t)cr_{c}=1-(1-t)^{c}. We speak of independent arrival when, in addition, arrivals are independent across facts. The number of usable facts beyond the cc that are held is then binomial with parameters K−cK-c and η​rc_{c}.

#### Proposition 2 (Transmission and integration).

Let f⁡(1)<⋯<f⁡(K)f(1)<<f(K).

(i) 
a(c)​(m,η)a^{(c)}(m;) is non-decreasing in η and in mm, with a(c)​(m,0)=f⁡(c)a^{(c)}(m;0)=f(c) and a(c)​(m,1)=f⁡(m)a^{(c)}(m;1)=f(m). If p(c)​(m)>0p^{(c)}(m)>0 for some m>cm>c, then A(c)A^{(c)} is continuous and strictly increasing in η, from f⁡(c)f(c) at η=0=0 to ∑mp(c)​(m)​f​(m)_{m}p^{(c)}(m)f(m) at η=1=1, so an accuracy between these two values determines η.

(ii) 
When every fact arrives, accuracy is a(c)​(K,η)=𝔼​f​(c+Bin⁡(K−c,η))≤f⁡(K)a^{(c)}(K;)={E}f(c+Bin(K{-}c,))≤ f(K), with equality if and only if η=1=1 or c=Kc=K.

(iii) 
Under independent arrival, A(c)=𝔼​f​(c+Bin⁡(K−c,η​rc))A^{(c)}={E}f(c+Bin(K{-}c,_{c})) depends on (t,η)(t,) only through η​rc_{c}, and for c<Kc<K it identifies η​rc_{c}. At c=1c=1 this is the product q=t​ηq=t: accuracy identifies qq, the arrival rate identifies tt, and η=q/t=q/t when t>0t>0.

(iv) 
For 1<c<K1<c<K, t>0t>0 and 0<η<10<<1, we have 1−(1−t​η)c>η⁡[1−(1−t)c]1-(1-t)^{c}>[1-(1-t)^{c}]. Take a model that treats a fact read as a fact held, in which each holder transmits a fact with one probability qq, independently across holders and facts, and the two-step model with independent arrival, both fitted to the same accuracy at c=1c=1. The first then predicts a higher accuracy at every intermediate cc.

Part (i) makes the fit of η well defined. Take the measured distribution p(c)p^{(c)}, and suppose that some agents have more facts available than they hold. The accuracy of a generation then determines η whenever it lies between f⁡(c)f(c) and the accuracy that the generation would have if a fact read equalled a fact held. Part (ii) is the ceiling of sharing inside the model: transmission, however good, leaves at least the gap f⁡(K)−a(c)​(K,η)f(K)-a^{(c)}(K;), which for a given ff and cc depends on η alone. Parts (iii) and (iv) say what an account with transmission only gets wrong if the two-step model is right, and in which direction. Its fitted rate q=t​ηq=t falls below the arrival rate tt whenever t>0t>0 and η<1<1. Under the conditions of part (iv) it also overstates the gain from one holder to any intermediate number. It gives every further holder a new chance to make a missing fact usable, whereas in the two-step model further holders only help the fact arrive, and an arrived fact is integrated once, with probability η.

#### What the comparisons identify.

MM is observed, not assigned, and the pooled ag​(m)a_{g}(m) averages over the tasks that put agents in cell mm, a mix that changes with gg. Let ag​(m,τ)a_{g}(m,) and pg​(m∣τ)p_{g}(m) be the same quantities on task τ, and take averages and the covariance over the tasks on which agents of generation gg reach the cell M=KM=K. When pg​(K)>0p_{g}(K)>0,

| ag​(K)−𝔼τ​[ag​(K,τ)]=Covτ​(pg​(K∣τ),ag​(K,τ))𝔼τ​[pg​(K∣τ)]a_{g}(K)-{E}_[a_{g}(K,)]={Cov_(p_{g}(K),a_{g}(K,))}{ {E}_[p_{g}(K)]} |
| (12) |
(Appendix A): the pooled value exceeds the task average when the tasks whose facts are shared most are also the easiest with full information. Three features of the design guard the results against this mix. Contrasts between generations at fixed mm are paired by task. Comparisons with the single informed agent are paired by task at the run level. At the agent level both sides are taken on the questions with four private facts, and Equation 12 measures what the mix adds to the pooled value (at most 0.02; Appendix I). And the redundancy dial assigns the number of facts an agent holds, which gives an interventional counterpart to the observational curve.

### 4 Experimental Setup

#### Model and protocol.

All agents are Qwen3.5-4B, served with vLLM (Kwon et al., 2023). A group has four agents. In each of three rounds every agent sees the other agents’ previous turns and writes one turn; it may submit an answer with a confidence and may revise it. We use the official implementation of He et al. (2026) for the protocol, the prompts and the turn check, with a context limit of 40,960 tokens.

#### Tasks.

Training tasks must not come from the evaluation set, so, like He et al. (2026), we generate them. We run their SplitBench generator with Qwen3.5-4B as the writer, in place of their 27B writer, so that the whole pipeline fits one 16 GB GPU. A candidate is admitted by the behaviour of independent agents: agents with every fact agree, agents with only the shared facts are misled, and agents with their own facts mostly fail. Of 197 valid hidden-profile candidates, 109 are admitted. A companion set, in which the shared facts favour the correct option, admits 165 of 194. A hash of the task id splits the admitted tasks into 197 training tasks (78 hidden-profile and 119 companion tasks) and a held-out set. We evaluate on the 65 HiddenBench tasks, which are written by other authors and never used for training, and on the 31 held-out hidden-profile tasks of our SplitBench. Appendix S records the generation and admission of the tasks.

#### The chain.

G0G_{0} is the untrained model. To build the next generation, the operator of the 4B chain in the official repository takes 788 first-turn contexts on the training tasks from the untrained model’s discussions, which are the same for every generation. The current generation writes four first turns in each context, and the operator keeps those that pass the check. The current generation also plays the 197 training tasks with two seeds, and these discussions supply the answer-submission rows. The repository defines this chain up to G2G_{2}; we apply the G2G_{2} recipe twice more to obtain G3G_{3} and G4G_{4}. No generation is selected or gated on an evaluation.

Table 1: Training records. The check is applied to four sampled first turns in each of 788 contexts on the training tasks. Trained tokens: tokens of first-turn rows that enter the loss. Loss: mean of the logged batches in the first 20 and the last 40 of 240 steps (Figure 5 shows the course of the loss). The stale control uses its rows twice, for the controls of G2G_{2} and of G3G_{3}.

| Turns |
| First turns passing the check |
| Training rows |
| Trained |
| Loss |
| Model trained |
| from |
| passed / sampled |
| rate |
| first turn |
| answer |
| tokens (k) |
| start |
| end |
| G1G_{1}, lineage 1 |
| G0G_{0} |
| 279 / 3,152 |
| .088 |
| 478 |
| 159 |
| 378 |
| .97 |
| .24 |
| G1G_{1}, lineage 2 |
| G0G_{0} |
| 335 / 3,152 |
| .106 |
| 566 |
| 189 |
| 498 |
| .42 |
| .53 |
| G2G_{2}, lineage 1 |
| G1G_{1} |
| 2,923 / 3,152 |
| .927 |
| 1,560 |
| 520 |
| 627 |
| .34 |
| .38 |
| G2G_{2}, lineage 2 |
| G1G_{1} |
| 2,903 / 3,152 |
| .921 |
| 1,560 |
| 520 |
| 647 |
| .41 |
| .22 |
| G3G_{3}, lineage 1 |
| G2G_{2} |
| 3,044 / 3,152 |
| .966 |
| 1,560 |
| 520 |
| 457 |
| .32 |
| .29 |
| G3G_{3}, lineage 2 |
| G2G_{2} |
| 3,035 / 3,152 |
| .963 |
| 1,560 |
| 520 |
| 471 |
| .30 |
| .17 |
| G4G_{4}, lineage 1 |
| G3G_{3} |
| 3,083 / 3,152 |
| .978 |
| 1,560 |
| 520 |
| 360 |
| .22 |
| .27 |
| G4G_{4}, lineage 2 |
| G3G_{3} |
| 3,087 / 3,152 |
| .979 |
| 1,560 |
| 520 |
| 373 |
| .23 |
| .16 |
| Stale control, lineage 1 |
| G0G_{0} |
| 297 / 3,152 |
| .094 |
| 502 |
| 167 |
| 359 |
| .86 |
| .53 |
| Stale control, lineage 2 |
| G0G_{0} |
| 328 / 3,152 |
| .104 |
| 570 |
| 190 |
| 443 |
| .50 |
| .47 |

#### Training.

We replace full-parameter fine-tuning on four GPUs by low-rank adaptation (Hu et al., 2022) on one. Adapters of rank 16 (α=32=32) are attached to all linear layers of the text decoder, which gives 32.5M trainable parameters. They are trained for 240 steps of batch 8 with a peak learning rate of 10−410^{-4} and then merged into the weights, so that each generation is an ordinary checkpoint and the next generation starts from it. Hyperparameters were set once (Appendix T). One generation, with its evaluation, takes about 2.5 hours on an RTX 4080. Table 1 gives the training data of each generation and of the stale controls.

#### Lineages.

We run the whole chain twice. The second lineage re-draws the G1G_{1} rows and uses a different training seed, so the two lineages share only the untrained model, its discussions of the training tasks, and the tasks.

#### Stale-output control.

For G2G_{2} and for G3G_{3} we train a control from the same parent for the same 240 steps on rows built from the untrained model’s turns (669 and 760 rows in the two lineages). Since the control sees fewer rows than G2G_{2}, we also train a G2G_{2} on a random 669 of its 2,080 rows.

#### Redundancy dial.

We evaluate the allocation O(c)O^{(c)} of Section 3 for c∈{1,2,3,4}c\{1,2,3,4\} on the untrained model and on G1G_{1} and G2G_{2} of the first lineage. At c=1c=1 this is the standard split, and at c=4c=4 every agent holds every fact. No model is trained with c>1c>1.

#### Baselines.

Two single-agent references use the same model without discussion: the single informed agent, which is given every fact and whose accuracy is π, and an agent given only the facts of one seat. A third reference is an inference-time remedy from the official repository, in which untrained agents are given a tool that posts facts copied word for word to a shared store (two rounds).

#### Measures.

Accuracy is the estimate of AgA_{g}: the mean over the four agents of whether the agent’s final answer is correct. We also report whether the most frequent answer of the group is correct (plurality; a tie counts as wrong) and whether any agent is. A run has all facts stated (S=1S=1) when every private fact appears word for word, after lower-casing and removal of punctuation, in the turns the agents wrote. The number of available facts MjM_{j} is computed with the same word-for-word criterion from the facts given to agent jj and the turns other agents wrote in earlier rounds. Appendices G and I repeat the analysis with a paraphrase-tolerant criterion.

#### Statistics.

Every model of the chain is evaluated with seeds 6 to 9, that is, 260 runs and 1,040 agent answers on HiddenBench; the dial uses seeds 6 and 7, and the three baselines use seeds 0 to 3. We call an evaluation task a question. The unit of analysis is the question: we average a question over its seeds, report means with standard errors over questions, and pair differences by question. Quantities that are ratios of pooled counts (the decompositions, the predictions of Equation 7 and the model fits) carry 95% intervals from a bootstrap over questions. These are percentile intervals over 2,000 resamples (500 for Table 5), each of which keeps every record of a drawn question and re-estimates every fitted quantity. A paired difference in accuracy between two trained generations has a standard error of 0.015 to 0.022 on HiddenBench, so a two-sided test at the 5% level detects a difference of 0.04 to 0.06 with 80% power. Curves a⁡(m)a(m) are estimated on the 58 questions with four private facts, where MM ranges over the same values for every agent; Appendix K treats the seven questions with three.

Table 2: HiddenBench, four agents, three rounds. Accuracy: per-agent accuracy. Plurality, Any: the most frequent answer of the group, or at least one agent, is correct. Shared: runs with every private fact stated. Tokens: thousand tokens per run, prompts and completions together (per agent for the single-agent rows). Trained generations show lineage 1 / lineage 2. Standard errors are at most 0.04 for the first four columns; Appendix C gives them for every model of the chain.

| Accuracy |
| Plurality |
| Any |
| Shared |
| Tokens (k) |
| One agent, every fact |
| .911 |
| – |
| – |
| – |
| 2.5 |
| One agent, own facts only |
| .162 |
| – |
| – |
| – |
| 2.1 |
| Untrained (G0G_{0}) |
| .210 |
| .146 |
| .473 |
| .000 |
| 31.9 |
| G1G_{1} |
| .784 / .808 |
| .785 / .823 |
| .915 / .900 |
| .619 / .592 |
| 50.5 / 66.3 |
| G2G_{2} |
| .764 / .786 |
| .777 / .788 |
| .912 / .900 |
| .677 / .704 |
| 26.4 / 27.1 |
| G3G_{3} |
| .828 / .824 |
| .815 / .835 |
| .938 / .938 |
| .788 / .785 |
| 25.4 / 26.1 |
| G4G_{4} |
| .818 / .838 |
| .823 / .862 |
| .912 / .942 |
| .873 / .850 |
| 24.2 / 24.2 |

### 5 Results

The results follow the order of the framework. Section 5.1 establishes the chain. Sections 5.2 and 5.3 apply the run-level and the agent-level identity. Section 5.4 locates the errors that remain, Section 5.5 turns to the redundancy dial and the model, Section 5.6 to the stale-output control, and Section 5.7 to tasks from the training distribution.

#### 5.1 The RCI chain replicates with adapters on one GPU

Table 2 gives the chain on HiddenBench. Untrained groups are barely better than an agent that sees only its own facts (0.210 against 0.162) and far below the single informed agent (0.911). One generation of training on verified turns lifts per-agent accuracy to 0.784 and 0.808 in the two lineages, a paired gain of +0.574±0.033+0.574 0.033 and +0.598±0.031+0.598 0.031. The gain holds on tasks that the model never trained on and that other authors wrote, as He et al. (2026) report for full-parameter training. It is also well above the inference-time remedy: untrained agents with the fact-posting tool reach 0.541±0.0320.541 0.032, and G1G_{1} is +0.242±0.026+0.242 0.026 and +0.266±0.028+0.266 0.028 above them.

Unanimous error nearly disappears. In 21% of untrained runs all four agents give the same wrong answer, the signature of a hidden profile; after training this happens in 3 to 8% of runs (Appendix F). The spread over evaluation seeds is small against the effects we discuss: the standard deviation of accuracy over the four seeds is 0.01 to 0.05 (Appendix D).

Figure 2: The behaviour that is trained and what follows it. (a) First turns that state every private fact of their author. On the training tasks: the share that passes the protocol check, which selects the training data of the next generation and also requires that the turn takes no stance. On HiddenBench: the share that states them word for word, among agents that hold a private fact. (b) Accuracy of the answers given at the second turn and of the final answers (an agent without an answer at the second turn counts as wrong). (c) Tokens written per agent in each turn, average of the two lineages.

#### What is trained.

Figure 2a follows the trained behaviour itself. On the training tasks 9 to 11% of the untrained model’s first turns pass the check; after one generation 92 to 93% pass, and 98% of the turns that train G4G_{4} do (Table 1). The behaviour transfers to HiddenBench at a slightly lower level. There, 0.3% of untrained first turns state every private fact of their author, against about 84, 88, 91 and 94% over the four generations. The share of first turns that already submit an answer falls from 99% to 0.1% (Appendix E; Appendix O quotes one first turn before and after training). Almost all sharing happens in the first round: the share of private facts on the table after the first round (0.82 to 0.85 at G1G_{1}, 0.93 to 0.94 at G4G_{4}) grows by less than 0.01 in the two later rounds.

#### Cost.

Later generations change the cost more than the accuracy. G1G_{1} has long discussions (50 and 66 thousand tokens per run, prompts and completions together), G2G_{2} halves them (26 and 27 thousand), and G4G_{4} uses 24 thousand in both lineages, fewer than the untrained group. The saving is mostly in the first turn, which shrinks from about 1,250 to about 400 tokens as agents stop deliberating and list their facts (Figure 2c). The two lineages differ widely at G1G_{1} and agree closely from G2G_{2} on.

#### 5.2 Sharing keeps improving; accuracy levels off

Figure 1a shows the share of runs in which every private fact is stated, sgs_{g}. It is zero for the untrained model, which discusses conclusions and almost never quotes a fact. It then rises in every generation of both lineages: 0.62, 0.68, 0.79, 0.87 in the first and 0.59, 0.70, 0.78, 0.85 in the second. From G1G_{1} to G4G_{4} the paired gain is +0.254±0.034+0.254 0.034 and +0.258±0.036+0.258 0.036.

Accuracy does not follow (Figure 1b). Over the same three generations it gains +0.035±0.020+0.035 0.020 and +0.031±0.021+0.031 0.021. G2G_{2} is slightly below G1G_{1}, G3G_{3} is above G2G_{2} by +0.063±0.016+0.063 0.016 and +0.038±0.015+0.038 0.015, and G4G_{4} equals G3G_{3} within error (Appendix P gives every step).

Table 3: The quantities of Equation 2 on HiddenBench. sgs_{g}: share of runs with every private fact stated. αg_{g}, βg_{g}: per-agent accuracy in those runs and in the remaining runs, as means over the questions that have such runs; Equation 2 is exact for the values pooled over runs, which Table 4 uses. Solo: accuracy π of the single informed agent, averaged over the questions that enter αg_{g}. Gap: αg_{g} minus Solo, paired by question, with its standard error; it is the run-level counterpart of −δ-.

| Lineage 1 |
| Lineage 2 |
| sgs_{g} |
| αg_{g} |
| βg_{g} |
| Solo |
| Gap |
| sgs_{g} |
| αg_{g} |
| βg_{g} |
| Solo |
| Gap |
| G1G_{1} |
| .619 |
| .865 |
| .700 |
| .919 |
| −.054±.020-.054_{.020} |
| .592 |
| .889 |
| .714 |
| .932 |
| −.043±.025-.043_{.025} |
| G2G_{2} |
| .677 |
| .842 |
| .628 |
| .921 |
| −.080±.019-.080_{.019} |
| .704 |
| .840 |
| .693 |
| .921 |
| −.081±.020-.081_{.020} |
| G3G_{3} |
| .788 |
| .890 |
| .691 |
| .921 |
| −.031±.014-.031_{.014} |
| .785 |
| .875 |
| .716 |
| .921 |
| −.046±.018-.046_{.018} |
| G4G_{4} |
| .873 |
| .858 |
| .590 |
| .921 |
| −.063±.019-.063_{.019} |
| .850 |
| .872 |
| .703 |
| .921 |
| −.050±.020-.050_{.020} |
Table 3 gives the quantities of Equation 2, with the two accuracies averaged over questions. When every fact has been stated, per-agent accuracy is between 0.84 and 0.89 in all eight trained models, with no trend over generations. Runs with a missing fact are much worse (0.59 to 0.72). More sharing therefore moves runs from the second group to the first.

Table 4: Exact split of the change in accuracy from G1G_{1} to G4G_{4} into the three terms of Equation 6, pooled over runs, with 95% bootstrap intervals over questions. Appendix H gives every pair of consecutive trained generations and the agent-level split.

| Lineage 1 |
| Lineage 2 |
| Δ​A A |
| +.035+.035 |
| +.031+.031 |
| Sharing |
| +.069+.069 |
| [+.032+.032, +.107+.107] |
| +.068+.068 |
| [+.032+.032, +.103+.103] |
| Use |
| +.006+.006 |
| [−.022-.022, +.033+.033] |
| −.011-.011 |
| [−.041-.041, +.019+.019] |
| Incomplete |
| −.040-.040 |
| [−.082-.082, +.002+.002] |
| −.025-.025 |
| [−.059-.059, +.013+.013] |
Equation 6 turns this into numbers (Table 4). From G1G_{1} to G4G_{4} the sharing term is +0.069+0.069 and +0.068+0.068, with intervals that exclude zero. The term for the use of shared facts is +0.006+0.006 and −0.011-0.011: three generations of RCI did not change what agents do once the facts are stated. The third term is negative because the runs that still miss a fact at G4G_{4} are a harder remainder. Pooled over runs, their accuracy is 0.159 and 0.091 below that of the runs that miss a fact at G1G_{1}. The split of Lemma 1 over questions attributes 0.154 and 0.080 of this fall to the change in the mix of questions. On their questions the single informed agent is right 0.82 and 0.81 of the time, against 0.90 and 0.88 on the questions of the incomplete runs of G1G_{1}. In the first lineage they also miss more. The share that misses two or more facts rises from 26 to 42%, and such runs are answered correctly 22 to 50% of the time, against 64 to 78% for runs that miss one (Appendix I). The net gain is small because G1G_{1} already shares in most runs and because a run with one fact missing is often still answered correctly.

The runs with every fact stated are a selected set of questions, so we compare them with the single informed agent on the same questions. The group is below the single agent by 0.03 to 0.08 in every generation, and the gap is as large at G4G_{4} (−0.063±0.019-0.063 0.019, −0.050±0.020-0.050 0.020) as at G1G_{1} (−0.054±0.020-0.054 0.020, −0.043±0.025-0.043 0.025). At the run level the integration cost is therefore positive, and RCI does not reduce it.

#### 5.3 One accuracy curve for all generations

Figure 3: Test of Hypothesis 1 at the level of the agent (58 questions with four private facts). (a) Accuracy of an agent by the number mm of private facts available to it, for m≥2m≥ 2, as a mean over questions with the two lineages pooled; the dashed curve is the untrained model when mm facts are given to the agent by the redundancy dial. (b) Share pg​(4)p_{g}(4) of agents with every fact available. (c) Observed accuracy against the accuracy predicted by Equation 7 from the model’s own pgp_{g} and one curve per lineage pooled over G1G_{1} to G4G_{4}. Bars are standard errors over questions; cells with fewer than 40 agents are not drawn.

The run-level split is coarse: a run in which every fact is stated may contain an agent that answered before reading it, and a run with a missing fact contains agents that hold that very fact. Equation 4 removes both problems by counting, for every agent, the private facts available to it before its last turn. Figure 3 and Table 5 give the result.

Table 5: Hypothesis 1 at the level of the agent (questions with four private facts). pg​(4)p_{g}(4): share of agents with every private fact available before their last turn. ag​(4)a_{g}(4): their accuracy. Predicted: Equation 7 with the model’s own pgp_{g} and the curve aa of its lineage pooled over G1G_{1} to G4G_{4} (lineage 1: a⁡(1),…,a⁡(4)=.20,.46,.72,.86a(1),,a(4)=.20,.46,.72,.86; lineage 2: .38,.49,.73,.87.38,.49,.73,.87). Intervals: bootstrap over questions, with the curve re-estimated in every resample.

| pg​(4)p_{g}(4) |
| ag​(4)a_{g}(4) |
| Observed AgA_{g} |
| Predicted |
| Obs. −- pred. |
| 95% interval |
| G1G_{1}, lineage 1 |
| .72 |
| .856 |
| .806 |
| .800 |
| +.006+.006 |
| [−.015-.015, +.031+.031] |
| G2G_{2}, lineage 1 |
| .76 |
| .845 |
| .786 |
| .809 |
| −.023-.023 |
| [−.046-.046, −.002-.002] |
| G3G_{3}, lineage 1 |
| .84 |
| .890 |
| .843 |
| .823 |
| +.019+.019 |
| [−.001-.001, +.041+.041] |
| G4G_{4}, lineage 1 |
| .91 |
| .861 |
| .835 |
| .838 |
| −.002-.002 |
| [−.031-.031, +.021+.021] |
| Stale control of G2G_{2}, lineage 1 |
| .65 |
| .756 |
| .699 |
| .787 |
| −.088-.088 |
| [−.139-.139, −.047-.047] |
| Stale control of G3G_{3}, lineage 1 |
| .67 |
| .775 |
| .700 |
| .791 |
| −.091-.091 |
| [−.128-.128, −.052-.052] |
| G2G_{2} on 669 rows, lineage 1 |
| .81 |
| .877 |
| .818 |
| .818 |
| +.000+.000 |
| [−.027-.027, +.028+.028] |
| G1G_{1}, lineage 2 |
| .67 |
| .889 |
| .825 |
| .797 |
| +.028+.028 |
| [+.001+.001, +.054+.054] |
| G2G_{2}, lineage 2 |
| .77 |
| .851 |
| .796 |
| .824 |
| −.027-.027 |
| [−.050-.050, −.006-.006] |
| G3G_{3}, lineage 2 |
| .85 |
| .866 |
| .832 |
| .839 |
| −.007-.007 |
| [−.025-.025, +.011+.011] |
| G4G_{4}, lineage 2 |
| .89 |
| .877 |
| .852 |
| .846 |
| +.006+.006 |
| [−.015-.015, +.029+.029] |
| Stale control of G2G_{2}, lineage 2 |
| .64 |
| .840 |
| .780 |
| .794 |
| −.014-.014 |
| [−.062-.062, +.043+.043] |
| Stale control of G3G_{3}, lineage 2 |
| .65 |
| .793 |
| .739 |
| .794 |
| −.055-.055 |
| [−.090-.090, −.023-.023] |

#### The curve does not move.

The accuracy of an agent with all four facts available, ag​(4)a_{g}(4), is 0.856, 0.845, 0.890 and 0.861 over the four generations of the first lineage and 0.889, 0.851, 0.866 and 0.877 in the second. Paired by question on the 56 questions that reach this cell in both generations, so that the mix of questions cannot drive the comparison, G4G_{4} minus G1G_{1} is +0.000±0.020+0.000 0.020 and −0.005±0.026-0.005 0.026. Averaging over questions in place of pooling over agents changes ag​(4)a_{g}(4) by at most 0.02 in any trained model (Appendix I). With three facts available accuracy is 0.68 to 0.76 in every generation; the cells with one or two facts hold few agents (Appendix I).

#### The distribution moves.

What changes is how many agents are in the top cell: pg​(4)p_{g}(4) rises from 0.72 to 0.91 and from 0.67 to 0.89 (Figure 3b). The mean number of available facts rises from 3.63 to 3.86 and from 3.54 to 3.84 of four.

#### The prediction holds.

With one curve per lineage, Equation 7 reproduces the accuracy of the eight trained generations with errors between −0.027-0.027 and +0.028+0.028 (Table 5). By Proposition 1(iv) these errors are the signed mean differences between each generation’s curve and the common one, weighted by pgp_{g}. They are small against the range of accuracies that the curve spans, and they do not grow with the generation. When the curve is estimated on the other three generations of the lineage, it predicts the generation that was left out with errors between −0.037-0.037 and +0.043+0.043 (Appendix I). The prediction is as close for a G2G_{2} trained on a third of its rows (+0.000+0.000). The exact split of Lemma 1 at the agent level agrees. From G1G_{1} to G4G_{4} the sharing term is +0.035+0.035 and +0.049+0.049, with intervals that exclude zero, and the reasoning term is −0.006-0.006 and −0.022-0.022, with intervals that include it (Appendix H).

#### The bound.

Under Hypothesis 1, Proposition 1(i) bounds accuracy under continued RCI by a⁡(4)a(4), which is 0.864 and 0.870 in the two lineages on these questions. The single informed agent reaches 0.92 on the 58 questions, so the integration cost is δ=0.055=0.055 and 0.0490.049, with bootstrap intervals that exclude zero, and the levels are ordered as in Equation 9. The untrained group in which every agent holds every fact reaches 0.96. G4G_{4} is already within a⁡(4)−A4=0.029a(4)-A_{4}=0.029 and 0.0180.018 of the bound, and under the hypothesis further generations of the same procedure can add at most this much. Part (iii) says where the distance comes from: 9 and 11% of its agents still lack a fact, and their accuracy is lower by 0.14 or more. Its sum over these agents is 0.026 and 0.024, and it differs from the observed distance by the prediction error of G4G_{4}.

#### 5.4 Where the remaining errors are

Figure 4: (a) Per-question accuracy of the group at G4G_{4} (mean of the two lineages) against one agent that is given every fact; points are jittered. (b) The redundancy dial on the questions with four private facts, with two models that are each fitted at one holder per fact. Dotted lines: a fact read equals a fact held, with one probability qq per holder. Dashed lines: the two-step model of Equation 11, with the arrival of facts as measured and the integration rate η. Bars are standard errors over questions.

#### On questions the informed agent also fails.

Errors at G4G_{4} are concentrated: the ten worst of the 65 questions carry 67 and 68% of all errors, and four questions are answered correctly at most a quarter of the time in both lineages. On these four the single informed agent is right 19, 38, 56 and 69% of the time. Across questions, group accuracy at G4G_{4} correlates at 0.79 and 0.76 with the accuracy of the single informed agent (against 0.23 for the untrained group), and at 0.82 between the two lineages (Figure 4a, Appendix L). After RCI, the questions a group gets wrong are largely the questions its base model gets wrong with all the facts. The wrong answers are also of the same kind as before training: 62 to 78% of them are the decoy that the shared facts favour (Appendix M).

#### A fact read is worth less than a fact given.

The dial lets us compare, in the same trained model, agents that were given all four facts (c=4c=4) with agents that hold one and read the other three (c=1c=1, M=4M=4). Paired by question, the readers are below by 0.080±0.0210.080 0.021 at G1G_{1} and 0.094±0.0240.094 0.024 at G2G_{2}. Figure 3a shows a similar distance between the untrained curve for facts given and the trained curves for facts read, at three and at four facts. This is the cost of reading three facts instead of being handed them, measured within one trained model. The facts arrive scattered over three other agents’ turns, each of which also repeats the shared facts, and the agent uses them less well than a list in its own prompt.

#### The later rounds add correct answers, not facts.

After training, agents state facts in their first turn and answer from the second. Accuracy at the second turn is 0.51 to 0.76 and the final answers reach 0.76 to 0.84 (Figure 2b), although hardly any fact is added after the first round. Between the second turn and the end, 10 to 33% of agents move to the correct answer and 3 to 5% move away from it. Once agents see each other’s tentative answers, many more of them correct a wrong or missing answer than give up a right one.

#### Confidence.

Higher stated confidence goes with correct answers only after training. Untrained agents give 0.78 to wrong answers and 0.74 to right ones. Trained agents give 0.77 to 0.79 to right answers and 0.70 to 0.74 to wrong ones, and answers with confidence of at least 0.8 are right 80 to 90% of the time, against 46 to 59% for the rest (Appendix J).

#### 5.5 RCI is worth two extra copies of each fact

If RCI teaches sharing, its value should depend on how much there is to share. The redundancy dial tests this by assignment (Figure 1c, Table 6).

Table 6: Redundancy dial on HiddenBench (lineage 1, seeds 6 and 7): per-agent accuracy Ag(c)A_{g}^{(c)}, and the paired gain of trained over untrained agents. Models are trained only with one holder per fact.

| Agents holding each private fact (cc) |
| 1 |
| 2 |
| 3 |
| 4 |
| G0G_{0} |
| .229±.028 |
| .594±.043 |
| .808±.033 |
| .946±.024 |
| G1G_{1} |
| .804±.032 |
| .887±.031 |
| .894±.030 |
| .915±.026 |
| G2G_{2} |
| .779±.037 |
| .862±.031 |
| .908±.027 |
| .929±.023 |
| G1−G0G_{1}-G_{0} |
| +.575±.037+.575_{.037} |
| +.292±.041+.292_{.041} |
| +.087±.026+.087_{.026} |
| −.031±.021-.031_{.021} |
| G2−G0G_{2}-G_{0} |
| +.550±.040+.550_{.040} |
| +.267±.037+.267_{.037} |
| +.100±.024+.100_{.024} |
| −.017±.019-.017_{.019} |
For untrained agents accuracy is governed by redundancy: f⁡(c)f(c) is 0.23 with one holder per fact, 0.59 with two, 0.81 with three and 0.95 when every agent holds everything. Untrained agents hardly exchange facts, so an agent is right roughly when it was handed enough of them. Trained agents depend on redundancy far less: G1G_{1} moves from 0.80 to 0.92 across the dial.

#### Redundancy equivalent.

Trained agents with one holder per fact match untrained agents with three (G1G_{1}: −0.004±0.028-0.004 0.028; G2G_{2}: −0.029±0.027-0.029 0.027) and are well above untrained agents with two (+0.210±0.036+0.210 0.036, +0.185±0.039+0.185 0.039). The redundancy equivalent is c1∗=2.98c^_{1}=2.98 (95% interval 2.76 to 3.31) and c2∗=2.86c^_{2}=2.86 (2.61 to 3.14). In this sense one generation of RCI is worth two extra copies of every private fact.

#### Nothing to share, nothing gained.

The gain of G1G_{1} over the untrained group falls from +0.575+0.575 at one holder to +0.292+0.292, +0.087+0.087 and −0.031±0.021-0.031 0.021 at four, and that of G2G_{2} from +0.550+0.550 to −0.017±0.019-0.017 0.019. Where every agent already holds every fact, RCI adds nothing, which is the further prediction of the sharing-only reading in Section 3. This is the interventional counterpart of Section 5.3: with the number of held facts assigned by the experimenter, training still leaves the accuracy at full information where it was.

Table 7: The model of Equation 11 on the 58 questions with four private facts (lineage 1, seeds 6 and 7). Each model has one parameter, fitted at c=1c=1 (italic); the other model cells are predictions. Reading equals holding: a missing fact is usable with probability 1−(1−q)c1-(1-q)^{c}, with one probability qq per holder for arrival and use together. Transmission and integration: the arrival of facts is taken as measured, and an arrived fact is used with probability η. f=(.235,.610,.823,.957)f=(.235,.610,.823,.957).

| Agents holding each private fact (cc) |
| 1 |
| 2 |
| 3 |
| 4 |
| G1G_{1}, data |
| .828±.031 |
| .912±.026 |
| .916±.025 |
| .925±.024 |
| G1G_{1}, reading equals holding (q=.73q=.73) |
| .828 |
| .936 |
| .954 |
| .957 |
| G1G_{1}, transmission and integration (η=.84=.84) |
| .828 |
| .901 |
| .932 |
| .957 |
| G2G_{2}, data |
| .795±.036 |
| .875±.030 |
| .927±.023 |
| .944±.018 |
| G2G_{2}, reading equals holding (q=.67q=.67) |
| .795 |
| .927 |
| .952 |
| .957 |
| G2G_{2}, transmission and integration (η=.75=.75) |
| .795 |
| .875 |
| .921 |
| .957 |

#### Transmission and integration.

The model of Section 3 separates the two steps between a fact held by one agent and a correct answer by another. The first step is measured. With one holder per fact, a fact that an agent lacks is written by another agent, word for word and in time, with probability 0.88 at G1G_{1} and 0.90 at G2G_{2} (0.95 and 0.97 with the tolerant criterion). If a fact read were as good as a fact held, the facts that arrive would put G1G_{1} at 0.897 and G2G_{2} at 0.907; the two generations are at 0.828 and 0.795. Fitting the one free parameter at c=1c=1 gives η=0.84=0.84 (95% interval 0.75 to 0.94) for G1G_{1} and η=0.75=0.75 (0.65 to 0.87) for G2G_{2}: in the model, an arrived fact is used about four times in five. With η fixed, and with the arrival of facts as measured at each level, the model predicts accuracy at two and three holders per fact, to which it was not fitted. It gives 0.901 and 0.932 against the observed 0.912 and 0.916 for G1G_{1}, and 0.875 and 0.921 against 0.875 and 0.927 for G2G_{2} (Table 7). All four errors are within 0.02.

A model without the integration step, in which one probability qq per holder stands for arrival and use together, fits q=0.73q=0.73 and 0.670.67 at c=1c=1 and is too high at two and three holders by 0.02 to 0.05 (Figure 4b). Proposition 2(iii) and (iv) say what this model should show if the two-step model with independent arrival is right. Its fitted qq should equal the product of the arrival rate and the integration rate, and its predictions at intermediate cc should lie above those of the two-step model. The data agree on both counts. The fitted qq, 0.73 and 0.67, is close to the product of the two rates, 0.74 and 0.68. Its predictions at two and three holders exceed those of the two-step model and all four observed accuracies. The model without integration overstates the gain from one holder to two and from one holder to three. Redundancy raises the chance that a fact arrives (to 0.96 and 0.97 with two and three holders) and does nothing for the reader. A model of RCI on these tasks thus has two parameters: an arrival rate that training raises from 0.02 to about 0.9, and an integration rate of about 0.8 that shows no trend over generations (Appendix N).

The model also prices what perfect sharing could still add. With one holder per fact, G1G_{1} and G2G_{2} are 0.13 and 0.16 below f⁡(4)f(4), the accuracy of a group in which every agent is handed every fact (Table 7). The model splits this distance into two parts. With one holder per fact and every fact arriving, it puts accuracy at 𝔼​f​(1+Bin⁡(3,η))=0.89{E}f(1+Bin(3,))=0.89 for G1G_{1} and 0.840.84 for G2G_{2}, the equivalent of 3.5 and 3.1 holders per fact for the untrained group, against 3.0 and 2.9 as measured. Facts that do not arrive thus account for 0.058 and 0.046 of the distance. The remaining 0.071 and 0.115 is integration, which no amount of sharing closes.

#### 5.6 Recursion needs the group’s latest output

A further generation could help simply because it is more training. The control separates this from recursion: same parent, same number of steps, same operator, but turns sampled from the untrained model. Table 8 reports the difference between each generation and its control.

Table 8: Own output against stale output: the generation trained on its parent’s turns minus the control trained from the same parent on the untrained model’s turns, paired by question. Rows name the task set (HB: HiddenBench; SB: held-out SplitBench) and the generation that is compared with its control.

| Lineage 1 |
| Lineage 2 |
| Accuracy |
| Shared |
| Accuracy |
| Shared |
| HB, G2G_{2} |
| +.074±.024+.074_{.024} |
| +.119±.046+.119_{.046} |
| +.017±.026+.017_{.026} |
| +.154±.038+.154_{.038} |
| HB, G3G_{3} |
| +.136±.022+.136_{.022} |
| +.212±.035+.212_{.035} |
| +.099±.019+.099_{.019} |
| +.223±.035+.223_{.035} |
| SB, G2G_{2} |
| +.137±.037+.137_{.037} |
| +.145±.034+.145_{.034} |
| −.030±.042-.030_{.042} |
| +.081±.029+.081_{.029} |
| SB, G3G_{3} |
| +.169±.044+.169_{.044} |
| +.137±.034+.137_{.034} |
| +.085±.036+.085_{.036} |
| +.081±.032+.081_{.032} |

#### Sharing regresses.

At the third generation the result is clear in both lineages and on both task sets. On HiddenBench G3G_{3} is above its control by +0.136±0.022+0.136 0.022 and +0.099±0.019+0.099 0.019 in accuracy and by +0.21+0.21 and +0.22+0.22 in sharing. The control does not merely fail to improve: it falls below its own parent G2G_{2}, by 0.072±0.0190.072 0.019 and 0.061±0.0200.061 0.020 in accuracy, and its sharing drops from 0.68 and 0.70 to 0.58 and 0.56, about where G1G_{1} was. Training a model that has learned to share on what the untrained model wrote pulls it back toward the untrained model.

#### Reasoning regresses too.

In the stale controls the curve itself moves (Table 5, Figure 3c). Their distribution of available facts predicts an accuracy of 0.79. Three of the four controls are well below it, by 0.0880.088, 0.0910.091 and 0.0550.055, with intervals that exclude zero, and the fourth by 0.0140.014. Agents of the control of G3G_{3} that have every fact available are right 0.775 and 0.793 of the time, against 0.890 and 0.866 for G3G_{3} itself (paired: +0.116±0.025+0.116 0.025, +0.058±0.025+0.058 0.025). Of the gap between G3G_{3} and its control on these questions, the difference in available facts explains 0.03 of 0.14 in the first lineage and 0.04 of 0.09 in the second. In the terms of the model, the integration rate η is 0.74 to 0.87 in the eight trained generations and 0.61, 0.61 and 0.70 in these three controls (Appendix N). Stale training therefore costs more than the sharing it undoes: it also lowers what agents do with shared facts.

The controls differ from the generations in three observable ways. Their training rows are first turns of the untrained model that passed the check, and these are longer than the trained generations’ turns (Table 1). Their training loss ends higher (Table 1, Appendix T). And their agents write more in later rounds and agree on a wrong answer more often: in 10 to 13% of runs in three of the four controls, against 4 to 6% for the generations they are compared with.

#### The cost grows with depth.

At the second generation sharing is already better with own output (+0.12±0.05+0.12 0.05, +0.15±0.04+0.15 0.04), and the accuracy difference is +0.074±0.024+0.074 0.024 in the first lineage and +0.017±0.026+0.017 0.026 in the second. One generation later it is +0.136+0.136 and +0.099+0.099. The agent-level analysis locates the difference between the lineages at the second generation: the control of the first lineage is 0.088 below the accuracy that its available facts predict, and the control of the second 0.014.

#### Row count.

The control has fewer rows than the generation it is compared with, and matching the row count leaves the difference in place. A G2G_{2} trained on a random 669 of its rows is +0.108±0.027+0.108 0.027 above the control with 669 rows on HiddenBench, and it is not below the G2G_{2} trained on all rows (matched minus full: +0.034±0.017+0.034 0.017; Appendix Q).

#### 5.7 Held-out tasks from the training distribution

On the 31 held-out SplitBench tasks (Appendix C) accuracy rises from 0.26 to 0.80 and 0.74 at G1G_{1} and to 0.86 and 0.82 at G4G_{4}. Here sharing is nearly complete after one generation (0.95 and 0.86 at G1G_{1}, 0.98 at G4G_{4}): the tasks are written in the style the model trained on, and it quotes their facts readily. The gradual rise of Figure 1a is thus a property of transfer to tasks written by others. Even with sharing at 0.97 or above, accuracy at G3G_{3} and G4G_{4} stays at 0.80 to 0.87, although these tasks were admitted because independent agents with every fact agree on them (0.92 of such agents give the agreed answer). Almost all errors that remain on this set are made with every fact stated (Appendix R).

### 6 Discussion

#### A two-factor account.

The results fit a simple account of RCI on hidden-profile tasks. Group accuracy is ∑mpg​(m)​ag​(m)_{m}p_{g}(m)a_{g}(m). RCI acts on pgp_{g}: in each generation more agents have every fact in front of them, because more first turns state their author’s facts, which is exactly what the protocol check rewards. The curve aga_{g} is how the model reasons with what it reads in a discussion, and training does not raise it: an agent with every fact available is as accurate after four generations as after one. Three measurements agree on this: the conditional accuracy αg_{g} of runs with every fact stated, the agent-level accuracy ag​(4)a_{g}(4), and the dial at c=4c=4, where the number of facts is assigned.

#### The bound in numbers.

On the questions with four private facts the levels of Equation 9 are, for the two lineages at G4G_{4}: A4=0.835,0.852≤a⁡(4)=0.86,0.87≤π=0.92A_{4}=0.835,0.852≤ a(4)=0.86,0.87≤=0.92. The group has closed 0.63 and 0.64 of the 0.65 and 0.66 that separate the untrained group (0.21) from the ceiling of sharing, and none of the 0.055 and 0.049 that separate this ceiling from the single informed agent.

#### Why the plateau comes early.

Equation 8 splits the gain of a generation into two parts. The first is the change in the share of agents that have at least mm facts, times the increment of the curve at mm, summed over the thresholds. The second is the change in the prediction error. The first generation already brings pg​(4)p_{g}(4) to about 0.7 and leaves most other agents one fact short, where accuracy is still about 0.72. From G1G_{1} to G4G_{4} the share of agents in the top cell rises by about 0.2. The curve is about 0.14 higher there, so this is worth 0.2×0.14≈0.030.2× 0.14 0.03. The lower thresholds add 0.01 to 0.02, for a predicted gain of 0.038 and 0.049. The observed gain on these questions is 0.029 and 0.027, and the difference is the change in the prediction error from G1G_{1} to G4G_{4} (Table 5). The plateau after G1G_{1} is thus what the curve predicts from the measured change in sharing.

#### What recursion is for.

If the first generation gets most of the accuracy, later generations still do three things. They raise sharing on tasks written by others, where it transfers gradually. They cut the tokens of a discussion by half or more. And they keep the model on its own distribution: the stale control shows that this is not a formality, since continuing on turns of the untrained model is worse than not continuing.

#### The two failures of human groups.

The account matches what is known about people. Human groups fail hidden profiles first because unique facts are not pooled, and second because members who do receive them weigh them by the option they already prefer (Stasser and Titus, 1985; Greitemeyer and Schulz-Hardt, 2003). RCI largely removes the first failure. Most of the errors that remain are of the second kind. Of the wrong answers of trained agents, 62 to 78% are the decoy that the shared facts favour, and at G4G_{4} two thirds of the wrong answers (68 and 65%) come from agents that have every private fact available. Training on verified turns thus repairs the group-level cause of the hidden-profile failure and exposes the individual-level one.

#### A lesson for recursive self-improvement.

The loop of RCI improves what its check can see. The check verifies that facts are stated, and the stating of facts is what compounds over four generations. The use of facts, which the check does not see, does not compound: with every fact in front of it, a trained agent is no more accurate than the base model. The gain is therefore bounded by the selection signal and not by the number of rounds, and two independent lineages arrive at nearly the same ceiling (0.864 and 0.870).

#### How to raise the ceiling.

Whatever raises the group above this ceiling has to act on the curve aa: a change in the distribution pgp_{g} alone cannot. Three levers follow from the account. A base model that reasons better with full information raises π. A way of presenting shared facts that makes a fact read as usable as a fact held raises the integration rate η toward one and closes the distance between a fact read and a fact given. This lever has support: Babu et al. (2026) report that controlling communication at inference time brings groups to the level of their full-information condition on most of the models they test. And a training signal that verifies the use of facts, and not only their statement, would let recursion act on reasoning as it now acts on sharing.

### 7 Related Work

#### Hidden profiles.

The paradigm comes from social psychology (Stasser and Titus, 1985), where a meta-analysis finds that groups mention common information far more than unique information and solve hidden profiles much less often than groups with full information (Lu et al., 2012). Later work separates the pooling of information from its evaluation. Individuals who read a complete exchange of the facts still mostly miss the correct option, because they evaluate the facts in line with their initial preference (Greitemeyer and Schulz-Hardt, 2003). Learning the other members’ preferences at the start of a discussion also lowers the attention paid to the facts exchanged (Mojzisch and Schulz-Hardt, 2010). Our sharing and reasoning factors are the counterparts of these two stages. The turn check of RCI has a counterpart for each as well: it demands every private fact, and it demands a first turn without a stance, so that facts are exchanged before preferences are. Li et al. (2026) bring the paradigm to language-model groups with HiddenBench and document the failure across fifteen models. Babu et al. (2026) address it by controlling communication at inference time, and compare the result with a full-information condition to separate access to evidence from the ability to integrate it. We study what training changes, and find that once training has repaired the pooling, an integration cost remains. The redundancy dial brings to language-model groups the manipulation of how many members hold an item. The arrival step of our model has the form of the information sampling model that Stasser and Titus proposed for human groups, in which an item known to several members enters the discussion when at least one of them mentions it (Reimer et al., 2010).

#### Groups and their baselines.

Multi-agent debate improves on the answers of a single agent (Du et al., 2024). He et al. (2026) argue that a plain vote over independent answers explains most of such gains, and they grade a group against equally costly independent agents. Our single informed agent serves a related purpose for a narrower question: it tells how much of a group’s error is left once communication has succeeded.

#### Learning from a group’s own output.

Besides He et al. (2026), several recent works let a system of agents improve from the product of its own interaction. Some change the weights. Zhuang (2025) has a heterogeneous population of models verify one another’s solutions and internalise the validated ones through parameter updates. Feng et al. (2026) alternate collaboration among models with distillation of the collaborative outputs into each of them. Lee et al. (2026) alternate the optimisation of multi-agent workflows with fine-tuning on the trajectories these generate, and Luo et al. (2026) distil multi-agent debate into a single agent. Others leave the weights fixed and improve the organisation of the team from its experience (Hao et al., 2026; Pappu et al., 2026). Single-model self-training on unlabeled data has a longer history (Huang et al., 2023). These works report that the next system is better. He et al. (2026) go one step further for RCI and show that the gain belongs to the group: a trained member is no more accurate alone, and in one lineage the share of first turns that cover every private fact triples. We measure both factors inside the discussion over four generations, link them to accuracy through an exact decomposition, and derive from it where the gain stops.

#### Recursive self-improvement and recursive training.

Recursive self-improvement has mostly been studied for single systems. Zelikman et al. (2024) have a scaffolding program improve itself while the language model stays fixed, and Zhang et al. (2026) have a coding agent modify its own code and validate each change on benchmarks. Closer to RCI, Subramaniam et al. (2025) fine-tune a society of models on data from their own multi-agent interaction, and report that it keeps improving over more rounds than single-agent self-improvement does. Chen et al. (2026) audit the evaluation evidence behind recursive self-improvement claims and find that reruns of the full loop are rare and that few studies compare an earlier and a later procedure from identical starting points at a matched budget. Our design supplies both kinds of evidence for RCI. The chain is run twice in independent lineages, and the stale-output control holds the parent and the number of training steps fixed and swaps the group that writes the training turns.

Training on generated data can also degrade a model over generations (Shumailov et al., 2024). In our chain a protocol check filters the data, and accuracy does not decline from the first generation to the fourth. The stale-output control shows a different sensitivity to the source of the data: output of an earlier, weaker model undoes part of what was learned and lowers accuracy at full information.

### 8 Conclusion

Recursive collective intelligence takes a group of 4B agents from 0.21 to 0.80 on hidden-profile tasks in one generation, without labels and with adapters on one consumer GPU. Further generations keep improving how reliably private facts are stated, reduce the tokens spent, and add little accuracy. Writing accuracy as a sum over the facts available to an agent shows why: RCI moves agents toward having every fact, and leaves untouched how well they answer once they have them. As long as that holds, this accuracy, 0.86 to 0.87 on HiddenBench, is the ceiling of the procedure. It lies below the 0.92 of one agent that is handed the facts, because a fact read in a discussion is worth less than a fact given: in our model it is used about four times in five. RCI buys what handing every fact to two more members would buy, and it must be fed with the group’s current behaviour, since stale output costs both sharing and reasoning. For practitioners this suggests a division of labour: RCI for the communication failure, and a stronger base model, a better presentation of shared facts, or a training signal that verifies their use for what remains.

### Ethical Considerations

The work uses public benchmark tasks and tasks generated by a language model; no human subjects or personal data are involved. All experiments ran on one consumer GPU, about 2.5 hours per generation. Training agents to disclose every fact they hold is desirable on cooperative tasks such as these. In settings where an agent holds information that it should not disclose, the same behaviour would be a risk, and RCI-style training should not be applied there without a check that distinguishes the two.
