# 原文存档｜Certified Selective Automation of LLM Agent Evaluation

> 来源：arXiv:2609.34320v1（cs.AI）　｜　日期：2026-09-28
> 原文链接：https://arxiv.org/abs/2609.34320
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Evaluating LLM agents still ends with a human reading trajectories, because automatic judges carry no guarantee on how often they are wrong. We ask the operational question: what fraction of agent evaluation can a judge take over, with a certificate that the error rate among auto-decided trajectories stays below a budget
α
\alpha
? Agent corpora resist the standard answer: many agents attempt the same tasks, so trajectories arrive in correlated clusters, and the i.i.d. certificates of existing selective-judging methods can overstate what is safe: a naive certificate can claim
98\%
automation while its realized error exceeds the budget in
17.5\%
of task resamples. We introduce a task-level bootstrap certificate that is valid in every regime we test while matching the naive certificate’s coverage; finite-sample cluster-valid alternatives certify nothing at realistic task counts. Under this certificate, a 4B logprob judge trained with SFT and reject-weighted GRPO certifies
of evaluation on tool-use and web corpora at
α
=
\alpha{=}0.1
, the only judge, among strongly elicited frontier models, certifying on both headline corpora. Certified coverage is predictable before training from base rate and discrimination alone (leave-one-corpus-out
R
=
R^{2}{=}0.96
). Finally, the certificate doubles as a self-training filter: pseudo-labels harvested inside certified regions have contamination bounded by
α
\alpha
by construction (realized
across six harvests), letting a judge enter an unseen domain at in-domain strength with zero target training labels.

1 Introduction
Whether an LLM agent actually completed its task is still, in practice, a question answered by a person: programmatic checkers mislabel outcomes on live websites (Lù et al., 2025; Xue et al., 2025), so benchmark authors fall back on expert annotation of full trajectories, at minutes per trajectory. LLM judges promise to absorb this work, and a growing line of research measures how well they agree with humans (Zhuge et al., 2024; Pan et al., 2024). Agreement, however, is not what a team deciding whether to turn the judge on needs to know. They need to know how much of the queue the judge can take over before its mistakes exceed what they can tolerate, and that number has to hold on the next batch, not just the last.
We study this question as a certification problem: given a judge, an error budget
α
\alpha
, and a confidence level
−
δ
1-\delta
, find the largest fraction of trajectories that can be auto-decided (rejected as failures or released as successes) such that with probability
−
δ
1-\delta
the error rate among auto-decided trajectories is at most
α
\alpha
. This certified coverage is the fraction of human evaluation work provably removed (Figure 1). Certifying a fixed decision rule at a risk level is well-trodden ground (Bates et al., 2021; Angelopoulos et al., 2025), recently applied to LLM judges of chatbot responses (Jung et al., 2025; Badshah et al., 2026). Agent evaluation breaks the key assumption all of it rests on.
The break is structural. Agent corpora are built by running many agents, or many rollouts, against the same tasks: five attempts at the same booking flow succeed or fail together, because difficulty lives mostly in the task. Trajectories therefore arrive in correlated clusters, violating the exchangeability that i.i.d. certificates assume. The violation is not cosmetic. On our most heavily clustered corpus (intra-task correlation
ρ
=
\rho=0.80
), the standard i.i.d. certificate happily certifies
98\%
automation; a task-resampling audit shows its realized error exceeding the budget in
17.5\%
of resamples, against a promised
5\%
(Section 3). The textbook fixes fail in the opposite direction: a design-effect correction and the finite-sample cluster-valid constructions (one trajectory per task, task-level Learn-then-Test) certify essentially nothing at realistic task counts (Section 4). Between an invalid certificate and a vacuous one, neither is usable.
Our first contribution is a certificate that is both valid and usable: TaskBoot, a task-level bootstrap test applied over a pre-declared threshold grid with Bonferroni accounting. In a synthetic study with known ground truth it violates its guarantee in at most
1\%
of trials, within budget, down to 20 task clusters, while matching the naive certificate’s coverage almost exactly; on real corpora it certifies
where every finite-sample cluster-valid alternative certifies
. All certificates in this paper, including those of the frontier judges we compare against, are computed by this one procedure with thresholds calibrated on held-out tasks and audited out-of-sample.
With the certificate fixed, the judge becomes the object of study, and three findings emerge. First, a 4B logprob judge, fine-tuned then trained with a reject-weighted GRPO objective, certifies
on tool-use and
on web at
α
=
\alpha{=}0.1
, and is the only judge among strongly elicited frontier models that certifies on both headline corpora; the one frontier configuration that beats it costs roughly
×
100\times
more per decision, and no monotone recalibration can rescue the others, because the certificate depends on scores only through their ranks (Section 5). Second, certified coverage is predictable before any training: a two-parameter relation on base rate and base discrimination explains held-out coverage with leave-one-corpus-out
R
=
R^{2}=0.96
, and three gates predict when reinforcement learning adds coverage over supervised fine-tuning (Section 6). Third, the certificate does double duty as a self-training filter: pseudo-labels harvested inside certified regions have contamination bounded by
α
\alpha
by construction (realized
across six harvests), letting a judge enter an unseen domain with zero target-domain training labels at in-domain strength, and lifting our largest tool-use corpus beyond its best supervised judge (Section 7).
Figure 1: Certified selective automation, on one corpus. (a) A calibrated threshold auto-rejects low-scoring trajectories; the certificate bounds the error rate among auto-decided trajectories. (b) Attempts at one task are correlated: resample tasks, not trajectories.
The empirical scope is seven corpora: tool-use, terminal, three web corpora (including 1,302 expert-annotated trajectories from five live benchmarks), and code repair. The protocol is pre-registered: task-level splits fixed by one seed, hyperparameters selected on calibration data only, one test read per configuration. Corpora where certification fails stay in the main text: judges are blind where ground truth never appears in the trajectory, saturated corpora leave RL nothing to add, and thirteen test tasks cannot support a certificate at all.
2 Related work
Judging agent trajectories.
That automatic evaluation of agents is unreliable is well documented: rule-based evaluators under-report success on live websites, LLM judges over-report it (Lù et al., 2025; Xue et al., 2025). Remedies train or prompt better evaluators (trajectory judges (Pan et al., 2024), agentic judges (Zhuge et al., 2024), process reward models (Chae et al., 2025)) and report agreement with human labels. We take the step none of these take: attaching a statistical guarantee to the judge’s deployment, so that “how good is the judge” becomes “how much work can it provably absorb.” Lù et al. (2025) supplies one of our corpora.
Selective prediction with guarantees.
The machinery for risk-controlled selective decisions is mature: selective classification (Geifman and El-Yaniv, 2017), risk-controlling prediction sets (Bates et al., 2021), Learn-then-Test (Angelopoulos et al., 2025), conformal risk control (Angelopoulos et al., 2024). Two recent papers instantiate it for LLM judges: Jung et al. (2025) certify human-agreement of a selective judge of chatbot responses, and Badshah et al. (2026) wrap a pairwise judge in conformal risk control. Both assume exchangeable instances, and Section 4 shows that assumption is load-bearing: the i.i.d. certificate becomes anti-conservative exactly in the multi-rollout regime modern agent evaluation uses. Cluster-aware conformal methods exist for hierarchical data (Dunn et al., 2023; Barber et al., 2023), but their finite-sample constructions collapse to zero coverage at realistic task counts; the working point between invalid and vacuous is, to our knowledge, unoccupied. Prediction-powered evaluation (Boyeau et al., 2024) certifies aggregate metrics from judge labels plus few human labels; we certify per-trajectory decisions, a different estimand.
Training judges, and judges that train themselves.
RL is now standard for improving judge accuracy (Whitehouse et al., 2026; Xu et al., 2026; Wang et al., 2024), with GRPO (Shao et al., 2024) the common optimizer; our GRPO stage differs in objective, not machinery: an asymmetric reward aimed at certified coverage, whose direction we ablate. Self-improving models (Yuan et al., 2024; Wu et al., 2025; Zhang et al., 2026; Zhao et al., 2026) gate their own training data with heuristics, and the failure mode is documented: pseudo-label accuracy in R-Zero decays from
79\%
to
63\%
over iterations (Huang et al., 2026). Conformal filters appear in classical semi-supervised learning (Lienen et al., 2023; Tanha et al., 2022) and in one-shot auto-labeling with FDR control (Huang et al., 2025), but no prior system closes the loop in which a deployment certificate gates harvesting, training, and re-certification; Section 7 builds that loop and measures where its guarantee ends. Finally, fine-tuned small judges are known to match large ones in-domain (Kim et al., 2024; Zhu et al., 2025) and frontier logprobs to be miscalibrated after RLHF (Tian et al., 2023; Kadavath et al., 2022); our frontier comparison sharpens both observations with the certificate as the yardstick, and Proposition 1 shows recalibration cannot change the verdict.
3 Certified selective automation, and why clustering breaks it
Setup.
A corpus is a set of trajectories
x
g

j
x_{gj}
, where
g
∈
{
…
G
}
g\in\{1,\dots,G\}
indexes tasks and
j
∈
{
…
m
g
}
j\in\{1,\dots,m_{g}\}
indexes attempts at task
g
g
by different agents or rollouts. Each trajectory carries a binary outcome
y
g

j
∈
{
}
y_{gj}\in\{0,1\}
: the agent truly completed the task), obtained from expert annotation or a trusted oracle. A judge maps a trajectory to a score
s
⁡
x
∈
[
]
s(x)\in[0,1]
, its estimate of
Pr
⁡
y
=
|
x
\Pr(y{=}1\,|\,x)
. A selective automation rule is a pair of thresholds
θ
rej
θ
rel
(\theta_{\mathrm{rej}},\theta_{\mathrm{rel}})
: trajectories with
s
⁡
x
≤
θ
rej
s(x)\leq\theta_{\mathrm{rej}}
are auto-rejected, those with
s
⁡
x
≥
θ
rel
s(x)\geq\theta_{\mathrm{rel}}
are auto-released, and the rest go to a human. The two automated decisions carry different risks and are certified separately:

err
rej

θ
\displaystyle\mathrm{err}_{\mathrm{rej}}(\theta)

=
Pr
⁡
y
=
|
s
⁡
x
≤
θ
\displaystyle=\Pr\!\big(y{=}1\,\big|\,s(x)\leq\theta\big),

err
rel

θ
\displaystyle\mathrm{err}_{\mathrm{rel}}(\theta)

=
Pr
⁡
y
=
|
s
⁡
x
≥
θ
\displaystyle=\Pr\!\big(y{=}0\,\big|\,s(x)\geq\theta\big),

i.e., the rate of discarded successes on the reject side and of failures shipped as successes on the release side. For a side with error functional
err
\mathrm{err}
and coverage
cov
⁡
θ
=
Pr
⁡
auto-decided at

θ
\mathrm{cov}(\theta)=\Pr(\text{auto-decided at }\theta)
, the object we report is

cov
⋆

α
δ
=
max
θ
^
\displaystyle\mathrm{cov}^{\star}(\alpha,\delta)\;=\;\max_{\hat{\theta}}\;
cov
⁡
θ
^
\displaystyle\mathrm{cov}(\hat{\theta})

s.t.

Pr
⁡
err
⁡
θ
^
>
α
\displaystyle\text{s.t.}\;\;\Pr\big(\mathrm{err}(\hat{\theta})>\alpha\big)

≤
δ
\displaystyle\leq\delta,

with the probability taken under the full selection procedure: the largest certifiable fraction of evaluation work removed at error budget
α
\alpha
with confidence
−
δ
1-\delta
. Throughout,
δ
=
\delta=0.05
and
α
∈
{
}
\alpha\in\{0.1,0.2\}
; the reject side is the main object because it is where our corpora admit non-trivial certificates, and the release side is reported where it is non-zero.
Figure 2: Overview. One certificate fixes the deployment operating point (§4), is predictable from corpus structure before training (§6), and gates a self-training loop whose contamination is bounded by the same
α
\alpha
(§7).
Corpora and protocol.
We build seven corpora spanning the domains agents are actually evaluated on (Table 1; details in Appendix F): tool-use dialogues (Tool, from
τ
\tau^{2}
-bench), terminal sessions (Term), three web corpora, Web-A (1,302 expert-annotated trajectories over five live web benchmarks) and two MiniWoB++ corpora with weak and frontier agents, and two code-repair corpora. Every corpus is split by task into SFT/RL/CAL/TEST with one declared seed; every selected hyperparameter uses CAL only, and TEST is read once per configuration. Trajectories are rendered as text with no reward or oracle signal included: the judge must infer the outcome from what the agent saw and did.
Table 1: Corpora.
n
n
: test trajectories;
G
G
: test tasks;
π
\pi
: success rate;
ρ
\rho
: intra-task correlation of outcomes;
DEFF
=
+
m
~
−

ρ
\mathrm{DEFF}=1+(\tilde{m}-1)\rho
with
m
~
\tilde{m}
the size-weighted mean cluster size;
n
eff
=
n
/
DEFF
n_{\mathrm{eff}}=n/\mathrm{DEFF}
corpus
domain
n
n
G
G
π
\pi
ρ
\rho
DEFF
n
eff
n_{\mathrm{eff}}
Tool (
τ
\tau^{2}
tool-use dialogues
Term
terminal sessions
Web-A (ARB)
live web, expert labels
Web-M
MiniWoB++, 4B agents
Web-F
MiniWoB++, frontier agents
Code-O
code repair (OpenHands)
Code-S
code repair (multilingual)
Clustering is large, and it breaks the i.i.d. certificate.
Outcomes within a task are strongly correlated:
ρ
\rho
ranges from
to
on our corpora, and design effects reach
: each terminal task carries the information of roughly two independent trajectories, not forty. The standard certificate ignores this: the construction shared by Jung et al. (2025) and Badshah et al. (2026) instantiates here as certifying
θ
\theta
whenever the Clopper–Pearson upper bound at level
δ
/
|
Θ
|
\delta/|\Theta|
on the auto-decided error, computed as if trajectories were independent, is at most
α
\alpha
. We audited it by resampling tasks and recomputing the realized error at its selected threshold. On Web-M (
ρ
=
\rho=0.80
G
=
G=32
, eight rollouts per task; the pass@
k
k
evaluation pattern) it selects a threshold covering
98\%
of trajectories at
α
=
\alpha=0.2
, and its realized error exceeds the budget in
17.5\%
of task resamples, three and a half times the promised
δ
=
\delta=5\%
6.9\%
at
α
=
\alpha=0.1
). On mildly clustered corpora the audit passes (

≤
\leq 3.2\%
; Appendix D): the failure is precisely the high-
ρ
\rho
, few-task, many-rollout regime that modern agent evaluation produces, and a usable certificate has to survive it.
4 TaskBoot: a task-level bootstrap certificate
The certificate must respect two constraints that pull in opposite directions: validity under task clustering, and non-vacuity at
G
∈
[
]
G\in[10,100]
tasks, which is what real corpora provide. TaskBoot resolves the tension by testing each candidate threshold against the task-resampling distribution of its own error.
Procedure.
Fix a side (say reject), a pre-declared grid
Θ
\Theta
of
|
Θ
|
=
|\Theta|=40
score quantiles, and calibration data
{
s
g

j
y
g

j
}
\{(s_{gj},y_{gj})\}
grouped into
G
G
tasks. For a threshold
θ
\theta
, let

err
^
b
θ
=
∑
g
∈
ℬ
b
k
g

θ
∑
g
∈
ℬ
b
n
g

θ
b
=
…
B
\widehat{\mathrm{err}}^{(b)}(\theta)\;=\;\frac{\sum_{g\in\mathcal{B}_{b}}\,k_{g}(\theta)}{\sum_{g\in\mathcal{B}_{b}}\,n_{g}(\theta)},\qquad b=1,\dots,B,

where
ℬ
b
\mathcal{B}_{b}
is a multiset of
G
G
tasks drawn with replacement,
n
g

θ
=
#
⁡
{
j
:
s
g

j
≤
θ
}
n_{g}(\theta)=\#\{j:s_{gj}\leq\theta\}
and
k
g
θ
=
#
{
j
:
s
g

j
≤
θ
y
g

j
=
}
k_{g}(\theta)=\#\{j:s_{gj}\leq\theta,\,y_{gj}=1\}
are the per-task covered and erroneous counts. Threshold
θ
\theta
is certified if the upper
−
δ
/
|
Θ
|
\big(1-\delta/|\Theta|\big)
empirical quantile of
{
err
^
b

θ
}
b
=
B
\{\widehat{\mathrm{err}}^{(b)}(\theta)\}_{b=1}^{B}
is at most
α
\alpha
; the procedure returns the certified threshold of maximal coverage (Algorithm 1), with
δ
/
|
Θ
|
\delta/|\Theta|
a Bonferroni correction over the grid. This is an approximation, not a finite-sample theorem: the bootstrap quantile consistently estimates the clustered error ratio’s sampling distribution as
G
G
grows (Field and Welsh, 2007), and the question that matters (does the approximation already hold at the
G
G
we have?) we answer by simulation with known ground truth and by out-of-sample audits on every real corpus.
Algorithm 1 TaskBoot (one side; reject shown)
1: task-grouped calibration scores
{
s
g

j
y
g

j
}
\{s_{gj},y_{gj}\}
;
α
\alpha
δ
\delta
|
Θ
|
|\Theta|
B
B
2:
Θ
←

\Theta\leftarrow
empirical score quantiles at levels
linspace
⁡
|
Θ
|
\mathrm{linspace}(0.02,0.98,|\Theta|)
3: for
θ
∈
Θ
\theta\in\Theta
do
4:   compute per-task counts
n
g

θ
k
g

θ
n_{g}(\theta),k_{g}(\theta)
5:   for
b
=
…
B
b=1,\dots,B
do
6:    draw
G
G
tasks with replacement; compute
err
^
b

θ
\widehat{\mathrm{err}}^{(b)}(\theta)
by Eq. (3)
7:   end for
8:
q
⁡
θ
←

q(\theta)\leftarrow
empirical
−
δ
/
|
Θ
|
\big(1-\delta/|\Theta|\big)
-quantile of
{
err
^
b

θ
}
\{\widehat{\mathrm{err}}^{(b)}(\theta)\}
9: end for
10: return
θ
^
=
arg
max
{
cov
θ
:
θ
∈
Θ
q
θ
≤
α
}
\hat{\theta}=\arg\max\{\mathrm{cov}(\theta):\theta\in\Theta,\;q(\theta)\leq\alpha\}
⊳
\triangleright
∅
⇒

\emptyset\Rightarrow
certify nothing
Figure 3: TaskBoot in one picture: a pre-declared quantile grid (a), a task-resampled test of each threshold’s selective error (b), max-coverage selection with calibrate-on-CAL / audit-on-TEST deployment (c).
Validity with known ground truth.
We simulate clustered judge scores from a task-effect model: task effects
u
g
∼
𝒩
⁡
τ
u_{g}\sim\mathcal{N}(0,\tau^{2})
induce label correlation
ρ
∈
{
}
\rho\in\{0.1,0.5,0.8\}
at
G
∈
{
}
G\in\{20,50,100,500\}
tasks; each procedure selects a threshold on a simulated calibration draw, and we measure that threshold’s true selective error on a fresh population of
×
1.5\times 10^{5}
trajectories, 300 trials per cell (full protocol and grid in Appendix B). TaskBoot violates its guarantee in at most
1\%
of trials in every cell, including
G
=
G{=}20
, while matching naive Clopper–Pearson’s coverage to within a point. The finite-sample cluster-valid alternatives are valid and useless: one trajectory per task, or a Hoeffding bound on task-mean losses, certifies zero coverage until
G
G
reaches the hundreds, and the design-effect correction
n
↦
n
/
DEFF
n\mapsto n/\mathrm{DEFF}
(Kish, 1965) is similarly blunt at high
ρ
\rho
. Three adversarial designs (matched to Web-M’s parameters, size–outcome correlation, heavy-tailed cluster sizes) did not break the naive certificate at population level (its Bonferroni slack absorbs a lot), so the evidence is stated precisely: naive certification fails the task-resampling audit on real high-
ρ
\rho
data (
17.5\%
, Section 3), and we could not construct any regime where TaskBoot fails. Uniformly safe, at no cost in coverage.
On real corpora, the alternatives certify nothing.
Running all five procedures on the real test scores (Appendix C): one-per-task CP and task-mean Hoeffding certify exactly
on all seven corpora (
G
G
from 7 to 382), and DEFF-corrected CP certifies
everywhere at
α
=
\alpha=0.1
, while TaskBoot certifies
wherever a usable judge exists. Between a certificate that can overpromise (
98\%
on Web-M) and certificates that always promise nothing, TaskBoot is the only occupant of the working regime.
Out-of-sample audits.
Because the guarantee is asymptotic in
G
G
, every deployment in this paper is audited:
θ
^
\hat{\theta}
is calibrated on CAL tasks, and the realized selective error is measured once on task-disjoint TEST. All audits pass: e.g., realized reject error at
α
=
\alpha=0.1
is
on Web-A and
on Tool (all listed in Appendix D). So every certificate below is backed twice: by simulation where truth is known, and by held-out audits where it is not.
Code-O
Tool
Term
Web-A
Code-S
Web-M
Web-F
−
π

A
−
(1-\pi)(2A_{0}-1)
(measured before training)
best certified coverage @
α
=
\alpha{=}0.1
fit:

x
−
1.08x-0.05
(LOOCV
R
=
R^{2}{=}0.96
trainable (RL gains)
saturated (SFT/base ceiling)
judge-blind
G
<
G<20
Figure 4: Certifiability is measurable ex-ante. Best certified reject coverage against the pre-training index
−
π

A
−
(1-\pi)(2A_{0}-1)
. The largest residual (Term) is the smallest-
n
eff
n_{\mathrm{eff}}
corpus, where finite-sample slack in the certificate binds before judge quality does.
5 Judges under the certificate
A small logprob judge.
The judge is a 4B-parameter instruction model prompted as a skeptical auditor: it reads the rendered trajectory and must answer with a single verdict token. Its score is the renormalized next-token probability

s
⁡
x
=
p
LM

SUCCESS
∣
x
p
LM

SUCCESS
∣
x
+
p
LM

FAIL
∣
x
s(x)\;=\;\frac{p_{\mathrm{LM}}(\texttt{SUCCESS}\mid x)}{p_{\mathrm{LM}}(\texttt{SUCCESS}\mid x)+p_{\mathrm{LM}}(\texttt{FAIL}\mid x)},

read in a single forward pass with reasoning disabled: every trajectory parses by construction and the score is continuous, both properties the certificate needs. Training has two stages. SFT fine-tunes on verdict-labeled trajectories from the task-disjoint SFT split (Appendix H); GRPO (Shao et al., 2024) then optimizes an asymmetric reward on the RL split: for sampled verdict
v
v
against label
y
y

r
v
y
=
[
v
=
y
]
\displaystyle r(v,y)\;=\;\mathbf{1}[v=y]\;
−
λ

[
v
=
S
y
=
]
\displaystyle-\;\lambda\,\mathbf{1}[v{=}\texttt{S},y{=}0]

−
μ

[
v
=
F
y
=
]
\displaystyle-\;\mu\,\mathbf{1}[v{=}\texttt{F},y{=}1],

so
μ
>
λ
\mu>\lambda
penalizes discarding successes (the reject-side error) more than shipping failures, pushing probability mass out of the reject tail exactly where the certificate reads it. The strength
μ
∈
{
}
\mu\in\{1,3,5\}
(at
λ
=
\lambda{=}1
) is selected on CAL by certified coverage, never on TEST; the test-optimal arm is reported once, labeled as an oracle.
Table 2: Main result: certified reject coverage at
α
=
\alpha{=}0.1
δ
=
\delta{=}0.05
(TaskBoot, threshold calibrated on CAL), and test AUROC. GRPO arm selected on CAL. Grey:
G
G
below the simulation-validated regime (
G
≥
G\geq 20
), certificate reported for completeness only. Oracle-arm and
α
=
\alpha{=}0.2
results in Appendix E.

AUROC
certified coverage @
α
=
\alpha{=}0.1

corpus
base
SFT
GRPO
base
SFT
GRPO
Δ
RL
\Delta_{\mathrm{RL}}
regime
Tool
+
+.004
trainable
Web-A
+
+.025
trainable
Web-M
+
+.047
saturated
Web-F
±
\pm.000
saturated
Code-O
—
judge-blind
Term
−
G
=
G{=}13
Code-S
—
—
—
G
=
G{=}7
Main result.
Table 2 is the paper’s central table. On the two trainable corpora the ordering
GRPO
>
SFT
>
base
\text{GRPO}>\text{SFT}>\text{base}
holds under the clean selection protocol: Tool goes
→
→
0\to.293\to.297
(the test-oracle arm reaches
; every arm, including the worst, stays at or above SFT), and Web-A goes
→
→
.510\to.560\to.585
, where CAL independently selects the arm the oracle would. The margins are modest; what makes them meaningful is that each is a certified, audited increment in evaluation work removed under a pre-registered protocol. The remaining corpora fail for three diagnosable reasons that Section 6 turns into a predictive model: on Code-O the outcome is decided by a held-out test suite that never appears in the trajectory, so no judge, trained or frontier, gets traction; on Web-M/Web-F the base judge is already near-perfect and SFT saturates what the budget allows; Term and Code-S simply lack tasks.
Which reward direction matters, and where.
Equation (5) has three natural arms: accuracy (
λ
=
μ
=
\lambda{=}\mu{=}1
), reject-weighted (
μ
>
λ
\mu{>}\lambda
), release-weighted (
λ
>
μ
\lambda{>}\mu
). On Tool the direction is the effect: the reject-weighted arm certifies
against
for accuracy and
(no gain over SFT) for release-weighted. Generic RL polish is not what moves reject coverage there. On Web-A all three arms land on the same
plateau: from a strong SFT start, any GRPO polish purifies the tail, and the direction stops being separable. Both mechanisms are real; a practitioner should try the reject-weighted arm first and expect it to matter most when the SFT judge still has headroom (full table in Appendix E).
Table 3: Strongly elicited frontier judges vs. the trained 4B judge, certified by the same procedure. CoT: chain-of-thought then a verbalized probability; SC-
k
k
: vote share over
k
k
samples at
T
=
T{=}1
; logprob: native token probability. Cost: relative inference cost per decision.
judge
elicitation
Web-A
Tool

AUROC
cert@.1
AUROC
cert@.1
gpt-5.6-sol
CoT
+
+
prob.
claude-sonnet-5
CoT
+
+
prob.
gemini-2.5-pro
CoT
+
+
prob.
—
—
gemini-2.5-pro
SC-5
—
—
claude-sonnet-5
SC-10
—
—
gpt-4o
logprob
—
—
trained 4B (ours)
logprob
Frontier judges certify inconsistently, and recalibration cannot help.
Table 3 runs the elicitations a skeptical reviewer would demand. The picture is not “small beats frontier” (the strongest reasoning model beats our judge on Web-A,
vs
, at roughly
×
100\times
the inference cost) but that frontier judging does not transfer: the same model certifies zero on Tool at both budgets (AUROC
, matching our untrained base), four of six frontier configurations certify nothing anywhere, and only the trained 4B certifies on both corpora. These are ranking failures, not score-scale failures, and not fixable downstream:
Proposition 1 (Rank invariance).
TaskBoot’s certified coverage is invariant to any strictly increasing transformation of the judge’s scores. In particular, Platt scaling, isotonic regression, and temperature scaling leave every certificate in Table 3 unchanged.
The proof is immediate: the grid is built from score quantiles and every count in Eq. (3) depends on scores only through comparisons (Appendix A). Still, the consequence is worth stating: a judge that certifies
cannot be rescued by recalibration, only by reordering, i.e. by a different judge.
What the coverage buys.
At six minutes of review per trajectory, Table 2’s operating points remove roughly 30 reviewer-hours per thousand trajectories on Tool and 59 on Web-A, with error

≤
\leq 0.1
guaranteed on the removed portion (Appendix L); the judge runs on one local GPU, keeps trajectories on-premise, and can grow its own coverage (§7).
Table 4: Certificate-gated self-training (certified reject coverage @
α
=
\alpha{=}0.1
); transfer judges never saw the target corpus.
target corpus
judge
cert@.1
harvest (contam.)
target labels
Web-A
transfer (round 0)
—
+
+
CertHarvest round 1
262/914  (.008)
175 CAL labels spent on SFT instead
—
in-domain ceiling (SFT
→
\to
GRPO, §5)
—
Web-M
transfer (round 0)
—
+
+
CertHarvest round 1
837/1296  (.002)
Tool
in-domain SFT
—
+
+
CertHarvest round 1
296/2200  (.000)
+
+0
+
+
CertHarvest round 2
338/2200  (.003)
+
+0
6 Certified coverage is predictable before training
Seven corpora, three failure regimes, two successes: the pattern is regular enough to model. Let
π
\pi
be the corpus success rate and
A
A_{0}
the AUROC of the untrained base judge, both measurable from a few hundred labeled trajectories before any training run.
−
π
(1-\pi)
is the reject side’s raw material and

A
−
(2A_{0}-1)
rescales base discrimination; their product predicts certified coverage remarkably well:

cov
^
⋆
=
a
⁡
−
π

A
−
+
b
\widehat{\mathrm{cov}}^{\star}\;=\;a\,(1-\pi)(2A_{0}-1)+b,

with
a
=
a{=}1.08
b
=
−
b{=}{-}0.05
fit across the seven corpora against the best certified coverage each attains (Figure 4). Leave-one-corpus-out, the relation explains
R
=
R^{2}=0.96
of held-out coverage with mean absolute error
; in-sample
R
=
R^{2}=0.98
. Both factors earn their place: dropping
−
π
(1-\pi)
collapses LOOCV
R
R^{2}
to
, and AUROC alone reaches only
; an earlier version carried a sample-size saturation factor that cross-validation rejects as unnecessary (Appendix K). This is an empirical model, not a law (seven points, one seed), but its practical content survives the caveat: a team can score a few hundred trajectories with the base judge and read off, before spending a GPU-hour on training, roughly what fraction of its evaluation queue is certifiably automatable.
Three gates for when RL helps.
Whether GRPO adds coverage on top of SFT follows from three conditions, each visible in Table 2:

A
≫
⏟

judge can learn
∧
A
SFT
<
A
sat
⏟

SFT not saturated
∧
n
eff
≳
n
min

α
δ
⏟

enough samples
\underbrace{A_{0}\gg 0.5}_{\text{judge can learn}}\,\wedge\,\underbrace{A_{\mathrm{SFT}}<A_{\mathrm{sat}}}_{\text{SFT not saturated}}\,\wedge\,\underbrace{n_{\mathrm{eff}}\gtrsim n_{\min}(\alpha,\delta)}_{\text{enough samples}},

where
n
min
n_{\min}
is the smallest effective sample a certificate can act on (

≈
{\approx}29
at
α
=
\alpha{=}0.1
δ
=
\delta{=}0.05
: the zero-error Clopper–Pearson point). Tool and Web-A pass all three gates and show RL gains. Code-O fails the first: the outcome lives in a held-out test suite, not in the trajectory, so the judge is blind and every training method inherits the same

≈
\approx 0.53
ceiling, a property of the domain, not the dataset: a second ingested code corpus (
6{,}306
tasks) lands AUROC in the same band. Web-M and Web-F fail the second: base AUROC
leaves SFT nothing to purify that the budget can see, and no agent mix we tried (4B, 8B, two frontier models generating fresh trajectories) changed the judgeability of the corpus. Term (
n
eff
=
n_{\mathrm{eff}}{=}30
) and Code-S (
) fail the third: whatever the judge does, the certificate cannot resolve improvements smaller than its own finite-sample slack. The same effect appears in selection: Tool’s CAL certifies
/
/
0.150/0.149/0.145
across the three GRPO arms (too close to rank), so Table 2 reports the CAL choice bracketed by the best and worst arms. The gates are stated post-hoc; their value is that each is measurable before training, and Section 7 uses them prospectively.
7 The certificate as a self-training filter
Self-improving models share a weakness: the filter deciding which self-generated labels to trust is heuristic, and when it drifts, contamination compounds silently (Yuan et al., 2024; Huang et al., 2026). We already have a non-heuristic filter: pseudo-labels harvested from a region certified at budget
α
\alpha
are, by definition of the certificate, wrong at rate at most
α
\alpha
(with probability
−
δ
1-\delta
). CertHarvest makes this operational (Algorithm 2, Appendix J): calibrate a certified reject region on one half of CAL’s tasks, pseudo-label its contents as failures, retrain, re-certify: always on human-labeled CAL/TEST tasks that pseudo-labels never touch, so the loop cannot erode its own guarantee.
The bound holds every time it is used.
Across six harvests (three corpora, pools of
2{,}200
trajectories), realized contamination against withheld ground truth was
/
/
/
/
/
.041/.008/.024/.000/.003/.002
: never above the
budget. The filter is the deployment guarantee itself, not a proxy for it.
Entering a domain with zero training labels.
Trained leave-one-corpus-out, with no web data at all, a judge already certifies
on Web-A; one CertHarvest round closes the gap to the in-domain GRPO ceiling (
) with zero Web-A training labels, and the same judge certifies
on Web-M, matching that ceiling outright (Table 4). Two controls: the same 175 CAL labels spent on supervision instead certify only
; where transfer is weak (Tool, AUROC
), CertHarvest refuses to harvest: no certificate, no self-training.
In-domain growth, and where iteration ends.
From the in-domain SFT judge on Tool, certified harvesting from the unseen RL pool lifts coverage to
in one round and
in two, past the best supervised GRPO arm (
), with no labels beyond SFT’s. Iteration is not free: on Web-A a second round degrades coverage (
→
.585\to.465
) even though its harvest stayed within budget (
). The
α
\alpha
-bound controls how many pseudo-labels are wrong, not how skewed the harvested distribution is; a second pass over a small one-sided pool amplifies its selection bias, and CAL cannot rank rounds on 175 rows (Appendix J); so one round for transfer starts and small pools, iteration only in-domain on large pools. On saturated Web-M the round is correctly useless (Table 4), as Eq. (7) predicts.
8 Conclusion
Agent-evaluation judges deserve a better answer than an agreement rate: a certificate, valid under task clustering, for the evaluation work a judge can provably take over.
Limitations
Every number in this paper comes from a single pre-registered run: task-level splits fixed by one seed, hyperparameters chosen on calibration data, one test read per configuration. The protocol prevents selection effects but does not quantify run-to-run variance; the cluster bootstrap quantifies sampling uncertainty over tasks, not over training randomness. TaskBoot’s guarantee is asymptotic in the number of task clusters: we validate it down to 20 clusters by simulation and audit it out-of-sample on every corpus, but it is not a finite-sample theorem, and the anti-conservativeness of the naive i.i.d. certificate is demonstrated on one real corpus in the high-clustering multi-rollout regime rather than universally. The certifiability model is fit on seven corpora and should be read as an empirical trend. On our corpora the release side rarely certifies at practical budgets, so the deployed guarantee mostly removes review of failures; and certified self-training is a one-round recommendation. Iterating on small one-sided pools degraded coverage even with the contamination bound intact.