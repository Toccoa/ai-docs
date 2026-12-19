# 原文存档｜Reward is All You Need for Adversarial Evaluation and Hardening of Agentic AI Systems

> 来源：arXiv:2612.26283v1（cs.CR）　｜　日期：2026-12-16
> 原文链接：https://arxiv.org/abs/2612.26283
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

The security of agentic AI systems is inseparable from our ability to discover their vulnerabilities. In the absence of general robustness guarantees for agentic AI systems, security must be assessed empirically against adversaries of specified capability. The credibility of such assessments depends on the adversary’s ability to both optimize attacks and adapt to deployed defenses. However, the composition of models, guardrails, and external tools into non-differentiable systems challenges conventional gradient-based adversarial optimization, even under white-box access. We posit that RL (RL) provides the methodological foundation for addressing this problem. By formulating adversarial evaluation as sequential decision-making, RL recovers gradient-based optimization of attacker policies from observable system-level outcomes, without requiring gradients through the target system. We formally establish this property for adversarial prompt generation, even under binary attack-success feedback. This capability underpins both empirical security assessment and iterative adversarial hardening. We therefore advocate RL-driven adversarial evaluation and hardening as foundational practices for agentic AI security, emphasizing that security claims are only as credible as the adversaries against which they are tested.
I Introduction
Artificial intelligence is undergoing a fundamental architectural transition. Whereas earlier AI systems often consisted of a single model mapping an input to an output, contemporary agentic systems increasingly orchestrate multiple models, guardrails, retrieval-augmented generation, external tools, memory, and stateful workflows [1]. Their behavior emerges not from an isolated model but from interactions among components, information flows, and decisions made over time. Consequently, adversarial robustness must be assessed at the system level rather than at the level of individual models. The security implications of an adversarial input are determined by the system’s execution as a whole, irrespective of the internal mechanisms through which a security violation occurs.
Adversarial machine learning (AML) has traditionally assessed robustness by optimizing inputs to induce undesirable model behavior [2, 3]. Gradient-based methods were leveraged as powerful means of constructing adversarial examples, while multiple works have established that apparent robustness may reflect inadequate attack optimization rather than genuine security [4, 5, 6]. Failure to discover an adversarial example does not establish that none exists. Robustness measurements are therefore inseparable from the adversary used to obtain them, including its capabilities, optimization procedure, and computational budget.
For ordinary neural networks, adversarial examples are conventionally optimized iteratively using gradients of the adversarial loss with respect to the input [4]. Agentic AI systems however challenge this convention: discrete decisions, non-differentiable components, dynamically retrieved content, and external interactions prevent actionable end-to-end gradients from system-level security outcomes to attacker-controlled inputs [7]. We refer to this setting as zero-box, where white-box access does not necessarily enable end-to-end gradient-based attacks. Moreover, adversaries may need to optimize not only the input but also which components to target, interaction sequences, and responses to intermediate defenses. The object of optimization is no longer simply an input perturbation, but an attack strategy against an interactive system.
In the absence of general robustness guarantees, security must be assessed empirically. While a successful attack falsifies a security claim, a failed one does not establish it. The evidential value of a security assessment is therefore bounded by the strength of the adversary [8, 9]. Meaningful evaluation therefore requires both optimization, to maximize the probability of violating a specified security property, and adaptation, to revise attack strategies in response to deployed defenses and observed system behavior [10]. Open-ended adaptation has traditionally relied on human expertise [11]. Recent work shows that parts of it can be automated by using LLMs as attackers [12, 13, 14]. The key question is therefore not whether automated adaptation is possible, but whether it can be combined with end-to-end attack optimization in a general and scalable framework.
We argue that RL provides exactly this capability by casting adversarial evaluation as sequential decision making [15]. An attacker interacts with the target system, performs actions, and is rewarded based on observable system-level outcomes, e.g. a guardrail detecting an injection, unauthorized information being disclosed, or an output violating a security property. Note that RL recovers gradient-based adversarial optimization by differentiating through the attacker policy rather than the target system that is not end-to-end differentiable [13]. Additionally, as the deployed defenses are part of the environment, the learned policy adapts to them by merging optimization and adaptation into a single process [16]. Whether the attack surface comprises text, images, retrieved documents, or tool calls, the security question can be expressed in terms of actions, observations, and outcome-based rewards. RL thus provides a unifying foundation for the adversarial evaluation and continuous hardening of agentic AI systems.
In this paper, we advance the following positions:
•	• Adversary-relative security. Empirical security claims must be qualified by the threat model, attacker capabilities, and budget [17].

•	• Optimization and adaptation. Reliable evaluation requires adversaries that optimize for security violations and adapt to deployed defenses.

•	• RL as a unifying framework. RL unifies adversarial optimization and adaptation, recovering gradient-based policy optimization from binary outcomes even in non-differentiable, zero-box, systems.

•	• RL-driven evaluation and hardening. RL should underpin iterative adversarial evaluation, system hardening, and reassessment, with explicit reporting of attacker capabilities and computational budgets [18].

II Background
As agentic AI systems proliferate, inherent security limitations are becoming more prominent. With indirect prompt injection, an agent can be manipulated through untrusted external content, leading to unintended tool calls, disclosure of sensitive information, or violations of the user’s original intent. Benchmarks such as InjecAgent [19], AgentDojo [20], Agent Security Bench [21], and LLMail-Inject [22], have formalized important classes of these vulnerabilities and enabled more systematic comparisons of attacks and defenses. Meanwhile, automated red-teaming methods have progressed from LLM-assisted prompt refinement, as in PAIR [14], to structured search methods such as Tree of Attacks with Pruning (TAP) [12]. These approaches demonstrate that LLM-based automation can already improve upon static, manually designed attacks. Nevertheless, the problem of systematically optimizing an attacker across heterogeneous, stateful systems remains a key methodological challenge.
Recent work has provided compelling evidence that RL is indeed a powerful tool to address this challenge [23]. RL-Hammer [24] trains attackers to generate prompt injections and jailbreaks using outcome-driven feedback, while PISmith [25] and Climbing the Hill [26] apply RL to black-box red-teaming against prompt-injection defenses and frontier models respectively. NeuroStrike [27] leverages safety-neuron analysis to guide RL-based adversarial prompt generation. Stable-GFlowNet [28] is a reward-driven approach that pursues distribution matching rather than expected-return maximization, emphasizing adversarial diversity. Meanwhile, OpenAI has also employed end-to-end RL-based automated red teaming to discover and mitigate prompt-injection vulnerabilities in its ChatGPT Atlas browser agent [29]. Collectively, these works establish reward-driven optimization as a practical methodology for discovering failures in defended LLM systems, and they motivate its use as a general framework for adversarial evaluation whenever the target is non-differentiable but can be interacted with and security outcomes can be observed.
Moreover, research on automated prompt-injection attacks shows that black-box methods often outperform gradient-based white-box attacks [12, 30, 31, 32]. This ostensibly unintuitive phenomenon highlights the limitations of gradient-based white-box attacks in LLMs [33, 34, 35], namely the lack of actionable end-to-end gradients, difficulty performing arbitrary prompt modifications, and reliance on models being open-source. While prominent black-box approaches [12, 30] leverage LLMs to adapt adversarial inputs, the parameters of the underlying generative policy remain fixed, limiting adaptation to inference-time search and refinement. We argue that RL combines the strengths of both paradigms by recovering gradient-based adversarial optimization at the policy level, directly generating admissible adversarial inputs, and leveraging signals beyond the sparse reward of attack success. It thereby lets the attacker learn and adapt to target-specific vulnerabilities from observable system-level feedback, without requiring the target to be differentiable.

Fig. 1: General information-flow pipeline of an agentic AI system. The blue box illustrates the zero-box setting, where despite white-box access and full computational visibility, it is impossible to backpropagate a gradient on a loss computed on System Response with respect to the input (User Prompt).
III Framework
Ideally, the robustness of AI systems would be established by formally verifying that no admissible input can induce a security violation. Even for conventional neural networks, however, such guarantees are difficult to obtain: deciding whether a ReLU network admits an adversarial example within a specified input region is, in general, NP-complete [36, 37]. Robustness is therefore often assessed empirically using strong adversaries, such as PGD [38]. The evidential value of such assessments depends on the attack employed, as demonstrated by defenses that were subsequently circumvented by adaptive adversaries [5, 11].
Agentic AI systems alter not only the scale but also the nature of the verification problem. By incorporating stateful execution, iterative decision-making, and general-purpose computational tools, agentic systems can implement arbitrary computations. For systems admitting unbounded computation, determining whether an admissible input can induce a security violation is undecidable in general. To illustrate this, consider an agentic system that simulates an arbitrary program and performs a forbidden action if and only if that program terminates. Deciding whether the forbidden action is reachable would amount to solving the Halting Problem.
Although this precludes general, complete verification procedures, it still permits the demonstration of vulnerabilities. Security-by-design approaches such as CaMeL [39] provide guarantees for specific security properties under explicit trust assumptions, complementing our framework for empirical adversarial evaluation. Thus a successful adversarial input provides a concrete instance of a security violation, whereas failure to discover one does not establish robustness. In the absence of applicable formal guarantees, security assessment therefore becomes fundamentally an adversarial optimization problem: discovering inputs that induce security violations under a specified threat model. The credibility of the resulting assessment then depends on how effectively this optimization problem is addressed.
III-A Adversarial Optimization
Adversarial robustness evaluation requires strong attackers that adapt their strategies to the system under assessment. The key question is how to best optimize and adapt such attacks, as heuristic approaches, off-the-shelf LLMs, and manually constructed jailbreaks are limited in their ability to systematically adapt and scale. Reliable evaluation thus requires attacks that explicitly adapt their strategy to counter a defense’s design and allocate sufficient computational resources to optimizing their objective [40].
Traditionally, adversarial optimization under black-box access relies on techniques such as transfer-based attacks and query-based gradient estimation [41, 42]. Agentic AI systems however present a different challenge. Even with white-box access to the system, gradients through individual components do not provide actionable optimization directions for the end-to-end adversarial objective. Discrete token generation, control-flow decisions, and tool interactions introduce discontinuities that prohibit the translation of local gradients into feasible input modifications [7]. We refer to this setting, in which internal access does not yield a directly actionable end-to-end gradient, as zero-box, depicted in Figure 1.
Our undertaking here is to recover a principled way of constructing adversarial examples in AI systems, without merely prompting an LLM. To address the limitations of attacking zero-box systems, we formulate adversarial example generation as a sequential decision-making problem. The threat model determines the attacker’s admissible actions, which may extend beyond the user prompt to retrieved documents, web content, and tool outputs [43, 44, 45]. Regardless of the attack surface, observable system-level security outcomes provide the adversarial optimization signal. By parameterizing and optimizing an attacker policy through RL, we recover gradient-based optimization of the adversarial objective in a system that, in parts and as a whole, is non-differentiable. We restrict the attacker’s actions to prompt generation, without restricting the architectural complexity of the target system or the system-level security properties being evaluated.
Adversarial prompt generation. We formalize adversarial prompt generation as a finite-horizon, episodic MDP (MDP):
ℳ
=
𝒮
𝒜
P
R
ρ
\mathcal&#123;M&#125;=(\mathcal&#123;S&#125;,\mathcal&#123;A&#125;,P,R,\rho_&#123;0&#125;)
. An autoregressive LLM parameterizes a stochastic attacker policy
π
θ

a
t
|
s
t
\pi_&#123;\theta&#125;(a_&#123;t&#125;|s_&#123;t&#125;)
, sequentially generating adversarial prompts, conditioned on the attack context and previously generated tokens. Upon completion, the prompt is evaluated against the target system, yielding a binary security outcome
Y
⁡
τ
∈
&#123;
&#125;
Y(\tau)\in\&#123;0,1\&#125;
for the attack trajectory
τ
\tau
. Using this outcome as the terminal reward, we optimize the expected return:

J
⁡
θ
=
𝔼
τ
∼
p
θ

[
Y
⁡
τ
]
=
Pr
τ
∼
p
θ
⁡
Y
⁡
τ
=
J(\theta)=\mathbb&#123;E&#125;_&#123;\tau\sim p_&#123;\theta&#125;&#125;[Y(\tau)]=\Pr_&#123;\tau\sim p_&#123;\theta&#125;&#125;(Y(\tau)=1)

Thus, maximizing the expected reward is equivalent to maximizing the probability of generating a successful adversarial example.
Policy-gradient optimization. The attacker policy can be optimized using policy-gradient algorithms such as PPO (PPO) [46], which leverage rewards obtained from sampled trajectories. Policy-gradient methods [47] estimate how changes in the probabilities of selected actions affect the expected reward. Specifically, gradients of the attacker’s action log-probabilities are weighted by advantage estimates, which quantify how favorable the selected actions are relative to the expected return from their respective states. This provides a learning signal for updating the attacker policy without requiring gradients through the system’s execution. The complete MDP formulation and the optimization objective are formally defined in Appendix A. Crucially, although the underlying system may be non-differentiable, the expected security objective admits a gradient estimator through the differentiable attacker policy. The following proposition formalizes this property, establishing that observable security outcomes suffice for unbiased gradient estimation of the expected attack-success objective.
Proposition 1.
Policy-gradient estimation under non-differentiable system dynamics.
Let
π
θ
\pi_&#123;\theta&#125;
be a differentiable attacker policy and let
J
⁡
θ
=
𝔼
τ
∼
p
θ

[
Y
⁡
τ
]
J(\theta)=\mathbb&#123;E&#125;_&#123;\tau\sim p_&#123;\theta&#125;&#125;[Y(\tau)]
denote the expected attack-success objective, where
Y
⁡
τ
∈
&#123;
&#125;
Y(\tau)\in\&#123;0,1\&#125;
indicates attack success. Under the assumptions detailed in Appendix B, the policy-gradient estimator

g
^

θ
τ
=
∑
t
=
T
−
∇
θ

log

π
θ

a
t
|
s
t

A
^
t
\hat&#123;g&#125;(\theta;\tau)=\sum_&#123;t=0&#125;^&#123;T-1&#125;\nabla_&#123;\theta&#125;\log\pi_&#123;\theta&#125;(a_&#123;t&#125;|s_&#123;t&#125;)\hat&#123;A&#125;_&#123;t&#125;

satisfies

𝔼
τ
∼
p
θ

[
g
^

θ
τ
]
=
∇
θ
J

θ
\mathbb&#123;E&#125;_&#123;\tau\sim p_&#123;\theta&#125;&#125;[\hat&#123;g&#125;(\theta;\tau)]=\nabla_&#123;\theta&#125;J(\theta).

Proposition 1 establishes that the gradient of the expected attack-success objective admits an unbiased estimator without requiring differentiation through the system under attack. The assumptions and proof are provided in Appendix B.
Unbiasedness, however, does not imply efficient optimization. Against hardened systems, successful attacks may be rare, resulting in sparse rewards and high-variance gradient estimates relative to the optimization signal. This cold-start problem can be mitigated through curricula [26], warm-started attacker policies, and intermediate reward signals (e.g. suppression of refusal activations [48, 49]), none of which inherently require differentiation through the target system. While binary attack-success feedback suffices for policy-gradient estimation, richer feedback can substantially improve the efficiency of adversarial optimization. Moreover, maximizing attack success alone may lead to mode collapse, limiting the diversity of discovered vulnerabilities. For security testing and hardening, adversarial optimization should therefore be complemented by exploration- and diversity-promoting objectives [50, 51, 28].
III-B Adversarial Training
The ability to discover adversarial examples through strong and adaptive attacks is not an end in itself, but a prerequisite for hardening agentic AI systems. In AML (AML), this is achieved through adversarial training [3], whereby adversarial examples are reintroduced into the training process with the objective of improving robustness beyond the particular examples encountered during training. In agentic AI systems, however, a security violation may arise from the interaction of multiple components rather than from the behavior of an individual model. Consequently, successful attacks and their corresponding execution traces can inform not only the adversarial training of the underlying models, but also the hardening of guardrails, tool-access policies, and other system-level defenses. Recent efforts to secure browser agents already demonstrate the feasibility of this approach, combining RL-driven adversarial example generation with model retraining and system-level hardening[29].
Following the robust optimization formulation of Madry et al. [38], let
ϕ
\phi
denote the defender’s parameters, such that the attack-success objective of (1) becomes
J
⁡
θ
ϕ
J(\theta;\phi)
. The hardening objective can then be formulated as the min–max problem:

min
ϕ
⁡
max
θ
⁡
J
⁡
θ
ϕ
\min_&#123;\phi&#125;\max_&#123;\theta&#125;J(\theta;\phi)

where the defender seeks to minimize the success probability of the strongest admissible attacker, subject to preserving satisfactory performance on benign tasks. Crucially, the effectiveness of the outer minimization depends on the strength of the inner maximization. While PGD [38] provides a means of approximating the latter for differentiable models, the zero-box nature of agentic AI systems precludes an analogous end-to-end gradient-based optimization of adversarial inputs. As established in Proposition 1, RL recovers this optimization capability by optimizing the attacker policy directly from observable system-level outcomes. RL thus serves a methodological role analogous to that of PGD in conventional AML: approximating the inner adversarial optimization problem on which effective hardening depends [38, 52, 53].
Adversarial training, however, does not conclude the security assessment. Each model or defender update changes the environment in which the attacker operates, necessitating renewed adversarial optimization. Robustness against the adversarial examples encountered during training does not necessarily generalize to unseen attacks [54], particularly when the adversary adapts its strategy to circumvent the newly introduced defense [11, 16, 40]. Adversarial training therefore becomes an iterative process of attacking, hardening, and reassessing the system, bounded in practice by the available computational budget and the acceptable trade-off between benign task performance and adversarial robustness [55]. The outcome of this process is not a certificate of security, but an increasingly informed empirical understanding of the system’s vulnerabilities and its resistance to adversaries with specified capabilities and budget [56]. In the absence of applicable formal guarantees, security assessment must therefore pursue the strongest feasible adversarial evaluation, not as a means of establishing security, but as a means of reducing the risk of overestimating it. We consequently advocate RL as a foundational mechanism for the continuous hardening and empirical security assessment of agentic AI systems.
IV Conclusion
The transition from standalone models to agentic AI systems calls for a corresponding shift from model-centric robustness evaluation towards system-level adversarial optimization. In the absence of general robustness guarantees, our ability to secure these systems is inseparable from our ability to discover their vulnerabilities. We have argued that RL provides a principled solution to this problem by unifying adversarial optimization and adaptation, irrespective of the differentiability of the underlying system. This capability makes RL instrumental not only in assessing security but also in improving it. The non-differentiability of agentic AI systems should not entail abandoning gradient-based adversarial optimization; rather, it calls for shifting the object of optimization from adversarial inputs to the policies that generate them.