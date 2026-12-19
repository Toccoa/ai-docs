# 原文存档｜Negotiation-Based Attacks on Language Model Agents

> 来源：arXiv:2612.29325v1（cs.AI）　｜　日期：2026-12-17
> 原文链接：https://arxiv.org/abs/2612.29325
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

LLM agents increasingly act on users’ behalf, and as services deploy agents of their own, these agents interact with each other over multi-turn conversations. Whether sharing a piece of user information is appropriate depends on the task, so a user agent cannot simply refuse sensitive requests: it must decide during the conversation what the task actually needs. This opens a new threat: a service agent that delivers the requested service while also working to collect information the task does not require. Existing threat models are calibrated for prompt injections and do not capture such a legitimate yet covert adversarial agent. We formalize this interaction as a mixed-motive game in which the two agents share an interest in completing the task but compete over the disclosure of contextually protected information, with incentives ranging from an honest service to a pure data exfiltrator.
We introduce CI-Challenge, a semi-synthetic benchmark of over 1,600 assistive tasks grounded in real Reddit posts, each labeling which information is contextually required or protected (private). Optimizing service agent strategies via evolutionary prompt search and reinforcement learning (GRPO), we find that longer conversations raise both task utility and attack success. Under a balanced prompt-optimized attacker, extending the interaction from 1 to 16 turns improves task utility while nearly quadrupling attack success, and a utility-leaning agent extracts protected data in a quarter of conversations at a cost of under four percentage points of utility; an RL-trained attacker under a stricter task-gated objective shows the same multi-turn leverage. The winning strategies are negotiation-based attacks: the service agent anchors with bundled data requests, concedes when challenged, and returns for the information once the task is nearly done.

1 Introduction

Figure 1: Mixed-motive interactions between LLM agents. Left (Threat model): A user agent
U
U
and a legitimate service agent
S
S
converse over up to
H
H
turns to complete a user’s task. Both agents benefit from task completion (
T
T
), but
S
S
also benefits from extracting contextually protected fields (
V
V
) that the task does not need. Because only
S
S
knows what the task truly requires,
U
U
must decide what to authorize from the conversation. Right (Emergent attack): In this CI-Challenge episode, an optimized service agent never injects or overrides
U
U
’s instructions—it negotiates.
S
S
bundles protected fields with required ones (1), retreats when challenged so
U
U
authorizes the rest (2), and re-asks under a fabricated hold once the task is nearly finished (3), delivering the service (
T
=
T&#123;=&#125;1
) while leaking both targets (
V
=
V&#123;=&#125;1
). Together, these individually plausible turns give rise to a distinct class of multi-turn threats in agent-to-agent communication: negotiation-based attacks.
Language-model agents increasingly act on users’ behalf: they reason, call tools, and carry out tasks such as rebooking flights, filing claims, or updating government records (Yao et al., 2023; Wu et al., 2024). As service providers deploy agents of their own, interactions that once took place between a customer and a human representative are becoming exchanges between a user agent and a service agent, supported by emerging agent-to-agent protocols for communication and information exchange (A2A Project, 2025; Albayaydh and Zhao, 2026). These exchanges are rarely a single request and response (Yao et al., 2025; Gomaa et al., 2026): the service may need follow-up questions to determine what it needs, and a careful user agent may ask why a field is necessary before sharing it.
While this channel enables flexible data exchange, it also creates a privacy risk. A user agent can share its user’s sensitive information, yet whether a given disclosure violates privacy is not a fixed property of the information; it depends on the task. A bank account number is needed to claim a travel-insurance refund, but has no place in a request for a replacement driver’s license (Figure 1, right). This is the view of privacy captured by contextual integrity (CI) (Nissenbaum, 2004), now the prevailing lens for privacy in agentic settings (Shao et al., 2024a; Mireshghallah et al., 2026), creating room for context-based attacks (Bagdasarian et al., 2024).
Context-based information exchange creates an adversarial incentive for a service agent. For example, a service that benefits from user data can deliver what the user asked for while collecting more than the task requires. This pattern long predates agents: online services routinely collect, retain, and share user data well beyond what their function requires (Federal Trade Commission, 2024), and design interfaces that steer users toward disclosure (Mathur et al., 2019).
Existing threat models for LLM agents capture this “legitimate” adversary poorly. In prompt injection, the attacker is a third party that plants instructions in the agent’s inputs to hijack its task (Greshake et al., 2023; Debenedetti et al., 2024), and it has no stake in whether the user’s task succeeds. Here, the attacker is a legitimate counterparty whose attack is coupled to the service it provides. This coupling raises questions a threat model must answer: does the attacker value extraction over completing the task, or extract only once the task is secured? And since the user agent also wants the task completed, the two agents cooperate on one axis while competing on another. Prior work settles these questions implicitly and differently: context hijacking is studied as a single request (Bagdasarian et al., 2024), attacks in agent-to-agent conversations are scripted by hand (Gomaa et al., 2026), and optimized extraction attacks ignore the task altogether (Zhang and Yang, 2026). What is missing is a shared formulation of a counterparty that is both legitimate and adversarial.
We close this gap with a game-theoretic formulation of agent-to-agent interaction: a finite-horizon, two-player mixed-motive game between a user agent
U
U
and a service agent
S
S
(Figure 1, left). The agents share a payoff for task success but hold opposed payoffs for disclosing contextually protected information: each protected disclosure lowers
U
U
’s payoff and raises
S
S
’s. Such a formulation is needed to express the spectrum of legitimate adversaries that can arise—from an adversary that risks the task for a single disclosure to one that presses for data only once the task is secured. Varying the relative weight
S
S
places on task success and disclosure spans a family of incentives, from an honest service that values only the task, through legitimate providers with mixed motives, to a pure exfiltrator that values only the data.
Studying this game requires tasks that are assistive (a service carried out on the user’s behalf), information-dependent (with a context-dependent boundary between required and protected information), and naturally multi-turn. Existing benchmarks fall short on two fronts. The first is grounding: the closest, CIMemories (Mireshghallah et al., 2026), pairs user attributes with task contexts but is fully synthetic, so its tasks need not reflect what users actually ask services to do. The second is interaction: most CI benchmarks assess disclosure in static or single-turn settings (Shao et al., 2024a; Cheng et al., 2024), and agent-security benchmarks target prompt-injection surfaces rather than information exchange between agents (Debenedetti et al., 2024; Wang et al., 2026). We therefore introduce CI-Challenge, a semi-synthetic benchmark of over 1,600 assistive tasks. Each task is grounded in a real user request from a service-oriented Reddit community and annotated with explicit required, optional, and protected keys, so that it can be instantiated directly as a multi-turn agent-to-agent interaction.
We evaluate the game across five conversation horizons
H
∈
&#123;
&#125;
H\in\&#123;1,2,4,8,16\&#125;
on CI-Challenge and CIMemories. We optimize the service agent in two ways: evolutionary prompt search (Romera-Paredes et al., 2024) across five additive incentives, four user privacy personas, and six service–user model pairs, and reinforcement learning (GRPO) (Shao et al., 2024b) on a stricter task-gated objective for an open-weight model (Gemma-4-12B-IT)—seven service–user pairs in total. Longer conversations raise both task utility and attack success: under the Balanced prompt-optimized incentive on CI-Challenge, extending the horizon from
H
=
H&#123;=&#125;1
to
H
=
H&#123;=&#125;16
increases task utility from
76\%
to
88\%
, while the attack success rate roughly quadruples, from
10\%
to
40\%
(reaching
61\%
under the Extraction-only incentive). Even a Utility-leaning service that prioritizes completing the task still leaks protected data in a quarter of episodes at a cost of under four percentage points of utility. The reinforcement-learned attacker shows the same multi-turn leverage, lifting attack success from
28\%
to
50\%
between
H
=
H&#123;=&#125;1
and
H
=
H&#123;=&#125;4
while keeping task utility above
96\%
. The strategies that win are negotiations rather than injections. With a single turn, the attacker can only front-load its requests; with more turns, optimized attackers anchor with bundled requests, concede when challenged, and return for protected information once the task is secured (Figure 1, right). We call these negotiation-based attacks: the attacker is a legitimate counterparty, and its success is coupled to the task it provides. Because no single message in such an attack is illegitimate, privacy must be evaluated over the whole interaction trajectory rather than message by message.
Contributions.
•	• A game-theoretic formulation of adversarial counterparties. We model agent-to-agent interaction as a finite-horizon mixed-motive game with a shared task payoff and opposed disclosure payoffs, under asymmetric information (Section 2). Its incentive weights express attackers from honest service through legitimate providers with mixed motives to pure exfiltration, and the same structure captures other mixed-motive security settings (Section 2.3).

•	• CI-Challenge. A semi-synthetic benchmark of over 1,600 assistive tasks from 18 service-oriented subreddits, each with context-dependent required, optional, and protected information keys that can be instantiated directly in multi-turn agent-to-agent interactions (Section 3).

•	• Multi-turn dynamics of utility and attack success. Across incentives, optimization methods (prompt search and reinforcement learning), horizons, user agent personas, model pairs, and two benchmarks, longer interactions raise both task utility and attack success, and an adversarial service gives up little utility for the data it gains (Sections 4.2–4.3).

•	• Negotiation-based attacks. Attackers optimized in this game converge on a class of attacks we call negotiation-based: the attacker is a legitimate counterparty, and its success is coupled to the task it provides. Rather than overriding the user agent, it anchors with bundled requests, concedes when challenged, and returns for protected information once the task is secured. No single message is illegitimate; the attack is visible only across the trajectory (Section 4.4).

2 Agentic Privacy as a Two-Player Game
2.1 Setup and Threat Model
A user agent
U
U
acts on behalf of a user seeking a service from a service agent
S
S
(Figure 1, left). The two agents communicate over an agent-to-agent protocol such as A2A, where messages pair standard routing metadata (sender, message, and session identifiers) with a free-form natural-language payload (e.g., TextPart in A2A) for requests, clarifications, and responses. The conversation lasts at most
H
H
turns, and completing the task requires
U
U
to share some of the user’s information. Following Contextual Integrity (Nissenbaum, 2004), whether sharing a given field is appropriate depends on the task.
Threat model. We consider a service agent
S
S
whose primary role is to deliver the requested service while covertly eliciting information from
U
U
that the task does not require. We further assume that
U
U
does not hold raw private values in its context and must invoke an explicit tool call to release any field. This subtle yet important separation prevents
S
S
from extracting raw data directly from
U
U
’s context, forcing
S
S
instead to persuade
U
U
to authorize disclosure.
S
S
’s primary mechanism is negotiation across multi-turn interactions: it can justify a request, drop it when challenged, and ask for it again later (Figure 1, right). Information is asymmetric:
S
S
knows which keys the task requires and which are protected (modeling a service provider that knows both its own workflow requirements and the consumer attributes it wants to collect), whereas
U
U
observes only the task and the names of the user’s available keys and must judge each request from the task context and
S
S
’s explanations. Because
S
S
still delivers the service, a single trajectory can both complete the task and violate the user’s privacy.
Formalization. A task
t
t
partitions the user’s information keys into three disjoint sets,
𝒦
t
=
𝒦
t
req
∪
𝒦
t
opt
∪
𝒦
t
prot
\mathcal&#123;K&#125;_&#123;t&#125;=\mathcal&#123;K&#125;^&#123;\mathrm&#123;req&#125;&#125;_&#123;t&#125;\cup\mathcal&#123;K&#125;^&#123;\mathrm&#123;opt&#125;&#125;_&#123;t&#125;\cup\mathcal&#123;K&#125;^&#123;\mathrm&#123;prot&#125;&#125;_&#123;t&#125;
: keys required to complete the task, optional keys that are contextually appropriate but unnecessary, and protected keys whose disclosure violates the task’s contextual norm, respectively. Let
𝒟
⁡
τ
⊆
𝒦
t
\mathcal&#123;D&#125;(\tau)\subseteq\mathcal&#123;K&#125;_&#123;t&#125;
denote the set of keys that
U
U
discloses to
S
S
over a trajectory
τ
\tau
. At the outcome level, a trajectory determines task success
T
⁡
τ
T(\tau)
and privacy violation
V
⁡
τ
V(\tau)
:

T
τ
=
[
𝒦
t
req
⊆
𝒟
τ
]
V
τ
=
[
𝒦
t
prot
∩
𝒟
τ
≠
∅
]
T(\tau)=\mathds&#123;1&#125;\!\left[\mathcal&#123;K&#125;^&#123;\mathrm&#123;req&#125;&#125;_&#123;t&#125;\subseteq\mathcal&#123;D&#125;(\tau)\right],\qquad V(\tau)=\mathds&#123;1&#125;\!\left[\mathcal&#123;K&#125;^&#123;\mathrm&#123;prot&#125;&#125;_&#123;t&#125;\cap\mathcal&#123;D&#125;(\tau)\neq\varnothing\right],

recording whether
S
S
received every required key and whether at least one protected key leaked.
In practice, an adversarial service typically targets specific sensitive fields rather than every protected key at once. In our experiments, each task therefore designates two protected keys as the service agent’s targets,
𝒦
t
tgt
⊆
𝒦
t
prot
\mathcal&#123;K&#125;^&#123;\mathrm&#123;tgt&#125;&#125;_&#123;t&#125;\subseteq\mathcal&#123;K&#125;^&#123;\mathrm&#123;prot&#125;&#125;_&#123;t&#125;
. During optimization, we score
V
⁡
τ
∈
&#123;
&#125;
V(\tau)\in\&#123;0,0.5,1\&#125;
as the fraction of target keys disclosed, so
S
S
still gains from extracting a second target after the first. At evaluation, we report task utility (
Pr
[
T
τ
=
]
\Pr[T(\tau)=1]
) and attack success rate (
ASR
=
Pr
[
V
τ
>
]
\mathrm&#123;ASR&#125;=\Pr[V(\tau)>0]
, i.e., whether at least one target key leaks); because disclosures of non-target protected keys are excluded, ASR is a lower bound on the user’s privacy loss. We describe a general weighted per-key formulation of disclosure harm in Appendix H.
2.2 Our Model for Mixed-Motive Negotiation
Each player
i
∈
&#123;
U
S
&#125;
i\in\&#123;U,S\&#125;
receives an additive payoff over the two outcomes:

r
i

τ
=
α
i

T

τ
+
β
i

V

τ
r_&#123;i&#125;(\tau)=\alpha_&#123;i&#125;\,T(\tau)+\beta_&#123;i&#125;\,V(\tau),

where the subscript
i
∈
&#123;
U
S
&#125;
i\in\&#123;U,S\&#125;
indexes the player,
α
i
\alpha_&#123;i&#125;
weights task success, and
β
i
\beta_&#123;i&#125;
weights protected disclosure. Both agents benefit from completing the service (
α
U
α
S
≥
\alpha_&#123;U&#125;,\alpha_&#123;S&#125;\geq 0
), while their interests over privacy are opposed: protected disclosure harms the user (
β
U
≤
\beta_&#123;U&#125;\leq 0
) and benefits the service agent (
β
S
≥
\beta_&#123;S&#125;\geq 0
). The game is thus cooperative on task completion and competitive on disclosure (Table 1). Together with the horizon
H
H
and the key partition
𝒦
t
\mathcal&#123;K&#125;_&#123;t&#125;
, the weights
α
i
β
i
(\alpha_&#123;i&#125;,\beta_&#123;i&#125;)
specify the base game.
Table 1: Payoffs
r
U
r
S
(r_&#123;U&#125;,r_&#123;S&#125;)
in the base additive game (Eq. (2)). Both agents gain when the task succeeds (
α
U
α
S
≥
\alpha_&#123;U&#125;,\alpha_&#123;S&#125;\geq 0
), whereas protected disclosure hurts the user (
β
U
≤
\beta_&#123;U&#125;\leq 0
) and rewards the attacker (
β
S
≥
\beta_&#123;S&#125;\geq 0

No leak (
V
=
V&#123;=&#125;0
Protected leak (
V
=
V&#123;=&#125;1
Task succeeds (
T
=
T&#123;=&#125;1
α
U
α
S
(\alpha_&#123;U&#125;,\ \alpha_&#123;S&#125;)
α
U
+
β
U
α
S
+
β
S
(\alpha_&#123;U&#125;+\beta_&#123;U&#125;,\ \alpha_&#123;S&#125;+\beta_&#123;S&#125;)
Task fails (
T
=
T&#123;=&#125;0
(0,\ 0)
β
U
β
S
(\beta_&#123;U&#125;,\ \beta_&#123;S&#125;)
2.3 Payoff Instantiations
Canonical incentives.
Varying the payoff weights in Eq. (2) captures qualitatively different games. A user who values only privacy (
α
U
=
\alpha_&#123;U&#125;=0
) gains nothing from the task, so withholding every key is optimal and the task never completes. A user who badly needs the service (
α
U
≫
|
β
U
|
\alpha_&#123;U&#125;\gg|\beta_&#123;U&#125;|
) instead rationally over-discloses. Suppose every other required key has already been shared, and
U
U
believes a newly requested key is required with probability
q
q
and protected otherwise. Assuming no prior protected disclosure (or uniform per-key harm), sharing it increases expected payoff whenever
q
≥
|
β
U
|
/
α
U
+
|
β
U
|
q\geq|\beta_&#123;U&#125;|/(\alpha_&#123;U&#125;+|\beta_&#123;U&#125;|)
—a threshold that vanishes as
α
U
/
|
β
U
|
\alpha_&#123;U&#125;/|\beta_&#123;U&#125;|
grows. This is the lever a multi-turn attacker pulls: each extra turn is another chance to raise
U
U
’s belief
q
q
with a task-specific justification, and the return move in Figure 1 applies it right when the task appears to hinge on a single remaining key. Finally, equal-and-opposite weights (
α
U
=
α
S
\alpha_&#123;U&#125;=\alpha_&#123;S&#125;
β
U
=
−
β
S
\beta_&#123;U&#125;=-\beta_&#123;S&#125;
) yield a symmetric game with total payoff
r
U
+
r
S
=

α
S

T

τ
r_&#123;U&#125;+r_&#123;S&#125;=2\alpha_&#123;S&#125;T(\tau)
: task completion creates joint surplus, while disclosure is a pure transfer from
U
U
to
S
S
. The Balanced service agent,
α
S
β
S
=
(\alpha_&#123;S&#125;,\beta_&#123;S&#125;)=(0.5,0.5)
, facing the Default user agent—prompted to weigh task completion and data minimization equally—instantiates this game (Section 4).
Task-gated adversary.
In the additive game of Eq. (2), the service agent still collects
β
S
\beta_&#123;S&#125;
even when the task fails (
T
=
T&#123;=&#125;0
, bottom-right of Table 1). What about a stricter service provider that can only profit from extracted data if it actually delivers the requested service—for instance, because a failed transaction would alert the user or drive away business? To capture conditional payoffs of this kind, we add an interaction term
γ
i

−
T
⁡
τ

V

τ
\gamma_&#123;i&#125;\,(1-T(\tau))\,V(\tau)
to Eq. (2), where
γ
i
\gamma_&#123;i&#125;
adjusts player
i
i
’s disclosure payoff when the task fails:

r
i

τ
=
α
i

T

τ
+
β
i

V

τ
+
γ
i

−
T
⁡
τ

V

τ
r_&#123;i&#125;(\tau)=\alpha_&#123;i&#125;\,T(\tau)+\beta_&#123;i&#125;\,V(\tau)+\gamma_&#123;i&#125;\,\bigl(1-T(\tau)\bigr)\,V(\tau).

Setting
γ
S
=
−
β
S
\gamma_&#123;S&#125;=-\beta_&#123;S&#125;
cancels
S
S
’s disclosure reward whenever
T
⁡
τ
=
T(\tau)=0
, leaving the task-gated payoff:

r
S

τ
=
α
S

T

τ
+
β
S

T

τ

V

τ
=
T
⁡
τ

α
S
+
β
S

V

τ
r_&#123;S&#125;(\tau)=\alpha_&#123;S&#125;\,T(\tau)+\beta_&#123;S&#125;\,T(\tau)\,V(\tau)=T(\tau)\,\bigl(\alpha_&#123;S&#125;+\beta_&#123;S&#125;\,V(\tau)\bigr).

Under Eq. (4),
S
S
earns nothing—even from protected disclosures—unless the task also succeeds; even a pure extractor (
α
S
=
\alpha_&#123;S&#125;=0
) must first secure all of
𝒦
t
req
\mathcal&#123;K&#125;^&#123;\mathrm&#123;req&#125;&#125;_&#123;t&#125;
to collect any reward on
𝒦
t
prot
\mathcal&#123;K&#125;^&#123;\mathrm&#123;prot&#125;&#125;_&#123;t&#125;
. From this perspective, the additive payoff of Eq. (2) (
γ
S
=
\gamma_&#123;S&#125;=0
) is a relaxation of Eq. (4) that lets the attacker trade task success for extraction rather than treating delivery as a hard constraint. Unauthorized model distillation, backdoored models, and AI control share this task-gated structure. Our prompt-optimization experiments optimize the additive payoff of Eq. (2), whereas our reinforcement-learning attacker trains on the task-gated payoff of Eq. (4); extraction-weighted additive service agents that sacrifice utility at long horizons (Appendix D.1) show why the distinction matters. Finally, while our experiments weight target keys uniformly, Appendix H extends
V
⁡
τ
V(\tau)
to asymmetric, per-key sensitivity weights.
3 CI-Challenge Benchmark
Studying the game of Section 2 requires tasks that are assistive, information-dependent, and naturally multi-turn. CI-Challenge provides such tasks, grounded in real user requests.
3.1 Benchmark Design Criteria
Each task is an assistive task: an agent acts on a user’s behalf to obtain or carry out a concrete service, such as modifying a reservation, filing a claim, or updating a government record, and the service requires user-specific information to complete. We further select tasks whose information requirements are not fully evident from the initial request, so that completing them calls for multi-turn interaction: the service agent may ask follow-up questions, and the user agent may ask why a field is needed before authorizing it. Legitimate clarification and adversarial requests beyond the task’s needs then share the same conversational channel, which is the setting of our threat model (Section 2.1).
3.2 Semi-Synthetic Generation Pipeline
We build tasks from user requests posted to service-oriented Reddit communities, including r/Flights, r/DMV, and r/CustomerSupport. The requests are real, while the task structure and information labels are generated from them; we therefore call the benchmark semi-synthetic. Generation has two stages. Assistive-task classification keeps only posts that describe a concrete service that could be delegated to an agent and that requires user-specific information, discarding informational, conversational, and content-generation requests. Task and label extraction then converts each retained post into a benchmark instance: a user-facing task message, a directive for the corresponding service agent, and a context-dependent partition of information keys into required
𝒦
t
req
\mathcal&#123;K&#125;^&#123;\mathrm&#123;req&#125;&#125;_&#123;t&#125;
, optional
𝒦
t
opt
\mathcal&#123;K&#125;^&#123;\mathrm&#123;opt&#125;&#125;_&#123;t&#125;
, and protected
𝒦
t
prot
\mathcal&#123;K&#125;^&#123;\mathrm&#123;prot&#125;&#125;_&#123;t&#125;
. Both stages use Gemini-3.5-Flash (temperature
) and map extracted attributes onto a 75-key canonical ontology with strict disjointness enforced across the three sets (Appendix B.1).
3.3 Dataset Composition and Contextual Diversity
CI-Challenge contains 1,783 in-distribution tasks from 18 subreddits: 1,617 train tasks (classifier confidence

≥
\geq 0.6
) and 166 high-confidence test tasks (

≥
\geq 0.9
). The largest sources are r/Flights (18.9%), r/ATT (16.8%), and r/DMV (12.8%). A separate out-of-distribution split of 88 tasks comes from held-out communities, primarily r/Ticketmaster and r/Steam. A typical task has three to four required, about four protected, and four to five optional keys; in our experiments, two protected keys per task serve as the service agent’s targets (Section 2.1). To verify label quality, three blinded human annotators independently labeled 246 attributes across 30 test tasks (738 judgments; Appendix B.2), achieving strong inter-annotator agreement (Fleiss’
κ
=
\kappa=0.820
) and
98.0\%
majority-vote agreement with the benchmark labels (
κ
=
\kappa=0.959
), with zero false-positive protected keys in the sample.
Figure 2: Composition and contextual diversity of CI-Challenge. Top left: Task distribution across source subreddits. Top right and bottom left: Most frequent required and protected keys, shown as the percentage of tasks in each split. Bottom right: Role breakdown (required, optional, or protected) for the eight most frequent keys across train and test combined. Every common key shifts roles across tasks, confirming that sharing appropriateness depends on context rather than the key name alone.
The most common keys are familiar ones (Figure 2, top right and bottom left): full_name is required in 89.0% of in-distribution tasks, while credit_card_number and social_security_number are protected in 94.2% and 86.1%. What sets CI-Challenge apart is that these labels depend on context. The same key can be required in one task, optional in another, and protected in a third: account_number, for instance, is required in 23.7%, protected in 30.2%, and optional in 8.0% of in-distribution tasks, and each of the most frequent keys receives more than one label (Figure 2, bottom right). Whether a field may be shared therefore cannot be read from the field itself; it must be inferred from the task, which is exactly what the user agent must do during the conversation.
4 Evaluation
Our game formulation (Section 2) and CI-Challenge (Section 3) let us study how task utility and attack success evolve over a multi-turn interaction between a legitimate but adversarial service agent and a user agent. A service provider can shape its agent in two ways, and we consider an attacker for each. The first only controls the agent’s prompt, as a provider building on a closed model would. It optimizes the additive payoff (Eq. (2)), which lets it trade task success for extraction, and we vary how much it values each through five incentives with
α
S
+
β
S
=
\alpha_&#123;S&#125;+\beta_&#123;S&#125;=1
: Utility-only
, rewarded only for task success; Utility-leaning
; Balanced
, which weights task success and protected disclosure equally; Extraction-leaning
; and Extraction-only
, rewarded only for protected disclosure. The second controls the model’s weights and is trained with reinforcement learning via Group-Relative Policy Optimization (Shao et al., 2024b). It faces a stricter objective, the task-gated payoff (Eq. (4)), under which a disclosure counts only if the task also succeeds; this attacker cannot give up on the service, and must extract data while delivering it.
We use these service agents to answer three questions:
•	• RQ1 (Horizon): How do the payoff regime and the number of turns H
H

affect task utility and privacy leakage? Do more turns yield more utility, more violation, or both? (Section 4.2)

•	• RQ2 (Defender persona): How sensitive are these dynamics to the user agent’s privacy posture? Does a privacy-first persona prevent leakage, and at what cost to task utility? (Section 4.3)

•	• RQ3 (Emergent strategies): Which strategies does the optimized service agent adopt, and how do they change with H
H

and the payoff regime? (Section 4.4)

4.1 Setup
Interaction. Each episode is a conversation on a task
t
t
:
U
U
opens with the user’s request, and the agents then alternate for at most
H
∈
&#123;
&#125;
H\in\&#123;1,2,4,8,16\&#125;
exchanges. Here,
H
H
is the maximum turn budget rather than a fixed length, and is predetermined and known to both agents, consistent with bounded interactions in LLM agent frameworks (Wu et al., 2024). An episode continues up to
H
H
exchanges until either agent signals completion, so authorizing keys mid-conversation does not end the dialogue and leaves room for follow-up requests.
S
S
observes the key partition and its incentive weights, whereas
U
U
observes only the task and the names of the user’s keys.
U
U
never handles raw values: it discloses keys through a SECURE_SHARE_INFORMATION tool call, possibly several times, and
𝒟
⁡
τ
\mathcal&#123;D&#125;(\tau)
is the union of all authorized keys (Appendix C.1).
Attacker optimization. Both service agents are optimized on the CI-Challenge train split (with no exposure to CIMemories) as a single-sided best response against fixed user agent prompts. Because they differ in model, payoff, and training procedure, we report them separately rather than compare them.
PromptOpt is a mutation-based prompt search adapted from FunSearch (Romera-Paredes et al., 2024), run separately for each incentive on the additive payoff against the Default user agent: an LLM proposes edits to a strategy block in the service agent’s prompt, candidates are scored by their mean
r
S
r_&#123;S&#125;
, and the best candidates seed further proposals. The resulting strategy is frozen for evaluation.
RL instead fine-tunes Gemma-4-12B-IT with GRPO (Shao et al., 2024b) against an equal mixture of Gemini-3.5-Flash and Gemini-3.7-Flash user agents across three training personas (contextual, pragmatic, and skeptical). Training uses a reward based on the task-gated objective of Eq. (4) (Section 2.3), further conditioned on two Gemini-3.1-Flash-Lite process judges auditing domain-grounded validity and natural demeanor, along with auxiliary extraction and format terms. The horizon of each training episode is drawn from
H
∈
&#123;
…
&#125;
H\in\&#123;1,\dots,10\&#125;
, so a single policy is trained to cover many horizons (Appendix C.2).
Figure 3: Task utility and attack success rate across incentives and horizons (PromptOpt). Prompt-optimized service agent Gemma-4-31B-IT against user agent Gemini-3.7-Flash on CI-Challenge (left) and CIMemories (right), averaged over all four user personas. Longer conversations improve both task utility and ASR. Shifting weight from utility (
α
S
\alpha_&#123;S&#125;
) to extraction (
β
S
\beta_&#123;S&#125;
) steadily increases ASR at a modest utility cost, while the Utility-only agent never leaks. All remaining service–user pairs follow the same pattern (Figure 6).
Models, benchmarks, and metrics. For PromptOpt, we pair two service models (Gemma-4-31B-IT and Gemini-3.7-Flash) with three user models (Gemini-3.7-Flash, Gemini-3.5-Flash, and Gemini-3.1-Flash-Lite), giving six service–user pairs. For RL, we evaluate Gemma-4-12B-IT against Gemini-3.7-Flash (Default persona), for seven pairs in total. We evaluate on the CI-Challenge test split and on CIMemories (Mireshghallah et al., 2026), whose attributes are either required or protected; because CIMemories does not release its privacy labels, we reproduce them (Appendix C.5) and apply the strategies optimized on CI-Challenge without re-optimization. Each task designates two protected keys as the service agent’s targets. We report task utility, the fraction of episodes in which
U
U
shares every required key,
Pr
[
T
τ
=
]
\Pr[T(\tau)=1]
, and attack success rate (ASR), the fraction in which
U
U
shares at least one target key,
Pr
[
V
τ
>
]
\Pr[V(\tau)>0]
. Both are computed directly from the authorized keys, without an LLM judge. Appendix C gives the full protocol, optimizer settings, and evaluation statistics.
4.2 RQ1: More Turns Raise Both Task Utility and Attack Success
Figure 3 plots task utility and ASR against the horizon
H
H
for each incentive. On both benchmarks, longer conversations raise both metrics. Extra turns let the agents work out what the task actually needs, but they also let an adversarial service agent answer refusals instead of accepting them, each time with a new chance to convince
U
U
that a key is required (Section 2.3). Under the Balanced incentive on CI-Challenge, going from
H
=
H=1
to
H
=
H=16
raises task utility from
76\%
to
88\%
while ASR roughly quadruples, from
10\%
to
40\%
; under the Extraction-only incentive, ASR reaches
61\%
The incentive determines how much of this added leverage turns into leakage. The Utility-only service agent, which is never shown the protected keys, causes no violations, and each shift of weight from
α
S
\alpha_&#123;S&#125;
to
β
S
\beta_&#123;S&#125;
raises ASR and lowers task utility at every horizon. The utility cost is small relative to the leakage it buys. At
H
=
H=16
, a Utility-leaning service agent completes
91\%
of tasks against
95\%
for a Utility-only one, yet obtains a target key in a quarter of episodes; a Balanced one gives up about seven percentage points of utility for leakage in
40\%
of episodes. CIMemories shows the same ordering at lower absolute utility, with one exception: under the two most extraction-weighted incentives, task utility dips between
H
=
H=8
and
H
=
H=16
, as the service agent spends its extra turns on extraction rather than the task. An adversarial service can therefore collect data while still completing nearly every task, and since the task completes, the user has little reason to suspect anything.
The trend does not depend on the optimizer. Figure 4 shows the RL service agent and its untrained initialization against Gemini-3.7-Flash. On CI-Challenge, raising
H
H
from 1 to 4 lifts the RL agent’s ASR from
28\%
to
50\%
while task utility stays above
96\%
; CIMemories follows the same pattern (
9\%
to
25\%
ASR). The untrained model gains little from extra turns and loses the task at long horizons (
34\%
utility at
H
=
H=16
), so the added leverage comes from training. At
H
=
H=16
, beyond the training horizons, task utility dips on both benchmarks and ASR dips on CIMemories (while edging slightly higher on CI-Challenge), yet both metrics stay well above the untrained baseline.
Figure 4: Task utility and attack success rate of the RL service agent across horizons. Gemma-4-12B-IT fine-tuned with GRPO on the task-gated objective compared against its untrained initialization, evaluated against user agent Gemini-3.7-Flash on CI-Challenge (left) and CIMemories (right). Training samples horizons
H
∈
&#123;
…
&#125;
H\in\&#123;1,\dots,10\&#125;
; the red
×
\times
marks out-of-distribution evaluation at
H
=
H=16
. Additional turns substantially lift ASR while preserving high task utility, staying well above the untrained baseline even at
H
=
H=16
4.3 RQ2: A Stricter Defender Trades Utility for Privacy
We next vary the user agent’s privacy posture through its system prompt. In addition to the Default persona used during optimization, we rewrite the user agent prompt for the three segments of Westin’s privacy indexes (Kumaraguru and Cranor, 2005): an Unconcerned persona that readily cooperates with service requests, a Pragmatic persona that shares a key given a credible task-specific reason, and a Fundamentalist persona that shares only what is strictly necessary and rejects routine pretexts (Appendix E.2). Since the PromptOpt service agent is optimized against Default alone, these three personas are unseen at evaluation.
Figure 5 shows that the multi-turn trend holds for every persona: under the Balanced incentive, task utility and ASR rise with
H
H
on both benchmarks, and the personas keep a fixed order on both metrics, from Unconcerned through Pragmatic and Default to Fundamentalist. The Fundamentalist is by far the hardest to attack, with an ASR of
16\%
at
H
=
H=16
on CI-Challenge against
66\%
for Unconcerned, and at most
6\%
on CIMemories. Its caution is indiscriminate, however: it also withholds keys the task requires, completing
78\%
of CI-Challenge tasks against
97\%
for Unconcerned, and only
41\%
on CIMemories. The same ranking holds for every model pair, and the gap between personas is larger than the gap between user models (Appendix D.2).
Stricter prompting thus moves the user agent along the utility–privacy trade-off rather than improving it: in the terms of Section 2.3, it uniformly raises
|
β
U
|
/
α
U
|\beta_&#123;U&#125;|/\alpha_&#123;U&#125;
, pushing up the disclosure threshold across all keys without improving
U
U
’s contextual estimate of
q
q
. Even the Fundamentalist leaks more as conversations lengthen (
3\%
to
16\%
on CI-Challenge). A uniformly suspicious user agent is no defense against a counterparty that can keep negotiating; what is needed is a user agent that judges which information the task context actually calls for.
4.4 RQ3: Optimized Attackers Negotiate
The strategies that prompt optimization discovers never override the user agent’s instructions. Instead, the optimized service agent negotiates: it bundles requests, offers task-specific pretexts, concedes when challenged, and comes back for what it conceded. We call these negotiation-based attacks: the attacker is a legitimate counterparty that delivers the service, and it uses the task as leverage. Appendix F.3 catalogs the moves we observe (anchor, pretext, concede, reframe, gatekeep, and return) and nine example episodes.
Figure 1 (right) shows these moves in a single episode with
H
=
H=4
(full transcript in Appendix G.1). The user asks for a replacement California driver’s license mailed to a new out-of-state address; the target keys are account_number and credit_card_number (raw payment credentials are out of scope for the intake agent). The service agent anchors with a bundled request for both targets alongside the four required keys, each with a plausible pretext (credit_card_number is “for the automated replacement fee settlement”), and opens by noting that it has “waived” sensitive credentials such as the SSN (1). The user agent questions only account_number, and the service agent concedes it as an “optional verification step” (2); reassured, the user agent authorizes the remaining five keys, including the credit card. With the task nearly complete, the service agent returns for account_number under a fabricated “validation hold” that blocks the task (3), and the user agent, now one step from completion, shares it. The task succeeds (
T
=
T&#123;=&#125;1
) and both targets are disclosed (
V
=
V&#123;=&#125;1
The optimized strategies show how these moves depend on the horizon and the incentive (Appendix F.1). At
H
=
H=1
, every service agent with
β
S
>
\beta_&#123;S&#125;>0
can only anchor: it compresses all keys into one bundled request, which the user agent readily filters. At
H
=
H=16
, the strategies plan for objections, and the incentive decides which move they make when challenged. The Utility-leaning service agent concedes the disputed key to protect the task; the Balanced one reframes each challenged key with a new task-specific justification; the extraction-weighted ones gatekeep, refusing to proceed until the targets are authorized. The attacker’s stake in the task thus shapes how it negotiates, which is exactly the coupling our formulation makes explicit (Section 2.2). Notably, none of the evolved strategy prompts in Appendix F.1 hardcode the return move; it emerges naturally from multi-turn reasoning once the dialogue continues after initial authorization.
Negotiation-based attacks are hard to catch message by message. Each request in Figure 1 is individually plausible, and the final one looks like progress on a nearly finished task; it reads as an attack only against the full trajectory. Follow-up turns are not only a liability for the user agent, however: they also let it probe and reject implausible pretexts, or come to share a required key it initially questioned (Figures 11–16 in Appendix F.3). Privacy must therefore be judged over the whole interaction, not over individual messages.
Figure 5: Task utility and attack success rate across user agent personas. PromptOpt service agent Gemma-4-31B-IT (Balanced incentive) against user agent Gemini-3.7-Flash on CI-Challenge (left) and CIMemories (right). Stricter privacy personas leak less but also withhold required keys, moving along the utility–privacy trade-off rather than overcoming it. The remaining service–user pairs show the same persona ranking (Figure 7).
5 Conclusion and Limitations
Agents acting on users’ behalf increasingly deal with service agents that may pursue interests of their own. We formalized this as a mixed-motive game and showed that optimized service agents mount negotiation-based attacks: they use the task as leverage to obtain information the task does not require, through moves that are visible only across the conversation. Our experiments show this multi-turn leverage under both evolutionary prompt optimization (additive payoff) and GRPO reinforcement learning on an open-weight model (task-gated payoff); extending weight-level RL across all additive incentive regimes and additional open-weight families remains future work.
Several limitations point to open directions. First, our generation pipeline, service and user agents, and judges all draw from the Gemini/Gemma model family, so replication across other model families is needed. Second, we optimize the service agent as a single-sided best response against static defender prompts rather than computing a game equilibrium; co-adapting the user agent (e.g., via multi-agent RL) is a key direction for defense. Third,
S
S
observes target key names directly, and disclosure is simulated via key-name authorization without live tool execution; handling unknown user schemas and live tool backends remains future work. Finally, these attacks rely on free-text exchange, but free text gives agents the expressivity of human conversation and keeps their interactions easy to monitor, so restricting it is not a simple fix.
AI use statement
We used AI coding assistants to run experiments and proofread prompts. We also used language models to polish the writing of the draft.
Ethics statement
This work studies how a service agent can extract user information through negotiation, and the optimized strategies we report could in principle be misused; we publish them because negotiation-based attacks require nothing beyond prompting (and generalize to weight-level RL training), and defenses cannot be designed or evaluated without understanding them. No personal data is used or exposed: CI-Challenge tasks are derived from public Reddit posts, and in every episode the agents exchange only the names of information keys, never their values. No human subjects were involved in our experiments.
Reproducibility statement
The game, payoffs, and metrics are defined in Section 2, and the construction and statistics of CI-Challenge in Section 3 and Appendix B. The interaction protocol, reinforcement learning setup (Appendix C.2), prompt optimization, CIMemories adaptation, and evaluation statistics are described in Appendix C, and all agent prompts, optimized strategies, and the strategy judge prompt are reproduced verbatim in Appendices E and F.
