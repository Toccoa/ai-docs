# 原文存档｜A Hierarchical Statistical Framework for Evaluating Agent Reliability

> 来源：arXiv:2611.19614v1（cs.AI）　｜　日期：2026-11-14
> 原文链接：https://arxiv.org/abs/2611.19614
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

A Hierarchical Statistical Framework for Evaluating Agent Reliability
Mirco Milletarì    Tuhin Kundu Affiliation: Microsoft
November 14, 2026
Abstract
Agents operating in complex scenarios often face uncertainty due to incomplete information about the environment they operate in, ambiguous user queries, complex business rules and the inherently stochastic dynamics of the governing policy. Several new benchmarks [1, 2, 3, 4, 5] have been proposed to evaluate LLM-based agents on complex tasks in multi-tool environments, including settings with policy constraints and varying levels of intent ambiguity. These conditions make it important to evaluate agentic systems systematically and quantify their performance under different conditions to assess their reliability in production. This need is evident in the recently introduced Thinkingbox benchmark [5], where even the strongest models struggle to perform consistently across diverse business scenarios. This paper presents a statistical framework for evaluating uncertainty and reliability in agentic systems. We define a hierarchy of scenarios, instances, and samples to assess model performance and variability systematically. We apply this framework to common metrics found in the literature: mean pass rate,
p

a

s

s

@

k
pass@k
[6], and
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
[1], with uncertainty estimates for each metric. Aggregating metrics at different levels of the hierarchy reveals different structures and properties of the policy model; we connect this hierarchical aggregation with the known process of coarse-graining as intended in the physics and statistical literature. We independently derive exact finite-sample expressions for the sampling variances of the unbiased
p

a

s

s

@

k
pass@k
and
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
estimators; related results also appear in recent manuscripts [7, 8]. Our central contribution is a constructive derivation of hierarchical uncertainty propagation, making explicit its correspondence with coarse-graining and separating execution noise from task heterogeneity. Together, these derivations provide a unified statistical framework for evaluating reliability across repeated attempts, tasks, and scenarios.
1 Introduction
Large language models (LLMs) have enabled increasingly capable AI agents that combine a policy model, tools for interacting with an external environment, and a harness that orchestrates their execution. Given a task, an agent generates a solution trajectory comprising reasoning steps and actions, potentially modifying the environment along the way. Stochastic decision-making, task ambiguity, and complex interactions with the environment can produce different trajectories and outcomes across repeated executions of the same task. Evaluating these systems therefore requires more than a single aggregate performance score: we must establish how consistently they succeed, where failures concentrate, and how precisely performance has been measured.
Yet benchmark reporting often emphasizes a single state-of-the-art (SOTA) result without quantifying its statistical uncertainty [9]. When reported differences between models amount to only a few percentage points, point estimates alone do not establish whether those differences reflect genuine improvements or sampling noise. This limitation is particularly consequential for agentic systems, whose performance can vary both across tasks and across repeated attempts at the same task. Bjarnason et al. [10] quantify this variability on SWE-Bench-Verified and show that small reported improvements can be comparable to evaluation noise. The recently introduced Thinkingbox benchmark [5] likewise highlights substantial variability among strong models, both within and across domains, with uncertainty estimates complicating claims of a clear leader even within a single domain. These observations motivate a statistical treatment that distinguishes variability in agent behavior from uncertainty in benchmark estimates.
Reliability also extends beyond success frequency. Rabanser et al. [11] organize agent reliability into consistency, robustness, predictability, and safety, and find that capability gains need not yield comparable improvements in reliability. Their perspective is complementary to ours: rather than proposing a comprehensive taxonomy of reliability, we focus on the statistical interpretation of success-based metrics and the propagation of uncertainty across repeated attempts, tasks, and scenarios. Such analysis supports, but does not replace, evaluation of robustness or failure severity.
From a user’s perspective, an agent should solve a task reliably without requiring repeated requests. Single-attempt success, summarized by
p

a

s

s

@

pass@1
(mean pass rate), is therefore a central measure of practical performance. However, the average alone neither captures how consistently individual tasks are solved nor indicates how precisely performance has been estimated. Repeated evaluation of each task helps characterize execution variability, while confidence intervals quantify uncertainty in the resulting estimates. These measurements provide evidence relevant to production reliability, although their applicability depends on how closely the benchmark reflects deployment conditions. Reliability must also be considered alongside the cost of obtaining a successful outcome. An agent may eventually find a solution through retries, but this behavior can be undesirable for long-horizon tasks that consume substantial time and computational resources. Secondary metrics such as number of tool calls, retries, and token usage therefore complement success-based measures by characterizing the efficiency of solution trajectories. Together, these measurements can guide reinforcement fine-tuning (RFT) toward more consistent and efficient task completion, rather than improvements in aggregate success alone.
Prior work provides complementary approaches to statistical evaluation. Chen et al. [6] introduce the unbiased
p

a

s

s

@

k
pass@k
estimator, while Yao et al. [1] introduce
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
and its unbiased estimator to measure agent reliability across repeated trials. Hariri et al. [12] develop a Bayesian alternative to
p

a

s

s

@

k
pass@k
-based model ranking, with analytical posterior uncertainty and credible intervals for underlying success probabilities. Dewasurendra [13] studies a different problem: finite-sample confidence intervals and identification limits for population
p

a

s

s

@

k
pass@k
, particularly when extrapolating beyond the observed sampling budget. These questions are distinct from the exact frequentist sampling variances of the unbiased
p

a

s

s

@

k
pass@k
and
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
estimators studied here; bootstrap uncertainty estimates likewise do not provide analytical expressions for those variances. Recent manuscripts also analyze finite-sample uncertainty for these metrics [7, 8], but do not address hierarchical uncertainty propagation.
In this work, we present a unified statistical framework for evaluating performance and uncertainty in LLM-based agentic systems. Our contributions are threefold. First, we organize evaluation into scenarios, task instances, and repeated samples, distinguishing execution variability, differences across tasks, and uncertainty in estimated performance. We interpret aggregation through this hierarchy as coarse-graining in physics and statistics [14], showing how averages reveal collective behavior while obscuring task-level differences. Second, we analyze uncertainty in mean pass rate and derive exact finite-sample sampling variances for the unbiased
p

a

s

s

@

k
pass@k
and
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
estimators, connecting these per-task results to uncertainty in population-level averages. Third, we illustrate the framework on agentic benchmarks to show what these metrics and their uncertainty estimates reveal about reliability. The central contribution is not an isolated metric or variance formula, but an account of how task heterogeneity and finite evaluation budgets jointly shape the conclusions drawn from benchmark results. The framework draws on established statistical results; the coarse-graining connection and analytical derivations are developed in Appendices A and B.
2 Modeling Assumptions and Definitions
Throughout the paper, the policy model governs the agent’s decisions, while the environment includes the tools and infrastructure with which it interacts. We evaluate a fixed agent configuration, including its policy, harness, and environment setup. Following the terminology used in [5], we define the hierarchical structure of our framework as follows:
1	1. Scenario: A scenario is defined by a specific set of tools (e.g., a set of MCP servers) and the environment’s initial state. It is grounded in the real-world context it aims to simulate, such as retail, healthcare, finance, etc.

2	2. Instance: A specific task that the agent must complete using the tools available in a given scenario. An instance is a data point in our dataset comprising the user’s intent, the system prompt, and other relevant context. A dataset is a collection of instances across one or more scenarios.

3	3. Sample: A single attempt by the agent to resolve a given instance, also referred to as a ”sample trajectory.” To assess the agent’s performance and variability, we need multiple samples for each instance.

Figure 1: Hierarchical data structure: scenarios contain multiple instances, each instance is sampled multiple times to account for variability. Aggregating metrics at different levels of this hierarchy corresponds to coarse graining.
For the analysis, we write
π
θ

y
∣
x
\pi_{\theta}(y\mid x)
for the trajectory distribution induced by the policy with parameters
θ
\theta
in this fixed evaluation setup. Here,
x
x
specifies the task and its context, and
y
y
is the resulting trajectory; the distribution includes any modeled environment or user-interaction randomness. Conceptually, population evaluation involves two levels of sampling: a task
x
x
is drawn from an unknown population distribution
P
task
P_{\mathrm{task}}
, and a trajectory
y
y
is then generated conditionally on that task:

x
∼
P
task
y
∣
x
∼
π
θ
⋅
∣
x
x\sim P_{\mathrm{task}},\qquad y\mid x\sim\pi_{\theta}(\cdot\mid x).

In practice, we evaluate a finite dataset
𝒟
=
{
x
…
x
|
𝒟
|
}
\mathcal{D}=\{x_{1},\ldots,x_{|\mathcal{D}|}\}
and repeatedly execute each task. Section 3.1 connects this dataset to the task population and the agent’s task-specific success probabilities.
In the agentic context, the final output
y
y
comprises a sequence of actions generated by the policy model and executed by the orchestrator in the environment, and may also include multi-turn interactions with the user (see Fig. 2). We define a sample trajectory as follows:

Figure 2: Sample trajectory: (left) a single attempt of the agent to resolve a given instance, comprising actions, states, and user interactions. (right) Repeatedly sampling the same instance typically leads to different solution paths and possibly different outcomes.

Y
^
=
{
A
S
U
}
\hat{Y}=\{A,S,U\},

where
A
A
is the sequence of actions taken by the model,
S
S
is the sequence of states observed in the environment, and
U
U
is the sequence of user interactions (if any) 11 1 Note that with
A
A
we denote the sequence-level action, e.g. calling a tool, reasoning, rather than the next-token generation from a prefix, tipically denoted as
a
a
.. An evaluation experiment can be understood as a rollout of the policy model
π
θ
\pi_{\theta}
on a set of instances, each associated with its own evaluation criterion. As in any experiment, stochasticity arises from various factors. We account for it by running multiple samples per instance and statistically analyzing the results to assess the model’s average performance and variability.
Throughout the paper, we adopt the following modeling assumption: each sample outcome is a random variable
ξ
s
i
r
\xi_{s,i,r}
, where
s
s
is the scenario index,
i
i
is the instance index, and
r
r
is the sample index. For this analysis, we consider binary outcomes: graders report each experiment as a success or a failure according to whether the task meets a specified set of evaluation criteria. The hierarchical variance decomposition extends to other rewards with finite variance, but the Bernoulli and success-metric formulas below rely on binary outcomes. Under this model, each sample is drawn from a Bernoulli distribution conditional on the true success probability
ρ
i
\rho_{i}
of instance
i
i
:

ξ
s
i
r
|
ρ
i
∼
Bernoulli

ρ
i
\xi_{s,i,r}|\rho_{i}\sim\text{Bernoulli}(\rho_{i})

Here,
ρ
i
\rho_{i}
is the true success probability for instance
i
i
. In practice, we estimate it by running the model
N
N
times on that instance and computing the empirical pass rate
p
i
=
C
i
/
N
p_{i}=C_{i}/N
, where
C
i
C_{i}
is the number of successful samples. Instances differ in their probability of success, and variation among the resulting estimates reflects both differences between instances and finite-sample noise. The statistical framework below separates these contributions.
Intuitively, evaluation proceeds in two steps: repeated attempts estimate each instance’s pass rate, then averaging these estimates gives a scenario-level mean pass rate. Section 3.2 explains how uncertainty propagates through these averages when estimating performance on a broader task population.
Metric
Main intuition
Pass@1
Typical single-attempt performance
Pass@k
Can retries rescue the task?
Pass^k
Is success consistently reproducible?
From a practical perspective, a task’s estimated success probability indicates how likely an attempt is to succeed, while its uncertainty estimate indicates how precisely that probability is known. Other metrics considered here include pass@k and
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
. For a given task, the former measures the probability that at least one of
k
k
independent attempts succeeds; the latter measures the probability that all
k
k
attempts succeed.
3 Statistical Analysis Framework
The dataset’s hierarchical structure (scenarios, instances, and samples) requires global metrics that capture model performance at different levels of granularity. Moving up the hierarchy corresponds to a coarse-graining process in which we aggregate performance metrics by averaging. However, this process can obscure important information about model performance in specific domains and on individual instances. For example, Ref. [5] presents a detailed benchmark of several models at the scenario and dataset levels and shows that no model consistently outperforms the others across all scenarios, even when some models lead in the across-scenario rankings. This finding highlights the importance of considering both fine- and coarse-grained metrics. Although pass rates can be aggregated throughout the hierarchy by simple averaging, propagating uncertainty across levels requires additional care, particularly for evaluations with limited numbers of instances [9, 15]. We address this issue in Section 3.2 within the hierarchical uncertainty-propagation framework, and provide an explicit derivation in Appendix A, which accounts for variability at multiple levels and their interactions; the derivation borrows the formalism of coarse-graining [14] from the physics and statistical literature. Informally, coarse-graining is the process of zooming out the description of a system, moving from a microscopic to a macroscopic description, e.g. describing a fluid in terms of its individual constituents versus a continuous field. Mathematically, zooming out consists in averaging the microscopic variables, which inevitably leads to a loss of resolution while highlighting collective, population-level aspects.
3.1 From task distributions to success probabilities
A benchmark contains tasks, not success probabilities. The connection is that each task has a probability of success for the particular agent being evaluated. Let
r
⁡
x
y
∈
{
}
r(x,y)\in\{0,1\}
indicate whether trajectory
y
y
successfully completes task
x
x
according to its evaluation criterion. For a fixed agent configuration and grader, define

ρ
θ
x
=
𝔼
y
∼
π

θ
⋅
∣
x
[
r
x
y
]
ρ
i
≡
ρ
θ
x
i
\rho_{\theta}(x)=\mathbb{E}_{y\sim\pi_{\theta}(\cdot\mid x)}[r(x,y)],\qquad\rho_{i}\equiv\rho_{\theta}(x_{i}).

For a fixed task,
ρ
θ

x
\rho_{\theta}(x)
is a fixed, generally unknown number. Repeated attempts randomize the outcome, not this underlying probability. A benchmark author may anticipate difficulty from task characteristics such as the required reasoning or tool dependencies. However, success probability measures difficulty relative to the evaluated agent and grader: another agent may succeed more or less often on the same task. Like a school assignment, a task can have an intended level of complexity while posing different challenges to different students.
Now imagine selecting tasks from
P
task
P_{\mathrm{task}}
and recording each selected task’s true success probability. The resulting distribution of probabilities is
g
g
. It describes differences across tasks, not uncertainty about the probability of one fixed task. For example, suppose a population contains two tasks, selected with probabilities
and
, on which the agent succeeds with probabilities
and
, respectively. Then
g
g
assigns weight
to
and weight
to
. The weights come from how often tasks are selected; the success probabilities come from the agent’s performance on those tasks. Changing either the task mix or the agent can therefore change
g
g
. Formally, this transformation of the task distribution is called its pushforward through
ρ
θ
\rho_{\theta}
[16, 17, 18]:

g
=
ρ
θ
#

P
task
F
g

t
=
Pr
x
∼
P
task
⁡
ρ
θ

x
≤
t
g=(\rho_{\theta})_{\#}P_{\mathrm{task}},\qquad F_{g}(t)=\Pr_{x\sim P_{\mathrm{task}}}\!\left(\rho_{\theta}(x)\leq t\right).

Here,
F
g

t
F_{g}(t)
is the fraction of the task population, weighted by its selection probabilities, on which the agent’s success probability is at most
t
t
. Writing
ρ
∼
g
\rho\sim g
is shorthand for selecting a task and taking its associated success probability, not an additional independent sampling step:

x
∼
P
task

⟶

ρ
=
ρ
θ

x

⟶

ξ
|
ρ
∼
Bernoulli
⁡
ρ
x\sim P_{\mathrm{task}}\quad\longrightarrow\quad\rho=\rho_{\theta}(x)\quad\longrightarrow\quad\xi\mid\rho\sim\operatorname{Bernoulli}(\rho).

The population’s single-attempt success probability is therefore the mean of
g
g
:
Pr
⁡
ξ
=
=
𝔼
x
∼
P
task

[
ρ
θ

x
]
=
𝔼
ρ
∼
g

[
ρ
]
\Pr(\xi=1)=\mathbb{E}_{x\sim P_{\mathrm{task}}}[\rho_{\theta}(x)]=\mathbb{E}_{\rho\sim g}[\rho]
. In the two-task example, it is
×
+
×
=
0.75\times 0.2+0.25\times 0.8=0.35
. For the finite dataset
𝒟
\mathcal{D}
, selecting an equally weighted task means using the empirical task distribution

P
^
𝒟
=
|
𝒟
|

∑
i
=
|
𝒟
|
δ
x
i
\widehat{P}_{\mathcal{D}}=\frac{1}{|\mathcal{D}|}\sum_{i=1}^{|\mathcal{D}|}\delta_{x_{i}},

where
δ
x
i
\delta_{x_{i}}
is a unit point mass at task
x
i
x_{i}
. This describes selection from the benchmark; it does not make the population distribution known. Replacing each task by its true success probability gives

g
𝒟
=
ρ
θ
#

P
^
𝒟
=
|
𝒟
|

∑
i
=
|
𝒟
|
δ
ρ
θ

x
i
g_{\mathcal{D}}=(\rho_{\theta})_{\#}\widehat{P}_{\mathcal{D}}=\frac{1}{|\mathcal{D}|}\sum_{i=1}^{|\mathcal{D}|}\delta_{\rho_{\theta}(x_{i})}.

Thus,
P
^
𝒟
\widehat{P}_{\mathcal{D}}
puts equal weight on the observed tasks, while
g
𝒟
g_{\mathcal{D}}
puts the same weight on their true success probabilities. The mean of
g
𝒟
g_{\mathcal{D}}
is the true dataset-level pass rate,
|
𝒟
|
−

∑
i
ρ
i
|\mathcal{D}|^{-1}\sum_{i}\rho_{i}
. In practice, the
ρ
i
\rho_{i}
are unknown. Replacing them by the observed pass rates
p
i
=
C
i
/
N
p_{i}=C_{i}/N
defined in Section 2 gives

g
^
𝒟
=
|
𝒟
|

∑
i
=
|
𝒟
|
δ
p
i
\widehat{g}_{\mathcal{D}}=\frac{1}{|\mathcal{D}|}\sum_{i=1}^{|\mathcal{D}|}\delta_{p_{i}}.

Unlike
g
𝒟
g_{\mathcal{D}}
g
^
𝒟
\widehat{g}_{\mathcal{D}}
contains finite-run estimation noise as well as differences in true success probabilities. Even tasks with identical true probabilities can have different observed pass rates after a limited number of attempts. For a single binary outcome, the true success probability determines its distribution, but an estimated pass rate alone does not tell us how precisely that probability is known. Likewise, the dataset’s mean pass rate alone does not reveal how success probabilities vary across tasks.
Finally, estimating performance on the fixed benchmark and estimating performance on a broader task population are different goals. For the benchmark’s own mean, more independent attempts can make estimation uncertainty arbitrarily small. For the population mean, even perfectly known probabilities on those same tasks leave uncertainty about unobserved tasks. The analysis below models benchmark tasks as independent draws from a common task population to quantify this second contribution. This is a modeling assumption, not a guarantee of benchmark construction: deliberately selected or related tasks may require a different sampling model, and more attempts cannot correct an unrepresentative task mix.
3.2 Pass rate and hierarchical uncertainty propagation
In this section we estimate the scenario’s population mean success probability using the law of total variance. We first compute per-instance pass rates and associated uncertainties, then aggregate them at the scenario level by averaging across independently sampled instances.
Uncertainty propagation is not trivial, however, because it encompasses both within-instance variability (due to stochasticity in model behavior) and between-instance variability (due to differences in instance difficulty). Consider the first level of coarse-graining, from instances to a scenario:
1	1. Within a fixed instance, the N
N

outcomes are i.i.d. Bernoulli conditional on its true success probability ρ
i

\rho_{i}

. The number of successes is C
i

C_{i}

, and the empirical pass rate is p
i

p_{i}

:
3	C
i

∣
ρ
i

∼
Binomial
N
ρ
i

p
i

=
C
i

N

σ
p
i

:=
Var
p
i

∣
ρ
i

=
ρ
i

−
ρ
i

N

C_{i}\mid\rho_{i}\sim\operatorname{Binomial}(N,\rho_{i}),\qquad p_{i}=\frac{C_{i}}{N},\qquad\sigma^{2}_{p_{i}}:=\operatorname{Var}(p_{i}\mid\rho_{i})=\frac{\rho_{i}(1-\rho_{i})}{N}.

7	2. Across instances, the success probabilities vary with task difficulty. We model them as independent and identically distributed draws from a common, unknown distribution g
g

:
9	ρ
i

∼
g

𝔼
g

[
ρ
]

=
μ

Var
g

⁡
ρ

=
τ

\rho_{i}\sim g,\qquad\mathbb{E}_{g}[\rho]=\mu,\qquad\operatorname{Var}_{g}(\rho)=\tau^{2}.

12	Here, g
g

is induced by the task distribution within the scenario under consideration through the map ρ
θ

\rho_{\theta}

defined above. We only require that the first two moments of g
g

exist and are finite.

13	3. Conditional on their success probabilities, the runs are independent within and across instances. The instance probabilities ρ
i

\rho_{i}

are also independent across instances.

Now consider
M
=
|
S
|
M=|S|
instances in scenario
S
S
. The scenario-level empirical pass rate is the average of the instance-level pass rates:

p
¯
=
M

∑
i
=
M
p
i
\bar{p}=\frac{1}{M}\sum_{i=1}^{M}p_{i}.

Its uncertainty follows from the law of total variance (see, e.g., Ref. [19] and the derivation in Appendix A):

Var
p
¯
=
𝔼
[
Var
p
¯
∣
ρ
:
M
]
+
Var
𝔼
[
p
¯
∣
ρ
:
M
]
\operatorname{Var}(\bar{p})=\mathbb{E}\!\left[\operatorname{Var}(\bar{p}\mid\rho_{1:M})\right]+\operatorname{Var}\!\left(\mathbb{E}[\bar{p}\mid\rho_{1:M}]\right).

Conditional on
ρ

:
M
\rho_{1:M}
, the instance-level pass rates are independent, so

Var
p
¯
∣
ρ
:
M
=
M
∑
i
=
M
Var
p
i
∣
ρ
i
=
M
∑
i
=
M
σ
p
i
\operatorname{Var}(\bar{p}\mid\rho_{1:M})=\frac{1}{M^{2}}\sum_{i=1}^{M}\operatorname{Var}(p_{i}\mid\rho_{i})=\frac{1}{M^{2}}\sum_{i=1}^{M}\sigma^{2}_{p_{i}}.

Averaging over the instance distribution gives the expected within-instance contribution:

𝔼
[
Var
p
¯
∣
ρ
:
M
]
=
M
∑
i
=
M
𝔼
g
[
σ
p
i
]
=
𝔼
g

[
σ
p
i
]
M
\mathbb{E}\!\left[\operatorname{Var}(\bar{p}\mid\rho_{1:M})\right]=\frac{1}{M^{2}}\sum_{i=1}^{M}\mathbb{E}_{g}[\sigma^{2}_{p_{i}}]=\frac{\mathbb{E}_{g}[\sigma^{2}_{p_{i}}]}{M}.

The conditional mean is

𝔼
[
p
¯
∣
ρ
:
M
]
=
M
∑
i
=
M
ρ
i
\mathbb{E}[\bar{p}\mid\rho_{1:M}]=\frac{1}{M}\sum_{i=1}^{M}\rho_{i}.

Since the
ρ
i
\rho_{i}
are i.i.d. with variance
τ
\tau^{2}
, the between-instance contribution is

Var
𝔼
[
p
¯
∣
ρ
:
M
]
=
Var
M
∑
i
=
M
ρ
i
=
τ
M
\operatorname{Var}\!\left(\mathbb{E}[\bar{p}\mid\rho_{1:M}]\right)=\operatorname{Var}\!\left(\frac{1}{M}\sum_{i=1}^{M}\rho_{i}\right)=\frac{\tau^{2}}{M}.

Combining the two terms gives the total variance of the scenario-level pass rate [9]:

Var
⁡
p
¯
=
τ
+
𝔼
g

[
σ
p
i
]
M
\operatorname{Var}(\bar{p})=\frac{\tau^{2}+\mathbb{E}_{g}[\sigma^{2}_{p_{i}}]}{M}

The first term is between-instance variability and is unaffected by increasing the number of runs
N
N
; this term would still exist when
N
=
N=1
. The second term is within-instance sampling variability and decreases as
N
N
increases. Both terms decrease as the number of independently sampled instances
M
M
increases. Note that if the different tasks had the same difficulty, meaning the same pass-rate probability, the extra term
τ
=
\tau^{2}=0
and only sampling noise would be relevant.
Although run-level variability is averaged as we move up the hierarchy, it remains important at the instance level, where it can identify areas for model improvement and is closely tied to user experience. The same decomposition applies at the next level of the hierarchy, from scenarios to the global level, by treating scenarios as the units being averaged. Applying it recursively yields global performance metrics and uncertainty estimates that account for variability at multiple levels.
To summarize, each instance is sampled
N
N
times to capture within-instance sampling variability; for each instance we can estimate its pass rate and the standard-error on it. The second step, we take an average across instances, that is the average of the pass rates. This mean pass rate now has an error propagated over from each individual instance, and one that captures the variability across instances, that is a population level variability, not a single-instance variability. The two errors scale differently with
N
N
and
M
M
and reveal different aspects of the agent’s performance on the eval set. In the next section we use a toy model as a proxy to show this difference explicitly.
3.2.1 A ”random matrix” toy model
To make the two averaging steps explicit, consider a toy model with an
N
×
M
N\times M
data matrix
X
^
\hat{X}
. Columns represent tasks and rows represent repeated attempts. We retain
i
=
…
M
i=1,\ldots,M
as the instance index and
r
=
…
N
r=1,\ldots,N
as the run index, writing the matrix entry as
X
r

i
X_{ri}
; for
l
=
l=1
, this corresponds to
ξ
i

r
\xi_{ir}
above.
In a real benchmark, each column is a task
x
i
x_{i}
whose agent-specific success probability
ρ
θ

x
i
\rho_{\theta}(x_{i})
is unknown. Here, drawing a probability from
g
g
stands in for sampling a task and taking its associated probability, preserving the binary-outcome model under the assumptions of Section 3.1 without generating task content. The model is

ρ
…
ρ
M
∼
iid
g
X
r

i
∣
ρ
…
ρ
M
∼
Binomial
l
ρ
i
\rho_{1},\ldots,\rho_{M}\overset{\mathrm{iid}}{\sim}g,\quad X_{ri}\mid\rho_{1},\ldots,\rho_{M}\sim\operatorname{Binomial}(l,\rho_{i}),

where entries are conditionally independent given the task probabilities. Draw the
M
M
probabilities once, then generate
N
N
entries in each column using that column’s probability. The positive integer
l
l
counts Bernoulli trials per entry, with
l
=
l=1
recovering binary outcomes. The overall average is

X
¯
=
N

M

∑
i
=
M
∑
r
=
N
X
r

i
\bar{X}=\frac{1}{NM}\sum_{i=1}^{M}\sum_{r=1}^{N}X_{ri}.

For
l
=
l=1
, this is equivalent to Eq. (12), with the two-level average making the hierarchy explicit: repeated entries within each column estimate one task’s mean performance, while differences across column means reflect both task heterogeneity and finite-run noise. Averaging the column means gives the same point estimate as averaging all entries, but uncertainty propagation must preserve the task structure. As in the preceding subsection, the target is population performance: the unconditional variance considers variation in both the selected tasks and their execution outcomes. The conditional moments are

𝔼
⁡
[
X
r

i
∣
ρ
i
]
=
l

ρ
i
𝔼
⁡
[
X
r

i
∣
ρ
i
]
=
l

ρ
i

−
ρ
i
+
l

ρ
i
\mathbb{E}[X_{ri}\mid\rho_{i}]=l\,\rho_{i},\quad\mathbb{E}[X_{ri}^{2}\mid\rho_{i}]=l\,\rho_{i}(1-\rho_{i})+l^{2}\,\rho_{i}^{2}.

From here, the unconditional moments can be defined using the shorthand notations:

q
=
𝔼
ρ
∼
g

[
ρ
⁡
−
ρ
]
v
=
Var
ρ
∼
g
⁡
ρ
q=\mathbb{E}_{\rho\sim g}[\rho(1-\rho)],\quad v=\operatorname{Var}_{\rho\sim g}(\rho).

In the notation of the preceding subsection,
v
=
τ
v=\tau^{2}
and
q
/
N
=
𝔼
g

[
σ
p
i
]
q/N=\mathbb{E}_{g}[\sigma^{2}_{p_{i}}]
, where
σ
p
i
\sigma^{2}_{p_{i}}
is the conditional sampling variance of the Bernoulli pass-rate estimator. Thus, for
l
=
l=1
v
v
and
q
/
N
q/N
we recover the between-instance and expected within-instance variance contributions, respectively. Using this in the definition of the unconditional variance of
X
r

i
X_{ri}
:

Var
⁡
X
r

i
=
𝔼
⁡
[
X
r

i
]
−
𝔼

[
X
r

i
]
=
l

q
+
l

𝔼

[
ρ
]
−
l

𝔼

[
ρ
]
=
l

q
+
l

v
\operatorname{Var}(X_{ri})=\mathbb{E}[X^{2}_{ri}]-\mathbb{E}[X_{ri}]^{2}=l\,q+l^{2}\,\mathbb{E}[\rho^{2}]-l^{2}\mathbb{E}[\rho]^{2}=l\,q+l^{2}\,v.

(a) Data: rows are repeated samples; columns are instances

ρ
ρ
⋯
ρ
M
X
^
=

X
X
⋯
X

M
X
X
⋯
X

M

⋱

X
N

X
N

⋯
X
N

M
\begin{array}[]{c@{\quad}c}\hfil\hskip 9.24994pt&\begin{array}[]{cccc}\rho_{1}&\rho_{2}&\cdots&\rho_{M}\end{array}\\[-2.0pt] \hat{X}=\hfil\hskip 9.24994pt&\begin{pmatrix}X_{11}&X_{12}&\cdots&X_{1M}\\ X_{21}&X_{22}&\cdots&X_{2M}\\ \vdots&\vdots&\ddots&\vdots\\ X_{N1}&X_{N2}&\cdots&X_{NM}\end{pmatrix}\end{array}

The overall average is defined in Eq. (20).

(b) Covariance within one column: pair every row with every row

Σ
i
=
d
o
⋯
o
o
d
⋯
o

⋱

o
o
⋯
d
d
=
l

q
+
l

v
:

N

diagonal entries
o
=
l

v
:

N
⁡
N
−

off-diagonal entries
\Sigma_{i}=\begin{pmatrix}{\color[rgb]{0,0,1}d}&{\color[rgb]{0.7,0,0}o}&\cdots&{\color[rgb]{0.7,0,0}o}\\ {\color[rgb]{0.7,0,0}o}&{\color[rgb]{0,0,1}d}&\cdots&{\color[rgb]{0.7,0,0}o}\\ \vdots&\vdots&\ddots&\vdots\\ {\color[rgb]{0.7,0,0}o}&{\color[rgb]{0.7,0,0}o}&\cdots&{\color[rgb]{0,0,1}d}\end{pmatrix},\hskip 18.49988pt\begin{array}[]{ll}{\color[rgb]{0,0,1}d=lq+l^{2}v}:&N\text{ diagonal entries},\\[3.0pt] {\color[rgb]{0.7,0,0}o=l^{2}v}:&N(N-1)\text{ off-diagonal entries}.\end{array}

Figure 3: Data layout and unconditional covariance structure, panels (a)–(b). Each data column shares one latent probability
ρ
i
\rho_{i}
. Diagonal covariance entries contain both sampling noise and instance variability; off-diagonal entries within a block contain only the shared instance contribution.
With this, we can compute the unconditional variance of
X
¯
\bar{X}
using Eq.(20):

Var
⁡
X
¯
=
N

M

Var
⁡
∑
i
=
M
∑
r
=
N
X
r

i
=
N

M

∑
i
=
M
∑
r
=
N
∑
r
′
=
N
Cov
⁡
X
r

i
X
r
′

i
\displaystyle\operatorname{Var}(\bar{X})=\frac{1}{N^{2}M^{2}}\operatorname{Var}\left(\sum_{i=1}^{M}\sum_{r=1}^{N}X_{ri}\right)=\frac{1}{N^{2}M^{2}}\sum_{i=1}^{M}\sum_{r=1}^{N}\sum_{r^{\prime}=1}^{N}\operatorname{Cov}(X_{ri},X_{r^{\prime}i}).

Figure 3 distinguishes the data matrix from the covariance matrix used in this sum. For a fixed column
i
i
, let
𝐱
i
=
X

i
…
X
N

i
⊤
\mathbf{x}_{i}=(X_{1i},\ldots,X_{Ni})^{\top}
; its unconditional covariance matrix has entries

Σ
i
r

r
′
=
Cov
⁡
X
r

i
X
r
′

i
=
l

q

δ
r

r
′
+
l

v
(\Sigma_{i})_{rr^{\prime}}=\operatorname{Cov}(X_{ri},X_{r^{\prime}i})=lq\,\delta_{rr^{\prime}}+l^{2}v.

For
r
≠
r
′
r\neq r^{\prime}
, conditional independence gives
𝔼
⁡
[
X
r

i

X
r
′

i
∣
ρ
i
]
=
l

ρ
i
\mathbb{E}[X_{ri}X_{r^{\prime}i}\mid\rho_{i}]=l^{2}\rho_{i}^{2}
, hence the off-diagonal covariance is
l

v
l^{2}v
. This unconditional covariance arises because both entries share the same randomly selected task probability; the executions remain independent conditional on that probability. Different columns are independent and have zero cross-covariance. The diagonal here therefore refers to pairing an entry with itself, not to the diagonal of the rectangular data matrix
X
^
\hat{X}
All columns: independent covariance blocks

Cov
⁡
𝐱
𝐱

𝐱
M
=
Σ
⋯
Σ
⋯

⋱

⋯
Σ
M
\operatorname{Cov}\begin{pmatrix}\mathbf{x}_{1}\\ \mathbf{x}_{2}\\ \vdots\\ \mathbf{x}_{M}\end{pmatrix}=\begin{pmatrix}\Sigma_{1}&0&\cdots&0\\ 0&\Sigma_{2}&\cdots&0\\ \vdots&\vdots&\ddots&\vdots\\ 0&0&\cdots&\Sigma_{M}\end{pmatrix}

Var
⁡
X
¯
=
M

N
⏞
diagonal count

d
+
M

N

N
−
⏞
off-diagonal count

o
N

M
=
l

q
N

M
+
l

v
M
\operatorname{Var}(\bar{X})=\frac{\overbrace{MN}^{\text{diagonal count}}\,{\color[rgb]{0,0,1}d}+\overbrace{MN(N-1)}^{\text{off-diagonal count}}\,{\color[rgb]{0.7,0,0}o}}{(NM)^{2}}=\frac{lq}{NM}+\frac{l^{2}v}{M}.

Figure 4: Unconditional covariance across all task columns. Blocks for different columns have zero cross-covariance. The variance of the overall average is the sum of all covariance entries divided by
N

M
(NM)^{2}
Fig. (4) shows the covariance structure across all task columns. Each of the
M
M
covariance blocks has
N
N
diagonal elements with
l

q
+
l

v
lq+l^{2}v
and
N
⁡
N
−
N(N-1)
ordered off-diagonal elements with
l

v
l^{2}v
. Using this in Eq. (24) we obtain the general expression for the unconditional variance:

Var
⁡
X
¯
=
M
N

M

[
N
⁡
l

q
+
l

v
+
N
⁡
N
−

l

v
]
=
l

q
N

M
+
l

v
M
\operatorname{Var}(\bar{X})=\frac{M}{N^{2}M^{2}}\left[N(lq+l^{2}v)+N(N-1)l^{2}v\right]=\frac{lq}{NM}+\frac{l^{2}v}{M}.

Choosing
l
=
l=1
, we now recover Eq. (18). More rows improve the precision of each task mean, reducing the within-task contribution by
/
N
1/N
. The between-task contribution reflects variation in true success probabilities and does not receive this additional reduction. Both contributions are reduced by averaging over
M
M
tasks. If every task has the same true success probability,
v
=
v=0
; sampling different probabilities from a common
g
g
does not impose that condition.

Figure 5: Two-step averaging of one observed matrix with
M
=
M=20
tasks. (a) The outcome of the matrix generation process for the
M
M
tasks, showing only the first
N
=
N=20
rows of binary outcomes for convenience. (b) Task-level means with estimated SE. (c) The within-task and noise-corrected between-task contributions to the hierarchical variance estimate, compared with the pooled estimate; both methods give the same mean. (d) SE estimates from nested row prefixes of the same
×
100\times 20
matrix. Repeated attempts are not additional independent tasks.
An explicit numerical example
To make things concrete, we compare two ways of estimating uncertainty in population mean performance from the same observations: preserving the task structure, or incorrectly treating every execution as an independent task. Both produce the same mean, but different standard errors. Figure 5 follows the analysis of a single observed matrix with
M
=
M=20
tasks and binary outcomes (
l
=
l=1
). The task probabilities
ρ
i
\rho_{i}
are drawn once from
g
=
Uniform
⁡
g=\operatorname{Uniform}(0,1)
, then for each column
i
i
, we sample
N
=
N=100
entries independently with success probability
ρ
i
\rho_{i}
to obtain a
×
100\times 20
matrix. Eq. (20) can be though of as a two step process: first take task level means and their errors, then take the mean of these single task means and combine their standard errors hierarchically using Eq. (26). For comparison, flattening the same matrix and treating all entries as independent task-level evidence gives:

SE
^
pooled
=
s
X
N

M
s
X
=
N

M
−

∑
r
=
N
∑
i
=
M
X
r

i
−
X
¯
\widehat{\operatorname{SE}}_{\mathrm{pooled}}=\sqrt{\frac{s_{X}^{2}}{NM}},\qquad s_{X}^{2}=\frac{1}{NM-1}\sum_{r=1}^{N}\sum_{i=1}^{M}(X_{ri}-\bar{X})^{2}.

Because averaging is a linear operation and each task has the same number of runs, averaging the task-level means is equivalent to averaging all matrix entries. The pooled SE, however, ignores the hierarchy: additional runs improve estimates of existing tasks rather than providing additional independent tasks. Likewise, simply averaging the individual task SEs does not propagate uncertainty through the second averaging step. At
N
=
M
=
N=M=20
, both procedures give
X
¯
=
\bar{X}=0.4825
, but the hierarchical SE is
and the pooled SE is
, a factor of approximately
smaller. The propagated within-task contribution alone has SE
. The plot also compares estimates from nested row prefixes,
N
∈
{
}
N\in\{2,5,10,20,50,100\}
, of this same matrix. Thus, the discrepancy is not caused by different observations or a different mean estimator, but by treating repeated executions as additional independent tasks. Panel (d) makes the consequence visible: the pooled SE continues to shrink with more runs, while the hierarchical SE retains uncertainty associated with having evaluated only 20 tasks.
p

a

s

s

@

k
pass@k
and its Uncertainty
We now consider another important metric in agent evaluation [6]:
p

a

s

s

@

k
pass@k
, the probability that at least one of
k
k
independent attempts succeeds on the same task. The gap between
p

a

s

s

@

pass@1
and
p

a

s

s

@

k
pass@k
reveals solutions that the current policy can produce but does not produce consistently. This can motivate reinforcement fine-tuning (RFT) aimed at increasing single-attempt success by making successful behaviors more likely [20, 21]. However,
p

a

s

s

@

k
pass@k
describes repeated sampling from the current policy; it neither predicts nor bounds the performance achievable after training. Given
C
i
C_{i}
successes in
N
N
independent attempts on task
i
i
, the unbiased estimator of
p

a

s

s

@

k
pass@k
is

h
k

C
i
=
−
N
−
C
i
k
N
k
≤
k
≤
N
h_{k}(C_{i})=1-\frac{\binom{N-C_{i}}{k}}{\binom{N}{k}},\qquad 1\leq k\leq N.

Here,
N
−
C
i
k
=
\binom{N-C_{i}}{k}=0
when
N
−
C
i
<
k
N-C_{i}<k
. The estimator averages the at-least-one-success indicator over all size-
k
k
subsets drawn without replacement from the observed runs. This subset construction is distinct from the
k
k
future independent attempts whose success probability it estimates. Over repeated evaluations,
𝔼
⁡
[
h
k

C
i
∣
ρ
i
]
=
−
−
ρ
i
k
\mathbb{E}[h_{k}(C_{i})\mid\rho_{i}]=1-(1-\rho_{i})^{k}
. Before evaluating its standard error, we summarize a few properties of the estimator; a constructive derivation is provided in Appendix B:
•	• If C
i

=

C_{i}=0

, then h
k

C
i

=

h_{k}(C_{i})=0

for every admissible k
k

: no observed subset contains a success. This does not imply that the true success probability is zero.

•	• If k
=

k=1

, the estimator reduces to the empirical pass rate, h

C
i

=
C
i

/
N

h_{1}(C_{i})=C_{i}/N

•	• For large N
N

with k
k

fixed, the estimator can be approximated as (see also Appendix B.3):
•
•	h
k

C
i

≃
−
−
p
i

k

h_{k}(C_{i})\simeq 1-(1-p_{i})^{k},

•
•	(29)
•	where p
i

=
C
i

/
N

p_{i}=C_{i}/N

is the empirical pass rate for instance i
i

. The expression on the right is a plug-in point estimate, not the exact unbiased estimator at finite N
N

Under
C
i
|
ρ
i
∼
Binomial
⁡
N
ρ
i
C_{i}\mid\rho_{i}\sim\operatorname{Binomial}(N,\rho_{i})
, the estimator’s standard error is the square root of its exact conditional sampling variance:

Var
⁡
h
k

C
i
∣
ρ
i
=
∑
c
=
N
h
k

c

N
c

ρ
i
c

−
ρ
i
N
−
c
−
−
−
ρ
i
k
\operatorname{Var}\!\left(h_{k}(C_{i})\mid\rho_{i}\right)=\sum_{c=0}^{N}h_{k}(c)^{2}\binom{N}{c}\rho_{i}^{c}(1-\rho_{i})^{N-c}-\left(1-(1-\rho_{i})^{k}\right)^{2}.

Related finite-sample analysis of the
p

a

s

s

@

k
pass@k
estimator is presented in the recent manuscript [7]. Appendix B.2 gives our derivation of these moments using the logarithm of the estimator’s characteristic function. The first two cumulants give the mean and variance exactly, without a truncation approximation; further derivatives give higher-order cumulants.
The variance formula is exact at the true probability
ρ
i
\rho_{i}
. In applications, substituting
p
i
=
C
i
/
N
p_{i}=C_{i}/N
and taking the square root gives a plug-in estimate of the standard error. This distinction applies to both metrics considered here. In particular, observing
C
i
=
C_{i}=0
or
C
i
=
N
C_{i}=N
makes this estimated SE zero, but does not establish that the true probability is exactly zero or one.

Figure 6: Estimated standard error for
k
=
k=1,5,10
at fixed
N
=
N=20
. Solid lines use the exact variance in Eq. (30) evaluated at
p
i
=
C
i
/
N
p_{i}=C_{i}/N
; open circles show Monte Carlo estimates under the same fitted binomial model. Dashed lines show the delta-method approximation.
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
and its Uncertainty
Unlike
p

a

s

s

@

k
pass@k
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
, introduced in
τ
\tau
-bench [1], is the probability that all
k
k
independent attempts succeed on the same task. For task
i
i
with true success probability
ρ
i
\rho_{i}

pass^

k

ρ
i
=
Pr
⁡
X
=
…
X
k
=
∣
ρ
i
=
ρ
i
k
\text{pass\textasciicircum}\mkern 1.0muk(\rho_{i})=\Pr(X_{1}=1,\ldots,X_{k}=1\mid\rho_{i})=\rho_{i}^{k},

where
X
…
X
k
X_{1},\ldots,X_{k}
are conditionally independent Bernoulli outcomes. This is the success–failure counterpart of
p

a

s

s

@

k
pass@k
: at least one success is the complement of all
k
k
attempts failing. Given
C
i
C_{i}
successes in
N
N
independent attempts, the unbiased estimator [1] is

Q
^
k

C
i
=
C
i
k
N
k
≤
k
≤
N
\widehat{Q}_{k}(C_{i})=\frac{\binom{C_{i}}{k}}{\binom{N}{k}},\qquad 1\leq k\leq N,

with
Q
^
k

C
i
=
\widehat{Q}_{k}(C_{i})=0
if
C
i
<
k
C_{i}<k
. This estimator averages the all-success indicator over subsets of
k
k
distinct observed runs, selected without replacement, and satisfies
𝔼
⁡
[
Q
^
k

C
i
∣
ρ
i
]
=
ρ
i
k
\mathbb{E}[\widehat{Q}_{k}(C_{i})\mid\rho_{i}]=\rho_{i}^{k}
. Its exact conditional variance is

Var
⁡
Q
^
k

C
i
∣
ρ
i
=
∑
r
=
k
k
r

N
−
k
k
−
r
N
k

ρ
i

k
−
r
−
ρ
i

k
\operatorname{Var}(\widehat{Q}_{k}(C_{i})\mid\rho_{i})=\sum_{r=1}^{k}\frac{\binom{k}{r}\binom{N-k}{k-r}}{\binom{N}{k}}\left(\rho_{i}^{\,2k-r}-\rho_{i}^{\,2k}\right).

The coefficient in the summand is the probability that two independently and uniformly chosen size-
k
k
subsets of the
N
N
samples overlap in exactly
r
r
attempts; impossible overlaps have coefficient zero. Their shared samples induce the covariance. Both unbiased estimators are U-statistics, and this subset-overlap argument specializes classical U-statistic variance theory [22, 23]. Recent manuscripts also analyze finite-sample estimation and uncertainty for
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
[7, 8]; here, these per-task results are incorporated into the hierarchical uncertainty framework. Replacing
ρ
i
\rho_{i}
by
−
ρ
i
1-\rho_{i}
in Eq. (33) gives the variance of the unbiased
p

a

s

s

@

k
pass@k
estimator in Eq. (30): taking one minus the all-failure estimator leaves its variance unchanged. A simpler alternative estimates
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
by substituting the empirical pass rate
p
i
=
C
i
/
N
p_{i}=C_{i}/N
into
ρ
i
k
\rho_{i}^{k}
:

Q
~
k

C
i
=
p
i
k
=
C
i
N
k
\widetilde{Q}_{k}(C_{i})=p_{i}^{k}=\left(\frac{C_{i}}{N}\right)^{k}.

Unlike Eq. (32), this plug-in estimator averages the all-success indicator over ordered
k
k
-tuples drawn with replacement from the observed runs. Reusing an observed run is not equivalent to obtaining a fresh independent outcome. For
k
>
k>1
and
<
ρ
i
<
0<\rho_{i}<1
, the estimator is upward biased: because raising a probability to the
k
k
th power is convex, fluctuations in
p
i
p_{i}
increase the average of
p
i
k
p_{i}^{k}
above
ρ
i
k
\rho_{i}^{k}
. At
k
=
k=1
, both estimators reduce to
p
i
p_{i}
Appendix C gives the exact conditional mean and variance of the plug-in estimator. Its standard error measures variation around its own expectation, not its bias relative to
ρ
i
k
\rho_{i}^{k}
; a smaller SE therefore does not by itself imply a more accurate estimator.

Figure 7: Comparison of the unbiased and plug-in estimators for
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
at fixed
N
=
N=20
and
k
=
k=5
. (Left) Point estimates as functions of the observed success count
C
i
C_{i}
. (Right) Estimated standard errors from the exact variance formulas evaluated at
p
i
=
C
i
/
N
p_{i}=C_{i}/N
(lines), compared with Monte Carlo estimates under the same fitted binomial model (open markers).
For either estimator, we estimate its standard error by substituting
p
i
p_{i}
for
ρ
i
\rho_{i}
in its exact variance formula and taking the square root. Plugging into a variance formula is a separate choice from using a plug-in point estimator: it can be done for the unbiased estimator as well. Figure 7 compares the point estimators and their estimated standard errors.
The uncertainty formulas in these two subsections concern individual tasks. Benchmark metrics are obtained by computing the per-task estimates first and then averaging with the chosen task weights; for
k
>
k>1
, applying the nonlinear metric to a pooled mean pass rate generally gives a different quantity. For inference about a task population, the law of total variance from Section 3.2 must also account for differences in the underlying per-task metric,
−
−
ρ
i
k
1-(1-\rho_{i})^{k}
or
ρ
i
k
\rho_{i}^{k}
, across independently sampled tasks. Conditional on a fixed benchmark, only the execution-sampling contribution remains.

4 Empirical Analysis
In this section we apply the statistical framework developed above to results obtained on the thinkingbox dataset [5]; in particular we apply a the framework introduced in the previous sections to the Qwen-3.8-27b model [24], via a side-by-side (SBS) analysis of the base and reinforcement fine-tuned model, see Ref. [5] for training details. We provide few additional insights into the comparative performance of the two models, beyond what is reported in the original study. Although we choose to presents details for this specific dataset, the formalism and general analysis prinicple, are independent of the specific benchmark. In the following we refer to the base and reinforcement fine-tuned models’ results simply as base and RLFT, respectively.
The benchmark consists of five different business scenarios, each comprising

∼
\sim 100
evaluation instances. Overall metrics aggregate across attempts, tasks, and scenarios using the equal averaging defined above. We first consider mean pass-rate at different level of aggregation, as explained in the previous sections. Fig. (8) shows the comparison between the base and RLFT models, both overall and at the scenario level. In particular we focus on the performance gap and report it alongside the corresponding standard errors, propagated according to the statistical framework introduced above and again on the gap itself. Perhaps not surprisingly, the magnitude of the gap varies across scenarios, highlighting differering learning dynamics and the varying impact of reinforcement fine-tuning across different business contexts. The disparity itself depends on the base model (the prior), but can be further increased or mitigated by the fine-tuning process.

Figure 8: Mean pass-rate comparison between the base and RLFT (candidate) models. Left: overall mean pass rates and their paired gap. Right: scenario-level performance gaps (RLFT minus base), with instance counts
n
n
. Error bars indicate standard errors; the blue line and shaded band indicate the overall mean gap and one standard error. The scenario aggregated metrics do not reveal the full picture of model performance across different business scenarios.
We can also zoom in at the instance level to better understand the gap distribution and the error characteristics induced by the training dynamics. Fig. (9) provides an example of such an instance-level analysis, highlighting how individual evaluation instances contribute to the overall performance gap and its variability.

Figure 9: Distribution of the performance gap across individual instances in the
-instance banking support scenario, highlighting variability and error characteristics. Green indicates improvements while red indicates regressions. No change is shown in gray.
Comparing to the scenario-level analysis in Fig. 8, the instance-level view reveals the heterogeneity in model performance across individual evaluation instances, and also how individual errors are washed out in the aggregated metrics, that is the essence of coarse-graining, see Section 3. Figure 9 shows only the 104 instances in the banking support scenario, comparing the same instance across the two models. Table 1 reports counts separately for each scenario, including instances with increased, decreased, or unchanged observed pass rates. Within each scenario, we count changes whose per-instance approximate
95\%
Wald intervals exclude zero: the interval is the observed RLFT-minus-base pass-rate difference plus or minus
times its estimated standard error, obtained by adding the two binomial plug-in variances under conditional independence of the models’ executions.
Metric
booking
auto insurance
consulting services
retail
banking support
number of instances
baseline mps
±
\pm
ste
±
0.534\pm 0.033
±
0.479\pm 0.032
±
0.457\pm 0.035
±
0.640\pm 0.041
±
0.479\pm 0.030
candidate mps
±
\pm
ste
±
0.627\pm 0.035
±
0.565\pm 0.040
±
0.545\pm 0.037
±
0.679\pm 0.042
±
0.624\pm 0.034
mean gap
±
\pm
ste
±
0.093\pm 0.011
±
0.086\pm 0.011
±
0.088\pm 0.011
±
0.039\pm 0.008
±
0.145\pm 0.012
tests improved
tests degraded
tests no change
significant changes (95% CI)
no change total
no change both zero
no change both same nonzero
Table 1: Separate comparisons of the baseline and candidate models within each scenario. Each column reports scenario-level mean pass rates (mps), their standard errors and candidate-minus-baseline gaps, together with counts of instance-level changes. No aggregation across scenarios is performed in this table.
4.1 Task Coverage, Reliability and Distributional Shifts
While
P

a

s

s

@

Pass@1
(pass-rate) measures average success probability, larger
k
k
increasingly measures coverage: whether a task has any appreciable chance of being solved. Fig (10) shows the mean pass@5 and pass@20 across scenarios for the baseline and candidate models. The two plots tell a differnt story: while a significant improvement is observed at
p

a

s

s

@

pass@1
, already at
k
=
k=5
the difference between the two models is not statistically significant, and at
k
=
k=20
the performance is almost indistinguishable. For the overall task-population comparison, the approximate
95\%
confidence intervals for the mean differences at
k
=
k=5
and
k
=
k=20
both include zero. This pattern is consistent with the interpretation that the RL fine-tuned model mainly improves the probability of success for tasks that are already solvable by the baseline, without substantially increasing coverage for harder tasks; in the next section we show the same effect by looking at the distributional shift across the two models.

Figure 10: Blue: Base model, Orange: Candidate model. Top row: mean
p

a

s

s

@

k
pass@k
(task coverage). Bottom row: mean
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
(reliability). Left column:
k
=
k=5
; right column:
k
=
k=20
. Error bars indicate propagated standard errors.
Although the task-coverage point estimates change little in our candidate model, reliability shows a more noticeable improvement, suggesting that the candidate model is more consistent in solving tasks it can handle, even if it does not cover substantially more tasks overall. Although the two metrics are related, they capture different aspects of model performance, and improvements in reliability can be valuable even when task coverage remains similar.
Finally, we examine the effect of model training within a distributional shift point of view. Although this analysis is not part of our discussion on uncertaining quantification, it nevertheless provides a more holistic representation of the effect of model training on the task performance. Fig. (11) illustrates the pass rate distribution before and after fine tuning. Two clear trends can be observed: first, there is a noticeable shift towards higher pass rates for the candidate model, particularly in the high pass-rate region; second, the distribution indicates that the model is becoming more reliable in the Goldilocks Zone, where task difficulty is optimal for learning. Finally, some of the tasks that had low pass rate, and were previously outside of the Goldilocks Zone, moved into the Goldilocks Zone and experienced improved success rates, while few regressed. Understading regression behaviour is paramount for evaluating model improvements and to develop novel training strategies to mitigate negative impacts on previously well-performing tasks.

Figure 11: Distributional shift of model performance across different scenarios of mean pass rate for the baseline and candidate models across different bins of task difficulty. Goldilocks Zone indicates the range of task difficulty where the moddel can learn more efficiently. The figures identifies a push towards higher pass rates for the candidate model, particuarly in the high pass-rate region.
5 Conclusion
Reliable evaluation of agentic systems requires more than an aggregate success score: it requires identifying what a metric measures, how precisely it has been estimated, and which differences are hidden by aggregation. We have presented a statistical framework organized around scenarios, task instances, and repeated samples, distinguishing stochastic execution variability from finite-sample estimation uncertainty and heterogeneity in task difficulty. Connecting this hierarchy to coarse-graining makes explicit both the value and the limitations of benchmark averages: they summarize collective behavior, but cannot by themselves characterize instance-level reliability or reveal localized regressions.
Within this framework, we have analyzed mean pass rate,
p

a

s

s

@

k
pass@k
, and
pass^

k
\text{pass\textasciicircum}\mkern 1.0muk
, including exact finite-sample sampling variances for the unbiased estimators of the latter two metrics and hierarchical uncertainty propagation. These results give a principled basis for attaching uncertainty estimates to commonly reported scores and interpreting model comparisons. They also clarify that single-attempt performance, task coverage under retries, and repeated-success reliability answer different questions; no one of these metrics is a substitute for the others.
The Thinkingbox case study [5] illustrates the practical importance of this distinction. For the base and reinforcement fine-tuned Qwen-3.8-27b models considered here, improved mean pass rate coexists with similar coverage at larger
k
k
and higher point estimates of repeated-success reliability. Together with the instance-level gaps and the shift toward higher pass rates, this pattern shows that the fine-tuned model is making already-solvable tasks more consistently successful, rather than substantially expanding task coverage, although some previously unsolved tasks may still benefit from fine-tuning, as shown by the instance-level and distributional analyses. Scenario averages nevertheless conceal individual improvements and regressions, emphasizing why aggregate gains should be examined alongside paired task-level comparisons and their uncertainty.
The resulting recommendation is to report mean pass rate, coverage, and reliability jointly, with uncertainty estimates at the relevant aggregation levels and sufficient instance-level detail to expose regressions. Extending this analysis to dependent executions and evaluation-budget allocation is a natural direction for future work. Ultimately, progress in agentic systems should be judged not only by whether average performance increases, but by whether that improvement is statistically supported, broadly distributed across tasks, and aligned with the reliability users actually need.
Use of Large Language Models (LLMs)
We used large language models (LLMs) to assist with manuscript drafting and editing, as well as code and math development. The authors developed the research ideas and methodology, derived main mathematical expressions, conducted the experiments, analyzed the results, and reviewed the LLM-assisted content and code. The authors take full responsibility for the final content of this work.