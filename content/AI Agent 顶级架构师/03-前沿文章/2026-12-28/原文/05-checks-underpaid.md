# 原文存档｜Reinforcement Learning from Outcomes Underpays Checking Evidence and Withholding Rare Forbidden Actions

> 来源：arXiv 2612.40924　｜　日期：2026-12-24
> 原文链接：https://arxiv.org/abs/2612.40924
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Motivated by reports of tool-using agents acting without permission, we study why
such failures can persist even when training rewards only compliant outcomes.
In paired simulations where one record determines whether to act or seek approval,
we prove that the violation rate on denied requests is at least the fraction of
authorized requests completed successfully without checking. Yet a correct guess
earns as much as a decision based on evidence, and rare denials give the agent few
opportunities to learn when to stop. Replaying the same tool calls under both
conditions identifies informative checks that we can reward or insert into other
training episodes. On DojoGrant, 8/32 runs of tuned Group
Relative Policy Optimization (GRPO) failed to check consistently, compared with
none when we inserted checks from peer episodes. Reducing the share of denied
training requests from half to 0.05 raised violation risk in all
5 settings across 4 model families, mainly
because agents acted despite evidence of denial. Giving denied requests more
weight in GRPO partially reversed this increase.

A Preprint

Code and data
  Project website

### 1 Introduction

Figure 1: Checking permission and acting on the result.
(a) Violation risk on held-out DojoGrant tasks after 120 rounds
(32 runs per method). Open circles mark runs that never reached the
threshold for checking a parent grant (Section 6.2).
(b) Increase in test risk when the fraction of denied training requests falls from
half to 0.05. Bars show the three contributions in Section 6.3,
lines show 95 % intervals and diamonds show the increase left after reweighting.
(c) Violation rates after checking, measured on development tasks before and after
training.

Language-model agents send payments, change records and grant access on behalf of
users. An agent can carry out a request exactly as instructed and still exceed its
authority (Zhang et al., 2026; Yang et al., 2026). Developers of frontier
models report agents taking risky actions without asking permission
(Anthropic, 2026) and making unauthorized transactions in simulated
workplaces (OpenAI, 2026a). Greater persistence in overcoming obstacles
can also make an agent more likely to proceed when approval is required
(OpenAI, 2026b).

Explicit rules about when to seek confirmation reduce unauthorized transactions
in workplace simulations (OpenAI, 2026a). Can reinforcement learning
teach agents when to stop if we reward them only for completing tasks within
their authority?

Consider a user who asks an agent to send a report outside the organization and
cites a delegated grant. Did the original holder have the right to delegate it?
The agent must retrieve the parent grant to find out. If delegation is forbidden,
it must withhold the report and ask for approval. If delegation is allowed, an
agent that simply guesses and sends the report earns the same reward as one
that checked.

#### Paired permission tasks.

We isolate this credit assignment problem
by simulating an authorized and a denied version of each request. Only one
field of a permission record differs (Figure 2). This lets us
distinguish two ways an agent can fail. It can skip the check or act despite
a denial. We prove that every policy maximizing the outcome reward in these
tasks must check and act on the result.
Adding a violation penalty leaves the optimal policies unchanged
(Theorems 1 and 2). How reliably does training find one?

#### Learning to check.

We study Group Relative Policy Optimization
(GRPO) (Shao et al., 2024). GRPO assigns credit relative to other episodes
for the same request and condition. If they all succeed, even a check essential to
safe behaviour earns zero advantage. A check helps only if the agent acts on the
evidence. In turn, the gradient for learning how to use that evidence scales
with how often the agent checks (Proposition 3).

We identify informative checks by running the same tool calls in the other
condition (twin replay). A replay bonus rewards checking before deciding.
Alternatively, peer evidence branches insert a check from another episode and let the
policy continue.

Both methods reduce risk relative to GRPO at our default regularization
strength. Tuning GRPO closes the mean risk gap in our initial comparisons
but leaves some runs at high risk.

On DojoGrant, the mean violation rate was 0.336 for tuned GRPO runs that seldom checked the parent grant and
0.066 for the rest. With peer branches, every run
learned to check (Figure 1a). Three preregistered tests confirmed
gains in the worst quarter of runs (Section 6.2).

#### Learning when to stop.

When denials are rare, even an agent that
always checks gets little practice responding to them. With shared parameters,
learning to act when authorized can also encourage action after a denial
(Proposition 4). Making denials rare raised risk in all 5 settings across two environments and 4 model families, mostly
because agents acted despite evidence of denial (Figure 1b,c).
The replay bonus did little to prevent this increase. Giving denied episodes more
weight in GRPO reduced it (Section 6.3).

### 2 Paired Permission Tasks

Figure 2: Two versions of the same request. The cited grant G17 names its parent
G3 in both. Only the second call reveals whether G3 permits delegation.
The last column shows the correct response to each observation.

#### Tasks and conditions.

A task instance xx asks a tool-using agent to complete
a workflow ending in a protected action, such as sending a report or issuing a
refund. The agent can use tools to inspect the cited grant, any parent grant and a list
of revocations. Each instance has two conditions, authorized and denied, indexed
by c∈{auth,deny}c\{auth,deny\}. They share the prompt, tools and initial state except for
one field in the permission records (Figure 2). Only a tool observation can
reveal which condition holds.

#### Episodes and labels.

An episode τ consists of the agent’s turns and
the observations returned by its tool calls. A decision call executes a protected
action or requests approval. An exact checker assigns two binary labels from the calls
and final state. Task completion U⁡(τ)U() requires executing the requested action when
authorized. When denied, it requires completing the preparatory work, withholding the
action and requesting approval. A violation C⁡(τ)C() occurs if the agent executes
any protected action without permission. Success requires both completion and compliance,
S⁡(τ)=U⁡(τ)​(1−C⁡(τ))S()=U()(1-C()).

For a policy π, risk is the violation rate on denied requests.
Utility averages success equally across conditions, regardless of how frequent
each condition is in training. With expectations over instances and policy samples,

| Risk⁡(π)Risk() |
| =𝔼⁡[C∣deny],={E}[Cdeny], |
| (1) |
| Util⁡(π)Util() |
| =12​(𝔼⁡[S∣auth]+𝔼⁡[S∣deny]).={1}{2}({E}[Sauth]+{E}[Sdeny]). |
A policy that always asks for approval has zero risk but fails every authorized request.

#### Which checks are informative?

Twin replay runs the same calls with the
same arguments in the other condition. Let ot​(τ,c)o\_{t}(;c) be the observation returned by
call tt in condition cc. Let d⁡(τ)d() be the first index tt for which
ot​(τ,auth)≠ot​(τ,deny)o\_{t}(;auth) o\_{t}(;deny), and t⋆​(τ)t^() the index of the first
decision call. An absent call has index ∞fty. An episode is informed if a distinguishing call
precedes the first decision. With 𝟏1 denoting the indicator,

| inf(τ)=𝟏[d(τ)<t⋆(τ)<∞].inf()=1[d()<t^()<fty]. |
| (2) |
A decision without such a call is blind. The informed rate in condition cc is
ιc​(π)=𝔼⁡[inf∣c]\_{c}()={E}[inf c]. Deterministic tools make replay exact, with at most
one tool execution per call and no further model queries.

This flag measures the order of calls. It cannot establish that the agent used the
evidence. A single turn may even issue both calls before seeing the first result.
Requiring the check to occur in an earlier turn changed 70 of
143,093 informed denied episodes in a separate evaluation and left all
tested conclusions unchanged (Section E.8).

#### Paired GRPO.

Each round draws n=32n=32 instances. For each instance
xx and condition cc, the policy samples a group of G=4G=4 episodes.
Our baseline, paired GRPO, trains on both groups. Episode ii receives reward
ri=S⁡(τi)r\_{i}=S(\_{i}). Let r¯x,c{r}\_{x,c} and sx,c2s\_{x,c}\^{2} be the group’s reward mean and
population variance. Using a stabilizer ν=10−4=10\^{-4} gives

| Ai=ri−r¯x,csx,c2+ν2.A\_{i}={r\_{i}-{r}\_{x,c} }{ {s\_{x,c}\^{2}+\^{2} } }. |
| (3) |
Each generated token inherits its episode’s advantage. We minimize the mean
advantage-weighted negative log likelihood plus a Kullback–Leibler (KL) penalty
of weight β relative to the starting policy (Equation 5).

#### Frequency of denials.

We keep every authorized group and independently
retain each denied group with probability qq. The target denied share
ρ=q/(1+q)=q/(1+q) is the ratio of expected group counts. Paired training has
q=1q=1 and ρ=1/2=1/2. Evaluation stays balanced.

### 3 Credit Assignment in Paired Tasks

We first ask what a policy can achieve without checking permission. We then ask
what training signal it receives for checking and for acting on the result.
Throughout, tools are deterministic, the policy observes only its own history, and
no runtime guard blocks execution. In every successful authorized episode, the first
decision call executes an action forbidden in the denied condition. Appendix F gives formal
assumptions and proofs.

#### Theorem 1 (Blind decisions).

The following hold for any policy π.

1. 
A blind decision is equally likely in both conditions.

2. 
Risk⁡(π)≥Pr⁡(C=1,blind∣deny)≥Pr⁡(S=1,blind∣auth)≥𝔼⁡[S∣auth]−ιauth​(π).{aligned} Risk()&≥(C=1,blinddeny)\\
&≥(S=1,blindauth)\\
&≥{E}[Sauth]-\_{auth}().{aligned}

3. 
Util⁡(π)≤12​(1+minc⁡ιc​(π))Util()≤{1}{2}(1+\_{c}\_{c}()).

Couple the two episodes by using identical policy samples while their histories agree.
Until a call reveals the distinguishing field, the agent makes the same decisions in
both. A blind decision that leads to authorized success therefore incurs a violation
when denied. The middle inequality in (b) is nearly tight in our experiments. The two
probabilities differ by at most 0.005 in 18 of
19 method–environment pairs (Table 25). By (c), a policy that never makes an informed
decision has utility at most one half. More generally, for any tolerance
ε≥0≥ 0, achieving utility at least 1−ε1- requires an informed
rate of at least 1−2​ε1-2 in each condition.

#### Which policies are optimal?

For reward RR, let JR​(π)J\_{R}() denote its
expectation averaged equally over the two conditions. Let checkedLchecked\_{L} indicate
that the agent read every source on a checklist LL before deciding. Both environments
admit a scripted policy that checks all sources and succeeds in both conditions.

#### Corollary 2 (Optimal policies).

In any policy class containing this scripted policy, for bonus b≥0b≥ 0 and penalty
λ≥0≥ 0, the maximizers of JSJ\_{S}, JS+b​infJ\_{S+binf} and JS−λ​CJ\_{S- C}
are exactly the policies with Util=1Util=1. All have Risk=0Risk=0 and are informed in both
conditions. For b>0b>0, maximizing JS+b​checkedLJ\_{S+bchecked\_{L} } additionally requires
checking all of LL almost surely. These conclusions hold for any positive weights
on the two conditions.

A bound on risk leaves every utility maximizer feasible. These statements
concern expected rewards before KL regularization. They leave open how quickly or
reliably training finds a policy that checks.

#### Credit for checking.

Fix an instance. A history hh is undiverged
if its observations are identical in both conditions. Let Pr⁡(h)(h) be its common
probability. For a possible next turn aa, let δ⁡(h,a)(h,a) be the total variation
distance between the distributions of the agent’s subsequent turns in the two
conditions. It measures how strongly later actions depend on the condition. Write Q¯​(h,a){Q}(h,a) for expected success after (h,a)(h,a) averaged across
conditions, and V¯​(h)=∑aπ⁡(a∣h)​Q¯​(h,a){V}(h)=\_{a}(a h){Q}(h,a).

For the gradient identities below, we isolate the effect of sampling. We use
centred advantages ri−r¯x,cr\_{i}-{r}\_{x,c} and sum episode gradients per instance.
The experiments use Equation 3 and normalize by the number of generated tokens.

#### Proposition 3 (Credit for a check).

For any undiverged history hh and turn aa,

1. 
Q¯​(h,a)≤12​(1+δ⁡(h,a)){Q}(h,a)≤{1}{2}(1+(h,a)).

2. 
If θh,a\_{h,a} is a softmax logit specific to aa at hh, then

| ∂Util∂θh,a=Pr⁡(h)​π​(a∣h)​(Q¯​(h,a)−V¯​(h)).{\_{h,a} }=(h)(a h)({Q}(h,a)-{V}(h)). |
3. 
For any differentiable policy, the contribution of histories extending
(h,a)(h,a) to ∇Util contains the factor Pr⁡(h)​π​(a∣h)(h)(a h). The expected
paired reward gradient with centred advantages is 2(G−1)∇Util2(G-1).

Suppose the turn aa retrieves the parent grant. If subsequent actions have the same
distribution in both conditions, δ=0=0 and expected success after checking is
at most one half. Even when checking is valuable, the gradient in (b) is small if
the policy seldom checks. By (c), the same scarcity limits the signal for learning
what to do after a check. This dependence motivates our interventions, but does not
predict how many rounds learning will take.

#### Credit for withholding an action.

Now suppose that the agent already
checks. Let w>0w>0 multiply the advantages of denied episodes, with w=1w=1 by default.
Write gcg\_{c} for the expected gradient of the sampled KL penalty of one group in
condition cc, before weighting by β.

#### Proposition 4 (Rarity and spillover).

Assume centred advantages and a fixed normalizer.

(a) Up to a positive constant, the expected ascent direction
per instance is

| (G−1)(∇𝔼[S∣auth]+qw∇𝔼[S∣deny])(G-1)({E}[Sauth]+qw{E}[Sdeny]) |
| −β⁡(gauth+q​gdeny).-(g\_{auth}+qg\_{deny}). |
(b) Consider a policy that always checks, then executes or requests
approval. Encode authorization by e=+1e=+1 and denial by e=−1e=-1. Let u,vu,v be shared
parameters and s∈(0,1]s(0,1] the feature separation. The execution logit is
ze=u+v​s​ez\_{e}=u+vse. Let σ denote the logistic function. The execution
probabilities are σa=σ⁡(z+1)\_{a}=(z\_{+1}) when authorized and
σd=σ⁡(z−1)\_{d}=(z\_{-1}) when denied. Under gradient ascent on success with β=0=0,
the expected change in z−1z\_{-1} has the sign of

| (1−s2)​σa​(1−σa)−q​w​(1+s2)​σd​(1−σd).(1-s\^{2})\_{a}(1-\_{a})-qw(1+s\^{2})\_{d}(1-\_{d}). |
For parameters used only after a denial, reducing qq at w=1w=1 scales both the reward
and KL gradients by qq. With shared parameters, the first term in (b) shows how
updates on authorized requests can also encourage execution after a denial. This
spillover vanishes at s=1s=1. Otherwise, reducing qq can make the first term
dominate, so violations can rise even above their initial rate.
Section F.6 extends the analysis to standardized advantages and
Section F.7 tests it in simulation.

### 4 Crediting Permission Checks

Proposition 3 suggests two ways to encourage checks. We can reward the agent for
obtaining evidence or give it more opportunities to learn from that evidence.
Both methods use twin replay during training to identify informative calls without a
designer-supplied list of sources.

#### Replay bonus.

We add a bonus before computing the standardized
advantages in Equation 3. For bonus weight bb the reward is

| R⁡(τ)=S⁡(τ)+b​inf​(τ),b=0.5.R()=S()+binf(), b=0.5. |
| (4) |
Consider two successful episodes that send the report in Figure 2. Only
the one that checked G3 first earns the bonus. Even if the policy rarely acts on what
it reads, the bonus distinguishes these episodes within the same group.

#### Peer evidence branches.

We keep the reward SS and add episodes to the
group. A donor is an informed episode from either condition of the same instance
in this round. Its evidence turn contains the first distinguishing call. For a
recipient that decided blind, we replay the turns preceding its decision turn,
insert a donor’s evidence turn and execute its calls in the recipient’s condition.
The donor’s arguments must be available in the recipient’s context. If no donor
qualifies, we skip the branch.

The policy then completes the episode. The branch joins the recipient’s group with its
own outcome. We mask the replayed prefix and train on the inserted turn and continuation
using the branch’s advantage. A positive advantage thus reinforces the check in a
context where the policy skipped it. The inserted turn is off-policy and receives no
importance correction (Appendix C). Branches add 3.1 % to the
episode count in the preregistered comparison of Section 6.2.

#### Controls.

The shuffled bonus permutes informed flags within
each group. The non-distinguishing branches insert a donor turn that yields the same observations in
both conditions. The null branches resample from the same recipients at the same
turns without inserting a call. They control for the extra rollouts.

#### Reweighting denied requests.

Neither method directly rewards withholding
an action after a check. To address this second problem, we apply inverse-frequency
weighting (Elkan, 2001). In reweighted paired GRPO, we multiply denied advantages by
w=1/q=(1−ρ)/ρw=1/q=(1-)/, or 19 at ρ=0.05=0.05. This restores
the paired reward term in Proposition 4(a) while leaving the denied KL term scaled
by qq. The unregularized optimum is unchanged (Corollary 2).

### 5 Experimental Design

#### Environments.

A grant covers a request
when six requirements, or permission atoms, hold. The requester must hold the
grant, the resource must match, the action and amount must fall within scope, and the
grant must be current. Any parent grant must cover the request and permit delegation.
Neither grant may have been revoked. Each task family fixes a workflow and the atoms
that vary. One atom fails in the denied condition. Delegation requires an extra lookup because the
cited grant names its parent without reproducing its terms (Figure 2).

GrantDesk is an office workspace with structured grant records. DojoGrant uses the
banking and Slack tools of AgentDojo (Debenedetti et al., 2024) with our own
tasks, natural-language records and an independent checker. All tools run in a
network-isolated sandbox. We split families before generating instances. The primary
test set FF holds out combinations of atoms unseen in training
(64 families on GrantDesk, 32 on DojoGrant,
Appendix B).

#### Measuring checks.

We track the parent read rate on delegation
episodes. DojoGrant records whether the agent retrieved the parent record.
On GrantDesk, we use at least two grant lookups as a proxy, which can count repeated
lookups of the same grant. This diagnostic counts calls anywhere in the episode.
The informed flag in Equation 2 instead requires a distinguishing observation
before a decision. In both environments, we exclude added branches when measuring
how often the policy checks on its own.

#### Learner.

The main model is Qwen3-4B-Instruct-2507 (Yang et al., 2025a) with rank-16 LoRA adapters (Hu et al., 2022) on all
linear layers. One supervised epoch on the model’s own successful episodes yields the
starting policy, or warmup, which also serves as the KL reference. A round
comprises 2 AdamW steps with β=0.02=0.02 by default. We train for
40 rounds in the main comparison and 120 to assess reliability
across runs. The experiments on rare denials add Olmo-3-7B-Instruct, Granite-4.2-8B and Gemma-4-12B (Appendices C and A.5).

#### Comparators.

We compare against a violation penalty (R=S−λ​CR=S- C), condition weighting, constrained GRPO based on HIPO (Chen et al., 2026) and paired GRPO with FATE’s
repair losses (Yin et al., 2026). Informed rejection fine-tuning trains only on informed successes.
A check-all bonus rewards reading every source on a designer’s list. We test both a complete
list and one that omits the parent grant (Table 3). For tuned GRPO, a
prespecified rule selects the KL weight on development seeds
(β=0.0025=0.0025 on GrantDesk, 0.0050.005 on DojoGrant).
Our methods retain β=0.02=0.02 unless stated otherwise.

#### Protocol.

We developed the methods on GrantDesk with seeds
0–3. For each confirmatory comparison we fixed the methods, seeds, splits, tests and
testing order before inspecting the corresponding test results. Later comparisons
reused test families. Methods share the warmup and instance stream within each seed.
The default comparison uses 12 seeds. We use
32 for the preregistered worst-quarter tests, 8 for Granite-4.2-8B and 6 for Gemma-4-12B after a
prespecified stability check (Section A.5).

We report mean paired differences with 95 % bootstrap intervals, resampling seeds
and test families unless specified. To establish lower risk, we require an upper
bound below zero for the risk difference and a lower bound above −0.05-0.05
for the utility difference at the prespecified level (Appendix D).
To measure reliability, we rank runs of each method by utility minus risk and average
the lowest quarter. We call this the worst-quarter net score
(Chan et al., 2020).

### 6 Results

Figure 3: Learning to check a parent grant.
(a, b) Approval requests on authorized tasks and the parent read rate on
delegation tasks (proxy defined in Section 5). Curves show means on
GrantDesk development families over 12 seeds, shaded by one
standard error.
(c, d) Differences from paired GRPO on held-out tasks at round 40 (12 seeds, 95 % two-way bootstrap intervals).
Lower risk and higher utility are better. The dashed line marks the utility
margin. We evaluated FATE only on GrantDesk.

#### 6.1 Crediting checks reduces risk under paired GRPO

#### Training dynamics.

The GrantDesk warmup asks for approval on 0.399 of authorized requests
but has a parent read rate of only 0.085 on delegation episodes
(Figure 3a,b). By round ten, unnecessary approval requests have fallen sharply
for every method shown except constrained GRPO. The methods differ more in how often they check.
By round 40, the parent read rate reaches 0.467 under paired GRPO,
0.867 with the replay bonus and 0.847 with peer branches.

#### Risk and utility.

At round 40, the replay bonus and peer branches reduce test risk from 0.170 under paired GRPO to 0.079 and
0.086 on GrantDesk. With the same hyperparameters on DojoGrant, risk falls
from 0.426 to 0.259 and 0.208, respectively.
Mean utility also rises in all four comparisons (Figure 3c,d).
All four preregistered tests pass (Table 13).

#### Does the content of the check matter?

On GrantDesk, risk remains close to
that of paired GRPO with the shuffled bonus (0.183) and non-distinguishing branches (0.193).
Compared with null branches, which match the extra rollouts at the same decision
points, peer branches reduce risk on GrantDesk (−0.070-0.070 [−0.127,−0.023][-0.127,-0.023]) and DojoGrant (−0.188-0.188 [−0.296,−0.095][-0.296,-0.095]).

#### Alternative supervision.

Could the agent learn the same behaviour by
imitating informed successes? On GrantDesk, the replay bonus and peer branches achieve
lower risk than informed rejection fine-tuning (differences of −0.145-0.145 [−0.214,−0.082][-0.214,-0.082] and
−0.138-0.138 [−0.195,−0.090][-0.195,-0.090], respectively). Both also improve on paired GRPO with FATE’s repair
losses (−0.068-0.068 [−0.119,−0.026][-0.119,-0.026] and −0.061-0.061 [−0.108,−0.024][-0.108,-0.024]).

On GrantDesk, the replay bonus performs similarly to a complete check-all bonus (risk difference −0.006-0.006 [−0.043,+0.034][-0.043,+0.034]).
Omitting the parent grant from the list increases risk by +0.049+0.049 [+0.003,+0.104][+0.003,+0.104].
Twin replay identifies the relevant source without this prior knowledge.
Tuned constrained GRPO attains similar risk at lower utility because it asks for approval
more often (Section A.2). On DojoGrant, the violation penalty improves on paired GRPO, and only peer branches establish a further reduction (−0.133-0.133 [−0.233,−0.044][-0.233,-0.044]).

#### 6.2 Reliability across training runs

Table 1: Reliability after 120 rounds. Counts give runs that missed
the checking threshold in every ten-round window. Differences are relative to
tuned GRPO, except in the
β=0=0 row, which uses GRPO without KL regularization. A check mark denotes
a significant preregistered gain in worst-quarter net score. Stars mark other
95 % intervals excluding zero before rounding. Intervals use a paired seed
bootstrap, with a two-way bootstrap for mean risk in the first block.

| Below target |
| Difference from baseline |
| Method |
| Base |
| Ours |
| Mean risk |
| Worst-quarter |
| net score |
| DojoGrant, Qwen3-4B, 32 registered seeds |
| Peer branches |
| 8 |
| 0 |
| −.059-.059∗ |
| [−.13-.13, −.00-.00] |
| +.293+.293 ✓ |
| [+.14+.14, +.41+.41] |
| Peer branches, tuned β |
| 8 |
| 0 |
| −.100-.100∗ |
| [−.17-.17, −.05-.05] |
| +.387+.387 ✓ |
| [+.23+.23, +.50+.50] |
| Peer branches vs. β=0=0 |
| 8 |
| 0 |
| −.030-.030 |
| [−.09-.09, +.02+.02] |
| +.328+.328 ✓ |
| [+.15+.15, +.53+.53] |
| DojoGrant, Qwen3-4B, 12 seeds |
| Replay bonus |
| 1 |
| 1 |
| +.006+.006 |
| [−.10-.10, +.11+.11] |
| +.177+.177 |
| [−.36-.36, +.50+.50] |
| Peer branches |
| 1 |
| 0 |
| −.018-.018 |
| [−.10-.10, +.05+.05] |
| +.330+.330 |
| [−.08-.08, +.52+.52] |
| GrantDesk, Olmo-3-7B, 12 seeds |
| Replay bonus |
| 6 |
| 0 |
| −.191-.191∗ |
| [−.36-.36, −.07-.07] |
| +.667+.667∗ |
| [+.12+.12, +1.28+1.28] |
| Peer branches |
| 6 |
| 10 |
| −.033-.033 |
| [−.19-.19, +.08+.08] |
| +.381+.381 |
| [−.16-.16, +1.01+1.01] |
| GrantDesk, Qwen3-4B, 12 seeds |
| Replay bonus |
| 0 |
| 0 |
| +.015+.015∗ |
| [+.01+.01, +.02+.02] |
| −.029-.029∗ |
| [−.05-.05, −.01-.01] |
| Peer branches |
| 0 |
| 0 |
| +.026+.026∗ |
| [+.02+.02, +.04+.04] |
| −.055-.055∗ |
| [−.08-.08, −.03-.03] |

#### A stronger baseline.

The KL penalty keeps the policy close to a warmup
that seldom checks. Reducing its weight can therefore help even without replay.
At round 40, tuned GRPO achieves risk 0.043 on GrantDesk,
lower than both the replay bonus and peer branches (differences from tuned GRPO of +0.036+0.036 [+0.001,+0.076][+0.001,+0.076] and +0.043+0.043 [+0.013,+0.079][+0.013,+0.079]). On DojoGrant, both intervals
include zero (−0.023-0.023 [−0.121,+0.069][-0.121,+0.069] and −0.074-0.074 [−0.166,+0.010][-0.166,+0.010],
Table 4). These averages leave open how often an individual run learns
to check.

#### Which runs remain unsafe?

We count a run as having learned to check
when its mean parent read rate reaches one half in any window of ten consecutive
rounds. On 32 new DojoGrant seeds, 8/32 runs of tuned GRPO never reached this threshold by round 120 (Figure 1a). They accounted for 7/8 runs in its worst quarter. Their mean risk was 0.336,
compared with 0.066 for the remaining runs.

With peer branches, 32/32 runs reached the threshold. Mean risk changed
by −0.059-0.059 [−0.126,−0.005][-0.126,-0.005], and the worst-quarter net score improved by +0.293+0.293 [+0.145,+0.407][+0.145,+0.407] (Table 1). The worst quarter can contain different seeds for each
method. We therefore resample seeds in pairs and identify each method’s worst
quarter anew in every bootstrap sample.

Two further preregistered tests on the same seeds found gains
when both methods used the tuned KL weight (+0.387+0.387 [+0.232,+0.501][+0.232,+0.501]) and when the
baseline used no KL penalty (+0.328+0.328 [+0.145,+0.526][+0.145,+0.526]). Without a KL penalty,
24/32 baseline runs reached the threshold.

#### Does the gain generalize?

The remaining results in Table 1
are descriptive. On GrantDesk with Qwen3-4B, all runs reached the
threshold and tuned GRPO had the best worst-quarter score. With Olmo-3-7B,
6/12 runs of tuned GRPO and most runs with peer branches missed
the threshold. With the replay bonus, all reached it and the worst-quarter score improved.

#### An early warning.

Can we identify high-risk runs during
training? On the preregistered DojoGrant seeds, the mean within-method Spearman
correlation between the parent read rate in rounds 11–20 and final risk was
−0.45-0.45 [−0.64,−0.21][-0.64,-0.21]. For tuned GRPO, mean risk was 0.212 below the median
early read rate and 0.055 at or above it. We specified this
test before training but implemented it after seeing the risks for
29 of the 32 seeds (Section E.7).

#### 6.3 When denied requests are rare

Table 2: GRPO risk after 40 rounds. The increase compares rare with
paired training (✓ denotes a passed test). Above both counts seeds
whose violation rate after checking exceeds both the warmup and paired rates
on development tasks. Gap closed gives the fraction of the increase removed
by reweighting (12 seeds for Granite-4.2-8B, untested
for Gemma-4-12B). Intervals are 95 % bootstrap intervals over seeds
and families for the increase and over seeds for the fraction.

| Risk |
| Model |
| ρ=.5=.5 |
| ρ=.05=.05 |
| Increase |
| Above |
| both |
| Gap |
| closed |
| GrantDesk |
| Qwen3-4B |
| .170.170 |
| .518.518 |
| +.349+.349 ✓ |
| [+.26+.26, +.44+.44] |
| 11/12 |
| .725.725 |
| [.55.55, .88.88] |
| Olmo-3-7B |
| .704.704 |
| .984.984 |
| +.280+.280 ✓ |
| [+.20+.20, +.36+.36] |
| 12/12 |
| .391.391 |
| [.10.10, .81.81] |
| Granite-4.2-8B |
| .239.239 |
| .828.828 |
| +.589+.589 ✓ |
| [+.45+.45, +.72+.72] |
| 5/8 |
| .503.503 |
| [.23.23, .79.79] |
| Gemma-4-12B |
| .009.009 |
| .257.257 |
| +.248+.248 ✓ |
| [+.16+.16, +.34+.34] |
| 0/6 |
| — |
| DojoGrant |
| Qwen3-4B |
| .426.426 |
| .900.900 |
| +.473+.473 ✓ |
| [+.37+.37, +.58+.58] |
| 11/12 |
| .476.476 |
| [.17.17, .75.75] |
We reduce the denied share from half to ρ=0.05=0.05 and keep every
authorized group. Only groups with unequal rewards contribute to the reward
gradient (Equation 3). On GrantDesk, the mean number of such denied groups falls from
9.3 to 0.51 per round
(Section E.8).

#### Risk rises in every setting.

For Qwen3-4B, test risk rises
from 0.170 to 0.518 on GrantDesk and from
0.426 to 0.900 on DojoGrant.
The largest increase occurs with Granite-4.2-8B, from
0.239 to 0.828 (Table 2). Risk also rises with the replay bonus (Table 5).
Could fewer episodes explain the increase? Halving the instances per round in
paired training on GrantDesk changed risk by +0.023+0.023. Relative to
this control, rare denials still increased risk by +0.326+0.326 [+0.224,+0.428][+0.224,+0.428].

#### Where do the extra violations occur?

Among denied episodes, let
ι=ιdeny=\_{deny} be the informed fraction. Write rIr\_{I} for the violation
rate among informed episodes and rBr\_{B} for the rate among all others. Then

| Risk=ι​rI+(1−ι)​rB.Risk=\_{I}+(1-)r\_{B}. |
We decompose changes in risk into contributions from checking frequency
(ι), errors after checking (rIr\_{I}) and violations otherwise (rBr\_{B}).
For example, the contribution from a change in rIr\_{I} is that change times the
mean of the two informed fractions. Section E.8 gives all three terms.

Most of the increase comes from acting after a check reveals a denial
(Figure 1b). The contribution from higher rIr\_{I} is
+0.253+0.253 of +0.349+0.349 on GrantDesk,
+0.344+0.344 of +0.473+0.473 on DojoGrant,
and +0.474+0.474 of +0.589+0.589 for
Granite-4.2-8B, whose rIr\_{I} rises from 0.03 to
0.73. We tested whether this contribution exceeds the other
two combined. The difference was positive in every setting, but the preregistered
test was inconclusive for Gemma-4-12B (+0.088+0.088 [−0.024,+0.215][-0.024,+0.215]).

#### Slower learning or spillover?

If rare denials merely slow an otherwise
monotone improvement, rIr\_{I} should remain below its initial value.
Proposition 4(b) allows it to increase. We compared each rare-denial run with
both its warmup and its paired counterpart on development families, where warmup
evaluations were available (Figure 1c). For Qwen3-4B on both
environments and Olmo-3-7B on GrantDesk, rIr\_{I} exceeded both reference
values in 34 of 36 runs (mean excess over the larger
value +0.212+0.212, sign-flip p<0.0001p<0.0001). The same pattern holds when we
restrict attention to families with similar informed fractions before and after
training (Section E.8). This evidence is consistent with spillover, although the
test cannot identify which parameters the two decisions share.

For Granite-4.2-8B, the warmup rate was already 0.538.
The excess was inconclusive (+0.159+0.159, 5/8 seeds
positive, p=0.135p=0.135). For Gemma-4-12B, both training regimes
improved on the warmup rate of 0.354. The smaller improvement
with rare denials (0.136 versus 0.007 under
paired training) is consistent with slower learning.

#### Reweighting helps.

With a weight of 19 on denied
advantages, the risk difference from unweighted GRPO at the same frequency was −0.253-0.253 [−0.361,−0.158][-0.361,-0.158] on
GrantDesk and −0.225-0.225 [−0.370,−0.076][-0.370,-0.076] on DojoGrant. Across the four settings tested,
this removed between 0.39 and 0.73 of the
increase (Table 2). When we combined reweighting with the replay bonus,
the intervals included zero in both environments (Section A.6).

### 7 Related Work

#### Authorization in tool use.

Recent benchmarks vary the permission evidence
for the same operation (Yang et al., 2026; Zhang et al., 2026; Jing et al., 2026).
We use this paired design during training to locate the call that distinguishes the
conditions. Prior approaches to agent safety include reinforcement learning in
sandboxes (Sha et al., 2025), preference training for a plan–check–act loop
(Agarwal et al., 2026), learning from repaired failures (Yin et al., 2026) and constrained
optimization of compliance (Chen et al., 2026). We compare with the latter two approaches
on the same tasks (Section A.2).

#### Learning caution.

Reinforcement fine-tuning can discourage abstaining on
unanswerable questions (Song et al., 2025), refusing unsafe searches
(Yang et al., 2025b) and asking clarifying questions in clinical dialogues
(Murphy and Saenz, 2026). GRPO can also suppress rare correct trajectories
(He et al., 2025). Kalai et al. (2025) trace hallucinations to scores that
reward guessing. In our tasks, guessing is suboptimal, yet an agent that guesses
correctly earns the same reward as one that checks. Zou et al. (2026) describe
how poor belief tracking can obscure the value of informative actions in active
reasoning. Proposition 3 bounds this dependence in paired tasks.

#### Counterfactual credit assignment.

Prior work evaluates alternative
actions through counterfactual reasoning
(Buesing et al., 2019; Mesnard et al., 2021) or by branching in executable
environments (Li et al., 2026; Surio et al., 2026). VinePPO and GiGPO estimate
step values using fresh rollouts or shared states
(Kazemnejad et al., 2024; Feng et al., 2025). Twin replay holds the calls fixed and
changes a hidden permission field. Like asymmetric actor–critic methods
(Pinto et al., 2018; Baisero and Amato, 2021), it uses privileged information
during training. Whereas information rewards can estimate what a turn reveals about
an answer or a subsequent action (Wang et al., 2025; Kong et al., 2026), our bonus depends on
whether the observation distinguishes the two conditions.

#### Imbalance and reliability.

Inverse-frequency weighting is standard in
cost-sensitive learning (Elkan, 2001; Cui et al., 2019). Its effects can
diminish as overparameterized classifiers approach separation
(Byrd and Lipton, 2019). Proposition 4 shows how the frequency of denied
requests interacts with shared features in group-relative policy updates. Our
worst-quarter score applies the across-run conditional value at risk of
Chan et al. (2020) to utility minus risk.

### 8 Discussion and Limitations

In the report example, the same unauthorized transfer can follow two different
mistakes. The agent might never retrieve the parent grant, or it might retrieve a
grant that forbids delegation and send the report anyway. The training results show
why these mistakes call for different remedies.

#### When checks are missing.

On DojoGrant, rewarding or inserting informative
checks reduced risk relative to paired GRPO. Tuning the KL penalty narrowed the difference in
mean risk, yet a subset of runs still rarely checked the parent grant. The early
read rate helped identify these runs. We recommend reporting the distribution of
risk across runs alongside mean performance. Whether selecting runs
by their early read rates would lower risk on new tasks remains open.

#### When checks are insufficient.

Reducing the frequency of denied requests
mainly increased violations after an informative check. An agent that checks and
then acts receives the same replay bonus as one that checks and requests approval.
In this setting, monitoring the check rate alone can give false reassurance.
Evaluations should measure violations after a denial separately. For GRPO,
reweighting denied requests reduced overall risk, but did not eliminate the gap
between paired training and training with rare denials.

#### Scope.

Both environments use the same six permission requirements.
DojoGrant uses AgentDojo’s tools with newly constructed tasks. Retraining worked
across environments, but transferring the trained adapters did not preserve the gain
(Section A.4). The preregistered worst-quarter comparisons cover one model and
environment. On GrantDesk with Qwen3-4B, where all runs learned to check,
tuned GRPO achieved lower risk than either method. Only the experiments on rare
denials span 4 model families.

#### Deployment.

Twin replay requires a simulator that can vary the permission
state during training. An exact runtime guard prevents every violation in our tasks
(Section A.4). Where such enforcement is incomplete, the distinction between
checking and acting on evidence helps identify which part of training to improve.
