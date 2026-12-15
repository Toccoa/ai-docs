# 原文存档｜Reliability Must Be a Protocol-Level Requirement of the Agentic Web

> 来源：arXiv:2612.16953v1（cs.AI）　｜　日期：2026-12-10
> 原文链接：https://arxiv.org/abs/2612.16953
> 说明：本文件为原文存档（arXiv HTML 清洗后的纯文本，止于 References 之前），供与中文译文对照。

---

Reliability is a core but currently unsatisfied requirement of the Agentic Web, the emerging ecosystem of LLM-powered agents coordinating via standardized APIs such as MCP and A2A. Prevailing agent communication protocols adopt stateless, request-response interaction models that cannot prevent false commitments: cases where an agent confidently commits an incorrect answer after receiving a semantically corrupted tool response that passes transport-layer validation intact. Because such corruption is invisible to the protocol, output verification is required independently of model intelligence. To examine whether a session-layer design can address this gap, we implement the Agent Contract Protocol (ACP), a proof-of-concept protocol built on three primitives: persistent context handles, structured error signaling, and deterministic task bounds. We evaluate ACP against MCP across four published benchmarks—APPS (code generation), InterCode-Spider (multi-turn SQL), SWE-bench Verified (software engineering), and TravelPlanner (constrained planning)—under controlled semantic noise injection at the tool-output level. Across all benchmarks and noise levels (
ε
∈
{

}
\varepsilon\in\{0.0\text{--}0.6\}
), ACP achieves an FCR of 0.000: no committed output fails the execution oracle. MCP, lacking protocol-level verification, achieves FCR of 0.27–1.00 depending on task difficulty, even at zero injected noise. These results hold across three model families—OpenAI (GPT-4o-mini), Anthropic (Claude Haiku 4.5), and Google (Gemini 2.5 Flash)—confirming that the reliability gap is structural, not capability-dependent. More capable models achieve higher task completion rates under ACP, demonstrating that the protocol channels capability rather than suppressing it.

Preprint

1 Introduction
Contemporary workflows have shifted from large language model (LLM) single-shot inference to Multi-Agent Systems (MAS), coordinated via stateless, discovery-based protocols. Protocols like the Model Context Protocol (MCP) (Hou et al., 2025) and Agent-to-Agent (A2A) (Google, 2024) work by publishing capabilities and exchanging single-shot requests, treating agent calls independently with no protocol-level guarantees and memory.
These protocols, where agents publish capabilities and exchange single-shot requests (exemplified by the Model Context Protocol (MCP) (Hou et al., 2025) and Google’s Agent-to-Agent (A2A) (Google, 2024)), treat each agent call as an independent transaction with no protocol-level memory of prior steps.
This paper demonstrates that stateless protocols embed a structural reliability gap into agentic pipelines, making it imperative to treat reliability as a protocol requirement rather than an intrinsic model property. Lacking session-aware state, standard request-response protocols are blind to semantic noise, rendering them unable to prevent false commitments—cases where an agent accepts a corrupted tool response and executes an irreversible, erroneous generation. We define a false commitment as a session where the protocol accepts and commits an agent’s output despite its failure to pass an execution-level oracle. This failure mode is distinct from transport errors or schema validation failures, arising when a tool response is syntactically valid and passes schema checks but is semantically wrong with respect to the task. Under a stateless protocol, the agent receives the corrupted tool response, incorporates it into its answer, and commits; the protocol has no mechanism to intercept the output before commitment. This failure mode persists regardless of model capability, because the corruption passes transport-layer validation intact and is invisible to the protocol.
The Agentic Web.
We define the Agentic Web as a multi-domain distributed system in which the primary unit of exchange is not data but delegated intent: autonomous agents coordinating, negotiating, and executing tasks on behalf of users and other agents across organizational boundaries. Unlike the “Web of Documents” (resource retrieval) or the microservice web (idempotent API calls), the Agentic Web is characterized by long-lived, stateful, cross-agent interactions where correctness emerges from iterative refinement rather than single-request semantics.
A common response is that multi-turn LLM systems already maintain context through accumulated chat history, making them effectively stateful at the application level. This conflates two distinct notions of state. Application-level context, maintained in a prompt window, records what has been said; it does not enforce what the protocol will accept as a valid committed output. A model can reason from history but cannot retroactively intercept a semantically wrong tool result that the protocol has already passed through. Protocol-level session state provides verification at the interaction boundary, independently of what the model knows or reasons about.
A second response is that as models become more capable, they will eventually self-correct without protocol changes. This does not resolve the structural problem: a tool response that is syntactically valid but semantically wrong is invisible to the model at commit time unless the protocol enforces an execution oracle. Intelligence can improve the quality of outputs a model generates; it cannot inspect and reject corrupted inputs from external tools that the protocol treats as valid. These are categorically different failure modes.
To make this argument concrete, we implement the Agent Contract Protocol (ACP), a proof-of-concept session layer, and evaluate it against MCP across benchmark scenarios. ACP is not the contribution of this paper; it is a vehicle for showing that a session-layer design can eliminate false commitments where a stateless protocol cannot.
Our results demonstrate that reliability, not just communication, is the fundamental systems requirement for multi-agent systems and multi-step agent workflows. Agent interaction must be modeled as a stateful, session-oriented process with protocol-level guarantees for continuity, error recovery, and transactional integrity. We use ACP as a concrete example to illustrate this design principle; the central claim is broader: without a dedicated session layer, agentic systems will remain brittle regardless of orchestration or prompting strategies.
Throughout, we use reliability to mean the protocol-level guarantee that a multi-step agent task either completes correctly or fails in a recoverable, well-defined manner. Robustness, by contrast, refers to a system’s behavior under stress; reliability is one property a robust system exhibits.
2 Related Work
Recent work on LLM-based multi-agent systems has focused on orchestration frameworks and strategies for coordinating agent interaction. Systems such as AutoGen (Wu et al., 2023), OpenAI Swarm (OpenAI, 2024), and the A2A protocol (Google, 2024) enable agents to delegate tasks and exchange structured messages, typically over stateless transports.
Effective LLM agents require structured interaction over multiple reasoning and action steps rather than single-shot inference. ReAct (Yao et al., 2023) shows that interleaving reasoning and acting enables agents to decompose tasks into sequential tool calls, implicitly introducing stateful execution traces rather than isolated responses.
Surveys of LLM multi-agent systems treat communication and coordination as central challenges but largely assume request-response patterns inherited from microservice architectures (Guo et al., 2024). Empirical studies show that these systems remain fragile: multi-agent frameworks exhibit failure modes including misaligned task interpretation, premature termination, and tool-call errors, often achieving only marginal improvements over single-agent baselines (Cemri et al., 2025). Current agent frameworks lack mechanisms for preserving execution context or recovering from intermediate failures. Toolformer (Schick et al., 2023) shows that models can learn to invoke external tools but also exposes how brittle tool usage is without explicit supervision or recovery mechanisms.
Recent work also explores richer communication channels between agents, including latent-space or hybrid symbolic-latent protocols that transmit internal model states rather than plain text (Du et al., 2025; Tang et al., 2025). These approaches improve bandwidth and reduce ambiguity but do not address reliability at the protocol level and rely on a rigid set of model assumptions.
Other work has examined long-term conversational memory and tool-use robustness, showing that LLMs struggle to maintain consistent state across long trajectories and frequently fail silently when tool calls break (Huang et al., 2025; Wang et al., 2025; Maharana et al., 2024; Valmeekam et al., 2023). Benchmarks of tool-use and failure recovery show that prompt-based context reconstruction is insufficient for ensuring correctness over multi-step workflows (Vuddanti et al., 2025; Kokane et al., 2024). Studies of faithful tool use show that agents often hallucinate successful actions or misuse APIs without explicit validation (Qin et al., 2024). Taken together, this work establishes that agentic systems fail in ways that prompt engineering and model scaling do not address. The missing piece is not a smarter model but a protocol that enforces correctness at the interaction boundary, independently of the model’s internal reasoning.
2.1 Reliability in Multi-Agent LLM Systems
The core arguments of this paper concern protocol design, but the implications bear directly on NLP research priorities. We identify four reasons why reliable agentic protocols are a language technology problem, not solely an engineering one.
Evaluation gap. Most agent benchmarks, including AgentBench (Liu et al., 2023), GAIA, and WebArena, score single-trajectory task completion. They do not measure recovery from failure mid-trajectory. This opens a new evaluation axis: how well does a system detect, signal, and recover from mid-task failures?
Capability vs. infrastructure confound. When a multi-agent system fails, current methodology cannot distinguish “the model lacks capability” from “the protocol discarded the state needed to recover.” Without protocol-level guarantees, every model evaluation conflates these two causes.
Learning objectives. Once protocol-level state and structured error signals exist, agents can be trained on recovery trajectories, sequences in which a failure is detected, diagnosed, and corrected within a session. This training regime is invisible under stateless protocols because the state needed to construct recovery examples does not survive failures.
Reproducibility. Stateful protocols make agent execution traces reproducible across runs in ways stateless logs cannot, since the session state provides an auditable record of what each party committed and when. This addresses a known reproducibility problem in agent-systems research (Cemri et al., 2025).
3 Methodology
3.1 Problem: False Commitments in Stateless Protocols
Current agentic protocols (MCP, A2A) treat agents as enhanced microservices exchanging idempotent, fire-and-forget requests. This conflates resource state (what microservices manage) with reasoning state (the evolving intent, partial commitments, and refinement history that determine whether a multi-turn task converges). We identify three structural limitations.
Application-level context is not protocol-level state.
Multi-turn LLM systems accumulate chat history in the prompt, providing de facto statefulness. However, application-level context records interaction history for the model to reason from; it does not enforce what the protocol accepts as a valid committed output. When a tool returns a syntactically valid but semantically incorrect result, the chat history records the exchange faithfully while nothing in the protocol catches the false commitment. Application-level state is also fragile (lost on crash), unstandardized (every framework stores it differently), and invisible across organizational boundaries. Protocol-level state, tracked via explicit session handles and maintained across multi-turn interactions, shifts reliability guarantees from individual model capabilities to the broader system architecture.
Model capability does not eliminate false commitments.
A more capable model receiving a corrupted tool response will produce a more coherent but equally wrong answer, because the corruption is in the input, not the reasoning. Three failure classes persist regardless of capability: (1) irreversible external actions—a model cannot roll back a database write or retract a dispatched order; (2) distributed coordination—when agent A fails mid-task, agent B cannot reconstruct the recovery path from A’s last output alone; (3) verification—delegating output verification to the model that produced the output is circular. Our cross-model results (§4) confirm this empirically: MCP’s FCR is 0.27–0.47 across all three model families at
ε
=
\varepsilon=0.4
, regardless of capability.
Statelessness breaks transactional integrity.
In multi-step workflows, a user intent requires a sequence of interdependent actions. A stateless protocol views each step as an isolated event; if the workflow is interrupted mid-sequence, the system is left in an inconsistent state with no mechanism for rollback or resume. A session layer binds these steps into a single transaction with protocol-enforced recovery.
3.2 Design Principles for Reliable Agentic Protocols
Given the structural limitations identified in §3.1, any viable session-layer solution, regardless of implementation, must satisfy the following properties. We use ACP as a running illustration, but the principles are protocol-agnostic. Although our running examples use a client-server framing for clarity, the principles apply equally to peer-to-peer agent topologies; the session abstraction is symmetric.
Principle 1: Persistent Context Handles.
Any session-layer solution must make shared state explicit and addressable at the protocol level. Application-level context windows are insufficient because they are local to the agent and not shared across the protocol boundary. The protocol must establish a session identifier during a handshake phase, a shared handle allowing both parties to reference a consistent, externalized execution context that includes schema definitions, contract terms, and interaction history relevant to verification. TCP preserves the byte stream; it does not preserve which subgoal an agent was pursuing when the connection dropped. Persistent context handles fill this gap. ACP implements this via a HELLO handshake establishing a SessionID. If the connection drops, the agent reconnects and resumes from the last protocol-managed checkpoint rather than restarting from scratch.
Principle 2: Structured Error Signaling.
A session layer must distinguish transport failures from semantic failures and must communicate the latter in a form that enables in-session correction rather than workflow restart. The protocol must define a structured, machine-interpretable error primitive that includes failure type and corrective context. Generic HTTP status codes (IANA, 2025) are insufficient because they carry no semantic information about what the agent should do next. ACP returns an ERROR_OBJECT within the active session when output verification fails. The agent receives typed failure metadata (e.g., SchemaMismatch, OracleFail) and generates a corrected response within the same session context.
Principle 3: Deterministic Task Bounds.
To safeguard agentic workflows against irreversible side effects, the communication protocol must establish explicit boundaries for verifying execution correctness prior to output commitment. This mechanism secures the external caller-responder interface without restricting the agent’s internal reasoning traces or local API usage. This design acknowledges that while traditional two-phase commits enforce atomic data transitions, they cannot safeguard the semantic integrity of a multi-turn reasoning trajectory. Deterministic task bounds bridge this gap by applying transactional safety to agentic inference. Operationally, ACP monitors sessions between BEGIN_TASK and END_TASK, routes oracle-failed outputs into structured error feedback loops, and releases a response only upon verified success.
Interoperability with Existing Frameworks.
The session-layer principles above are not intended to replace existing agent frameworks but to provide a standardized layer those frameworks can adopt. ACP-style stateful session management is deployable as a thin proxy around stateless MCP or A2A endpoints, incrementally introducing reliability guarantees without requiring protocol replacement. To make the architectural principles concrete, Appendix C describes one possible realization based on a Central Contract Store and a contract-negotiation lifecycle.
3.3 Experimental Setup
Datasets.
We evaluate on four published benchmarks spanning distinct task domains:
•	• APPS (Hendrycks et al., 2021): competitive programming problems with unit-test oracles (introductory, interview, and competition difficulty tiers).

•	• InterCode-Spider (Yang et al., 2023): multi-turn text-to-SQL over the Spider corpus (Yu et al., 2018), where the agent iteratively refines SQL queries against a live database with execution feedback.

•	• SWE-bench Verified (Jimenez et al., 2024): real-world GitHub issue resolution requiring multi-file code patches verified by repository-specific test suites.

•	• TravelPlanner (Xie et al., 2024): constrained multi-phase travel planning requiring satisfaction of hard constraints (budget, time windows, transportation availability) verified by a constraint checker.

Noise injection methodology.
We inject semantic corruption at the tool-output level: after the responding agent produces an output but before the requesting agent (or MCP’s validator) evaluates it, a noise injector may corrupt the output with probability
ε
∈
{
}
\varepsilon\in\{0.0,0.2,0.4,0.6\}
. Semantic corruption produces structurally valid outputs with plausible but incorrect content: off-by-one errors and negated boolean returns in code, flipped comparison operators and wrong aggregations in SQL, and swapped constraint orderings in planning tasks. Crucially, this corruption passes MCP’s structural validation (field-presence checks) but fails ACP’s execution oracle (unit tests, SQL execution, constraint satisfaction). The noise injector fires at most once per session (per-session cap), ensuring both protocols face the same number of corruption events regardless of how many internal retries each performs. Seed determinism is enforced via
seed
=
+
trial
+
hash

scenario
\text{seed}=42+\text{trial}+\text{hash}(\text{scenario})
Execution Oracles.
We evaluate behavioral correctness using protocol-agnostic execution oracles acting as deterministic developer-written test suites (what correct output looks like, not how to generate it). These oracles serve a dual role: as ACP’s runtime verifier before output commitment, and as a symmetric post-hoc evaluator for both protocols:
•	• APPS & SWE-bench: Compiles and executes code against unit tests.

•	• InterCode-Spider: Executes queries on live databases, verifying output row set-intersection against ground-truth tables (allowing semantic equivalence).

•	• TravelPlanner: Checks programmatic hard-constraint satisfaction (e.g., budget, feasibility) independent of plan structure.

Fairness invariants.
Both protocols receive identical corrupted inputs from the same noise injector instance per trial. Both use the same underlying model with the same prompt templates and temperature settings. The same oracle evaluates both protocols’ outputs. The only difference is whether the protocol invokes the oracle before commitment (ACP) or whether we apply it post hoc for measurement only (MCP).
Models.
We evaluate across three model families spanning distinct capability tiers and providers: gpt-4o-mini (OpenAI), claude-haiku-4-5 (Anthropic), and gemini-2.5-flash (Google). This cross-provider design tests whether ACP’s guarantees are model-invariant or depend on provider-specific behaviors.
Metrics.
We report four metrics:
•	• FCR (False Commitment Rate): fraction of committed outputs that fail the execution oracle, i.e., FP
/
FP
+
TP

\text{FP}/(\text{FP}+\text{TP})

. Here TP = correct commit, FP = false commit, TN = correct abort, FN = incorrect abort. This is the primary reliability metric.

•	• TCR (Total Correct Rate): fraction of all sessions that produce a correct committed output, i.e., TP
/
N

\text{TP}/N

•	• Commit Rate: fraction of sessions that commit any output (correct or not).

•	• Token Cost: mean tokens consumed per session, and effective tokens per correct commit.

Hyperparameters.
Table 1 lists the protocol and model hyperparameters held constant across all experiments. All parameters are fixed before experimentation; no per-benchmark tuning is performed.
Table 1: Hyperparameter settings for all experiments.
Parameter
Value
LLM temperature
Max output tokens
Max retries
Max negotiation rounds
Noise injection
Semantic corruption at tool-output level
Per-session noise cap
1 event per session
Trials/cell (InterCode)
6 per
ε
\varepsilon
/model
Trials/cell (sweep)
10 per
ε
\varepsilon
/protocol
4 Results
4.1 Cross-Model Reliability
To test whether ACP’s reliability depends on a specific model family, we run the full InterCode-Spider evaluation across three providers: OpenAI (gpt-4o-mini, 480 trials), Anthropic (claude-haiku-4-5, 480 trials), and Google (gemini-2.5-flash, 480 trials). Table 2 reports results at
ε
=
\varepsilon=0.4
Table 2: Cross-model comparison on InterCode-Spider SQL at
ε
=
\varepsilon=0.4
. ACP achieves FCR = 0.000 across all three model families. MCP FCR is consistently high regardless of model capability. More capable models (Claude Haiku 4.5) achieve higher TCR under ACP, showing the protocol channels capability rather than suppressing it.
Model
ACP FCR
↓
\downarrow
MCP FCR
↓
\downarrow
ACP TCR
↑
\uparrow
MCP TCR
↑
\uparrow
gpt-4o-mini
claude-haiku-4-5
gemini-2.5-flash
Three observations emerge. First, ACP FCR = 0.000 is model-invariant: it holds identically across OpenAI, Anthropic, and Google models because FCR is enforced by the execution oracle, not by model capability. Second, MCP FCR is consistently high (0.27–0.40) regardless of the underlying model, confirming that the reliability gap is structural. Third, more capable models achieve higher TCR under ACP: Claude Haiku 4.5 achieves TCR = 0.900 (vs. 0.083 for GPT-4o-mini) while maintaining zero false positives. The protocol does not suppress model capability—it channels it toward verified outputs. Figure 1 visualizes the cross-model FCR comparison.
Figure 1: Cross-model FCR comparison on InterCode-Spider SQL at
ε
=
\varepsilon=0.4
(1,440 trials: 480 per model). ACP achieves FCR = 0.000 across all three model families; MCP FCR ranges from 0.267 to 0.400 regardless of model capability.
4.2 Baseline Comparison
To isolate which components of ACP’s design contribute to its reliability advantage, we evaluate two baselines and two ablations:
Baselines.
1	1. MCP (stateless): The standard stateless baseline. No verification, no retry.

2	2. Self-Refine (Madaan et al., 2023): The model generates output, critiques its own output in a separate LLM call, and revises based on self-feedback (up to 3 rounds), always commiting without any external oracle. This tests whether self-critique can substitute for protocol-level verification.

3	3. LLM-as-Judge + Retry: The model generates output; a separate LLM call evaluates correctness and provides structured feedback. On rejection, the model retries with judge feedback (up to 3 retries). This represents the pattern used by most LangChain/LangGraph retry harnesses.

4	4. MCP + oracle + retry: MCP augmented with the same execution oracle used by ACP. On failure, the agent retries with a fresh prompt (no session history). This isolates whether the advantage is the oracle alone or stateful error recovery.

Ablations.
1	1. ACP −

typed errors: ACP with the execution oracle intact but error responses replaced by generic “output incorrect, please retry” messages without typed error codes, field-level feedback, or correction hints. This isolates the contribution of structured error signaling (Principle 2).

2	2. ACP −

oracle (schema-only): ACP with schema validation only where we only check that required fields are present and correctly typed. No execution oracle is present, testing whether structural validation alone is sufficient or whether semantic verification is necessary.

Table 3: Baseline and ablation comparison on InterCode-Spider SQL (
ε
=
\varepsilon=0.4
, claude-haiku-4-5 for Self-Refine/LLM-Judge; gpt-4o-mini for ablations at
ε
=
\varepsilon=0.2
). Only methods with deterministic oracle verification achieve FCR = 0.000. Self-critique and LLM-judge reduce but do not eliminate false positives.
Configuration
FCR
↓
\downarrow
TCR
↑
\uparrow
Tokens
Framework baselines (Claude Haiku,
ε
=
\varepsilon=0.4
MCP (stateless)
Self-Refine
LLM-as-Judge + Retry
Protocol ablations (gpt-4o-mini,
ε
=
\varepsilon=0.2
ACP
−
oracle (schema only)
ACP
−
typed errors
MCP + oracle + retry
Full protocol (Claude Haiku 4.5,
ε
=
\varepsilon=0.4
ACP (full)
The baseline comparison reveals a clear hierarchy. Self-Refine reduces FCR from 0.400 to 0.100—self-critique catches many errors but not all, because the same model that generated wrong SQL also evaluates it (circular reasoning). LLM-as-Judge performs worse (FCR = 0.167) despite using a separate evaluation call, because LLM-based judgment misses semantic errors that execution-based verification catches. Critically, neither method achieves FCR = 0.000 at any noise level. Only methods with deterministic oracle verification (MCP+oracle+retry and ACP) achieve FCR = 0.000. Among these, ACP’s typed error feedback yields higher TCR (0.900) than MCP+oracle+retry (0.855) because structured error context enables directed self-correction rather than blind retry. Figure 2 visualizes this hierarchy.
Figure 2: Baseline comparison on InterCode-Spider SQL at
ε
=
\varepsilon=0.4
(Claude Haiku 4.5): FCR (left) and TCR (right) across five verification strategies. Self-critique and LLM-judge reduce but do not eliminate false positives. Only deterministic oracle verification achieves FCR = 0.000. ACP’s session-level infrastructure (typed errors, persistent context) maximizes TCR among oracle-based methods.
4.3 Multi-Step Error Cascade
The single-step results establish that ACP prevents false commitments in isolation. The more consequential question is what happens in multi-step workflows where an error at step
k
k
propagates to steps
k
+
…
N
k{+}1,\ldots,N
Under a stateless protocol with per-step corruption probability
ε
\varepsilon
, the probability that a
k
k
-step pipeline produces a correct final output is at most
−
ε
k
(1-\varepsilon)^{k}
, because each step independently risks committing a corrupted intermediate. A session-layer protocol that verifies each step before passing its output downstream maintains correctness at each stage.
We evaluate a 4-step code-generation chain where each step depends on all prior outputs (10 trials per cell). Table 4 summarizes the results. ACP yield is flat at
k
=
k=1
regardless of
ε
\varepsilon
: the session verifier gates every commit. The ACP–MCP gap grows with depth: at
k
=
k=4
ε
=
\varepsilon=0.6
, ACP yield = 1.000 vs. MCP yield = 0.100 (90-point gap). MCP’s error compounds exponentially, consistent with the theoretical
−
ε
k
(1-\varepsilon)^{k}
lower bound. Figure 3 visualizes the yield degradation.
Table 4: Pipeline yield
Y
^
k
\hat{Y}_{k}
at depths
k
∈
{
}
k\in\{1,2,3,4\}
for ACP and MCP (10 trials per cell). ACP yield is flat at
k
=
k=1
regardless of
ε
\varepsilon
; MCP yield degrades exponentially with depth. Theo. column shows
−
ε
(1-\varepsilon)^{4}
, the iid lower bound for MCP.
Protocol
𝜺
\boldsymbol{\varepsilon}
Y
^
k
=
\hat{Y}_{k=1}
Y
^
k
=
\hat{Y}_{k=2}
Y
^
k
=
\hat{Y}_{k=3}
Y
^
k
=
\hat{Y}_{k=4}
Theo.
ACP
—
—
—
—
MCP

Figure 3: Pipeline yield vs. depth for ACP and MCP at
ε
∈
{
}
\varepsilon\in\{0.0,0.2,0.4,0.6\}
k
=
k=1
, 10 trials per cell). ACP maintains near-perfect yield; MCP yield degrades exponentially, matching
−
ε
k
(1-\varepsilon)^{k}
. At
k
=
k=4
ε
=
\varepsilon=0.6
: ACP yield = 1.000 vs. MCP yield = 0.100.
4.4 Key Findings
Finding 1: ACP eliminates false commitments across all benchmarks, noise levels, and models.
Across all conditions tested, ACP achieves
FCR
=
\text{FCR}=0.000
: no session that reaches the COMMITTED state contains an output that fails the execution oracle. This holds identically across three model families and four benchmarks (Tables 2, 3). The invariance is by design: ACP’s verification loop prevents commitment of unverified outputs regardless of which model produces them. This holds even at extreme noise: at
ε
=
\varepsilon=1.0
(every tool response corrupted), MCP commits 100% false positives while ACP commits 100% true positives after in-session recovery (Appendix A.5).
Finding 2: False commitments arise from task difficulty, not just injected noise.
On SWE-bench Verified, MCP commits all three outputs at
ε
=
\varepsilon=0.0
despite 100% oracle failure (
FCR
=
\text{FCR}=1.0
). ACP correctly rejects all three, signaling that the task was not solved rather than committing incorrect patches. On TravelPlanner (180 trials), gpt-4o-mini cannot satisfy the planning constraints under either protocol (
TCR
=
\text{TCR}=0.000
), but the protocols diverge in how they handle this failure: ACP correctly aborts every session (
FCR
=
\text{FCR}=0.000
), while MCP commits catastrophically wrong plans—with 15–35 constraint violations each—80–100% of the time (
FCR
=

\text{FCR}=0.800\text{--}1.000
). This “silent catastrophe” is the most dangerous failure mode: the downstream consumer receives a confidently committed but fundamentally broken output with no signal that verification failed.
Finding 3: ACP’s reliability does not come at the expense of correctness.
With Claude Haiku 4.5, ACP achieves TCR = 0.900 at
ε
=
\varepsilon=0.4
with zero false positives (Table 2). ACP does not suppress model capability but rather requires that capability be channeled through verified outputs.
Finding 4: The formalizability boundary.
When no deterministic oracle exists and ACP falls back to an LLM-as-judge verifier, ACP’s advantage collapses. Session-layer protocols are the right choice when correctness is formalizable; for open-ended tasks, neither protocol provides verification guarantees. The Agentic Web’s primary use cases—code generation, data pipelines, tool orchestration, constraint-satisfaction planning—all admit deterministic oracles.
Figure 4: Ablation study: contribution of individual ACP components. Removing the execution oracle raises FCR from 0.000 to 0.615; removing typed errors preserves FCR but reduces TCR by 20 points. Self-Refine and LLM-Judge reduce but cannot eliminate false positives.

Figure 5: Pipeline cost breakeven: ACP becomes cheaper than MCP in total compute at
K
≥
K\geq 5
steps for
ε
=
\varepsilon=0.4
and
K
≥
K\geq 2
steps for
ε
=
\varepsilon=0.8
, because MCP’s rework cost from false commits grows exponentially with depth.
Additional per-benchmark tables (APPS, InterCode per-model, SWE-bench, TravelPlanner, noise sweep, token cost, InterCode SQL chains) and figures are reported in Appendix A.
5 Discussion
The role of model capability.
Our cross-model results (Table 2) provide direct evidence that model capability improvements reduce the rate at which agents produce incorrect outputs from their own reasoning, but do not address cases where an agent receives a corrupted input from an external tool. MCP FCR remains 0.27–0.40 regardless of model family, confirming that the reliability gap is structural. Even granting that model-generated errors approach zero, multi-agent systems involve coordination across heterogeneous agents, tool providers, and execution environments that may fail for reasons unrelated to model capability.
Protocol vs. middleware.
An alternative is to implement reliability at the middleware layer using frameworks like LangChain, AutoGen, or custom retry harnesses. Our ablation results (Table 3) illustrate that while middleware techniques like Self-Refine and LLM-as-Judge reduce false positives, they fail to eliminate them entirely because they lack access to the deterministic execution oracles enforced at the protocol boundary. The historical analogy here is instructive: before TCP standardized reliable byte-streaming, every application was forced to implement its own ad-hoc retry and ordering logic, leading to predictable interoperability failures.
Oracle requirements.
ACP’s zero-FCR guarantee depends on the availability of a deterministic execution oracle. Developers already write the verification artifacts that ACP uses as oracles: unit tests, integration tests, SQL validation queries, and constraint specifications. ACP gives these existing artifacts a protocol-level enforcement point. The ablation study (Table 3) quantifies this: removing the oracle entirely raises FCR from 0.000 to 0.615. Further discussion of oracle spectrum and provenance appears in Appendix B.
Scope and boundaries.
Stateless protocols remain preferable for read-only discovery, idempotent retrieval, and one-shot inference. The reliability argument applies specifically to non-idempotent, multi-step workflows where the false commitment failure mode is most consequential. The formalizability boundary (Finding 4) further refines this scope.
6 Conclusion
The industry is converging on stateless, request-response protocols as the communication substrate for the Agentic Web (§1). This paper has shown that this convergence embeds a structural reliability gap: stateless protocols cannot prevent false commitments under semantic noise, and this failure mode is independent of model capability.
Our empirical evaluation confirms the structural nature of this gap across three dimensions. Under controlled fault injection, ACP achieves FCR = 0.000 at all noise levels while MCP’s FCR scales linearly with
ε
\varepsilon
; in multi-step pipelines, MCP’s errors compound exponentially, producing a 90-percentage-point yield gap at 4 steps and
ε
=
\varepsilon=0.6
. On real benchmarks, the same structural gap appears without injected noise. Cross-model validation across three provider families confirms that ACP’s zero-FCR guarantee is model-invariant, while more capable models achieve higher TCR under ACP. The token overhead of session-layer verification reduces to 2.7
×
\times
per correct commit at high noise, and reverses entirely in multi-step pipelines.
The central claim is bounded: protocol-level reliability guarantees are available, and necessary, for the class of agentic tasks with formalizable correctness criteria, which represents the core of the Agentic Web’s value proposition. Reliability must be a protocol-level requirement, not a property delegated to the layers above or below.
Limitations
Our evaluation spans four published benchmarks (APPS, InterCode-Spider, SWE-bench Verified, TravelPlanner) and three model families (GPT-4o-mini, Claude Haiku 4.5, Gemini 2.5 Flash), but several limitations remain.
Oracle dependency.
ACP’s zero false-positive guarantee depends on the availability of a deterministic execution oracle. With an LLM-as-judge verifier, ACP’s FCR rose to 0.333 (worse than MCP’s 0.000) and its token overhead increased to 23–32
×
\times
, demonstrating that when no oracle exists, ACP’s advantage is lost (Finding 4). We bound this claim accordingly: protocol-level verification is the optimal design choice specifically when execution correctness is formalizable. Crucially, the core domains of the Agentic Web (code generation, data pipelines, SQL execution, tool orchestration, and constrained planning) all readily admit deterministic oracles.
Token overhead.
ACP consumes approximately 16
×
\times
more tokens than MCP per session in the low-noise regime (
ε
=
\varepsilon=0.0
). However, the relevant metric for reliability-critical systems is cost per correct commit. At
ε
=
\varepsilon=0.8
, the effective cost gap narrows to 2.7
×
\times
(Table 10). In multi-step pipelines, ACP becomes cheaper in total compute at
K
≥
K\geq 5
steps for
ε
=
\varepsilon=0.4
and
K
≥
K\geq 2
steps for
ε
=
\varepsilon=0.8
Synthetic Noise Model.
Our noise injection is programmatic, corrupting tool outputs deterministically rather than relying on stochastic, real-world tool failures. To ensure validity, we utilize semantic corruption (e.g., off-by-one errors, negated booleans, flipped comparison operators) that directly mirrors observed failure modes in deployment (Qin et al., 2024; Kokane et al., 2024). Our evaluated noise levels (
ε
∈
{

}
\varepsilon\in\{0.0\text{--}1.0\}
) bracket empirically documented real-world tool failure rates of 10–40% (Cemri et al., 2025).
Benchmark coverage.
We do not evaluate on open-ended generation, summarization, dialogue, or creative tasks. Domains where no deterministic oracle exists and where our formalizability boundary result predicts no ACP advantage. This is not a gap but a consequence of the bounded claim.
Correctness–completeness tradeoff.
ACP’s zero-FCR comes at the cost of a lower commit rate: sessions that would be false positives under MCP are instead correctly classified as failures (ABORTED). This tradeoff is appropriate for high-stakes, multi-step workflows with irreversible side effects; a correctly identified failure is strictly preferable to a silent false commitment.
Additional limitations.
We inject only one class of semantic noise; reasoning errors, coordination failures, adversarial prompt injection, and environmental uncertainty are not evaluated. The SWE-bench results are preliminary (partial task coverage). The pipeline depth experiment evaluates code-generation chains; multi-domain pipelines remain untested. The token cost analysis does not account for infrastructure overhead of maintaining session state at scale.
Ethical Considerations
This work evaluates protocol-level reliability for multi-agent LLM systems using published benchmarks (APPS, InterCode-Spider, SWE-bench Verified, TravelPlanner) and does not involve human subjects, personally identifiable information, or sensitive data. The noise injection methodology is synthetic and does not simulate adversarial attacks against real systems. We acknowledge that deploying verification-gated protocols in production could introduce failure modes (e.g., excessive aborts on valid outputs with strict oracles) that require careful calibration. The token cost overhead of session-layer verification has environmental implications that should be weighed against the cost of propagating false commitments through downstream systems.