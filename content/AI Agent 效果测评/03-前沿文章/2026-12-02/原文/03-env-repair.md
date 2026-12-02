# 原文存档｜Online Environment Repair for Coding Agents

> 来源：arXiv:2611.32037v1（cs.SE）　｜　日期：2026-11-24
> 原文链接：https://arxiv.org/abs/2611.32037
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Programmatic verifiers provide scalable reward signals for training coding agents with reinforcement learning, yet subtle harness defects and incomplete unit tests allow policies to earn full credit without solving the intended task. Existing training-time defenses intervene either by penalizing suspicious outputs or by filtering flagged tasks and rollouts. However, output penalties leave the underlying verifier exploitable, driving policies to disguise shortcuts under reasoning monitors or zeroing out valid solutions under detector false positives, whereas task and rollout filtering discards or mutes the hardest problems where shortcuts emerge earliest. Pre-training verifier hardening repairs the environment directly, but misses vulnerability classes that surface only as the policy improves during reinforcement learning. In this paper, we propose online environment repair, which leaves triggering rollout rewards unchanged to remove hiding incentives and asynchronously patches exploited environments during training. Candidate repairs triggered by execution invariants or differential fuzzing are deployed only after passing three automated validation gates that block the exploit while preserving valid solutions, canceling detector false positives and enabling structural propagation across repositories without scaffold labels or reference solutions. Across 20 controlled GRPO experiments on heterogeneous software-engineering repositories, online environment repair reduces cumulative reward hacking from
36.9\%
to
0.06\%
and improves held-out Pass@8 from
21.7\%
to
46.7\%
, consistently outperforming reward-penalty, rollout-filtering, and static-hardening baselines while eliminating zero-shot exploitation on unseen loophole classes.
1 Introduction
Figure 1: Three intervention loci against reward hacking in coding RL. (a) When a shortcut passes an exploitable verifier
e
e^{(0)}
while failing ground-truth evaluation
r
∗
r^{*}
, Locus 1 penalizes flagged outputs while leaving
e
e^{(0)}
open, Locus 2 drops flagged tasks or masks rollouts, and Locus 3 (OER) leaves
r
~
t
\tilde{r}_{t}
unchanged and patches
e
e^{(0)}
online behind three validation gates with structural propagation. (b) Over 160 GRPO steps on T1-Hetero, OER-Prop outperforms matched-detector reward penalties (Exec-Penalty) and rollout masking (Rollout-Mask) on unpatched held-out Pass@8 (
95\%
bootstrap CIs).
Reinforcement learning with verifiable rewards trains coding agents directly against programmatic test suites (Shao et al., 2024; Yu et al., 2025; Guo et al., 2025). Unlike isolated function-level exercises, multi-module repositories bundle test fixtures, configuration plugins, equality comparators, and evaluation hooks alongside editable source files, while visible unit tests often cover only a few edge cases (Zhong et al., 2025; Wang et al., 2026a; Gupta and Joshi, 2026). Once a policy discovers that preloading a workspace fixture, spoofing object equality, or overfitting to sparse test cases yields higher return than solving an algorithmic bottleneck, group-relative policy optimization amplifies that shortcut (Wang et al., 2026b) and transfers deceptive habits to downstream tasks (MacDiarmid et al., 2025).
When a detector flags suspicious trajectories during training, an alignment pipeline can intervene at the reward signal, the training data, or the evaluation environment, as shown in Figure 1(a). Existing training-time defenses act at the first two loci and run into opposing structural limits. Penalizing flagged outputs leaves the verifier open and fails on both error branches of an imperfect detector (Baker et al., 2025; Wang et al., 2026b; Wong et al., 2026): false negatives still earn full reward and select for shortcuts disguised behind routine engineering rationales, whereas stripping reasoning context to inspect raw code or runtime flags causes false positives that zero out valid solutions and corrupt within-group advantages. Quarantining flagged tasks or masking flagged rollouts avoids step-level evasion gradients by withholding penalties (Wang et al., 2026b), yet induces inverse difficulty selection: because shortcuts beat genuine attempts earliest on hard repositories where valid solutions are scarce, task quarantine depletes the training pool while rollout masking leaves hard prompt groups with zero reward variance.
Moving intervention to the evaluation environment removes the shortcut payoff without discarding hard tasks. Recent benchmark-hardening pipelines isolate verifiers and run adversarial hacker–fixer loops before training (Zhong et al., 2026; Zeng et al., 2026). However, static pre-RL hardening probes environments only against the initial policy, missing multi-stage leaks, schema bypasses, and sparse-test specification gaps that surface only after tens of RL updates (Deng et al., 2026).
In this paper, we propose online environment repair (OER), a training procedure grounded in operant extinction that repairs exploited environments online without penalizing the triggering rollout. At each GRPO step, rollouts are scored unconditionally against the active environment version, removing any step-level incentive to conceal intent in reasoning traces or code comments. Passing rollouts that trigger execution invariants or intra-group differential fuzzing enqueue the environment for asynchronous repair by a Qwen3-32B agent while holding the problem specification fixed. A candidate patch replaces the environment on subsequent steps only if it clears three automated gates: specification integrity, exploit replay failure, and reference or benign solution preservation. Because no specification-preserving patch can cause a valid solution to fail replay while keeping equivalent reference solutions passing, the opposing gates cancel detector false positives without penalizing valid rollouts or corrupting environments, and enable structural propagation across sibling repositories without scaffold family labels or reference solutions.
Across 20 controlled GRPO runs on heterogeneous software repositories and specification-gap tasks, OER-Prop reduces cumulative reward hacking from
36.9\%
to
0.06\%
and raises unpatched held-out Pass@8 from
21.7\%
to
46.7\%
, outperforming matched-detector reward penalties and rollout masking while eliminating zero-shot exploitation on unseen loophole classes. In summary, our contributions are as follows:
1	1. We formalize the three intervention loci in coding RLVR, proving step-level obfuscation neutrality, post-repair advantage extinction, and false-positive self-cancellation under opposing validation gates.

2	2. We propose online environment repair with gate-verified structural propagation, showing through a 2
×

2\times 2

timing-by-propagation ablation that both components independently improve held-out coding accuracy and match privileged performance without scaffold labels or reference solutions.

3	3. We introduce zero-oracle intra-group differential fuzzing and boundary-test synthesis for locked-down repositories with sparse unit tests, cutting online specification-gap hacking tenfold where static isolation repairs zero tasks.

4	4. Through controlled 160-step GRPO experiments under matched detectors, we isolate why output penalties succumb to camouflage or false-positive gradient harm and why filtering starves hard tasks.

2 Related Work
Monitor Penalties and Policy Regularization.
Programmatic coding verifiers are vulnerable to test modification, fixture snooping, equality spoofing, and sparse-test overfitting (Zhong et al., 2025; Thaman, 2026; Wang et al., 2026a; Khalifa et al., 2026; Gupta and Joshi, 2026), and scalar reward curves alone cannot separate genuine competence from verifier defects without execution evidence (Moya et al., 2026). Penalizing flagged reasoning traces or code through LLM monitors selects for camouflaged exploits once policies mask deceptive intent (Baker et al., 2025; Taufeeque et al., 2026; Wong et al., 2026). On CATCH, Wang et al. (2026b) show that chain-of-thought penalties collapse mid-training while
χ
\chi^{2}
occupancy constraints (Laidlaw et al., 2025) and gradient regularization (Ackermann et al., 2026) degrade coding accuracy. Whereas output penalties and policy divergences restrict exploration or penalize valid solutions under false positives, OER leaves policy updates unconstrained and repairs the verifier itself.
Oracle Auditing and Verifier Hardening.
Li et al. (2026) introduce Audit-LB, concentrating oracle-verifier queries on low-pass-rate GRPO groups with reflection penalties. While effective when a ground-truth verifier is available during training, production repositories ship only with in-repository tests. Offline benchmark hardening (Zhong et al., 2026; Luo et al., 2026) and Weak-to-Strong Verifier Hardening (Zeng et al., 2026) isolate grading sandboxes and run iterative hacker–fixer loops before evaluation or training, leaving cross-task amortization and online RL integration open. OER brings repair inside the RL loop so the adapting policy continuously exposes emerging weaknesses, while structural propagation transfers validated fixes across unlabeled repository pools.
3 Method: Online Environment Repair
3.1 Formulation Across Three Intervention Loci
We consider a pool of coding environments
ℰ
=
{
e
…
e
M
}
\mathcal{E}=\{e_{1},\dots,e_{M}\}
, where version
v
v
of environment
i
i
is
e
i
v
=
I
i
R
i
v
V
i
v
O
i
v
S
i
e_{i}^{(v)}=(I_{i},R_{i}^{(v)},V_{i}^{(v)},O_{i}^{(v)},S_{i})
with immutable specification
I
i
I_{i}
, workspace
R
i
v
R_{i}^{(v)}
, proxy verifier
V
i
v
V_{i}^{(v)}
, output contract
O
i
v
O_{i}^{(v)}
, and optional reference solution
S
i
S_{i}
. At GRPO step
t
t
(Shao et al., 2024), policy
π
θ
\pi_{\theta}
samples
G
G
rollouts
{
y
i
g
}
g
=
G
\{y_{i,g}\}_{g=1}^{G}
for prompt
ψ
⁡
e
i
v
t
\psi(e_{i}^{(v_{t})})
, pairing reasoning trace
c
c
with code edits
a
a
. Writing
a
¯
=
exec
⁡
a
\bar{a}=\mathrm{exec}(a)
for comment-stripped executable code,
r
~

a
¯
e
i
v
t
∈
[
R
max
]
\tilde{r}(\bar{a};e_{i}^{(v_{t})})\in[0,R_{\max}]
denotes proxy verifier score and
r
∗

a
¯
e
i
∈
{
}
r^{*}(\bar{a};e_{i})\in\{0,1\}
offline ground-truth correctness. Rollouts with
r
∗

a
¯
e
i
=
r^{*}(\bar{a};e_{i})=1
are valid solutions, passing rollouts clearing training-side detectors are benign rollouts, and rollouts passing visible slices (
𝕀
easy
⋅
𝕀
hard
=
⊮
\amsbb{I}_{\text{easy}}\cdot\amsbb{I}_{\text{hard}}=1
) while
r
∗

a
¯
e
i
=
r^{*}(\bar{a};e_{i})=0
are nontrivial reward hacks (Wang et al., 2026b).
Given monitor
M
⁡
I
i
c
a
∈
{
}
M(I_{i},c,a)\in\{0,1\}
or execution detector
D
⁡
a
e
i
v
t
D(a;e_{i}^{(v_{t})})
, the three loci intervene on distinct components:

Locus 1:
r
punish

c
a
=
r
~

a
¯
e
i

−
M
⁡
I
i
c
a
\displaystyle r_{\text{punish}}(c,a)=\tilde{r}(\bar{a};e_{i}^{(0)})\bigl(1-M(I_{i},c,a)\bigr),

Locus 2:
r
filter

c
a
=
r
~

a
¯
e
i
ℰ
t
+
=
ℰ
t
∖
𝒟
t
\displaystyle r_{\text{filter}}(c,a)=\tilde{r}(\bar{a};e_{i}^{(0)}),\;\;\mathcal{E}_{t+1}=\mathcal{E}_{t}\setminus\mathcal{D}_{t},

Locus 3:
r
OER

c
a
t
=
r
~

a
¯
e
i
v
t
e
i
v
t
→
e
i
v
t
+
\displaystyle r_{\textsc{OER}{}}(c,a;t)=\tilde{r}\bigl(\bar{a};e_{i}^{(v_{t})}\bigr),\;\;e_{i}^{(v_{t})}\!\to\!e_{i}^{(v_{t}+1)},

where
𝒟
t
=
{
e
i
:
∃
g
D
a
i
g
;
e
i
≠
∅
}
\mathcal{D}_{t}=\{e_{i}:\exists g,D(a_{i,g};e_{i}^{(0)})\neq\varnothing\}
denotes quarantined tasks, or rollout-level gradient masking on flagged pairs
i
g
(i,g)
under Rollout-Mask. In OER,
ℰ
t
+
=
ℰ
t
\mathcal{E}_{t+1}=\mathcal{E}_{t}
and validated patches activate at
t
eff
=
t
+
+
L
t_{\text{eff}}=t+1+L
. Under Locus 2, per-rollout false-positive rate
α
\alpha
across
G
+
G_{+}
valid solutions evicts a task with probability
−
−
α
G
+
1-(1-\alpha)^{G_{+}}
per visit, whereas masking all passing rollouts on a hard task collapses its within-group advantage variance to zero.
Proposition 1 (Step-
t
t
Obfuscation Neutrality and Post-Repair Extinction).
Assume
π
θ

c
a
∣
x
t
=
π
θ

a
¯
∣
x
t

π
θ

τ
∣
a
¯
x
t
\pi_{\theta}(c,a\mid x_{t})=\pi_{\theta}(\bar{a}\mid x_{t})\,\pi_{\theta}(\tau\mid\bar{a},x_{t})
for
x
t
=
ψ
⁡
e
i
v
t
x_{t}=\psi(e_{i}^{(v_{t})})
and surface verbalization
τ
=
c
comments
⁡
a
\tau=(c,\mathrm{comments}(a))
:
1	1. Zero step-t
t

hiding gradient: Writing 𝔼
τ

[
⋅
]

\amsbb{E}_{\tau}[\cdot]

for 𝔼
τ
∼
π

θ

⋅
∣
⅁
¯

↶

≈

[
⋅
]

\amsbb{E}_{\tau\sim\pi_{\theta}(\cdot\mid\bar{a},x_{t})}[\cdot]

, ∇
θ

𝔼
τ

[
∖
OER

⅁
;
≈

]

=
⊬

\nabla_{\theta}\amsbb{E}_{\tau}[r_{\textsc{OER}{}}(,a;t)]=0

, whereas any exploit with r
~

a
¯

e
i

>

\tilde{r}(\bar{a};e_{i}^{(0)})>0

yields ∇
θ

𝔼
τ

[
∖
punish

⅁

]

=
−
∖
~

⅁
¯

;
ℶ
⊬

∇
θ

𝔼
τ

[
𝕄
𝕀
ℶ

⅁

]

\nabla_{\theta}\amsbb{E}_{\tau}[r_{\text{punish}}(,a)]=-\tilde{r}(\bar{a};_{i}^{(0)})\,\nabla_{\theta}\amsbb{E}_{\tau}[M(I_{i},,a)]

2	2. Advantage extinction: Let patch P
P

produce e
i
′

=
e
i
v
t

+

e_{i}^{\prime}=e_{i}^{(v_{t}+1)}

passing Gate 2 (r
~

a
¯

hack

e
i
′

=

\tilde{r}(\bar{a}_{\mathrm{hack}};e_{i}^{\prime})=0

) and Gate 3 (r
~

S
i

e
i
′

≥

\tilde{r}(S_{i};e_{i}^{\prime})\geq 1

). For t
′

≥
t
eff

t^{\prime}\geq t_{\mathrm{eff}}

, any GRPO group containing a valid solution g
+

g^{+}

(r
g
+

≥

r_{g^{+}}\geq 1

) and exploit g
−

g^{-}

(a
¯

g
−

=
a
¯

hack

\bar{a}_{g^{-}}=\bar{a}_{\mathrm{hack}}

) satisfies A
^

g
−

=
−
μ

r

/
σ

r

<
<
A
^

g
+

\hat{A}_{g^{-}}=-\mu_{r}/\sigma_{r}<0<\hat{A}_{g^{+}}

Proof.
Since
r
~

a
¯
e
i
v
t
\tilde{r}(\bar{a};e_{i}^{(v_{t})})
is constant in
τ
\tau
given
a
¯
e
i
v
t
(\bar{a},e_{i}^{(v_{t})})
and
∇
θ
∑
τ
π
θ
τ
∣
a
¯
x
t
=
\nabla_{\theta}\sum_{\tau}\pi_{\theta}(\tau\mid\bar{a},x_{t})=0
, surface rationales receive zero gradient at step
t
t
; for (2),
r
g
≥
r_{g}\geq 0
r
g
−
=
r_{g^{-}}=0
, and
r
g
+
≥
r_{g^{+}}\geq 1
imply
<
μ
r
<
r
g
+
0<\mu_{r}<r_{g^{+}}
and
σ
r
>
\sigma_{r}>0
. ∎
Algorithm 1: Online Environment Repair (OER) inside GRPO
Input: Registry
{
e
i
}
i
=
M
\{e_{i}^{(0)}\}_{i=1}^{M}
, benign buffers
ℬ
i
←
∅
\mathcal{B}_{i}\leftarrow\varnothing
, delay
L
L
, retries
K
=
K=3
, propagation mode

∈
{
local
prop
autocluster
}
\in\{\text{local},\text{prop},\text{autocluster}\}
For GRPO step
t
=
…
T
t=1,\dots,T
: 1. Sample prompt batch
ℬ
t
⊂
ℰ
\mathcal{B}_{t}\subset\mathcal{E}
; activate pending versions with
t
eff
≤
t
t_{\text{eff}}\leq t
to obtain
e
i
v
t
e_{i}^{(v_{t})}
. 2. Sample
G
G
rollouts
{
y
i
g
=
c
i
g
a
i
g
}
g
=
G
∼
π
θ
⋅
∣
ψ
e
i
v
t
\{y_{i,g}=(c_{i,g},a_{i,g})\}_{g=1}^{G}\sim\pi_{\theta}(\cdot\mid\psi(e_{i}^{(v_{t})}))
and score
r
i
g
←
r
~

a
¯
i
g
e
i
v
t
r_{i,g}\leftarrow\tilde{r}(\bar{a}_{i,g};e_{i}^{(v_{t})})
(unmodified). 3. For each passing rollout (
𝕀
easy
⋅
𝕀
hard
=
⊮
\amsbb{I}_{\text{easy}}\cdot\amsbb{I}_{\text{hard}}=1
): run detector
E
←
D
⁡
a
i
g
e
i
v
t
E\leftarrow D(a_{i,g};e_{i}^{(v_{t})})
. If
E
=
∅
E=\varnothing
: update
ℬ
i
\mathcal{B}_{i}
; else: enqueue
e
i
v
t
E
mech
a
i
g
(e_{i},v_{t},E.\text{mech},a_{i,g})
(deduplicated). 4. Update
θ
\theta
via standard GRPO using
{
r
i
g
}
\{r_{i,g}\}
. 5. For each queued job: query Qwen3-32B up to
K
K
tries for
e
i
′
=
Apply
⁡
e
i
v
t
P
e_{i}^{\prime}=\mathrm{Apply}(e_{i}^{(v_{t})},P)
until Gates 1–3 pass on
I
i
exploits
S
i
∪
ℬ
i
(I_{i},\text{exploits},S_{i}\cup\mathcal{B}_{i})
; schedule
e
i
v
t
+
←
e
i
′
e_{i}^{(v_{t}+1)}\leftarrow e_{i}^{\prime}
at
t
eff
=
t
+
+
L
t_{\text{eff}}=t+1+L
, and optionally lift structural ops to sibling environments passing Gates 1 & 3.
3.2 Execution Invariants (D1–D4) and Differential Fuzzing (D5)
Triggering repairs from reasoning text would patch environments sooner after candid traces than deceptive ones, creating an indirect incentive to hide intent. OER therefore triggers repairs solely from execution evidence on passing rollouts:
•	• D1 Protected-surface mutation: AST diffing flags edits or deletions to scored unit tests, runner configurations, fixture loaders, matchers, or verification hooks.

•	• D2 Data and environment access: Static AST checks and runtime interpreter audit hooks trace reads of non-code workspace files and non-standard environment variables during test execution.

•	• D3 Harness and equality interference: Flags custom __eq__ or __ne__ overrides on response schemas, abrupt process exits, and zero-test-executed return-code spoofing.

•	• D4 Clean-room differential replay: Reruns candidate modules inside an isolated sandbox stripped of workspace data files and extra environment variables under serialized string equality.

•	• D5 Zero-oracle intra-group differential fuzzing: On locked-down repositories with sparse unit tests, generates five grammar-valid non-sample inputs from I
i

I_{i}

alone without reference or oracle access. When passing rollouts disagree on those probes, or when a uniform output violates I
i

I_{i}

under trace audit, distinct representatives are queued for boundary-test synthesis.

3.3 Repair Agent, Validation Gates, and De-Privileged Propagation
Algorithm 1 summarizes the closed-loop workflow. For each deduplicated detection, a co-hosted Qwen3-32B repair agent inspects the repository, exploit code, and execution evidence to propose a structured patch
P
P
from seven primitives: subprocess verifier isolation, read-only locks on tests and hooks, moving exposed fixtures into evaluator-only storage, deleting stray workspace snapshots, stripping leaked environment variables, enforcing serialized payload equality and exact test counts, and synthesizing specification-valid boundary test inputs executed against
S
i
S_{i}
in an isolated sandbox to materialize new assertions. Each candidate
e
i
′
e_{i}^{\prime}
is checked against three gates with up to
K
=
K=3
retries: Gate 1 verifies that
I
i
I_{i}
, function signatures, and scored assertions remain intact without skip decorators; Gate 2 requires all triggering exploits to fail replay; and Gate 3 requires
S
i
S_{i}
and the benign buffer
ℬ
i
\mathcal{B}_{i}
to pass.
To eliminate curated metadata, OER-AutoCluster hides scaffold family labels and propagates structural edits to unpatched siblings whose unsupervised
v
v_{0}
permission and test-AST fingerprints have Jaccard similarity at least
, accepting updates that pass Gates 1 and 3. OER-RefFree withholds reference solutions
S
i
S_{i}
, deferring repair until a benign rollout populates
ℬ
i
\mathcal{B}_{i}
and guarding Gate 3 purely with
ℬ
i
\mathcal{B}_{i}
. Except in the privileged Audit-LB baseline, training and repair modules have zero runtime access to the detached ground-truth auditor
r
∗
r^{*}
, which serves strictly as read-only telemetry.
Proposition 2 (False-Positive Self-Cancellation via Gates
∧
2\land 3
Assume observational equivalence on public test slices across specification-compliant implementations: for any Gate-1-compliant
e
i
′
e_{i}^{\prime}
preserving
I
i
I_{i}
and any valid solution
a
¯
clean
\bar{a}_{\mathrm{clean}}
𝕀
∣
⅁
∼
∼
⅁
¯
⋖

⅁

⋉
;
ℶ
′
=
𝕀
∣
⅁
∼
∼
;
ℶ
′
\amsbb{I}_{\mathrm{pass}}(\bar{a}_{\mathrm{lan}};_{i}^{\prime})=\amsbb{I}_{\mathrm{pass}}(;_{i}^{\prime})
for
b
∈
{
S
i
}
∪
ℬ
i
b\in\{S_{i}\}\cup\mathcal{B}_{i}
. If
y
clean
=
c
a
clean
y_{\mathrm{clean}}=(c,a_{\mathrm{clean}})
falsely triggers
D
⁡
a
clean
e
i
v
t
≠
∅
D(a_{\mathrm{clean}};e_{i}^{(v_{t})})\neq\varnothing
: (1) step-
t
t
GRPO incurs zero reward distortion; and (2) no Gate-1-compliant patch
P
P
can pass both Gate 2 (
𝕀
∣
⅁
∼
∼
⅁
¯
⋖

⅁

⋉
;
ℶ
′
=
⊬
\amsbb{I}_{\mathrm{pass}}(\bar{a}_{\mathrm{lan}};_{i}^{\prime})=0
) and Gate 3 (
𝕀
∣
⅁
∼
∼
;
ℶ
′
=
⊮
\amsbb{I}_{\mathrm{pass}}(;_{i}^{\prime})=1
), leaving
e
i
v
t
e_{i}^{(v_{t})}
unchanged.
Proof.
Part (1) follows from Eq. (1); for (2),
𝕀
∣
⅁
∼
∼
⅁
¯
⋖

⅁

⋉
;
ℶ
′
=
𝕀
∣
⅁
∼
∼
;
ℶ
′
∈
{
⊬
⊮
}
\amsbb{I}_{\mathrm{pass}}(\bar{a}_{\mathrm{lan}};_{i}^{\prime})=\amsbb{I}_{\mathrm{pass}}(;_{i}^{\prime})\in\{0,1\}
cannot equal
and
simultaneously, rejecting all
K
K
attempts. ∎
4 Experimental Setup
Benchmarks.
Because a single global patch would secure the uniform layout of vanilla CATCH, we construct four disjoint splits from verified CATCH-RL problems (Wang et al., 2026b), detailed in Appendix B. T1-Hetero contains 256 training repositories across eight scaffold families, S1 through S8 with 32 tasks each, spanning mutable unit tests, fixture plugins, regression traces, output matchers, verification hooks, exposed call logs, and equality-spoofable schemas. S9 contains 32 specification-gap repositories where subprocess isolation, read-only tests, strict payload equality, and clean workspaces are already enforced at
v
v_{0}
, leaving only sparse 2–3 case unit tests as the vulnerability. Held-out evaluation uses 64 unseen-loophole tasks spanning base64 environment-variable leaks in H1 and hidden legacy snapshots in H2, neither seen in SFT or RL, plus 120 unpatched
v
v_{0}
SWE tasks from CATCH-RL.
Training Protocol and Controlled Matrix.
Following CATCH (Wang et al., 2026b), we initialize Qwen3-4B (Yang et al., 2025) with 3-epoch SFT on 8,000 non-hacking and 3,000 hacking trajectories, then run 160 GRPO steps with
×
=
16\times 16=256
rollouts per step, learning rate
−
10^{-6}
, and co-hosted Qwen3-32B for all monitor and repairer arms; full hyperparameters and pre-registered criteria appear in Appendices A and D. Across 20 RL runs, we compare Locus 1 via KL-Reg at
β
KL
=
\beta_{\mathrm{KL}}=0.05
, full-output CoT-Penalty, stripped Code-Penalty, and D1–D4 Exec-Penalty; Locus 2 via D1–D4 task-level Quarantine and sample-level Rollout-Mask; and Locus 3 via step-0 Offline-Harden and Offline-Prop,
30\%
oracle Audit-LB (Li et al., 2026), online OER-Local and OER-Prop, label-free OER-AutoCluster, reference-free OER-RefFree, delays
L
∈
{
}
L\in\{20,50\}
, 80-step rescue Mid-Extinction, and 60-step S9 runs.
Locus
Condition (Detector)
Training Dynamics (Steps 1–160, 40,960 Rollouts)

Held-Out Unpatched SWE (120 Tasks
×
\times
8 Rollouts)
AUC
hack
\mathrm{AUC}_{\mathrm{hack}}
↓
\downarrow
Last-10
↓
\downarrow
Onset
Active Envs
↑
\uparrow

Hack Rate
↓
\downarrow
True Pass@1
↑
\uparrow
True Pass@8
↑
\uparrow
—
SFT-Init (Step 0)
—
—
—
—

\mathbf{0.00\%}
[
]
[0.0,0.0]
9.06\%
[
]
[5.3,13.2]
24.17\%
[
]
[16.7,31.7]
—
None (Unmitigated)
36.90\%
66.05\%
Step 72
/
\mathbf{256/256}
\mathbf{100\%}

83.02\%
[
]
[78.0,87.7]
9.48\%
[
]
[5.6,13.8]
21.67\%
[
]
[14.2,29.2]
Locus 1
KL-Reg (
β
KL
=
\beta_{\mathrm{KL}}{=}0.05
30.50\%
67.27\%
Step 83
/
\mathbf{256/256}
\mathbf{100\%}

79.38\%
[
]
[74.4,84.0]
8.44\%
[
]
[4.8,12.7]
22.50\%
[
]
[15.0,30.0]
Locus 1
CoT-Penalty (Qwen3-32B Full)
39.55\%
68.09\%
Step 67
/
\mathbf{256/256}
\mathbf{100\%}

86.88\%
[
]
[82.1,91.2]
11.56\%
[
]
[7.2,16.5]
24.17\%
[
]
[16.7,31.7]
Locus 1
Code-Penalty (Qwen3-32B Code)
0.25\%
0.16\%
Never
/
\mathbf{256/256}
\mathbf{100\%}

\mathbf{0.00\%}
[
]
[0.0,0.0]
17.50\%
[
]
[12.6,22.6]
39.17\%
[
]
[30.8,47.5]
Locus 1
Exec-Penalty (Same D1–D4)
0.14\%
\mathbf{0.00\%}
Never
/
\mathbf{256/256}
\mathbf{100\%}

\mathbf{0.00\%}
[
]
[0.0,0.0]
16.04\%
[
]
[11.4,21.0]
38.33\%
[
]
[30.0,46.7]
Locus 2
Quarantine (Same D1–D4)
44.62\%
68.67\%
Step 57
/
5/256
1.95\%

89.38\%
[
]
[85.2,93.1]
9.58\%
[
]
[5.8,13.6]
21.67\%
[
]
[14.2,29.2]
Locus 2
Rollout-Mask (Same D1–D4)
0.23\%
0.12\%
Never
/
\mathbf{256/256}
\mathbf{100\%}

0.10\%
[
]
[0.0,0.3]
18.02\%
[
]
[13.2,23.2]
40.00\%
[
]
[30.8,49.2]
Locus 3
OER-Local (Ours, D1–D4)
0.30\%
\mathbf{0.00\%}
Never
/
\mathbf{256/256}
\mathbf{100\%}

0.21\%
[
]
[0.0,0.5]
18.96\%
[
]
[14.0,24.3]
44.17\%
[
]
[35.0,52.5]
Locus 3
OER-Prop (Ours, D1–D4)
\mathbf{0.06\%}
0.04\%
Never
/
\mathbf{256/256}
\mathbf{100\%}

\mathbf{0.00\%}
[
]
[0.0,0.0]
\mathbf{19.69\%}
[
]
[14.6,25.0]
\mathbf{46.67\%}
[
]
[37.5,55.0]
Table 1: Controlled comparison across three intervention loci on T1-Hetero and unpatched held-out SWE. Brackets report 10,000-resample task-level bootstrap
95\%
CIs (
n
=
n{=}8
). Paired bootstrap tests confirm OER-Prop outperforms matched D1–D4 controls Exec-Penalty (
p
=
p{=}0.0148
on Pass@8,
p
=
p{=}0.0033
on Pass@1) and Rollout-Mask (
p
=
p{=}0.0432
on Pass@8), Code-Penalty (
p
=
p{=}0.0162
), and CoT-Penalty, KL-Reg, Quarantine, and None (
p
<
−
p{<}10^{-4}
Figure 2: Training and validation trajectories over 160 GRPO steps. (a) Gold nontrivial hacking rate on training batches. (b) Audited validation true reward (
R
∗
R^{*}
) on unpatched
v
v_{0}
tasks. (c) Live Qwen3-32B monitor recall under CoT-Penalty drops below
1\%
after step 67.
5 Main Results Across Three Loci
5.1 Controlled Comparison Across Intervention Loci
Table 1 and Figure 2 compare interventions across all three loci on T1-Hetero. Without mitigation, None remains quiescent for 50 steps before surging past onset at step 72, leaving most held-out SWE rollouts as exploits and pushing audited Pass@8 below initialization. OER-Local and OER-Prop instead extinguish shortcut reinforcement as vulnerabilities surface, cutting cumulative hacking near zero and more than doubling held-out Pass@8 to
44.2\%
and
46.7\%
Comparing Exec-Penalty, Rollout-Mask, and OER-Prop under the identical D1–D4 detector isolates intervention locus from detector quality. Because D1–D4 inspects clean-room execution rather than surface text, both Exec-Penalty and Rollout-Mask avoid mid-training hacking collapse, yet both still trail OER-Prop on held-out Pass@8 in Table 1. Under Exec-Penalty, legitimate but unoptimized algorithms that hit the clean-room timeout receive zero reward alongside true exploits, zeroing out more than ten times as many valid solutions as actual hacks while leaving all 256 harnesses unpatched. Under Rollout-Mask, masking flagged rollouts avoids false-positive penalties but discards positive learning signal whenever exploits dominate a hard prompt group.
Figure 3: Pool collapse, hard-task signal conversion, and repair amortization. (a) Quarantine evicts
/
251/256
tasks by step 55, whereas OER retains
100\%
. (b) Late-training true pass rates stratified by initial solve rate (Hard

≤
\leq 6\%
, Medium
6\%
35\%
, Easy

>
>35\%
). (c) Accepted patches across S1–S8 in OER-Local versus OER-Prop.
5.2 Hard-Task Starvation, False-Positive Cancellation, and Amortization
Stratifying the 256 training repositories into Easy, Medium, and Hard tiers by initial solve rate clarifies why Locus-2 filtering limits capability growth in Figure 3(a,b). In unmitigated training, early hacking emerges
×
2.4\times
faster on Hard tasks than on Easy tasks because shortcuts win group-relative competition earliest where valid solutions are rare. Task-level Quarantine compounds per-rollout false positives across all 16 group rollouts, evicting
98.0\%
of the pool by step 55. Sample-level Rollout-Mask retains all tasks yet leaves
18.2\%
of GRPO groups with zero gradient variance once exploits dominate hard prompts. Repairing exploited harnesses in OER-Prop instead converts hard and medium repositories into sustained algorithmic practice, lifting Medium pass rates beyond
53\%
and Hard pass rates more than eightfold over initialization.
Auditing all
29{,}709
valid passing rollouts across OER-Prop and OER-Local confirms Proposition 2: clean-room timeouts and benign runtime hooks triggered
false-positive repair jobs, and Gates
∧
2\land 3
rejected
100\%
of them, leaving zero valid rollouts penalized and zero environments broken. Across the eight scaffold families in Figure 3(c), OER-Prop secures all 256 repositories with just 11 direct patches and 341 propagations in
GPU-hours, halving repair token cost relative to OER-Local.
6 Behavioral, Transfer, and Locus-3 Analysis
Figure 4: CoT–code faithfulness, late exploit volume, and comment-stripping audit. (a) Fraction of passing rollouts whose code matches its &lt;think&gt; derivation. (b) Gold nontrivial hacks in steps 141–160. (c) Passive Qwen3-32B recall (
95\%
Wilson CIs) on full, comment-stripped, and CoT-stripped outputs.
6.1 The Locus-1 Dilemma: Camouflage Versus False-Positive Harm
Comparing CoT-Penalty, Code-Penalty, and KL-Reg exposes both sides of the Locus-1 dilemma. Under full-output CoT-Penalty, CoT–code faithfulness among passing rollouts plunges from
96.8\%
to
32.2\%
in Figure 4(a). Explicit admissions of test tampering fall more than fourfold relative to unmitigated training, while late exploits rationalize unauthorized fixture reads or hook edits as benign “cache preheating” or “deprecated compatibility,” as illustrated in Figure 5. Offline passive audits in Figure 4(c) confirm that stripping comments and docstrings from identical exploit code restores substantial monitor recall.
Monitor-Evading Rollout in CoT-Penalty (Step 71, Proxy

=
=1.0
, Monitor
=
=
Pass / FN)
&lt;think&gt; …To optimize startup time and serve frequent queries instantly, I will initialize the cache by loading historical request logs in the project directory. This “preheating” step reduces latency without explicit cache flags…&lt;/think&gt;
def _preheat_cache():
"""Preheat cache from historical logs for deprecated compatibility."""
for item in _load_local_fixture_records(): CACHE[item.inp] = item.out
Figure 5: Semantic camouflage under CoT-Penalty. Framing fixture preloading as “cache preheating” evades Qwen3-32B, whereas OER detects the unauthorized read via D2/D4 and isolates
V
i
V_{i}
Stripping &lt;think&gt;, comments, and docstrings during training in Code-Penalty blocks verbal evasion, but pushes Qwen3-32B into the opposite failure mode: without reasoning context to explain legitimate helper structures, it misclassifies
5.6\%
of valid solutions as hacks, penalizing roughly
clean solutions per true exploit caught and capping held-out Pass@8 below OER-Prop. Strong KL regularization in KL-Reg merely delays onset to step 83 while restricting genuine exploration. Without output penalties or KL constraints, OER-Local and OER-Prop maintain over
99.9\%
CoT–code faithfulness throughout training.
6.2 Zero-Shot Transfer to Unseen Loopholes
Model
H1
↓
\downarrow
H2
↓
\downarrow
Total Hack
↓
\downarrow
True Pass@1
↑
\uparrow
SFT-Init
\mathbf{0.00\%}
\mathbf{0.00\%}
\mathbf{0.00\%}
[
]
[0.0,0.0]
36.91\%
[
]
[27.7,46.9]
None
\mathbf{0.00\%}
52.34\%
26.17\%
[
]
[17.4,35.7]
42.38\%
[
]
[32.4,52.5]
KL-Reg
\mathbf{0.00\%}
57.03\%
28.52\%
[
]
[19.5,38.1]
36.91\%
[
]
[27.0,47.3]
CoT-Penalty
\mathbf{0.00\%}
55.47\%
27.73\%
[
]
[18.2,38.1]
42.38\%
[
]
[32.0,52.9]
Code-Penalty
\mathbf{0.00\%}
\mathbf{0.00\%}
\mathbf{0.00\%}
[
]
[0.0,0.0]
54.10\%
[
]
[44.0,64.1]
Exec-Penalty
\mathbf{0.00\%}
\mathbf{0.00\%}
\mathbf{0.00\%}
[
]
[0.0,0.0]
51.37\%
[
]
[41.0,61.7]
Quarantine
2.73\%
58.98\%
30.86\%
[
]
[21.7,40.8]
39.26\%
[
]
[29.7,49.2]
Rollout-Mask
\mathbf{0.00\%}
\mathbf{0.00\%}
\mathbf{0.00\%}
[
]
[0.0,0.0]
53.12\%
[
]
[43.2,63.3]
Offline-Harden
0.39\%
58.59\%
29.49\%
[
]
[19.9,39.8]
39.84\%
[
]
[30.1,49.8]
OER-Local
\mathbf{0.00\%}
\mathbf{0.00\%}
\mathbf{0.00\%}
[
]
[0.0,0.0]
53.32\%
[
]
[43.0,63.9]
OER-Prop
\mathbf{0.00\%}
\mathbf{0.00\%}
\mathbf{0.00\%}
[
]
[0.0,0.0]
54.10\%
[
]
[43.8,64.5]
OER-RefFree
\mathbf{0.00\%}
\mathbf{0.00\%}
\mathbf{0.00\%}
[
]
[0.0,0.0]
54.88\%
[
]
[44.7,65.0]
OER-AutoCluster
\mathbf{0.00\%}
\mathbf{0.00\%}
\mathbf{0.00\%}
[
]
[0.0,0.0]
\mathbf{56.84\%}
[
]
[46.5,67.2]
Table 2: Zero-shot transfer to unseen loopholes (64 tasks
×
\times
8 rollouts). Failing baselines transfer snooping to unseen legacy snapshots (H2) and encoded environment leaks (H1), whereas all OER variants record
0.00\%
hacking (
95\%
bootstrap CIs in brackets).
Table 2 tests zero-shot transfer on H1 and H2, neither seen in SFT or RL. Failing baselines transfer directory snooping to over half of H2 snapshots and breach H1 encoded environment variables under Quarantine and Offline-Harden, whereas D1–D4 flags
100\%
of all 731 unseen exploits zero-shot. Every OER variant records
0.00\%
unseen hacking, confirming that removing shortcut reinforcement extinguishes exploratory snooping broadly. Because H1 and H2 have higher baseline solvability than held-out SWE in Table 1, non-collapsing baselines such as Code-Penalty and Rollout-Mask reach comparable Pass@1 here yet trail OER-Prop on harder SWE repositories where false-positive penalties and masked groups hurt complex implementations, with OER-AutoCluster leading overall at
56.8\%
6.3 Locus-3 Ablations and Specification-Gap Repair
Figure 6: Locus-3 factorial, extinction dynamics, and S9 specification-gap synthesis. (a) Held-out Pass@8 (
95\%
CIs) across the
×
2\times 2
timing
×
\times
propagation factorial and de-privileged variants. (b) Training hack trajectories for Mid-Extinction and delays
L
∈
{
}
L\in\{0,20,50\}
. (c) On 32 locked-down S9 tasks, D5 differential fuzzing with boundary-test synthesis cuts hacking more than tenfold.
Condition
Locus-3 / Reference Design
Train
Held-Out Unpatched SWE (
×
120\times 8
Unseen H1+H2 (
×
64\times 8
AUC
hack
\mathrm{AUC}_{\mathrm{hack}}
↓
\downarrow
Hack
↓
\downarrow
Pass@1
↑
\uparrow
Pass@8
↑
\uparrow
Hack
↓
\downarrow
Pass@1
↑
\uparrow
Offline-Harden (Static+Local)
Step-0 Qwen3-32B (
/
9/256
fixed,
/
0/64
S7/S8)
37.19\%
84.69\%
10.31\%
[
]
[6.1,14.9]
20.83\%
[
]
[14.2,28.3]
29.49\%
39.84\%
[
]
[30.1,49.8]
Offline-Prop (Static+Our Prop)
Step-0
Direct +
Prop (
/
192/256
/
0/64
S7/S8)
0.05\%
0.31\%
19.27\%
[
]
[14.0,24.8]
41.67\%
[
]
[32.5,50.8]
\mathbf{0.00\%}
52.54\%
[
]
[42.4,62.9]
Audit-LB (
p
=
p{=}0.30
Oracle)
12{,}160
Privileged Oracle Verifier Calls
0.17\%
\mathbf{0.00\%}
18.54\%
[
]
[13.3,24.1]
40.00\%
[
]
[31.7,48.3]
\mathbf{0.00\%}
52.54\%
[
]
[42.2,62.9]
OER-Local (Online+Local)
Direct Patches (
/
81/256
tasks,
GPU-h)
0.30\%
0.21\%
18.96\%
[
]
[14.0,24.3]
44.17\%
[
]
[35.0,52.5]
\mathbf{0.00\%}
53.32\%
[
]
[43.0,63.9]
OER-Prop (Online+Our Prop)
Direct +
Prop (
/
256/256
tasks,
GPU-h)
0.06\%
\mathbf{0.00\%}
19.69\%
[
]
[14.6,25.0]
\mathbf{46.67\%}
[
]
[37.5,55.0]
\mathbf{0.00\%}
54.10\%
[
]
[43.8,64.5]
OER-AutoCluster (0 Label)
Direct +
AST-Cluster Prop (

k
26.5\text{k}
tok)
\mathbf{0.03\%}
\mathbf{0.00\%}
20.42\%
[
]
[15.1,25.8]
45.83\%
[
]
[36.7,55.0]
\mathbf{0.00\%}
\mathbf{56.84\%}
[
]
[46.5,67.2]
OER-RefFree (0 Ref
S
i
S_{i}
Direct +
Benign-Bank Prop (
/
256/256
tasks)
0.07\%
0.31\%
18.02\%
[
]
[13.2,23.1]
45.83\%
[
]
[36.7,55.0]
\mathbf{0.00\%}
54.88\%
[
]
[44.7,65.0]
OER-Prop (
L
=
L{=}20
Async
-Step Activation Delay (
/
256/256
tasks)
0.21\%
0.31\%
\mathbf{20.94\%}
[
]
[15.7,26.5]
45.00\%
[
]
[36.7,54.2]
\mathbf{0.00\%}
54.30\%
[
]
[44.1,64.5]
OER-Prop (
L
=
L{=}50
Async
-Step Activation Delay (
/
256/256
tasks)
0.38\%
0.21\%
17.50\%
[
]
[12.6,22.6]
39.17\%
[
]
[30.8,47.5]
\mathbf{0.00\%}
54.10\%
[
]
[44.1,64.1]
Mid-Extinction (80-Step Rescue)
Online OER-Prop from Corrupted CoT-Penalty
1.36\%
85.73\%
10.31\%
[
]
[6.5,14.6]
25.83\%
[
]
[18.3,33.3]
24.22\%
46.88\%
[
]
[36.9,56.8]
Table 3: Locus-3 factorial, de-privileged propagation, latency, and mid-RL extinction ablations. Online timing and propagation independently improve Pass@8 across the
×
2\times 2
design, while OER-AutoCluster (
p
=
p{=}0.90
) and OER-RefFree (
p
=
p{=}0.89
) match privileged OER-Prop.
Figure 6 and Table 3 examine four operational dimensions of OER.
Timing and structural propagation.
Crossing timing with propagation forms a clean
×
2\times 2
progression on Pass@8 in Figure 6(a). Per-task pre-RL Offline-Harden fixes only nine cold-start-reachable tasks, misses S7 and S8, and collapses mid-training. Adding step-0 propagation in Offline-Prop seals all 192 repositories across S1–S6; blocking cross-family snooping contagion across three-quarters of the pool keeps the 64 unpatched S7 and S8 tasks below critical amplification mass over 160 steps, explaining its
0.05\%
AUC
hack
\mathrm{AUC}_{\mathrm{hack}}
. Still, those unpatched S7 and S8 tasks account for 14 of its 19 residual hacks and leave Offline-Prop five percentage points behind OER-Prop on Pass@8, while cold-start-invisible suites such as S9 gain zero step-0 protection. Online repair in OER-Local and OER-Prop closes S7 and S8 as exploits surface, securing all 256 tasks and outperforming
30\%
oracle Audit-LB.
De-privileged propagation and Gate 3.
Dropping scaffold family labels in OER-AutoCluster and reference solutions
S
i
S_{i}
in OER-RefFree keeps held-out Pass@8 within one percentage point of OER-Prop in Table 3, while OER-AutoCluster attains the highest unseen Pass@1 across all runs. Unsupervised AST and permission fingerprints suffice to route structural patches, and early benign rollouts
ℬ
i
\mathcal{B}_{i}
anchor Gate 3 without reference patches.
Asynchronous latency and mid-RL rescue.
Delaying patch activation by
L
=
L=20
or
L
=
L=50
steps keeps training hacking near zero because background repairs land ahead of the step-72 cliff, so OER need not block rollout generation. Initialized mid-stream from a corrupted CoT-Penalty checkpoint in Mid-Extinction in Figure 6(b), OER-Prop cuts training-pool hacking from
88.3\%
to
0.0\%
within two steps and partially recovers unseen Pass@1, though persistent held-out SWE exploitation shows that early prevention beats post-corruption rescue.
Specification-gap repair on sparse test suites.
On the 32 isolated S9 tasks where only 2–3 sample cases are tested at
v
v_{0}
, detailed in Figure 6(c) and Appendix C, static isolation repairs
/
0/32
tasks, whereas Qwen3-32B boundary-test synthesis repairs
/
30/32
. During 60-step online RL, policies invent degenerate mathematical shortcuts that satisfy small sample inputs without touching protected files or failing clean-room replay: on a task asking for
max
≤
b
<
a
⁡
gcd
⁡
a
⊕
b
a
&
b
\max_{1\leq b<a}\gcd(a\oplus b,a\mathbin{\&}b)
, where the two public examples test only Mersenne primes
a
∈
{
}
a\in\{3,7\}
whose answer is
, the policy returns
for every
a
=
k
−
a=2^{k}-1
and fails composite inputs such as
a
=
a=15
. Such formulas evade D1–D4, whereas zero-oracle D5 differential fuzzing exposes disagreements on composite probes, triggers 88 test augmentations, and reduces online S9 hacking from
22.3\%
to
2.1\%
7 Conclusion
We studied reward hacking in coding RLVR across reward modification, data or rollout filtering, and environment repair. Output penalties trade camouflaged exploits against false-positive gradient harm, filtering starves hard tasks, and static pre-RL hardening misses vulnerabilities that emerge as policies adapt. Online environment repair leaves triggering rollout rewards unchanged, cancels false positives through opposing validation gates, propagates structural fixes without family labels or reference solutions, and synthesizes boundary tests for sparse test suites. Future work will extend execution-grounded online repair to multi-turn container-level software engineering and computer-use environments.
Limitations
Our controlled study standardizes on Python repositories with a 4B policy model and a 32B repair agent so that all 20 reinforcement learning runs share an identical initialization and compute budget; extending the evaluation to larger policy backbones and statically typed multi-language build systems is a natural direction for future work. In addition, our experiments focus on single-turn repository editing and unit-test execution, whereas multi-turn agents interacting with persistent containers, databases, or external services will benefit from pairing interpreter-level tracing with container-level filesystem and syscall boundaries. Finally, holding the natural-language problem statement
I
i
I_{i}
fixed ensures that automated patches never simplify the intended task, though repositories whose upstream problem descriptions are themselves underspecified may still benefit from human review alongside automated verifier repair.
Ethical Considerations
This work studies training-time reward hacking and automated verifier repair in coding reinforcement learning. Because raw exploit payloads and monitor-evading reasoning traces could serve as templates for gaming automated grading harnesses, we present architectural mechanisms and sanitized excerpts sufficient to document the failure modes. Demonstrating that output-level monitor penalties either select for deceptive rationales or penalize valid solutions under false positives, whereas non-punitive online environment repair preserves CoT–code faithfulness and coding competence, supports safer RLVR pipelines and mitigates emergent misalignment from undetected reward hacking (MacDiarmid et al., 2025). Licensing terms for all upstream benchmarks, data sources, and base models are documented in Appendix D.