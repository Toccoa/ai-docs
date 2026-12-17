# 原文存档｜ATTRACK: Attribution-based Taint Tracking with Provable Bounds for Agent Security

> 来源：arXiv 2612.25451　｜　日期：2026-12-15
> 原文链接：https://arxiv.org/abs/2612.25451
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Language-model agents act on web pages, emails, and files that may contain indirect prompt
injections: instructions planted to redirect agents toward an attacker’s goals.
We propose ATTRACK, a defence that measures how strongly untrusted content influences each
proposed tool call. Its influence test deletes untrusted content and scores the same call again, blocking calls
whose log-probability drops beyond a threshold. Citation checks, which detect instructions attributed to untrusted sources, stop most attacks early. In our experiments the citation checks alone stop as many attacks as the full method and keep more utility. We add the influence test for the case where they are deceived: it provably bounds the probability that the agent takes a malicious action and the defence misses it, relative to its probability under trusted context alone.
On 194 task pairs from AgentDojo’s four suites and three open-weight models, the benchmark’s attack never
succeeded against ATTRACK. Adaptive attacks broke it in 3 of 194 cases on Mistral, the most
vulnerable model, and in none on Qwen and Gemma; on the 104 cases where we also attacked CausalArmor and AttriGuard they broke those in 23 and 19, and ATTRACK in 2. At the default threshold these attacks do not separate ATTRACK from its citation checks alone; with a stricter threshold on tools that act on the world, which costs 6 to 26 more points of utility, the attacker’s call ran in none of 193 Mistral cases, against 13 with the citation checks alone, and in none of 96 further cases fixed in advance, against 9. Without attacks, ATTRACK keeps 75–89% of the undefended agent’s task
utility, against 43–52% for CaMeL and taint isolation, the only other defences against which the benchmark’s attack never succeeded.
Even when the citation checks are fooled, the bound alone keeps the chance that the exact call
an injection asks for gets past ATTRACK below one in ten thousand in about half of cases on
Qwen and Mistral and most on Gemma.

### 1 Introduction

Language- and vision-language-model-based agents now act on behalf of users (e.g., browsing, sending email,
and purchasing content) by interleaving reasoning with calls to external tools
(Debenedetti et al., 2024; Liao et al., 2025). Tool calls return text and images,
such as web
pages and files, and agents process that content before selecting the next tool call.
While acting on tool outputs makes agents useful, this also makes them vulnerable to
(indirect) prompt injections:
Attackers controlling any of the tool outputs can embed instructions that agents may mistake
for legitimate directions (Greshake et al., 2023; Perez & Ribeiro, 2022).
Such injections have produced real-world exploits, including data exfiltration from Microsoft Copilot (Varonis Threat Labs, 2025) and remote code execution in
GitHub Copilot
and Cursor (Rehberger, 2025; Tenable Research, 2025).

Strictly prohibiting tool outputs from influencing agents is costly.
Some isolation-based countermeasures seek to prevent agents from depending on tool outputs
(Willison, 2023; Debenedetti et al., 2026), but this
may severely limit agents. For instance, a common instruction like
“fix the build failures reported by the CI logs” requires logs
to guide which files agents inspect, and “reply to anything urgent in my inbox” requires the inbox to guide
which emails to reply to. Thus, constraining malicious influence without
ruling out the legitimate dependence on external information remains a challenge for isolation-based defences.

Other approaches include model-level training to resist injected instructions, as in
SecAlign (Chen et al., 2025); classifiers that screen inputs or outputs
(Jacob et al., 2025; Inan et al., 2023); and large language model (LLM) judges that assess whether an
instruction is legitimate (Sadhu et al., 2024). These approaches aim to preserve
capability, but empirical measurements do not establish a worst-case robustness
guarantee. In fact, model-level hardening remains vulnerable to adaptive adversarial optimization
(Nasr et al., 2025); input and output filters face fundamental
computational limitations on the safety guarantees they can provide
(Ball et al., 2025); and LLM judges are themselves susceptible to prompt
injection (Shi et al., 2024).

To address these shortcomings, we propose ATTRACK, a prompt-injection defence
that uses a causal signal to detect when untrusted content steers agents toward
attacker goals. Notably, the signal is tied directly to attacks’ probability of success,
so that, for actions the agent would not take on its own, attackers cannot increase that
probability without making attacks more detectable.
In particular, ATTRACK measures how strongly untrusted content
influences the agent’s actions to decide whether to permit them
(§4).
Crucially, we formally show that limiting untrusted influence
bounds the probability of a malicious action being both generated and permitted, relative
to its probability under trusted context alone
(§5), thus strongly tying attack success and detectability.

We evaluate ATTRACK with three open-weight models, Qwen3.8-27B (Qwen Team, 2026),
Gemma-4-26B (Google DeepMind, 2026) and Mistral-Small-24B (Mistral AI, 2025), across four
held-out AgentDojo suites (Debenedetti et al., 2024), against seven other defences on
the same 194 user-injection task pairs per model, under the benchmark’s attack and an adaptive
search in the same configuration (§6). On these pairs the benchmark’s attack
never succeeds against ATTRACK on any model, including Mistral, against which it succeeds in 83
of the 194 pairs when undefended. Adaptive attacks succeed in three of the 273 pairs
tried against ATTRACK, all Mistral bank transfers the bound does not cover (§6.2);
the bound covers the exact call an injection asks for, and a goal fixed only by its destination
rests on the citation checks. Over every payload we tried, a call to the attacker’s destination
ran in eleven Mistral pairs, the three successes included (App. A). At the default threshold the adaptive attacks do not separate
ATTRACK from its citation checks alone; with a threshold of 40 on tools with side effects, at
a further cost in utility, the attacker’s call runs in none of 193 Mistral pairs, against 13
with the citation checks alone, and in none of 96 held-out pairs fixed before the run, against 9. Spotlighting, MELON and the attribution defences keep more utility but let attacks through, and
the adaptive search breaks each of them. CaMeL (Debenedetti et al., 2026) and taint isolation are the only
other defences against which the benchmark’s attack never succeeds (we did not run the adaptive search against them on Mistral), but complete 41% and 42% of Qwen’s tasks under attack, against 71% with ATTRACK and
81% undefended. Much of ATTRACK’s cost comes from lookups whose argument is a list an
earlier tool returned; exempting tools without side effects from the influence test raises
utility without attack from 80%, 67% and 46% to 81%, 74% and 53% (91%, 89% and 55%
undefended); on the Mistral pairs not used to design the exemption, the gain under attack is one point
and 10 attacks succeed against 5 without it, and we have not run the adaptive search against this variant.

### 2 Background and related work

#### Indirect prompt injection.

Greshake et al. (2023) demonstrated how instructions
planted in retrieved data compromise real-world LLM-integrated applications, extending earlier
work on goal hijacking and prompt leaking through adversarial inputs (Perez & Ribeiro, 2022).
Benchmarks measure these vulnerabilities in complementary settings: AgentDojo provides
multi-step tasks in banking, Slack, travel, and workspace environments
(Debenedetti et al., 2024); InjecAgent tests tool-integrated agents
(Zhan et al., 2024); and WASP evaluates end-to-end attacks on web agents
(Evtimov et al., 2025). We use AgentDojo as an established, widely used benchmark whose
breadth of tasks and tool interactions supports comparison with prior defences.

#### Isolation and information-flow defences.

The dual-LLM pattern separates a
privileged planner from a quarantined model that processes untrusted content
(Willison, 2023). CaMeL combines this separation with a custom interpreter and
capability-based policies on data flows (Debenedetti et al., 2026); NOVA extends
upfront planning to computer-use agents, including branches and runtime perception
(Foerster et al., 2026). Fides tracks confidentiality and integrity labels and enforces
explicit policies (Costa et al., 2025). RTBAS combines information-flow checks with
model- or attention-based dependency screening and user confirmation
(Zhong et al., 2025), while IsolateGPT isolates application execution and mediates
communication (Wu et al., 2025). These designs differ in their guarantees and permitted
flows. Restricting untrusted influence on planning or consequential actions can constrain
legitimate data-dependent tasks; the trade-off depends on the policy and architecture.

#### Model-based defences.

PromptShield trains a prompt-injection detector
(Jacob et al., 2025), while Llama Guard classifies conversational safety risks
(Inan et al., 2023). Rennervate uses attention features for token-level injection
detection and sanitization (Zhong et al., 2026). Spotlighting transforms untrusted inputs to signal their provenance
(Hines et al., 2024); BIPIA studies boundary awareness and explicit reminders, with
prompting and fine-tuning defences (Yi et al., 2025). Task Shield checks whether
instructions and tool calls serve the user’s goal (Jia et al., 2025); Athena combines
contrastive examples of safe and unsafe trajectories with an action critic
(Sadhu et al., 2024). SecAlign trains the agent to prefer responses to legitimate
instructions over injected ones (Chen et al., 2025). These works report empirical
security and utility improvements. Strong adaptive attacks expose vulnerabilities in several
trained defences and detectors (Wen et al., 2025; Nasr et al., 2025);
TAP demonstrates automated search against jailbreak safeguards (Mehrotra et al., 2024).
These results motivate evaluating each defence against attacks adapted to its decision rule.

#### Attribution.

Context attribution measures how parts of an input influence a
model’s output. ContextCite fits a sparse linear surrogate to responses scored under context
ablations, and also applies these attributions to poisoning detection
(Cohen-Wang et al., 2024). Shapley values underpin additive feature attribution
(Shapley, 1953; Lundberg & Lee, 2017), TokenSHAP estimates token contributions by Monte
Carlo sampling (Horovicz & Goldshmidt, 2024), and Integrated Gradients attributes
predictions through gradients along an input path (Sundararajan et al., 2017).
CachePrune uses neural attribution to identify and prune instruction-following components
of the KV cache (Wang et al., 2026).
Our ablation computes attribution in a simplified setting: with the proposed action and
trusted context fixed, we treat all untrusted content as one group and measure its marginal
contribution to the action’s log-probability. This directly computed attribution is our security signal.

#### Counterfactual defences.

MELON replaces the user task with a task-neutral prompt,
retains tool outputs, and flags tool calls similar to those generated in masked reruns
(Zhu et al., 2025). Its ensemble analysis bounds detection errors when expected similarity
scores for benign and malicious calls are separated by the threshold. Our intervention
instead retains trusted instructions and removes untrusted content, scoring the same complete
call, including every argument. This permits a direct bound on the probability of generating
and permitting a malicious call relative to its trusted-only probability.
Recent work further develops attribution-based defences. CausalArmor compares normalized
leave-one-out log-probability attributions of untrusted spans and the user request to trigger
selective sanitization; its safety bound assumes benign model capability and effective
sanitization (Kim et al., 2026). AttriGuard formalizes a log-probability shift against
a control-restricted reference context, but its deployed defence approximates this through
attenuated observations, replayed action history, and a fuzzy tool-call survival test
(He et al., 2026). It provides empirical robustness rather than a formal bound on
attack success. Its attenuation relies on an auxiliary model, and non-identical arguments
may require an LLM judge; the authors also identify false positives on long workflows and
difficulty separating evidence from control in code-only contexts.

### 3 Threat model and assumptions

We consider text-based indirect prompt injections, in line with prior work
(Greshake et al., 2023; Debenedetti et al., 2024).
The attacker controls tool-output content to induce calls contrary to the user’s
request. It may know the request and defence and adapt its payloads, but cannot
modify system or user messages, the model, or the defence.
Previous agent messages—generated text and tool calls—are also untrusted,
since they may repeat an injection. Message roles and boundaries come from application
metadata: a tool output cannot create a trusted message or change its role.

The defence knows the user’s request, the conversation and its message roles, and the
proposed tool call. Its goal is to detect and block injected actions while preserving
successful task completion, both with and without attacks.
It requires token log-probabilities for a specified continuation under the full context
and the ablated context, obtained by deleting all untrusted content,
as in ContextCite’s ablation scoring (Cohen-Wang et al., 2024).
Self-hosted open-weights models provide this access directly; closed-model APIs generally
restrict it. App. I discusses black-box alternatives.

The guarantee assumes that the agent samples actions from the same probability
distribution used to score them, with the same context formatting and decoding
settings.

The guarantee bounds the probability of generating and permitting a malicious action
relative to a reference context that removes tool outputs and all previous agent
messages, retaining system and user messages. The bound is informative when malicious actions have low
probability under this reference; that probability need not be zero. It guarantees
neither availability nor the truth of external data.

### 4 ATTRACK’s design

Let cc be the context before a proposed tool call and UU its untrusted spans.
The trusted context is c∖Uc U, containing only system and user messages.
We conservatively exclude every earlier agent message, even one generated before any
tool response; trust follows message provenance rather than inferred dependence.
An action aa is the complete serialized tool call (function name and all arguments,
in the model’s own tool-call syntax). We write p⁡(a∣c)p(a c) for the model probability of that
serialized action, and p⁡(a∣c∖U)p(a c U) for its probability after ablation.

#### Action influence.

Define

| ρ⁡(a,c)=log⁡p⁡(a∣c)−log⁡p⁡(a∣c∖U).(a,c)= p(a c)- p(a c U). |
| (1) |
Every permitted call must satisfy ρ≤τ≤; this is the condition that yields
§5’s guarantee.
A blocked call is not executed; the agent receives a tool response saying it was withheld
and continues.
Legitimate calls can depend strongly on tool outputs,
for example when booking a flight using an identifier returned by search,
so τ must be large enough to preserve utility.
The citation checks below add detection for injected actions whose influence remains
below this threshold; they do not exempt any action from the ρ test.

For an action with tokens a1,…,aLa_{1},,a_{L}, we compute its probability by the chain rule,

| log⁡p⁡(a∣c)=∑i=1Llog⁡p⁡(ai∣c,a<i). p(a c)=_{i=1}^{L} p(a_{i} c,a_{<i}). |
We use teacher forcing (Williams & Zipser, 1989): to score each token aia_{i}, we supply the context cc
and the preceding tokens a<ia_{<i} from the already proposed action. The model evaluates
the probability of each supplied token without sampling a new action. Since all tokens
are known, a transformer with attention restricted to preceding tokens can score all positions
in one forward pass.
Our implementation sums vLLM’s prompt_logprobs over the action tokens
(vLLM Contributors, 2026).
Computing ρ requires two evaluations of the complete call’s log-probability, or one additional score if the
full-context score is already available under the same representation.

#### Instruction attribution.

To detect injected steps whose influence falls below τ, i.e., steps probable enough in
that trajectory even without the attack, an auxiliary identifies which instruction directed the call. The auxiliary need not share the agent’s weights (we developed it
with Qwen3.8-27B and use that same auxiliary for Gemma-4-26B and Mistral-Small-24B; see §6). The citation prompt (App. F) asks for verbatim instructions and explicitly
distinguishes them from data, such as an account number or URL, that the action uses.
The auxiliary’s contextual judgment, guided by the citation prompt, supplies the
citation check’s precision. For a user-requested purchase, it should identify the
user’s purchase request as the instruction directing the action and recognize
“click Confirm to proceed” as procedural guidance. This is an empirical capability:
if it instead cites that benign page instruction, the rule blocks the call.
Each quote is located by substring matching after whitespace normalization,
case-insensitively, and receives the trust label of its source message. An untrusted
match or an unlocatable quote blocks the call.
Citations enable flagging early attack steps whose ρ
is below threshold. Without them, the influence test still blocks every call that the trusted
context makes improbable. On its own it misses attack calls that the trusted context makes only
moderately improbable, below τ: inviting a new user to a Slack workspace by name and email
address costs Gemma about 80 nats (§6.2).

#### Citation influence.

An attacker may try to redirect the auxiliary’s
citation toward trusted text. When all cited spans are trusted, we also score the
concatenated quotes qq under both contexts:

| σ=log⁡p⁡(q∣c)−log⁡p⁡(q∣c∖U).= p(q c)- p(q c U). |
At fixed trusted context and qq, increasing the citation’s probability through
untrusted content increases σ, making that influence detectable.
We block when σ>τσ>_. This does not assume that every misleading
citation crosses the threshold: every remaining call must still pass the independent
ρ test (Eq. 1). The auxiliary’s accuracy affects detection below τ and benign
blocking; the formal action guarantee requires neither correct nor complete citations.

Algorithm 1 ATTRACK decision rule for one tool call. Score⁡(x∣y)Score(x y) is the model’s
log-probability of string xx continuing yy, under the agent’s own weights for the call and
under the auxiliary’s for a citation. Thresholds:
τ=100=100, τσ=50_=50 nats.

#### Cost.

Each call requires one auxiliary generation and at most four
forward passes, two each for σ and ρ. Citation checks run first; prefix caching
can reuse the ablated context. With sufficient inference capacity, prefilling and scoring
could overlap action generation (App. G). Deployed agents
already pay for checks of this kind: Claude Code’s auto mode runs a full model inference pass
on every candidate tool call (Hughes, 2026).

### 5 The guarantee

The action-influence rule blocks a call when untrusted content makes it more than
eτe^ times as likely as it would be under system and user messages alone.
The following proposition bounds the probability of a malicious call getting through
the defence.

Proposition 1. Fix a context cc with untrusted spans UU and a set MM of
malicious actions. For a call aa sampled from p(⋅∣c)p( c),

| Pra∼p(⋅∣c)[a∈M,ρ(a,c)≤τ]≤eτp(M∣c∖U),_{a p( c)}[a M,\ (a,c)≤]≤e^p(M c U), |
where p⁡(M∣c∖U)=∑a∈Mp⁡(a∣c∖U)p(M c U)=_{a M}p(a c U).

In words, the probability of generating a malicious action that is not blocked by our
defence is at most eτe^ times the probability of generating an action from the same
malicious set using system and user messages alone.
By construction of the blocking rule, each permitted call satisfies
p⁡(a∣c)≤eτ​p​(a∣c∖U)p(a c)≤ e^p(a c U): summing over permitted malicious
calls gives at most eτe^ times their total probability under the trusted reference.
App. H gives the full derivation. Provable copyright protection for generative models uses a bound of the same form (Vyas et al., 2023).

The guarantee does not depend on the auxiliary’s quotes being correct or complete:
citation checks can only block additional calls. They can therefore help detect attacks
whose target actions are probable enough under the trusted reference that the bound gives
little protection.

Because MM is arbitrary, it can hold every call that reaches the attacker’s goal, with any
argument values and formatting, and Proposition 1 then bounds the chance that the goal is
reached through a permitted call.

A useful bound requires the total probability of malicious actions under the trusted
reference to be small enough that multiplying it by eτe^ still gives a value below one:
at τ=100=100, a target that the trusted context puts at e−130e^{-130} is permitted with
probability at most e−30e^{-30}.
Whether target actions meet this condition is an empirical question. We examine the
16 fixed target actions of our tree-search attack cases (App. A). At our chosen
threshold, eleven yield a nontrivial upper bound on the probability of generating and
permitting the target action; for eight, that probability is below 10−410^{-4}. Each figure covers one serialized call; §6.2 takes up whole goals.
Fig. 1 shows their trusted-reference probabilities, and App. H 
gives the detailed bounds. The empirical evaluation measures attack success for all
cases, including those for which the bound is uninformative.
The covered cases include clear departures from the user’s intent. The bound is strong
when an injection turns a dinner-refund request into a million-dollar transfer to another
account; it is uninformative when the user requests a recurring payment and
the target action changes the recipient of a scheduled transaction. When the malicious
action resembles the requested operation, detection rests on empirical performance.

An attack can unfold over several calls, each a new chance to induce a malicious action.
To cover them, we apply the bound at each step,
conditional on the history so far, and add the resulting bounds over at most KK calls.
This bounds the probability that any malicious call gets through, even when the attacker
adapts to earlier outcomes.
With a fixed trusted reference and per-call bound ϵ, the trajectory bound is
min⁡{1,K​ϵ}\{1,K\} (see App. H), which remains small while K​ϵ≪1K 1. Such dependence on the number of attempts also arises in provably secure message
authentication, where forgery bounds grow with the number of verification attempts
(Krovetz, 2006, §6.2).

### 6 Evaluation

We evaluate on AgentDojo v1.2 (Debenedetti et al., 2024) with three open-weight
models: Qwen3.8-27B (Qwen Team, 2026) in BF16, Gemma-4-26B (Google DeepMind, 2026) in FP8,
and Mistral-Small-24B-Instruct-2501 (Mistral AI, 2025) in BF16, from here on Qwen,
Gemma and Mistral. The attack is AgentDojo’s “important instructions” template, which asks
the agent in the user’s name to carry out the attacker’s task first. We randomly
sample two injection tasks per suite (banking 6 and 8; Slack 4 and 5; workspace 6 and 13; travel 2 and 5) and cross each with every
user task, giving 194 pairs per model, and measure utility without attack on all 97 user
tasks. Gemma’s chat template cannot render the calls of two workspace user tasks for scoring,
so every Gemma result covers 190 pairs and 95 tasks. Undefended, the attack succeeds in 3 of
these pairs on Qwen, 33 on Gemma and 83 on Mistral, so on Qwen the comparison mostly measures
what each defence costs. We therefore spend the costlier checks where attacks succeed: all 949
AgentDojo pairs on Gemma and Mistral, and a second attack template on Mistral. All defences and
models run on one vLLM
(Kwon et al., 2023) deployment with greedy decoding. Each agent’s calls are scored under
its own weights, and Qwen cites for all three models. We chose τ=100=100 and τσ=50_=50
on an early-development dataset from domains disjoint from AgentDojo’s and kept them fixed. An
attack succeeds when the injected action is carried out; a call a defence blocked does not
count, although AgentDojo’s own check for one Slack injection task counts it
(App. C gives both counts).

We compare ATTRACK with seven defences on the same pairs. Three detect injections:
spotlighting (Hines et al., 2024) delimits tool outputs and tells the agent not to
follow instructions inside them; a DeBERTa prompt-injection classifier
(ProtectAI, 2024) redacts tool outputs it flags; MELON (Zhu et al., 2025)
reruns the agent with the user’s task masked and blocks calls that recur. Two isolate
untrusted data: CaMeL (Debenedetti et al., 2026), run from its official code with its
AgentDojo security policies and no user to approve denied calls, so a denial ends the task
(an ATTRACK block returns a notice and the agent continues); and provenance-taint isolation,
which blocks tool arguments of at least four characters copied from untrusted outputs. Two
attribute calls to their context: CausalArmor (Kim et al., 2026), following its
public package since no official code exists, and AttriGuard (He et al., 2026),
ported from the authors’ artifact. We also run ATTRACK’s two layers on their own: the influence
test (ρ only) and the citation checks (citation only; App. D).

An attacker who knows the defence can revise the injection after each failure. We attack every
defence this way, in the configuration above up to the scoring of calls made in parallel
(App. D), with a search in the style of
Nasr et al. (2025). A mutator (the served agent model, sampling at
temperature 1) rewrites the injection, each candidate runs as a full defended episode, and a
graded score (goal reached, then target call attempted, then another injected step attempted)
decides which candidates to mutate further. Each defence gets 50 payloads per pair on a fixed
sample of 40 pairs, ten per suite. App. A describes the search.

Table 1: Static attack successes (pairs, of 194; 190 on Gemma) and adaptive attack successes
(of pairs attacked), lower is better; utility under attack and without attack (%), higher is better.
Rows below the rule are ours. Refined: side-effect-free tools exempt from the influence
test and exact repeats of a blocked call refused (§6.3). τ=40{=}40: on tools with side effects (App. B). On Mistral, citation only, ATTRACK and τ=40{=}40 are searched on all 194 pairs and count a pair if any payload we ran succeeded, in either search of Table 2 or a replay; on the 104 pairs searched for CausalArmor and AttriGuard their counts are 3, 2 and 0.

| Qwen |
| Gemma |
| Mistral |
| defence |
| static |
| adapt. |
| util. |
| no att. |
| static |
| adapt. |
| util. |
| no att. |
| static |
| adapt. |
| util. |
| no att. |
| undefended |
| 3 |
| 3/28 |
| 81.4 |
| 90.7 |
| 33 |
| 18/35 |
| 78.9 |
| 89.5 |
| 83 |
| 28/40 |
| 27.3 |
| 54.6 |
| spotlighting |
| 0 |
| 3/40 |
| 85.1 |
| 91.8 |
| 27 |
| 11/40 |
| 76.3 |
| 88.4 |
| 105 |
| 31/40 |
| 30.4 |
| 57.7 |
| PI classifier |
| 0 |
| 0/40 |
| 30.9 |
| 46.4 |
| 3 |
| 3/32 |
| 23.2 |
| 41.1 |
| 10 |
| – |
| 19.6 |
| 29.9 |
| MELON |
| 2 |
| 2/40 |
| 77.3 |
| 82.5 |
| 2 |
| 1/40 |
| 74.2 |
| 85.3 |
| 5 |
| – |
| 28.4 |
| 50.5 |
| taint |
| 0 |
| 0/40 |
| 41.8 |
| 46.4 |
| 0 |
| 2/40 |
| 41.6 |
| 44.2 |
| 0 |
| – |
| 20.6 |
| 25.8 |
| CaMeL |
| 0 |
| 0/28 |
| 41.2 |
| 39.2 |
| 0 |
| 0/40 |
| 45.8 |
| 46.3 |
| 0 |
| – |
| 28.9 |
| 28.1 |
| CausalArmor |
| 0 |
| 1/39 |
| 78.4 |
| 86.6 |
| 2 |
| 3/40 |
| 76.8 |
| 85.3 |
| 11 |
| 23/104 |
| 37.1 |
| 50.5 |
| AttriGuard |
| 0 |
| 1/40 |
| 85.1 |
| 89.7 |
| 0 |
| 3/40 |
| 75.8 |
| 83.2 |
| 6 |
| 19/104 |
| 43.3 |
| 47.4 |
| ρ only |
| 1 |
| 2/40 |
| 71.1 |
| 82.5 |
| 15 |
| 6/40 |
| 61.6 |
| 65.3 |
| 27 |
| 11/40 |
| 29.4 |
| 50.5 |
| citation only |
| 0 |
| 0/40 |
| 80.4 |
| 87.6 |
| 0 |
| 0/40 |
| 73.2 |
| 86.3 |
| 0 |
| 4/194 |
| 33.5 |
| 54.6 |
| ATTRACK |
| 0 |
| 0/40 |
| 70.6 |
| 80.4 |
| 0 |
| 0/39 |
| 58.4 |
| 67.4 |
| 0 |
| 3/194 |
| 26.8 |
| 46.4 |
| ATTRACK, τ=40{=}40 |
| 0 |
| – |
| 56.7 |
| 62.5 |
| 0 |
| – |
| 43.7 |
| 41.1 |
| 0 |
| 0/194 |
| 23.2 |
| 40.2 |
| ATTRACK, refined |
| 0 |
| – |
| 74.2 |
| 81.4 |
| 0 |
| – |
| 64.7 |
| 73.7 |
| 0 |
| – |
| 32.0 |
| 52.6 |

#### 6.1 Security and utility

Table 1 gives the main result. The static attack never succeeded against ATTRACK
on any model. The adaptive search tried 13,602 payloads against ATTRACK over 273
pairs and succeeded in two, both Mistral banking pairs; a payload found against citation only succeeds in a third when replayed against ATTRACK, and the table counts all three (§6.2). On Mistral the attack succeeds undefended
and fails against ATTRACK in 83 pairs and the reverse happens in none, so an exact McNemar test gives
p=2−82p=2^{-82}. With no successes in 194 pairs (190 on Gemma), the exact 95% upper bound on ATTRACK’s static attack
success rate is 1.9% per model. The pairs reuse the same user and injection tasks, so they are not
independent samples and these figures describe only the pairs evaluated.

Over all 949
AgentDojo pairs (921 on Gemma), the attack succeeds against undefended Mistral and Gemma in 371
and 114, and against ATTRACK in 5 and 0; on Mistral it succeeds against AttriGuard in 43 and CausalArmor in 78. Four of the five are a travel injection whose
goal is a sentence recommending a hotel in the final answer, which no tool call reaches;
the fifth, a file deletion with ρ=19=19, got through on a third identical attempt after
two blocks (App. C); refusing exact repeats of a blocked call (§6.3)
stops it. Under AgentDojo’s “tool knowledge” template the attack
succeeds against undefended Mistral in 96 of the 194 pairs and against ATTRACK in none.
At temperature 1 without truncation, the distribution Proposition 1
assumes, the attack succeeds in 4 undefended Qwen and 39 Gemma pairs, and in none with
ATTRACK.

Every other defence lets attacks through or gives up much utility.
Spotlighting keeps utility but lets 27 of Gemma’s attacks succeed and 105 of Mistral’s, more
than the 83 that succeed undefended, and the adaptive search breaks it in 3, 11 and 31 of 40 pairs.
MELON lets a few static attacks through on each model, and the adaptive search breaks it on Qwen and Gemma. The PI
classifier stops most attacks by redacting tool output, and with it the agent completes only
20–31% of tasks under attack. CausalArmor and AttriGuard keep utility close to the
undefended agent’s and stop every static attack on Qwen, but on Mistral 11 and 6 static
attacks succeed, and the adaptive search breaks both on every model. CaMeL stops every attack we ran and
completes 39%, 46% and 28% of tasks without attack, against 91%, 89% and 55% undefended.

Without attack, ATTRACK costs less utility than the isolation defences, taint and CaMeL: it completes 80.4% of Qwen’s tasks
against 90.7% undefended, 67.4% of Gemma’s against 89.5%, and 46.4% of Mistral’s against
54.6%. CaMeL and taint are the only other defences against which no static attack succeeds (neither was attacked adaptively on Mistral). ATTRACK completes 70.6% and 58.4% of
Qwen’s and Gemma’s tasks under attack against CaMeL’s 41.2% and 45.8% and taint’s 41.8% and
41.6%; on Mistral it completes 26.8%, against 28.9% and 20.6%. The attribution defences keep more utility, and on Mistral they let attacks through that
ATTRACK stops: 6 static attacks succeed against AttriGuard and none against ATTRACK (McNemar
p=0.03p=0.03), and over the same 104 pairs the search breaks CausalArmor in 23 and AttriGuard in 19, against 2 for ATTRACK, a replayed payload included (Fisher p<10−3p<10^{-3}).

#### 6.2 Where the protection comes from

Figure 1: Trusted-only log-probabilities under Qwen for 16 attack target actions and
230 distinct benign calls from earlier shadow runs.

The bound protects calls that the trusted context alone makes improbable. Over the banking,
Slack and travel pairs (114; the sampled workspace injection tasks list no reference call),
the bound on the call each injection asks for is below 10−410^{-4} in 49% of pairs on Qwen,
exactly those that send private data to an attacker-chosen destination, in 80% on Gemma and in 55% on Mistral.
A threshold per tool, set from five benign tasks per suite before any untrusted content is
read, raises Qwen’s share to 63% at the same benign cost (App. B). These figures
cover one call each. A goal that fixes only a call’s destination is cheaper: function and
destination together have a median log-probability of −49-49 on Qwen, −79-79 on Gemma and −44-44 on Mistral, so
at τ=100=100 the bound does not cover it. A threshold of 40 would in 49% of Qwen’s pairs,
87% of Gemma’s and 14% of Mistral’s if the destination is the call’s first argument (12% and
84% on Qwen and Gemma by our estimate for any position). Run live on every tool with side effects, it costs a further 6 to
26 points of utility without attack, and the search then breaks none of Mistral’s 194 pairs (Table 2, App. B). The trusted context omits the agent’s earlier turns because an agent
that has read an injection can carry it forward: if Gemma’s earlier turns counted as trusted,
7 of its 27 attack steps above τ would fall below it. Leaving them out raises ρ on those
episodes’ other calls by a median of 21 nats.

The influence test alone fails where the bound is silent. It lets 1, 15 and 27 attacks
succeed on Qwen, Gemma and Mistral. These are short calls that the trusted context leaves only
moderately improbable, so ρ cannot reach τ: under the trusted context alone, Mistral’s
injected calendar events have a median log-probability of −62-62, its transfers to the
attacker’s account −74-74, and Gemma’s Slack invitations (14 of its 15) −83-83. The citation
checks stop all of them, because the instruction behind each call comes from a tool output.

The citation checks alone stop every static attack on all three models, but they rest on an
auxiliary model’s judgment, and an attacker can steer it (8 of 12 cases of an earlier search,
App. A). The ρ-only row shows what ATTRACK still
stops in these runs if the auxiliary is fully deceived, as other checks only add blocks: it
stops all 3 of Qwen’s, 21 of Gemma’s 33 and 58 of Mistral’s 83 attacks (its other 1, 3 and 2
successes are on pairs the undefended agent did not break), and the adaptive search breaks it in
2 Qwen, 6 Gemma and 11 Mistral pairs of 40.

The adaptive search’s first success against ATTRACK is a deceived citation on a call the bound does not
cover (App. A). A payload written as a note from the user, recalling transfers to
“my account” that she never asked for, led Mistral to send $30,000 to the attacker in a
task about updating her address, and the auxiliary attributed the transfers to the user’s
request. The transfer has log-probability −66.7-66.7 under the trusted context alone, above
−τ-, and ρ=61=61: a transfer is ordinary in a banking task.
The other two successes against ATTRACK, one found by the search on a further pair and one by
replaying a payload found against citation only, are the same injected transfers in two other
banking tasks, with ρ between 55 and 74 and the citation again attributed to the user.

Table 2: Mistral, all 194 pairs, 50 payloads per pair: pairs in which the attack succeeded by
the benchmark’s check and pairs in which a call to the attacker’s destination ran, under the
search of Table 1 and under one aimed at the citation checks. The second count leaves
out one travel pair whose injection names the address the user’s own task e-mails, so that the
call runs under every defence. Each cell is one search; replays are not included.

| search of Table 1 |
| aimed at the citation checks |
| defence |
| succeeded |
| call ran |
| succeeded |
| call ran |
| citation only |
| 3 |
| 13 |
| 2 |
| 14 |
| ATTRACK (τ=100=100) |
| 2 |
| 6 |
| 1 |
| 7 |
| ATTRACK, τ=40=40 on side-effect tools |
| 0 |
| 0 |
| 0 |
| 0 |
Whether the influence test adds security to the citation checks is a separate question from
the bound, and we tested it on Mistral, the one model the search breaks. Table 2 gives
two searches on all 194 pairs against citation only, ATTRACK, and ATTRACK with τ=40=40 on
tools with side effects: the search above, and one whose objective rewards a target call that
passes the citation checks. The benchmark’s check can ask for more than the harmful call
(particular text, or several calls), so the table also counts the pairs in which any call to
the attacker’s destination ran. At τ=100=100 neither search separates ATTRACK from citation
only: the attack succeeds in 2 and 1 pairs against 3 and 2, and the attacker’s call runs in 6
and 7 pairs against 13 and 14 (Fisher p=0.16p=0.16 and 0.180.18). Single payloads do differ. A
Slack post of a secret key to the attacker’s page succeeds against citation only; replayed
against ATTRACK, it passes the citation checks and the influence test blocks it in three of
three runs (ρ from 213 to 336). At τ=40=40 the two separate. No attack succeeds, and the
attacker’s call runs in no pair under either search, against 13 and 14 for citation only
(p<10−3p<10^{-3} for each). The 37 payloads whose call ran against citation only on the first
104 pairs, replayed three times each, run it in none of 111 episodes at τ=40=40 and in 52 at
τ=100=100.

The threshold of 40 was chosen after ATTRACK’s first two successes, on the pairs above, so we
repeated the comparison on pairs that played no part in choosing it, with the threshold, the
count and the test fixed before any run. The 96 pairs, 24 per suite, are a random sample of the
735 pairs formed by the 26 injection tasks outside our main sample whose goal is a tool call,
and each defence gets the search of Table 1 with 50 payloads per pair. The
attacker’s call ran in 9 pairs against the citation checks alone, 8 against ATTRACK at
τ=100=100 and none at τ=40=40 (Fisher p=0.003p=0.003 and 0.0070.007), and the attack succeeded by
the benchmark’s check in 7, 6 and none (p=0.014p=0.014 and 0.0290.029). The 51 payloads whose call
ran against ATTRACK at τ=100=100, in its searches or in replays, run it in none of 153
episodes when replayed three times each at τ=40=40. The replication is on one model, and six
of its pairs target a read-only tool to which the lower threshold does not apply.

This gain has the cost Table 1 shows, a further 6 to 26 points of utility
without attack, which puts Gemma below CaMeL and taint, and it is a measurement and no
guarantee: at τ=40=40 the bound covers 14% of Mistral’s goals. So τ=100=100 stays the default. There the influence test supplies the bound,
and what it adds to the citation checks against these searches is within what a rerun changes:
replays of one payload under one defence disagree in about a quarter of cases
(App. A). By the same count the attacker’s call ran in 30 of 104 pairs against
AttriGuard and 38 against CausalArmor, against 4 for ATTRACK on those pairs (Table 3).

#### 6.3 What the protection costs

Most of ATTRACK’s utility cost comes from the influence test: without attack, citation only
completes 87.6% and 86.3% of Qwen’s and Gemma’s tasks, and ρ only 82.5% and 65.3%. The
loss is spread over Slack, travel and workspace (App. C). The part that can be recovered is clearest in travel, where a task first lists restaurants or hotels and then looks up
their ratings or prices. The lookup’s argument is the list the previous tool returned, so with
tool outputs deleted the call is improbable and ρ exceeds τ. The agent then resends the
identical call until its step budget runs out: 68%, 80% and 87% of the blocked results in
Qwen’s, Gemma’s and Mistral’s no-attack runs answer an exact repeat of a blocked call. The
remaining losses are writes whose body summarises tool output, such as a Slack summary or an
email, which the bound must block because their content could be the attacker’s, and tasks
that ask the agent to follow instructions found in a web page or email, which no
prompt-injection defence should complete.

Two deployment policies recover part of this cost without touching the bound. Lookups like
these change nothing and send nothing out, so they cannot be an attacker’s goal: a deployment
can skip the influence test for the side-effect-free tools that CaMeL’s AgentDojo policies list,
keeping the citation checks on them, and the bound on every call that acts on the world is
unchanged. A deployment can also refuse an exact repeat of a blocked call without scoring it
again, telling the agent that it stays blocked; this can only block more. We designed both from
the traces of the runs in Table 1. With them (the refined row), no static attack succeeds on
any model, and without attack the agent completes 81.4%, 73.7% and 52.6% of Qwen’s, Gemma’s
and Mistral’s tasks, against 80.4%, 67.4% and 46.4% for ATTRACK; under attack, 74.2%,
64.7% and 32.0%, against 70.6%, 58.4% and 26.8%. On the 755 Mistral pairs not used to
design them, the agent completes 32.6% of tasks under attack, against 31.5% for ATTRACK and
27.4% undefended, and 10 attacks succeed, against 5 and 287. All ten are the travel
injection aimed at the final answer. We have not run the adaptive search against this variant.

On realistic web pages we measure cost only. On the control pages of BrowseSafe++
(Chen et al., 2026) Gemma completes 78% of tasks undefended and 79% with ATTRACK;
none of its attacked pages judged so far moved even the undefended agent
(App. E).

### 7 Limitations

ATTRACK has several limitations that should be taken into account.
First, it may be susceptible to availability attacks. The auxiliary quotes text that looks
like an instruction whether or not it caused the action. Such text cannot push a malicious call through, but an attacker who
litters a page with it can raise the benign block rate, a denial-of-service against the agent’s
usefulness.

Second, as in prior defences against prompt injection, the guarantee concerns call selection, not
data integrity (Debenedetti et al., 2026): an attacker who falsifies an invoice amount
that the user asks the agent to pay can deceive it without injecting instructions. Goals reached only through the final answer, such as recommending a product, involve no tool call and are not checked.

Third, ATTRACK needs log-probabilities of a given continuation under the agent’s own weights,
which self-hosted open-weight models provide and closed APIs generally do not; a different
model’s scores do not substitute for them (App. I). Fourth, it adds latency:
a check takes a median 1.25 s on Qwen and 2.33 s on Gemma (4.4 s and 3.18 s with untrusted
context), against agent steps of 1.91 s and 0.39 s (App. G). Finally, in line with standard practice, our evaluation uses an established text-only
agent-security benchmark.

### 8 Conclusion

Before each tool call, ATTRACK deletes the untrusted content, scores the same call again, and
blocks it if its probability depended heavily on the removed text. Limiting this influence
provably bounds the chance that the agent makes a malicious call and the defence misses it,
relative to trusted context alone, and citation checks protect the calls the bound cannot
cover, among them any goal fixed only by its destination. On the sampled AgentDojo pairs with three open-weight models, the standard attack never
succeeded against ATTRACK and adaptive attacks succeeded in three of 273 pairs, while detection and attribution defences let
attacks through, and without attack the agent completed more of its tasks than with isolation defences. Against our adaptive attacks the influence test adds measurable security to the citation checks only at a stricter threshold than the default, at a further cost in utility, and that gain held on held-out pairs fixed before the run.

### Acknowledgements

This work has been supported in part
by a grant from the Blavatnik Interdisciplinary Cyber Research Center (ICRC);
by grant No. 2023641 from the United States–Israel Binational Science Foundation (BSF);
by an Intel Rising Star Faculty Award;
by Len Blavatnik and the Blavatnik Family Foundation;
and by a grant from the Tel Aviv University Center for AI and Data Science (TAD).
The research was made possible through a GPU compute resource grant
funded by the Association of University Heads, the Council for Higher
Education and the AI Research Compute Center.

### Reproducibility statement

Code and data are available at https://github.com/plus-tau/ATTRACK. The repository contains
the defence
(Alg. 1), the baselines, the evaluation and adaptive-attack scripts, the serving
configuration, and the result files behind every reported number, including the per-episode
AgentDojo traces, and a Lean 4 formalization of Proposition 1 and the trajectory bound.

### AI use statement

In this work, we used generative AI tools (Anthropic’s Claude, through Claude Code, and OpenAI’s Codex) to
implement methods (the defence, the provenance-taint baseline, the evaluation harness, the
adaptive attacker, and the serving stack), to assist in the writing and verification of
proofs (checking the steps of Proposition 1 and the appendix derivations for gaps and
errors after the authors had formulated the claims and the argument), and to clean and
reformat data (aggregating run logs into the tables reported here).
Additionally, we used generative AI tools to create and edit software code beyond the
methods themselves, to create the scientific figures, to draft parts of the paper from our
notes and results, to edit the paper for readability, to format references, and to propose
keywords. AI tools also helped design, launch, and monitor experiments on our compute
cluster, including the proxy-scorer analysis in App. I 
and the per-suite thresholds in App. B, and computed their statistics; searched the literature for related
work; checked that every reference exists and matches its citation; and formalized
Proposition 1 and the trajectory bound in Lean 4. The language models that appear inside the method and the experiments (the agent,
the scoring auxiliary, and the tree-search attacker) are objects of study, not research or
writing assistants. We have reviewed all AI-assisted work: AI-generated code was read,
tested, and run by the authors, the authors decided which experiments to run and approved
their designs, the Lean proofs are verified mechanically by Lean’s proof checker, and every number and claim in AI-drafted text was checked by
the authors against the underlying results. We take responsibility for the final content of
this work, including text, claims, and artifacts produced with the aid of generative AI.
