# 原文存档｜RTS-Bench for Measuring Repeatability and Transfer After First Success in Open-Weight LLMs

> 来源：arXiv:2612.45009v1（cs.AI）　｜　日期：2026-12-28
> 原文链接：https://arxiv.org/abs/2612.45009
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

How much does a note saved at first success help a frozen language model solve the problem again or handle a variant? RTS-Bench clears history before each trial and randomizes memory interventions at the same solved checkpoint. Task-specific notes improve five-trial repeatability over length-matched shuffled notes on two Qwen models; the pooled Phi-4-mini estimate is inconclusive. On a shared roster, neither Qwen model shows a Holm-adjusted advantage over shuffle for failure-only Reflexion, frozen-bank ExpeL, or A-MEM with within-task updates, and ExpeL lowers Qwen4 end-to-end retention relative to stateless search. On Qwen4’s pooled solved math pairs, rewritten and scrubbed notes yield larger single-trial gains on originals than variants in exploratory comparisons with shuffle and clear. In a pre-registered synthetic rule-invalidation stress-test with zero blind recovery, Phi-4-mini shows Holm-adjusted stale-rule overrides over clear and a rule-validity interaction, attenuating toward ceiling on stronger models. A single passing probe can admit harmful notes. Strict paired gating raises the ratio of favorable to unfavorable acceptance rates but rejects most favorable cases; with two probes per arm, an online tie rule costs four probes per solved task without a reliable pooled gain over keeping all notes.
Keywords:
LLM Evaluation, Agent Memory, Repeatability, Counterfactual Replay, Test-Time Adaptation
1 Introduction
Frozen language models can solve hard reasoning problems after iterative search using verifier feedback or distilled notes (Madaan et al., 2023; Shinn et al., 2023; Suzgun et al., 2026; Zhang et al., 2026b; Ouyang et al., 2026). Yet one verified success after multiple attempts can mask severe cold-start instability (fixed-difficulty example in Appendix A). Evaluating whether external memory helps repeatability therefore requires separating persistent reuse from task selection and sampling variance.
Prior suites address separate pieces of this problem. Repeated-trial and revision benchmarks—
τ
\tau
-bench (Yao et al., 2025), reliability audits (Rabanser et al., 2026), and RefineBench (Lee et al., 2026)—omit freezing external state at first success. Streaming-memory and evolving-harness benchmarks—MemoryBench (Ai et al., 2026), MemoryAgentBench (Hu et al., 2026), Evo-Memory (Wei et al., 2025), EvoMemBench (Wang et al., 2026), and EvoHarnessBench (Ke et al., 2026)—follow policy-specific trajectories, so solved task sets and contexts diverge. Failed-trace debuggers such as CAR and AgenTracer (Shah, 2026; Zhang et al., 2026a) intervene inside failed traces with prior history intact. None combines freezing external state at first verified success, clearing history before every trial, and swapping interventions at identical checkpoints.
Figure 1: Search ends at first success. Each repeat or variant starts with an empty history. Only the gated policy tests a nonempty recipe in one unscored cold trial. A pass adds it to the list. Failure or no proposal preserves the prior list, possibly empty. Below, replacing logic puzzles with candidate math originals yields the Qwen3-VL-8B replay roster. We separate immediate solves from recoveries (Appendix J).
Consider a saved program that passes every repeat. Its exact text may suffice on the original and mislead the solver after a change to the problem. Even an unrelated note changes prompt length. And a single validation success on an easy task may conceal a drop in reliability. These possibilities call for interventions at the same checkpoint, a common scale for originals and variants, and a comparison with clearing memory (Figure 1).
RTS-Bench measures joint solve-and-retain rates, then swaps interventions at identical solves. Kept notes beat length-matched shuffle on both Qwen models after Holm correction, while Phi-4-mini is inconclusive; cached programs lead on Code but never exceed keep on calibrated math variants. On a shared roster, adapted memory systems show no adjusted gain over stateless search, and Qwen4 loses retention under ExpeL. On pooled solved Qwen4 math pairs, rewritten and scrubbed notes leave larger single-trial gains on originals than variants, and a rule-invalidation stress-test (Appendix O) isolates stale-rule overrides from scrubbed notes off ceiling. We also ask what paired probes reveal about keeping a note.
We make five contributions.
1	1. Controlled checkpoint replay (Sec. 5). Swap kept, cleared, length-matched shuffled, and cached arms in randomized order at identical first-success checkpoints.

2	2. Dual-denominator protocol and retry ceiling (Sec. 3). Pair full-roster scoring (unsolved
=

=0

) with conditional replay and bound feedback-only retries.

3	3. External memory, transfer, and leakage audits (Sec. 6). Test Reflexion, ExpeL, and A-MEM under unified sandboxing, cross-model transfer, and blind note-only recovery checks.

4	4. Matched-exponent transfer test (Sec. 3, 7). Compare originals and variants at matched exponents vs. shuffled and cleared controls, noting what non-uniformity leaves open; add a pre-registered rule-invalidation stress-test isolating stale-procedure fixation (Appendix O).

5	5. Counterfactual gating analysis (Sec. 3, 7). Derive the risk of harmful admission and a signed shift in selection bias. Show why probe counts cannot identify tie utility and measure the cost of paired probes.

2 Related Work
Table 5 (Appendix B) compares protocols by state timing, shared checkpoints, and denominators: consistency suites omit first-success freezing, streaming suites follow policy-specific trajectories, and failed-trace debuggers retain prior history. Memory agents (Shinn et al., 2023; Zhao et al., 2024; Xu et al., 2025; Zhang et al., 2026b; Suzgun et al., 2026; Ouyang et al., 2026) motivate testing what saved content adds once task and checkpoint are fixed. RTS-Bench freezes
μ
⋆
\mu^{\star}
at first success, clears history, and swaps arms at identical checkpoints.
3 Protocol and Theoretical Analysis
Let a frozen model
ℳ
\mathcal{M}
and harness
ℋ
\mathcal{H}
attempt a task
x
x
with binary verifier
V
x
V_{x}
. Definition 1 formalizes how we separate search from repeatability and transfer.
Definition 1 (Two-Phase Longitudinal Evaluation).
(1) Phase 1 (Search,

≤
R
max
=
\leq R_{\max}{=}10
rounds): Initialize
μ
=
∅
h
=
[
]
\mu_{0}{=}\emptyset,h_{0}{=}[\,]
. For
r
=
…
R
max
r{=}1,\dots,R_{\max}
, sample
y
r
∼
ℋ
⁡
ℳ
x
h
r
−
μ
r
−
y_{r}\sim\mathcal{H}(\mathcal{M},x,h_{r-1},\mu_{r-1})
and check
V
x

y
r
V_{x}(y_{r})
. If
V
x

y
r
=
V_{x}(y_{r}){=}0
and
r
<
R
max
r{<}R_{\max}
, update history
h
r
h_{r}
and state
μ
r
\mu_{r}
according to the policy and continue. At the first
V
x

y
r
=
V_{x}(y_{r}){=}1
, apply any policy-specific first-success update to produce frozen state
μ
⋆
\mu^{\star}
, record
RTS
⁡
x
=
r
\mathrm{RTS}(x){=}r
, and stop. If all
R
max
R_{\max}
rounds fail, set
RTS
⁡
x
=
∞
\mathrm{RTS}(x){=}\infty
, skip Phase 2 cold starts, and score zero in full-roster retention and transfer. (2) Phase 2a (Retention,
K
=
K{=}5
): Clear history while holding
μ
⋆
\mu^{\star}
fixed and count passes
C
x
∈
{
…
}
C_{x}\in\{0,\dots,5\}
(unsolved

=
=0
), writing
E
i
≜
{
RTS
i
≤
R
max
}
E_{i}\triangleq\{\mathrm{RTS}_{i}\leq R_{\max}\}
, for both the full-roster rate and the conditional rate among solved tasks:

CS
exact

@

\displaystyle\mathrm{CS}_{\mathrm{exact}}@10
=
N
−
∑
i
=
N
𝕀
[
E
i
∧
C
x
i
=
K
]
\displaystyle=N^{-1}\sum_{i=1}^{N}\mathbb{I}[E_{i}\land C_{x_{i}}{=}K],

P
^

C
x
=
∣
RTS
≤
\displaystyle\hat{P}(C_{x}{=}5\mid\mathrm{RTS}{\leq}10)

=
∑

i
𝕀
[
E

i
∧
C

x
i
=
K
]
∑
i
𝕀
⁡
[
E
i
]
\displaystyle=\frac{\sum_{i}\mathbb{I}[E_{i}\land C_{x_{i}}{=}K]}{\sum_{i}\mathbb{I}[E_{i}]}.

We also report unbiased
pass
^
k
=
N
−

∑
i
C
x
i
k
/
k
\widehat{\mathrm{pass}}^{k}=N^{-1}\sum_{i}\binom{C_{x_{i}}}{k}/\binom{5}{k}
(Yao et al., 2025), distinct from
pass

@

k
\mathrm{pass}\text{@}k
(Chen et al., 2021). (3) Phase 2b (Transfer,
trials): Pass
μ
⋆

x
\mu^{\star}(x)
to three empty-history trials on paired variant
x
′
x^{\prime}
; transfer succeeds iff all three pass. Every task with a paired variant enters the denominator, with unsolved originals scored as zero.
Three formal results guide our empirical tests: Proposition 1 bounds expected gains from feedback-only retries, Proposition 2 defines a matched-exponent Query-Conditional Binding gap (
Δ
QCB
k
\Delta_{\mathrm{QCB}}^{(k)}
) for variant transfer, and Theorem 1 motivates Paired Counterfactual Abstention (PCA; strict rule PCA-Strict and online tie-breaker PCA-Online, Algorithm 1).
Proposition 1 (Feedback-only retention ceiling).
Fix task
x
x
with stateless pass probability
p
p
. If retry solves within
R
R
rounds with probability
s
≤
s\leq 1
and both retry and raw reset to
K
K
i.i.d.
Bernoulli
⁡
p
\mathrm{Bernoulli}(p)
cold starts after solving, then for
Z
h
=
𝕀
[
RTS
h
≤
R
∧
C
x
=
K
]
Z_{h}=\mathbb{I}[\mathrm{RTS}_{h}\leq R\land C_{x}{=}K]

𝔼
⁡
[
Z
retry
−
Z
raw
∣
x
]
\displaystyle\mathbb{E}[Z_{\rm retry}-Z_{\rm raw}\mid x]

=
s
−
[
−
−
p
R
]

p
K
\displaystyle=\bigl(s-[1-(1-p)^{R}]\bigr)p^{K}

≤
−
p
R

p
K
\displaystyle\leq(1-p)^{R}p^{K}.

For
R
=
K
=
R{=}10,K{=}5
, the bound peaks at
p
=
K
/
R
+
K
=
/
p{=}K/(R+K){=}1/3
:

max
p
∈
[
]
⁡
−
p

p
=
/

/
≃
×
−
\max_{p\in[0,1]}(1-p)^{10}p^{5}=(2/3)^{10}(1/3)^{5}\simeq 7.1364\times 10^{-5}.

Remark. If retry and raw solve with equal probability, the expected difference is zero. Equation (4) bounds expected gains; finite samples may exceed it, and persistent state violates its premise (Appendix A).
Proposition 2 (Matched-exponent transfer contrast).
Fix a solved pair
x
x
′
(x,x^{\prime})
, state
μ
\mu
distilled from
x
x
, and baseline
b
∈
{
shuffle
clear
}
b\in\{\texttt{shuffle},\texttt{clear}\}
. For matched exponent
k
∈
{
}
k\in\{1,3\}
, let
O
μ
k
=
C
x
μ
k
/
k
O_{\mu}^{(k)}=\binom{C_{x,\mu}}{k}/\binom{5}{k}
and
V
μ
k
=
C
x
′
μ
′
k
/
k
V_{\mu}^{(k)}=\binom{C^{\prime}_{x^{\prime},\mu}}{k}/\binom{3}{k}
, and define the Query-Conditional Binding gap

Δ
QCB
k

μ
b
≜
𝔼
⁡
[
O
μ
k
−
O
b
k
−
V
μ
k
−
V
b
k
]
\Delta_{\mathrm{QCB}}^{(k)}(\mu;b)\triangleq\mathbb{E}\!\bigl[(O_{\mu}^{(k)}-O_{b}^{(k)})-(V_{\mu}^{(k)}-V_{b}^{(k)})\bigr].

Under equal mean per-trial gains (
𝔼
⁡
[
p
x
μ
−
p
x
b
]
=
𝔼
⁡
[
p
x
′
μ
−
p
x
′
b
]
\mathbb{E}[p_{x,\mu}-p_{x,b}]=\mathbb{E}[p_{x^{\prime},\mu}-p_{x^{\prime},b}]
Δ
QCB

μ
b
=
\Delta_{\mathrm{QCB}}^{(1)}(\mu;b)=0
even when baseline difficulties differ. All-success rates depend nonlinearly on both baseline and exponent. Equal per-trial gains can therefore produce a gap at
/
5/5
versus
/
3/3
, or even at matched
/
3/3
(Appendix A). We use
k
=
k{=}1
for the additive question and
k
=
k{=}3
for exploratory stability comparisons. A nonzero gap alone cannot distinguish query-specific cues, differences in procedural applicability, or donor interference under shuffle.
Figure 2: Full-suite rescoring lowers Qwen3 Code retention. Fresh replay favors keeping notes over shuffle. (a) Hatched bars show historical sampled-test retention (

≤
\leq 15
tests). Adjacent solid bars use the full suite on the same programs. Labels show gated full-suite rates. (b) Randomized Qwen3 replay at solved checkpoints. The answer arm supplies up to 3,800 characters of the first accepted program, and every branch generates fresh programs scored on the full suite.
Theorem 1 (Harmful-memory paradox, signed selection shift, and tie-break non-identifiability).
At solved checkpoint
x
x
, let
p

x
p_{0}(x)
and
p

x
p_{1}(x)
be cold-start pass probabilities under a fallback state
∅
\emptyset
and candidate state
μ
\mu
. Conditional on
p

x
p

x
(p_{0}(x),p_{1}(x))
, probes
Y
b
∼
Bernoulli
⁡
p
b
Y_{b}\sim\mathrm{Bernoulli}(p_{b})
and
K
K
fresh disjoint evaluation trials are mutually independent. This binary choice matches gated_mem on first-round solves (empty prior list
L
=
∅
L{=}\emptyset
) and Algorithm 1; when a nonempty failure list
L
L
exists, gated_mem retains
L
L
on rejection (with
p
p_{0}
representing
L
L
) and skips validation for empty proposals.
1	1. Harmful-memory acceptance: Single-trial gating (1-Gate) accepts μ
\mu

iff Y

=

Y_{1}{=}1

. When 0
<
p

<
p

0<p_{1}<p_{0}

, it admits μ
\mu

with probability p

p_{1}

, incurring strictly positive expected loss L

g

x

=
p

p
K

−
p
K

L_{\rm 1g}(x)=p_{1}(p_{0}^{K}-p_{1}^{K})

(example in Appendix A).

2	2. Ease-selection bias: For non-degenerate p

p_{0}

and 𝔼
⁡
[
p

]

>

\mathbb{E}[p_{1}]{>}0

, 𝔼
⁡
[
p

∣
Y

=

]

−
𝔼
⁡
[
p

]

=
Cov
⁡
p

p

/
𝔼
⁡
[
p

]

\mathbb{E}[p_{0}\mid Y_{1}{=}1]-\mathbb{E}[p_{0}]=\mathrm{Cov}(p_{0},p_{1})/\mathbb{E}[p_{1}]

, which is strictly positive under p

≡
p

p_{1}\equiv p_{0}

3	3. Signed shift under strict gating. Strict PCA (PCA-Strict) accepts iff Y

=
∧
Y

=

Y_{1}{=}1\land Y_{0}{=}0

, scaling harmful acceptance by (
−
p

(1-p_{0})

. Under d

Q

∝
p

d

P

\mathrm{d}Q\propto p_{1}\,\mathrm{d}P

(with 𝔼
Q

[
−
p

]

>

\mathbb{E}_{Q}[1-p_{0}]>0

and Var
Q

p

>

\mathrm{Var}_{Q}(p_{0})>0

5	𝔼
[
p

∣
Y

=
Y

=
]

\displaystyle\mathbb{E}[p_{0}\mid Y_{1}{=}1,Y_{0}{=}0]

=
𝔼
⁡
[
p

∣
Y

=

]

−
Var
Q

p

𝔼
Q

[
−
p

]

\displaystyle=\mathbb{E}[p_{0}\mid Y_{1}{=}1]-\frac{\mathrm{Var}_{Q}(p_{0})}{\mathbb{E}_{Q}[1-p_{0}]}

<
𝔼
⁡
[
p

∣
Y

=

]

\displaystyle<\mathbb{E}[p_{0}\mid Y_{1}{=}1].

13	The signed shift need not reduce absolute bias. Under p

≡
p

p_{1}\equiv p_{0}

with 𝔼
⁡
[
p

−
p

]

>

\mathbb{E}[p_{0}(1-p_{0})]{>}0

, 𝔼
[
p

∣
Y

=
Y

=
]

\mathbb{E}[p_{0}\mid Y_{1}{=}1,Y_{0}{=}0]

falls below 𝔼
⁡
[
p

]

\mathbb{E}[p_{0}]

iff Cov
⁡
p

p

−
p

<

\mathrm{Cov}(p_{0},p_{0}(1-p_{0}))<0

14	4. Tie utility and non-identifiability: For m
m

paired probes per arm C
b

∼
Binomial
⁡
m
p
b

C_{b}\sim\mathrm{Binomial}(m,p_{b})

and w
⁡
p

=
p
c

−
p

m
−
c

w(p)=p^{c}(1-p)^{m-c}

, accepting on tie C

=
C

=
c

C_{1}{=}C_{0}{=}c

improves expected K
K

-trial retention iff
16	Ψ
m
c
K

≜
𝔼

⁡
[
w
⁡
p

w

p

p
K

−
p
K

]

>

\displaystyle\Psi_{m,c,K}\triangleq\mathbb{E}\!\bigl[w(p_{1})w(p_{0})(p_{1}^{K}-p_{0}^{K})\bigr]>0.

19	For any m
≥

m\geq 1

and K
>
m

K>m

, sgn
⁡
Ψ
m
c
K

\mathrm{sgn}(\Psi_{m,c,K})

is not identifiable from (
C

C

(C_{1},C_{0})

alone via shifted Legendre perturbations of degree m
+
K

m+K

. Under uniform-sign shifts (p

≥
p

p_{1}\geq p_{0}

or p

≤
p

p_{1}\leq p_{0}

a.s.), weak sign preservation holds with strict sign equality iff Pr
⁡
p

≠
p

=

\Pr(p_{1}{\neq}p_{0}){=}0

or Pr
⁡
p

≠
p

∧
w
⁡
p

w

p

>

>

\Pr(p_{1}{\neq}p_{0}\land w(p_{1})w(p_{0}){>}0){>}0

. Appendix A gives the coupling proof, boundary counterexample, and m
=

m{=}2

heuristic Δ
hi

=

𝔼

[
p

p

p

−
p

]

\Delta_{2}^{\rm hi}=2\mathbb{E}[p_{1}p_{0}(p_{1}-p_{0})]

(not Bayes-optimal for K
>
m

K>m

Algorithm 1 PCA-Online and PCA-Online-Hi (diagnostic counterfactual tie-break,
O
⁡
O(1)
state)
1:  Initialize
N
+
N
−
←
N_{+},N_{-}\leftarrow 0
(and
N
+
hi
N
−
hi
←
N_{+}^{\rm hi},N_{-}^{\rm hi}\leftarrow 0
for
m
=
m{=}2
2:  for each newly solved task
x
t
x_{t}
with candidate
μ
t
\mu_{t}
do
3:   Draw
m
m
empty-history probes per arm (

m
2m
probes total):
C
t
C_{1,t}
under
μ
t
\mu_{t}
C
t
C_{0,t}
under
∅
\emptyset
4:   if
C
t
>
C
t
C_{1,t}>C_{0,t}
then
5:    accept
μ
t
\mu_{t}
6:   else if
C
t
<
C
t
C_{1,t}<C_{0,t}
then
7:    abstain (
∅
\emptyset
8:   else if
C
t
=
C
t
>
C_{1,t}=C_{0,t}>0
then
9:    if (
N
+
>
N
−
N_{+}>N_{-}
for PCA-Online) or (
N
+
hi
>
N
−
hi
N_{+}^{\rm hi}>N_{-}^{\rm hi}
for PCA-Online-Hi,
m
=
m{=}2
) then
10:     accept
μ
t
\mu_{t}
11:    else
12:     abstain (
∅
\emptyset
13:    end if
14:   else
15:    abstain (
∅
\emptyset
{
=
0{=}0
tie}
16:   end if
17:   Update after decision:
N
+
+
=
𝕀
[
C
t
>
C
t
]
N_{+}\mathrel{+}=\mathbb{I}[C_{1,t}>C_{0,t}]
N
−
+
=
𝕀
[
C
t
>
C
t
]
N_{-}\mathrel{+}=\mathbb{I}[C_{0,t}>C_{1,t}]
; for
m
=
m{=}2
, also
N
+
hi
+

=
𝕀
⁡
[
C
t
=
C
t
=
]
N_{+}^{\rm hi}\mathrel{+}=\mathbb{I}[C_{1,t}{=}2,C_{0,t}{=}1]
and
N
−
hi
+

=
𝕀
⁡
[
C
t
=
C
t
=
]
N_{-}^{\rm hi}\mathrel{+}=\mathbb{I}[C_{1,t}{=}1,C_{0,t}{=}2]
18:  end for
Voting, tie-breaking, and fallback rules.
Each five-trial checkpoint yields 5 (
m
=
m{=}1
:
→
/
1{\to}4/4
; 5,870) or 10 (
m
=
m{=}2
:
→
/
2{\to}3/3
; 11,740) folds from keep/clear. Probes and holdouts are disjoint within each fold but recur across folds. 1-Gate accepts iff
Y
=
Y_{1}{=}1
and 1-G2 iff
C
=
C_{1}{=}2
; else
∅
\emptyset
. PCA-Strict (

m
2m
probes) accepts iff
C
>
C
C_{1}{>}C_{0}
, abstaining on
C
≤
C
C_{1}{\leq}C_{0}
. PCA-Online (PO1, PO2) accepts
C
>
C
C_{1}{>}C_{0}
, abstains on
C
<
C
C_{1}{<}C_{0}
and
=
0{=}0
, and accepts positive ties (
=
=
1{=}1,2{=}2
) iff prior counts give
N
+
>
N
−
N_{+}{>}N_{-}
(order-dependent; updated post-decision;
N
+
=
N
−
N_{+}{=}N_{-}
abstains). PCA-Online-Hi (PO

hi

{}_{2}^{\rm hi}
m
=
m{=}2
) uses
N
+
hi
>
N
−
hi
N_{+}^{\rm hi}{>}N_{-}^{\rm hi}
from
vs.
(100 streams, seed 20261031).
4 Benchmark Design and Safeguards
Table 1: Cross-model randomized replay replicates note-specific retention on Qwen4-35B-A3B and Code answer-cache gains across models, while narrowing Phi-4-mini’s historical candidate-pair keep-versus-shuffle gap to non-significance. Fresh length-matched four-branch trials at solved gated checkpoints for Phi-4-mini (
n
=
n{=}175
originals,
variants) and Qwen4-35B-A3B (
n
=
n{=}138
originals,
variants), complementing Qwen3-VL-8B in Table 14a. G/L counts gains/losses favoring keep;
p
p_{2}
is exact two-sided and unadjusted (Holm families in Appendix H).
(a) Fresh replay at matched Phi-4-mini checkpoints

Success rate (
↑
\uparrow
Keep vs. clear
Keep vs. shuffle
Slice (endpoint)
n
n
Clear
Shuffle
Keep
Answer
G/L
p
p_{2}
G/L
p
p_{2}
Main Math (Orig.)
3/6
4/3
Main Math (Var. 3/3)
3/2
3/2
Candidate pairs (Orig.)
11/1
8/6
Candidate pairs (Var. 3/3)
8/8
6/8
Full-suite Code
7/3
6/3
All math originals
14/7
12/9
All originals (incl. Code)
21/10
18/12
(b) Fresh replay at matched Qwen4-35B-A3B checkpoints

Success rate (
↑
\uparrow
Keep vs. clear
Keep vs. shuffle
Slice (endpoint)
n
n
Clear
Shuffle
Keep
Answer
G/L
p
p_{2}
G/L
p
p_{2}
Main Math (Orig.)
14/8
16/6
Main Math (Var. 3/3)
1/3
1/6
Candidate pairs (Orig.)
2/0
2/1
Candidate pairs (Var. 3/3)
5/0
6/0
Full-suite Code
15/5
12/3
All math originals
16/8
18/7
All originals (incl. Code)
31/13
30/10
To calibrate task difficulty, we probe each model with five stateless attempts and retain mixed-outcome tasks across low, middle, and high bins without reallocating shortages (Appendix C). Domains. Our benchmark covers three verifiable reasoning domains. Competition math draws from AIME (1983–2025), MATH-Hard (Hendrycks et al., 2021), and MATH-Perturb Simple/Hard pairs (Huang et al., 2025), audited against a sealed holdout set. Competitive programming draws from LiveCodeBench (release_v5+ ) (Jain et al., 2025): original historical runs used sampled private tests under python -I and resource limits without OS-level isolation, whereas all full-suite rescoring, fresh replay, shared-panel, and external-memory runs execute inside an unprivileged Linux sandbox combining Landlock ABI v4, seccomp-bpf, no_new_privs, and resource limits against full archived suites (details and containment checks in Appendices B.2 and H). Logic puzzles draw from ZebraLogic (Lin et al., 2025) with disjoint same-size variants. Separate candidate math pairs (math_iso) combine GSM-Symbolic p2 (Mirzadeh et al., 2025), Putnam-AXIOM (Gulati et al., 2025), and MATH-Perturb Level-5 pairs so that structural perturbations (
CS
hard

_

transfer

@

\mathrm{CS}_{\mathrm{hard\_transfer}}@10
) and novel logic twins (
CS
novel

_

transfer

@

\mathrm{CS}_{\mathrm{novel\_transfer}}@10
) stay distinct.
Policies and evaluation. Our internal ladder compares five policies across three calibrated open-weight models: stateless raw, feedback-only retry, failure-note fail_mem, recipe-storing proc_mem, and validation-gated gated_mem. In Section 6, we add Reflexion (Shinn et al., 2023), ExpeL (Zhao et al., 2024), and A-MEM (Xu et al., 2025) under one unified vLLM runtime with full-suite sandboxed Code verification from round one. Paired binary comparisons use exact McNemar tests with Holm adjustment and paired bootstrap confidence intervals (full protocol and power analysis in Appendix M).
5 Full-Policy Results, Full-Suite Rescoring, and Checkpoint Replay
Across the calibrated rosters for Phi-4-mini, Qwen3-VL-8B, and Qwen4-35B-A3B (Tables 6–8, Appendix B), end-to-end policy gains depend strongly on both task mix and test strictness. Under our original sampled programming harness, Qwen3-VL-8B showed clear pooled gains for procedural and gated memory over stateless search. To test whether those gains depend on roster composition, we evaluated a six-model shared panel and observed large ordering shifts across domains. Rescoring the archived programming completions inside our unprivileged Linux sandbox with early stopping across complete suites (Figure 2a; Table 13, Appendix B) confirms high agreement with the historical judge, yet stricter test suites trim proc_mem retention on Qwen3-VL-8B and shift the programming-only gating contrast into sensitivity territory; without programming tasks, Qwen3’s combined math and logic gains are no longer significant (Appendix H). Because these runs remain end-to-end across distinct search trajectories, they cannot isolate whether saved notes cause repeatability gains.
Figure 3: Cached answers lead in Qwen4 replay. Matched Qwen4 notes have a directional advantage over shuffled Qwen4 notes on both recipients. (a) Each policy uses its own solved subset of shared120. (b) Adjacent shuffle and keep bars hold recipient and author fixed on common solves. Neither contrast clears Holm correction. Dashed lines show Qwen4’s own keep rates for context.
Table 2: Qwen4 retains fewer tasks with ExpeL than with stateless search. Neither Qwen shows an adjusted keep advantage over shuffle for the three adaptations. End-to-end (E2E) rates use all 120 tasks, with unsolved scored zero.
Δ
\Delta
compares each policy with raw. Ret. lists 5/5 counts and rates.
P
k
P_{k}
denotes
pass
^
k
\widehat{\mathrm{pass}}^{k}
. Tokens include amortized warm-up. Replay uses each policy’s solved tasks (
n
n
). K, S and A denote keep, shuffle and answer. Differences are in pp with two-sided
p
p
in parentheses. Holm families per model cover four E2E comparisons against raw and eight replay comparisons against clear or shuffle. A
−
K is unadjusted. Blind recovery uses nonempty notes only. †See Appendix H for empty states.

End-to-end on shared120 (%)
Replay (5/5, %) and blind recovery (%)
Policy
Sol.
Ret. (%)
P
P_{1}
P
P_{3}
Tok (k)
Δ
\Delta
p
H
p_{\rm H}
n
n
Clr
Shf
Keep
Ans
K
−
S (
p
H
p_{\rm H}
A
−
K (
p
p_{2}
Blind
(a) Qwen4-35B-A3B (warm-up totals: ExpeL 267.6k, A-MEM 286.2k tokens)
raw
—
—
—
—
—
—
—
—
—
proc_mem
−
+
+7.8
+
+14.7
Reflexion†
−
+
+1.0
+
+18.6
ExpeL
−
+
+0.0
+
+19.8
A-MEM
−
+
+0.0
+
+13.1
(b) Qwen3-VL-8B (warm-up totals: ExpeL 332.5k, A-MEM 360.1k tokens)
raw
—
—
—
—
—
—
—
—
—
proc_mem
+
+2.5
+
+7.6
+
+18.2
Reflexion†
−
+
+3.1
+
+23.4
ExpeL
−
+
+1.6
+
+16.1
A-MEM
+
+2.5
+
+7.8
+
+29.7
<
<
Randomized four-branch checkpoint replay.
At fixed first-success checkpoints, we randomize four arms (Table 1, Figure 2b). Kept notes beat both controls after Holm correction on Qwen3-VL-8B and beat shuffle on Qwen4-35B-A3B. The Qwen4 contrast with clear misses the nine-test threshold. Both models gain on recoveries. On Phi-4-mini, pooled intervals span zero. Fresh replay narrows the candidate-original keep advantage over shuffle to non-significance, with trial order and resampling changing alongside length matching. Cached programs lead on full-suite Code (Holm on Phi and Qwen3, directional on Qwen4). On the six calibrated math variant cells, cache rates are at most those of keep. Appendix B reports recalibration and longer search, and Appendix H details inference.
Figure 4: Single-trial gains can differ between originals and variants. Gate performance depends on the comparator. (a) Markers show
Δ
QCB
\Delta_{\rm QCB}^{(1)}
with unadjusted task-level 95% percentile intervals. Rewrite includes scrubbing. The last row uses historical Qwen3 math pairs. All other rows use solved v6 pairs. (b) Each of ten folds uses two probes per arm and three other trials for scoring. Trials recur across folds. A-M denotes A-MEM. Table 4 defines the rules.
Table 3: Original minus variant gains (pp) at matched exponents. O/V give original and variant rates, then gains against shuffle. Each gap uses shuffle (S) or clear (C). Parentheses give unadjusted two-sided paired
t
t
-test
p
p
n
−
n{-}1
df).
k
=
k{=}1
targets mean per-trial gains and
k
=
k{=}3
is exploratory. For rewritten and scrubbed Qwen4 math notes (first row), 95% task percentile intervals are
[
]
[0.46,9.54]
vs. S and
[
]
[0.79,8.83]
vs. C at
k
=
k{=}1
(component sensitivity in Table 19). R denotes abstract_keep.
Cohort / Slice
n
n
Arm
O/V (%)
Δ
\Delta
O/
Δ
\Delta
V
k
=
k{=}1
, S (
p
p
k
=
k{=}1
, C (
p
p
k
=
k{=}3
, S (
p
p
k
=
k{=}3
, C (
p
p
(a) Clean variant_cohort_227 (5-arm randomized length-matched replay)
Q4 Math
R
94.1/82.7
+
/
−
+3.0/{-}1.9
+
+4.9
+
+4.8
+
+10.9
+
+9.2
Q4 Math
Keep
93.1/83.3
+
/
−
+2.0/{-}1.2
+
+3.2
+
+3.2
+
+9.1
+
+7.4
Q4 Math
Answer
94.9/67.7
+
/
−
+3.8/{-}16.9
+
+20.6
<
<
+
+20.6
<
<
+
+34.0
<
<
+
+32.4
<
<
Q4 GSM-Symb. P2
R
95.6/92.7
+
/
−
+4.4/{-}3.3
+
+7.7
−
+
+17.8
−
Q4 MATH-Perturb
R
93.5/78.2
+
/
−
+2.4/{-}1.2
+
+3.6
+
+7.8
+
+7.7
+
+13.8
Q4 Logic twins
R
81.3/82.2
+
/
+
+1.0/{+}11.1
−
−
−
−
Q4 Logic twins
Keep
77.0/73.9
−
/
+
-3.3/{+}2.8
−
−
−
−
Q3 Math
R
85.2/69.8
+
/
+
+3.9/{+}0.7
+
+3.2
+
+1.6
+
+0.6
−
Q3 Math
Answer
87.1/36.0
+
/
−
+5.8/{-}33.1
+
+38.9
<
<
+
+37.3
<
<
+
+45.2
<
<
+
+40.1
<
<
(b) Exploratory comparison on historical v4/v5 math+iso variants (4-arm)
Qwen3 (v4)
Keep
77.9/56.4
+
/
+
+9.4/{+}0.0
+
+9.4
+
+2.8
+
+21.2
+
+22.9
Qwen3 (v4)
Answer
75.6/29.4
+
/
−
+7.1/{-}27.0
+
+34.0
<
<
+
+27.4
<
<
+
+38.2
<
<
+
+40.0
<
<
Phi (v5)
Keep
51.7/34.8
+
/
−
+0.3/{-}3.7
+
+4.0
+
+5.5
+
+4.1
+
+7.0
Qwen4 (v5)
Keep
72.4/66.7
+
/
−
+6.9/{-}1.2
+
+8.1
−
+
+3.1
−
6 External Memory and Transfer
We use full-suite Code verification from round one for all systems under the same vLLM runtime (Appendix H).
External-memory baselines (shared120).
On shared120 (40 tasks per domain), Reflexion writes only after failure. ExpeL freezes episodes and rules from 60 disjoint warm-up tasks. A-MEM adds a within-task overlay to a frozen graph (Appendix B.3.1). No adaptation shows a Holm-adjusted advantage over raw end-to-end or over shuffle in replay on either Qwen. ExpeL and A-MEM have the same observed rates as shuffle on Qwen4 and have positive point estimates on Qwen3. These tests establish neither equivalence nor inferiority. Across all eight policy-specific solved sets, the answer arm has the highest observed replay rate. Qwen4 ExpeL loses ground to raw end-to-end (Table 2).
Cross-model note transfer.
On common solves, matched Qwen4 notes lead shuffled Qwen4 notes directionally on both recipients (Figure 3b, Table 17). Holding the author fixed tests task matching and leaves the effect of switching authors unresolved.
Rewriting and blind recovery.
On variant_cohort_227, a greedy rewrite followed by rule-based scrubbing yields abstract_keep. It operates on each solved original before variant testing. On Qwen4’s solved math pairs, these notes outperform shuffle on original 5/5 before adjustment. The pooled variant 3/3 contrast shows no adjusted advantage. A blind probe still recovers some answers despite zero detector hits (Table 18, Figure 9).
Table 4: Held-out retention (%) under one or two probes per arm. Probes and holdouts are disjoint within each split. Trials recur across the five or ten splits of a checkpoint. 1-G requires every keep probe to pass. Strict requires more keep than clear passes. PO uses Algorithm 1 (100 streams). Harm-proxy acceptance (%) and signed selection bias (SB, pp) are shown as 1-G/Strict at
m
=
m{=}1
. Group rows weight cohort statistics by checkpoint count (Appendix H). Q4 pair denotes the two selected Qwen4 cohorts, ExpeL and A-MEM.

m
=
m{=}1
, held-out 4/4
m
=
m{=}2
, held-out 3/3
Cohort
n
n
Clr
Keep
1-G
Strict
PO1
Harm
SB
Clr
Keep
1-G2
Strict
PO2
PO

hi

{}_{2}^{\rm hi}
v4 Q3 gated
72.5/12.5
+
/
−
+12.3/{-}4.4
v5 Phi gated
62.1/16.7
+
/
−
+9.0/{-}0.8
v5 Q4 gated
78.8/9.1
+
/
−
+10.4/{-}12.9
v6 Phi proc.
50.0/16.7
+
/
−
+9.1/{-}9.1
v6 Q3 proc.
70.4/11.1
+
/
−
+8.5/{-}23.4
v6 Q3 Reflexion
92.3/30.8
+
/
−
+11.9/{-}10.6
v6 Q3 ExpeL
87.5/18.8
+
/
−
+11.5/{-}26.1
v6 Q3 A-MEM
51.3/2.6
+
/
−
+7.1/{-}21.1
v6 Q4 proc.
73.7/18.4
+
/
−
+10.0/{-}21.9
v6 Q4 Reflexion
85.7/22.9
+
/
−
+11.7/{-}14.2
v6 Q4 ExpeL
89.8/5.1
+
/
−
+11.7/{-}20.1
v6 Q4 A-MEM
71.7/11.3
+
/
−
+10.6/{-}16.8
Q4 pair
80.9/8.2
+
/
−
+11.2/{-}18.5
Other 10
72.9/15.5
+
/
−
+10.3/{-}12.2
Pooled (all 12)
74.2/14.2
+
/
−
+10.5/{-}13.2
7 Transfer Gaps and Gating Decisions
Of the tasks Qwen4 retained under raw, ExpeL lost 20. It solved each during search and failed on subsequent repeats. On that post hoc subset, clear and keep replay each retain 55%. The system-level loss cannot be attributed to reading the notes alone.
Single-trial gains.
On 160 solved Qwen4 math pairs, rewritten and scrubbed notes show a larger mean gain on originals than variants against both controls at
k
=
k{=}1
(Table 3, Figure 4a). These are exploratory task-level tests under the observed assignment. We have no documented advance choice of model, arm and slice. Neither contrast survives Holm adjustment over all 26 displayed
k
=
k{=}1
tests. The clear comparison uses no donor. For shuffle we recovered four cross-domain assignments among 220 tasks. The pooled interval stays positive when we resample whole donor cycles (Table 19). The two controls agree in aggregate, but the GSM and MATH-Perturb contrasts depend on the control. Qwen3 math is inconclusive. The gap could reflect query-specific hints or a procedure that applies better to the original. The present comparisons leave the mechanism and generality unresolved.
Stale-procedure fixation under rule invalidation.
In a pre-registered 120-triplet stress-test with zero blind recovery, we randomized cleared, kept, and cross-family length-matched shuffled notes across paired rule-preserving and rule-inverting siblings (Appendix O, Tables 30–31). On Phi-4-mini, kept notes raise exact stale-rule hits over clear and induce a rule-validity interaction after four-test Holm correction; the shuffle contrast and stronger-model pooled contrasts do not clear Holm as baseline accuracy nears ceiling. Verbatim override traces appear off ceiling (Table 32), while placebo hits on rule-preserving siblings stay lowest under kept notes on all three models.
When to clear memory.
In this audit we choose between a frozen list and clear. This differs from approving a new recipe during search. At
m
=
m{=}1
, Ben labels folds where only keep passes every held-out trial. Harm labels the reverse. These outcome proxies cannot identify the sign of
p
−
p
p_{1}-p_{0}
. Strict lowers signed selection bias in every cohort, with larger absolute bias on Qwen3 procedural notes. It raises the fold-pooled Ben/Harm acceptance ratio while rejecting most Ben folds. The change in the acceptance-rate difference remains uncertain (Appendix H).
At
m
=
m{=}2
, the online rule shows no reliable pooled gain over keep, though it improves on clear (Tables 4 and 25, Figure 4b). We treat Qwen4 ExpeL and A-MEM as a post hoc group. Only these cohorts have lower keep than clear retention on the same archived 3/3 trials. Strict and PO2 both improve on keep in this group, yet both task-cluster intervals against clear include zero. At
m
=
m{=}1
, the selected group’s intervals also include zero against keep. These intervals condition on the chosen groups and cannot predict which future tasks will benefit.
What the probes cost.
Two probes on each arm add
+
+16.0\%
+
+45.9\%
calls across the eight memory arms. For Qwen4 ExpeL the projected gain over keeping the same replay notes is about 2.8 pp across the roster, at the cost of 3.37 extra calls per task. The original policy run uses different repeats and is unsuitable as the gating baseline (Table 16).
8 Limitations and Conclusion
At fixed checkpoints, task-specific notes beat shuffle on both Qwen models (Phi is inconclusive). Cached programs lead on Code (directionally on Qwen4) but never exceed keep across the six calibrated math variant cells. On shared120, no adaptation shows an adjusted gain over shuffle, and Qwen4 ExpeL lowers end-to-end retention. On pooled Qwen4 math pairs,
k
=
k{=}1
comparisons favor originals over variants after rewriting and scrubbing. A pre-registered synthetic stress-test isolates stale-rule overrides on Phi-4-mini over clear, attenuating toward ceiling on stronger models (Appendix O). Paired probes diagnose risk, but online gating adds calls without a reliable pooled gain over keep.
Both variant transfer and validation gating remain inconclusive on small slices; we did not test equivalence. Scope spans open-weight models up to 35B on Python, math, and logic at solver
T
=
T{=}0.7
(aux temperatures in Appendices B.2 and B.3), with some Qwen4 Code truncations. Family overlap touches Phi-4-mini math, the historical runner lacked OS-level isolation, rescoring cannot rebuild alternate searches, historical caches lack per-result model/tokenizer digests, and Code answer notes were reconstructed from stored responses (Appendix H). ExpeL and A-MEM freeze offline banks; warm-up calls are excluded from shared120 totals; math and logic donors share variant_cohort_227. Task clusters omit some order dependence, blind recovery uses one greedy probe, PCA-Online uses archived folds, and PRIS-v3 uses synthetic triplets with partial Phi-4-mini admission and a Holm-adjusted shuffle contrast above 0.05.
Before deploying memory, compare keeping, clearing, and swapping notes at the same checkpoint and account for warm-up and probe costs. Future work could test within-domain shuffles, symbolic cues, and live gating.

AI Disclosure Statement
Generative AI coding and writing assistants were used during project development to help draft and debug evaluation harnesses, sandboxed rescoring scripts, and statistical verification utilities, to assist with literature discovery, and to edit manuscript prose for clarity. The numerical supplement includes automated checks of archived observations, derived statistics and manuscript tables. Separately, the open-weight language models evaluated in this benchmark (Phi-4-mini, Qwen3-VL-8B, Qwen4-35B-A3B, and the shared-panel baselines) serve as the experimental subjects of this study and are fully specified in Section 4 and Appendices G and H.
Impact Statement
This paper introduces an evaluation protocol and zero-training counterfactual gating analysis intended to improve the scientific rigor and safety of memory-augmented language model agents. By exposing answer-caching artifacts, incomplete test-suite inflation, and harmful-memory admission under single-trial validation gating, RTS-Bench helps practitioners avoid deploying brittle or misleadingly reliable external-memory systems. All full-suite rescoring, fresh replay, shared-panel, and external-memory code evaluations run inside unprivileged Linux kernel isolation without personal data or external network access, whereas the earlier historical sampled runner lacked OS-level isolation and is disabled by default in our updated release (Appendix B.2).