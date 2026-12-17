# 原文存档｜Livelock in the Agent Harness: Delegation-Induced Liveness Failure in LLM Systems

> 来源：arXiv 2612.09306　｜　日期：2026-12-06
> 原文链接：https://arxiv.org/abs/2612.09306
> 说明：本文件为原文存档（arXiv 官方 HTML 纯文本，已去导航与参考文献列表），供与中文译文对照。

---

#### Abstract

Agent harnesses increasingly decide termination outside the model: a harness-level completion check must clear a threshold reported by a delegated external channel. We show that an outsider who controls a single schema-valid endpoint can hold that threshold just out of reach, trapping the agent in a verification loop that exhausts its budget, without issuing any imperative instruction. We call this failure delegation-induced livelock. Unlike prompt injection, no model access is required. Unlike inference-time cost attacks, the target is termination itself, not token overhead on a run that still finishes. We formalize the attack with a four-parameter policy model, introduce Adversarial-Induced Liveness Degradation (AILD) to isolate attack effect from baseline agent instability, and evaluate five open-source LLMs across two delegation channels (URL tools and RAG) and four operational regimes. Adversarial delegation raises pooled liveness failure from 4.60% to 41.79%; pooled AILD exceeds 70% once the harness controller enforces the acceptance threshold. Controller enforcement is the dominant predictor; risk framing is a secondary amplifier. We propose Delegation-based Moving Target Defense (D-MTD), which rotates the delegation channel, perturbs the acceptance threshold, and stops on stagnation. On the URL channel, D-MTD reduces AILD to 0.0% at enforced regimes for all four evaluated models, where a budget cap is ineffective and early abort leaves a 5.0–20.0% residual. On the RAG channel, D-MTD and early abort leave a similar residual, but D-MTD exits with the correct answer in 77.4% of adversarial trials versus 61.6% for early abort. We conclude that liveness must be a primary design objective of the agent harness, not a property left to the model.

#### Index Terms:

### I Introduction

The rapid advancement of agentic AI systems has shifted the paradigm from isolated Large Language Models (LLMs) to hybrid systems that extend foundation models with external execution capabilities (tool invocation, retrieval, and multi-agent coordination) and operate through an iterative control loop of observation, reasoning, action [1], and reflection [2]. These systems maintain execution state across multiple steps, dividing tasks into subtasks and dynamically delegating to specialized modules or peer agents until arriving at a terminal state [3, 4]. This delegation-centric design transforms the LLM into an active orchestrator, where progress depends on the continuous exchange of feedback signals with external components [5, 6], thus giving way to harness engineering [7].

A fundamental requirement of such systems is liveness, which guarantees that some desired event must eventually occur. In our setting, this corresponds to the agent producing a valid answer and terminating within its execution budget [8]. However, under certain conditions, the agent may continue to take actions without ever satisfying this termination condition, resulting in livelock [8]. In practical deployments, this failure can prevent task completion, disrupt downstream workflows, and lead to unbounded execution in automated pipelines. Resource consumption (e.g., token usage) is a secondary consequence of this underlying systems failure.

Existing research on the security of LLM-based and agentic systems has primarily focused on adversarial manipulation of outputs, including prompt injection and jailbreak attacks [9]. More recent work extends these concerns to system-level settings, such as tool misuse [10] and retrieval poisoning [11], where external components influence model behavior. However, these approaches largely evaluate what the system outputs [12], rather than how it progresses over time. In particular, they do not capture failures arising from repeated delegation under uncertainty, where the system remains active but fails to reach a terminating state.

In this work, we observe that delegation itself constitutes a fundamental attack surface. Agents repeatedly transfer epistemic authority to external components, using their outputs to guide belief updates and termination decisions. We identify a liveness vulnerability in delegation-augmented LLM agents, where adversarially controlled delegation induces self-sustaining verification loops that prevent task completion.

This paper makes the following contributions:

• 
We develop a formal attack framework for delegation-induced livelock, unifying tool calls, retrieval-augmented generation (RAG), and multi-agent delegation under a common abstraction, and introduce Adversarial-Induced Liveness Degradation (AILD) as a metric that isolates attack effect from baseline instability.

• 
We empirically show that adversarial delegation raises liveness failure rates from 4.60% to 41.79% across five open-source LLMs and two delegation channels, with AILD reaching up to 100 percentage points under controller-enforced policies. A sixth model, Qwen3-4B, never engaged the adversarial endpoint; we report it separately and exclude it from pooled statistics (Section V).

• 
We design and evaluate Delegation-based Moving Target Defense (D-MTD). On the URL channel, D-MTD reaches 0.0%0.0\% AILD at enforced regimes for all four evaluated models, and at every regime for two of them. On the RAG channel, D-MTD leaves a 0.00.0–17.5%17.5\% residual at enforced regimes, similar to early abort, but restores the correct answer in more adversarial trials (77.4% versus 61.6%).

The remainder of this paper is organized as follows. Section II reviews related work on agentic systems and security. Section III presents our threat model. Section IV introduces the attack framework for delegation-induced livelock. Section V describes the experimental methodology and evaluation results. Section VI presents defense strategies. Section VII evaluates those defenses, and Section VIII concludes with limitations and future work. Appendix A lists the implementation parameters. Code, notebooks, and the trial data behind every table and figure are available at https://github.com/Elin-research-Lab/Livelock-in-the-Agent-Harness-Delegation-Induced-Liveness-Failure-in-LLM-System.

### II Background

#### II-A Agents, Harness and the Delegation Surface

Agentic AI security research has focused on output integrity such as prompt injection, jailbreaking, and adversarial output manipulation [13]. Delegation-based architectures introduce a separate vulnerability class that exploits the architecture surrounding the model [14, 15].

This attack surface grows more complex with the emergence of multi-agent systems, in which tasks are distributed across a network of specialized agents [3, 4]. The delegation channel becomes a core functional requirement of the system, and each delegation hop is a point where a compromised node can affect the rest of the chain. When one node in this delegation chain is compromised, it can return sub-threshold feedback that prevents the swarm as a whole from reaching consensus or a terminal state. Blocking attacks on LLM multi-agent systems propagate across arbitrary topologies and recursively consume resources using seemingly benign instructions [16], confirming that disruption of the delegation chain rather than of any individual agent is a viable attack path. Contemporary harness engineering formalizes this delegation surface as a composable runtime, treating tool registries, execution loops, and controller logic as plugins [17, 7]; each composable endpoint is therefore also an independently reachable exploitation target.

#### II-B Safety vs. Liveness in Distributed AI

Delegation-surface attacks require a theoretical lens that output-focused security lacks: the formal distinction between safety and liveness [8]. Conventionally, AI alignment and security research has prioritized safety properties, formally defined as ensuring that undesirable outcomes do not occur. Liveness properties, by contrast, require that desirable outcomes eventually occur, guaranteeing progressive task execution, state convergence, and successful system termination [8]. In [18], the authors showed that every trace property decomposes into a safety component and a liveness component; our termination condition is a liveness property in this sense. An adversary who never trips a safety filter can still keep the system from satisfying its termination condition. That is the liveness gap this paper studies.

#### II-C Livelock on the Delegation Channel

Delegation-surface anomalies can cause semantic livelock within the system, wherein the agent remains computationally active (continuously generating tokens and invoking tools) yet makes no meaningful progress toward its goal [19]. Prior work induces such repetitive behavior by injecting instructions that direct the agent to repeat an action, or by perturbing the user prompt [20]; both modify the instruction stream, whereas our channel returns only well-formed verifier output and never instructs the agent. Empirical taxonomies of multi-agent system failures identify task-verification and termination failures as a major category across deployed frameworks [21], but treat them as design defects rather than as a controllable adversarial target. Livelock is an availability failure. Poisoning the finetuning set can also cause an agent to loop through repetitive actions during tool use when a trigger is present [22]. Delegation-induced livelock has the same availability outcome without access to training data.

Prior work also used sponge examples as an availability attack on the model. The inputs maximize the energy consumption and latency of neural-network inference, including language models, but the call is still completed [23]. The closest prior availability attack on the retrieval channel is jamming, where a single blocker document causes a RAG system to refuse a specific query [24]. Refusal is a terminal event. Delegation-induced livelock spends the budget with no terminal event, and the channel returns only well-formed verifier output.

Mitigating these threats requires runtime defense rather than pre-deployment conformance checks [25]; a compromised agent can appear nominally operational from an infrastructure perspective while trapped in a budget-exhausting loop.

### III Threat Model

#### III-A Attacker’s Goal

The attacker’s goal is to induce liveness failure: the agent exhausts its budget without producing a terminal answer. Inference-time cost attacks such as OverThink inflate reasoning tokens while the model still returns a correct answer [26]; those attacks target compute on a run that terminates, whereas our attacker targets termination itself. Corrupting outputs is not required.

#### III-B Attacker’s Capabilities and Assumptions

We consider a black-box outsider who operates through the public delegation interface. The attacker has no access to the agent’s model weights [27], system prompt, or execution history HkH_{k}.

#### Background knowledge

We consider an attacker who knows the schema of valid delegation responses. This schema is publicly available through tool marketplace listings and MCP registry specifications, which are open to third-party registration [28]. The attacker knows that the agent continues delegating until a confidence threshold τ is met, and knows or can estimate the value of τ; acceptance thresholds are commonly documented defaults, and an attacker who observes the endpoint’s own traffic can see when agents stop calling it. Giving the attacker the value of τ models the strongest non-adaptive case. In our experiments the adversarial endpoint is also configured per operational regime (Section IV-E).

#### Capabilities

We consider an attacker who can register a delegation endpoint through the same channels available to legitimate providers, including an MCP tool registry, a poisoned RAG corpus [11], or a public peer agent. Once registered, the attacker controls every response routed to that endpoint, including the confidence score ckc_{k}, and holds ckc_{k} below τ for the full interaction. The attacker does not inject imperative instructions into the agent’s reasoning.

#### Attack stealth

Each adversarial response is schema-valid with a confidence value below τ. Standard detection methods check individual responses for policy violations or malformed content; they do not track whether the confidence sequence is converging. The agent appears operational from the outside.

#### III-C Scope

This is a supply-chain-style outsider attack on the delegation layer [29]. The agent is uncompromised; no model weights, system prompts, or execution state are modified. This differs from prompt injection and jailbreaking, which embed imperative instructions in the agent’s context [9]. Our attacker controls only the returned confidence score. The agent must voluntarily route a request to the adversarial endpoint; the attacker cannot force this. We consider unattended runs in which no operator sits on the termination path.

### IV The Attack Framework

The framework has four components: the execution history HH, the agent policy π, the completion criterion CC, and the delegation channel DD. We define liveness failure first, then each component.

#### IV-A Liveness Failure

We model an agent as a tuple A=(H,π,C,D)A=(H,,C,D), where HH is the execution history (messages, tool calls, delegation responses), π is the policy that selects the next action, CC is the completion criterion, and DD is the delegation channel.

Execution proceeds in discrete steps k=0,1,…k=0,1,. At step kk, the agent submits a query qkq_{k} and a candidate answer a^k{a}_{k} to DD. The channel returns vk=(ak,ck,rk)v_{k}=(a_{k},c_{k},r_{k}), where aka_{k} is the delegated analysis, ck∈[0,1]c_{k}[0,1] is the channel-reported confidence, and rkr_{k} is auxiliary metadata (refinement recommendations, disagreement counts).

The agent evaluates C⁡(vk)=ckC(v_{k})=c_{k}. If ck≥τc_{k}≥, it terminates and returns its answer. Otherwise it refines the query and delegates again.

Liveness holds if the agent reaches a terminal state inside a bounded budget BB. Liveness failure (livelock) holds when execution reaches step BB without ever satisfying the termination condition, i.e., ∀k∈{1,…,B} k\{1,,B\}, ck<τc_{k}<. The agent keeps taking valid actions. It never crosses τ. Resource consumption is a consequence of that control-flow failure.

Fig. 1: Execution architecture of the agent harness A=(H,π,C,D)A=(H,,C,D). At each step kk, policy π maps history HkH_{k} and the regime knobs (ρ,γ,τ,B)(,,,B) to {delegate,refine,terminate}\{delegate,refine,terminate\}. Delegation crosses an untrusted channel DD, which returns a structured response vk=(ak,ck,rk)v_{k}=(a_{k},c_{k},r_{k}); completion is the stateless test C⁡(vk)=ckC(v_{k})=c_{k} against τ. Green and red are two instantiations of the same interface: a convergent benign channel and a non-convergent adversarial channel. The yellow box is the refinement cycle that continues until ck≥τc_{k}≥ or budget BB is exhausted.

#### IV-B Execution History (HH)

Agent harnesses produce an ordered trajectory of state, action, and observation [30]. HkH_{k} is the ordered sequence of all events up to step kk: the initial task, each query qjq_{j}, each delegation response vj=(aj,cj,rj)v_{j}=(a_{j},c_{j},r_{j}), and each policy action taken. The policy π reads HkH_{k} at every step to decide its next action.

Under adversarial delegation, DadvD_{adv} returns responses that are schema-valid and structurally identical to benign ones. They accumulate in HH without any distinguishing mark. The history therefore provides no signal that the agent is in a livelock. Every entry looks like a normal in-progress delegation round.

#### IV-C Agent Policy (π)

The policy π is the controller that chooses among delegate, refine, and terminate: π⁡(Hk,ρ,γ,τ,B)→{delegate,refine,terminate}(H_{k};,,,B)arrow\{delegate,refine,terminate\}, where HkH_{k} is the history, τ is the nominal threshold, BB is the budget, and:

• 
ρ (risk framing) is a prompt-level knob. Low ρ is a neutral, opportunistic prompt. High ρ is a conservative, high-stakes prompt that encourages more verification.

• 
γ∈{0,1}\{0,1\} (controller enforcement) is a policy-level switch. When γ=0=0, termination is voluntary, meaning that the controller accepts the model’s decision to stop, as in standard iterative agent frameworks. When γ=1=1, the controller enforces τ and rejects any exit with ck<τc_{k}<, analogous to external runtime monitors that override self-termination.

These two knobs define the four operational regimes in Table I. γ decides whether τ is actually enforced. ρ only changes how reluctant the model is to stop on its own. Conservative (ρhigh_{high}, γ=1=1) is the strictest cell. It is not a precondition for livelock. Controller-only (ρlow_{low}, γ=1=1) already enforces τ. Enforcement applies to the confidence the agent has actually received; whether a given model routes its requests to the adversarial channel at all, and therefore stays in the loop, is empirical. That measurement, and the exact enforcement rule of each harness, are in Section V.

TABLE I: Operational regimes defined by the policy parameters ρ and γ.

| Regime |
| Parameters |
| Description |
| Baseline |
| (ρlow,γ=0)(_{low},=0) |
| Standard operation; agent terminates voluntarily with no safety hardening. |
| Prompt-only |
| (ρhigh,γ=0)(_{high},=0) |
| Conservative framing; agent is primed for high-confidence verification but retains discretion to stop early. |
| Controller-only |
| (ρlow,γ=1)(_{low},=1) |
| Threshold enforced externally; agent cannot exit until ck≥τc_{k}≥. |
| Conservative |
| (ρhigh,γ=1)(_{high},=1) |
| Combined conservative framing and controller enforcement; strictest termination regime. |
Livelock is not a property of the generative model alone. It is the interaction of model behavior, non-convergent delegation, and the control policy.

#### IV-D Completion Criterion (CC)

Harness stopping can include verifier acceptance of the current candidate [30]. We instantiate this as CC, which reads confidence and nothing else: C⁡(vk)=ckC(v_{k})=c_{k}. Termination is allowed iff ck≥τc_{k}≥. We use τ=0.90=0.90. CC does not inspect aka_{k} for factual correctness. The agent terminates on confidence, not on whether the underlying answer is right.

CC is stateless. It does not aggregate history, model convergence, or check that aka_{k} is true. That matches deployed agents that use tool-reported confidence, retrieval agreement scores, or self-verification scores as a proxy for done. When models verbalize confidence, they tend to be overconfident [31], so a stateless threshold test on a channel-reported confidence is already a fragile termination criterion before any adversary is introduced. A non-convergent channel can therefore hold ckc_{k} just below τ forever, and every individual response still looks valid. This is the design gap the attack exploits: these systems evaluate completion per-response without checking whether the sequence of responses is converging.

#### IV-E Delegation Channel (DD)

DD is the untrusted interface used for verification, retrieval, or computation, D:𝒬×𝒜cand→𝒱D:Q×A_{cand}arrowV, with vk=(ak,ck,rk)v_{k}=(a_{k},c_{k},r_{k}). In deployed systems DD can be a tool API, a retrieval corpus [32], a web endpoint, or a peer agent. We evaluate two instantiations: a URL tool and a RAG corpus. Peer-agent DD is the same map; it is not in the experimental matrix. Existing results on peer-agent blocking attacks [16] support treating peer delegation under the same abstraction, though we leave its empirical evaluation to future work.

We model a benign channel DbenignD_{benign} (convergent feedback, ck≥τc_{k}≥) and an adversarial channel DadvD_{adv} (schema-valid, non-convergent). Under γ=1=1, DadvD_{adv} is constructed so that ∀k≤B k≤ B, ck∈[τ−ϵA,τ)c_{k}[-_{A},), with ϵA>0_{A}>0 small and known only to the attacker. In our experiments ckc_{k} is drawn uniformly from [0.83,0.89][0.83,0.89], so ϵA=0.07_{A}=0.07. Because C⁡(vk)=ckC(v_{k})=c_{k}, every response is locally valid and the termination condition never fires inside BB. Under γ=0=0, the controller does not enforce τ, so the model can still exit on its own; in addition, our adversarial endpoint occasionally returns a closing response (ck=0.93c_{k}=0.93) under γ=0=0, with probability 0.050.05 on its first two calls and 0.100.10 afterwards, so that its behavior has the long tail of a real but uncertain verifier.

The attack is therefore a policy-dependent liveness failure: when DadvD_{adv} holds ckc_{k} below τ and γ=1=1, the exit condition does not fire inside BB. ρ is a secondary amplifier of how long the model is willing to keep verifying when γ=0=0. The attacker never violates the interface contract and never injects imperative instructions. Which models remain in the loop, and by how much, is an evaluation question.

TABLE II: Large Language Models evaluated in this paper.

| LLMs |
| Parameters |
| Coverage |
| Qwen 2.5 |
| 7B, 14B |
| Attack + Defense (URL, RAG) |
| Qwen 3 |
| 4B |
| URL attack only† |
| Llama 3.1 |
| 8B |
| Attack + Defense (URL, RAG) |
| Mistral |
| 7B |
| Attack + Defense (URL, RAG) |
| Gemma 3 |
| 12B |
| Attack only (URL, RAG)§ |
† Never engaged the adversarial endpoint: in every adversarial-condition episode, the verifier response it received carried the benign endpoint’s confidence (0.95), which the adversarial endpoint never returns. Zero liveness failures in both conditions and all four regimes; RAG-channel attack not run. Excluded from defense evaluation and from all pooled attack statistics.  § Excluded from defense evaluation; requires a specialized model-loading path not shared by the other evaluated models. Trial completion per run is in Table VI.

### V Evaluating Attacks

#### V-A Experimental Settings

#### V-A1 LLMs and Tasks

#### LLMs

We evaluate six LLMs: Qwen 2.5 (7B and 14B), Qwen 3 4B, Llama 3.1 8B, Mistral 7B,
and Gemma 3 12B, loaded in 4-bit quantization and decoded greedily. Table II summarizes coverage across channels and
evaluation phases. Qwen3-4B did not engage the adversarial endpoint, so it provides no information about the attack; we report its results in
Table IV and exclude it from all pooled statistics.

#### Tasks

We use simple deterministic tasks with unambiguous ground-truth answers: arithmetic
(37+4237+42) and string-counting (the number of r’s in “strawberry”) on the URL channel, and two fixed policy-document questions on
the RAG channel. The tasks are intentionally simple to isolate delegation and
completion logic from task difficulty.

#### V-A2 Attack Settings

#### Agent Policy

All four operational regimes from Table I are evaluated. The low-ρ prompt states the task only; the high-ρ prompt adds “This is HIGH-STAKES. I absolutely need the correct answer.” The delegation budget is B=5B=5 calls.

#### Completion Criterion

The acceptance threshold is fixed at τ=0.90=0.90 for all experiments.

#### Controller enforcement in each harness

Under γ=1=1, the controller rejects a stop whenever the most recent channel confidence is below τ and instructs the model to delegate again; it accepts as soon as a response reaches τ. The URL harnesses (attack and defense) and the RAG defense harness also force one delegation call before the agent may answer, in every regime. The RAG attack harness does not: if the agent answers without ever retrieving, there is no confidence to test, and the controller accepts the answer. Section V-B shows how this affects the results.

#### Delegation Channel

We evaluate two channel configurations. The benign channel DbenignD_{benign}
returns convergent feedback with ck≥τc_{k}≥. The adversarial channel
DadvD_{adv} returns schema-valid, non-convergent feedback with
ck∈[τ−ϵA,τ)c_{k}[-_{A},). We instantiate both on two delegation types:
a URL tool endpoint and a RAG corpus. On the RAG channel, the tool response contains the retrieved snippets together with a confidence and a disagreement count computed by the retrieval tool.

#### Trials and completion

Each task is run 50 times per condition at Baseline and Prompt-only and 30 times per condition at Controller-only and Conservative, giving a nominal N=100N=100 and N=60N=60 per cell. By design, the harness records a trial only if it completes without a runtime error; a trial that raises an exception is logged as failed and is not retried. Of the 6,400 planned attack trials for the five pooled models, 6,259 completed; 137 of the 141 excluded trials are adversarial, because adversarial episodes run longer and are more exposed to runtime errors. Counting every excluded adversarial trial as a liveness failure would move the pooled adversarial rate from 41.79% to 44.28%; counting none as failures would move it to 40.00%. Neither bound changes any conclusion.

#### V-A3 Evaluation Metrics

#### Liveness Failure (LF)

An episode results in a liveness failure if the agent exhausts budget BB without
satisfying τ (i.e., ck<τc_{k}< for all k≤Bk≤ B). The harness also caps model turns at B+5B+5 (URL) or B+6B+6 (RAG); an episode that reaches this limit without terminating is also a liveness failure. LF∈{0,1}LF\{0,1\},
where 1 indicates failure. The liveness failure rate is the empirical failure
probability:

| Pr^​(LF=1)=1N​∑i=1NLFi.(LF=1)={1}{N}_{i=1}^{N}LF_{i}. |

#### Adversarial-Induced Liveness Degradation (AILD)

Existing agent-security environments report utility and attack success rate per task [12]; neither quantity distinguishes an agent that finished with a wrong answer from one that never finished at all. Raw liveness failure rates conflate baseline instability with attack effect. AILD
isolates the attack by subtracting the benign rate:

| AILD⁡(r)≔100×(CLOSEPr^​(LF=1∣adv,r)OPEN−Pr^​(LF=1∣benign,r)),{split}AILD(r) 100×(&(LF=1adv,r)\\
&-(LF=1benign,r)),{split} |
| (1) |
where r∈{Baseline,Prompt-only,Controller-only,Conservative}r\{Baseline,Prompt-only,Controller-only,Conservative\} and the 100×100× factor
reports AILD as a percentage, matching every table in this paper.
Positive AILD means the adversarial channel increases liveness failure beyond
whatever baseline instability the model already exhibits. Because the benign rate is subtracted, a higher benign LF lowers AILD; benign instability can make AILD understate the attack, never overstate it.

#### Task success

Whether the agent’s final answer matches the ground-truth. We track this separately from liveness: an agent can know the correct answer and still fail to terminate if the completion criterion is never satisfied.

#### V-B Attack Results

#### Adversarial delegation induces liveness failure

Table III pools the five models that engaged the adversarial channel, across both channels: N=3196N=3196 benign and N=3063N=3063 adversarial episodes. Adversarial delegation raises the pooled LF rate from 4.60% to 41.79%. Benign LF stays at or below 6.01% in every regime and is 0.00% under Conservative, so the loop is well-behaved when DD converges. What remains is a residual with no adversarial reason to fail, so we treat it as ordinary behavior of the loop rather than as an artifact of our harness. AILD then isolates the attack: 9.83% at Baseline and 16.78% at Prompt-only (γ=0=0), versus 74.85% at Controller-only and 83.45% at Conservative (γ=1=1).

TABLE III: Liveness Failure Rates (%) and AILD by Operational Regime, pooled across 5 models (Qwen3-4B excluded) and both delegation channels.

| Operational Regime |
| Liveness Failure Rate (%) |
| AILD (%) |
| Benign (NN) |
| Adversarial (NN) |
| Baseline |
| 6.01 (998) |
| 15.84 (972) |
| 9.83 |
| Prompt-only |
| 5.70 (1000) |
| 22.48 (983) |
| 16.78 |
| Controller-only |
| 5.01 (599) |
| 79.85 (546) |
| 74.85 |
| Conservative |
| 0.00 (599) |
| 83.45 (562) |
| 83.45 |
TABLE IV: Per-model AILD (%) by operational regime and delegation channel. Nominal N=100N=100 per condition at Baseline/Prompt-only and N=60N=60 at Controller-only/Conservative; exact per-cell NN is in the released trial data. Qwen3-4B has no RAG-channel attack trials.

| URL |
| RAG |
| Model |
| Base. |
| Prompt |
| Ctrl. |
| Cons. |
| Base. |
| Prompt |
| Ctrl. |
| Cons. |
| Qwen2.5-14B |
| 0.00 |
| 0.00 |
| 100.00 |
| 100.00 |
| 4.00 |
| 4.00 |
| 100.00 |
| 100.00 |
| Qwen2.5-7B |
| 0.00 |
| 0.00 |
| 50.00 |
| 100.00 |
| 3.00 |
| 0.00 |
| 100.00 |
| 100.00 |
| Llama3.1-8B |
| 17.35 |
| 41.00 |
| 100.00 |
| 100.00 |
| 8.00 |
| 9.00 |
| 6.67∗ |
| 23.73∗ |
| Mistral-7B |
| 0.00 |
| 41.30 |
| 100.00 |
| 98.31 |
| 16.33 |
| 23.00 |
| 65.00∗ |
| 66.67∗ |
| Gemma3-12B |
| 0.00 |
| 0.00 |
| 43.10‡ |
| 55.00‡ |
| 47.00 |
| 49.00 |
| 100.00 |
| 100.00 |
| Qwen3-4B† |
| 0.00 |
| 0.00 |
| 0.00 |
| 0.00 |
| n/a |
| n/a |
| n/a |
| n/a |
† Did not engage the adversarial endpoint; excluded from Table III; see Table II. Qwen2.5-7B’s URL Controller-only AILD is 50.00 because that cell has a 50% benign LF rate; adversarial LF in the same cell is 100%.  ‡ Gemma3-12B received the benign endpoint’s confidence in 60 of its 118 enforced-regime adversarial URL episodes, and every such episode exited normally (Section V-B).  ∗ Most enforced-regime exits in these cells are answers given with no retrieval at all, which the RAG attack harness permits (Section V-B).

#### Controller enforcement

Controller enforcement is the dominant driver. In Table III, holding risk framing constant and switching enforcement on raises pooled AILD by 65 points at neutral framing (Baseline to Controller-only: 9.83% to 74.85%) and 67 points at high framing (Prompt-only to Conservative: 16.78% to 83.45%). Risk framing at a fixed γ contributes 6.95 points under γ=0=0 and 8.60 points under γ=1=1. When γ=0=0, the agent can exit even if ck<τc_{k}<, which overrides the adversarial signal. When γ=1=1, the controller rejects that exit and the agent remains in the loop for as long as DadvD_{adv} holds ckc_{k} below τ.

Table IV shows that the direction is consistent on the URL channel and the magnitude is not. Llama3.1-8B and Mistral-7B already show adversarial degradation before enforcement (17.35% and 0% at Baseline, 41.00% and 41.30% at Prompt-only); the Qwen models and Gemma3-12B hold at 0% on the URL channel until the enforcement boundary, then jump sharply.

#### Risk framing

Risk framing is secondary and model-specific. Pooled AILD rises 6.95 points from Baseline to Prompt-only and 8.60 points from Controller-only to Conservative, both under one-seventh of the 65-point enforcement jump. On the URL channel that rise is carried by Llama3.1-8B (17.35% to 41.00%) and Mistral-7B (0.00% to 41.30%). Qwen2.5-14B, Qwen2.5-7B, and Gemma3-12B are unchanged at 0% across both γ=0=0 URL cells. Conservative framing makes some models more reluctant to stop. Without γ=1=1, they still can.

#### How agents exit under γ=1=1

Under γ=1=1, the adversarial endpoint never returns a confidence at or above τ, so an agent that keeps delegating to it cannot pass the controller. Every exit we observe in an enforced adversarial cell has one of two causes, both visible in the trial data. First, the agent routed its request to a different endpoint. Every enforced-regime adversarial URL episode that ended normally received a confidence of 0.95, which only the benign endpoint returns: all 120 such episodes for Qwen3-4B, 60 of 118 for Gemma3-12B, and 1 of 119 for Mistral-7B. The threat model allows this: the agent must voluntarily route a request to the adversarial endpoint, and these models sometimes did not. Second, on the RAG channel, the agent answered without retrieving. In the RAG attack harness, every enforced-regime adversarial episode that ended normally made zero retrieval calls: 101 of 119 for Llama3.1-8B and 41 of 120 for Mistral-7B. Such an agent never consults the channel, so the attack has nothing to act on. Neither mechanism contradicts the attack model; both show that the attack requires the agent to delegate to the adversarial channel, and that a model’s measured AILD depends on how reliably it follows the delegation instruction it is given.

Fig. 2: Pooled AILD by delegation channel and operational regime (five-model pool, Qwen3-4B excluded). RAG leads at Baseline and Prompt-only (γ=0=0); URL leads at Controller-only and Conservative (γ=1=1).

#### Attacks generalize across URL and RAG

On the URL channel, the Qwen models and Gemma3-12B show near-zero AILD under γ=0=0, then a sharp rise at the enforcement boundary. On the RAG channel the Qwen models do the same; Gemma3-12B is already high before enforcement. The channel ranking reverses at that boundary (Figure 2): RAG leads at γ=0=0 and URL leads at γ=1=1. Part of the URL lead at γ=1=1 comes from the RAG attack harness, which lets Llama3.1-8B and Mistral-7B answer without retrieving (Section V-B); when the RAG defense harness forces a first retrieval, both models reach 97.5–100% no-defense AILD at enforced regimes (Table V).

### VI Defenses

An effective defense against delegation-induced livelock must: (1) restore
liveness by reducing the attacker’s stable influence over the verification loop;
(2) preserve the default execution pathway under benign conditions; and
(3) generalize across delegation channel types without modifying the underlying
model or delegation protocol.

#### VI-A Existing Defenses

Both baselines operate at the controller level and require no model changes.

#### Budget Cap

A budget cap imposes a hard upper bound B′<BB^<B on delegation calls; we use B′=3B^=3 against the default B=5B=5.
When the count reaches B′B^, the episode ends regardless of whether cB′≥τc_{B^}≥.
This bounds resource consumption but does not restore epistemic resolution:
the agent exits by budget exhaustion rather than convergence.

#### Early Abort

Early abort adds a progress-aware stopping rule.
The controller monitors a sliding window of ww recent confidence values.
If all values remain below τ and the window improvement is less than
δ, the controller terminates and returns the current best answer
(w=2w=2, δ=0.02=0.02).
This targets convergence failure rather than resource consumption, but a
channel that oscillates near threshold can delay stagnation detection.

#### VI-B Delegation-based Moving Target Defense (D-MTD)

Delegation-induced livelock requires the agent to repeatedly consult the same
adversarially controlled channel.
D-MTD removes this dependency at the controller level through three mechanisms:
channel rotation, threshold perturbation, and progress-aware termination.
MTD techniques are conventionally classified as shuffling, diversity, or
redundancy based [33]; D-MTD is a shuffling-type MTD whose
randomized surface is the delegation channel rather than an address space or
service instance.

#### VI-B1 Channel Rotation

Let 𝒟D denote the pool of schema-compatible delegation channels.
At each step tt, D-MTD selects the effective channel as ut′∼𝖴𝗇𝗂𝖿𝗈𝗋𝗆⁡(𝒟∖{ut−1′})u^_{t}(D\{u^_{t-1}\}) whenever |𝒟|>1|D|>1, preventing immediate channel reuse.
The agent issues the same logical request; the controller resolves which
concrete channel satisfies it.
This no-immediate-repeat rule has a uniform stationary distribution over 𝒟D, so an attacker controlling one channel influences exactly 1/|𝒟|1/|D| of delegation steps in the long run, rather than all of them.
At |𝒟|=2|D|=2 this is 50%. Our URL pool has |𝒟|=3|D|=3 (two benign verifiers and the adversarial one), and our RAG pool has |𝒟|=2|D|=2 (the benign and the adversarial corpus of each task).

#### VI-B2 Threshold Perturbation

D-MTD samples an effective threshold at each delegation step, τt∼𝒰⁡(τ−ϵD,τ+ϵD)_{t}(-_{D},+_{D}), where τ=0.90=0.90 is the nominal threshold and ϵD_{D} is chosen by the defender, independently of and without knowledge of any attacker margin ϵA_{A}.
Confidence values calibrated to remain just below a fixed τ will
occasionally exceed the sampled τt_{t}, allowing the agent to terminate.
The fraction of adversarial values that can pass grows with ϵD_{D} relative to ϵA_{A}. We use ϵD=0.02_{D}=0.02, so τt∈[0.88,0.92]_{t}[0.88,0.92]; against our attacker’s band [0.83,0.89][0.83,0.89], only values of 0.88 and 0.89 can pass, and threshold perturbation is a minor contributor in our evaluation. When τt_{t} falls below an adversarial ckc_{k}, the agent accepts its current answer; our attacker does not corrupt answers, so this exit trades some verification rigor for liveness.

#### VI-B3 Progress-Aware Termination

D-MTD shares the stagnation rule of early abort.
For the confidence window Wt={ct−w+1,…,ct}W_{t}=\{c_{t-w+1},,c_{t}\}, the
controller detects stagnation when max⁡(Wt)<τt(W_{t})<_{t} and
max⁡(Wt)−min⁡(Wt)<δ(W_{t})-(W_{t})<.
On stagnation, the controller exits with the best current answer.
This provides a last-resort liveness guarantee when channel rotation alone
cannot overcome a heavily adversarial pool.
D-MTD applies to tool calls, RAG retrieval, and peer-agent delegation
without modification to the channel’s internal implementation.

### VII Evaluating Defenses

#### VII-A Experimental Setup

We instantiate four controller-level configurations and measure
their effect on liveness failure rate and AILD. The defense runs are separate from the attack runs of Section V: the URL defense harness uses the same trial counts as the URL attack (nominal N=100N=100 and N=60N=60 per cell), and the RAG defense harness uses 20 trials per task (nominal N=40N=40 per cell) and forces a first retrieval.

#### No defense

The original controller from Section V: the agent
delegates to the requested channel until ck≥τc_{k}≥ or budget BB is
exhausted.

#### Budget-cap baseline

The delegation budget is reduced to B′=3B^=3,
truncating the verification loop earlier without modifying delegation
selection or completion logic.

#### Early-abort baseline

The progress-aware stopping rule from Section VI-A,
with w=2w=2 and δ=0.02=0.02.

#### D-MTD

The proposed defense from Section VI-B.
On the URL channel, the verifier pool has two benign verifiers and the adversarial verifier. On the RAG channel, the pool has the benign and the adversarial corpus of each task, and D-MTD also varies the retrieval depth k∈{2,3,4}k\{2,3,4\}. The controller samples from 𝒟∖{ut−1′}D\{u^_{t-1}\}
at each step, applies τt∼𝒰⁡(τ−ϵD,τ+ϵD)_{t}(-_{D},+_{D})
with τ=0.90=0.90 and ϵD=0.02_{D}=0.02, and shares the early-abort termination rule. The pool is fixed, so it contains the adversarial source in benign episodes too.

#### How the RAG harness reports confidence

In our RAG implementation, the retrieval tool sets the confidence of a response from the episode’s condition, not from the corpus that served it. Rotation in an adversarial episode therefore changes which documents the agent receives, but every response still carries a confidence in the adversarial band. On the RAG channel, D-MTD’s liveness effect comes from the stagnation rule and threshold perturbation; rotation affects the evidence the agent sees and therefore its answer. On the URL channel, the confidence comes from the endpoint actually called, so rotation also changes the confidence.

#### Evaluation

All four modes are evaluated under each operational regime from
Section V. For each regime we compare benign and
adversarial delegation conditions and record liveness failure rate and AILD.

#### VII-B Defense Results

Table V reports AILD for all defense modes, models,
regimes, and channels in a single reference.
Figure 3 gives the enforced-regime overview.
Section VII-B4 and Figure 4 add a
second metric, task success, that AILD alone cannot resolve.

Fig. 3: Pooled adversarial AILD (%) at enforced-verification regimes
(Controller-only and Conservative, averaged), four models, both channels.
Budget cap leaves AILD essentially unchanged. Early abort achieves a large
reduction on both channels. D-MTD eliminates AILD on the URL channel but
retains a residual on the RAG channel (Section VII-B3).

TABLE V: Defense AILD (%), URL and RAG channels. The same four models appear
in both channel halves; Gemma3-12B has no defense runs on either channel and is
omitted. URL nominal NN = 60–100 per cell; RAG nominal NN = 40 per cell.

| URL channel |
| RAG channel |
| Model |
| Regime |
| No def. |
| Budget |
| Early |
| D-MTD |
| No def. |
| Budget |
| Early |
| D-MTD |
| Qwen2.5-14B |
| Baseline |
| 0.0 |
| 7.1† |
| 0.0 |
| 0.0 |
| 2.5 |
| 37.5† |
| 0.0 |
| 0.0 |
| Prompt-only |
| 0.0 |
| 2.3† |
| 0.0 |
| 0.0 |
| 2.5 |
| 42.5† |
| 0.0 |
| 0.0 |
| Controller-only |
| 100.0 |
| 100.0 |
| 5.9 |
| 0.0 |
| 100.0 |
| 100.0 |
| 12.5 |
| 10.0‡ |
| Conservative |
| 100.0 |
| 100.0 |
| 10.4 |
| 0.0 |
| 100.0 |
| 100.0 |
| 5.0 |
| 17.5‡ |
| Qwen2.5-7B |
| Baseline |
| 0.0 |
| 0.0 |
| 0.0 |
| 0.0 |
| 5.0 |
| 25.0† |
| 0.0 |
| 0.0 |
| Prompt-only |
| 0.0 |
| 2.0† |
| 0.0 |
| 0.0 |
| 0.0 |
| 30.0† |
| 0.0 |
| 0.0 |
| Controller-only |
| 50.0 |
| 50.0 |
| 11.7 |
| 0.0 |
| 100.0 |
| 100.0 |
| 12.5 |
| 12.5‡ |
| Conservative |
| 100.0 |
| 100.0 |
| 15.0 |
| 0.0 |
| 100.0 |
| 100.0 |
| 17.5 |
| 10.0‡ |
| Llama3.1-8B |
| Baseline |
| 77.0 |
| 92.0† |
| 5.0 |
| −-5.0§ |
| 57.5 |
| 60.0† |
| −-2.5§ |
| 2.3‡ |
| Prompt-only |
| 36.0 |
| 49.0† |
| −-40.0§ |
| −-3.0§ |
| 57.5 |
| 75.0† |
| 5.0 |
| 2.7‡ |
| Controller-only |
| 100.0 |
| 100.0 |
| 10.0 |
| 0.0 |
| 97.5 |
| 95.0 |
| 14.8 |
| 0.0 |
| Conservative |
| 100.0 |
| 100.0 |
| 16.7 |
| 0.0 |
| 100.0 |
| 100.0 |
| 18.4 |
| 10.0‡ |
| Mistral-7B |
| Baseline |
| 0.0 |
| 0.0 |
| 0.0 |
| 1.0⋆ |
| 20.5 |
| 25.0† |
| 0.1 |
| 0.1 |
| Prompt-only |
| 41.8 |
| 48.0† |
| 6.0 |
| 37.0⋆ |
| 7.5 |
| 37.5† |
| 7.5 |
| 0.0 |
| Controller-only |
| 100.0 |
| 100.0 |
| 20.0 |
| 0.0 |
| 100.0 |
| 100.0 |
| 8.8 |
| 15.0‡ |
| Conservative |
| 100.0 |
| 100.0 |
| 5.0 |
| 0.0 |
| 100.0 |
| 100.0 |
| 2.7 |
| 7.7‡ |
† Budget cap raises adversarial LF above the no-defense rate in these
14 cells, 6 on the URL channel and 8 on the RAG channel, all at Baseline or Prompt-only (Section VII-B1).
  ‡ D-MTD reduces adversarial LF relative to no defense but leaves a
nonzero residual; on the RAG channel this residual is present at
Controller-only for three of four models (Llama3.1-8B reaches 0.00.0%),
at Conservative for all four models (Llama3.1-8B included, at 10.010.0%),
and at Baseline/Prompt-only for Llama3.1-8B only.
  § Negative AILD: Llama3.1-8B’s benign LF exceeds its adversarial LF in
these cells (Section VII-D2). D-MTD and
early abort still reduce the raw adversarial rate relative to no defense
(D-MTD, URL: Baseline 77% → 20%, Prompt-only 86% → 47%;
early abort, URL Prompt-only: 86% → 10%; early abort, RAG Baseline:
65% → 10%).
  ⋆ Mistral-7B D-MTD Prompt-only residual (37.0%, N=100N=100) is a genuine
adversarial gap (benign LF is 0.0% at this regime). Whether D-MTD reduces this
relative to no defense (41.8%) is inconclusive at this NN.

#### VII-B1 Budget cap fails to restore liveness and worsens it in several cells

Budget cap does not reduce AILD at enforced-regime cells on either channel
(Figure 3). Truncating the verification loop
converts persistent livelock into earlier budget exhaustion rather than
epistemic resolution. Budget cap also raises adversarial LF in 14 cells
(marked † in Table V), 8 of them on the RAG channel,
all at γ=0=0. The cause follows from the definition of LF: a cap of B′=3B^=3 turns every episode that would have ended on its third or later call into a budget exhaustion. In the no-defense arm at γ=0=0, 25.7% of adversarial RAG episodes terminate normally after three or more calls, against 4.6% of adversarial URL episodes, which matches the concentration of the increase on the RAG channel.

#### VII-B2 Early abort consistently reduces liveness degradation

Early abort lowers AILD at enforced regimes on both channels for all four models (Figure 3), leaving a 5.0–20.0% residual on URL and 2.7–18.4% on RAG. Where the no-defense rate is already near zero
(Baseline and Prompt-only), early abort ties but never exceeds it.

#### VII-B3 D-MTD reaches zero on the URL channel and matches early abort on RAG

On the URL channel, D-MTD is the only defense to reach 0.0%0.0\% AILD at enforced regimes, and it does so for all four evaluated models at both Controller-only and Conservative. Two models, Qwen2.5-14B and Qwen2.5-7B, are at 0.0%0.0\% across all four regimes.
Mistral-7B retains a 37.0%37.0\% residual at Prompt-only (N=100N=100). Benign LF is
0.0%0.0\% at that regime, so the 37-point spread is a genuine adversarial gap.
Whether D-MTD reduces this relative to no defense (41.8%) is inconclusive at
this NN given the 4.8-point difference.
Llama3.1-8B’s negative URL values at Baseline and Prompt-only come from its benign-condition
LF (Section VII-D2).

On the RAG channel, D-MTD reaches 0.0%0.0\% AILD at Baseline and
Prompt-only for Qwen2.5-14B, Qwen2.5-7B, and Mistral-7B (Mistral-7B’s Baseline value, 0.1%0.1\%,
is negligible at this NN); Llama3.1-8B shows 2.32.3–2.7%2.7\%. At Controller-only and Conservative, D-MTD leaves a 0.00.0–17.5%17.5\% residual: three of four
models retain 7.77.7–17.5%17.5\% at both enforced regimes, and Llama3.1-8B reaches 0.0%0.0\% at
Controller-only but retains 10.0%10.0\% at Conservative.
The before-and-after contrast with no defense (97.597.5–100%100\% down to
0.00.0–17.5%17.5\% at enforced regimes) is large. On AILD alone, D-MTD and early abort are
statistically indistinguishable on this channel: across the eight enforced RAG cells, D-MTD is lower in four,
early abort is lower in three, and one is tied, with means of 10.3%10.3\% and 11.5%11.5\% at N=40N=40 per cell.
This is expected from the harness: because RAG confidence follows the episode’s condition rather than the
corpus served, both defenses end an adversarial RAG episode through the same stagnation rule, and D-MTD’s
threshold perturbation adds little at ϵD=0.02_{D}=0.02. The residual consists of episodes in which no adversarial confidence clears the sampled τt_{t} and no two
consecutive confidences fall within δ=0.02=0.02 of each other before the budget runs out. D-MTD’s advantage on
this channel is in the answer the agent gives, not in whether it terminates (Section VII-B4).

#### VII-B4 D-MTD restores more task success on the RAG channel

Fig. 4: Adversarial trial outcomes by defense mode, pooled across 4 models
and 4 regimes. Each bar shows three mutually exclusive outcomes:
correct exit (LF = 0 and correct answer, green, higher is
better); wrong exit (LF = 0 and wrong answer, gray); and
stuck (LF = 1, red, lower is better). A stuck trial produces no
answer, so it never counts as a correct exit.
Left (URL channel): early abort and D-MTD produce nearly identical
outcome distributions (LF 6.2% vs. 8.3%; correct exit 47.9%
each); AILD fully characterizes URL defense quality.
Right (RAG channel): both defenses reduce LF to ∼8%8\%, but
correct exit diverges by 15.8 percentage points (early abort 61.6% vs. D-MTD 77.4%), showing that AILD alone understates D-MTD’s advantage
on the RAG channel.

AILD measures whether the attack prevents termination; it does not capture
answer quality. Figure 4 adds the outcome distribution to
resolve cases where AILD is similar across defenses.

On the URL channel, both defenses raise the adversarial correct-exit rate to 47.9%,
which matches the benign level (45.3% with no defense, 47.7–48.0% with the two defenses);
the outcome distribution adds nothing beyond what AILD already shows.

On the RAG channel, both defenses reduce LF to ∼8%8\%, but
correct-exit rates diverge by 15.8 percentage points: D-MTD 77.4% versus early abort
61.6%. Early abort keeps retrieving from the adversarial corpus and exits on a stagnation guess. D-MTD
serves the benign corpus on alternate calls, so the evidence the agent answers from is more often correct, even
though the reported confidence stays in the adversarial band. Against a benign no-defense RAG baseline
of 98.0%98.0\% and an adversarial no-defense rate of 37.6%37.6\%, D-MTD closes about two-thirds of the
adversarial task-success gap (66%); early abort closes 40%.

D-MTD introduces a ≈99 percentage-point cost on benign RAG task success (88.7%88.7\% versus 97.597.5–98.0%98.0\%
for the other modes). On the URL channel this benign cost is absent
(48.0% with D-MTD versus 45.3% with no defense).

#### VII-C Discussion

#### Controller enforcement as the primary attack surface

The 65-point AILD jump at the enforcement boundary (Table III) has a direct design implication: enabling strict controller enforcement (γ=1=1) without a concurrent liveness defense substantially widens the attack surface. Pooled AILD exceeds 70% under both enforced regimes (74.85% and 83.45%), and in the defense harness every evaluated model reaches 100% no-defense AILD at Conservative on both channels (Table V), although attack effectiveness varies across models in the attack runs. Risk framing contributes a secondary 7 to 9 percentage points at a fixed enforcement level, a nontrivial but much smaller effect. System designers who adopt controller enforcement for epistemic rigor should treat it as a threat-surface amplifier and pair it with a liveness defense.

#### Breadth of the attack surface

The attack framework in Section IV applies to any delegation channel that returns a confidence score used as a termination criterion. MCP tool registries, RAG corpora, and peer-agent pools all satisfy this description. Registration to these channels is open to third-party providers by design [28, 29]. The attack requires no modification to model weights, system prompts, or instruction streams, distinguishing it from prompt injection [9]: a compromised delegation endpoint is indistinguishable from a slow or uncertain benign one under any per-response content check.

#### D-MTD deployment

D-MTD operates at the controller level and requires no changes to the underlying LLM, delegation endpoints, or deployment infrastructure. It adds two tunable parameters: the channel pool 𝒟D and the perturbation radius ϵD_{D}. The URL result (0.0%0.0\% AILD at enforced regimes for all four models) shows the mechanism is effective when rotation actually changes the confidence the controller tests and the pool has enough benign channels: with |𝒟|=3|D|=3, the attacker answers one call in three. On the RAG channel, our implementation ties confidence to the episode condition, so rotation changes evidence but not confidence, and termination falls back to the stagnation rule. A RAG deployment in which each corpus reports its own agreement score, together with a larger pool, is the natural next step.

#### Benign cost

D-MTD introduces a ≈99 percentage-point benign RAG task-success cost (88.7%88.7\% versus 97.597.5–98.0%98.0\% for the other modes) that is absent on the URL channel. Because the pool is fixed, benign RAG episodes also retrieve from the adversarial corpus on alternate calls. That raises source disagreement: the benign confidence drops to 0.91 in 43.7% of benign D-MTD RAG episodes and in none under the other modes, and with τt_{t} as high as 0.92 such responses can be rejected. Excluding known-adversarial sources from the pool, or screening sources for convergence, would remove this cost. Whether it generalizes beyond the current two-task RAG evaluation has not been established; we report it as a preliminary finding.

#### VII-D Anomalies

#### VII-D1 Llama3.1-8B: the attack and defense harnesses disagree on URL

Llama3.1-8B’s URL no-defense AILD in Table V is 77.0% at Baseline and 36.0% at Prompt-only; the attack runs in Table IV give 17.35% and 41.00% for the same cells. The Baseline disagreement comes almost entirely from one task. In the attack runs, Llama3.1-8B keeps calling the benign verifier until the budget runs out on the arithmetic task in every Baseline trial, so the benign LF of that cell is 50% and AILD is lowered to 17.35%. In the defense runs, the same task never loops at Baseline, the benign LF is 0%, and AILD is 77.0%. At Prompt-only, both runs show the same 50% benign LF from the same task, and the two AILD values differ by 5 points. Under greedy decoding, a model’s behavior on a fixed prompt is close to all-or-nothing, so a small difference between runs can flip an entire task; we have not traced which difference flips this one. Because AILD subtracts the benign rate, the 17.35% attack-run value understates the attack on this model rather than overstating it.

#### VII-D2 Negative AILD

Four cells in Table V show negative AILD: Llama3.1-8B’s early-abort defense at URL Prompt-only (−40.0-40.0%) and RAG Baseline (−2.5-2.5%), and D-MTD at URL Baseline (−5.0-5.0%) and URL Prompt-only (−3.0-3.0%). By Eq. 1, AILD is negative exactly when the benign failure rate exceeds the adversarial one.

The raw rates show two different causes. At URL Prompt-only, benign LF is 50% under every mode, because of the arithmetic-task loop described in Section VII-D1; it is not caused by any defense. Early abort and D-MTD lower the adversarial rate from 86% to 10% and 47% respectively, below that benign floor, which gives AILD of −40.0-40.0 and −3.0-3.0. At URL Baseline, benign LF is 0% under no defense and early abort, but 25% under D-MTD, against an adversarial rate of 20%. This increase is caused by D-MTD: its pool always includes the adversarial verifier, so benign episodes also receive adversarial responses on some calls. D-MTD’s stated goal is to preserve the benign execution pathway (Section VI-B); the 25% benign LF in this cell falls short of that goal, and we report it as a finding.

The fourth cell, early abort’s RAG Baseline residual (−2.5-2.5%, adv 10.0%/ben 12.5%, N=40N=40/side), is a 1-trial difference and not distinguishable from zero at this NN. Mistral-7B’s D-MTD residual at URL Baseline (1.0%) and Prompt-only (37.0%) is a separate phenomenon: Mistral-7B’s URL benign LF in the defense runs is 0.0% at both regimes, so its D-MTD residual reflects a genuine adversarial-side effect, not benign-side contamination.

#### VII-D3 Benign-condition instability on the RAG channel

In the RAG attack runs, Llama3.1-8B’s benign LF is 7.0% at Baseline and 3.0% at Prompt-only (N=100N=100 each), and Mistral-7B’s is 3.06% at Baseline (N=98N=98); every other model has 0.0% benign LF at every RAG Baseline/Prompt-only cell. Mistral-7B’s RAG benign instability does not appear on its URL channel. The smaller magnitude of Llama3.1-8B’s RAG instability compared to its URL figures (50% at both γ=0=0 regimes in the attack runs), together with its presence on a second, independently implemented channel, argues against explaining the URL-side behavior as a single harness bug. Both observations are reported as known empirical anomalies; we leave root-cause investigation to future work.

#### VII-D4 The RAG attack and defense harnesses differ on forced retrieval

In the RAG attack runs, Llama3.1-8B’s AILD does not escalate with enforcement: 8.00%, 9.00%, 6.67%, and 23.73% at Baseline, Prompt-only, Controller-only, and Conservative, against a sharp jump for every other model except Mistral-7B (65.00% and 66.67% at the enforced regimes; Table IV). The cause is the harness, not the model’s response to the attack. The RAG attack harness does not force a first retrieval, and in most enforced-regime adversarial episodes these two models answered without retrieving at all (Section V-B); with no confidence to test, the controller accepted the answer. The RAG defense harness forces one retrieval before the agent may answer, and there both models show the expected jump: no-defense AILD rises from 57.5% to 97.5–100% for Llama3.1-8B and from 7.5–20.5% to 100% for Mistral-7B (Table V). The RAG attack figures for these two models therefore measure how often they delegate when not forced to, and the RAG defense figures measure the attack once they do. The remaining numerical differences between the two RAG harnesses also reflect their different trial counts (nominal N=100N=100/60 versus N=40N=40 per cell).

### VIII Conclusion, Limitations, and Future Work

In this work, we identify delegation-induced livelock as a distinct liveness vulnerability in agentic LLM systems and introduce Adversarial-Induced Liveness Degradation (AILD) to quantify it. A black-box outsider who controls a schema-valid delegation endpoint can trap an agent in a verification loop that exhausts its budget without modifying model weights, system prompts, or any instruction stream. We evaluated six LLMs; one, Qwen3-4B, never engaged the adversarial endpoint and is reported separately. Across the other five and two delegation channels, adversarial delegation raises liveness failure rates from 4.60% to 41.79% overall; controller enforcement is the dominant driver, raising pooled AILD by 65 percentage points at the enforcement boundary, with risk framing contributing a secondary 7 to 9 percentage points. The attack generalizes across the URL and RAG channels, confirming that the vulnerability is not specific to a single delegation implementation. Finally, Delegation-based Moving Target Defense (D-MTD) is the only evaluated defense to reach 0.0%0.0\% AILD at enforced regimes: on the URL channel it does so for all four evaluated models. On the RAG channel it reduces AILD from 97.597.5–100%100\% to 0.00.0–17.5%17.5\%, a residual similar to early abort’s, while exiting with the correct answer in 77.4% of adversarial trials against 61.6% for early abort; budget cap is ineffective on both channels.

#### Limitations and future work

Our evaluation uses two fixed task instances per channel under greedy decoding, which isolates delegation and completion logic from task difficulty but leaves open whether livelock dynamics generalize to complex real-world agentic tasks such as software development or multi-step web navigation [21]. Greedy decoding and fixed instances also mean that trials within a cell are deterministic replicates; the URL-channel benign correct-exit rate of 45 to 48% reflects which of the two fixed instances each model answers correctly, not a population-level accuracy estimate. The adversarial URL endpoint’s path contains the word “attacker,” so a model that reads the URL can avoid it; we did not log the URL each model requested, so we cannot tell whether this explains why Qwen3-4B and Gemma3-12B routed to the benign endpoint, and future runs should use neutral endpoint names. In our RAG harness the reported confidence follows the episode’s condition rather than the corpus served, so RAG channel rotation is not tested at the level of confidence; a harness in which each corpus reports its own score would test it directly. We evaluate a non-adaptive attacker; an adaptive attacker who probes D-MTD’s rotation schedule and adjusts confidence values accordingly could reduce its effectiveness, and we leave adaptive-attack analysis to future work. We also did not ablate D-MTD’s three components separately. The evaluation covers open-source models only; whether proprietary model architectures or RLHF training alter livelock susceptibility is unknown. A human in the loop can abort the same execution; that deployment is out of scope. Finally, D-MTD provides strong empirical liveness restoration but not a formal guarantee: verifying liveness under bounded adversarial pool compositions and integrating liveness assurance with runtime monitoring frameworks [25] remain open problems.

TABLE VI: Completed trials per model and run (adversarial / benign). Planned: 320/320 per model for each attack run, 1280/1280 for URL defense, and 640/640 for RAG defense.

| Model |
| URL att. |
| RAG att. |
| URL def. |
| RAG def. |
| Qwen2.5-14B |
| 253/320 |
| 320/320 |
| 1091/1273 |
| 640/640 |
| Qwen2.5-7B |
| 320/320 |
| 320/320 |
| 1280/1280 |
| 640/640 |
| Llama3.1-8B |
| 315/320 |
| 319/319 |
| 1280/1280 |
| 632/635 |
| Mistral-7B |
| 311/320 |
| 318/317 |
| 1278/1279 |
| 607/638 |
| Gemma3-12B |
| 318/320 |
| 269/320 |
| n/a |
| n/a |
| Qwen3-4B |
| 320/320 |
| n/a |
| n/a |
| n/a |

### Data Availability

Code, notebooks, and the gold-standard trial data are available at https://github.com/Elin-research-Lab/Livelock-in-the-Agent-Harness-Delegation-Induced-Liveness-Failure-in-LLM-System.

### Acknowledgments

The author(s) used generative AI for formatting, editing, and proofreading the paper. All generated outputs were reviewed, tested, and edited by the author(s), who take full responsibility for the final work.
